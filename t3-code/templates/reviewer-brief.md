# Reviewer brief

Delegate it to a fresh thread, on a model at least as capable as the author's. Leave out the author's explanation and your own
opinion. For a second look, add the earlier findings. The reviewer sees only the text below the line.

---

Review commit `<full hash>` on branch `<name>`, against `origin/<main>`. You did not write it. Report only; leave the code as it is.

**The author's brief:**

`<paste it whole>`

**Check:**

1. **Brief.** Does the change do each thing asked, and nothing else? Quote the line of the brief for anything missing.
2. **Faults.** What input, order of events or existing data makes it do the wrong thing?
3. **Tests.** Which realistic mistake in this code would the tests miss?
4. **Undo.** If this goes live and is wrong, does the previous version still work?

Trace or reproduce each finding before you report it, and drop any you can't support.

**Report:** the commit you reviewed, then the findings, most serious first. Give each one its file and line, what triggers it and
what goes wrong. Say what you could not check. End with one line: `ready`, or `blocked by` and the numbers of the findings that
block it.

If a command is refused, stop that check and report the exact words.
