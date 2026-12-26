# Scheduled check

Post the text below the line to the control thread, as a scheduled task that continues the conversation. Set **Delivery** to
**Queue**, so that it waits for the current turn.

---

Control check. Read **Now** in `<path>/control.md`, then look at each of these once:

1. **Threads.** List the open threads and their delegated workers. For each one that has stopped, failed or is waiting for input,
   read its last message and find the cause. Leave one that will resume at a usage reset. Cancel a stopped worker before you replace
   it.
2. **Questions.** Answer what **Now** lets you decide, and log it. Add the rest to the waiting list with a recommendation.
3. **Release turn.** If its watch time has passed, ask the holder for a verdict: good, or undone. Give the turn to the next lead in
   priority order once you have that verdict.
4. **Usage.** Run `t3 usage limits`. Under `<20>`% remaining, tell the leads to start nothing new on that allowance. Under `<10>`%,
   hold every release that would run on it.
5. **Machine.** Check load, free memory and `df -h`. If a limit in **Now** is passed, ask the lowest-priority heavy job to wait.

If something changed, update **Now** and the log, and tell only the threads it affects. If you keep a status page, update its JSON
and rebuild it.

Reply in at most five lines with what needs `<name>`, and any change they would want to know about. If there is neither, end
without a reply.

This check only watches and records. New work, merges and releases belong to the leads. If a command is refused, stop that item and
put the exact words in your reply.
