/**
 * Every billed provider request gets a row when it is SENT, not only when it settles.
 *
 * The transcripts price a turn from `usage.cost` on the finished assistant message, so a
 * request that never finished has no usage entry anywhere: the provider bills it, the logs
 * stay silent, and the difference surfaces days later as residue nobody can name (task #1117,
 * measured 2026-12-09 22:22->23:53: provider +$0.9850 against $0.1111 of transcripts, the
 * leading cause being one request in flight when the box suspended at 19:36 and its response
 * aborted). A record written *before* the HTTP call survives a suspend, a kill -9 and a crash
 * the same way the provider's own billing does.
 *
 * Rows land in burn/requests.jsonl, all sharing one `id`:
 *   send     written at dispatch: id, model, payload size, estimated prompt tokens
 *   response written per HTTP response: status, latency (an error status still billable)
 *   settle   written from the assistant message: cost, generation id, real token counts
 *   abandon  written at shutdown/settle for a request whose outcome is known missing
 * A send with no settle and no abandon is exactly the silent-billing case; bin/pi-spend-requests
 * reads this file and names it, and bin/pi-spend-audit counts it as a named residue cause.
 *
 * Disable with PI_SPEND_REQUESTS=0.
 */

import { randomUUID } from "node:crypto";
import * as fs from "node:fs";
import * as os from "node:os";
import * as path from "node:path";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

const AGENT = process.env.PI_AGENT_DIR || path.join(os.homedir(), ".pi/agent");
const FILE = path.join(AGENT, "burn", "requests.jsonl");
const MAX_PENDING = 64;

type Pending = {
	id: string;
	ts: string;
	t0: number;
	model: string | null;
	responded: boolean;
	reason?: string;
};

function write(row: Record<string, unknown>): void {
	try {
		fs.mkdirSync(path.dirname(FILE), { recursive: true });
		fs.appendFileSync(FILE, JSON.stringify(row) + "\n");
	} catch {
		/* the ledger is best-effort: a read-only agent dir must not fail a turn */
	}
}

/** Char count of the prompt payload: the only size signal available before the provider answers. */
function payloadChars(payload: unknown): number {
	try {
		return JSON.stringify(payload ?? null).length;
	} catch {
		return 0;
	}
}

export default function spendRequests(pi: ExtensionAPI) {
	if (process.env.PI_SPEND_REQUESTS === "0") return;
	const pending: Pending[] = [];
	// One id per pi process keeps a row attributable to a process even when it dies before
	// writing anything else; the session file is the second half of that link.
	const proc = `${process.pid}-${randomUUID().slice(0, 8)}`;

	pi.on("before_provider_request", async (event, ctx) => {
		const payload = event.payload as Record<string, unknown> | null | undefined;
		const chars = payloadChars(payload);
		const rec: Pending = {
			id: randomUUID(),
			ts: new Date().toISOString(),
			t0: Date.now(),
			model: typeof payload?.model === "string" ? payload.model : null,
			responded: false,
		};
		pending.push(rec);
		if (pending.length > MAX_PENDING) pending.shift();
		write({
			phase: "send",
			id: rec.id,
			ts: rec.ts,
			proc,
			pid: process.pid,
			model: rec.model,
			session: ctx?.sessionManager?.getSessionFile?.() ?? null,
			payload_chars: chars,
			prompt_tokens_est: Math.ceil(chars / 4),
		});
	});

	pi.on("after_provider_response", async (event) => {
		// Header happens on the response, so the request it belongs to is the newest one still
		// waiting for an answer: retried attempts each open a new send row.
		const open = [...pending].reverse().find((p) => !p.responded);
		if (!open) return;
		open.responded = true;
		write({
			phase: "response",
			id: open.id,
			ts: new Date().toISOString(),
			proc,
			status: event.status,
			latency_ms: Date.now() - open.t0,
		});
	});

	pi.on("message_end", async (event, ctx) => {
		const m = event.message as Record<string, any>;
		if (!m || m.role !== "assistant") return;
		const usage = m.usage;
		const cost = typeof usage?.cost?.total === "number" ? usage.cost.total : null;
		// A message with no provider usage at all is not a provider answer: pi synthesises one
		// when a stream is aborted (measured 2026-12-23: an aborted request produced
		// cost 0 / 0 prompt tokens, while the provider had already sent the prompt and billed
		// it). Recording that as a settlement would price the request at zero and hide exactly
		// the residue this ledger exists to name, so it settles UNPRICED instead.
		const priced = cost !== null && (cost > 0 || Number(usage?.input ?? 0) > 0);
		const open = pending.shift();
		if (!open) return;
		void ctx;
		write({
			phase: "settle",
			id: open.id,
			ts: new Date().toISOString(),
			proc,
			model: m.model ?? open.model,
			unpriced: !priced,
			cost: priced ? cost : null,
			generation: typeof m.id === "string" ? m.id : null,
			prompt_tokens: usage?.input ?? null,
			completion_tokens: usage?.output ?? null,
			cache_read: usage?.cacheRead ?? usage?.cache_read ?? null,
			latency_ms: Date.now() - open.t0,
		});
	});

	function abandonAll(reason: string): void {
		for (const p of pending.splice(0)) {
			write({
				phase: "abandon",
				id: p.id,
				ts: new Date().toISOString(),
				proc,
				model: p.model,
				responded: p.responded,
				reason,
			});
		}
	}

	pi.on("agent_settled", async (event) => {
		// A run that ended with requests still open never settled them: record why, so the
		// checker can tell an aborted turn from a process that vanished.
		if (pending.length) abandonAll(event.aborted ? "run-aborted" : "run-ended-unsent");
	});

	pi.on("session_shutdown", async () => {
		abandonAll("session-shutdown");
	});
}
