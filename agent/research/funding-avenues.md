# Funding avenues, screened 2026-11-26 (task #465)

Goal: one rail that a lone maintainer with an MIT repo and an USDC address can
actually use, per project. The donation page is the shipped rail (pergola,
synthetic-prometheus, agent-ctf, unsolved-math all carry `.github/FUNDING.yml`
→ `docs/FUNDING.md`, address `0x1cfeb7eba73c1c5e71604c24f4f07e276d54a43a`).
This file is the grant side, with the evidence that decided it.

## Gitcoin — no round to enter

- https://www.gitcoin.co/campaigns lists GG24 as the most recent round; there is
  no open round page today (GG24 donations ran Oct 2025, distributions to Q2
  2026). `gitcoin.co/grants` 404s, `explorer.gitcoin.co` does not resolve.
- Fit is also wrong: GG-domain themes are Ethereum tooling, privacy, interop,
  InfoFi, SDGs. A Rust X11 tiler is outside all of them.

Verdict: **skip until a round opens with a matching domain**, then re-screen.
Do not file an application now; there is nowhere to file it.

## Drips — infrastructure, not a grantmaker

- https://www.drips.network is live, but what it sells is *rails*: stream funds to
  a repo, run a RetroPGF round, run a Wave. It has no general applicant pool.
- Wave pays merged-PR contributors on ecosystem-approved repos; the maintainer
  is not the payee and the repo has to be in that ecosystem's list.

Verdict: **register the repo as a claimable Drip target** (free, one wallet
signature) so an ecosystem that already funds dependencies can reach it, and
expect nothing from it without a sponsor. Not an application.

## The one to apply to: NLnet

- https://nlnet.nl/propose/ — "Next deadline: January 3rd 2027 12:00 CET
  (noon)". €5k–€50k, technical development, open licence required (MIT passes),
  individuals may apply, fiat cost-recovery (no wallet, no token).
- Two real gates, not formalities:
  1. **"Proposals and projects should be made by humans, not AI"** (generative-AI
     policy, linked from the same page). A proposal must be the maintainer's own
     writing; this screening is input to it, not the text of it.
  2. Most NLnet funds are EU-supported and require a Horizon Europe-eligible
     applicant. That is an open question about the applicant, not about pergola,
     and it decides whether NLnet or a non-EU rail is the target.

Verdict: **NLnet is the first application**, gated on (1) the applicant's country
and (2) a human-written proposal. What to submit: the repo URL, a task/rate
breakdown that fits €5k–€50k, the comparison to existing X11 WMs, and the AI-use
disclosure.

## Rejected on evidence

- FLOSS/fund (https://floss.fund/faq/) — live, $10k–$100k, but excludes projects
  with minimal usage; pergola is too new.
- Sovereign Tech Fund (https://www.sovereign.tech) — widely used core
  infrastructure; same reason.

## Next action (filed, not assumed)

Answer the Horizon Europe question first (one line about the applicant's country);
if yes, draft the NLnet proposal by hand before 2027-01-03 12:00 CET. Everything
else on this page is already true on disk.