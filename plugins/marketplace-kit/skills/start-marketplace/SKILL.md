---
name: start-marketplace
description: "Starts a private Claude Code plugin marketplace for a team: layout, checks, a guide skill, versioning, release and ownership. Use when someone wants to share skills across a team or turn personal skills into something colleagues can install."
metadata:
  version: 1.0.0
---

# Start a plugin marketplace

A marketplace is a git repo that Claude Code installs plugins from. Getting skills into it is easy. Keeping them current,
trusted and worth their context is the work, and the template is set up for that.

## 1. Choose the first plugin

Ask what people already repeat to Claude, or correct it on. Start with one plugin that two people will use this week.
Group later skills by who would switch them on, not by topic: a plugin is the unit people opt into.

## 2. Copy the template

Copy [template/](template/) into a new private repo, and replace `your-marketplace`, `Your team` and the repository URL.
It has:

- `.claude-plugin/marketplace.json`, the list of plugins
- `plugins/guide`, a skill that answers "which of these do I want?"
- `scripts/check.py`, which fails when a plugin, a skill or a link is broken, a skill names a path on someone's laptop,
  or the guide's table and the plugins disagree
- `CONTRIBUTING.md`, with the version, review and ownership rules

Run `uv run --script scripts/check.py`, then `claude plugin validate .`, and run both in CI on every pull request.

## 3. Add the skill

Its **description** decides whether it is ever used. Say what it does and when to use it, and nothing more: every
installed description sits in every session. The body holds what Claude cannot find by looking: steps, traps, reasons.

Take out names, home paths and personal tools. For each optional tool, say what to do without it. A skill that writes
anything outside the repo shows the change and asks first.

## 4. Try it cold

Install it on a machine that is not the author's. Ask for the task in a user's own words, without naming the skill, and
check that it loads. Then ask something unrelated and check that it does not.

Have an agent that did not write the skill review it, and follow its instructions literally on a messy setup.

## 5. Release and keep it honest

- Installed copies update only when the version in `plugin.json` changes. Bump it in the same pull request.
- Every plugin has a named owner. Copied work keeps its licence, its source commit and its wording; fix it upstream.
- After each new model, remove what the model now does unprompted. Fewer skills, loaded at the right time, work better.
- Feed misses back. When a person catches what a skill should have, change the skill and keep the case.
