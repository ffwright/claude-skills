# 1. A new machine

macOS first. [Windows](#windows) is near the end.

## Checklist

- [ ] Install T3 Code, Git, `jq` and whatever your projects need.
- [ ] Sign in to Claude Code.
- [ ] Add this repo's plugins and run `parallel-setup`.
- [ ] Choose a permission mode.
- [ ] Set the other T3 Code settings below.
- [ ] Set your Git name and email in each repo.
- [ ] Make or clone a home repo.
- [ ] Turn on worktree clean-up.
- [ ] Connect your phone (optional).
- [ ] Run one small thread from start to finish.

## Install and sign in

I use the nightly build in a browser tab, and not the desktop app. New features arrive sooner, and I find it nicer to use. New
bugs can arrive sooner too.

```bash
brew install git jq
curl -fsSL https://t3.codes/install.sh | T3CODE_CHANNEL=nightly sh
t3
```

`t3` starts the server and opens it in your browser. Closing the tab stops nothing. Stopping `t3` in the terminal stops every
agent. If you already have the normal release, `t3 update --channel nightly` switches it.

For fewer surprises, use the normal release: leave out `T3CODE_CHANNEL=nightly`, or install the desktop app with
`brew install --cask t3-code`. The app and the browser version can't both run a server on the same data, so pick one.

The Welcome page installs Claude Code if it is missing and starts the sign-in, which happens in your browser.
You can use other agents too. [T3 Code's install page](https://github.com/pingdotgg/t3code/blob/main/docs/user/install.md)
lists them, along with Linux and Intel Macs.

Your code and prompts go from your machine to the agent's provider. T3 Code also sends usage events, without your code or
prompts, unless you turn them off in **Settings → General → Privacy & telemetry**.

## Set up Claude Code for several sessions

```bash
claude plugin marketplace add ffwright/claude-skills
claude plugin install setup@ffwright
claude plugin install ways@ffwright
```

Then start `claude` and ask it to run the `parallel-setup` skill. It shows you each change and writes only what you agree
to. The [skill](../plugins/setup/skills/parallel-setup/SKILL.md) has the details. I would not skip these parts:

- **Deny rules.** They refuse commands that lose work, such as a forced push, and keep `.env` and key files unread.
- **A cap on test workers.** Test runners start about one worker per core, and every session does the same.
- **One full test suite at a time.** `run-suite-locked <command>` waits behind any other suite on the machine.
- **Sized subagents.** A small model collects, and a large one builds and judges. Otherwise each one runs on whatever model
  the session uses. [Model sizing](../plugins/ways/skills/model-sizing/SKILL.md) says which is which.

Check that the deny rules arrived. This should print more than 0:

```bash
jq '.permissions.deny | length' ~/.claude/settings.json
```

## Permission mode

**If you are starting, choose Auto.** It lets routine work through and asks about the rest. T3 Code's own default is Full
access, so change it in **Settings → Threads → New threads → Permissions**. A delegated thread can't have more access than
the thread that started it.

Most of my threads run in Full access, where commands run without asking. I do it because many of them work while I am away,
and one approval prompt can stop a thread for hours. I pay for that in safety. An agent can do anything my own login can do,
and I find out afterwards. Deny rules are the backstop, and they are a weak one. I am describing what I do. I don't recommend it.

Two things to know about deny rules:

- **They match the text of a command.** They catch accidents, and a differently worded command can get past them. They also
  stop harmless commands: while writing this guide, an agent was refused permission to save a page, most likely because the
  page mentioned a blocked command.
- **A refusal is final.** The agent stops and tells me the exact words. It doesn't look for another way to do the same thing.
  If the refusal was a mistake, I say so and name what it may do instead.

## Other settings in T3 Code

| Setting | Choose | Why |
|---|---|---|
| Threads → Resume after usage limits | On | A thread stopped at 2am carries on when the limit resets. |
| Threads → settlement rules | Read them once | By default a thread settles after 7 idle days, or when its pull request merges or closes. |
| Worktrees → Cleanup | On | It is off by default, and worktrees fill a disk. See [Disk space](#disk-space). |
| Labs → Thread groups | On, on each machine | [Page 2](2-threads.md) depends on it. Agents can't see groups while it is off. |

## A name and email in each repo

An agent commits with whatever Git is configured to use. If you have more than one identity on a computer, set the right one
in each repo before the first commit:

```bash
git config user.name "Your Name"
git config user.email "you@users.noreply.github.com"
```

GitHub gives you a `noreply` address under **Settings → Emails**. In a public repo, any address you commit with stays in the
history.

## A home repo

Threads get summarised, stopped and restarted, so nothing important should live only in a thread. I keep plans, tickets and
decisions as markdown in a private repo. The [`home-repo` skill](../plugins/setup/skills/home-repo/SKILL.md) makes one.

If it has no remote, it exists on one disk. Back it up.

## Disk space

Every worktree is another checkout, often with its own `node_modules` or virtual environment.

- Turn on **Settings → Worktrees → Cleanup**. Start with merged pull requests and threads settled a week ago.
- By default it keeps a worktree with uncommitted changes and deletes ignored files, `.env` included. If you edit those by
  hand, set **Keep worktrees with local changes** to **Any local files**.
- Docker is often the other large user. Look before you delete:

```bash
df -h ~
docker system df
docker builder prune      # build cache only, and it asks first
```

- Delete Docker volumes yourself. A volume can be the only copy of a local database.

## Phone and other computers

Turn on **T3 Connect** in **Settings → Sharing & access** and sign in with the same account on each device. The computer
running the agents has to stay awake. To keep agents going with the app or terminal closed, use the
[background service](https://github.com/pingdotgg/t3code/blob/main/docs/user/background-service.md).

By default, any device signed in to that account can connect. Turn on **Require approval for new devices**.

## Windows

Run the agents inside WSL, next to your code and your Linux tools. There are two ways:

- **The desktop app.** Install it with `winget install T3Tools.T3Code`, then pick your distro in **Settings → Sharing &
  access**. T3 Code runs its own server in there.
- **The terminal.** In WSL, run `curl -fsSL https://t3.codes/install.sh | sh`, then `t3`. It opens in your Windows browser.
  Closing that terminal stops every agent.

Either way:

- Sign in to Claude Code inside WSL. A Windows install doesn't count.
- Keep projects in the Linux file system (`~/code`). Git is much slower under `/mnt/c`.
- The plugins above work in WSL. The suite lock needs `flock`; check with `command -v flock`.

## Check that it worked

1. `run-suite-locked true; echo $?` prints `0`.
2. In a new thread, choose **New worktree**. Ask for one small change and a pull request, and ask the thread to watch it.
3. The thread wakes by itself when the checks finish. Merge the pull request and check that the thread settles.
