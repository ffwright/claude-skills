# Templates

Copy these into your own home repo and edit them. Text in `<angle brackets>` is yours to fill in.

| File | What it is |
|---|---|
| [control.md](control.md) | The control file: rules in force, then a log |
| [scheduled-check.md](scheduled-check.md) | The prompt for the control thread's scheduled check |
| [worker-brief.md](worker-brief.md) | What a worker is given |
| [reviewer-brief.md](reviewer-brief.md) | What a reviewer is given |
| [status_page.py](status_page.py) | Turns a JSON file into a one-page status report |
| [status.example.json](status.example.json) | Invented data for it, which also shows the format |

To start a control thread, open a thread in your home repo, pin it, and paste:

> You are the control thread. You write no code. Read `<path>/control.md` and keep it current; you are the only one who edits it.
> List the open T3 threads and tell me which lead owns each one, what waits for me, and anything two threads are both changing.
> When I start a new goal, put its lead in a group with a short name, and an icon and colour no other group uses.
> When I have confirmed the rules, schedule the prompt in `<path>/scheduled-check.md` to this thread every 45 minutes.
