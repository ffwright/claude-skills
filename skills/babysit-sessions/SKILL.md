---
name: babysit-sessions
version: 0.1.0
description: "Drive a multi-session implementation plan in dependency order with manual checkpoints between sessions. Reads a session-manifest.yml that defines the dep graph + Jira keys, pulls live Jira status, computes the ready set, and bootstraps a session prompt for the next slice. Use when the user has filed a fan-out of sub-issues (typically via /to-issues) and wants to work them one at a time, one fresh Claude Code session per slice. Triggers on \"what's next\", \"next slice\", \"next session\", \"babysit the sessions\", or invocations of /babysit-sessions."
author: ffinlo
---

# /babysit-sessions — Sequential session driver

Drives a fan-out of implementation sessions through their dep graph, one at a time, with the user as the checkpoint between sessions.

The user's loop:

1. Run `/babysit-sessions` in the planning repo
2. Skill reads `session-manifest.yml`, fetches live Jira status, computes ready set
3. Skill prints the graph state and offers the next ready slice
4. Skill assembles a bootstrap prompt — repo path, branch name, Jira ticket key, design-doc references, primer references, predecessor context
5. User opens a fresh Claude Code session in the target sibling repo, pastes the prompt, works through the slice, merges, marks the Jira ticket Done
6. User returns to the planning repo, runs `/babysit-sessions` again — back to step 2

The skill never launches another Claude session itself. It produces a prompt; the user runs the new session in the right repo. The babysitting is the human checkpoint between invocations.

---

## Invocation

```
/babysit-sessions                 — read default manifest, show state, bootstrap next ready slice
/babysit-sessions <path>          — read manifest at <path>
/babysit-sessions --status        — show graph state only, do not bootstrap a slice
/babysit-sessions --write         — also write the bootstrap prompt to docs/sessions/<phase>/next-session-<id>.md
/babysit-sessions --pick <id>     — bootstrap a specific session id (e.g. --pick 26 to start a parallel branch); skip the auto-pick
/babysit-sessions scaffold <EPIC> — scaffold a starter manifest from a Jira epic's children + cross-board Relates links
```

---

## Step 1 — Locate the manifest

Default path: `docs/sessions/<active-phase>/session-manifest.yml` relative to the working directory's git root. If multiple phase directories contain a manifest, prefer the one whose name appears in the current branch (e.g. branch `phase-08-session-NN-...` → look in `docs/sessions/phase-08-*`).

If the user passes a path as an argument, use that. If neither resolves, fail with a clear error pointing at the expected path and offer to run `scaffold` (see end of file).

---

## Step 2 — Parse the manifest

Expected shape:

```yaml
phase: phase-08-bespoke-platform
phase_num: 8                                  # used for the default branch name
parent_epic: PROJ-456                          # optional: top-level Jira epic
design_doc: docs/sessions/phase-08-bespoke-platform/bespoke-policy-resolver-design.md
adr: D21                                       # optional: ADR identifier in docs/reference/key-decisions.md
adr_doc: docs/reference/key-decisions.md       # optional: where to find the ADR
cloud_id: 3607f876-fa2d-4a84-8bcf-fa0c8fa93cf8 # optional: defaults to the value in ~/.claude/skills/groom-jira/references/jira-mechanics.md

sessions:
  - id: 22
    slug: example-lib-leximin-preset-unification
    jira: PROJ-123
    layer: example-lib                                  # informational, surfaced in the prompt
    repo: ../example-lib                                # path to sibling repo, relative to planning repo root
    vcs: git                                       # one of "git" | "but" — defaults to "but" per global CLAUDE.md, override per-repo
    branch: phase-08-session-22-example-lib-leximin-preset-unification  # optional; default = phase-<phase_num>-session-<id>-<slug>
    deps: []                                      # session ids this depends on
    primers:                                      # optional: extra design / primer doc references (relative to planning repo)
      - docs/sessions/phase-08-bespoke-platform/primers/01-bespoke-data-shapes.md
    notes: "Start of critical path."             # optional: free-text reminder injected into the bootstrap prompt
  - id: 23
    slug: example-lib-buffer-as-request-param
    jira: PROJ-123
    layer: example-lib
    repo: ../example-lib
    deps: [22]
  # ... etc
```

Validation:

- Cycle detection on `deps`: if any session is reachable from itself, fail loudly and print the cycle. The manifest is broken.
- Every id in any `deps` list must appear in `sessions`. Dangling refs → fail loudly.
- Every `jira` value should be a Jira key shape (`<PROJ>-<num>`). Soft-warn if not.

