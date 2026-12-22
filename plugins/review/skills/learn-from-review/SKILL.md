---
name: learn-from-review
description: "Turns what a human reviewer found, and our pre-review missed, into a check or a checklist rule, then proves the change catches it. Use after a teammate's review lands on a pull request we pre-reviewed."
metadata:
  version: 1.0.0
---

# Learn from a review

When a person finds something the pre-review did not, the pre-review has a defect. Fix that as well as the code.

## 1. Classify every finding

Split the reviewer's comments into single findings and look each one up in the pre-review report:

| Outcome | Meaning | Usual fix |
|---|---|---|
| Raised | Same place, same point | None; or stop pull requests going out with it open |
| Dismissed | We found it and dropped it | Require quoted evidence for that kind of dismissal |
| Vague rule | A rule covers it, but its check would not find this case | Name the missing step in the rule |
| No rule | Nothing covers it | A check, or a new rule |
| Never looked | No axis reads that part of the change | Add it to an axis |

Done when every finding has one outcome and the report line, or its absence, is quoted.

## 2. Judge requests for tests

A request for a test is not a miss by itself. Write the sentence: the realistic edit or input that breaks the code, and
what goes wrong for a user. If it holds and no test covers it at a public seam, add the smallest one. If it cannot be
written, draft a reply that gives the reason and let the author send it.

## 3. Prefer a check to a rule

If a linter, a type or a short script can decide it, build that. A rule costs attention in every review and can still be
missed. Write a rule only for what needs judgement: what to look at, what makes it a finding, and one invented example.

## 4. Prove it

Keep the case: the commit, the finding, and what the pre-review should say. Replay the one axis that missed it, on that
commit, without telling it what to look for. Then replay a clean change to see that it stays quiet. Keep the rule only
if it catches the first and says nothing about the second.
