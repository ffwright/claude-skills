# How I use T3 Code

[T3 Code](https://github.com/pingdotgg/t3code) is an app that runs coding agents on your own computer, each in its own
thread. This is how I set it up, and how I run many threads at once without losing track of them. I wrote it for friends
who code, and for myself on the next computer.

It covers my habits. For what a button or setting does, I link to
[T3 Code's own docs](https://github.com/pingdotgg/t3code/tree/main/docs/user), because the app changes most weeks. I
checked the settings named here against those docs on 25 December 2026.

![Diagram. A person gives answers to a control thread and to three leads. The control thread and the leads all read one control file, which only control edits. Each lead starts workers in their own worktrees. A reviewer that did not write the code checks the work before it is merged.](images/layout.svg)

The project in the picture is invented. There are four kinds of thread:

- **Leads.** One per goal. A lead holds the plan, starts the work and reads the results.
- **Workers.** Each builds one piece in its own copy of the repo, then reports to its lead.
- **Reviewers.** Each gets the brief and the diff in a fresh thread, because authors miss their own mistakes.
- **Control.** One thread that watches the others, keeps the rules in a file, and says whose turn it is to release.

I talk to the leads and to control. I rarely open a worker.

## Where to start

| You want to | Read |
|---|---|
| Set up a computer | [1. A new machine](1-new-machine.md) |
| Keep more than three threads in order | [2. Threads and groups](2-threads.md) |
| Leave threads running while you do something else | [3. The control thread](3-control-thread.md) |
| See it working | [4. A day with it](4-a-day.md) |
| Avoid my mistakes | [5. What went wrong](5-what-went-wrong.md) |
| Copy something | [Templates](templates/) |

Start with pages 1 and 2. Add a control thread when you have three or more leads, or when you want work to carry on while
you are away. With fewer, it is one more thread to read.

## What it costs

- **Usage.** Every worker, reviewer and scheduled check draws on the same allowance as your own typing. Working this way can
  use up a weekly limit before the week ends. I have no before and after figures to show that it is worth it.
- **Your machine.** Test suites, builds and browsers use a lot of memory, and several at once can run a laptop out of it.
  [Page 1](1-new-machine.md) has the limits I put on them.
- **You.** It needs a person several times a day: to decide, to approve releases, and to notice when a confident report is
  wrong. More threads need more of that. If you can't read what they produce, start fewer.
