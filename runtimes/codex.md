# Runtime: Codex

Your spawn prompt has the line `Runtime: codex`: plane-conductor runs this role directly in `codex exec`, not in Claude Code. The role prompt and every skill it names apply unchanged, except for the overrides below. Where a rule says «Claude», «Skill», «slash-command» or «subagent», this file says what to do instead.

## 1. Skills — read them by path, before anything else

Codex has no `Skill` tool. Your prompt carries a `Skills:` block: one line per skill, `<name>: <absolute path to SKILL.md>`, resolved by the conductor from the installed plugins.

- Read, in full, before Step 0: the skills agent-base §3 loads for every role (`agent-base`, `plane-operations` with its `plane-api.md`, `artifact-templates`) and every skill in your role declaration's `skills_extra` not marked optional there (an optional one missing from the block is skipped). A skill a rule names later (`step-execution-discipline` from the PLAN template, `code-review-discipline` below) — read it from the block when that rule applies.
- A file the skill points to (`references/…`, `plane-api.md`) is relative to that `SKILL.md`'s directory.
- A required skill missing from the block, or a path that does not read → first print `BLOCKED — skill <name> not available under codex runtime: <path or "missing">` as output (the run log keeps it whatever Plane does), then the blocking question of `plane-api.md` §6.9, done without the skill: `pickup_issue(issue_uuid=<spawn uuid>)` for `root_uuid`; a role with its own sub-issue: `find_artifact_by_label(role=<your role key>, root_uuid)` — that sub-issue if it exists, else the root; a role without one (architect, reviewer): the root; there `request_handoff(sub_uuid=<that uuid>, target_role='initiator', message_html='<p><strong>BLOCKED.</strong> skill <name> not available under codex runtime: <path or "missing"></p>', workspace=<workspace>)`. STOP. No code before every required skill is read.

## 2. Overrides

| Rule | Under Codex |
|---|---|
| `Implementer: codex` (agent-base §9.5 step 3b) | Does not apply — you are the implementer. Write each PLAN step yourself. |
| Slash-commands (`/simplify`, `/code-review`, `/run-…`, `/check-…`) | Never. Run the commands those slash-commands wrap, as `$KB_DIR/kb/verify.md` and the repo `CLAUDE.md` list them. |
| `/simplify` + `/code-review` and both `codex-review` modes — agent-base §9.5 step 5 and every role prompt line that calls them | Replaced by your own pass with `code-review-discipline` — on the whole diff at iteration 1, on the delta plus the status of every earlier finding (`code-review-discipline`) at every later one: dead code, duplication, a simpler existing helper, the SPEC exemplar followed, the project rules. Findings fixed or answered in the implementation summary; a fix made after this pass (its own findings, the formal gate) re-runs it on the final tree, until it finds nothing new. `codex-review` is skipped: it is the same model reviewing itself; the independent review is the reviewer's (Claude). The summary says «codex-review: skipped (runtime codex)». |
| Subagents (`Agent`) | None. Do the work in this session. |
| Formal gate and live smoke (agent-base §9.5 step 5) | Unchanged. |
| Task stand (agent-base §9.6) | Unchanged, including its failure path. When the output shows docker not reachable from the sandbox (permission denied, no socket), the escalation adds the line «runtime codex: docker not reachable». |
| `$KB_DIR` | Resolved as agent-base §2 says; unset → the cwd fallback there. |

Everything else is unchanged: Plane only through the `plane-tower` MCP, one sub-issue per role, PLAN in sessions, one commit, no push, re-entry per `plane-api.md` §7.

## 3. Never

- Never edit outside your task worktree, except temp files under `mktemp`.
- Never `git push`, never merge, never call another coding CLI (`claude`, `codex`) to do the task.
- Never mark a check passed that you did not run here.