---

## Step 3 — Fetch live Jira status

Call `mcp__claude_ai_Atlassian__searchJiraIssuesUsingJql`:

```
jql:    key in (<KEY1>, <KEY2>, ...)
fields: ["summary", "status"]
```

Use the manifest's `cloud_id`, or fall back to the value in `~/.claude/skills/groom-jira/references/jira-mechanics.md`.

Group sessions by `statusCategory.key`:

- `done` → **done**
- `indeterminate` → **in_progress**
- `new` → **to_do**

If a key in the manifest is absent from the response, mark it **missing** and surface as an error — the manifest is out of sync with Jira.

---

## Step 4 — Compute the ready set

A session is **ready** iff:

- Its own status is *not* `done` AND
- Every session in its `deps` list has status `done`

Otherwise:

- **in_progress**: status is `indeterminate`
- **blocked**: not done, has at least one dep that is not done
- **done**: self-explanatory

---

## Step 5 — Display state

Print a compact summary:

```
Phase: phase-08-bespoke-platform — Bespoke recommendation policy
Parent: PROJ-456 — https://your-org.atlassian.net/browse/PROJ-456

Done       (2):  22 PROJ-123   example-lib-leximin-preset-unification
                 23 PROJ-123   example-lib-buffer-as-request-param

In flight  (0):  —

Ready      (1):  24 PROJ-456     revsci-policy-resolver-chain-foundations  ← critical path

Blocked    (7):  25 ← 24        PROJ-456  revsci-partner-table-resolver-and-decision-snapshot
                 26 ← 24        PROJ-456  revsci-router-resolver-load-balancer
                 27 ← 24        PROJ-456  revsci-agent-resolver-spec
                 28 ← 25        PROJ-456  bff-admin-policy-passthrough-and-role-gating
                 29 ← 28        PROJ-456  spa-sandbox-advanced-policy-controls
                 30 ← 28        PROJ-456  spa-admin-policy-management-page
                 31 ← 29        PROJ-456  spa-reviewer-opacity-and-recommendation-coherence
```

Mark sessions on the critical path with a `← critical path` annotation (you can compute this: any session that appears on the longest path through the DAG, or any session whose `notes` field contains the string "critical path").

If `--status` was passed, stop here.

---

## Step 6 — Pick the next slice

- **Zero ready, zero in flight** → plan complete. Print a one-line celebration and exit.
- **Zero ready, ≥1 in flight** → user is mid-flight on something. Print "session(s) <ids> currently in progress; finish those before bootstrapping another." Exit without prompt assembly.
- **One ready** → default to that. State the choice and proceed.
- **Multiple ready** → list them as a numbered menu and ask which to start. The user can still pick a different ready one to work in parallel from another terminal.
- **`--pick <id>` was passed** → use that session if it is in the ready set; if it is in `blocked`, refuse and explain which deps are still open.

---

## Step 7 — Fetch the chosen session's Jira body

Call `mcp__claude_ai_Atlassian__getJiraIssue`:

```
issueIdOrKey: <chosen jira key>
fields: ["summary", "description", "status"]
responseContentFormat: "markdown"
```

Strip Jira's markdown escape sequences from the returned `description`:

- `\[ \]` → `[ ]`
- `\_` → `_`
- `\*` → `*`
- `\-` → `-`

These are artefacts of how Jira round-trips ADF → markdown.

---

## Step 8 — Assemble the bootstrap prompt

The bootstrap prompt is what the user pastes into a fresh Claude Code session opened in the slice's `repo`. Keep it under ~500 lines: the new agent loads CLAUDE.md and the user's auto-memory automatically; do not duplicate that.

Template (fill in the angle-bracket placeholders):

````
# Session <id> — <slug>

You're starting a fresh implementation session. Parent epic: **<parent_epic>**. Phase: **<phase>**.

## Branch

Create a new branch using <vcs>: `<branch>`.

<if vcs=but: "Use the `but branch new <branch>` command — this repo uses GitButler.">
<if vcs=git: "Use plain `git checkout -b <branch>` — this repo uses git, not GitButler.">

## Read first (in this order)

1. Design doc: `<planning_repo_path>/<design_doc>` — focus on the sections relevant to this slice.
2. ADR: `<planning_repo_path>/<adr_doc>` § **<adr>**.
3. Primers (if any):
   - `<planning_repo_path>/<primer-1>`
   - `<planning_repo_path>/<primer-2>`
4. Predecessor sessions (already merged, in dep order):
   - <pred-id> <pred-slug> — Jira: <pred-key>

