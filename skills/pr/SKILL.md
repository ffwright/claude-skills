---
name: pr
version: 1.0.0
description: "Generate a PR description .md file from current GitButler commits and session work, ready to preview and paste into Bitbucket. Extracts JIRA ticket IDs from branch names and commit messages, optionally fetches ticket titles, and writes to docs/pr/<slug>.md."
author: ffinlo
---

# /pr — Generate Bitbucket PR Description

You are generating a PR description document that the user will preview and copy-paste into Bitbucket. There is no CLI integration with Bitbucket — the artifact is the output.

The document must match the established style in `docs/pr/` exactly. Not a generic template — a real, technical description of what changed, why, and how to verify it.

---

## Invocation

```
/pr                        — generate PR for all active non-stale GitButler branches
/pr <branch-name>          — generate PR for a specific branch only
/pr <branch> --no-jira     — skip Jira lookup (faster, offline)
```

---

## Step 1 — Read GitButler state

Run these in parallel:

```bash
but status -fv
but branch list
```

Then for each active branch that has commits (not just the workspace commit):

```bash
but show <branch-name>
```

This gives you: branch names, commit messages, and which files are in each commit. Note the full file list — you'll need it for the Files Changed table.

If the user specified a branch, only inspect that branch.

### Destination branch — read GitButler's target, never assume `main`

The PR destination is whatever GitButler has as its base/target branch for this repo — NOT necessarily `main`. Read it:

```bash
grep -A1 'default_target' .git/gitbutler/virtual_branches.toml | grep branchName
```

The `branchName` under `[default_target]` (e.g. `release/next`) is the integration branch every virtual branch is rebased against, so it is the only correct PR target. Record it — include a `**Target branch:** \`<branchName>\`` line near the top of the PR document, and **if you go on to create the PR via the Bitbucket API, set `destination.branch.name` to this value**. Creating a PR against `main` when GitButler targets another branch is always wrong.

---

## Step 2 — Extract JIRA ticket IDs

Scan branch names and commit messages for ticket patterns: `[A-Z]{2,6}-\d+` (e.g. `UWE-115`, `RVSD-42`).

- Collect all unique ticket IDs found
- Note which branch / commit each came from
- The **primary ticket** is the one in the branch name (if any); others are secondary

If `--no-jira` was not passed and ticket IDs were found, fetch each ticket's summary from Jira in parallel using `getJiraIssue`. You only need the `summary` and `status` fields. This gives you the human-readable ticket title to include under `## Tickets`.

If no ticket IDs are found anywhere, proceed without a `## Tickets` section.

---

## Step 3 — Read changed files for context

You cannot write a meaningful PR description from commit messages alone. Read the key changed files to understand *what* changed and *why*.

**Prioritise**:
- New files (understand their purpose)
- Files with large diffs (likely the core of the change)
- Config/schema files (often explain the overall intent)
- Test files (tell you what behaviour is being validated)

**Skip or skim**:
- Lock files, generated files, large binary assets
- Files whose purpose is obvious from the commit message

Read enough to write accurate, specific change descriptions. If there are >15 changed files, focus on the most architecturally significant ones and group the rest in the Files Changed table by area.

Use `git show --stat <commit-hash>` (read-only git inspection is allowed) or `but show <branch>` to get per-commit file lists if needed.

---

## Step 4 — Draft the document

### Filename

Derive from the primary ticket ID + a short slug of the branch name or commit summary:

```
docs/pr/<TICKET-ID>-<short-slug>.md
```

Examples:
- `UWE-115-nfs-volume-migration.md`
- `RVSD-42-dagster-sensor-bootstrap.md`

If no ticket ID, use the branch name as slug: `docs/pr/<branch-slug>.md`.

Create the `docs/pr/` directory if it doesn't exist.

---

### Document format

Match this structure (omit sections that genuinely don't apply):

```markdown
# <TICKET-ID> — <Plain-English title>
# or for fix/feat style: # fix(<TICKET-ID>): <description>

## Summary

- <bullet: what this PR does, user-facing or system-level impact>
- <bullet>
- <bullet>

## Tickets               ← include only if multiple tickets; omit if just one (it's in the title)

- **<ID>** — <ticket summary from Jira, or inferred from commits>
- **<ID>** — <ticket summary>

## Motivation            ← include when the *why* isn't obvious from the summary

<1–3 paragraphs. The problem this solves. What was broken, wrong, or missing.
Specific error messages, root causes, and prior state worth knowing about.>

## Changes

### <Logical area or ticket subsection>   ← one section per major concern

- **`<filename>`**: <specific change and why>
- <bullet>

### <Another area>

- ...

## Files changed

| File | Change |
|------|--------|
| `path/to/file` | <one-line description> |
| `path/to/file` | New file — <purpose> |
| `old/path` -> `new/path` | Rename + <what else changed> |

← If many files, group by area with a sub-header row:
| **Infra** | |
| `docker-stack.yml` | ... |

## Companion PR          ← include only when there is a dependent PR in another repo

`<repo>` branch `<branch-name>` — <what it does and why it must go with this one>.

## CI impact             ← include only when there is something non-obvious

<What pipeline steps are affected. "None" is fine to omit entirely.>

## Test plan

- [ ] <specific command to run — include flags, base URLs, expected outcomes>
- [ ] <test>
```

---

### Style rules

- **Specific over generic.** "Updated glob from `/data/*/predictions` to `/data/external/underwriting-fraud-model/*/predictions`" beats "Updated file paths."
- **Include the why.** "Uses `nfsvers=3` — Synology NAS does not support v4" is better than "Changed NFS version."
- **Reproduce the structure of the change.** If three tickets' work is bundled, use three `## Changes` subsections.
- **Tables for file lists.** Always use the `| File | Change |` table format for `## Files changed`.
- **Test plan is concrete.** Real commands with real flags — not "run the tests." Reference `uv run pytest`, specific validate scripts, or manual steps the reviewer would actually run.
- **No filler sections.** If there is no CI impact, no companion PR, no motivation that isn't obvious — omit those sections entirely.
- **No AI attribution.** Do not add any "Generated with Claude Code" or similar text anywhere in the document.

---

## Step 5 — Write and report

1. Write the document to `docs/pr/<slug>.md` in the current working directory.
2. Print the full file path so the user can open it.
3. Print a one-line summary: ticket IDs covered, number of files changed.

Do not commit the file unless the user asks.
