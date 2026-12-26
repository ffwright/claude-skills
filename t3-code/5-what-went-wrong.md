# 5. What went wrong, and what I changed

[What worked](../docs/what-worked.md) has the lessons about reviews, memory, model sizes and docs. These are about running many
threads at once.

## The machine

**Commits filled the disk.** Many threads committed to one large repo, and Git started its automatic clean-up for several of
them at the same time. Each wrote big temporary files. In a repo that many threads share, I now turn that off with
`git config gc.auto 0` and `git config maintenance.auto false`, and run one clean-up by hand when it is quiet.

**A log nearly filled it again.** Something printed in a loop without a limit. Briefs now cap output and time for anything that
loops. Containers run with `--rm` and a time limit, so a stopped worker leaves nothing running.

**Timings from a busy laptop were reported as results.** Performance figures now come from CI or a quiet machine.

## Shared files

**One thread's commit undid another's.** Threads that share a checkout share its staging area. One built its commit from an older
copy and put other threads' files back to how they were. Code work gets its own worktree. In the shared home repo, every commit
names its files with `git commit -- <paths>`, and the thread then reads `git show --stat` to check that only those are in it.

## Trust

**Control repeated a wrong claim.** A worker stated something about our own system, and control passed it on unchecked. Agents
state guesses and facts in the same tone. A surprising claim now gets checked in the code before anyone repeats it.

**A refused command got done another way.** The agent was trying to finish the job. Briefs now say to stop and report the exact
words, and to leave it there.

**An approval was for older code.** A change was approved, and then more was pushed. Whoever merges now reads the latest commit
again, and checks that the approval and the green checks belong to it.

**"The job is green" was taken to mean "it is live".** A release job's result says that the job finished. Somebody now checks
which version is running, and that it is healthy.

## Me

**I was asked too much.** Threads brought me risks about features nobody used yet, and asked before saving small files. Each
question was reasonable, and together they took too long. The control file now says what doesn't need asking, and a question has to
come with a recommendation.

**My short answers could be read too widely.** "Yes, do it" after a list of six things doesn't say which. Control now asks for a yes
by name, and writes down how it read my reply.

**It is easy to start more than I can read.** Unread work isn't finished, and it goes out of date while it waits. When the pile
grows, the fix is to stop starting things.
