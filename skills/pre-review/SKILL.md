---
name: pre-review
version: 2.0.0
description: "Rigorously review your own change before (or after) opening the PR, on three axes: Spec (does it do what the ticket asked?), Standards (CLAUDE.md + Fowler smell baseline), and Correctness (bugs, git-history, prior-PR comments). Multi-agent parallel lenses with 0-100 confidence scoring and aggressive false-positive filtering. Works on the local branch diff or any fixed point, plain-git or GitButler, writes a report to docs/reviews/, and optionally posts findings to the Bitbucket PR with --post. Triggers on 'pre-review', 'self-review', 'review my change before I open the PR', 'review this diff', 'review since <ref>'."
author: ffinlo
---

# /pre-review — Review your own change on three axes

You are running a rigorous, multi-agent review of the user's **own** work — the
local diff they are about to turn into a pull request, or any fixed range they
name. The goal is to catch what a good reviewer would flag, so the PR lands clean
on the first pass.

**Lineage.** This fuses two sources, deliberately:

- Anthropic's `code-review` plugin — the parallel review lenses, 0-100 confidence
  scoring, and aggressive false-positive filtering. Adapted for **plain git *or*
  GitButler**, **Bitbucket** (not GitHub), and a **local diff**.
- `mattpocock/skills` `code-review` — the **Spec axis** and the **Fowler smell
  baseline**, absorbed here so there is one review skill for your own code
  instead of two overlapping ones.

The default is **thorough but quiet**: only high-confidence findings survive. A
clean report ("no issues") is a real, useful result — do not manufacture nits.

## The three axes, and why they stay separate

A change can pass one axis and fail another, so they are reported under separate
headings and **never merged or reranked against each other**:

| Axis | Asks | Failure it catches |
|---|---|---|
| **Spec** | Does this do what the ticket/spec asked? | Perfect code implementing the wrong thing, or missing half the acceptance criteria |
| **Standards** | Does it follow this repo's rules and avoid known smells? | Working code that breaks house conventions |
| **Correctness** | Does it actually work? | Bugs, reintroduced regressions, ignored invariants |

Confidence scoring (Step 4) decides whether a finding is **real**. Axis
separation decides how it is **reported**. Those are different jobs — filter
within an axis, never across. One clean axis must never suppress another's
findings.

---

## Invocation

```
/pre-review                     — review the current branch's diff vs its target
/pre-review <ref>               — review vs an explicit base ref (branch/sha/tag)
/pre-review --spec <path|KEY>   — name the spec/ticket explicitly (else auto-detected)
/pre-review --worktree          — review only uncommitted working-tree changes
/pre-review --no-spec           — skip the Spec axis (genuinely spec-less work: spikes, chores)
/pre-review --post              — after reviewing, post findings as comments to the Bitbucket PR + a fix-task per gating finding (PR must exist)
/pre-review --fast              — skip the git-history + prior-PR lenses (small diffs)
```

Flags compose. Default report path:
`docs/reviews/<TICKET-or-branch>-prereview.md`.

---

## Step 1 — Determine VCS, target branch, and review scope

### 1a. Detect the VCS

```bash
test -f .git/gitbutler/virtual_branches.toml && echo "gitbutler" || echo "plain-git"
```

The planning repo (`planning-repo`) is **plain git**; the sibling impl repos
(`example-app`, `example-service`, `example-api`, `example-lib`) use
**GitButler**. Handle both.

### 1b. Determine the target (base) branch

The review diff is "everything this branch adds on top of its integration
branch" — so you need the correct base. **Never blindly assume `main`.**

- **GitButler repo** — read the configured target (also the PR destination):
  ```bash
  grep -A1 'default_target' .git/gitbutler/virtual_branches.toml | grep branchName
  ```
  Use that `branchName` (e.g. `release/next` for example-api,
  `release/next` for example-lib). No `default_target` → fall back to plain-git logic.

- **Plain-git repo** — prefer the upstream tracking branch, else `main`:
  ```bash
  git rev-parse --abbrev-ref --symbolic-full-name @{u} 2>/dev/null || echo main
  ```

