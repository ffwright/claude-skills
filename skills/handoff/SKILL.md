---
name: handoff
description: Compact the current conversation into a handoff document for another agent to pick up.
argument-hint: "What will the next session be used for?"
disable-model-invocation: true
---

Write a handoff document summarising the current conversation so a fresh agent can continue the work.

<!-- HOUSE OVERLAY (Ffinlo), 2026-09-22 — upstream says "save to the OS temp dir". Here handoffs are versioned: -->
Save to `planning-repo/docs/sessions/`, not the OS temp directory and not the sibling implementation repo the work is about. Reference sibling-repo paths absolutely.

A handoff is client-side compaction, so it must preserve what a compaction summary must preserve. Include, and be complete on these even at the cost of length:

1. Difficulties or problems that came up, and how each was handled or resolved.
2. Options or approaches raised, tried, or set aside, and why.
3. Anything asked for, decided, agreed, ruled out, or established as a preference, constraint, or boundary, stated exactly.
4. Exactly where things stand now: what is covered, settled, or completed.
5. Anything still open, unresolved, promised, or expected to happen next.
6. Details that would be hard to reconstruct: names, numbers, dates, exact wording, links, ticket keys, kept exactly.

Keep the user's words close to verbatim; condense your own reasoning to what it concluded or produced. Everything outside the six items stays short.

Include a "suggested skills" section in the document, naming which skills the next agent should call the Skill tool for.

Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.
