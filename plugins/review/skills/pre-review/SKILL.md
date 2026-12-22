---
name: pre-review
description: "Reviews your own branch before a teammate sees it, on three separate axes: spec, standards and correctness. Use on 'pre-review', 'review my branch' or before opening a pull request."
metadata:
  version: 1.0.0
---

# Pre-review

Find what a good reviewer would send back, before they have to. Change no code.

## 1. Fix the scope

Fetch, then take the diff from the merge base with the branch the pull request targets, uncommitted work included.
Record the head commit: the report is about that commit only. Stop if the diff is empty.

Size the review to the diff. One pass is enough for a small single-purpose change. Use a separate agent per axis
when the diff crosses modules, touches money, permissions or data, or is too long to hold at once.

## 2. Review each axis on its own

Keep the axes apart to the end. A change can be clean code that does the wrong thing, and one merged score hides it.

- **Spec.** Find the ticket, or ask for it. List each requirement and quote the line of the diff that meets it. Report
  what is missing and what was added without being asked for.
- **Standards.** Read the repo's `CLAUDE.md`, contribution rules and review checklist. Cite the rule for each finding.
- **Correctness.** Look for inputs that break it: empty, repeated, out of order, concurrent, unauthorised. Read the
  callers of what changed, and the history of lines that were removed.

Tests belong to correctness. Ask for one only when you can name, in one sentence, a realistic edit or input that breaks
the code and what goes wrong for a user.

## 3. Try to disprove each finding

Open the code and trace the failing input, or run it. Drop a finding you cannot show. Where the change is large, give
each serious finding to an agent that did not raise it, with the code and the claim but not your reasoning.

Never dismiss a finding on how another component behaves without quoting the line that shows it.

## 4. Report

One section per axis. Each finding has file and line, the input or state that fails, what happens, and a severity:
blocker, should fix, or minor. Then what you dismissed and why, and what you could not check.

Keep the report where `learn-from-review` can find it, named after the branch and the commit.
