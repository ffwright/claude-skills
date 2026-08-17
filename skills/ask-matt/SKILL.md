---
name: ask-matt
description: "Router over Ffinlo's skills — ask which skill or flow fits the situation. Adapted from mattpocock/skills for the back-office programme: multi-repo slices, the tracker/ ledger, GitButler, Bitbucket PRs, Jira as escape hatch. Use when unsure which skill to reach for, when starting a piece of work, or on 'which skill', 'what should I use', 'ask matt', 'where do I start'."
---

# Ask Matt (Ffinlo's cut)

You don't remember every skill, so ask. This routes over **both** Matt Pocock's
upstream skills and Ffinlo's own — the homegrown ones are load-bearing here and
usually win at the edges of the flow (VCS, PRs, deploys, Jira).

A **flow** is a path through the skills. One **main flow** runs idea → shipped →
**deployed**; on-ramps merge onto it; some skills are standalone.

> **House context.** Work spans sibling repos under `~/Documents/os_plan/`.
> `planning-repo` is the map room (programme `CONTEXT.md`, `docs/adr/`,
> `docs/contracts/`, `tracker/`). Every other repo is one bounded context.
> Read `docs/agents/domain.md` there. VCS is GitButler (`but`) **everywhere
> except `planning-repo`, which is plain git**.

## The main flow: idea → deployed

1. **`/grill-with-docs`** — sharpen the idea by interview, leaving a paper trail
   in `CONTEXT.md` + ADRs. Start here for anything touching a codebase. This is
   the most-used entry point in practice, and rightly so.
   - No codebase / not repo-shaped (a commercial ruling, a steerco framing, a
     process) → **`/grilling`** or **`/grill-me`** (stateless, saves nothing).
   - **House rule that matters more here than upstream:** a cross-repo change is
     a **contract** change. Before grilling ends, name the file in
     `docs/contracts/` that governs the wire shape — or record that a new one is
     needed. Changing one side of a seam without the other is this programme's
     most common break.

2. **Need a runnable answer?** (does this state model work, what should this look
   like) → **`/handoff`** out, fresh session, **`/prototype`**, `/handoff` back.
   Prototypes here live on a `*-proto` branch and are committed, not deleted —
   see the sharer-curves and sharer-pot-funding prototypes for the pattern.

3. **Multi-session build?**
   - **Yes** → **`/to-spec`** → **`/to-tickets`**. Tickets land in
     **`tracker/<effort>/issues/NN-*.md`** in the meta repo (**not** `.scratch/`
     — read `docs/agents/issue-tracker.md`). Then **`/implement`** per ticket,
     clearing context between each.
   - **No** → **`/implement`** here in the same window.

   Keep steps 1–3 in **one unbroken context window**. If it's filling before
   `/to-tickets`, `/handoff` rather than push on degraded.

4. **Before the PR — `/pre-review`.** The house gate; run it every time, before
   the PR goes up. It is the **merge** of the old `/pre-review` and upstream's
   `/code-review` (v2.0.0), so there is one review skill for your own code, not
   two. Three axes, reported separately so none masks another:
   - **Spec** — does this do what the ticket asked? Reads the tracker issue at
     `tracker/<effort>/issues/NN-*.md` (or a Jira key if promoted) and flags
     missing requirements, scope creep, and implemented-but-wrong. **This axis is
     why `/to-spec` and `/to-tickets` earn their keep** — a spec makes the review
     able to check intent, not just quality.
   - **Standards** — CLAUDE.md compliance, the Fowler smell baseline (repo rules
     override it), code-comment adherence.
   - **Correctness** — bug scan, git-history regressions, prior-PR comments.

   Confidence-scored with aggressive false-positive filtering; report to
   `docs/reviews/`; `--post` pushes findings + fix-tasks to the Bitbucket PR.
   Spec findings are kept at a lower bar (≥70, scoring *reality only*) because a
   missing requirement is never a nitpick.

5. **Commit and push — `/gitbutler`.** The single most-used skill here. `but`
   for all writes; consult it before any non-trivial VCS operation. In
   `planning-repo` only, use plain `git`.

6. **Open the PR — `/pr`** to generate the description into `docs/pr/`.
   ⚠️ **Merge/retarget POSTs are classifier-blocked** — you cannot merge from
   Bash. Hand the user a `!` curl block. GET reads and feature-branch pushes are
   fine.

7. **Deployed is done.** Merging is not the end here. Update the ticket's
   `Status:` and `Deploy:` lines; if it's merged and not live it belongs in
   `tracker/deploy-ledger/`. Check
   `grep -rlE "^Status:[[:space:]]*merged" tracker/*/issues/` before saying a
   piece of work is finished. See `docs/agents/triage-labels.md`.

## On-ramps

