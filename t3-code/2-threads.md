# 2. Threads and groups

The rules for delegating, reviewing and waiting are in the [`t3-code` skill](../plugins/ways/skills/t3-code/SKILL.md), which
agents read too. This page is about keeping the list readable.

## Groups are goals

```
Control
    Control                      pinned
1 Swaps
    Swaps (lead)
2 Search
    Search (lead)
3 Phone app
    Phone app (lead)
Reviews
    Reviews (lead)
```

- **Name a group after what it is for**, in words a friend would understand. Names taken from repos, or from batches of work,
  stop meaning anything after a week.
- **Number them in priority order.** When the machine or the usage limit is tight, everyone can see what goes first, agents
  included. The number is only part of the name, and it doesn't sort the list.
- **Keep it to about six.** I stop reading a longer list.
- **Keep support work out of the feature groups.** Reviews and control serve all of them.
- **Give each group its own icon and colour.** I can find a group by its colour before I have read its name. Pick an icon that
  suggests the goal, such as a magnifying glass for search, and don't use a colour twice.

You can set groups up in two ways:

- **Let an agent do it.** This is what I mostly do. When I start a new goal, my control thread makes the group, names it and picks
  an icon and a colour that no other group has. It does this well without being told which to use. Any thread can do the same
  if you ask it.
- **Do it yourself.** Choose **Add to group…** in a thread's menu in the sidebar and type a name. Then choose **Edit group** in the
  group's **⋯** menu to change its name and icon.

## One lead each

The lead has "(lead)" in its title. It holds the plan, briefs the workers, reads what they send back and brings me the
decisions. If I think of something about search, I tell the search lead.

Leads delegate to workers and reviewers. T3 Code doesn't put delegated threads in a group, so there is nothing to sort by
hand.

**A new subject doesn't always need a new thread.** I start one for a new goal, or for work that has to run separately.
Anything else goes to the lead that has the background.

**One branch per feature in each repo.** Two workers in the same files cost more in merging than they save. When one piece
needs another's result, the lead runs them in order.

## What a worker gets

A worker starts knowing nothing, so the brief has to carry it: the goal, the worktree, what is already ruled out, what it
may not do, and the report I want back. Copy the [worker brief](templates/worker-brief.md) and the
[reviewer brief](templates/reviewer-brief.md).

Every brief names the model and effort. Left out, a worker takes its lead's.

A reviewer gets a fresh thread, the original brief and the diff. It doesn't get the author's explanation, because that would
steer it to the same conclusion.

## Folding and settling

Before a finished thread is settled, it is folded into its lead:

1. The finished thread writes a handover: what is done, which pull requests are open, what is left, what waits for me.
2. The lead reads it and confirms it has taken those on.
3. The thread is settled.

Don't settle a thread that has a message queued, a pull request it is watching, or a question you haven't answered. Settle and
don't archive, because a scheduled task that posts to an archived thread fails.

After that, whatever is left in the list needs somebody.

## To tidy a list you already have

Paste this into any thread:

> List my open T3 threads across all projects. Propose up to six groups by goal, in priority order, with one lead each, and a
> different icon and colour for each group. Show me which threads fold into which lead, and which can be settled. Change nothing
> until I say yes.
