---
name: review-pr
version: 2.0.0
description: "Review a TEAMMATE's open Bitbucket PR end-to-end and post the review. Default is a rigorous three-axis pass — Spec (does it do what its ticket asked?), Standards (CLAUDE.md + smell baseline), Correctness (bugs, history, prior-PR comments) — with adversarial verification of every finding before it reaches the author, then a house-style comment, PR tasks for gating findings, and request-changes on a blocker. `--workflow` falls back to the single built-in code-review delegation. Bitbucket (not GitHub), your-workspace workspace. Triggers on 'review PR #N', 'review <teammate>'s PR', 'post a review on that PR', 'formally review this PR', 'request changes on the PR'. NOT for your own branch (use /pre-review)."
---

# review-pr — review a teammate's Bitbucket PR and post it

Reviewing someone else's open PR is a different job from checking your own diff:
the findings have to reach the author as an actionable, gate-bearing review — a
comment for context, **PR tasks for the things that must change**, and a
**request-changes** status when there's a blocker. This skill runs the review and
lands all of that.

**Two things make this harder than `/pre-review`, and both raise the bar:**

1. **A wrong finding costs trust.** On your own diff a false positive wastes a
   minute; on a teammate's PR it damages your credibility as a reviewer and wastes
   theirs. So every finding is **adversarially verified** before it is posted.
2. **You don't own the intent.** The spec lives in *their* Jira ticket or the PR
   description, not your tracker — so the Spec axis has to go find it, and must
   not invent requirements from the diff.

Full Bitbucket API recipes: `~/.claude/skills/shared/bitbucket-pr-api.md` — read it.

**Not this skill:**
- Your own branch, pre- or post-PR → `/pre-review`.
- A GitHub PR → the built-in `/review`.

## Invocation

```
/review-pr <pr-number | source-branch>   — full three-axis review, then (after a confirm) post
/review-pr <pr> --workflow               — ESCAPE HATCH: the old single built-in-workflow pass
/review-pr <pr> --effort xhigh           — review depth: low|medium|high|xhigh|max (default high)
/review-pr <pr> --spec <KEY|path>        — name the ticket explicitly (else auto-detected)
/review-pr <pr> --no-spec                — skip the Spec axis (no discoverable ticket, or a pure chore)
/review-pr <pr> --dry-run                — review + draft the comment/tasks, show them, post nothing
/review-pr <pr> --repo <slug>            — target a repo other than the cwd's origin
```

Posting is **outward-facing** — always show the drafted comment, tasks, and status
change and get one yes before sending. `--dry-run` never posts.

### When to use the `--workflow` escape hatch

The old path: one delegation to the built-in `code-review` workflow, tier, post.
Cheaper and faster, and still verified — it just doesn't fan out by axis. Reach for
it when:

- the PR is **small and single-purpose** (a config bump, a copy fix, one function),
- there's **no discoverable ticket**, so the Spec axis would no-op anyway,
- you're **time-boxed** and want the review landed now,
- or the full pass already ran and you're **re-reviewing a small follow-up push**.

Default to the full pass for anything touching money, auth, migrations, a wire
contract between repos, or more than a handful of files. Say which mode you ran in
the report — never silently downgrade.

## Step 1 — Resolve the PR

```bash
WS=your-workspace
REPO=${REPO:-$(git remote get-url origin | sed -E 's#.*[:/]your-workspace/##; s/\.git$//')}
API="https://api.bitbucket.org/2.0/repositories/$WS/$REPO/pullrequests"
```

Given a number, fetch it; given a branch, resolve via `?q=source.branch.name=...`.
Capture: `id`, `title`, `description`, `author.display_name`,
`source`/`destination.branch.name`, `state`. If it's not `OPEN`, stop and tell the
user (already merged/declined). Fetch the branches read-only — **do not check out**
(safe in a GitButler workspace):

```bash
git -C <repo> fetch origin <dest> <source>
DIFF="git -C <repo> diff origin/<dest>...origin/<source>"   # three dots
COMMITS="git -C <repo> log origin/<dest>..origin/<source> --oneline"
```

Confirm the diff is non-empty before spawning anything.

## Step 2 — Find the intent (the Spec axis's input)

Teammates track work in **Jira**, not our local `tracker/` — so look there, in
order, stopping at the first hit:

1. `--spec <KEY|path>` if given.
2. A Jira key (`[A-Z]{2,6}-\d+`) in the **PR title**, the **source branch name**,
   or the **commit messages** → fetch it via the Atlassian MCP
   (`getJiraIssue`), including its description and acceptance criteria.
3. The **PR description itself**, if it states intent beyond a title (many
   teammates write the requirement there).