- **A teammate's PR to review** → **`/review-pr`**. Same three axes as
  `/pre-review`, but the Spec axis reads **their Jira ticket / PR description**
  (teammates don't use our tracker), and **every finding is adversarially verified
  before posting** — blocker-tier claims need ≥2 of 3 independent verifiers to
  survive, because a false finding on a colleague's PR costs credibility. Posts in
  house voice, tasks the gating findings, requests changes on a blocker.
  **`--workflow`** is the escape hatch to the older single-pass review: use it for
  small single-purpose PRs, when no ticket is discoverable, or when time-boxed.
  A Fowler smell is never a blocker on someone else's work.
  For **your own** branch use `/pre-review`.
- **Something's broken** → **`/diagnosing-bugs`**. Refuses to theorise before it
  has one command that goes red. Reach for the `just <domain>` recipes as the
  feedback loop — `just uw customer 12345`, `just uw smoke 12345` — and run them
  yourself rather than asking the user to.
- **Bugs/requests piling up** → **`/triage`**. Only for issues you *didn't*
  create; `/to-tickets` output is already agent-ready.
- **A huge, foggy effort, too big for one session** → **`/wayfinder`**. Charts a
  map of *decision* tickets at `tracker/<effort>/map.md` and resolves them one
  per session, producing decisions not deliverables. Hands off to `/to-spec`
  when the fog clears. Use for genuinely unbounded work (a new platform
  capability, a commercial model with unknowns), never a well-scoped feature.
  - **`/babysit-sessions`** is the house sibling: once a fan-out *is* specified,
    it drives the dep graph one session at a time with you as the checkpoint.
    Wayfinder finds the way; babysit-sessions walks it. (Still reads
    `session-manifest.yml` for in-flight phases.)
- **Jira hygiene / linking work to epics** → **`/groom-jira`**. Remember Jira is
  a **one-way escape hatch** (ADR 0007): promote deliberately, never
  bulk-reconcile back.

## Codebase health

- **`/improve-codebase-architecture`** — periodic survey for deepening
  opportunities; picking one generates an idea for `/grill-with-docs`.
- **`/codebase-design`** — the deep-module vocabulary (depth, seam, adapter,
  leverage) for designing the chosen one.
- **`/simplify`** — quality-only pass over changed code (reuse, altitude,
  efficiency). Not a bug hunt.

## Vocabulary underneath

- **`/domain-modeling`** — sharpen *domain* language; resolve overloaded terms;
  record hard-to-reverse decisions as ADRs. The programme glossary is
  `planning-repo/CONTEXT.md`; its **Flagged ambiguities** section is the
  tie-breaker when one word means different things in different repos.
- **`/frontend-guardrails`** — React/TS house rules. Load at the start of any
  frontend work or review (SPA is React 19 / TS 6 / Vite 8 / TW4 / Zod 4 /
  TanStack Router / shadcn).
- **`/writing-great-skills`** — how to write or edit a skill well. Read it
  before adding one.

## Crossing sessions

- **`/handoff`** — compact the thread into a file, then open a **fresh** session
  against it. Forks the context.
- **Session handoffs live in `planning-repo/docs/sessions/`** — write the
  brief, don't kick off the work.
- **`/compact`** (built-in) — same conversation, earlier turns summarised. Use at
  phase boundaries, never mid-phase.

## Standalone

- **`/research`** — background agent, primary sources, cited markdown in the
  repo. Feeds the thinking; doesn't replace it.
- **`/tdd`** — red-green-refactor on its own, when you want a behaviour built
  test-first without a full spec. Note the house split: **bun is the package
  manager, vitest needs real Node**.
- **`/resolving-merge-conflicts`** — hunk by hunk, resolved by intent, never
  `--abort`. House addition: resolve PR/main conflicts in a **throwaway plain-git
  worktree**, not in `but`.
- **`/blog-it-notes`** — capture a session note worth remembering.
- Domain-specific report generators: `/wholesale-bespoke-commercials`,
  `/risk-factor-cheatsheet`, `/dataviz` (read before writing *any* chart code).
- Infra plays: `/vpn-bridged-deploy` (VPN partitions the build),
  `/mirror-base-images` (registry rate limits), `/update-config` (settings.json,
  hooks — note: direct edits to `.claude/settings.json` are classifier-blocked;
  render with jq and hand over a `!` cp block).

## Preconditions

- **`/setup-matt-pocock-skills`** configures a repo's tracker + label + doc
  layout. ⚠️ **Do not run it in `planning-repo`** — that config is
  hand-written per ADR 0007 and re-running would clobber it. Use it when
  onboarding a *sibling* repo.

## When the answer is "no skill"

Plenty of work here is a couple of Greps and an edit. Don't route a one-file
change through a five-skill flow. The skills earn their cost on work that
crosses a seam, spans sessions, or ships to production.
