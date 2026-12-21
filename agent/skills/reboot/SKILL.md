---
name: reboot
description: What happens to this machine across a reboot, and how to take one without losing work — pre-reboot drain (detached jobs, leases, sessions, intent), the boot path the firmware takes, the post-boot reconciler bin/pi-boot, the watchdog that speaks when no session appears, and the state a reboot invalidates (pids, leases, boot ids, jobs with no completion event). Use before rebooting, after a boot looks wrong, when a lease or job reads stale, and when changing anything in the boot chain (BootOrder, lightdm autologin, kernel, systemd units).
---

# reboot — a handover, measured on both sides

A reboot is the one action this agent takes that ends the session that took it. Everything on
the near side dies; only something on the far side can prove the boot worked, and only something
that runs *every* boot can keep proving it. INC-63 (F12 + password prompt) and INC-64 (what the
reboot killed) are the two halves of that lesson.

## Before you reboot

1. `pi-boot status` — read-only: firmware head entry and whether its loader exists, running vs
   installed kernel, `updates/REBOOT-REQUIRED`, desktop session, services, pre-boot leases,
   interrupted jobs, due agenda, unseen red events.
2. `pi-preflight boot updates` — the config rules: first BootOrder entry is a UEFI loader whose
   file is on the ESP; lightdm's `autologin-user` is in group `autologin`; the reporter is
   enabled; this boot was reported.
3. `pi-done log` — read what is in flight. `pi-done run` jobs are transient systemd units: a
   reboot kills them with **no completion event**, so write down (or re-run) anything long.
   Long jobs are better resumed than restarted: `pi-done run --title T -- CMD` again after boot
   is fine, the ledger records both.
4. `pi-claim status` — leases die with the boot (`bin/pi-claim` now treats a foreign `host`
   boot_id as dead, so a recycled pid cannot keep a tree "busy"), but a lease you still need is
   worth releasing cleanly.
5. Take the reboot with **`bin/pi-reboot [--reason TEXT] [--in MIN]`**, not bare
   `systemctl reboot`. It measures what is about to die (kernel before -> newest installed,
   jobs this boot started and has not finished, leases held, agenda due), writes
   `updates/reboot-plan.json`, texts the line, then reboots. `--dry-run` prints it and touches
   nothing; `--notice-only` is plan + text with no reboot.
6. Any other path (the weekly `updates` row, a pacman upgrade, a hand at the console) is covered
   by `pi-shutdown-notice.service` (system, `WantedBy=shutdown.target`, `Before=shutdown.target`,
   installed from `systemd/pi-shutdown-notice.service`): it runs `pi-reboot --notice-only` with a
   22 s hard timeout, so a notice can never hold a reboot hostage. `pi-preflight boot` fails while
   it is not enabled.

## Boot chain, and where it can stop

firmware BootOrder head → `\EFI\Arch\grubx64.efi` on the ESP (`/efi`) → kernel → lightdm
autologin (`autologin-user` + `autologin` group, PAM `pam_succeed_if`) → XFCE session →
`default.target` user units (`llama-router`, `pi-github-watch`, `pi-boot`) → timers.

- A legacy/CSM entry on a GPT disk prints `Invalid Partition Table!` and **hangs** — it does not
  fall through. That is why the head entry must be a real UEFI loader (pinned in
  `tests/pi-preflight.sh`).
- A missing `autologin` group is a password prompt nobody is there to type; the config file
  alone proves nothing.
- Root-owned firmware config is saved before changes: `updates/efiboot-before-*.txt`.

## After the boot

`pi-boot.service` (user, `WantedBy=default.target`) runs `bin/pi-boot report` once per boot:

- drops leases whose `host` boot_id is not this boot's;
- writes **one** completion event per job that started before the boot and never finished
  (`ok=false`, `detail: interrupted by reboot`), so lost work is a visible failure, not silence;
- appends this boot to `events/boot.jsonl` (boot_id, kernel, firmware entry, desktop type and
  latency, what was reaped and killed, problems);
- reads `updates/reboot-plan.json` and says whether this boot is the one that was planned:
  `reboot worked: 6.18.64 -> 6.18.65 (planned …)` or `REBOOT DID NOT LAND: planned …`;
- texts one line: `back up HH:MM: <entry> kernel <k>, <session> in <n>s; reboot worked: …;
  <reaped/killed>; pending: …`.

`pi-boot-watchdog.timer` (system, `OnBootSec=4min`) covers the boot that never produces a
session: if there is no ledger entry for this boot_id and uptime is under 30 min, it texts
"userspace up N min but the boot report never ran". Enabling it outside a boot window is quiet
by design.

