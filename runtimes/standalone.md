# Mode: Standalone (no Plane)

Use this overlay when a role is invoked directly by a human (e.g. `claude --agent architect`, `agy --agent business-analyst`) or orchestrated locally by `tron` **without** Plane Conductor — i.e., there is no `Triggered as @<nick>` / `Issue UUID:` spawn header and `mcp__plane-tower__*` is not configured.

Every methodology skill (BABOK, C4, DDD, 8-area architecture review, WCAG, ISTQB, OWASP, `artifact-templates`, Completion Report, smallest change, cross-model review) applies **unchanged**. Only the tracker transport changes: local `.sdlc/<slug>/` files + chat replace Plane issues and comments.

This overlay composes with `runtimes/codex.md` and `runtimes/agy.md` (runtime handles CLI/tool differences; this file handles tracker replacement).

## 1. Local artifact directory (`.sdlc/<slug>/`)

All artifacts for a task live in `<main-repo>/.sdlc/<slug>/` (a short kebab-case `<slug>`, e.g. `.sdlc/cart-drawer/`), anchored at the **main repository checkout** so coders and testers running inside linked git worktrees read and write the same directory:

```bash
MAIN_REPO="$(git worktree list --porcelain | awk '/^worktree /{print substr($0,10); exit}')"
ARTIFACTS_DIR="${MAIN_REPO}/.sdlc/<slug>"
```

- Before writing the first file, ensure `.sdlc/` is ignored locally using the Git-resolved exclude path (works in both main checkouts and linked worktrees where `.git` is a file):
  `grep -qxF '.sdlc/' "$(git rev-parse --git-path info/exclude)" || echo '.sdlc/' >> "$(git rev-parse --git-path info/exclude)"`
- When delegating to a role that works in a linked worktree (coders, testers), always pass the absolute `ARTIFACTS_DIR` path in the prompt so it reads the artifacts from the main checkout.
- Canonical file mapping:

| Plane artifact / role key | File in `.sdlc/<slug>/` |
|---|---|
| Root issue (`REQUIREMENTS`) | `REQUIREMENTS.md` |
| `spec` | `SPEC.md` |
| `design` | `DESIGN.md` |
| Architect review | `ARCH_REVIEW.md` |
| Coder `PLAN` (`backend`, `frontend`, `android`, `ios`, `1c`) | `PLAN-<role>.md` |
| Coder `CHANGES` | `CHANGES-<role>.md` |
| Tester report (`api-tests`, `ux-tests`, `mobile-tests`) | `TESTS-<role>.md` |
| Final reviewer (`REVIEW`) | `REVIEW.md` |
| Gate Q&A / operator decisions (optional) | `NOTES.md` |

## 2. Overrides

| Plane / `agent-base` rule | Under Standalone Mode |
|---|---|
| Greeting (`agent-base §1`) | `Hi. I'm {role_slug} (standalone). Checking .sdlc/<slug>/, stand by.` |
| `plane-operations` (`pickup_issue`, `list_sub_issues`, `read_artifact`, `list_comments`) | Do not call `mcp__plane-tower__*`. Read the relevant `.sdlc/<slug>/*.md` files and the user's prompt in chat. |
| `create_sub_issue`, `update_sub_issue_description`, `post_changes`, `post_review`, `post_bug_report` | Write or update the matching `.sdlc/<slug>/*.md` file using the exact `artifact-templates` structure (including the mandatory `## Completion Report` table). |
| `post_startup_comment` / `update_comment` (heartbeat) | Skip — progress is visible directly in chat. |
| `SPEC_APPROVED` gate (coders' STOP) | Requires `Status: SPEC_APPROVED` in `.sdlc/<slug>/SPEC.md` (set by the architect after Gate 2 approval) OR the user's explicit approval of `SPEC.md` in chat. Never start coding without it. |
| `ask_blocking_question` / `escalate_upstream_gap` | Post the numbered question batch directly in chat (per `agent-base §9.2`, each with a recommended answer) and STOP until the user replies. |
| `request_handoff(target_role=...)` | Do not call Plane. Reply in chat with: (1) verdict + path of the written `.sdlc/<slug>/*.md` file, (2) any gate decision needed from the user, and (3) the next role to invoke (`claude --agent <next_role>` / `agy --agent <next_role>`, or return to `tron` if delegated). |
| Missing `$KB_DIR/AGENTS.md` and `<cwd>/AGENTS.md` (`agent-base §2`) | Exempt from both the §2 missing-KB STOP and the §2 re-invocation STOP on posting artifacts without reading `AGENTS.md`. Note in one line: «No `AGENTS.md` / `kb/` found — inspecting the repo directly (copy `template/` for persistent project rules)», then read the repo's `CLAUDE.md` / README / manifests directly and produce the artifact. |
| Worktree, commits, cross-model review (`agent-base §9.5`) | Unchanged: code in a worktree/branch, run the repo's tests and linters, run `codex-review` / `claude-review` if installed (else fall back to a `code-review-discipline` pass and note it in `CHANGES-<role>.md`). Exclude `.sdlc/` from commits. |
| Task stand (`agent-base §9.6`, `task-stand.sh`) | Use `task-stand.sh` if the repo documents one; otherwise run the local dev stack from `kb/verify.md` / `CLAUDE.md`. If no local stand is available, state what could not be verified in `TESTS-<role>.md` / `REVIEW.md` instead of claiming a pass. |

## 3. Never

- Never commit `.sdlc/` files into product commits.
- Never skip methodology rules, Completion Reports, or human gates just because Plane is absent.
- Never `git push` or merge without the user's explicit approval.