4. A linked spec in the repo (`docs/`, `specs/`) matching the branch or feature.
5. For a cross-repo change, the governing file in `planning-repo/docs/contracts/`.

If none of these yield intent, the Spec axis is **skipped and reported as
skipped** — never silently dropped, and **never** reconstruct requirements from
the diff (that just tells you the diff does what the diff does). `--no-spec`
suppresses the search.

Also gather, in parallel: the relevant `CLAUDE.md` files for the directories the
diff touches, and the repo's other standards sources (`CONTRIBUTING.md`, and
`CONTEXT.md` for domain vocabulary).

## Step 3 — Fan out the review (three axes, parallel)

Skip this whole step on `--workflow` (go to Step 3-alt). Launch in a single message
so they run concurrently; give every agent the repo path, the diff command, and the
CLAUDE.md list. Each returns findings with **file:line, what's wrong, and why it
was flagged**.

- **Spec agent** — paste the ticket/PR-description text in full. Brief: report
  (a) requirements or acceptance criteria **missing or partial**; (b) behaviour
  **not asked for** (scope creep); (c) requirements implemented but **wrong**.
  Quote the ticket line for each. If a `docs/contracts/` file governs the wire
  shape, check the diff honours it. Under 400 words.
- **Standards agent** — audit against the CLAUDE.md files (quote the rule; only
  flag what they actually state), plus the Fowler smell baseline below. A
  documented repo standard **overrides** the baseline; every smell is a
  **judgement call**, never a hard violation. Skip what tooling enforces.
- **Correctness agent** — read the diff and minimum surrounding code. Real,
  impactful defects: logic errors, null/undefined, off-by-one, races, resource
  leaks, wrong async, security. Large bugs only.
- **History agent** *(skip for trivial diffs)* — `git blame` / `git log -p` the
  modified regions for reverted fixes, reintroduced bugs, invariants added earlier.
- **Prior-PR agent** *(skip for trivial diffs)* — recent merged PRs on these files;
  do reviewer comments there apply here too? Read-only Bitbucket API. "No data" is
  an acceptable result.

<smell-baseline>
Fowler, _Refactoring_ ch.3. *what it is* → *how to fix*.

- **Mysterious Name** — name doesn't reveal what it does or holds. → rename; if no honest name comes, the design's murky.
- **Duplicated Code** — same logic shape in more than one hunk or file. → extract, call from both.
- **Feature Envy** — a method reaching into another object's data more than its own. → move it onto the data it envies.
- **Data Clumps** — the same few fields/params keep travelling together. → bundle into one type.
- **Primitive Obsession** — a primitive standing in for a domain concept. → give the concept its own small type.
- **Repeated Switches** — the same switch/if-cascade on the same type recurs. → polymorphism, or one shared map.
- **Shotgun Surgery** — one logical change forces scattered edits. → gather what changes together.
- **Divergent Change** — one module edited for several unrelated reasons. → split by reason.
- **Speculative Generality** — abstraction for needs the spec doesn't have. → delete; inline back.
- **Message Chains** — long `a.b().c().d()` the caller shouldn't depend on. → hide the walk behind one method.
- **Middle Man** — mostly just delegates onward. → cut it, call the real target.
- **Refused Bequest** — ignores/overrides most of what it inherits. → composition over inheritance.
</smell-baseline>

### Step 3-alt — `--workflow` escape hatch

Delegate finding-generation to the built-in **code-review workflow**, read-only
(this skill owns all Bitbucket writes):

```
Workflow({ name: "code-review",
  args: "<effort> Review Bitbucket PR #<id> in <repo>. Diff range origin/<dest>...origin/<source>; review read-only via `git -C <repo> diff origin/<dest>...origin/<source>`, do not check out. Report findings; do NOT post." })
```

Wait for the task notification, then read the **full output file** (results
truncate in the notification). Its findings already carry a verify pass — go
straight to Step 5, and label the review "single-pass (--workflow)".

## Step 4 — Adversarially verify every finding

**This is the step that earns the right to post on someone else's PR.** Do not
skip it, and do not let a finder's own confidence stand in for it.

For each candidate finding, spawn an independent verifier
(`model: sonnet`) prompted to **refute** it:

> Try to refute this finding: `<finding>`. You have the diff at `<range>` and the
> repo. Is it real, introduced *by this diff* (not pre-existing), and would it
> actually bite? **Default to refuted=true if uncertain.** Return
> `{refuted, reasoning, corrected_severity}`.

- **Drop anything refuted.** For findings where being wrong is expensive — a
  blocker-tier claim, or anything you'd request changes over — use **three**
  verifiers with distinct lenses (correctness / does-it-actually-reproduce /
  is-it-pre-existing) and keep it only if ≥2 say real.
