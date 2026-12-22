# What worked, and what failed first

Notes from 2026, from building software with several coding agents at once and sharing the setup with an engineering
team. Each plugin here came out of one of these.

## Review

**What we do:** the author's agents review the branch on three separate axes before a person sees it. When the person
still finds something, `learn-from-review` works out why the pre-review missed it and fixes that.

**What failed first:** adding a rule for every miss. Rules cost attention on every later review, and a rule that names a
topic without saying what to look at misses the same fault again. We now build a script or a lint rule when one can
decide the matter, and replay a new rule on the change it missed before keeping it.

**A second model helps.** A reviewer from another model family, given the brief and the diff but not our reasoning, found
real faults in work our own agents had passed. The suite lock in `setup` is an example: it trusted a folder in shared
`/tmp`, and Ctrl-C did not stop the tests.

## Several agents on one machine

**What we do:** cap test workers, and run full suites one at a time through a lock the operating system releases.

**What failed first:** letting each session start one worker per core, which ran the machine out of memory. Then asking
agents to look for a running suite before starting one. Several looked at the same moment and all started, and some
waited on a search that matched its own process.

## Sizing agents

**What we do:** collecting goes to a small model, judgement to a large one, and every spawn names its model.

**What failed first:** letting workers inherit the session's model. They hit the usage limit partway through and the
work stopped.

## Docs that agents read

**What we do:** write down traps, decisions and reasons.

**What failed first:** carefully measured counts, sizes and line numbers. Several were wrong within days, and nobody
could tell by reading. The traps written in the same documents all held. Now the doc gives the command.

## Evals

**What we do:** write the gate before touching the prompt, check hard rules in code, and compare against a baseline run on
the same cases.

**What to watch for:** a judge calibrated only on good answers looks accurate while passing everything, so give it bad
ones. An eval that everything passes has stopped measuring.

## Sharing skills with a team

**What we do:** one private marketplace, a guide skill that answers "which one do I want?", an owner per plugin, and
checks on every pull request. `marketplace-kit` is the starting point I would want again.

**What to watch for:**

- Installed copies change only when the version does. A fix without a version bump reaches nobody.
- Skills written on one machine carry its paths and tools. The checker fails on them.
- A setting can be accepted and do nothing. Check each one against the current docs, and again after a release.
- Every description is read in every session, so remove what a newer model does unprompted.

## Not measured

These are working notes, not a study. I have no before and after figures for delivery speed or defect rates.
