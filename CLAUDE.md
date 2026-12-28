# Claude Code rules for this repo

## Commands

| What | Command |
|---|---|
| Install hooks (fresh clone, once) | `uv tool install pre-commit && pre-commit install` |
| Lint + auto-fix, before `git add` | `pre-commit run --all-files` |
| Version-bump check (also runs on `git push`) | `tools/check_version_bump.sh` |
| Tests (plugin hooks) | `python3 -I -m unittest discover -s tools -p 'test_*.py'` |
| Session length and context stats, on the pipeline host (read-only) | `python3 -I tools/session_stats.py --days 30` |
| Token cost per kind / role / project / issue, on the pipeline host (read-only) | `python3 -I tools/pipeline_cost.py --hours 24` (`--since <ISO>` to compare with a rollout, `--json` per session) |
| CodeRabbit locally, before every push to a PR | `cr review --agent --base master` |
| CodeRabbit CLI install (once) | `curl -fsSL https://cli.coderabbit.ai/install.sh \| sh`, then in a new shell `cr auth login` (`cr auth login --region eu` for EU accounts) |

Run `cr review` before pushing and fix or answer everything it reports in one pass, as `agent-base` §9.5 step 5 says for review findings: the PR bot reviews incrementally (only commits it has not seen) and its hourly PR allowance is small (this repo got one per hour), so findings left for it arrive one round at a time. The CLI has a separate allowance. Limits per plan: <https://docs.coderabbit.ai/management/plans>. On the PR, read the review **body** too — "Outside diff range" findings are there, not in the threads.

Hooks: whitespace / EOF / JSON / YAML, `ruff` on Python files only — `tools/*.py`, `hooks/*.py` (it would rewrite Python examples inside markdown), `shellcheck`, agent / skill frontmatter (`name` + `description`), and on pre-push the plugin version vs `origin/master`.

## Release / version bump

`.claude-plugin/plugin.json` carries the published plugin version. **Every PR that touches `agents/`, `skills/`, `hooks/`, `runtimes/`, `template/`, or `tools/` MUST bump it.** A PR that ships the same version as `master` is broken — the marketplace will refuse to update for users.

- Always a **patch** bump (`0.5.6 → 0.5.7`) — rewording, fixes, new agents, new skills, new integrations alike, even if commits are labelled `feat:`.
- **Minor** and **major** — only on the user's explicit instruction for that release. Never propose one on your own: the version stays below `1.0` until the user decides the system is finished.
  ❌ 0.7.5 → 0.8.0 for two new agent files, proposed by the agent.
  ✅ 0.7.5 → 0.7.6 for the same change.
- `.claude-plugin/marketplace.json` `version` moves with it — always equal to `plugin.json` (the pre-push hook checks both).
- Bump goes in the same commit as the content change. One PR = one commit (unless explicitly split).

## PR workflow

- All changes go through a PR. **Never push to `master` directly**, never force-push to `master`.
- One PR can carry multiple themes if they're discovered in the same pass — use one commit per theme for a readable history, but ship one PR.
- Branch naming: `feat/<topic>`, `fix/<topic>`, `chore/<topic>`. Rename the branch if the scope drifts before opening the PR.
- Don't open a PR with the wrong version still in `plugin.json`. Check the diff before pushing.
- **Never merge before CodeRabbit has finished.** Wait for its review (or an explicit «skipped»), then fix or answer every finding. Merging an open review away is how #30 and #31 shipped unreviewed.
- Committing, pushing, opening and merging PRs each need the user's explicit «yes» for that action — a «go ahead» on the work does not cover them.

## Git safety

- Never `git push --force` to `master`, never `git reset --hard` on a shared branch.
- Never `--no-verify` / `--no-gpg-sign` unless the user explicitly asked.
- `git commit` / `git push` require explicit user OK before each batch — don't chain pushes from one "yes".
- `--amend` is normal while you work on your task branch.
- A failed pre-commit hook makes no commit: fix the cause, re-run the same command. A failed pre-push hook leaves the commit in place: fix, amend, push again.

## Product-neutral content

The plugin is a product for any team. `agents/`, `skills/`, `runtimes/`, `template/` and `hooks/` carry no names of our projects, clients, hosts or issues — examples use placeholders (`PROJ-123`, «the task stand»).

## Memory hygiene

Project rules live here (in this file). Personal preferences / tone live under `~/.claude/projects/<this>/memory/`. If a rule is universal to anyone working on this repo, it belongs in this file, not in private memory.
