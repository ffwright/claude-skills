---
name: parallel-setup
description: "Sets up Claude Code for running several agents at once on one machine: effort, permission mode, deny rules, test-worker caps, a one-suite-at-a-time lock, a context status line, sized subagents and a short personal CLAUDE.md. Use when someone asks how to configure Claude Code for parallel work, or runs out of memory or usage with several sessions."
metadata:
  version: 0.1.0
  author: ffinlo
---

# Parallel setup

Bring a person's own Claude Code configuration up to these defaults for parallel work. Every piece is optional
and stands alone. Their existing choices win: propose, show the diff, and write only what they agree to.

The **config folder** below is `~/.claude`, or wherever `CLAUDE_CONFIG_DIR` points.

## 1. Read what is there

`settings.json` can hold tokens, so read only the parts this skill touches, and never open or print the whole file:

```bash
jq '{model, modelSettings, statusLine, env_names: (.env // {} | keys),
     permissions: (.permissions // {} | {defaultMode, deny, allow_rules: (.allow // [] | length)}),
     workers: (.env // {} | {PYTEST_XDIST_AUTO_NUM_WORKERS, VITEST_MAX_WORKERS})}' settings.json
```

It counts the allow rules rather than listing them: a rule saved from an approved command can carry a token.

Read the config folder's `CLAUDE.md`, list its `agents/`, and find the cores and memory (`sysctl -n hw.ncpu
hw.memsize` on a Mac, `nproc; free -g` on Linux and WSL). Either file may not exist yet.

Done when you can give one line per row of the table below: already set, different, or missing.

## 2. Propose

| Piece | What it does | From |
|---|---|---|
| `medium` effort | The default on current Opus and Sonnet. Use `/effort high` when a missed case is expensive (a review that gates a merge, a bug in unfamiliar code, a contract or schema change). `/effort` saves the level for that model, so go back to `medium` after. A top-level `effortLevel` in personal settings is ignored for current models | nothing to add |
| `auto` permission mode | A classifier reviews what no rule decides, so a session keeps moving without approving everything. It is Claude Code's built-in default, so set `permissions.defaultMode` only to undo an older choice | nothing to add |
| Deny rules | Stop the commands that lose work, and keep key files and `.env` unread, in every mode, bypass included. `--force-with-lease` still works. They match the command as written, so they catch accidents and are not a security boundary | [settings.json](assets/settings.json) |
| Test-worker caps | pytest-xdist and vitest start about one worker per core. Three sessions doing that at once ran a 24 GB Mac out of memory | [settings.json](assets/settings.json) |
| Suite lock | One full test suite at a time across every session on the machine | [run-suite-locked.sh](assets/run-suite-locked.sh) |
| Status line | Tokens in context, amber from 100k: the cue to hand off or compact. Needs `jq` | [statusline.sh](assets/statusline.sh) |
| Sized subagents | `scout`, `scribe`, `worker` and `reviewer`, each with its model tier and effort fixed, so a spawn stops inheriting the session's | [scout](assets/agents/scout.md), [scribe](assets/agents/scribe.md), [worker](assets/agents/worker.md), [reviewer](assets/agents/reviewer.md) |
| Personal `CLAUDE.md` | The few rules above that are instructions rather than settings | [CLAUDE.template.md](assets/CLAUDE.template.md) |

Fit it to them before showing it:

- **Workers:** 4 suits 24 GB with several sessions; use 2 at 16 GB. Someone who runs one session at a time needs no
  cap.
- **Deny rules they already work around:** drop any that would block something they do on purpose. An allow rule
  cannot carve an exception out of a deny rule.
- **An agent of the same name:** show both and let them pick.

Show the exact diff and ask which pieces they want.

## 3. Write

1. Copy each file that exists to `<name>.bak-<date and time>` beside itself. A backup is never overwritten.
2. **Merge** into `settings.json` with `jq`, from the file to one made by `mktemp` in the same folder, which
   only they can read (start from `{}` if there is none): add the
   keys they chose, append the new entries to `permissions.deny`, and keep everything else. Replace the original only
   once `jq empty` accepts the temporary file. If `settings.json` is a symlink, write to its target.
3. Copy the scripts to `~/.local/bin/` (make it if needed) as `run-suite-locked` and `claude-statusline`, and
   `chmod +x` them. If `command -v run-suite-locked` finds nothing, `~/.local/bin` is not on their `PATH`: give them
   the line for their shell's rc file. Copy the agents they chose into the config folder's `agents/`.
4. Add the template's rules to their `CLAUDE.md`, leaving out any it already states.

## 4. Check

- `run-suite-locked true; echo $?` prints `0`.
- `echo '{}' | claude-statusline` prints `Claude`.
- The step 1 command shows the new values, and `jq keys` lists every key the backup has.
- In a **new** session, the status line shows, `/agents` lists the new agents, and `/status` shows no settings error.

Report what changed, the backups' paths, and what they turned down.

## Next

Running the threads themselves in T3 Code: the `t3-code` skill. Rules for one repo (its hooks, its allow list, its
`CLAUDE.md`) belong in that repo.
