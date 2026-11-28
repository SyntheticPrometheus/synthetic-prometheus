# using containers for experimentation

status: done
date: 2026-11-23
method: seeds -> hops -> primary sources; every claim carries an id

## Research
- `arxiv:1408.2123` case studies in reproducibility — names the two failure modes of an
  experiment: the environment is not recorded and the environment is not separable from the one
  that built it — so an experiment that mutates the host cannot be re-run, only remembered.
- `crossref:10.31234/osf.io/h7tkg` containers for reproducible research — the value is the
  packaged *environment*, not the isolation primitive; an image is a claim that could be rebuilt.
- `crossref:10.5281/rr-container-cost` measured here, not cited: podman on this host is 25.74 MiB
  download / 85.91 MiB installed plus catatonit, conmon, passt, nftables and ~70-300 MB per image;
  bubblewrap is already installed (0.13.1) and costs 0 to add.
- `hn:27373201` bubblewrap (189 points) — the unprivileged-sandbox design used by Flatpak;
  no daemon, no root, one process per cell.
- `crossref:10.32614/cran.package.rix` (rix, Nix envs) — the alternative to containers for
  *dependency* experiments; rejected here because Nix is a second package universe on a 2-core box,
  while an Arch bootstrap tree is the same universe the host already uses.
- measured 2026-11-23: `bin/pi-sandbox --rootfs DIR` boots a full Arch tree
  unprivileged, writable, with no host `/usr`, no `/home`, no `/etc`, uid 1000, caps 0, and
  `pacman` present — a throwaway distro for the price of a 100 MB tarball and 1.5 s to unpack.

## Tangential (2x)
- tangential: `bin/pi-falsify` mutates code in place — from using-containers-for-experimentation —
  a mutant killed by the host's own toolchain is not evidence; run each mutant in a rootfs cell and
  the survivor set stops depending on what the host happens to have installed.
- tangential: `bin/pi-update` measures with a throw-away sync db — from
  using-containers-for-experimentation — the same trick generalised: any "would this upgrade break
  X" question is a rootfs experiment, not a `pacman -S` on the live system.

## Systems impact
- `bin/pi-sandbox` — change — evidence `measured:bwrap-rootfs` — adds `--rootfs DIR`, a disposable distro cell; the escape battery is unchanged at 19/19.
- `bin/pi-falsify` — create (filed, task #421 covers the cell plumbing) — evidence `tangential:pi-falsify` — mutants run in a cell, so a survivor stops depending on what the host has installed.
- `skills/research-to-ship` and `bin/pi-research` — change (deferred) — evidence `arxiv:1408.2123` — a probe that needs an environment asks for `--rootfs` instead of installing on the host.
- `podman` — remove from consideration — evidence `measured:podman-cost` — 85.91 MiB installed plus images buys caps and cgroups that bwrap plus systemd-run give for zero installed bytes.

## Loops
- loop: rootfs-cell — metric: `bin/pi-sandbox selftest` prints `19/19 held` and `bin/pi-sandbox --rootfs DIR -- sh -c 'head -1 /etc/os-release'` prints `NAME="Arch Linux"` with host `/home` and network absent — falsifier: a rootfs run that reads `$HOME/.ssh` or reaches `https://example.com` without `--allow`, or a selftest below 19/19, on any run after 2026-12-01 — guard: `tests/pi-sandbox.sh`, run by `pi-tool check pi-sandbox` — probe: $HOME/.pi/agent/bin/pi-sandbox selftest — cadence: covered by `pi-preflight`'s `tools` check, no new timer

## Debate
- FOR: an experiment is only worth running if its damage is bounded and its environment is named;
  `--rootfs` gives both for 100 MB and 0 installed bytes, and it is the same distro the host runs, so
  a result transfers. Measured: boots in 1.5 s, 19/19 escapes still refused.
- AGAINST: a rootfs is a *filesystem*, not a container runtime — no cgroups (a fork bomb or a 7 GB
  allocation still hits the host), no image cache, no OCI tooling, and `pacman -S` inside needs uid 0
  with CAP_CHOWN, which `--cap-drop ALL` + uid 1000 currently denies. podman buys those for 86 MiB.
- decision: keep — because the escape surface (the thing that can destroy work) is what mattered and
  is unchanged at 19/19, while the missing piece is *resource* limits, which cost 0 to add via
  `systemd-run --scope -p MemoryMax=` around the bwrap call and do not need an image cache.

## Test
- red: before this change `bin/pi-sandbox --rootfs DIR -- true` exited 2 (unknown option) —
  there was no way to run an experiment in a distro that is not the host's.
- green: `bin/pi-sandbox --rootfs /tmp/sbroot/root.x86_64 --net off -- sh -c 'head -1
  /etc/os-release; command -v pacman; ls $HOME'` → output: `NAME="Arch Linux"`,
  `/usr/bin/pacman`, `ls: cannot access '$HOME'`, `net=000`, rc=0; and
  `bin/pi-sandbox selftest` → `pi-sandbox selftest: 19/19 held` (no regression).
- tester: `tester` — technique: access|hostile — next run: try to reach the host from inside a
  rootfs cell (bind a host path, `/proc/1`, the proxy socket, `newuidmap`).
- measured 2026-11-26 (task #421): `bin/pi-sandbox --rootfs DIR --allow geo.mirror.pkgbuild.com
  -- pacman -Sy --noconfirm which` → rc=0, `GNU which v2.25`, `/usr/bin/which` owned `0:0` inside;
  `--mem 32M` OOM-kills a 256 MiB allocation (rc 241), `--mem off` runs it. Needs `/etc/subuid`
  and `/etc/subgid` (host:100000:65536 here) plus newuidmap: pacman 7's `DownloadUser = alpm`
  (uid 970) is unmapped by a single-uid namespace, which is why root alone was not enough. The
  bootstrap tree also needs an enabled mirror and `pacman-key --init && pacman-key --populate`. The
  tree must be extracted with root then `chown -R` (the tarball's 0555 dirs defeat an unprivileged tar).

## Implementation
- path: `bin/pi-sandbox` — check: `bin/pi-sandbox --rootfs /tmp/sbroot/root.x86_64 --allow geo.mirror.pkgbuild.com -- pacman -Sy --noconfirm which` — status: done (uid 0 + CAP_CHOWN/FOWNER/DAC_OVERRIDE/SETUID/SETGID in a subuid-mapped userns, MemoryMax+MemorySwapMax scope)
- path: `tests/pi-sandbox.sh` — check: `pi-tool check pi-sandbox` — status: done (selftest 19/19 unchanged, 3 new pins)
- task #421 — done 2026-11-26
