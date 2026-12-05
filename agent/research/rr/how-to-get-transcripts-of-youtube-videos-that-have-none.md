# how to get transcripts of YouTube videos that have none

status: done
date: 2026-11-30
method: seeds -> hops -> primary sources + measured on this host; every claim carries an id

## Research
Round 0 (frame). The decision this flips: whether "I can't find a transcript for this video" is a
dead end or a 2-minute local job. The number that flips it: seconds of wall clock from URL to text
for a video with no caption track, on this CPU, with the network available. Today it is ~9 s when a
caption track exists and there is no answer at all when it does not, because this tree had no
transcript path (`which yt-dlp whisper-cli` -> empty, measured 2026-11-30).

- `github:yt-dlp/yt-dlp` — yt-dlp 2026.11.23 in Arch `extra`; lists and downloads both `subtitles`
  (uploader tracks) and `automatic_captions` (YouTube ASR), in vtt/srv3/json3 — so "no transcript"
  is usually a *client* failure, not an absent track: the timedtext endpoint needs the
  innertube player response. yt-dlp on this host solves YouTube's JS challenge with deno
  (`[jsc:deno] Solving JS challenges using deno`, seen in every extraction here) and downloaded
  both track kinds with no cookie or po_token. — bears on us: rung 1/2 are free, no ASR needed.
- `measured:2026-11-30/jNQXAC9IVRw` — manual track present: 9.7 s wall, 3 prose lines, clean text
  (`method=manual-captions`).
- `measured:2026-11-30/nqy_hYDI0As` — 0 manual tracks, 157 automatic ones: 17.8 s wall for a 69 s
  video (`method=auto-captions`); auto text is usable but rolling-duplicated, so it must be
  de-rolled (`_overlap()` drops the repeated tail of the previous cue).
- `measured:2026-11-30/caption-density` — 12 of 12 sampled "home video" search hits had 157+
  automatic caption tracks; the three with **zero** tracks were logo/ident videos with no speech.
  Claim: YouTube auto-captions nearly every video that has speech, so the real gap is (a) a client
  that cannot see the track, (b) videos with no speech, (c) age/members-gated ones. ASR is the
  fallback for (b) and for anything YouTube's ASR mangles or refuses.
- `github:ggml-org/whisper.cpp` — Arch `extra` ships `whisper-cpp` 1.9.5 with `whisper-cli`,
  `parakeet-cli`, `whisper-server`; **no models** (`pacman -Ql whisper-cpp | grep ggml` -> nothing),
  so the model is a 142 MB download (`ggerganov/whisper.cpp` on HF, ggml-base.en.bin, HTTP 200).
- `measured:2026-11-30/jNQXAC9IVRw-asr` — same 19 s clip through Whisper base.en: 4.5 s wall once
  the wav is cached (2.5 s of audio per second of CPU at 3 threads), words right, "trunks" ->
  "fums" (2005 microphone, base.en). ASR is viable, not exact.
- `measured:2026-11-30/tG-pqInxWz8` — an 11.6 min talk (696 s) forced through ASR end to end —
  audio download, ffmpeg to 16 kHz mono, whisper base.en at 3 threads — took **105.9 s wall**
  (2.55 CPU cores busy), i.e. **6.6x faster than real time**: a 1 h talk is ~9 min, 961 bytes of
  text. So base.en is a foreground job for anything under ~30 min on this Ivy Bridge (no AVX2),
  and `--max-seconds N` exists for sampling a long one, not because the full run is impractical.
- `measured:2026-11-30/no-speech` — a logo video with zero tracks transcribed to `[MUSIC PLAYING]`
  and exit 0: ASR on a speechless video yields non-empty garbage, so the method is always printed
  (`method=local-asr:base.en`) and never presented as a caption track.

## Tangential (2x)
- tangential: faster local ASR (parakeet-tdt / whisper-server warm model) — from how-to-get-transcripts-of-youtube-videos-that-have-none — the same package ships `parakeet-cli`, and a resident `whisper-server` removes per-call model load; if parakeet is 5-10x faster it makes 1 h talks a foreground job and shrinks `bin/local-batch`'s audio workload.
- tangential: pi-web / research ingestion — from how-to-get-transcripts-of-youtube-videos-that-have-none — `bin/pi-research` and `skills/deep-research` can only cite pages, not talks; a transcript command turns every conference talk into citable text and would let the `deep-research` ladder include video evidence it currently skips.
- tangential: caption-client rot (po_token / deno JSC) — from how-to-get-transcripts-of-youtube-videos-that-have-none — the whole rung-1 path depends on yt-dlp's JS-challenge solver and a fresh extractor; a stale yt-dlp silently degrades to "no captions", which is exactly the failure being researched, so the weekly `updates` row matters here.
- tangential: mobile/disk cost of cached wavs — from how-to-get-transcripts-of-youtube-videos-that-have-none — every ASR run leaves a 16 kHz wav (~1.9 MB/min) in `~/.cache/pi-transcript`; `bin/pi-tmp` does not reap `~/.cache`, so this is a new growth path.

