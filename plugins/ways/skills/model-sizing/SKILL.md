---
name: model-sizing
description: "Which Claude model tier and effort fits a step. Use before starting subagents, splitting work across agents, or choosing a model for a service or batch job."
metadata:
  version: 1.0.0
---

# Sizing a step to a model

Size by the judgement a step needs, not by the size of the whole job. Name tiers, not versions.

| Tier | Give it |
|---|---|
| Haiku | Collecting, classifying, extracting to a fixed shape, running a script and reporting it |
| Sonnet | Reading across a codebase, one review axis, drafting from known facts, building to a clear spec |
| Opus | Orchestrating, design, building across unclear seams, any verdict that gates a merge, a release or money |

1. **Split collecting from judging**, and run each at its own tier.
2. **A smaller model needs a fuller brief.** If you cannot write the brief that exactly, the step needs a larger model.
3. **The checker is at least as capable as the maker.**
4. **Improve the brief, then raise effort, then the tier.**
5. **For a service, the evals decide.** Start small and move up only where it fails.
6. **Set the tier on every spawn.** Left out, an agent takes the session's.
