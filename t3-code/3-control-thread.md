# 3. The control thread

Several leads share one computer, one usage limit and one live site, and they don't see each other's work. The control thread
does. It writes no code. It reads the other threads, keeps the shared rules, and decides whose turn it is.

I use one when three or more leads are running, or when I want work to continue overnight.

## The control file

One markdown file in the [home repo](1-new-machine.md#a-home-repo) holds the rules every thread works under, and each brief
points at it. Only control edits it, so two threads can't write opposite rules.

The [template](templates/control.md) has two parts:

- **Now.** The rules in force: which models and how many workers, what may merge or go live, what waits for me, who holds the
  release turn. Control rewrites this part.
- **Log.** Dated entries, newest first, saying what changed and why. When two entries disagree, the latest wins.

My own file started as a log and nothing else. It grew to thousands of lines within days, and its opening rules had been
replaced further down. The split is what I would start with now. I have used it less than the rest of this guide.

When I answer a question, control writes my exact words in the log, then what it took them to mean. My replies are short, and
this is where I can catch a wrong reading.

## The scheduled check

A scheduled task posts the same prompt to the control thread every 45 minutes. The [prompt](templates/scheduled-check.md)
looks at five things: stopped threads, questions waiting, releases, usage limits, and the machine.

- **Say what counts as nothing to report**, and ask for no reply then.
- **Don't use it to wait for something.** Workers report when they finish, and a watched pull request wakes its thread. The
  check is for what nobody reports, such as a worker that stopped.
- **It costs a turn each time**, and more on a long thread. Use the longest gap you can live with, and pause it when nothing is
  running.

## What it decides, and what waits

| Control decides | Waits for me |
|---|---|
| The order, when two leads want the same thing | Anything that spends money |
| Which model, and how many workers | Access, keys and passwords |
| Restarting a stopped thread | Deleting data, or changing how it is stored |
| Merging a reviewed change with green checks, in repos I have named | Turning a feature on for real users |
| Any choice that is easy to undo, with the reason logged | Messages to other people |
| | Anything a permission check refused |

Two rules make the table work:

- **A yes names the thing.** "Yes to everything" doesn't cover deleting a table that was fourth on the list. Control asks about
  each of those by name.
- **Waiting doesn't stop the rest.** A thread that needs me parks that step, adds it to the list and does its other work.

Write down what does not need asking, too. Otherwise you get asked about saving small files.

## One release at a time

Control hands out one release turn. If two changes go live together and something breaks, you don't know which did it.

Whoever has the turn:

1. Reads what is live now, and lists everything the new version contains. It often holds more than their own change.
2. Writes down how to undo it. If the release changes the database, the previous version may not run afterwards, so putting it
   back is not an undo. Those releases wait until I am awake.
3. Releases, then checks the running site as well as the release job's result.
4. Watches for a set time, says it is good or undoes it, and gives the turn back.

## Usage limits

T3 Code shows limits under **Usage → Limits**, and `t3 usage limits` prints them for an agent.

- **Write down who gets less** when an allowance runs low. For me that is the numbers on the groups.
- **Start no release on an allowance that is nearly gone.** Nobody would be there to watch it.
- **Commit and note the position before each long step**, so that a stopped thread can be picked up.
- **Look before you replace a stopped worker.** It may resume by itself at the reset, and then two are on one branch. Cancel the
  old one first.
- **Give collecting and status checks to a small model.**

T3 Code can hold more than one account, and agents from more than one provider. A second provider lets some work continue when
the first runs out. Providers have rules about using several accounts and about sharing them, so read the terms before you add
one. Keep work and personal accounts to their own projects.

## A status page

Control can write a small JSON file, and [`status_page.py`](templates/status_page.py) turns it into one page: what waits for
me, usage, the machine, and where each group is. I read that before I open any thread. The script needs Python 3.9 or later and
no packages.

```bash
cd t3-code/templates
python3 status_page.py status.example.json status.html
```

![The status page with invented data. Two decisions wait for an answer. Below them are the state of five groups, who has the release turn, two usage bars, and this computer's load and disk.](images/status-page.png)

It is a local file, and it lists your threads and open questions. Look at what is on it before you share it.
