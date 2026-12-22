---
name: t3-code
description: "How to run several Claude Code threads at once in T3 Code: threads and groups, worktrees, delegating to workers and reviewers, watching PRs, scheduled checks, permission modes, and recovering from usage limits and restarts. Use when someone asks how to work in T3 Code or run agents in parallel, or before orchestrating delegated threads there."
metadata:
  version: 0.1.0
  author: ffinlo
---

# Working in T3 Code

The practice for running parallel work in [T3 Code](https://github.com/pingdotgg/t3code), each rule with its reason.
For what a button or setting does, read upstream's
[user docs](https://github.com/pingdotgg/t3code/tree/main/docs/user): the app changes most weeks, so check there
before quoting a menu path. Installing: upstream's `install.md`.

If you are an agent inside T3 Code, your own tool instructions win on tool names and arguments.

## The shape

One **orchestrator** thread per effort. It holds the plan, starts the work and reads the results. **Workers** each
build one slice in their own worktree. A **reviewer** that did not write the code gives the verdict. The person talks
to the orchestrator and makes the decisions it brings them.

- **State lives outside the threads**, in a tracker file or a ticket.
  Threads get compacted, limited and restarted; a fresh one has to be able to carry on from the file.
- **Split by independence.** Two workers in the same files cost more in merges than they save. When one slice needs
  another's output, run them in order.
- **The limit is what the person can review and what the machine can carry**, not how many threads start. Begin with
  two or three workers.

## Threads

- **One thread per outcome**, named for it. A new subject is a new thread.
- **Group by effort** (thread groups are a Labs setting): the orchestrator, its follow-ups and its scheduled checks
  sit together. **Pin** the few you return to daily. **Settle** what is finished, so that whatever is left needs
  someone. Settle rather than archive a thread that a scheduled task posts to: runs into an archived thread fail.
- **New worktree for anything that edits a repo another thread may touch**, started from the remote's default branch.
  Threads sharing a checkout share its branch and its uncommitted files.

## Delegating

- **Subagent or delegated task?** The provider's own subagent for a short look-up whose answer is all you need. A
  delegated task (`delegate_task`) for a slice of work: it has its own thread, worktree and history, and a person can
  open it and step in.
- **Set tier and effort on every delegate** (small for collecting, mid for writing up, the strongest for
  building and for verdicts). An unset one takes the session's.
- **Brief for someone who has seen nothing:** goal, ticket, repo and worktree, what is ruled out, the test gate, what
  it may not do (merge, deploy, post), and the report you want. Spend the words on what it cannot look up.
- **Review in a fresh thread**, given the original brief and the diff, not your opinion of it. A re-check also gets
  the earlier findings.
- **A delegate's report is evidence.** Read the diff or the check result before passing it on as done.

## Waiting

- **Let T3 wake you.** Delegates report back when they finish; a watched PR wakes its thread on a failed check, a
  review, a conflict or a merge. Polling in a loop spends tokens to learn nothing.
- **Only the parent thread can watch a PR**, so a worker hands its PR back with the URL, the head commit and the check
  state.
- **Schedule only what nothing reports**: a daily spend check, a morning PR triage, a look at a deploy in an hour. Say
  in the prompt what counts as nothing to report, and to reply with nothing then: a quiet run settles itself.
- **Delete a timed check when its question is answered.**

## Leaving it running

Overnight, or across a day of meetings, several orchestrators share one machine, one usage limit and one production
environment, and none of them sees the others.

- **One control file that every thread reads**, latest version wins: which models and how many agents each
  orchestrator may run, what may merge or deploy, what waits for a person, and who holds the production slot. Change
  the rule there and point each thread at it once.
- **Name what may proceed.** Reversible steps go ahead with the choice recorded. Anything needing a named person's go
  (a paid eval run, access, a data migration, switching a feature on) is parked and listed for the morning.
- **One production change at a time across all threads**, with the way back written down first.
- **Commit and note the position before each long step**, so that a resumed thread can check what already happened
  before it repeats anything.
- **Timings taken on a busy machine are not evidence.** Measure on stage or in CI.

## Permission mode

T3 Code starts threads in **Full access**, where commands run without asking. Choose **Auto** as your default, and
**Supervised** where a mistake reaches production or a customer. A delegate cannot exceed its parent's mode.

Full access is for a throwaway worktree with no production credentials in reach, and deny rules still apply there
(`parallel-setup`). In every mode, **a refused command is an answer**: the agent stops and reports it,
and does not look for another way to the same effect.

## Limits, restarts and other traps

- **A delegate stopped by a usage limit may resume by itself** (Settings → Threads, "Resume after usage limits").
  Starting a replacement then gives you two workers on one branch. Look at the original first; if you do replace it,
  cancel it.
- **After a restart or a provider change, check who is still running** before relaunching an orchestrator. An old
  agent process can outlive its thread and keep giving orders.
- **Stopping a parent stops its delegates.** Let them finish, or note where each one is.
- **Heavy local jobs add up across threads**: full suites, image builds, browsers. Run one full suite at a time
  (`run-suite-locked`, from `parallel-setup`) and at most two heavy jobs of any kind.
- **Worktrees fill the disk.** Automatic cleanup is off until you turn it on in Settings → Worktrees; by default it
  keeps a worktree with uncommitted changes but deletes ignored files such as `.env`.
- **The desktop app probes new localhost ports with a `GET /`** (seen in December 2026; not in upstream's docs). A local test that counts requests to its own server
  sees one more than it sent.

## A first week

1. One thread, one worktree, one PR, in Auto. Have the thread watch its own PR.
2. Add a reviewer: ask the thread to delegate a review of the branch to a fresh one before the PR opens.
3. Two independent slices under one orchestrator, in a group.
4. One scheduled check that replaces something you look at by hand each morning.