## The slice

Jira ticket: **<jira-key>** — <jira-summary>
URL: https://your-org.atlassian.net/browse/<jira-key>

<jira-body>

## Conventions

- This repo's CLAUDE.md and the user's auto-memory are loaded already; honour them. Don't re-derive conventions.
- Do not introduce changes outside the slice. The acceptance criteria above bound the work.
- When done: open a PR / merge per the repo's normal workflow, then mark **<jira-key>** Done in Jira.

## What "done" means

Tick every acceptance criterion above. The next session in the dep graph is **<next-id>** (`<next-slug>`) — it expects this slice's exit conditions to hold.

<if notes: "## Notes from manifest\n\n<notes>">
````

Resolve `<planning_repo_path>` to the absolute path of the planning repo, since the new session is opened in a sibling repo and the design-doc paths are relative to the planning repo, not the sibling.

For `<pred-...>` entries, list every session in `deps` (transitively if useful, but immediate parents are usually enough). For `<next-id>` / `<next-slug>`, pick the immediate downstream session(s) — sessions that have this id in their `deps`.

---

## Step 9 — Output

Print the prompt inside a single fenced code block so the user can copy in one click. After the block, print:

```
When this slice merges and Jira <key> is marked Done, run /babysit-sessions again to advance.
```

If `--write` was passed, also write the prompt to `docs/sessions/<phase>/next-session-<id>.md` (overwriting any prior version) and print the absolute path.

---

## Edge cases

- **Cyclic deps** → refuse. Print the cycle and exit. Manifest is broken.
- **Missing Jira key in manifest** → fail loudly with the offending session id.
- **Manifest references a session id in `deps` that isn't in `sessions`** → fail loudly.
- **All sessions Done** → one-line completion message; exit.
- **A session's status is Done but a dep is not Done** → flag as an anomaly (work was done out of order); proceed but note it in the state display.
- **A session is in_progress with no recent commits** → don't try to detect this; Jira status is authoritative.

---

## Don't

- **Don't auto-mark the chosen Jira ticket "In Progress".** Leave that to the user — they may not actually start the work right now.
- **Don't auto-launch another Claude Code session.** This skill produces a prompt; the user runs the new session themselves in the right sibling repo.
- **Don't write code in the planning repo.** This skill is read + Jira-fetch + prompt-assembly only. The planning repo gets a `next-session-<id>.md` only if `--write` is set.
- **Don't infer status from git/commits.** Jira is authoritative. If the manifest references a Jira key that doesn't exist, fail loudly rather than guessing.
- **Don't duplicate CLAUDE.md content into the bootstrap prompt.** The new session loads its own CLAUDE.md + the user's auto-memory automatically. Just point at the slice-specific artifacts.

---

## Mode: `scaffold <EPIC>`

If invoked in a phase that doesn't yet have a manifest, offer to scaffold one from a Jira epic.

1. Fetch the epic's direct children:
   ```
   jql: parent = <EPIC> ORDER BY key ASC
   fields: ["summary", "status", "issuelinks"]
   ```
2. Fetch any cross-board issues linked via `Relates` to the epic — those are usually upstream blockers on a different board (e.g. example-lib work blocking RSVE foundations).
3. Write a starter `session-manifest.yml` to `docs/sessions/<active-phase>/session-manifest.yml`:
   - Each child / Relates-linked issue becomes a `sessions` entry
   - `id` parsed from the summary's `Session NN — ...` prefix if present, else from issue creation order starting at 1
   - `slug` parsed from the summary's `... — <slug>` suffix if present
   - `jira` set to the issue key
   - `deps`, `repo`, `vcs`, `primers`, `notes` left as TODO comments — the user fills these in
4. Print the path of the file written and remind the user to fill in the TODO fields before running the skill normally.

The scaffold mode is one-shot — it's a way to bootstrap a manifest after `/to-issues` has filed the fan-out. It is NOT how the per-session loop works.

---

## Rules

- **Jira is the source of truth for status.** Do not infer from commits, branches, or the user's verbal report.
- **Manifest is the source of truth for the dep graph.** Do not infer from Jira `Blocks` links — those should match the manifest, but if they drift, the manifest wins (it's checked in to the planning repo and reviewed).
- **Keep the bootstrap prompt tight.** A session prompt over ~500 lines hits diminishing returns; the new agent reads CLAUDE.md and memory automatically, so the prompt only needs the slice-specific signal.
- **Fail loudly on any ambiguity.** Don't pick a slice silently when the state is unclear; the babysit pattern depends on the user trusting the skill's choice.
