# Worker brief

Delegate it with its own worktree, and set the model and effort. The worker sees only the text below the line.

---

**Goal:** `<one sentence: what is true when this is done>`

**Ticket:** `<path or link>`. **Rules in force:** the **Now** section of `<path>/control.md`.

**Where:** the `<name>` repo, in the worktree you were started in. Base: `origin/<main>`. Branch: `<name>`.

**Known already:** `<facts the code won't show, and where each came from>`

**Ruled out:** `<what was tried or decided against, and why>`

**Done when:**

- `<behaviour someone can check>`
- The tests for what you changed pass.
- One full suite passes through `run-suite-locked`, or CI has passed it on this commit.

**Limits:**

- Change what the goal needs. Report other faults as follow-ups.
- Commit on your branch. Push and open a pull request: `<yes or no>`. Merging, releasing and messaging people stay with the lead.
- Use invented data in tests.
- Give anything that loops a time limit and an output limit. Run containers with `--rm`.
- If a command is refused, stop and report the exact words, and why you wanted it.
- Commit and note your position before each long step. If you are resumed, check what already happened first.

**Report:** the branch and commit, what you ran and its real result, what you did not check, follow-ups, and any question with your
recommendation.
