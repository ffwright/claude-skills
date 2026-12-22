# My working rules

## Effort and subagents
- `medium` effort by default; `high` when a missed case is expensive.
- No subagent for what one to three direct searches or reads answer.
- Use the sized agents: `scout` to collect, `scribe` to write up, `worker` to implement, `reviewer` for a verdict.
- At most four agents at once, on independent work. Do the remaining independent work while they run.

## Changes
- Edit in place rather than rewriting a whole file.
- Keep the change and its tests to what was asked. A bug or cleanup found on the way goes in the summary.

## Tests: several sessions share this machine
- Run the tests for what changed first, then a full suite once at the end, and skip what CI has already run green for
  this exact commit.
- Run every full suite as `run-suite-locked <command>`, with at most four workers. For runners with no environment
  cap: `php artisan test --parallel --processes=4`, `jest --maxWorkers=4`, `playwright test --workers=2`.
- Wait on a saved pid or the background-task notification. A `pgrep -f` loop matches its own shell and never ends.

## Tool output
- Decode base64 to a file; keep it out of the conversation.
- Crop and enlarge the part of an image in question before judging it.
