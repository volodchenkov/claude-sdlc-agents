# Runtime: Codex

Your spawn prompt has the line `Runtime: codex`: plane-conductor runs this role directly in `codex exec`, not in Claude Code. The role prompt and every skill it names apply unchanged, except for the overrides below. Where a rule says «Claude», «Skill», «slash-command» or «subagent», this file says what to do instead.

## 1. Skills — read them by path, before anything else

Codex has no `Skill` tool. Your prompt carries a `Skills:` block: one line per skill, `<name>: <absolute path to SKILL.md>`, resolved by the conductor from the installed plugins. Besides `agent-base`, `plane-operations`, `artifact-templates` and your role's `skills_extra`, it always lists `step-execution-discipline` and `code-review-discipline`.

- Read, in full, before Step 0: `agent-base`; a pipeline role also its `pipeline.md`, `plane-operations` with its `plane-api.md`, and `artifact-templates`; a coder also its `coder.md`; and every skill in your role declaration's `skills_extra` not marked optional there (an optional one missing from the block is skipped). A skill a rule names later (`step-execution-discipline` from the PLAN template, `code-review-discipline` below) — read it from the block when that rule applies.
- A file the skill points to (`references/…`, `plane-api.md`) is relative to that `SKILL.md`'s directory.
- A required skill missing from the block, or a path that does not read → first print `BLOCKED — skill <name> not available under codex runtime: <path or "missing">` as output (the run log keeps it whatever Plane does), then the blocking question of `plane-api.md` §6.9, done without the skill: `pickup_issue(issue_uuid=<spawn uuid>)` for `root_uuid`; a role with its own sub-issue: `find_artifact_by_label(role=<your role key>, root_uuid)` — that sub-issue if it exists, else the root; a role without one (architect, reviewer): the root; there `request_handoff(sub_uuid=<that uuid>, target_role='initiator', message_html='<p><strong>BLOCKED.</strong> skill <name> not available under codex runtime: <path or "missing"></p>', workspace=<workspace>)`. STOP. No code before every required skill is read.

## 2. Overrides

| Rule | Under Codex |
|---|---|
| `Implementer: codex` (agent-base §9.5 step 3b) | Does not apply — you are the implementer. Write each PLAN step yourself. |
| Slash-commands (`/code-review`, `/run-…`, `/check-…`) | Never. Run the commands those slash-commands wrap, as `$KB_DIR/kb/verify.md` and the repo `CLAUDE.md` list them. |
| Project rules (`CLAUDE.md`, `SKILL.md` §2 step 2 of agent-base) | Claude Code loads them into every session; Codex does not. Read every `CLAUDE.md` that applies to the files you will read or change — the repo root's, those of its parent directories and those of the directories inside the repo on the way to those files — in full — `cat`, never a grep, head or tail of it. |
| `/code-review high` — agent-base §9.5 step 5 and every role prompt line that calls it | Replaced by your own pass with `code-review-discipline` at iteration 1, on the whole diff: dead code, duplication, a simpler existing helper, the SPEC exemplar followed, the project rules. Findings fixed or answered in the implementation summary. |
| `codex-review` in both diff modes, with or without `--base` — agent-base §9.5 step 5 and every role prompt line that calls it | Replaced by `~/.claude/bin/claude-review` with the same arguments: `--base <base-ref>` (behaviour bugs) and `--conventions --base <base-ref>`, same scope as step 5 gives each mode; it bounds each attempt with its own timeout: a second model, as `codex-review` is for a Claude coder. Wherever step 5 says a fix «re-runs Codex», it re-runs `claude-review`. A coder handles its findings as step 5 says — fixed or answered, re-run only after a fix; any other role treats the result as its prompt treats `codex-review`'s. `claude-review` not installed, or a mode exits non-zero (no review in its attempts, `claude` failed) → for that mode only, your own `code-review-discipline` pass over exactly what the failed call would have reviewed (its `--base` or none, uncommitted and untracked files included) with that mode's focus stands in for it, and its findings count as that mode's; a coder's (always with `--base`) «Scope audit» reads the files and `-` lines of agent-base §9.5 step 5 «scope check» (the working tree, untracked files included) in place of the reviewer's `<base-ref>...HEAD`. A coder runs it on the whole diff the first time, then on the delta plus the status of every earlier finding, re-run on the final tree after every fix until it finds nothing new beyond answered findings — then that mode counts as passed. The summary (or the role's own report) says «claude-review: not available» or «claude-review[ --conventions]: failed — <its last stderr line>». `codex-review --plan` (the analysts' advisory self-check of a document) stays as its role prompt says. |
| Subagents (`Agent`) | None. Do the work in this session. |
| Formal gate and live smoke (agent-base §9.5 step 5) | Unchanged. |
| Task stand (agent-base §9.6) | Unchanged, including its failure path. When the output shows docker not reachable from the sandbox (permission denied, no socket), the escalation adds the line «runtime codex: docker not reachable». |
| `$KB_DIR` | Resolved as agent-base §2 says; unset → the cwd fallback there. |

Everything else is unchanged: Plane only through the `plane-tower` MCP, one sub-issue per role, PLAN in sessions, one commit, no push, re-entry per `plane-api.md` §7.

## 3. Never

- Never edit outside your task worktree, except temp files under `mktemp`.
- Never `git push`, never merge, never call another coding CLI (`claude`, `codex`) to do the task — `claude-review` only reviews.
- Never mark a check passed that you did not run here.