- Keep a note of what was refuted. Saying "also checked and cleared: X" in the
  comment shows rigour and saves the author wondering.
- **Pre-existing issues are refuted by definition** — this PR is not the place to
  raise them. Mention separately at most, never as a task.

## Step 5 — Tier the survivors

Map axis + severity onto the house tiers. **The mapping matters** — it's what
keeps the gate meaningful:

| Tier | What earns it |
|---|---|
| **blocker** | Correctness/security that can lose data, corrupt state, or break prod. A **missing or wrongly-implemented spec requirement** central to the ticket. A wire-contract violation that breaks the other side. |
| **should-fix** | A real defect with lower blast radius. A CLAUDE.md rule the diff actually breaks. Partial spec coverage on a secondary requirement. |
| **minor / your call** | Edge cases, plausible-but-rare, scope creep that's harmless, judgement calls. |
| **cleanup (non-blocking)** | DRY, simplification, test quality, **and every smell-baseline finding**. |

**A Fowler smell is never a blocker on someone else's PR.** Smells are judgement
calls about shape; gating a colleague's work on one is a misuse of the tier. Same
for anything a linter would catch, and anything the ticket lists as out of scope
or a named follow-up.

## Step 6 — Synthesise the review comment (house style)

One top-level markdown comment, matching how the team reviews (see recent reviewer
comments on merged PRs). Lead positive, then gate items, then the rest:

```
**Review — <ticket / feature>**

<one honest sentence of what's good — tests, structure, the tricky bit handled well>.

**Blocker (N)** / **Should-fix (N)** / **Minor / your call (N)** / **Cleanup (non-blocking)**
  <each: **<file>:<line>** — the defect, the failure it causes, a suggested direction>

<optional: "Also checked and cleared: …" for refuted items, so the author isn't left wondering>
```

Where a finding came from the Spec axis, **quote the acceptance criterion** — "the
ticket asks for X, this does Y" is far more actionable, and far harder to argue
with, than an assertion of wrongness.

`file:line` on every finding (clickable). It posts **under the user's name**, so it
must read in *their* voice — terse, direct, factual. **No emoji. No "Thanks
<name>" / performative direct-address. No "Generated with Claude Code" trailer.**
State what was checked and the verdict; don't perform warmth or gatekeep.
Direct ≠ chummy — lead with what's good in one plain sentence, then the findings,
then the verdict (e.g. end on "Approving." / "One blocker below.").

If the Spec axis was skipped, say so in one clause ("no ticket linked, so reviewed
on standards and correctness only") — the author may know where the spec is.

## Step 7 — Post (after the user's yes; skip on `--dry-run`)

In this order (recipes in the shared reference):

1. **Post the comment** → capture its returned `id`.
2. **Create a PR task per gating finding** (blocker + should-fix), anchored to that
   comment via `{"comment":{"id":<comment_id>}}`. Task text is a standalone
   instruction: `"<tier> — <file>:<line>: <what to do>"`. **Do not** task minor /
   cleanup findings — that dilutes the gate.
3. **Set status:** if there's ≥1 blocker, `POST .../request-changes`. If the review
   is genuinely clean and the user asked to approve, `POST .../approve` — otherwise
   leave the status alone (approving is the human's call).

## Step 8 — Report back

Give the user: **which mode ran** (three-axis or `--workflow`), the per-axis
verdict, the PR link, the comment id, the task ids + one-line subjects, the status
set (`changes_requested` / none / approved), and how many candidate findings were
**refuted** in Step 4 (that number is a quality signal — a pass where nothing was
refuted deserves a second look at the verifiers). Then offer next steps: task the
minors too, review a stacked follow-up PR, or draft fixes — though fixes are the
author's to make unless asked.

## Guardrails

- **Verify the findings against the code yourself** before posting — spot-check
  the top finding even after the adversarial pass. A review that cites a defect
  that isn't real damages trust.
- **Axes are reported separately, never reranked into one list.** Clean standards
  don't mean the PR does what the ticket asked.
- **One confirmation** for the whole batch is fine; don't ask per-call.
- **Read-only on their branches** — fetch, never check out.
- **Never** print the token / `~/.netrc`; a blanket 401 = expired/wrong-app token
  (Jira-app tokens 401 on Bitbucket).
- Requesting-changes and tasks both notify the author — that's the point, but it's
  why the confirm gate is non-negotiable.
- **PR authors and commenters are real teammates**, not personas to
  coach. Review the code, not the person; no praise-sandwiching, no lecturing.
