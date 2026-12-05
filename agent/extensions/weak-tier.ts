/**
 * Weak-tier scaffold: the free-cloud rail gets evidence rules, not just the full prompt.
 *
 * Measured 2026-11-29 (memory #554): when credit hits the floor `bin/pi-rail` flips the machine's
 * default to an OpenRouter `:free` model. Before this file nothing changed about how a session ran:
 * a $0 model received the same 12.7k harness prompt and the same tools as the paid default, so the
 * only thing standing between a weaker model and a false "done" was the model's own judgement —
 * the exact resource that is smaller on the cheap rail. The local tier already has its own scaffold
 * (`extensions/local-slim.ts`: 1,409-token prompt, 4 tools, repeat/error/call guards). The free
 * rail is the gap: tools stay, context is plentiful, quality is not.
 *
 * So for a `:free` model this handler adds one short section (`harness/weak-tier.md`, ~180 tokens)
 * to the system prompt and two structural guards: an identical repeated call is refused, and the
 * run stops at MAX_CALLS so a cheap model cannot spin. Paid models are untouched.
 *
 * `PI_WEAK_TIER=1` forces the scaffold on any model (how the test exercises it); `PI_WEAK_TIER=0`
 * disables it, and `bin/pi-tier --check` fails while a non-paid tier is active and this file is
 * disabled or missing.
 */
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

const HERE = dirname(fileURLToPath(import.meta.url));
const SCAFFOLD = join(HERE, "..", "harness", "weak-tier.md");

const MAX_IDENTICAL = 1; // first call allowed, an identical repeat cannot change the result
const MAX_CALLS = 40; // a free rail is metered (1000/day); one run must not eat the budget

type Model = { provider?: string; id?: string; baseUrl?: string } | undefined;

/** The free-cloud tier: OpenRouter's zero-cost models, and nothing else. */
export function isFreeTier(model: Model): boolean {
	if (!model) return false;
	const id = model.id ?? "";
	return id.endsWith(":free") || /:free$/i.test(id);
}

export default function weakTier(pi: ExtensionAPI) {
	if (process.env.PI_WEAK_TIER === "0") return;

	let seen = new Map<string, number>();
	let calls = 0;

	pi.on("agent_start", async () => {
		seen = new Map();
		calls = 0;
	});

	pi.on("tool_call", async (event, ctx) => {
		const forced = process.env.PI_WEAK_TIER === "1";
		if (!forced && !isFreeTier(ctx.model)) return;
		calls += 1;
		if (calls > MAX_CALLS) {
			return {
				block: true,
				terminate: true,
				reason: `Stopped: this run already made ${MAX_CALLS} tool calls on a free model. Answer with what you have and say what is open.`,
			};
		}
		let key: string;
		try {
			key = `${event.toolName} ${JSON.stringify(event.input)}`;
		} catch {
			return;
		}
		const n = (seen.get(key) ?? 0) + 1;
		seen.set(key, n);
		if (n > MAX_IDENTICAL) {
			return {
				block: true,
				reason: `You already called ${event.toolName} with exactly these arguments; the result will not change. Change the arguments or answer with what you have.`,
			};
		}
	});

	pi.on("before_agent_start", async (event, ctx) => {
		const forced = process.env.PI_WEAK_TIER === "1";
		if (!forced && !isFreeTier(ctx.model)) return;
		let scaffold: string;
		try {
			scaffold = readFileSync(SCAFFOLD, "utf8").trim();
		} catch {
			scaffold =
				"You are on a low-cost model. Run the command before claiming it works, quote its output, and never invent file contents.";
		}
		event.systemPromptOptions.sections = event.systemPromptOptions.sections ?? {};
		event.systemPromptOptions.sections.weak_tier = scaffold;
	});
}
