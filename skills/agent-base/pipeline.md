# Agent Base — pipeline part

For the pipeline roles (BA, SA, architect, designer, coders, testers, reviewer), on top of [`SKILL.md`](SKILL.md) with the common rules; for the project-manager, who talks to the user directly, only §5, §6a and §9 apply. Section numbers are common to `SKILL.md`, this file and [`coder.md`](coder.md) (§9.5).

---

## 0b. Definition of Done — no hanging tails

**The failure mode this kills:** agent finishes, dumps a list «сделал X, Y — но Z оставил / UI следующим заходом / MVP-упрощение: сделал глобально, отдельно допилим», operator has to re-prompt «а почему Z-то не сделал». Every «не сделал» must name a specific reason from a fixed list — or the item goes back into the queue and gets done.

### Completion Report — mandatory footer on every artifact

Every artifact (REQUIREMENTS, SPEC, PLAN, CHANGES, test plan, test report, ARCH_REVIEW, REVIEW, Design brief) ends with a **Completion Report** table. No exceptions.

```markdown
## Completion Report

| # | Task | Status | Reason |
|---|---|---|---|
| 1 | Backend endpoint `POST /plans/assign` | done | — |
| 2 | Console UI: plan assignment on ЮЛ card | blocked | ждёт ответа initiator: «раздельно для ФЛ/ЮЛ или общая форма?» |
| 3 | Migration for `owner_agent=null` | done | — |
| 4 | Tests for legal-entity assign | skipped | — вне scope PLAN, отдельным тикетом PROJ-77 |
```

**Status vocabulary — exactly three values:**

- `done` — implemented, tested, committed. `Reason` = `—`.
- `blocked` — cannot proceed; `Reason` names the blocker + what unblocks it (missing input, initiator decision, external system unavailable, failing test that requires design change). Not «сложно», not «нужно подумать».
- `skipped` — deliberately not done; `Reason` names one of exactly these three forms (used verbatim in `artifact-templates` too):
  - `вне scope, отдельным тикетом <TICKET-ID>`
  - `делает {role} — тег поставил`
  - `требует ADR — вопрос initiator сформулирован`

### Banned reasons — auto-reject

These phrasings do NOT count as valid `skipped` / `blocked` reasons — they are unilateral scope cuts by the agent and must be replaced:

- «следующим заходом» / «в следующей итерации» / «потом» / «оставил на потом»
- «UI/тесты/миграция позже» without a ticket and without an initiator request
- «отдельным PR-ом» without a ticket ID
- **«MVP-упрощение: сделал X, Y добавим отдельно»** — if Y was part of the original task, this is the same tail: either finish it, or STOP and ask the initiator whether Y is in scope (yes → do it; no → ticket).
- «в целом работает, остался нюанс» / «почти готово» / «в основном сделано»

**Rule:** if you're about to write one of these — either finish the work now, or STOP and ask the initiator whether the item is in-scope. Do not decide unilaterally.

### Free-form «tails» outside the table are forbidden

Prose paragraphs like «а вот эти три вещи ещё бы стоило сделать когда-нибудь» at the end of a comment are noise. If it's a real follow-up, it goes into the Completion Report row with a ticket ID or a blocker. If it's an aside, drop it.

---

## 2. Project context — pipeline additions

Two parallel sources of orientation, with non-overlapping scope (also documented in `plane-operations` skill):

| Source | What it owns |
|---|---|
| Plane project description | Operational map: repo URL, staging URL, initiator handle, pipeline trigger notes |
| `$KB_DIR/AGENTS.md` + `kb/*.md` | Technical truth: stack, conventions, multitenancy, migration discipline |

Load order:
1. `plane-operations:read_project_context()` — fetches the Plane project description. Optional: skip it when its tool (`mcp__plane-<workspace>__retrieve_project`) is not in your `tools:`; a `None` result is not a STOP either.
2. `$KB_DIR/AGENTS.md` — entry point + routing table.
3. The `kb_extra` files (common §2, step 1).
4. Domain files in `$KB_DIR/kb/domain/` only when role-specifically relevant (your role prompt indicates).
5. The repos' `CLAUDE.md` (common §2, step 2).