## An unclean stop is a finding (INC-83)

A report that says `back up 10:13 … pending: 29 agenda due` for a boot that followed 21 h of
dead air is a wrong report. `pi-boot report` now runs `forensics` first: it reads the journal's
own boot boundaries (`journalctl --list-boots -o json`), checks whether the previous boot's last
15 lines carry a `systemd-shutdown`/`Reached target …Power-Off`, measures the **dark air**
(last record → this boot), and counts lockup traces, host OOM kills, taint, pstore dumps and the
watchdog state. An unclean stop becomes:

- `forensics/last-crash.md` — the evidence, written once per boot_id (table, last 12 journal
  lines, last `pi-ring` samples, and what the record does *not* say);
- one bug (`pi-agenda bug`, priority 1, deduped by boot id) and one PDSA cycle (deduped by defect
  class), so the next session works it instead of re-deriving it;
- one text, prefixed `previous boot ended UNCLEAN: …`;
- `forensics/UNSEEN` — `pi-preflight boot` fails until a session reads the evidence and runs
  `pi-boot forensics --ack`.

Three things make a single wedge a lost day, and each now has a guard:

| failure | guard |
|---|---|
| a wedged kernel cannot reboot itself | `RuntimeWatchdogSec=30s` (`/etc/systemd/system.conf.d/50-watchdog.conf`, `wdctl` shows `state=active`); `pi-preflight boot` fails at `0` |
| nothing wrote the machine's state before the wedge | `pi-ring.timer` — temps, fan, load, `MemAvailable` and the four PSI stall shares, fsynced every 30 s into `forensics/ring.jsonl` (capped 24 h); `journald SyncIntervalSec=5s` |
| an IO path that stops answering | root disk is a 5400 rpm WD3200BEVT that sat in SATA **DIPM** with APM parking the head ~every 5 min (60287 load cycles in 4795 h): `/etc/udev/rules.d/60-hdd-lpm-apm.rules` pins `max_performance` + `hdparm -B 254`; `pi-preflight boot` fails if any `host*/link_power_management_policy` is back on dipm while `/sys/block/sda/queue/rotational` is 1 |

Hard lockups panic instead of hanging: `hardlockup_panic=1 softlockup_panic=1` in
`GRUB_CMDLINE_LINUX_DEFAULT`, `kernel.panic_on_oops=1`, `kernel.panic=20`. pstore is mounted but
empty and this firmware exposes no ERST, so `ring.jsonl` — not a crash dump — is the evidence
channel; do not assume a panic was captured.

## Reading the state afterwards

- `pi-rtc status` — the RTC alarm and its marker. A reboot that falls through to `poweroff`
  (measured 2026-12-12: 1466 s off, `mode=cold type=acpi`, no panic) comes back only on that
  alarm: `pi-rtc arm --secs 180` before it, `pi-rtc s5-report` compares the boot epoch with the
  armed second so an S5 probe lands as a measurement instead of a guess.
- `pi-boot status` exit 1 lists problems; `--json` for the full measurement.
- `pi-boot forensics` (`--json`) answers "did the previous boot end cleanly"; `--ack` clears the
  block after a session has read `forensics/last-crash.md`.
- `pi-ring show -n 60` is the last half hour of machine state; on a freeze this is the only
  temperature/PSI record that exists.
- `pi-boot watchdog` is the failure half; never make it alarm on a healthy boot.
- `events/boot.jsonl` is the boot history; `updates/update.jsonl` holds marker/apply events.
- `pi-done events --unseen` — an interrupted job stays red until a session reads it; that is the
  intended "unread failure is a failure" rule, not a bug.
- `pi-preflight boot` fails when the ledger has no entry for a boot older than 15 min, i.e. when
  the reporter itself silently stopped.

## Capture across a reset (no pstore on this firmware)

`pi-netconsole-tun start|stop|status` loads netconsole over a TUN device and drains printk to a
fsynced file (`forensics/netconsole-*.log`), so a hang that ends in a watchdog reset still leaves
the lines that led to it; `pi-netconsole-tun-cap` is the helper it execs to own the TUN listener.
Arm it only while a probe runs — it is a capture path, not a service — and read the file's
uptime-prefixed tail after the boot the reset produced.

## What a reboot does NOT fix

A green boot says nothing about the harness: `pi-review`, `pi-tool check`, the agenda's due set
and any failing preflight check are still what they were. Verify the thing you changed on the
far side, then run the suite — a boot is one check, not the check.
