---
name: ways-of-working
description: "Working practice for a small team shipping with coding agents: tracking, deciding, pull requests, tests, agents and estimates, each rule with its reason. Use when someone asks how to run agent-built work, or wants a starting point for their own team's rules."
metadata:
  version: 1.0.0
---

# Ways of working with agents

A starting point to edit, not a standard. Quote a rule with its reason. A repo's own rules win inside that repo.

## Tracking

- **Work that spans repos gets a tracker outside them**, in markdown: one folder per effort, one file per issue. A fresh
  session reads one file and starts. The `home-repo` skill sets one up.
- **One status line per issue.** Say what blocks it by number, so what is ready can be worked out.
- **Merged is not done.** Track deployed separately; merged and forgotten is the state that gets lost.
- **Quote a decision; do not link to a file the reader cannot open.** It reads as made up.

## Deciding

- **The agent makes reversible choices and records the reason.** People get what is outward-facing, costs money,
  touches production or personal data, or conflicts with an earlier decision.
- **Check an agent's surprising claim before repeating it.** Its guesses and its facts arrive in the same tone.
- **A hoped-for result is a hypothesis.** Test it before changing anything to fit it.
- **Answer from the code before asking a person.**

## Pull requests

- **Review your own diff first**, then ask a person. Their time goes on what a machine could not catch.
- **One integration pull request per repo per effort.** Stacks that need the same context wear reviewers out.
- **Show visible changes** with before and after pictures.
- **Merge the commit you checked.** Read the head and its build again just before merging.
- **Pull request checks are often not the deploy build.** Find the step only the main branch runs, and run it.

## Tests

- **Fewer, better tests**, through public seams. The reason to add one is a sentence: what realistic edit or input
  breaks, and who notices.
- **Build an expensive fixture once.** No real sleeps. Every CI test step has a time limit.
- **Cap local workers and run one full suite at a time** when several sessions share a machine (`parallel-setup`).

## Agents

- **Size the model to the step** (`model-sizing`), and give no agent what three searches would answer.
- **The author does not review.** A fresh agent gets the brief and the diff.
- **Say that fixtures use invented data.** Agents copy real records into tests unless told not to.
- **Commit traps, decisions and reasons to agent docs**, and leave out counts and line numbers: they go stale unseen.

## Estimates

- **Estimate from finished tickets, in agent working time and calendar time.** Developer-days from before agents do not
  carry over. Review and deployment usually set the calendar, so plan around those.
