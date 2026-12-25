# claude-skills

The Claude Code plugins and skills I use to ship software with agents, and a kit for starting a plugin marketplace of
your own.

I wrote most of the engineering plugins in a private marketplace at work. The plugins here are general versions,
rewritten for this repo: the method is the same, and the company's code, rules and data are left out.
[What worked](docs/what-worked.md) says what I kept, and what failed first.

[How I use T3 Code](t3-code/README.md) is a guide to running many agent threads at once: setting up a machine, organising the
threads, and one control thread that watches the rest, with templates to copy.

## Plugins

```bash
claude plugin marketplace add ffwright/claude-skills
claude plugin install review@ffwright
```

| Plugin | Skills | What it does |
|---|---|---|
| `review` | `pre-review`, `learn-from-review` | Reviews your own branch on spec, standards and correctness, then turns what a person still finds into a check or a rule. |
| `ways` | `ways-of-working`, `model-sizing`, `t3-code` | Working practice with the reasons, which model tier fits a step, and parallel threads in T3 Code. |
| `setup` | `parallel-setup`, `home-repo` | Settings for several agents on one machine (deny rules, worker caps, a one-suite-at-a-time lock, a status line, four sized subagents), and a private tracker for work across repos. |
| `evals` | `eval-gate` | A gate for prompt and model changes: code checks, a calibrated judge, a paired baseline, a spend cap. |
| `marketplace-kit` | `start-marketplace` | A template for a team marketplace, with a checker, a guide skill and contribution rules. |

## Skills

The older skills are plain folders built around an issue tracker in markdown (`tracker/` maps and numbered issues).

```bash
git clone https://github.com/ffwright/claude-skills
cp -r claude-skills/skills/* ~/.claude/skills/
```

Then install the upstream base pack these compose with — Matt Pocock's
excellent [mattpocock/skills](https://github.com/mattpocock/skills) (MIT).
The ones I use daily: `grilling`, `grill-with-docs`, `domain-modeling`,
`wayfinder`, `triage`, `to-spec`, `tdd`, `diagnosing-bugs`,
`codebase-design`, `prototype`, `research`, `resolving-merge-conflicts`,
`writing-for-agents`, `teach`. Fetch each as a plain folder (stays
editable) rather than via the plugin marketplace — and don't run its
`setup-matt-pocock-skills` if you already hand-maintain your repo configs.

## What's in `skills/`

| Skill | What it does |
|---|---|
| `ask-matt` | Router: which skill/flow fits the situation. Start here. |
| `implement` / `to-tickets` | Tracker-driven build loop: claim → build → pre-review gate → merged ≠ done. |
| `gitbutler` | Drive version control with the GitButler `but` CLI. |
| `babysit-sessions` | Walk a multi-session dependency graph, one fresh session per slice. |
| `grill-me` | My original scoping interview (see also upstream `grilling`). |
| `handoff` / `zoom-out` / `edit-article` | Session handoffs, altitude checks, prose editing. |
| `jira-triage` | Label-based triage state machine on a Jira board. |
| `git-guardrails-claude-code` | Hooks that block destructive git commands. |
| `vpn-bridged-deploy` / `mirror-base-images` | Infra plays for split-network environments (build off-VPN, push on-VPN; mirror base images past registry rate limits). |

## Attic

`attic/` keeps skills I no longer maintain here: `pre-review`, `review-pr`, `pr`, `frontend-guardrails` and the
`shared/` notes they use. The install command above skips them. `ask-matt`, `implement` and `babysit-sessions` still
name some of them. The `review` plugin replaces `pre-review`; for the rest, use Claude Code's built-in `/code-review` or
copy the old ones across.

## Adapting to your org

These are sanitized from a real setup: placeholders like `your-workspace`
(Bitbucket workspace), `planning-repo` (the repo holding `tracker/` and
programme docs), `registry.internal:5000`, and `your-org.atlassian.net` mark
the spots to replace with your own values. Skills marked "HOUSE OVERLAY" in
comments are forks of mattpocock/skills equivalents, rewired for this
workflow — attribution and thanks to Matt Pocock (MIT).

## License

MIT — see [LICENSE](LICENSE). Portions adapted from
[mattpocock/skills](https://github.com/mattpocock/skills) (MIT, © Matt
Pocock).
