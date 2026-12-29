# Plane — agent runtime protocol

> The canonical pipeline protocol shipped with the `plane-operations` skill.
> Agents reference this document by §-anchor (e.g. "§7 Re-entry").
> All Plane interactions go through the `mcp__plane-tower__*` operations in the agent's `tools:` line — no `curl` / direct REST. Raw `mcp__plane-<workspace>__*` calls in this document only show what the tower does underneath (§6).

---

## 1. Configuration

Two env vars are read by the agent itself; everything else is held by the tower MCP server (hydrated at boot from `conductor.d/<workspace>.yaml`) and resolved server-side when you call a tool.

| Key | Source | Used for |
|---|---|---|
| `AGENT_NICKNAME` | env | this agent's bot nickname for greetings + identifying own comments |
| `AGENT_MEMBER_ID` | env | this agent's bot member UUID for `assignees` field |
| workspace slug, project UUID, base URL, initiator UUID, label UUIDs, member UUIDs | tower (server-side) | passed implicitly by the structured tools (`pickup_issue`, `find_artifact_by_label`, `post_review`, …); pass `workspace=<slug>` only when one workspace can't be inferred |

---

## 2. Artifact hierarchy

```
Root issue                       ← REQUIREMENTS in description (business-analyst)
│   comments = interview, clarifications, @mentions
│
├── SPEC sub-issue               ← SPEC in description (system-analyst)
│       comments = ARCH_REVIEW iterations, SPEC_APPROVED marker (architect)
│
├── Design sub-issue             ← UX flow + Figma link in description (designer)
│       comments = iterations, Mode B UX review after Frontend Done
│
├── Backend sub-issue            ← PLAN in description (django-developer / etc.)
│       comments = step updates, CHANGES (final), bug reports
│
├── Frontend sub-issue           ← PLAN in description (vue-developer / react-developer)
│       comments = step updates, CHANGES, bug reports
│
├── Android / iOS sub-issues ← PLAN in description (android-developer / ios-developer)
│       comments = step updates, CHANGES, bug reports
│
├── 1C sub-issue                 ← PLAN in description (1c-developer; a root of its own, no tester)
│       comments = step updates, CHANGES
│
├── API Tests sub-issue          ← test plan in description, immutable (api-tester)
│       comments = bugs, final test report
│
├── UX Tests sub-issue           ← test plan in description, immutable (ui-tester)
│
└── Mobile Tests sub-issue       ← test plan in description, immutable (mobile-tester)
        comments = bugs (with screenshot links), final report
```

The architect's `ARCH_REVIEW` and the final reviewer's `REVIEW` are not sub-issues — they are comments posted on the artifact being reviewed (SPEC sub-issue, Backend sub-issue, root for cross-cutting verdict). See §6.7b.

**Principles:**
- Every sub-issue is a direct child of the root.
- REQUIREMENTS is the only artifact living in the root's description.
- Long artifacts → sub-issue `description_html`.
- Short markers (`ARCH_REVIEW: APPROVED`, `SPEC_APPROVED`) → comments in the relevant sub-issue.
- Coder finals (CHANGES) → comments in their own sub-issue.

---

## 3. Roster mapping

Each role = a bot member account in Plane workspace + project. Agent prompt files are named **by role** (`system-analyst.md`); the nickname (chosen by your project) lives only in `name:` frontmatter and the Plane `email` local-part.

| Role (prompt file) | Typical artifact label |
|---|---|
| `business-analyst.md` | (no sub-issue; writes to root description) |
| `system-analyst.md` | `artifact:spec` |
| `architect.md` | (no sub-issue; comments on SPEC) |
| `designer.md` | `artifact:design` |
| `django-developer.md` / `rust-developer.md` (or other backend) | `artifact:backend` |
| `vue-developer.md` / `react-developer.md` | `artifact:frontend` |
| `android-developer.md` | `artifact:android` |
| `ios-developer.md` | `artifact:ios` |
| `1c-developer.md` | `artifact:1c` |
| `api-tester.md` | `artifact:api-testing` |
| `ui-tester.md` | `artifact:ux-testing` |
| `mobile-tester.md` | `artifact:mobile-testing` |
| `reviewer.md` | (no sub-issue; comments on each reviewed artifact + cross-cut on root) |

**Routing in Plane Conductor:** the webhook contains the mentioned member's UUID. Conductor resolves UUID → member → email → local-part nickname → prompt file (per `conductor.d/<workspace>.yaml` roster).

---

## 4. Labels — convention

Two label families, created by `plane-conductor setup`:

**Artifact labels** — mark sub-issue type. Agents discover them via `list_work_items(label_ids=[...])`.

```
artifact:requirements   (root, optional)
artifact:spec           system-analyst
artifact:design         designer
artifact:backend        backend coder
artifact:frontend       frontend coder
artifact:android        android-developer
artifact:ios            ios-developer
artifact:1c             1c-developer
artifact:api-testing    api-tester
artifact:ux-testing     ui-tester
artifact:mobile-testing mobile-tester
```

There is no `artifact:review` label — the reviewer (and the architect) post review comments on the relevant artifact's sub-issue rather than owning their own sub-issue.

**Role labels** — reserved for cases where a role posts on another role's sub-issue:

```
role:business-analyst   role:system-analyst   role:architect      role:designer
role:python-developer   role:rust-developer   role:vue-developer    role:react-developer
role:android-developer      role:ios-developer      role:mobile-tester
role:1c-developer
role:api-tester         role:ui-tester        role:reviewer
```

> **Finding sub-issues among root's children** — `list_work_items` does NOT support a `parent` filter. Algorithm: query by label, then post-filter by `parent == <root_uuid>` in code. Expect exactly 0 or 1 result.

---

## 5. Mentions — tower-managed, never hand-rolled

