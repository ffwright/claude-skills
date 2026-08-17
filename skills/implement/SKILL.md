---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets.

Use /tdd where possible, at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, use /pre-review to review the work. <!-- HOUSE OVERLAY: was /code-review, now merged into /pre-review -->

Commit your work to the current branch.

<!-- HOUSE OVERLAY (Ffinlo) — see ADR 0007 in planning-repo. Re-apply after an upstream refresh. -->

## House rules (back-office programme)

**Tickets live in `tracker/`.** Read `docs/agents/issue-tracker.md` in
`planning-repo`, not `.scratch/`. Claim before working: set
`Status: claimed` and save *first*, so a concurrent session skips it.

**Run in the right repo.** Implementation happens in the sibling repo under
`~/Documents/os_plan/`; the ticket and contracts live in the meta repo. If the
slice touches a seam, read the governing file in `docs/contracts/` before
writing code — and change both sides or neither.

**Feedback loops are already built.** Prefer the per-domain `just` recipes over
hand-rolled curl: `just uw customer 12345`, `just uw smoke 12345`. They are
idempotent dev-only calls with pre-baked actor headers, safe to run freely —
**invoke them yourself** rather than asking the user to. Use Traefik
`*.localhost` URLs (`backoffice.localhost`), never raw ports.

**VCS.** GitButler (`but`) for all writes via `/gitbutler` — except in
`planning-repo`, which is plain `git`. One branch per session per repo.
Verify what's actually staged before pushing (`but status -fv`, then
`git show --stat`); hunks get dropped silently otherwise.

**Close-out order.** `/pre-review` **before** opening the PR — it is the house
gate and it absorbed upstream's `/code-review`, so it checks Spec (against the
tracker issue), Standards, and Correctness in one pass. Pass it the ticket path
so the Spec axis can run: `/pre-review --spec tracker/<effort>/issues/NN-*.md`.
Then `/pr` for the description. You **cannot** merge from Bash
(classifier-blocked) — hand the user a `!` curl block.

**Merged is not done.** On merge, update the ticket's `Status:` and `Deploy:`
lines. If it is merged and not live, it belongs in `tracker/deploy-ledger/`.
Never report a ticket `done` while `Deploy:` shows an undeployed environment.