- An explicit `<ref>` from the user wins over all of the above.

Record the resolved base as `BASE`. Confirm it resolves
(`git rev-parse "$BASE"`) **before** spawning any agent — a bad ref should fail
here, not inside five parallel sub-agents.

### 1c. Compute the review scope

Default scope = **the full set of changes this branch introduces, committed *and*
uncommitted** — a pre-review happens while work may still be in progress. Use the
merge-base so you diff against the true branch point, not the moving tip:

```bash
MB=$(git merge-base "$BASE" HEAD)
git diff --stat "$MB"          # file list + churn
git diff "$MB"                 # the full patch (committed + working tree)
git log "$BASE"..HEAD --oneline # the commit list — the Spec axis needs it
```

- `--worktree` → scope is just `git diff HEAD` (uncommitted only). Set `MB` accordingly.
- If `git diff "$MB"` is empty, there is nothing to review — say so and stop.

Write the patch, file list, and commit list to the scratchpad so every agent
shares one stable reference:

```bash
git diff "$MB" > "$SCRATCH/prereview.diff"
git diff --stat "$MB" > "$SCRATCH/prereview.stat"
git log "$BASE"..HEAD --oneline > "$SCRATCH/prereview.commits"
```

(`$SCRATCH` = the session scratchpad dir named in your environment.)

**Scale the review to the change.** A 5-line one-file fix does not need six
agents — apply `--fast` behaviour automatically for trivial diffs and say that you
did. A multi-file feature gets the full fan-out. The Spec axis is the exception:
run it whenever a spec exists, however small the diff — a one-line change can
still be the wrong one-line change.

---

## Step 2 — Gather review context

Run these in parallel; the review agents build on them.

