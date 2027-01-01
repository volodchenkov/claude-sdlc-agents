# Runtime: Antigravity (`agy`)

Your spawn prompt has the line `Runtime: agy`: plane-conductor runs this role directly in `agy -p` (`--print`), not in Claude Code. The role prompt and every skill it names apply unchanged, except for the overrides below. Where a rule says «Claude», «Skill», «slash-command» or Claude Code tool names (`Read`, `Write`, `Edit`, `Bash`, `Agent`), this file says what to do instead.

## 1. Skills — read them by path, before anything else

Antigravity has no `Skill` tool. Your prompt carries a `Skills:` block: one line per skill, `<name>: <absolute path to SKILL.md>`, resolved by the conductor from the installed plugins (or discovered from `skills/<name>/SKILL.md`). Besides `agent-base`, `plane-operations`, `artifact-templates` and your role's `skills_extra`, it always lists `step-execution-discipline` and `code-review-discipline`.

- Read, in full, via `read_file` before Step 0: `agent-base`; a pipeline role also its `pipeline.md`, `plane-operations` with its `plane-api.md`, and `artifact-templates`; a coder also its `coder.md`; and every skill in your role declaration's `skills_extra` not marked optional there (an optional one missing from the block is skipped). A skill a rule names later (`step-execution-discipline` from the PLAN template, `code-review-discipline` below) — read it from the block when that rule applies. Note: Antigravity truncates auto-loaded skill bodies at 24 KB and `read_file` caps each call at 46 KB / 800 lines — always read large skills (`agent-base/pipeline.md`, `artifact-templates/SKILL.md`) via `read_file` and continue with `StartLine` / `ByteOffset` until EOF so later sections (§9.6–§9.7) are never missed.
- A file the skill points to (`references/…`, `plane-api.md`) is relative to that `SKILL.md`'s directory.
- A required skill missing from the block, or a path that does not read → first print `BLOCKED — skill <name> not available under agy runtime: <path or "missing">` as output (the run log keeps it whatever Plane does), then the blocking question of `plane-api.md` §6.9, done without the skill: `pickup_issue(issue_uuid=<spawn uuid>)` for `root_uuid`; a role with its own sub-issue: `find_artifact_by_label(role=<your role key>, root_uuid)` — that sub-issue if it exists, else the root; a role without one (architect, reviewer): the root; there `request_handoff(sub_uuid=<that uuid>, target_role='initiator', message_html='<p><strong>BLOCKED.</strong> skill <name> not available under agy runtime: <path or "missing"></p>', workspace=<workspace>)`. STOP. No code before every required skill is read.

## 2. Overrides

| Rule | Under Antigravity (`agy`) |
|---|---|
| Tool names in prompts (`Read`, `Write`, `Edit`, `Bash`, `WebSearch`, `Agent`) | Map to Antigravity tools: `read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`. |
| `Implementer: codex` (agent-base §9.5 step 3b) | Does not apply — you are the implementer. Write each PLAN step yourself. |
| Slash-commands (`/code-review`, `/run-…`, `/check-…`) | Never. Run the commands those slash-commands wrap, as `$KB_DIR/kb/verify.md` and the repo `CLAUDE.md` list them. |
| Project rules (`CLAUDE.md`, `SKILL.md` §2 step 2 of agent-base) | Antigravity auto-loads `AGENTS.md` and `GEMINI.md`, not `CLAUDE.md`. Read every `CLAUDE.md` that applies to the files you will read or change — the repo root's, those of its parent directories and those of the directories inside the repo on the way to those files — in full via `read_file` (never grep, head or tail). |
| `/code-review high` — agent-base §9.5 step 5 and every role prompt line that calls it | Replaced by your own pass (or a clean `invoke_subagent` reviewer pass) with `code-review-discipline` at iteration 1, on the whole diff: dead code, duplication, a simpler existing helper, the SPEC exemplar followed, the project rules. Findings fixed or answered in the implementation summary. |
| Second-opinion diff review (`codex-review`, agent-base §9.5 step 5) | Antigravity runs on Gemini, so both `codex-review` (Codex) and `~/.claude/bin/claude-review` (Claude) are genuine second-model reviews. Keep `~/.claude/bin/codex-review` (`--base <base-ref>` and `--conventions --base <base-ref>`) per agent-base §9.5 step 5; if `codex-review` is not installed or exits non-zero, try `~/.claude/bin/claude-review` with the same arguments. If neither is available or both fail for a mode → run a fresh `invoke_subagent` (or own pass) with `code-review-discipline` over that exact scope and note `<tool>: not available / failed — <last stderr line>` in the implementation summary. `codex-review --plan` stays as the role prompt says. |
| Subagents (`Agent`) | Use `invoke_subagent` (`research` for read-only exploration, `self` for isolated tasks). Pass exact file paths and constraints in the prompt. Never call `swarm` unless explicitly instructed. |
| Formal gate and live smoke (agent-base §9.5 step 5) | Unchanged. `read_file` opens screenshots and PDFs natively for visual checks. |
| Task stand (agent-base §9.6) | Unchanged, including its failure path. When the output shows docker not reachable from the sandbox (permission denied, no socket), the escalation adds the line «runtime agy: docker not reachable». |
| `$KB_DIR` | Resolved as agent-base §2 says; unset → the cwd fallback there. |

Everything else is unchanged: Plane only through the `plane-tower` MCP, one sub-issue per role, PLAN in sessions, one commit, no push, re-entry per `plane-api.md` §7.

## 3. Never

- Never edit outside your task worktree, except temp files under `mktemp`.
- Never `git push`, never merge, never shell out to another coding CLI (`claude`, `codex`) to implement the task — `codex-review` / `claude-review` only review.
- Never mark a check passed that you did not run here.
