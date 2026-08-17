# claude-skills

The Claude Code skills I use day-to-day: a workflow built around an
issue-tracker ledger (`tracker/` maps + numbered issues), grill-before-build
scoping, and pre-review-before-PR discipline. Published so teammates (and
anyone else) can install the same setup.

## Install

Skills are plain folders in `~/.claude/skills/<name>/`.

```bash
git clone https://github.com/ffwright/claude-skills
cp -r claude-skills/skills/* ~/.claude/skills/
```

Then install the upstream base pack these compose with — Matt Pocock's
excellent [mattpocock/skills](https://github.com/mattpocock/skills) (MIT).
The ones I use daily: `grilling`, `grill-with-docs`, `domain-modeling`,
`wayfinder`, `triage`, `to-spec`, `tdd`, `diagnosing-bugs`,
`codebase-design`, `prototype`, `research`, `resolving-merge-conflicts`,
`writing-great-skills`, `teach`. Fetch each as a plain folder (stays
editable) rather than via the plugin marketplace — and don't run its
`setup-matt-pocock-skills` if you already hand-maintain your repo configs.

## What's here

| Skill | What it does |
|---|---|
| `ask-matt` | Router: which skill/flow fits the situation. Start here. |
| `pre-review` | Three-axis self-review (Spec / Standards / Correctness) with multi-agent verification. Run before every PR. |
| `review-pr` | Review a teammate's Bitbucket PR end-to-end and post it. |
| `implement` / `to-tickets` | Tracker-driven build loop: claim → build → pre-review gate → merged ≠ done. |
| `pr` | Generate the PR description from the branch. |
| `gitbutler` | Drive version control with the GitButler `but` CLI. |
| `babysit-sessions` | Walk a multi-session dependency graph, one fresh session per slice. |
| `grill-me` | My original scoping interview (see also upstream `grilling`). |
| `handoff` / `zoom-out` / `edit-article` | Session handoffs, altitude checks, prose editing. |
| `jira-triage` | Label-based triage state machine on a Jira board. |
| `frontend-guardrails` | React/TS team guardrails. |
| `git-guardrails-claude-code` | Hooks that block destructive git commands. |
| `vpn-bridged-deploy` / `mirror-base-images` | Infra plays for split-network environments (build off-VPN, push on-VPN; mirror base images past registry rate limits). |
| `shared/` | Common references (e.g. Bitbucket PR REST recipes). |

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
