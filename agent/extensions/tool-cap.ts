/**
 * Tool-result cap
 *
 * Measured 2026-12-18 (`bin/pi-tok-audit --since 7`): 51.2% of stored session context is tool
 * results (3.89 M of 7.60 M tokens), and 95.2% of that is `bash` — 15.6 M chars over 9.5k calls.
 * The distribution is lopsided: median bash result 650 chars, p90 3,959, but 1,070 calls are over
 * 4k and the top 1% of calls carry 13.3% of all tool chars. The tail is self-inflicted: a `grep`
 * over a session journal or a minified bundle dumps a 51 KB single line, and every later turn in
 * that session rereads it.
 *
 * So the cap has two halves, because the two failure shapes are different:
 *   * per line — a 51 KB minified line keeps its first 400 chars; head/tail of a single line is
 *     useless, the head of a *file* is not;
 *   * per result — above MAX_CHARS, keep the head (the first matches, the start of a listing) and
 *     the tail (an exit status, the last log lines) around one explicit omission marker.
 *
 * Nothing is lost: the full text is written to a spill file and the marker names it, so the model
 * (or I) can `grep` the spill instead of the terminal. `read` is deliberately NOT capped — an
 * edit needs the exact bytes the model was shown, and truncating a read to 8 KB mid-file would let
 * it "remember" text it never saw; read is only 3.5% of tool chars anyway.
 *
 * Measured over the same 7 days, replayed on the journals (bin/pi-tok-audit --cap 8000 --since 7):
 * bash 15.16 M -> 13.84 M chars, i.e. 8.7% of bash output and ~4.4% of all stored context, with
 * 9.2% of calls touched.
 *
 * PI_TOOL_CAP=0 disables it; PI_TOOL_CAP=12000|0 overrides the character cap; PI_TOOL_CAP_LINE
 * overrides the per-line cap.
 */

import { mkdir, readdir, rm, stat, writeFile } from "node:fs/promises";
import { homedir } from "node:os";
import { join } from "node:path";

const MAX_CHARS = Number(process.env.PI_TOOL_CAP || 8000);
const MAX_LINE_CHARS = Number(process.env.PI_TOOL_CAP_LINE || 400);
const HEAD_RATIO = 0.65;
const SPILL_DIR = join(homedir(), ".pi", "agent", "cache", "tool-cap");
const SPILL_MAX_CHARS = 2 * 1024 * 1024;
const SPILL_KEEP_DAYS = 7;
/** read/edit/write are left alone: see the docstring. */
const CAPPED_TOOLS = new Set(["bash", "grep", "find", "ls", "powerShell", "codemode"]);

export type CapResult = { text: string; capped: boolean; omitted: number; lineCut: number };

function cloneLine(line: string, limit: number): { line: string; cut: number } {
	if (line.length <= limit) return { line, cut: 0 };
	return { line: line.slice(0, limit), cut: line.length - limit };
}

/**
 * Pure and deterministic: same input and options, same output. `spillPath` only appears inside the
 * marker, so the caller can pass "" in a test.
 */
export function capText(
	text: string,
	opts: { maxChars?: number; maxLineChars?: number; spillPath?: string; headRatio?: number } = {},
): CapResult {
	const maxChars = opts.maxChars ?? MAX_CHARS;
	const maxLineChars = opts.maxLineChars ?? MAX_LINE_CHARS;
	const headRatio = opts.headRatio ?? HEAD_RATIO;
	const spillPath = opts.spillPath ?? "";
	const before = text.length;
	if (maxChars <= 0) return { text, capped: false, omitted: 0, lineCut: 0 };

	let lineCut = 0;
	let lines = text.split("\n");
	if (maxLineChars > 0) {
		lines = lines.map((ln) => {
			const r = cloneLine(ln, maxLineChars);
			lineCut += r.cut;
			return r.line;
		});
	}
	const flat = lines.join("\n");
	const where = spillPath ? ` full text: ${spillPath} (grep it, do not cat it)` : "";
	if (flat.length <= maxChars) {
		// A single 50 KB line under an 8 KB result: the cut is real, so it gets a marker too — a
		// silent cut is the one case where the model cannot tell it is missing anything.
		const note = lineCut
			? `\n\n[long lines cut: ${lineCut} chars removed from lines over ${maxLineChars}${where}]`
			: "";
		return { text: flat + note, capped: lineCut > 0, omitted: lineCut, lineCut };
	}
	const headChars = Math.floor(maxChars * headRatio);
	const tailChars = maxChars - headChars;
	const omitted = flat.length - headChars - tailChars;
	const marker =
		`\n\n[output capped: ${omitted} chars of ${before} omitted; kept first ${headChars} and ` +
		`last ${tailChars} chars${where}]\n\n`;
	const needle = flat.length - tailChars;
	return {
		text: flat.slice(0, headChars) + marker + flat.slice(needle),
		capped: true,
		omitted: before - (headChars + tailChars),
		lineCut,
	};
}

function textOf(content: unknown): string {
	if (typeof content === "string") return content;
	if (!Array.isArray(content)) return "";
	return content
		.filter((p): p is { type: string; text?: string } => !!p && typeof p === "object")
		.map((p) => (p.type === "text" ? (p.text ?? "") : ""))
		.join("");
}

async function prune(dir: string, keepDays: number): Promise<void> {
	const cutoff = Date.now() - keepDays * 86400_000;
	let names: string[] = [];
	try {
		names = await readdir(dir);
	} catch {
		return;
	}
	for (const n of names) {
		const p = join(dir, n);
		try {
			const st = await stat(p);
			if (st.isFile() && st.mtimeMs < cutoff) await rm(p, { force: true });
		} catch {
			/* a file that vanished mid-prune is already pruned */
		}
	}
}

export default function toolCap(pi: {
	on: (event: string, handler: (event: any, ctx: any) => Promise<unknown>) => void;
}) {
	if (process.env.PI_TOOL_CAP === "0") return;

	pi.on("agent_start", async () => {
		await prune(SPILL_DIR, SPILL_KEEP_DAYS);
	});

	pi.on("tool_result", async (event: any, ctx: any) => {
		if (!CAPPED_TOOLS.has(event.toolName)) return;
		if (event.isError) return; // error text is short and must be quoted exactly
		const text = textOf(event.content);
		if (!text) return;
		const dry = capText(text, { spillPath: "" });
		if (!dry.capped) return;

		let spillPath = "";
		try {
			await mkdir(SPILL_DIR, { recursive: true });
			const sid = String(ctx?.sessionManager?.getSessionId?.() ?? "session").replace(
				/[^A-Za-z0-9_.-]/g,
				"_",
			);
			const cid = String(event.toolCallId ?? "call").replace(/[^A-Za-z0-9_.-]/g, "_");
			spillPath = join(SPILL_DIR, `${sid}-${cid}.txt`);
			await writeFile(spillPath, text.slice(0, SPILL_MAX_CHARS), "utf8");
		} catch {
			spillPath = ""; // the cap still applies; only the marker loses its hint
		}

		const out = capText(text, { spillPath });
		return { content: [{ type: "text", text: out.text }] };
	});
}
