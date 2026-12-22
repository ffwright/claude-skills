---
name: eval-gate
description: "A gate for shipping a prompt or model change: cases, code checks for hard rules, a calibrated judge, a paired baseline, a spend cap and a person who decides. Use when building evals or deciding whether a prompt change may ship."
metadata:
  version: 1.0.0
---

# The eval gate

## Before the first prompt edit

1. **Write the gate down:** the margin, the hard rules, the spend cap and who decides. Set later, it bends to the result.
2. **Version the cases** and record which version each run used. Mark invented cases as invented.
3. **Keep personal data out.** Real requests enter only after redaction, and someone checks the diff for names.
4. **Check hard rules in code**, pass or fail on every case. Never average them.
5. **Use a model as judge only for what code cannot check**, and calibrate it against human labels first.
6. **Calibrate on bad answers too.** Real answers are mostly good, so a judge that passes everything looks accurate.
   Write answers that each break one criterion, have them labelled blind, and report false passes and false fails apart.

## Running it

- **A person starts a full run.** By default the runner prints the estimate and calls no model.
- **Pair the arms:** baseline and candidate on the same code and the same cases, or the difference means nothing.
- **Calibrate the noise.** Run the baseline against itself. Whatever that flags is the size of difference to ignore.
- **Confirm a dropped case on fresh runs** before calling it a regression.
- **Put the spend cap in the runner** and report what was spent.
- **Keep every answer.** When a judge changes, score the stored answers again; do not pay to generate new ones.
- **Test what ships:** the product's own system prompt and endpoint, not a coding session standing in for it.

## Reading it

- **A set that passes completely, twice, has stopped measuring.** Add harder cases or label it regression-only.
- **Ship by moving a pointer** to the new prompt version, keep the old one to go back to, and check a live trace to see
  that the new version is the one answering.