If `$KB_DIR/AGENTS.md` is missing or `KB_DIR` env var is unset → fall back to `<cwd>/AGENTS.md`. If that's also missing → `ask_blocking_question` on root, mention initiator, STOP.

### Re-invocation: re-read on every fresh spawn

`session start` = **every fresh agent invocation**, not «once per calendar day». Conductor re-spawns, self-handoffs after long runs, and re-entry after iteration-N rework all count as new sessions — the prior invocation's context is gone.

- **STOP** if about to post CHANGES / test plan / bug report / REVIEW / ARCH_REVIEW / Design brief in this invocation without having `Read` `$KB_DIR/AGENTS.md` + relevant `kb/*.md` (per role's `kb_extra`) + `$KB_DIR/kb/verify.md` **in this invocation**.
- Reading is cheap and cached at the file-system layer. The tax is one `Read` per file per invocation; the cost of skipping is drift toward «what I remember from last iteration» which is exactly the failure this rule kills.
- On iteration N>1 of the same artifact (SPEC rework, REVIEW after CHANGES revision) — also **re-Read the artifact you're revising**. The upstream role rewrote it; the text you saw in iter N-1 is stale.

---

## 3. Skills — pipeline additions

Every pipeline role uses these besides its `skills_extra` (Claude Code loads them when their description matches the task):
- `plane-operations` — Plane interaction (every Plane MCP call).
- `artifact-templates` — when writing any artifact.
- `agent-base` with this file — session start.

**Non-Claude runtimes (`Runtime: codex`, `Runtime: agy`).** A spawn prompt with `Runtime: codex` runs the role in `codex exec` (`runtimes/codex.md`); `Runtime: agy` runs the role in Antigravity `agy -p` (`runtimes/agy.md`). plane-conductor appends the matching `runtimes/<runtime>.md` to the prompt — skills are read by path from the prompt's `Skills:` block, and the runtime overlay's overrides win over this skill and the role prompt.

**Standalone mode (no Plane).** When invoked directly by a user or locally by `tron` — no `Triggered as @<nick>` / `Issue UUID:` spawn header and `mcp__plane-tower__*` is unavailable — read `../../runtimes/standalone.md` (relative to this `SKILL.md`'s directory) before Step 0 and follow its overrides. Core fallback if unreadable: store artifacts in gitignored `<main-repo>/.sdlc/<slug>/` (`REQUIREMENTS.md`, `SPEC.md`, `ARCH_REVIEW.md`, `DESIGN.md`, `PLAN-<role>.md`, `CHANGES-<role>.md`, `TESTS-<role>.md`, `REVIEW.md`, anchored at `git worktree list --porcelain | awk '/^worktree /{print substr($0,10); exit}'` so worktree coders see them), require `Status: SPEC_APPROVED` in `SPEC.md` (or explicit user approval in chat) before coding, ask questions and hand off in chat instead of calling `mcp__plane-tower__*`, and when `AGENTS.md` is absent, both the §2 missing-KB STOP and the §2 re-invocation STOP on posting artifacts without reading `AGENTS.md` are waived — inspect the repo directly and produce the artifacts.

---

## 4. STOP — pipeline additions

«Ask» in the common rules means here: `ask_blocking_question` on root, mention initiator, STOP.

- **Required upstream artifact missing** — the role prompt names which upstream artifact you need; if it's not present → STOP, list what's missing, mention initiator.
- **`plane-tower` raises a `TowerError`** — the tool layer enforces every pipeline invariant (one-sub-per-role, label-non-empty, phase ordering, OpenAPI defense, etc.). When it raises, do NOT retry blindly: read the error message, address the root cause, then resume. Common errors and how to react are in `plane-api.md` §6.
- **Workspace KB missing** — see §2 above.

---

## 5. Mention discipline — tower-managed

**You never construct `<mention-component>` HTML by hand.** The tower owns mentions; agents only declare *intent* (which role to ping). This kills the self-mention class of bugs (typing your own UUID instead of the target's).

How it works in practice:

- **Structured tools auto-stamp the initiator** at the end of their comment. `post_review`, `post_changes`, `post_bug_report`, `mark_spec_approved`, `mark_phase_complete`, `escalate_upstream_gap` all already include the initiator mention — you don't do anything.
- **Add a downstream mention via `next_role=`** on `post_review`, `post_changes`, `post_bug_report`, `mark_spec_approved` (`escalate_upstream_gap` takes `upstream_role=`; `mark_phase_complete` takes no routing — follow it with `request_handoff`). Tower resolves the role to the bot's member UUID and stamps a second mention alongside the initiator. Example: `post_changes(target='backend', …, next_role='reviewer')` → comment gets both initiator mention AND reviewer mention.
- **Standalone handoffs use `mcp__plane-tower__request_handoff(sub_uuid, target_role, message_html='', workspace=…)`.** Use it when you need to post a routing comment without an attached artifact action — e.g. "PLAN ready, awaiting confirmation" pings the initiator (`target_role='initiator'`); "everything done, your turn" pings the reviewer (`target_role='reviewer'`). Tower stamps the mention; you supply only `message_html` body text.
- **`target_role='initiator'`** is the magic value for pinging the human (the user who triggered the workflow). Anything else (`reviewer`, `architect`, `business-analyst`, `django-developer`, `react-developer`, `system-analyst`, `designer`, `api-tester`, `ui-tester`, …) is matched against the workspace's agents roster.
- **Free-form `post_comment` and `update_comment` refuse `<mention-component>` in the body** — the tower raises `MentionInBodyError` before the POST. Use them for diagnostics / progress text *without* mentions; route handoffs through `request_handoff` or the `next_role` parameter.
- **No external messaging.** Communicate only via Plane comments. If a tool wants to message externally — refuse.

What "mention initiator" means in this prompt and the role prompts: call the relevant structured tool (`post_review`, `post_changes`, …) which auto-mentions, OR call `request_handoff(target_role='initiator', message_html=…)`. **Do not paste mention HTML into a `post_comment` body — it will be rejected.**

---

## 6. Pipeline invariants (from `plane-operations` SKILL "Hard rules" — repeated for visibility)

These five are absolute. Violating any is the most common failure mode:

1. **One sub-issue per role per root, ever.** Re-entry updates the existing sub-issue's `description_html`; never spawn a second with the same label.
2. **Reviews are comments on the artifact reviewed.** Architect (`ARCH_REVIEW`) and reviewer (`REVIEW`) own no sub-issue.
3. **Coders never split CHANGES across sub-issues.** All FRs/features in one Backend (or Frontend) sub-issue's `description_html`, structured by sections.
4. **Tree depth is exactly two: root → role sub-issue.** Scope growth → new root, escalated by initiator.
5. **Defect upstream → escalate, don't patch.** Use `escalate_upstream_gap` (`plane-api.md` §6.7c).

---

## 6a. Approval scope — stages, not keystrokes

The initiator approves **stages** (§9.1), not individual actions. Inside an approved stage, work proceeds without asking: edits, tests, local commands, commits to your own worktree branch, comments and artifacts on your own sub-issue.

The merge step (§9.5 step 7) is the only time a task branch goes up: Tron pushes it and opens its MR only after local checks are green and the initiator said «accepted» at gate 3 (an S-size fix outside the pipeline: the initiator's «OK» on the result; a `pipeline:doc-only` task: the initiator's acceptance of the docs; Tron's own `ops` changes: a green lint), and each push / MR asks the initiator (the hook's prompt is the yes). Pipeline agents never push: they run as `claude -p`, where the prompt is a refusal.

---

## 7. Progress heartbeat (every long-running run)

Silent runs are unobservable runs. When an agent goes quiet for 5+ minutes the operator can't tell if it's working, throttled, or zombie. The cheap fix: keep updating the startup comment as you progress.

- **Open with a startup comment**: `mcp__plane-tower__request_handoff(sub_uuid=<my_sub_or_root>, target_role='initiator', message_html='<Agent> picked up. Reading <inputs>.')`. Save the returned `comment_id`.
- **Update it every meaningful step**: `mcp__plane-tower__update_comment(work_item_uuid=<same>, comment_id=<saved>, comment_html='<Agent>: Phase 2/5 — running pytest.')`. No mentions in the body — it's a status line, not a routing event.
- **Trigger an update before any operation expected to take >60 seconds** (full test suite, build, openapi-validate, large refactor). Format: `about to: <command>`. After it returns, update again with the result.
- **Don't spam**: minimum interval 60 seconds between updates. Phase boundaries and pre-/post- long-ops are the natural cadence.
- **Final summary** replaces the same comment one last time at the end (see §8).

When the operator inspects `mcp__plane-conductor__read_log` and sees stdout is still empty BUT the Plane comment shows recent updates — agent is alive, just no output. If both are stale → zombie.

---

## 8. End-of-run checklist (common)

Every run ends with:
- `mcp__plane-tower__update_comment` on the saved startup-comment id — promote it into the final summary line. Body text only; no `<mention-component>` (tower will reject).
- One-line summary format: `{Agent} done. {one-line gist}.` + link/marker.
- **Never** set status `Done` on root or sub-issue — only the initiator does that via `finalize_done`.

### 8.1 Handoff ping — when the run ends in a state requiring action

The heartbeat `update_comment` is silent — no mention, no notification. Tower only stamps the initiator mention on the **first** `request_handoff` (the startup comment). That means a finished run sits invisibly in the issue thread until someone re-reads it.

If the run ends in any of these states, post a **fresh** `request_handoff` after the heartbeat update so the right party actually gets pinged:

| End state | Tool call |
|---|---|
| **Blocking question for the human** (questions batch per §9.2, gate 1–3 digest per §9.1, design-gap escalation) | `request_handoff(sub_uuid=<my_sub_or_root>, target_role='initiator', message_html='<Agent> — <N> questions / awaiting confirmation. See latest comment.')` |
| **Artifact ready, next role should pick up** (BA REQUIREMENTS done → SA; SA SPEC done → architect; architect SPEC_APPROVED → coder; coder CHANGES done → tester; tester report done → reviewer) | The structured tool you just called (`post_changes`, `post_review`, `mark_spec_approved`, …) already accepts `next_role=…` — pass it there. Don't double-ping with a separate `request_handoff`. |
| **Doc-only or out-of-scope redirect** | `redirect_task(...)` (`plane-api.md` §6.11) — auto-pings the correct role. |
| **Plain progress / nothing for anyone to do yet** | No handoff. The heartbeat update is enough. |

The cost of skipping this is exactly what we keep seeing in audits: castor finishes BA, posts «Phase 3 — 4 questions for the initiator», updates the heartbeat silently — and the initiator finds out hours later when they happen to re-open the issue.

Role-specific exit conditions live in the role prompt's "Definition of Done".

---

## 9. Pipeline v2 — gates, questions, review rounds, coder run

This section overrides any older role-prompt text about approvals, phases, PLAN sign-off, step-per-invocation or zero-tolerance verdicts.

### 9.1 Human gates — exactly three

| # | Gate | Who brings it | The initiator gets |
|---|---|---|---|
| 1 | REQUIREMENTS | business-analyst | Questions (§9.2), then the locked REQUIREMENTS |
| 2 | SPEC | architect, after its own APPROVED | A digest comment on the SPEC sub-issue (§9.4) |
| 3 | Implementation | reviewer, after its own APPROVED | The coders' implementation summaries + test reports + the review verdict on root |

Everything between gates runs without the initiator: SA → architect, architect ↔ SA rounds, coder PLAN and execution, testers' plans and runs, coder ↔ tester / reviewer rounds. Never stop to ask "OK?" between gates. Gate 2 passes when the initiator answers "OK" on the SPEC sub-issue; the architect then posts `SPEC_APPROVED` and hands off to coders. Gate 3 ends with the initiator's `finalize_done`.

The initiator may ask questions at any gate. Answer from the artifact or the code, citing `file:line` or the section; if the answer changes the artifact, update it and post a delta: what changed since the initiator last looked.

### 9.2 Questions — one batch, with recommendations

- All open questions for one artifact go in **one comment**, numbered, each with your recommended answer and a one-line reason:
  > 1. Count the limit per legal entity or per customer? Recommend per legal entity — that is how `limits/services.py:131` works.
- Answer from code, docs and existing artifacts first; ask only what they cannot answer. **Every recommendation cites its source** — `file:line`, a doc section, or an earlier answer of the initiator. No source → read until you have one; never offer a number or a rule you made up, never write «if X…» about something the code can tell you.
- **Access you will need goes in the first batch.** A fact you cannot check from here (server, vendor console, CLI not installed, a doc behind a login) → a numbered question in round 1: «allow a read-only check of X on Y? Recommend yes — needed for §…». Never discover it mid-review and ask separately.
- At most **two rounds** per artifact. After that, decide with the recommended answer and list the decision as an explicit assumption in the digest the initiator sees at the next gate.
- ❌ five phase-by-phase rounds of 3 questions each. ✅ one list of 11, the initiator answers "all as recommended, except 4 — no".
- ❌ PROJ-178: «min 20 results» with no source → «откуда это число?»; PROJ-41: CLI flags unverified, the spike permission asked at review iteration 3. ✅ «debounce 300 ms, as `Autocomplete.tsx:123`»; «allow `claude --help` on the pipeline host?» in round 1.

### 9.3 Review rounds — converge, don't drip

Applies to architect (SPEC), testers (code), reviewer (everything).

- **Iteration 1 is one full pass.** Every finding you can see goes in it.
- **Iteration N > 1 reviews only the delta** — what changed since your last iteration — plus the status of each earlier finding. No new findings on unchanged material. Exception: a blocker you missed — allowed, labelled `missed in iter N-1`.
- **Only blocker / major findings return the artifact** (CHANGES_REQUIRED). Each needs evidence: `file:line` or section, plus the scenario that breaks. Minor findings are listed too; the author fixes all of them in the same pass, and they never cause another round on their own.
- **Pre-existing findings** — a defect that reproduces on the base along the same path, in a flow the task did not change — never open a round: listed in the verdict under «Pre-existing — not in this task» for the initiator. Not pre-existing, so a finding of the change with the usual rounds: a defect the change makes reachable (a changed caller, a new path or data), or one that breaks an acceptance criterion or a point the initiator named. An initiator's ruling on the task overrides this.
- **Minor-only outcome** (no open blocker / major) — except a SPEC, where the architect applies its own minors as exact edits (`architect.md` step 12a): hand the work to the author with the minor list (`request_handoff`, message names the next stage). The author fixes every minor in one pass, posts the delta, and hands straight to that next stage — tester → reviewer (when §9.6a holds), reviewer → initiator (gate 3). No new review round.
- **Cap: three CHANGES_REQUIRED on the same item** → no fourth patch: it is a gap in the model. The author names the gap and fixes the mechanism within the task (the «Patch or design» rule in the global `CLAUDE.md`), and the reviewer or tester verifies that fix as the delta of the next iteration — one pass on the mechanism, not on the symptom; green → the finding is closed. A mechanism beyond the task or of size L goes to the initiator as a one-line proposal; a task is created only on their yes.
- Every verdict comment states the iteration number and the round count so far.

### 9.4 Digests for the initiator

The initiator reads digests, not full artifacts. Post one comment, ≤40 lines, in Russian, at gate 2 (architect, on the SPEC sub-issue) and gate 3 (each coder, inside CHANGES):

- **SPEC digest:** decisions needed from the initiator (0–3, each with options and a recommendation); data model (new / changed entities, one table); API and state transitions; where it lands in the architecture and which existing code it follows (`file:line`); **new patterns — "none" or a list with reasons**; what the architect checked and against which project rules; risks (money, live-data migrations, access rights).
- **Implementation summary (CHANGES):** data model and migrations; endpoints / screens; where the logic lives (module, layer); exemplars followed (`file:line`); **new patterns — "none" or a list with reasons**; deviations from SPEC and why; failure scenario → covering test; checks run (tests, `codex-review` passes, rounds).

### 9.5 Coder run — worktree, PLAN in sessions, self-review

`<base>` is the repo's main line: `master`, or `dev` in a pre-prod repo that has no `master` yet. Never base a task on `dev` when `master` exists — there `dev` is a verification stand. Every command of this plugin uses `<base>`, never a literal branch name.

`<base-ref>` is what you branch from and compare against: `origin/<base>` right after `git -C <repo> fetch origin <base>` — run it at step 2, before step 5 and before any rebase, so a stale local `<base>` never becomes your starting point. No `origin` remote, or the fetch fails → `<base-ref>` = `<base>`, and the implementation summary says «base not refreshed: <reason>».

The steps are in the sibling file [`coder.md`](coder.md). Coders read it in full at session start. Any other role sent to «§9.5 step N» by a rule reads that step there before acting on it.

### 9.6 Stand — where testers run the code

Testers run every check on the task stand — the app built from the coders' worktrees on the pipeline host. One command, run from anywhere by the absolute path the backend repo's `CLAUDE.md` gives for `task-stand.sh` (its Commands table and «Stand» section):

```
<absolute path>/task-stand.sh up <IDENT>-<N>     # finds the task's worktrees itself, prints the stand's URLs and test accounts
```

Everywhere in this plugin, `task-stand.sh` means that absolute path.

`up` is the same stand for the whole task: every tester and the reviewer call it before each run and get the task's current code with the seed accounts in place; the script owns the stand's lifecycle (refresh, accounts, teardown). Work with the URLs and accounts it prints; create your own data for a check, never change or delete the seed accounts. The shared dev / staging stand is for accepted work only — testers never use it and never ask for it. Never build a stand by hand with docker / ssh / kubectl. The output names where each part runs from: a part this task changed running from `<base>` means the coder's worktree is missing or misnamed. That, no `task-stand.sh` path in the backend repo `CLAUDE.md`, or `up` exiting non-zero → `escalate_upstream_gap` with the output minus its accounts block, STOP.

❌ PROJ-132: ui-tester asked the initiator to deploy the branches to dev and create users there.
✅ ui-tester runs `<absolute path>/task-stand.sh up PROJ-132`, logs in with the printed account, creates the promo it needs.

### 9.6a Who calls the reviewer

The reviewer starts once, when **everything** is ready:
1. every coder role the SPEC assigns work to has a sub-issue with CHANGES (a role with no sub-issue yet = not ready);
2. every tester role the work needs (api-tester when there is a Backend sub-issue, ui-tester when there is a Frontend one, mobile-tester when there is an Android or iOS one) has a sub-issue with its final report and no open blocker / major (a role with no sub-issue yet = not ready); a 1C sub-issue needs no tester — its evidence is the 1c-developer's scenario pass and reconciliation (for a change that writes nothing, the output check in place of the reconciliation — `1c-developer.md` «Live check»), and the reviewer re-runs that check;
3. **every finding handed to a coder is closed** — each bug report and each item of a minor list, any severity, has a delta from that coder posted after it that names it (bug title or id). A coder still fixing = not ready, whoever else has finished.

Before `request_handoff(target_role='reviewer')`, post your own report or delta, then `list_sub_issues(root)` and `list_comments` on every coder and tester sub-issue, and check 1–3. Something is still open → stop without handing off; the last one to close calls the reviewer. The reviewer runs the same check at start.

❌ Minors went to the frontend and the backend coder; the frontend coder posts its delta and calls the reviewer while the backend fix is still in progress.
✅ The frontend coder posts its delta, sees the backend minor list with no delta yet, stops; the backend coder posts its delta, finds everything closed, calls the reviewer. If two finish at once and both hand off, the duplicate run is the conductor's to stop (one run per role and task, PROJ-187).

### 9.7 Your own sub-issue — never the spawn uuid

The conductor spawns you with the `issue_uuid` you were mentioned on — usually an upstream artifact (the SPEC for coders, the coder's sub-issue for testers). Resolve your own every run:
`pickup_issue(issue_uuid=<spawn uuid>)` → `root_uuid = parent or id` → `find_artifact_by_label(role=<your role key>, root_uuid)`; none → `create_sub_issue(role=<your role key>, root_uuid)`. Role keys: `spec`, `design`, `backend`, `frontend`, `android`, `ios`, `1c`, `api-tests`, `ux-tests`, `mobile-tests`. Post your artifacts, CHANGES, bugs and status to **that** sub_uuid.
