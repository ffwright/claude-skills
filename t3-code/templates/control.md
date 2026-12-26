# Control file

Every thread reads **Now** before it starts work, and again before any step it can't undo. Only the control thread edits this
file. It rewrites **Now** in place and adds to **Log**. If the two disagree, the later time wins.

## Now

Updated: `<date, time and time zone>`

**Priority:** 1 `<goal>`, 2 `<goal>`, 3 `<goal>`.

**Workers:** at most `<3>` per lead and `<6>` in total. Name the model and effort in every brief.

| Step | Model and effort |
|---|---|
| Production code, and any verdict that decides a merge | `<large>`, high |
| Leading, and ordinary reviews | `<large>`, medium |
| Writing up known facts | `<mid>`, medium |
| Collecting, and status checks | `<small>`, low |

**Machine:** one full test suite at a time, through `run-suite-locked`. At most `<2>` heavy jobs of any kind (suites, image builds,
browsers). Start none with less than `<15 GB>` of disk free.

**Go ahead without asking:**

- Reversible choices. Log the reason.
- Small files in your own worktree or scratch folder.
- Merging in `<repos>`, when a fresh reviewer has passed this exact commit and its checks are green.

**Waits for `<name>`, asked by name:** spending money, access and keys, deleting data, database changes in production, turning a
feature on for users, messages to other people, anything a permission check refused. Park the step, give control the question with
your recommendation, and carry on with other work.

**Release turn:** `<free, or: lead, version, start time, watched until, how to undo>`

**Holds:** `<what is held, why, and what lifts it>`

**Usage:** `<allowance>`: `<use, go easy or stop>`, resets `<time>`.

**Waiting for `<name>`:**

1. `<question>` Recommendation: `<answer>`. Holds up: `<what>`.

## Log

Newest first. Quote `<name>`'s words exactly, then say how you read them.

### `<date and time>`

`<What changed, why, and which threads were told.>`
