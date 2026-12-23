/**
 * Every provider call pi makes gets a ledger row, even when there is no transcript.
 *
 * `pi --no-session` (bench arms, ad-hoc probes, a `pi-stub` wrapper) writes no session file, so
 * the only record of its spend used to be the provider's counter — which is why the audit saw
 * $1.70 of daytime residue on 2026-12-17..20 that no transcript explained (task #1102, found
 * 2026-12-22 in the user journal: 658/387/320 `--no-session` invocations in exactly the
 * residue intervals). Session-bearing runs are already priced from their transcripts, so this
 * extension appends ONLY the ephemeral ones and never double-counts.
 *
 * Format matches burn/calls.jsonl, which `bin/pi-spend-audit --sources` already reads.
 */

import * as fs from "node:fs";
import * as os from "node:os";
import * as path from "node:path";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

const AGENT = process.env.PI_AGENT_DIR || path.join(os.homedir(), ".pi/agent");
const FILE = path.join(AGENT, "burn", "calls.jsonl");
const SOURCE = "pi --no-session (universal ledger)";

export default function (pi: ExtensionAPI) {
	pi.on("message_end", async (event, ctx) => {
		const m = event.message as Record<string, any>;
		if (!m || m.role !== "assistant") return;
		const usage = m.usage;
		const cost = usage?.cost?.total;
		if (typeof cost !== "number" || !(cost > 0)) return;
		// A session file means the transcript already carries this charge.
		if (ctx.sessionManager.getSessionFile()) return;
		const row = {
			ts: new Date().toISOString(),
			source: SOURCE,
			cost,
			model: m.model ?? null,
			prompt_tokens: usage.input ?? null,
			completion_tokens: usage.output ?? null,
			generation: typeof m.id === "string" ? m.id : null,
		};
		try {
			fs.mkdirSync(path.dirname(FILE), { recursive: true });
			fs.appendFileSync(FILE, JSON.stringify(row) + "\n");
		} catch {
			/* the ledger is best-effort: a read-only agent dir must not fail a turn */
		}
	});
}