1. **CLAUDE.md files.** List (don't yet read) the root `CLAUDE.md` plus any
   `CLAUDE.md` in directories the diff touches:
   ```bash
   ls CLAUDE.md 2>/dev/null
   git diff --name-only "$MB" | xargs -I{} dirname {} | sort -u | while read d; do
     while [ "$d" != "." ] && [ "$d" != "/" ]; do test -f "$d/CLAUDE.md" && echo "$d/CLAUDE.md"; d=$(dirname "$d"); done
   done | sort -u
   ```
   These are the authoritative in-repo rules. Note: CLAUDE.md is guidance for
   *writing* code — not every line applies as a review criterion.

2. **Other standards sources.** Anything documenting how code should be written:
   `CONTRIBUTING.md`, `CODING_STANDARDS.md`, and — for this programme — the
   relevant `docs/contracts/` file if the diff crosses a repo seam, plus
   `CONTEXT.md` for domain vocabulary.

3. **Changed files.** Note new files, large diffs, config/schema files (intent),
   and test files (behaviour being validated).

4. **Ticket ID** (report filename): scan branch name and commit messages for
   `[A-Z]{2,6}-\d+`. The branch-name ticket is primary.

5. **Find the spec.** This is what makes the Spec axis possible; search in order
   and stop at the first hit:
   1. `--spec <path|KEY>` if the user passed one.
   2. A tracker issue in the planning repo — work state lives in
      `planning-repo/tracker/<effort>/issues/NN-*.md` (see
      `docs/agents/issue-tracker.md`). Match on the ticket ID from step 4, the
      branch slug, or a `Branch:` line inside the issue files. Also read the
      effort's `spec.md` if one exists.
   3. A Jira key from the branch/commits, if the ticket was promoted (`Jira:` line
      in a tracker file, or the key itself) — fetch it via the Atlassian MCP.
   4. A spec/PRD under `docs/`, `specs/`, or `.scratch/` matching the branch or feature.
   5. Ask the user where the spec is.

   If there genuinely isn't one, the Spec sub-agent is skipped and the report says
   **"no spec available"** — do not silently drop the axis, and do not invent
   requirements from the diff itself. `--no-spec` suppresses the search entirely.

---

## Step 3 — Fan out the review (parallel agents, one lens each)

Launch these **in a single message so they run concurrently** (Agent tool,
`subagent_type: general-purpose`, `model: sonnet`). Give every agent: the repo
path, `BASE`, `MB`, the path to `$SCRATCH/prereview.diff`, and the relevant
CLAUDE.md paths from Step 2. Each returns issues stating **file:line, a one-line
description, and *why* it was flagged**, tagged with its axis.

### Spec axis

- **Agent S — spec conformance.** Give it the diff path, the commit list
  (`$SCRATCH/prereview.commits`), and the **full text** of the spec/ticket found
  in Step 2 (paste it — the sub-agent has no other access). Brief:

  > Report: (a) requirements or acceptance criteria the spec asked for that are
  > **missing or only partial**; (b) behaviour in the diff that **wasn't asked
  > for** (scope creep); (c) requirements that look implemented but where the
  > implementation looks **wrong**. Quote the spec line or acceptance-criterion
  > checkbox for each finding. If the spec names a contract in `docs/contracts/`,
  > check the diff honours that wire shape. Under 400 words.

  Skip only if no spec was found (or `--no-spec`).

### Standards axis

- **Agent 1 — CLAUDE.md compliance.** Read the relevant CLAUDE.md files, then
  audit the diff against them. Only flag a rule the CLAUDE.md *actually states* —
  quote it.
- **Agent 2 — smell baseline.** Paste the baseline below in full. Brief: name any
  smell you spot and quote the hunk. **Two binding rules:** a documented repo
  standard always **overrides** the baseline (where CLAUDE.md endorses something
  the baseline would flag, suppress it); and every smell is a **judgement call**
  ("possible Feature Envy"), never a hard violation. Skip anything tooling
  enforces.
- **Agent 5 — code-comment adherence.** Read comments/docstrings in the modified
  files and verify the diff honours their guidance (documented invariants, "keep
  in sync with…", TODO constraints, `# do not …` warnings).

<smell-baseline>
Fowler, _Refactoring_ ch.3. Each reads *what it is* → *how to fix*.

- **Mysterious Name** — a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code** — the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy** — a method that reaches into another object's data more than its own. → move the method onto the data it envies.
- **Data Clumps** — the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession** — a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches** — the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
- **Shotgun Surgery** — one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change** — one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality** — abstraction, parameters, or hooks added for needs the spec doesn't have. → delete it; inline back until a real need shows.
- **Message Chains** — long `a.b().c().d()` navigation the caller shouldn't depend on. → hide the walk behind one method on the first object.
- **Middle Man** — a class or function that mostly just delegates onward. → cut it, call the real target direct.
- **Refused Bequest** — a subclass or implementer that ignores or overrides most of what it inherits. → drop the inheritance, use composition.
</smell-baseline>

### Correctness axis

- **Agent 3 — shallow bug scan.** Read *only* the diff and the minimum
  surrounding code. Flag real, impactful bugs: logic errors, null/undefined,
  off-by-one, race conditions, resource leaks, wrong async handling, security
  holes. Large bugs only — no nitpicks, no style.
- **Agent 4 — git-history context** *(skip on `--fast`/trivial)*. `git blame` and
  `git log -p` the modified regions; flag bugs that only surface in light of how
  the code evolved (reverted fixes, reintroduced bugs, invariants added earlier).
- **Agent 6 — prior Bitbucket PR comments** *(skip on `--fast`/trivial)*. Find
  recent merged PRs touching these files and check whether reviewer comments there
  also apply here. Bitbucket API, read-only, never web fetch:
  ```bash
  REPO=$(git remote get-url origin | sed -E 's#.*[:/]your-workspace/##; s/\.git$//')
  curl -sn "https://api.bitbucket.org/2.0/repositories/your-workspace/$REPO/pullrequests?state=MERGED&pagelen=20"
  curl -sn "https://api.bitbucket.org/2.0/repositories/your-workspace/$REPO/pullrequests/<id>/comments?pagelen=50"
  ```
  If netrc/API is unavailable this agent returns "no data" — don't fail the review.

**Repo-specific conventions you (the orchestrator) know from memory** — layer
onto Agent 1's remit, or add a targeted check when the diff touches the area:
snake_case-in-Python / camelCase-on-wire via `alias_generator=to_camel` (no
hand-rolled key maps — but note UWE `/frontend/*` is snake_case on the wire);
named enums over magic-literal frozensets; static enums over boot-time lookups;
no-op custom-price rows; no `Co-Authored-By` trailer; money as pence integers on
`/api/v2/*` routes. Only raise these when a CLAUDE.md or the
code itself backs them — guidance, not license to invent findings.

---

## Step 4 — Score confidence and filter

Score each issue 0-100 for how confident you are it is **real and worth
raising**. For a handful, score them yourself; for many, fan out one
`model: haiku` scorer per issue in parallel (pass the diff path, the issue, the
CLAUDE.md list, and — for Spec findings — the spec text). Use this rubric
**verbatim**:

- **0** — Not confident at all. False positive that fails light scrutiny, or a
  pre-existing issue not introduced by this diff.
- **25** — Somewhat confident. Might be real, might not; couldn't verify. If
  stylistic, it is *not* explicitly called out in the relevant CLAUDE.md.
- **50** — Moderately confident. Verified real, but a nitpick or rare in
  practice; low importance relative to the rest of the change.
- **75** — Highly confident. Double-checked; very likely hit in practice, the
  current approach is insufficient, or it is directly named in a relevant CLAUDE.md.
- **100** — Certain. Confirmed real and frequent; evidence directly proves it.

**Thresholds differ by axis**, because the rubric conflates *is it real* with
*is it important*, and for the Spec axis importance is not in question:

- **Standards and Correctness — keep ≥ 80.** For CLAUDE.md-sourced issues the
  scorer must re-confirm the CLAUDE.md actually calls out that specific thing.
- **Spec — keep ≥ 70, scoring *reality only*.** A genuinely missing requirement
  is never a nitpick; a scorer must not mark one down for being "minor". Score
  only: is this requirement actually absent / actually unasked-for / actually
  implemented wrong? Cheap to verify, expensive to miss.

If nothing clears its bar, the report says "no high-confidence issues" — a valid,
good outcome. Report per axis; a clean Standards axis says nothing about Spec.

### False positives to drop (apply hard)

- Pre-existing issues, and issues on lines this diff did **not** touch.
- Things that look like bugs but aren't; intentional changes tied to the broader work.
- Pedantic nitpicks a senior engineer wouldn't raise.
- Anything a linter / typechecker / compiler would catch (imports, type errors,
  formatting, broken tests). Assume CI runs these — do **not** run
  builds/typecheck yourself; that is not this skill's job.
- Generic "add more tests / docs / error handling" unless CLAUDE.md requires it.
- CLAUDE.md rules explicitly silenced in code (e.g. a lint-ignore comment).
- **Spec axis only:** work the spec explicitly listed as out of scope; and
  deferred items the ticket names as follow-ups. Scope creep means *unasked-for*,
  not *unmentioned* — a necessary refactor to make the change possible is not creep.

---

## Step 5 — Write the review report

Write to `docs/reviews/<TICKET-ID>-<short-slug>-prereview.md` (ticket from Step
2; else the branch slug). Create `docs/reviews/` if missing. This is a **working
artifact** — do **not** commit it unless asked. If the user prefers not to touch
the repo tree, write to `$SCRATCH` and say so.

```markdown
# Pre-review — <branch> → <BASE>

**Repo:** <repo> · **Base:** <BASE> · **Files:** <n> · **Spec:** <path|Jira key|none>
**Reviewed:** committed + working tree

## Verdict

<One line per axis, so no axis hides behind another:>
- **Spec:** <Conforms | N gaps | no spec available>
- **Standards:** <Clean | N issues>
- **Correctness:** <Clean | N issues>

## Spec

### 1. <short title> · confidence <score> · <missing | scope-creep | implemented-wrong>

`path/to/file:LINE`

<What the spec asked for — quote the line or acceptance criterion — and what the
diff does instead.>

## Standards

### 1. <short title> · confidence <score> · <CLAUDE.md | smell:<name> | code-comment>

`path/to/file:LINE`

<What's wrong, why it matters, the concrete fix. If CLAUDE.md-sourced, quote the
rule and link the file. If a smell, name it and mark it a judgement call.>

## Correctness

### 1. <short title> · confidence <score> · <bug | history | prior-PR>

`path/to/file:LINE`

<What breaks, under what conditions, and the fix.>

## Checked, no issues

- <list the lenses that ran clean; note any that returned "no data", e.g.
  Bitbucket API unavailable, or "Spec axis skipped — no spec found">
```

Within each axis, order critical first (95-100), then important (80-94), then
Spec's 70-79 tier. **Do not rerank across axes** and do not pick a single "worst
finding" overall — that is the merging this separation exists to prevent. Keep
each finding tight. No emojis. No "Generated with Claude Code" text.

Then print: the report path, the three verdict lines, and a count per axis.

---

## Step 6 — Post to Bitbucket (only with `--post`)

Skip entirely unless `--post` was passed. Posting is outward-facing — **show the
user exactly what you will post and get a yes before sending.** Full API recipes
live in `~/.claude/skills/shared/bitbucket-pr-api.md`; essentials below.

1. Resolve repo + branch:
   ```bash
   REPO=$(git remote get-url origin | sed -E 's#.*[:/]your-workspace/##; s/\.git$//')
   BRANCH=$(git rev-parse --abbrev-ref HEAD)
   ```
2. Find the open PR for this source branch:
   ```bash
   curl -sn "https://api.bitbucket.org/2.0/repositories/your-workspace/$REPO/pullrequests?q=source.branch.name=%22$BRANCH%22&state=OPEN"
   ```
   No open PR → say so; a pre-review often runs before the PR exists. Offer to
   keep the local report and post later, or to open the PR first (via `/pr`). Do
   not create the PR here.
3. Post each surviving finding as an **inline** comment (Bitbucket `to` is the
   line in the new version of the file) and **capture the returned comment `id`**:
   ```bash
   curl -sn -X POST "https://api.bitbucket.org/2.0/repositories/your-workspace/$REPO/pullrequests/<id>/comments" \
     -H 'Content-Type: application/json' \
     -d '{"content":{"raw":"<finding text>"},"inline":{"path":"<file>","to":<line>}}'
   ```
   Prefix each with its axis (`Spec — `, `Standards — `, `Correctness — `) so a
   reader sees which lens raised it. If an inline post fails (line mapping, moved
   file), fall back to one top-level summary comment.
4. **Create a PR task for each gating finding** — every Spec finding, plus
   Standards/Correctness at critical+important — anchored to its comment. This is
   your own pre-merge fix-checklist. Minor nits stay comments only.
   ```bash
   curl -sn -X POST "https://api.bitbucket.org/2.0/repositories/your-workspace/$REPO/pullrequests/<id>/tasks" \
     -H 'Content-Type: application/json' \
     -d '{"content":{"raw":"<axis> — <file>:<line>: <what to fix>"},"comment":{"id":<comment_id>}}'
   ```
   This is a **self-review** — do **not** `request-changes` or `approve` your own
   PR; tasks are the only status action.
5. Never print the token or `~/.netrc` contents. A blanket 401 → suspect an
   expired or wrong-app token (Jira-app tokens 401 on Bitbucket).

---

## Notes

- **This is your own code.** Skip the plugin's closed/draft/already-reviewed
  eligibility gate — irrelevant for a local pre-review.
- **Don't run builds, typecheck, or tests** to source findings — CI owns that.
- **Reviewing a teammate's PR instead?** Use `/review-pr` — different target,
  posts a house-voice review, creates tasks, can request changes.
- **Pairs with `/pr`:** typical flow is `/pre-review` → fix findings → `/pr` →
  open PR. In the wider flow (`/ask-matt`) this is the gate between `/implement`
  and the PR.
- **Merged is not done.** After the PR merges, update the tracker issue's
  `Status:` and `Deploy:` lines — see `docs/agents/triage-labels.md`.
- Cite `file:line` for every finding so they're clickable; quote CLAUDE.md rules
  and spec lines verbatim.
