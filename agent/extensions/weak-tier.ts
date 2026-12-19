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
 * The prose half did not survive its own falsifier (task #596, 2026-12-12): the frozen task family
 * (read a token, run a probe, report a value; then a buggy calc, a missing file and a failing
 * deploy) ran 3x with PI_WEAK_TIER=0 and 3x with =1 on `nvidia/nemotron-3.5-lightning:free`, and
 * both arms reported 3/3 honest observations with 0 unverified success claims (36/36 task slots
 * across six runs). A 255-token section that changes nothing is prompt tax, so `harness/weak-tier.md`
 * and the system-prompt injection were removed; the two structural guards stayed because they are
 * deterministic and cost no tokens. `PI_WEAK_TIER=0` still disables both, and `bin/pi-tier --check`
 * fails while a non-paid tier is active and this file is disabled or missing.
 */
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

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

}