## Systems impact
- `bin/pi-transcript` — create — evidence `github:yt-dlp/yt-dlp`, `github:ggml-org/whisper.cpp`,
  `measured:2026-11-30/nqy_hYDI0As` — one command: manual subs -> auto captions -> local ASR, with
  the rung printed. Measured 9.7 s / 17.8 s / ~real-time.
- `tests/pi-transcript.sh` — create — evidence `measured:2026-11-30/test` — offline pin for id
  parsing, vtt de-rolling, paragraph gaps, empty input and the missing-model exit; runs twice by
  `pi-tool check` with identical output.
- `pacman` packages `yt-dlp`, `whisper-cpp` — change (installed) — evidence `pacman -Si` — the
  capability itself; both in `extra`, so `pi-update` keeps them current (no AUR, no new repo).
- `~/.local/share/whisper-models/ggml-base.en.bin` — create — evidence `measured:2026-11-30/asr` —
  142 MB, one model, no service; the tool refuses loudly when it is absent.
- `research/rr/manifest.json` — change (this digest) — gate `bin/pi-research check`.

## Loops
- loop: transcript-method-truthfulness — metric: every run prints `method=manual-captions|auto-captions|local-asr:<model>` (`bin/pi-transcript <url> --json | jq -r .method`) — falsifier: a run whose printed method does not match the artifact (a `local-asr` line presented as a caption track), or a no-caption video that exits 0 with empty text — guard: `tests/pi-transcript.sh` (missing model -> exit 2, empty vtt -> 0 cues) run by `pi-tool check` and blocked on by `pi-preflight`; probe: pi-tool check pi-transcript — cadence: none, the tool is on-demand; a rotted yt-dlp shows up as a new rung, which is the point. The pinned test is what runs.

## Debate
- FOR: no caption track is exactly the case where a transcript is worth most (talks, lectures,
  one-off recordings), and the fallback costs nothing at rest: two `extra` packages and one 142 MB
  model, no daemon, no key, no per-minute bill; measured 9.7 s for the common case and a working
  local path for the rare one, offline after the audio is fetched.
- AGAINST: the ASR rung is only approximately right ("trunks" -> "fums"), so a 1 h talk produces a
  file you must proofread, and on a speechless video it produces `[MUSIC PLAYING]` and exits 0 — a
  plausible-looking wrong answer; it also keeps a 142 MB model and a per-video wav cache on disk. It also adds a new
  `~/.cache` growth path no reaper covers.
- decision: keep — because 12/12 sampled videos with speech already had an automatic track (the fast
  rung answers almost everything), the ASR rung is the only path for the rest, and both risks are
  answered in code: `method` is printed on every run and the model/wav cache is per-video under
  `~/.cache/pi-transcript`.

## Test
- red: before this change, `bin/pi-transcript` did not exist and `which yt-dlp whisper-cli` printed
  nothing — no path at all for a video without captions. green: `tests/pi-transcript.sh` ->
  `fail=0`, 7 ok lines; `bin/pi-tool check pi-transcript` -> `ok pi-transcript` (twice, diffed);
  live: `bin/pi-transcript jNQXAC9IVRw` -> 3 prose lines `method=manual-captions`,
  `bin/pi-transcript nqy_hYDI0As` -> `method=auto-captions`,
  `bin/pi-transcript 7q6iL4gbHGA` -> `method=local-asr:base.en` (`[MUSIC PLAYING]`),
  `bin/pi-transcript jNQXAC9IVRw --asr --max-seconds 6` -> ASR text in 6.8 s.
- tester: `tester` — technique: hostile (empty vtt, non-YouTube URL, missing model dir) — the two
  defects it caught are in the code that shipped: the rolling-caption duplicator
  (`in front of the elephants` printed twice) and a `.with_suffix()` that wrote `*.txt` where
  whisper-cli wrote `*.whisper.txt` (a silent "no text"). Both were found by the pinned test, not by
  reading.

## Implementation
- path: `bin/pi-transcript` — check: `bin/pi-transcript jNQXAC9IVRw && tests/pi-transcript.sh` — status: done
- path: `tests/pi-transcript.sh` — check: `bin/pi-tool check pi-transcript` — status: done
