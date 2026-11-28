/**
 * Route the bash tool — and therefore codemode scripts and headless worker shells that inherit
 * the environment — through bin/pi-sandbox (bubblewrap + allowlisting unix-socket proxy).
 *
 * Off by default: the host session keeps its normal shell, because most work here edits the host.
 * A session started with PI_SANDBOX=1 (codemode, or a delegate/subagent launched from it) gets a
 * shell with no host files, no host /proc, no host network and no inherited secrets; the only
 * egress is the proxy, which denies every host not named in PI_SANDBOX_ALLOW.
 *
 *   PI_SANDBOX=1                     # proxy mode, empty allowlist => no egress
 *   PI_SANDBOX=off-net               # no network at all (no proxy relay either)
 *   PI_SANDBOX_ALLOW="pypi.org,files.pythonhosted.org:443"
 *   PI_SANDBOX_RW="/tmp/build"       # extra writable dirs (the session cwd is always writable)
 *   PI_SANDBOX_LOG="$HOME/.pi/agent/events/sandbox.jsonl"
 *
 * Not a boundary for the read/write/edit tools: those still write the host tree. This extension
 * wraps code execution only (bin/pi-sandbox --help; tests/pi-sandbox.sh is the escape battery).
 */

import { join } from "node:path";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { createBashTool, getAgentDir } from "@earendil-works/pi-coding-agent";

const SANDBOX = join(getAgentDir(), "bin", "pi-sandbox");

function shq(value: string): string {
	return `'${value.replace(/'/g, `'\\''`)}'`;
}

function mode(): "off" | "proxy" | "off-net" {
	const v = (process.env.PI_SANDBOX ?? "").trim().toLowerCase();
	if (v === "" || v === "0" || v === "off" || v === "false" || v === "no") return "off";
	if (v === "off-net" || v === "net-off" || v === "none") return "off-net";
	return "proxy"; // 1/on/yes/proxy
}

function wrapper(cwd: string) {

	const net = mode() === "off-net" ? "off" : "proxy";
	const argv = [SANDBOX, "--workdir", cwd, "--rw", cwd, "--net", net];
	for (const dir of (process.env.PI_SANDBOX_RW ?? "").split(/[,:]/)) {
		if (dir.trim()) argv.push("--rw", dir.trim());
	}
	for (const host of (process.env.PI_SANDBOX_ALLOW ?? "").split(/[,\s]+/)) {
		if (host.trim()) argv.push("--allow", host.trim());
	}
	if (process.env.PI_SANDBOX_LOG) argv.push("--log", process.env.PI_SANDBOX_LOG);
	return (ctx) => ({
		command: `exec ${argv.map(shq).join(" ")} -- /bin/bash -c ${shq(ctx.command)}`,
		cwd: ctx.cwd,
		env: ctx.env,
	});
}

export default function sandbox(pi: ExtensionAPI) {
	if (mode() === "off") return;

	const base = createBashTool(process.cwd());

	pi.registerTool({
		...base,
		label: "bash (sandboxed)",
		description:
			`${base.description} Commands run inside bin/pi-sandbox: no host filesystem, no host /proc, ` +
			`no host network, and egress only through an allowlisting proxy. The session cwd is writable.`,
		async execute(id, params, signal, onUpdate, ctx) {
			const tool = createBashTool(ctx.cwd, { spawnHook: wrapper(ctx.cwd) });
			return tool.execute(id, params, signal, onUpdate, ctx);
		},
	});
}
