---
name: home-repo
description: "Sets up a private repo for work that spans several code repos: a markdown tracker, decisions and review reports. Use when someone asks where to track or plan work across repos."
metadata:
  version: 1.0.0
---

# Home repo

A git repo of the person's own that holds the state no single code repo can. It needs no remote.

1. Ask where it should live and what it is called. If one exists, read it and offer only what is missing.
2. Create this, and commit it to `main`:

```
CLAUDE.md                          what lives here; commit to main, no branches
tracker/README.md                  the statuses below
tracker/<effort>/README.md         the goal, the decisions, what is out of scope
tracker/<effort>/issues/01-slug.md one issue per file
docs/decisions/                    one file per decision, with the reason
docs/reviews/                      pre-review reports, named by branch and commit
```

An issue starts with:

```
Status: ready        # ready, claimed, in-review, merged, deployed, done, dropped
Blocked by: none
Repo:
Branch:
```

followed by what to build, how to tell it works, and what is ruled out.

3. Move one real piece of work into it with the person, so the shape fits how they work.

An agent sets `Status: claimed` and commits before it starts, so that a second one skips the issue. `done` needs a
deployment, or a line saying why none is needed. Nobody else can open this repo: quote from it, never link to it.