**Agents never construct `<mention-component>` HTML.** The tower owns it. Free-form `post_comment` / `update_comment` refuse `<mention-component>` in the body and raise `MentionInBodyError` before the POST. This eliminates the self-mention class of bugs (typing your own UUID instead of the target's).

How to ping someone:

| Intent | API |
|---|---|
| Pre-stamped initiator mention on a structured artifact comment (CHANGES, REVIEW, bug report, SPEC_APPROVED, escalation) | Auto — tower already adds it. Pass `next_role='reviewer'` (or any role) to the same call to add a second mention. |
| Standalone routing comment on any sub/root | `mcp__plane-tower__request_handoff(sub_uuid, target_role, message_html='', workspace=…)` — tower resolves the role to the bot's UUID and stamps the mention. |
| Ping the human who started the workflow | `request_handoff(target_role='initiator', message_html=…)` |
| Heartbeat / status update with no mention | `update_comment(comment_html='…')` — no mention in body, tower allows it. |

Role names (`target_role`, `next_role`, `upstream_role`) are matched against the workspace's `agents` roster by `prompt_role` bare name. Both `sdlc-agents:reviewer` and `reviewer` work. The special value `'initiator'` resolves to the workspace's human initiator UUID.

The old rule «mention initiator, never mention the next agent» still holds in spirit — but you don't enforce it by writing UUIDs by hand. You enforce it by choosing the right tool: `next_role=`/`request_handoff` for routing, structured-tool defaults for artifact comments, plain `update_comment` for heartbeats.

---

> **Tools.** Agents call the `mcp__plane-tower__*` operations listed in their `tools:` line (`pickup_issue`, `find_artifact_by_label`, `list_sub_issues`, `create_sub_issue`, `read_artifact`, `list_comments`, `update_sub_issue_description`, `post_*`, `mark_*`, `escalate_upstream_gap`, `request_handoff`, `update_comment`). Raw `mcp__plane-<workspace>__*` calls below show what the tower does underneath — the plane-tower equivalents are what you call.

## 6. Operations — named procedures

All pipeline operations are tools on the **`plane-tower` MCP** — a single virtual server (one process per host, no per-workspace prefix). Workspace routing happens inside the tower from the `WORKSPACE_SLUG` env Plane Conductor injects on agent spawn. Agents call `mcp__plane-tower__<op>(…)` with role names (`spec`, `backend`, …) instead of raw label/state/member UUIDs; the tower resolves them from its in-memory snapshot of Plane state.

Most invariants documented in this section (one-sub-per-role, label-non-empty, iteration counters, OpenAPI defense, phase ordering, etc.) are enforced **inside the tower** — see `plane-conductor/src/plane_conductor/mcp_tower.py`. Agents that try to violate them get a `TowerError` back, not a silent data-corruption.

The named-operation bodies below stay as documentation of behaviour: what the tool does, when it raises, what shape it returns. Agents read them to know the contract; they do not re-implement them.

### 6.0 read_project_context
Fetch the project description (operational map) at session start. Optional — `None` if empty.

```python
project = mcp__plane-<workspace>__retrieve_project(project_id=PROJECT_ID)
description = project.get("description", "") or None
```

### 6.1 pickup_issue
Resolve a human-readable identifier `<PROJECT_IDENTIFIER>-<N>` to a UUID.

```python
mcp__plane-<workspace>__retrieve_work_item_by_identifier(
    project_identifier=PROJECT_IDENTIFIER,
    issue_identifier="<N>",
)
```
Save the response's `id` as `<root_uuid>` and `name` as `<root_name>` for later operations (the root name goes into sub-issue titles — see §6.5).

The tower's `pickup_issue(issue_uuid)` (and `retrieve_work_item_by_identifier`) also returns the route of the issue's **root** — the spawn issue is often a sub-issue: `root_uuid`, `route` (`'bug'`, `'doc-only'` or `None` — the root's one `pipeline:*` label, read from Plane on every call) and `route_conflict` (two or more route labels → `route` is `None`; run the full route and name the conflict in your startup comment). Route decisions read `route`, never the raw `labels` UUIDs (§6.13b).

### 6.2 post_startup_comment
At the start of work, post a startup comment via `request_handoff` (it auto-stamps the initiator mention so the human sees the pickup). Save the returned `comment_id` for the heartbeat updates (§6.2b) and the final summary (§6.8).

```python
result = mcp__plane-tower__request_handoff(
    sub_uuid="<sub_uuid_or_root_uuid>",   # your own sub-issue if it exists, else root
    target_role="initiator",
    message_html="<p><strong>{Agent} picked up.</strong> Reading {inputs}.</p>",
    workspace="<workspace_slug>",
)
startup_comment_id = result["comment_id"]
```

### 6.2b Progress heartbeat
While the run executes, update the startup comment at every meaningful step — phase boundaries, before any operation expected to take >60 seconds, after it returns. **No mentions in the body** — it's a status line, not a routing event. Minimum interval 60 seconds between updates (don't spam).

```python
mcp__plane-tower__update_comment(
    work_item_uuid="<same_as_above>",
    comment_id=startup_comment_id,
    comment_html="<p><strong>{Agent}:</strong> Phase 2/5 — about to: pytest --create-db tests/users.</p>",
    workspace="<workspace_slug>",
)
```

This makes silent runs observable: the operator can `mcp__plane-conductor__list_active_agents` + `read_log`; if stdout is empty BUT the Plane comment shows recent updates, the agent is alive (likely doing a long op), not zombie.

### 6.3 find_artifact_by_label
Find a sub-issue with a given `artifact:*` label among root's children.

```python
items = mcp__plane-<workspace>__list_work_items(
    project_id=PROJECT_ID,
    label_ids=["<artifact:role_label_uuid>"],
)
my = [i for i in items if i["parent"] == "<root_uuid>"]
# my == []           → not yet created → first run
# len(my) == 1       → found            → re-entry, update existing
# len(my) > 1        → fatal consistency error → see below
```

**Hard invariant: one sub-issue per role per root.** There must never be more than one sub-issue with the same `artifact:*` label sharing the same root. If `len(my) > 1`:
1. Do **not** pick one and continue. Do **not** create another.
2. Post a `BLOCKED — duplicate sub-issues for <label>` comment on the **root** issue, list every duplicate UUID, mention the initiator, STOP.
3. The initiator merges manually (one survives, others archived) before re-triggering you.

### 6.3b list_sub_issues
Return every direct child of a root issue, regardless of label. Used by reviewer's Step 0 (audit which artifacts exist) and by anyone needing the full tree map without N separate label queries.

```python
items = mcp__plane-<workspace>__list_work_items(project_id=PROJECT_ID)
children = [i for i in items if i["parent"] == "<root_uuid>"]
```

The MCP tool has no `parent` filter; post-filter in code. Plane caps results — for large projects pass `per_page=100` and paginate.

### 6.4 read_artifact
Read a sub-issue's description + a slice of its comments. Tower-managed:

```python
mcp__plane-tower__read_artifact(
    sub_uuid="<sub_uuid>",
    description_format="markdown",   # default; or "html" if you genuinely need raw markup
    comments_limit=5,                 # default; newest-first
    comments_offset=0,                # bump to page back into older comments
)
```

**What a role reads.** An upstream artifact is its description: `read_artifact(sub_uuid, comments_limit=0)`. REQUIREMENTS, SPEC, the Design brief and a PLAN hold the result; the thread that led there (the BA's interview, review rounds, step notes) is not read downstream. Comments are read only:
- (a) on your own sub-issue, and on the spawn issue those addressed to your role, newer than your cutoff (first run, no cutoff yet: all of them) — re-entry (§7) and the agent-base §9.5 step 3a checkpoint;
- (b) the structured comments you need from another sub-issue — the latest `SPEC_APPROVED`, `ARCH_REVIEW` or test report; for CHANGES, the CHANGES comment and every delta after it (a delta names only what a rework changed): `list_comments(sub_uuid, limit=20)`, newest first; not found → `limit=200`, then page back with `offset` += 200 until found or `has_more` is false (a comment added meanwhile shifts a page by one: skip ids already seen) (match the canonical opening, e.g. `<p><strong>SPEC_APPROVED</strong>`);
- (c) a review thread your own prompt names (architect: the SPEC review thread — its ARCH_REVIEW comments and the system-analyst's answers to each; reviewer: its own REVIEW comments for the iteration, and the open-findings check of agent-base §9.6a).

❌ The pipeline host, all runs over a month: react-developer took in 2.7M characters of artifact descriptions and 6.8M of comments, ui-tester 3.2M and 5.4M — `read_artifact` sends 5 comments by default on every call.
✅ react-developer: REQUIREMENTS, SPEC and Design brief descriptions with `comments_limit=0`, the `SPEC_APPROVED` comment and the Backend CHANGES with its deltas by (b), its own sub-issue by (a).

**Once per session.** Read each artifact's description once per session. Comments after that → `list_comments` (it does not re-send the description); `comments_limit=0` when you need no comments. Re-read a description only at re-entry, at the agent-base §9.5 step 3a checkpoint, after a comment says it changed, or when you are not sure it is still in your context (after a compaction). Coder runs on the pipeline host over five days: 4.3 calls on 1.9 artifacts per session, the description re-sent each time.

Response shape (all keys present on success):

```jsonc
{
  "id": "...", "name": "...", "labels": [...], "state": "...", "updated_at": "...",
  "description": "...",            // markdown by default; raw HTML if format='html'
  "description_format": "markdown",
  "description_size_chars": 12345,
  "comments": [
    {"id": "...", "comment": "...", "actor": "...", "created_at": "...", "updated_at": "..."},
    // ... newest first, sliced [offset : offset + limit]
  ],
  "comments_order": "desc",
  "comments_offset": 0,
  "comments_returned": 5,
  "total_comments": 36,
  "has_more_comments": true
}
```

**Why markdown by default.** Plane stores the editor's HTML (`<p class="..." style="...">…`) which is ~30% markup by weight. For an agent's reasoning pass markdown carries the same structure (`# headings`, `- lists`, `**bold**`, fenced code, `[text](url)`) but at ~0.7× the size. On bloated SPECs the raw HTML response had been over Claude Code's MCP tool-result token cap, silently hanging agents in `--print` mode. Use `description_format='html'` only when you specifically need raw markup (e.g. relaying it back to Plane verbatim).

**Pagination.** Comments default to the newest 5 (`comments_limit=5`). If `has_more_comments` is true and you need older context, call again with `comments_offset=5` (then 10, …) or use `list_comments` with a larger `limit`. `comments_limit=0` returns no comments at all — use it to read just the description.

### 6.5 create_sub_issue

```python
mcp__plane-tower__create_sub_issue(
    role="spec",                                  # symbolic; tower resolves to artifact:spec UUID
    root_uuid="<root_uuid>",
    description_html="<initial artifact body>",
    nickname="<your bot nickname>",               # tower resolves to assignee UUID
)
```

The tower (see plane-conductor `mcp_tower.py`) enforces:
- one-sub-per-role-per-root → raises `DuplicateSubIssueError` if a sub with this role already exists; use re-entry path on the existing one instead
- label resolution from live Plane state at boot → no missing-label-UUID class of bug
- post-create assert that the labels list is non-empty → raises `UnlabelledSubIssueError` on Plane data-corruption (UUID typo dropped silently)
- title shape `<Role>: <root_name> (<PROJECT_IDENTIFIER>-<N>)` from the root's name + identifier — agents do not type the title

Returns `{id, sequence_id, name, labels, parent, ...}`.

**Sub-issue title format:** `<Role>: <root_name> (<PROJECT_IDENTIFIER>-<N>)`. The root name comes from `pickup_issue` (§6.1). Don't truncate — Plane handles UI overflow itself. Always include the parent identifier in parentheses so the title remains traceable when sub-issues are listed out of context (e.g. global "assigned to me" view).

**Sub-issue names per role** (root issue named `Add user dashboard`, key `PROJ-123`, for illustration):
- `SPEC: Add user dashboard (PROJ-123)` (system-analyst)
- `Design: Add user dashboard (PROJ-123)` (designer)
- `Backend: Add user dashboard (PROJ-123)` (django-developer) or `Backend (Rust): Add user dashboard (PROJ-123)` (rust-developer — the qualifier is for humans; both use `artifact:backend`)
- `Frontend: Add user dashboard (PROJ-123)` (vue) or `Frontend (React): Add user dashboard (PROJ-123)` (react — `(React)` qualifier prevents collision with vue-developer when both run)
- `Android: Add user dashboard (PROJ-123)` (android-developer) and `iOS: Add user dashboard (PROJ-123)` (ios-developer)
- `1C: Add user dashboard (PROJ-123)` (1c-developer)
- `API Tests: Add user dashboard (PROJ-123)` (api-tester)
- `UX Tests: Add user dashboard (PROJ-123)` (ui-tester)
- `Mobile Tests: Add user dashboard (PROJ-123)` (mobile-tester)

**Reviews live as comments on the artifact being reviewed** — same pattern the architect already uses for `ARCH_REVIEW` on SPEC. Review of SPEC → comment on SPEC sub-issue. Review of Backend → comment on Backend sub-issue. Cross-cutting end-to-end verdict → comment on root. See §6.7b for the full pattern, including the iteration marker.

**One sub-issue per role per root, ever.** Iterations, follow-ups, per-feature splits, "prerequisite" work — none of these are reasons to create a second sub-issue with the same role label. The single sub-issue's `description_html` is the canonical artifact and is updated in place; intermediate findings live in comments on it. If scope genuinely outgrows the root → propose a **new root issue** to the initiator, created only on their yes with `relation: related-to`, not a nested sub-issue (see §6.13).

### 6.6 update_sub_issue_description
Replace your sub-issue's description (used on rework and incremental phase fills).

```python
mcp__plane-<workspace>__update_work_item(
    project_id=PROJECT_ID,
    work_item_id="<sub_uuid>",
    description_html="<new content>",
)
```

### 6.6b mark_phase_complete (business-analyst, system-analyst)
Phase-decomposed agents (BA, SA) carry a "Phase status" checklist inside their sub-issue's `description_html`. At the end of every phase they flip `- [ ] Phase N: …` to `- [x] Phase N: …`. The named operation hides the read-modify-write cycle and enforces ordering.

```python
# 1. Read current description
sub = mcp__plane-<workspace>__retrieve_work_item(project_id=PROJECT_ID, work_item_id=my_sub_uuid)
desc = sub["description_html"]

# 2. Validate ordering — refuse to close phase N if any earlier phase is still open
#    (parses checklist, asserts all "[ ] Phase 1..N-1" are now "[x]")

# 3. Replace `- [ ] Phase N:` with `- [x] Phase N:`
new_desc = desc.replace(f"- [ ] Phase {N}:", f"- [x] Phase {N}:", 1)

# 4. Persist
mcp__plane-<workspace>__update_work_item(
    project_id=PROJECT_ID,
    work_item_id=my_sub_uuid,
    description_html=new_desc,
)
```

If you're closing the final phase, also append a Phase status note like `- All phases complete — ready for ARCH_REVIEW`. The agent's role prompt defines the next-phase trigger conditions.

### 6.7 post_comment
Post an intermediate or final comment in your own sub-issue. Used for:
- Coders — final CHANGES summary
- Testers — bug reports, final test report
- Architect — ARCH_REVIEW + SPEC_APPROVED marker (on the SPEC sub-issue)

```python
mcp__plane-<workspace>__create_work_item_comment(
    project_id=PROJECT_ID,
    work_item_id="<sub_uuid>",
    comment_html="<...>",
)
```

**Coders' rule: never split CHANGES across multiple sub-issues.** If the SPEC has FR-1, FR-2, FR-3, you do NOT create a sub-issue per FR. You produce **one** Backend (or Frontend) sub-issue whose `description_html` covers all FRs in one CHANGES artifact, updated as you progress. Split inside the artifact (sections, headings) — never in Plane's tree.

### 6.7b post_review (reviewer + architect)

A review is a comment posted on the sub-issue (or root) whose contents you reviewed — the location encodes the scope. **The caller passes `sub_uuid` directly** — tower no longer re-discovers it from `(target, root_uuid)`.

**How to get `sub_uuid`:**

- **Everyone**: the spawn `issue_uuid` is the issue you were mentioned on — usually the upstream artifact, not yours. Resolve your own: `pickup_issue(spawn uuid)` → `root_uuid = parent or id`; `find_artifact_by_label(role, root_uuid)` (or `create_sub_issue(role, root_uuid)` on the first run). The architect reviews the SPEC sub-issue found the same way.
- **Final reviewer** iterating over multiple artifacts: resolve per-artifact via `find_artifact_by_label(role, root_uuid)` where `role` ∈ `spec` / `design` / `backend` / `frontend` / `android` / `ios` / `1c` / `api-tests` / `ux-tests` / `mobile-tests`. For the cross-cutting verdict use `sub_uuid=root_uuid`.

**How to compute `iter_n`:** read existing comments on the sub-issue (via `read_artifact`, which already returns the latest `comments_limit` comments by default), scan for prior `REVIEW (iter X) —` markers authored by your member id, and pass `iter_n = max(X) + 1` (or `1` if none).

**Recipe:**

```python
# 1. Determine iteration N from comments you already read via read_artifact:
prior = [c for c in artifact.comments if c.actor == AGENT_MEMBER_ID and re.search(r"REVIEW \(iter (\d+)\)", c.comment)]
N = (max(int(re.search(r"\(iter (\d+)\)", c.comment).group(1)) for c in prior) + 1) if prior else 1

# 2. Idempotency guard — if your last review is the most recent activity AND
#    nothing has changed since (no newer comment by anyone else, no description edit) → IDLE, STOP.

# 3. Post via tower (auto-stamps initiator mention; pass next_role to also ping the role that should pick up next):
mcp__plane-tower__post_review(
    sub_uuid=sub_uuid,            # the sub-issue being reviewed, resolved via find_artifact_by_label(role, root_uuid) — not the spawn uuid
    verdict=verdict,              # 'APPROVED' | 'CHANGES_REQUIRED' | 'BLOCKED'
    body_html="<p>{findings, severity, traceability}</p>",   # NO <mention-component> — tower refuses
    iter_n=N,
    next_role=None,               # e.g. 'system-analyst' if you want to ping the SA on CHANGES_REQUIRED
    workspace="<workspace_slug>", # usually inferred from WORKSPACE_SLUG env
)
```

Tower stamps the header `<p><strong>REVIEW (iter {N}) — {VERDICT}.</strong></p>` itself; do not include it in `body_html`. The body must not contain `<mention-component>` — the tower stamps initiator (and optional `next_role`) itself.

A single run may invoke `post_review` against multiple sub-issues (one per artifact with findings) plus a cross-cutting one on `root_uuid`. Each call is independent; iteration counters are per-sub-issue.

### 6.7c escalate_upstream_gap (any agent finding a defect upstream)
When a downstream agent (coder, tester, designer, reviewer) discovers a gap that belongs upstream — missing FR in SPEC, ambiguous AC, contradictory requirement, design decision needed — do NOT create a `prerequisite` sub-issue. Do NOT silently fix it locally. Escalate:

```python
mcp__plane-tower__escalate_upstream_gap(
    my_sub_uuid="<my_sub_uuid>",
    affected="SPEC §X.Y | REQUIREMENTS FR-N | Design Frame Z",
    issue="{1-2 sentences describing what is missing or contradictory}",
    proposed_resolution="re-trigger {role} to update {artifact}; I'll resume on the next run",
    upstream_role=None,           # e.g. 'system-analyst' to also ping SA alongside the initiator
    workspace="<workspace_slug>",
)
```

Then STOP. The initiator decides whether to re-trigger the upstream role; that role updates its **existing** artifact (no new sub-issue) and the initiator re-triggers you. This is how nuance is handled: artifacts are mutable, sub-issues are stable.

### 6.7d post_changes (coders)
The coders' final CHANGES summary on a Backend / Frontend sub-issue. Wraps the `artifact-templates` CHANGES template — agent supplies fields, operation renders the canonical HTML and posts as a comment **on the sub-issue identified by `sub_uuid`** (your own sub-issue, agent-base §9.7).

```python
post_changes(
    sub_uuid=<your own sub_uuid>,   # agent-base §9.7 — not the spawn uuid
    target='backend',               # 'backend' | 'frontend' | 'android' | 'ios' | '1c' | 'infra' — display label + OpenAPI defense
    summary='<implementation summary, agent-base §9.4>',
    files=[                          # changed files with one-line summaries
        ["apps/orders/models.py", "Add `Order.tracking_number`"],
        ["apps/orders/serializers.py", "URL-encode tracking_number"],
    ],
    verification=[                   # each check actually run, with its observed result
        ["pytest -q --ds conf.customers.test_settings tests/customers", "212 passed"],
    ],
    migrations=[["0042_order_tracking_number", "adds nullable column, default null"]],
    deviations_from_plan=[],
    not_implemented=[],
    ready_for_review=True,          # only when DoD met (see role prompt)
    next_role='api-tester',
)
```

Recipe:
1. Tower renders the canonical CHANGES section per `artifact-templates` SKILL (sections: Summary, Files, Migrations, Performance, Documentation, READY FOR REVIEW).
2. `create_work_item_comment(sub_uuid, comment_html)`.

Validations the operation enforces:
- If `migrations` is non-empty → the rendered HTML includes a "## Migrations" section.
- If `ready_for_review=True` → all DoD checkboxes from your role prompt must be reflected in the body (no gaps).
- **API documentation defense (Django coders).** When `target='backend'` and any path in `files` matches `**/views.py` / `**/serializers.py` / `**/schemas.py` (or a file diff touches a `class .*View` / `class .*Serializer` / `@extend_schema`), the op refuses `ready_for_review=True` unless `verification` contains a passing run of the project's OpenAPI verifier slash-command (typically `/verify-openapi`, defined in `$KB_DIR/kb/verify.md`; under the hood it wraps `manage.py spectacular --validate --fail-on-warn`). Zero warnings, zero errors. Catches the common pattern where coders ship endpoints without docstrings → ReDoc/Swagger empty in production. Full requirements (view docstring, `@extend_schema`, serializer `help_text`) live in `documentation-discipline` SKILL §"API endpoint documentation — drf-spectacular contract". If the project hasn't yet registered the verifier — `escalate_upstream_gap` (§6.7c).
- **Frontend coders** (target='frontend') — analogous defense pending; for now `verification` must include the project's own type-check (e.g. `tsc --noEmit`) and lint runs as separate lines.

### 6.7e post_bug_report (api-tester, ui-tester, mobile-tester)
A bug found during testing. Single op writes the ISTQB-structured comment on **your test sub-issue** (`test_sub_uuid` = your own test sub-issue, agent-base §9.7) and (optionally) links the affected coder's sub-issue.

```python
post_bug_report(
    test_sub_uuid=<your own test sub_uuid>,   # agent-base §9.7
    affected_sub_uuid=<resolved via find_artifact_by_label('backend' | 'frontend' | 'android' | 'ios', root_uuid)>,  # or None to skip back-link
    severity='major',            # blocker | major | minor | cosmetic
    title='Order tracking link returns 500 when tracking_number contains special chars',
    environment={'app': 'storefront-app Vue 3', 'browser': 'Chrome 120'},
    repro_steps=[
        'Login as customer (test acc 1)',
        "Open /account/orders/{id} where order has tracking_number='ABC/123'",
        'Click tracking link',
    ],
    actual='500 Internal Server Error, browser console "URLError: invalid char"',
    expected='per FR-2, opens https://cdek.ru/track/ABC%2F123 in new tab',
    fix_hint='slash not URL-encoded in serializer.tracking_url',
    screenshots=['<https-url>'],   # ui-tester / mobile-tester; api-tester passes []
)
```

Recipe:
1. Tower renders the ISTQB bug template per `artifact-templates`/`istqb-test-design`.
2. `create_work_item_comment(test_sub_uuid, comment_html)` — the bug lives in the test sub-issue.
3. If `affected_sub_uuid` is provided, the tower adds the back-link to the affected coder sub-issue inside `post_bug_report` — agents make no separate link call.

The two-way link prevents bugs from getting lost when reviewer or coder reads only one side.

### 6.7f mark_spec_approved (architect)
After an APPROVED `post_review` **and the initiator's OK on the gate-2 SPEC digest** (agent-base §9.1), the architect posts a separate flag comment that downstream coders look for as their "ready to start" signal.

```python
mark_spec_approved(
    spec_sub_uuid=<the SPEC sub_uuid — find_artifact_by_label('spec', root_uuid)>,
    summary_html="<p>backend scope: …</p><p>frontend scope: …</p>",
    next_role='django-developer',     # optional — pings the next coder alongside initiator
)
```

Recipe:
1. `create_work_item_comment(spec_sub_uuid, comment_html=template)` — single short comment per `artifact-templates` "SPEC_APPROVED marker".
2. The marker carries a mention to the initiator (and optional `next_role`).

Tower no longer verifies the prior review verdict — the architect just posted it themselves one step earlier, the check was a hang source on long pipelines.

Coders find this marker per §6.4 «What a role reads» (b): `list_comments` on the SPEC sub-issue, newest first, until the canonical opening `<p><strong>SPEC_APPROVED</strong>` — the description is not re-sent.

### 6.8 update_comment
At end of run — promote the startup comment (§6.2) into the final summary by editing it. Reuse the saved `comment_id`.

```python
mcp__plane-tower__update_comment(
    work_item_uuid="<sub_or_root_uuid>",
    comment_id="<startup_comment_id>",
    comment_html=(
        "<p><strong>{Agent} done.</strong> {one-line-summary}.<br>"
        "<a href=\"<sub_issue_url>\">{ArtifactName}</a> — your call.</p>"
    ),
    workspace="<workspace_slug>",
)
```

The body cannot contain `<mention-component>` — tower refuses. The initiator was already pinged once at startup (§6.2); a second ping here adds no signal and noise. If you genuinely need to re-ping the human at end (e.g. blocking question still unanswered), post a *new* comment via `request_handoff(target_role='initiator', message_html=…)` after the summary update.

**Summary format:**
- Line 1: `{Agent} done. {one-line summary}.`
- Line 2: link to your sub-issue (if comment lives in root) or artifact marker. **No mentions in the body.**

### 6.9 ask_blocking_question
A blocking question. Post in your sub-issue if it exists, else root. Tower stamps the initiator mention. STOP after.

```python
mcp__plane-tower__request_handoff(
    sub_uuid="<sub_or_root_uuid>",
    target_role="initiator",
    message_html="<p><strong>BLOCKED.</strong> {question}</p>",
    workspace="<workspace_slug>",
)
```

### 6.10 attach_screenshot (ui-tester)
Plane MCP has no upload op. Push the PNG to the project's screenshot store (S3 / object storage), then pass the URL in `post_bug_report(screenshots=[<url>])` — that is the attachment. There is no plane-tower link operation; do not call workspace-level `create_work_item_link`.

### 6.11 redirect_task
The mention reached the wrong role. Hand off to the correct role on root via `request_handoff` — tower stamps both the target-role mention and the initiator mention.

```python
mcp__plane-tower__request_handoff(
    sub_uuid="<root_uuid>",
    target_role="<correct_role>",      # e.g. 'react-developer' if SPEC mentions UI work
    message_html="<p>Not my task. Looks like work for the {target_role} — please re-route.</p>",
    workspace="<workspace_slug>",
)
```

### 6.12 finalize_done (initiator only)
Close every sub-issue + root in one pass. Agents never run this; it's the user's final action after a successful release.

```python
# For each sub-issue + root:
mcp__plane-<workspace>__update_work_item(
    project_id=PROJECT_ID,
    work_item_id="<uuid>",
    state=STATE_DONE,
)
```

### 6.13 phase_split — when scope outgrows the root
Sometimes mid-pipeline it becomes clear the work spans more than one cohesive deliverable: a follow-up phase, a parallel feature, a prerequisite that deserves its own SPEC. The wrong move is to add another SPEC sub-issue, or to nest sub-issues two levels deep. The right move:

- The first check is at the start: one root = one deliverable that ships and is accepted on its own. The business-analyst proposes the split at gate 1, the system-analyst stops before Phase 2 if the SPEC would still cover several (role prompts). Growth found before `SPEC_APPROVED` takes the same path. On the yes to a split, Tron files the new roots and relays their ids to the business-analyst, who narrows REQUIREMENTS in place to this root's part and re-locks at gate 1; a system-analyst stopped on scope growth resumes from that narrowed REQUIREMENTS and edits its SPEC in place. After `SPEC_APPROVED` nothing the SPEC approved is split off: only work outside the approved SPEC goes to a new root; the approved scope stays and ships here.
- **1C work** is always a root of its own: 1C next to any other coder's work is the same split, on the same terms as two backend coders below.
- **Two backend coders on one root** (Django and Rust work) is a split the system-analyst stops on in Phase 1 even when REQUIREMENTS record a declined split — the business-analyst does not assign coders, and a root has one Backend sub-issue and one backend coder, whom the testers wait for and who starts the frontend and mobile coders. On the initiator's yes, Tron files the roots as above; the root that needs the other's work names in SPEC §1 the upstream root, its merged commit and its repository (always), and its coders checks that merge first (agent-base §9.5 step 2a).
- Agents do not split scope themselves. They post a `BLOCKED — scope growth` comment in their own sub-issue (per §6.7c structure but with `Issue: scope of root <PROJECT-N> has grown beyond original SPEC; <one-line description of split>`), mention initiator, STOP.
- On the user's yes to that split, Tron creates each **new root issue** describing the new phase / feature, links it with `relation: related-to` (or `blocks` / `blocked-by` as appropriate) and relays the ids; the pipeline on a new root starts in the order the split named.
- Sub-issues never have grandchildren. The tree is exactly two levels deep: root → role sub-issue → (comments). Any work that doesn't fit in the role sub-issue's `description_html` belongs in a different root.

### 6.13b Short pipelines — when the full SDLC is overkill

A documentation update or a one-line config tweak doesn't need 7 sub-issues + ARCH_REVIEW + REVIEW. The route of a root is its one `pipeline:*` label; agents read it as `pickup_issue` → `route` (§6.1). Routes:

**`pipeline:doc-only`** — pure documentation work (README, ADR notes, internal `kb/*.md`, docstrings). No code paths, no test coverage, no architecture decisions.

Flow:
1. Initiator creates the root issue with the label `pipeline:doc-only` (in addition to any artifact label).
2. Initiator triggers the relevant **coder** (django / rust / react / vue / android / ios / 1c) directly — there is no BA, SA, architect, designer, or tester run.
3. The coder works in **doc-only mode**: in its own worktree (agent-base §9.5), no PLAN, writes only documentation, posts `post_changes(sub_uuid=<own sub_uuid — agent-base §9.7>, target='backend'|'frontend'|'android'|'ios'|'1c', summary='docs only — see diff', files=[…doc files…], verification=[], ready_for_review=False)`.
4. Initiator reviews the diff; on «accepted» Tron pushes the branch and opens the MR (agent-base §9.5 step 7), the initiator merges it and closes the task. No final reviewer pass.

Every other agent (BA, SA, architect, designer, testers, reviewer) MUST detect this route at startup (`pickup_issue` → `route == 'doc-only'`) and `redirect_task` to the coder before doing any work — see role prompts.

**`pipeline:bug`** — one bug fix: the BA's short form («Short form: bug or incident» in `business-analyst.md`). The BA sets it with `set_pipeline_route(root_uuid, 'bug')` and clears it with `set_pipeline_route(root_uuid, None)` if the task turns out to need the full form. The pipeline is the usual one with all three gates; what changes: the SA writes the short SPEC with a named repro test (`system-analyst.md` «Bug route»), the coder's PLAN starts with that test red (agent-base §9.5 step 3), the testers cover the bug, the acceptance criteria and the touched screens / endpoints only.

`set_pipeline_route(root_uuid, route, workspace=None)` — `route` is `'bug'`, `'doc-only'` or `None`. Sets the root's one `pipeline:*` label (replacing another route, `None` removes them), keeps every other label, refuses a sub-issue, is idempotent (`changed: False` when nothing to do). The label missing from the project → `LabelNotFoundError` («run `plane-conductor setup`»). Plane replaces the whole label set on write, so a label someone adds in the Plane UI in the same moment can be lost.

**`pipeline:trivial`** — reserved for future use (e.g. a typo fix, a one-line config nudge). Not implemented yet; placeholder so initiators don't repurpose `pipeline:doc-only` for code work.

### 6.14 link_related_root (initiator only)
Connect a newly-created phase / parallel-feature root to its predecessor. Used right after the initiator creates the new root in response to a `phase_split` escalation. Agents do not run this — but the operation is documented here for completeness and for future tooling.

```python
link_related_root(
    other_root_uuid="<predecessor-root-uuid>",
    kind="related-to",   # "related-to" | "blocks" | "blocked-by"
)
```

Recipe:
1. `mcp__plane-<workspace>__create_work_item_relation(project_id, work_item_id=<new_root>, related_issue=<other_root>, relation_type=<kind>)`.
2. Plane creates the inverse relation automatically on the other side.

Use `blocks` / `blocked-by` only when the dependency is hard (the new phase cannot start until the old one merges). Otherwise prefer `related-to` so neither root is gated by the other.

---

## 7. Re-entry — first run / continuation / rework / idle

Every agent run is one of: first run, continuation, rework, or idle. Algorithm:

```
1. pickup_issue(issue_uuid=<spawn uuid>) (§6.1) → root_uuid = parent or id
2. find_artifact_by_label(role=<my role key>, root_uuid=root_uuid) (§6.3) → my_sub or None

3. If my_sub is None:
   → FIRST RUN: the role's full process (see role prompt); its own sub-issue, if the
     role owns one, and the startup comment as agent-base §9.7 and §7 say.

4. If my_sub exists:
   → Read my_sub comments with `list_comments(limit=200)` (newest first; one call, so no page
     shifts under new comments; only past 200 `offset` back) until your status line or startup
     comment is in view — every comment newer than its cutoff is read,
     and on the spawn issue when it is not my_sub the handoffs
     and comments addressed to your role (a role that handed off on its own sub-issue or the
     root left it there; other comments on a shared root are not yours).
   → Find your own most recent startup/summary comment by AGENT_NICKNAME.
   → Check 4c first: a finished run is IDLE even when nothing came after it.

   4a. Since the «comments read to <time>» of your status line — a cutoff taken before the
       first of the two reads (agent-base §9.5 step 3a checkpoint; runs before plugin 0.6.44
       also wrote one at a session budget); no status line → your startup comment —
       only your own comments — step notes («Step N done»), status lines and, from those older
       runs, a handoff to yourself — and no «rework pending» in it → CONTINUATION.
       Previous run was interrupted. Re-read description + comments,
       determine where you stopped, drive to summary.

   4b. Since that time a comment from the initiator / reviewer / tester / designer / another
       coder, a handoff to you from another role (on my_sub, or on the spawn issue — there only
       handoffs and comments addressed to your role count), or «rework
       pending» in your status line → REWORK (even when your self-handoff is the latest).
       Read the feedback. Update description (§6.6). Post a comment
       describing changes (§6.7). Update startup-to-summary (§6.8).

   4c. Latest is your own `done` summary, nothing new from the initiator or another role → IDLE.
       Work already submitted, waiting on initiator. STOP without action.
```

**Idempotency:** on continuation/rework — never create a second sub-issue, never post a fresh startup comment. Reuse the existing ones.

**Reviewers (final reviewer + architect) skip steps 4a/4b — they have no own sub-issue.** The architect also re-enters on an **unchanged** SPEC for a designer handback or the initiator's gate-2 reply (`architect.md` steps 12c/12d). They detect re-entry by reading their own previous review comments (markers `REVIEW (iter N)` / `ARCH_REVIEW (iter N)`) on the artifact they're reviewing (§6.7b). New iteration if and only if the artifact has changed since the last review — the architect's own minor edits after its APPROVED (`architect.md` step 12a), and the SA's delta of minors the architect handed over, are not a change

Phase-decomposed agents (BA, SA) layer a "Phase status" checklist inside the description on top of this. The first `[ ]` marks the next phase; their role prompt defines per-phase entry/exit.

---

## 8. Preconditions per role

What must already exist on the root issue for an agent to do meaningful work. The trigger is always the initiator's `@mention`, but the agent verifies preconditions on startup. If unmet → `ask_blocking_question` (§6.9), STOP.

| Role | STOP if missing on root |
|---|---|
| business-analyst | nothing (works with the root description draft) |
| system-analyst | root description empty / no REQUIREMENTS |
| architect | no sub-issue with `artifact:spec` |
| designer | no `artifact:spec` sub-issue **or** no APPROVED ARCH_REVIEW on it (the designer runs before gate 2; `SPEC_APPROVED` comes after) |
| backend coder (django-developer / rust-developer) | no `artifact:spec` sub-issue **or** no `SPEC_APPROVED` marker; also: SPEC §1 names an upstream backend root whose commit is not merged (agent-base §9.5 step 2a) |
| frontend coder | no `artifact:backend` with CHANGES (when API integration needed) **or** no `artifact:design` sub-issue (when SPEC declared design dep) |
| api-tester | no `artifact:backend` sub-issue (or no CHANGES comment in it) |
| ui-tester | no `artifact:frontend` sub-issue (or no CHANGES comment in it) |
| android-developer / ios-developer | no `artifact:spec` sub-issue **or** no `SPEC_APPROVED` marker; ios-developer also: the SPEC's `shared` work not merged into `<base>` |
| mobile-tester | no `artifact:android` / `artifact:ios` sub-issue (or no CHANGES comment in it) |
| 1c-developer | no `artifact:spec` sub-issue **or** no `SPEC_APPROVED` marker; also: SPEC §1 names an upstream root whose commit is not merged (agent-base §9.5 step 2a) |
| reviewer | no sub-issue with CHANGES — nothing to review yet |

---

## 9. Sub-issue states (decorative)

> **The protocol does NOT depend on Plane states.** They exist for the initiator's visual navigation in the Plane UI.

Default Plane states (`Backlog`, `Todo`, `In Progress`, `Done`, `Cancelled`) are sufficient. Optional `Review` and `Blocked` can be added via `mcp__plane-<workspace>__create_state`.

Optional semantics if you add them:
- `In Progress` — agent working, or initiator gave feedback and waits for revision
- `Review` — agent submitted iteration, awaiting review
- `Blocked` — agent posted blocking question, awaiting answer
- `Done` — final, set only by the initiator in §6.12

---

## 10. Setup checklist

Before the first pipeline run, `plane-conductor setup` should:

- [ ] Create one bot member account per role nickname in your Plane workspace
- [ ] Add bots as project members
- [ ] Create labels per §4 (11 artifact + 15 role)
- [ ] Optional: create `Review` and `Blocked` states
- [ ] Configure your screenshot store (S3 bucket / object storage) for §6.10
- [ ] Persist resolved UUIDs (project, members, labels, states) into the workspace's `conductor.d/<workspace>.yaml` — the tower hydrates them at boot and exposes them to agents through the structured MCP tools

---

## 11. Conventional Commits (coders)

Coders commit on their own worktree branch without asking (agent-base §6a, §9.5); after gate 3 Tron pushes the task branch and opens the MR, the initiator merges it (agent-base §9.5 step 7); nobody pushes to `<base>`. **One commit per task:** the branch is exactly one commit over `<base>`; every fix amends it locally, before the single push (agent-base §9.5 steps 5, 7). Format:

```
<type>(<scope>): <task> (<PROJECT_IDENTIFIER>-<N>)

<body — optional>

Refs: <PROJECT_IDENTIFIER>-<N>
```

Types: `feat`, `fix`, `refactor`, `perf`, `chore`, `docs`, `test`, `style`, `build`, `ci`.
Scope: module/service path (e.g. `orders`, `checkout`, `frontend/account`).
The `Refs:` footer is mandatory — links the commit to its Plane issue.

---

## 12. Universal rules

- **Never** `curl` or hit Plane REST directly — only the `mcp__plane-tower__*` operations in your `tools:` line.
- **Always** check preconditions (§8) before starting.
- **Never** hand-write mentions. Downstream roles are triggered through `request_handoff(target_role=…)` / `next_role=` (agent-base §9).
- **Never** close the root issue or another agent's sub-issue — final close = §6.12, by the initiator.
- On re-runs — only update existing sub-issues / comments (see §7). No duplicates.
- Screenshots — upload to the project's storage, pass the URL in `post_bug_report(screenshots=[…])`; never base64-embedded.
- All comments are HTML (`<p>`, `<strong>`, `<code>`, `<a>`, `<mention-component>`).
