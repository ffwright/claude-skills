# Bitbucket PR API — shared recipe

Canonical `curl` recipes for reviewing/commenting on Bitbucket **Cloud** PRs in the
`your-workspace` workspace. Referenced by `/pre-review` and `/review-pr`. All calls are
plain REST 2.0; auth comes from `~/.netrc` via `curl -sn` (see the
`reference_bitbucket_api_access` memory). GitHub is **not** used here.

> **Never** print the token or `~/.netrc`. A blanket `401` → expired or wrong-app
> token (a Jira-app token 401s on Bitbucket — they are different apps).

## The principle: tasks vs comments

A **comment** is a note — it gets skimmed and scrolls away. A **task** is a
merge-gating checkbox that stays visible until ticked. So:

- **Gating findings** (blocker / should-fix — the ones the review's verdict hinges
  on) → create a **PR task**, anchored to the finding's comment.
- **Everything else** (minor / cleanup / nits / "your call") → **comment only**.
- Reviewing a **teammate's** PR with a blocker → also **request-changes** so the
  status reflects the gate, not just the prose.
- On your **own** PR (`/pre-review`) → tasks are a pre-merge self-checklist; do
  **not** request-changes.

Don't turn every finding into a task — that defeats the signal. Tasks are for the
things that must be resolved before merge.

## Setup

```bash
WS=your-workspace
REPO=$(git remote get-url origin | sed -E 's#.*[:/]your-workspace/##; s/\.git$//')   # e.g. example-app
API="https://api.bitbucket.org/2.0/repositories/$WS/$REPO/pullrequests"
```

## Find the PR

```bash
# by source branch (URL-encode the quotes)
BRANCH=$(git rev-parse --abbrev-ref HEAD)
curl -sn "$API?q=source.branch.name=%22$BRANCH%22&state=OPEN&fields=values.id,values.title,values.destination.branch.name"

# by number — state / merge / diff range
curl -sn "$API/<id>?fields=id,state,title,source.branch.name,destination.branch.name,merge_commit.hash,closed_by.display_name"
```

Diff range for a PR is `origin/<dest>...origin/<source>` (three dots). Review it
read-only — do not check out (safe in a GitButler workspace):
`git -C <repo> diff origin/main...origin/<source-branch>`.

## Comments

```bash
# top-level review comment
curl -sn -X POST "$API/<id>/comments" -H 'Content-Type: application/json' \
  -d '{"content":{"raw":"<markdown>"}}'

# inline comment — `to` is the line in the NEW (destination) version of the file;
# only anchors on lines present in the diff. Falls back to top-level on failure.
curl -sn -X POST "$API/<id>/comments" -H 'Content-Type: application/json' \
  -d '{"content":{"raw":"<text>"},"inline":{"path":"<file>","to":<line>}}'

# reply to / thread under an existing comment
curl -sn -X POST "$API/<id>/comments" -H 'Content-Type: application/json' \
  -d '{"content":{"raw":"<text>"},"parent":{"id":<comment_id>}}'
```

The POST returns the created comment as JSON — **capture its `id`**; you need it to
anchor a task (below). For multi-line bodies, build the JSON in Python
(`json.dumps`) and POST via stdin rather than fighting shell quoting.

## Tasks (the merge-gating checkboxes)

A task starts **unresolved**. Anchor it to the finding's comment via `comment.id`
so the checkbox links back to the detail; omit `comment` for a standalone PR task.

```bash
# anchored to a comment (preferred — ties the checkbox to the finding)
curl -sn -X POST "$API/<id>/tasks" -H 'Content-Type: application/json' \
  -d '{"content":{"raw":"Blocker — <file>:<line>: <what to do>"},"comment":{"id":<comment_id>}}'

# standalone PR-level task
curl -sn -X POST "$API/<id>/tasks" -H 'Content-Type: application/json' \
  -d '{"content":{"raw":"<actionable task>"}}'

# list / resolve
curl -sn "$API/<id>/tasks?fields=values.id,values.state,values.content.raw"
curl -sn -X PUT "$API/<id>/tasks/<task_id>" -H 'Content-Type: application/json' \
  -d '{"state":"RESOLVED"}'
```

Returns `201` with the task `id` and `state:"UNRESOLVED"`. Write task text as a
standalone instruction (tier + `file:line` + the fix), because the checklist is
read without the surrounding comment.

## Review status

```bash
# request changes (sets participant state = changes_requested) — POST, verified
curl -sn -X POST "$API/<id>/request-changes"        # → 200 {"state":"changes_requested",...}
curl -sn -X DELETE "$API/<id>/request-changes"      # withdraw

# approve / unapprove
curl -sn -X POST "$API/<id>/approve"
curl -sn -X DELETE "$API/<id>/approve"
```

Approving is a strong signal — only when the review is genuinely clean, and prefer
to leave it to the human unless asked. Requesting changes is the right formal
counterpart to a blocker-carrying review.

## Outward-facing — confirm first

Comments, tasks, request-changes and approve all notify the PR author and other
participants. **Show the user exactly what you will post and get a yes before
sending** — one confirmation for the whole batch is fine. Post in this order:
comments first (so you have their ids), then tasks anchored to them, then the
status change.
