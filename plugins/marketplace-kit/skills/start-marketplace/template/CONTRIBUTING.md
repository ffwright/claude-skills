# Contributing

Every change is a pull request, reviewed by someone who did not write it, with the checks green.

1. Edit `plugins/<plugin>/skills/<skill>/SKILL.md`. A new plugin or skill also needs its row in the guide, and a new
   plugin an entry in `.claude-plugin/marketplace.json`.
2. Bump `version` in the plugin's `plugin.json`: patch for wording, minor for behaviour, major when something people
   rely on stops working. Without a bump, nobody's installed copy changes.
3. Run `uv run --script scripts/check.py` and `claude plugin validate .`.
4. In the pull request, say what now behaves differently and how you tried it.

## Rules for a skill

- The description says what it does and when to use it.
- No home paths, personal tools or names of people. No secrets, and no customer data in examples.
- No counts or line numbers that will drift. Give the command that finds them.
- Files are named relative to the skill, so an installed copy can find them.

## Owners

| Plugin | Owner |
|---|---|
| `guide` | |

Work copied from elsewhere keeps its licence file and a note of the source commit. Change it at the source.
