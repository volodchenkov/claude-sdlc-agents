---
name: artifact-templates
description: Use this skill when an agent in the Plane Conductor pipeline writes any artifact — REQUIREMENTS, SPEC, ARCH_REVIEW, SPEC_APPROVED marker, Design brief, PLAN, CHANGES, test plan, bug report, REVIEW. Provides canonical Markdown templates so all agents produce uniform structure across the pipeline. Read the matching template before composing your artifact.
---

# Artifact Templates

This skill provides the **uniform Markdown structure** for every artifact produced in the Plane Conductor pipeline.

**When you load this skill:** find the section matching the artifact you are about to write, copy the template, fill it in. Don't invent structure — uniformity is the whole point.

**Storage rules** (defined in `plane-api.md` §2):

| Artifact | Where it lives in Plane |
|---|---|
| REQUIREMENTS | `description_html` of root issue (the business-analyst) |
| SPEC | `description_html` of SPEC sub-issue (the system-analyst) |
| ARCH_REVIEW | comment in SPEC sub-issue (the architect) — posted via `post_review(sub_uuid=<the SPEC sub_uuid — find_artifact_by_label('spec', root_uuid)>, …)` |
| SPEC_APPROVED marker | comment in SPEC sub-issue (the architect, after iterations) — posted via `mark_spec_approved(spec_sub_uuid=<the SPEC sub_uuid — find_artifact_by_label(role='spec', root_uuid)>, …)` |
| Design brief | `description_html` of Design sub-issue (the designer) |
| PLAN (backend / frontend / mobile / 1C) | `description_html` of role sub-issue (the django-developer / the rust-developer / the vue-developer / the react-developer / the android-developer / the ios-developer / the 1c-developer) |
| CHANGES (backend / frontend / mobile / 1C) | comment in role sub-issue (the django-developer / the rust-developer / the vue-developer / the react-developer / the android-developer / the ios-developer / the 1c-developer) — posted via `post_changes(sub_uuid=<own sub_uuid — agent-base §9.7>, target=…, …)` |
| Test plan (API / UX / mobile) | `description_html` of test sub-issue (the api-tester / the ui-tester / the mobile-tester) |
| Bug report | comment in test sub-issue + back-link to relevant Code sub-issue — posted via `post_bug_report(test_sub_uuid=<own sub_uuid — agent-base §9.7>, affected_sub_uuid=…, …)` |
| Test report | comment in test sub-issue (final summary by the api-tester / the ui-tester / the mobile-tester) |
| Per-artifact REVIEW | comment on the artifact's sub-issue (the reviewer) |
| Cross-cutting REVIEW verdict | comment on root issue (the reviewer) |

All artifacts written as **Markdown**, then converted to HTML for `description_html` / `comment_html`. Plane preserves headings, bold, lists, code blocks, tables, links.

---

## Mandatory footer — Completion Report (every artifact)

Every template below ends with a **Completion Report** section. For CHANGES and bug reports the tower renders the comment from fields, so the Completion Report goes into the fields: done items are `files`, every blocked / skipped item with its reason goes into `not_implemented`. Do not omit it — it is what kills the «сделал X, Y, но Z оставил на потом» tail (see `agent-base` §0b for the full doneness rule).

```markdown
## Completion Report

| # | Task | Status | Reason |
|---|---|---|---|
| 1 | {Concrete task, one line} | done | — |
| 2 | {Concrete task} | blocked | {what blocks + what unblocks} |
| 3 | {Concrete task} | skipped | вне scope PLAN, отдельным тикетом {TICKET-ID} |
```

- `Status` — exactly one of `done` / `blocked` / `skipped`. No «partially», no «WIP», no «postponed».
- `Reason` for `done` — always `—`.
- `Reason` for `blocked` — the specific blocker + what unblocks it.
- `Reason` for `skipped` — one of: `вне scope, отдельным тикетом <ID>` / `делает {role} — тег поставил` / `требует ADR — вопрос initiator сформулирован`.
- **Banned reasons** (auto-reject; see `agent-base` §0b): «следующим заходом», «в следующей итерации», «MVP-упрощение», «отдельным PR-ом» without a ticket ID, «почти готово», «остался нюанс», «UI/тесты/миграция позже» without a ticket.

Free-form prose paragraphs like «а вот эти три вещи ещё бы стоило когда-нибудь сделать» after the Completion Report are **noise** — either it's a real follow-up (row in the table with a ticket ID) or it's an aside (drop it).

For artifacts that are single-review comments (ARCH_REVIEW, per-artifact REVIEW), the Completion Report table covers the review items themselves — what was checked, what verdict, what blocks approval.

---

## REQUIREMENTS (the business-analyst) — BABOK v3 4-type structure

the business-analyst fills this template across **4 interview phases** — a single bug or incident fix with the expected behaviour stated and no role change uses the short form instead (`business-analyst.md` «Short form: bug or incident»). See `babok-elicitation` skill for the technique behind each phase. Re-entry detection uses the "Phase status" section (last) — first unchecked phase = current phase.

```markdown
# {Title}

## 1. Business Requirements
*(Phase 1 — answers "why")*

Higher-level needs of the enterprise.
- {1–3 bullets / paragraphs of business outcome}

**Success metrics:**
- {observable indicators — what changes if this ships well}

## 2. Stakeholders
*(Phase 1)*

| Stakeholder | Role | Needs (high level) | Influence |
|---|---|---|---|
| {actor} | {what they do} | {what they want from this work} | high / medium / low |

## 3. Stakeholder Requirements
*(Phase 2 — needs per actor, not yet "what system does")*

### {Actor 1}
- {need expressed from their perspective}

### {Actor 2}
- ...

## 4. Solution Requirements
*(Phase 3 — Functional, Phase 4 — Non-functional)*

### Functional Requirements
- FR-1: {observable system behaviour}
- FR-2: ...

### Non-functional Requirements
- NFR-1: {performance / latency / throughput}
- NFR-2: {security / privacy / compliance}
- NFR-3: {scalability / availability}
- NFR-4: {usability / accessibility}

## 5. Transition Requirements
*(Phase 4 — temporary capabilities for moving from current to future state)*

- **Data migration**: {backfill / one-time migration / ETL}
- **Parallel run / coexistence**: {old & new endpoints both alive for N days}
- **Feature flag rollout**: {percentage rollout, kill-switch}
- **Training / documentation**: {operator runbooks, customer-facing help}
- **Deprecation**: {deprecation header, sunset date, migration guide}

## 6. Acceptance Criteria
*(Phase 3 — Given/When/Then format, Gherkin-style)*

```
Given <precondition>
When <action>
Then <observable result>
```

Each FR-N gets at least one acceptance criterion. Edge cases included.

## 7. Out of scope
*(any phase — capture explicit non-goals as they arise)*

- {item} — {reason / when it might come back}

## 8. Open questions
*(any phase — questions still pending answer)*

- {numbered list with the initiator/the architect target where relevant}

---

## Phase status

the business-analyst uses this to track which interview phase has been completed. Re-entry detection reads this list — first unchecked = current phase.

- [ ] Phase 1: Vision & Stakeholders → fills sections 1, 2
- [ ] Phase 2: Stakeholder Requirements → fills section 3
- [ ] Phase 3: Functional & Acceptance → fills section 4 (Functional) + section 6
- [ ] Phase 4: Non-Functional & Transition → fills section 4 (Non-functional) + section 5
- [ ] Phase 5: Final lock — all phases ✓, no open questions, ready for the system-analyst
```

---

## SPEC (the system-analyst) — phase-decomposed, with C4 / DDD / ADR / traceability

the system-analyst fills this template across **6 phases** (chained inside one run via Auto-advance; stop only on OQ/ADR blockers). See `system-design-techniques` skill for the rationale of each section. Re-entry uses the Phase status section at the bottom.

### Conciseness rules — keep SPEC under control

A SPEC is read by the architect, designer, coders, testers, and the final reviewer, often multiple times. A bloated SPEC hits Claude Code's MCP tool-result token cap and silently hangs the reader (the PROJ-38 incident: ~110 KB description blocked every downstream agent). Apply these four rules whenever you write or revise the SPEC.

1. **Revisions REPLACE in place. Never accumulate parallel versions.** When the architect's `CHANGES_REQUIRED` or a downstream `BLOCKED — upstream gap` lands on §X.Y, rewrite §X.Y so it reflects the *final, correct* decision — overwrite the prior text. Do not add a "Revision 2" block below the original. Do not paste both versions side-by-side. The whole point of one-sub-per-role is that the SPEC has *exactly one current state*. Record the change as a single line in the `## Revision history` footer (template below): `Rev N — YYYY-MM-DD: <one-line summary; link to the BLOCKED / ARCH_REVIEW comment>`.

2. **ADR-thin by default.** ADRs are decision *records*, not dissertations. The default shape is Context (1–2 sentences) → Decision (1 sentence) → Consequences (2–4 bullets). Skip `Alternatives considered` unless an alternative was actually proposed and rejected with a substantive reason — copy-pasting "Option B: did not pursue because it was worse" adds tokens, not signal. Use the thin template below; only stretch into the long template when the decision is genuinely controversial.

3. **Reference, don't quote.** When SPEC §X.Y addresses a requirement, write `implements FR-3` and stop — do not re-paste the FR text. The reviewer can open REQUIREMENTS to see it; the model can resolve cross-references. Quoting upstream artifacts triples the bytes for zero new information.

4. **Section soft budget: ~400 words per §X.Y subsection, ~2000 words per §X top-level section.** If you blow past, something is wrong: either you're padding, or the subsection should be split into siblings, or it belongs in a separate sub-issue. Word budgets are not hard limits enforced by the tool layer — they are a smell test. Re-read the section; if half of it could be removed without losing meaning, remove that half.

```markdown
# SPEC: {Title}

## Assumptions
List anything the system-analyst assumes is true without explicit confirmation. Each assumption is a future test target — if wrong, SPEC needs revision.
- {assumption 1}
- {assumption 2}

## 1. Context & Domain
*(Phase 1)*

### Overview
1–2 paragraphs of what is being built. Anchored on REQUIREMENTS sections 1 (Business) and 3 (Stakeholder Requirements).

### System Context (C4 Level 1) — only if change affects system boundary
```mermaid
flowchart LR
    Customer((Customer)) --> Storefront[<storefront-app>]
    Storefront --> API[<backend-app>]
    API --> ExternalSystem[CDEK / Payment / etc.]
```

### Affected bounded contexts (DDD)
- `customers` — {what changes here}
- `users` — {what changes here, or N/A}
- `sellers`, `employees`, `common`, `shared` — {as relevant}

### Affected frontends
- `<storefront-app>` (Vue 3 / Nuxt 3): {pages, components}
- `<admin-panel>` (Vue 2 / Nuxt 2): {if any}
- `<pos-panel>` (Vue 2 / Nuxt 2): {if any}
- `<angular-admin-app>` (Angular): {if any}

## 2. Data Model
*(Phase 2)*

### {Service}.{ModelName}
- Field `{name}: {type}` — {description, null/blank, default, constraints}
- Indexes: {single / composite / partial}
- FK on_delete semantics: {CASCADE / PROTECT / SET_NULL — and why}
- Multi-tenancy: `company = ForeignKey('companies.Company', on_delete=PROTECT)` ✓ confirmed
- Migration: {description, backward-compatibility approach}

## 3. API Contract
*(Phase 3)*

### {METHOD} /api/v1/{path}/
**Purpose:** {what it does}

**Request:**
```json
{ "field": "..." }
```

**Response 201:**
```json
{ "id": "uuid", "..." }
```

**Errors:**
- `400 Bad Request` — {validation cases}
- `403 Forbidden` — {permission cases}
- `404 Not Found` — {missing resource cases}
- `409 Conflict` — {state-conflict cases, if any}

**Idempotency:** {Idempotency-Key header / N/A}
**Pagination:** {cursor / N/A}
**Filtering:** {?status=, ?ordering= / N/A}
**Versioning:** {/api/v1/ — and parallel-run plan if breaking}

## 4. Frontend Behaviour & Business Rules
*(Phase 4)*

### Frontend
- App: {<storefront-app> / <admin-panel> / <pos-panel> / <angular-admin-app>}
- Page / route: {path}
- New components: {ComponentName} — {responsibility}
- State management: {Pinia store / Vuex module}
- Data fetching: {useFetch / useAsyncData / $axios pattern}
- Loading / empty / error states: {what user sees}

### Business Rules
Non-trivial logic NOT obvious from API contract:
- BR-1: {rule statement}
- BR-2: ...

### State machine (if relevant)
```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Confirmed
    Confirmed --> Shipped
    Shipped --> Delivered
    Delivered --> [*]
```

## 5. Quality Attributes
*(Phase 5)*

### Security & Multitenancy
- Every new endpoint: queryset filtered by `company=request.user.company`
- Permission classes: {DRF permission names}
- PII handling: {sensitive fields, masking, logging policy}
- HMAC / signed tokens for integrations: {applicable / N/A}

### Performance
- Expected QPS: {peak / average}
- Caching strategy: {SegmentModelCache / Redis with TTL / N/A}
- Indexes (cross-ref §2): {what supports the hot queries}
- Async / Celery: {which tasks, retry strategy}

### Migration plan (if breaking change)
Multi-step deployment to maintain backward compatibility:
1. Add new field/endpoint, nullable / default / parallel-running
2. Backfill / dual-write
3. Migrate clients
4. Remove old field/endpoint

## 6. Open questions & Architectural Decisions
*(Phase 6)*

### Architectural Decision Records (ADR)
Use this for any non-obvious architectural choice. Status: Proposed → Accepted (the architect approves) / Superseded.

**Thin template (default).** Three required fields, three sentences if possible:

#### ADR-N: {decision in one phrase}
**Status:** Proposed | Accepted | Superseded by ADR-M
**Context:** {1–2 sentences — what's the force, why is this even a decision}
**Decision:** {chosen option, one sentence}
**Consequences:**
- {positive bullet}
- {negative or trade-off bullet}

**Extended template — only when the decision is genuinely controversial** (someone proposed an alternative with a substantive case for it). Add an `Alternatives considered` block listing each rejected option in one sentence with one-line rejection reason. Do not pad with imagined alternatives; an ADR with three theoretical alternatives no one actually argued for is noise.

### Open questions
- Numbered. Each addresses the initiator or the architect explicitly.

## 7. Traceability
*(Phase 6 — final lock)*

| Requirement | Addressed in SPEC section |
|---|---|
| FR-1 from REQUIREMENTS | §2 (model field), §3 (endpoint), §4 (UI component) |
| FR-2 | §3 ({METHOD} /api/.../) |
| NFR-1 latency | §5 Performance (composite index, caching) |
| NFR-2 multi-tenancy | §5 Security (queryset filter) |
| NFR-3 transition: data backfill | §5 Migration plan |

Every FR/NFR from REQUIREMENTS must have a row. Every SPEC §-section must trace back to a REQUIREMENTS item or be flagged as "the system-analyst's assumption" (move to Assumptions section).

---

## Phase status

the system-analyst uses this for re-entry detection — first unchecked phase = current phase.

- [ ] Phase 1: Context & Domain → fills sections 1
- [ ] Phase 2: Data Model → fills section 2
- [ ] Phase 3: API Contract → fills section 3
- [ ] Phase 4: Frontend & Business Rules → fills section 4
- [ ] Phase 5: Quality Attributes → fills section 5
- [ ] Phase 6: Final lock — ADRs + Open questions resolved + Traceability matrix complete; ready for the architect ARCH_REVIEW

## Revision history

One line per revision after the initial Phase 6 lock. Append only — earlier entries stay. Format: `Rev N — YYYY-MM-DD: <one-line summary; link to ARCH_REVIEW / BLOCKED comment>`.

- Rev 1 — initial Phase 6 lock
- Rev 2 — YYYY-MM-DD: <summary of CHANGES_REQUIRED resolution, link to ARCH_REVIEW iter K>
- ...
```

---

## ARCH_REVIEW (the architect — comment on SPEC sub-issue)

Each iteration of review = **new comment** (don't edit previous; preserve history).

**Verdict rule** — every finding gets fixed; only blocker / major return the artifact (`CHANGES_REQUIRED`); minors are listed and fixed in the same pass; iteration N>1 reviews the delta only. See `code-review-discipline` skill (Verdict logic) and `agent-base` §9.3.

```markdown
# ARCH_REVIEW iteration {N}

**Verdict: {APPROVED | CHANGES_REQUIRED | BLOCKED}**

## Area coverage
| Area | Status | Note |
|---|---|---|
| 0. Implementation-readiness (ATAM concrete scenarios — every model field has explicit type/constraints/`on_delete`; every endpoint has request/response/error codes; every screen has explicit loading/empty/error/partial/success states; every BR is a testable invariant) | ✓ / ⚠ / ✗ | ... |
| 1. Service boundaries (DDD, importlinter) | ✓ / ⚠ / ✗ | ... |
| 2. Multitenancy (company filter, queryset scope) | ✓ / ⚠ / ✗ | ... |
| 3. Performance (N+1, indexes, caching, async) | ✓ / ⚠ / ✗ | ... |
| 4. Transactions & concurrency (atomic, idempotency, race) | ✓ / ⚠ / ✗ | ... |
| 5. Integration security (HMAC, secrets, rate limit) | ✓ / ⚠ / ✗ | ... |
| 6. Migrations & Transition (backward compat, multi-step, flags) | ✓ / ⚠ / ✗ | ... |
| 7. Project rules & exemplars (repo `CLAUDE.md`, `Follows:` opened and compared) | ✓ / ⚠ / ✗ | ... |

## ADR validation
| ADR | the system-analyst's status | My action | Note |
|---|---|---|---|
| ADR-1 {title} | Proposed | Accept / Modify / Reject | ... |
| ADR-2 {title} | Proposed | Accept / Modify / Reject | ... |

For Modify / Reject — give the new wording or counter-decision.
If SPEC has architectural choices NOT captured as ADR but should be → list them with severity major.

## Traceability check
- Every FR / NFR from REQUIREMENTS has SPEC entry: ✓ / ✗ (list gaps)
- Every Transition Requirement maps to §5 Migration plan: ✓ / ✗
- Every SPEC item traces to FR/NFR or to "Assumptions": ✓ / ✗ (list invented scope)

## Findings
### {finding-id}: {short title}
- Severity: blocker / major / minor
- Where: {SPEC §-section, ADR-N, or Traceability row}
- Issue: {what's wrong}
- Suggested fix: {what to change}

## What is good
Briefly note what's done right — so the system-analyst keeps it on iteration N+1.

## Status next
- APPROVED → post the SPEC digest for gate 2 (`agent-base` §9.1, §9.4). After the initiator's OK, post the `SPEC_APPROVED` marker (template below); coders unblocked.
- CHANGES_REQUIRED → the system-analyst addresses findings, updates SPEC, the architect re-reviews as iteration {N+1}.
- BLOCKED → upstream input missing (e.g. REQUIREMENTS too vague). Mention the initiator, escalate.
```

---

## SPEC_APPROVED marker (the architect — final comment after APPROVED ARCH_REVIEW)

Posted via `mark_spec_approved(spec_sub_uuid=<the SPEC sub_uuid — find_artifact_by_label(role='spec', root_uuid)>, summary_html=…, next_role=…)` (`plane-api.md` §6.7f). The named op renders the canonical "**SPEC_APPROVED**" comment with the architect's summary and posts it on the SPEC sub-issue with a mention to the initiator (and optional `next_role`). Coders find it by scanning SPEC comments for the leading `**SPEC_APPROVED**` token. Tower no longer verifies that a prior APPROVED REVIEW exists — the architect just posted it one step earlier.

---

## Design brief (the designer) — UX flow + Figma frame inventory

The brief lives in the Design sub-issue's `description_html`. Iterations via comments. the designer re-uses this template in Mode B (UX review) post-implementation as a checklist.

**Anchor discipline (per agent-base §4b.3):** every URL / Figma frame ID / vendor-doc anchor in this template must have been opened via `WebFetch` / Figma MCP / `get_design_context` **in this turn**. If not opened → prefix with `unverified:` inline (e.g. `{unverified: https://…}`) and add a Completion Report row `blocked — anchor not fetched, need <access>`. Bare unopened URLs = fabricated citation = REVIEW finding. Same rule applies to vendor-doc anchors in SPEC §5.

```markdown
# Design: {Title}

## Figma
Primary link with anchor: {https://www.figma.com/file/.../frame?node-id=123-456}

Additional frames (referenced in screen/state matrix below):
- Empty state: {anchor}
- Error state: {anchor}
- Mobile variant: {anchor}

## UX flow
Step-by-step user journey from entry to exit. **Behaviour, not pixels.**
1. User lands on {screen} from {previous context}.
2. Sees {primary content / CTA}.
3. Selects {option / interaction}.
4. Sees {next state with feedback}.
5. ...

## Screen / state matrix

For every screen, declare which states are designed. 8-state minimum (see `ux-design-discipline` skill).

| Screen | Empty | Loading | Partial | Success | Error | Permission denied | Edge | Disabled |
|---|---|---|---|---|---|---|---|---|
| /account/orders | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | N/A |
| /account/orders/{id} | N/A | ✓ | N/A | ✓ | ✓ | ✓ | ✓ | ✓ (locked status) |

Each ✓ has a Figma frame; N/A has reason.

## Components introduced

For each new component:
- **Name:** ComponentName
- **Purpose:** one line
- **Variants:** primary / secondary / ghost / disabled
- **Props (if known):** {prop names + intended types — coder owns final API}
- **Accessibility:** focus order, keyboard interactions, ARIA roles
- **States:** which of the 8 states the component supports

## Heuristics check (Nielsen 10)

Brief notes on which heuristics drove the design decisions:
- Visibility of system status: {how / where applied}
- Match real world: {label choices, mental model}
- User control: {undo / cancel paths}
- ... (only for heuristics with non-obvious application)

## Brand / system tokens

- Colors: use semantic tokens from design system ({primary}, {error}, {surface-1}, etc. — not hex literals)
- Typography: use tokens ({heading-md}, {body-sm}, ...)
- Spacing: use 4 / 8 / 16 / 24 / 32 scale; no arbitrary values
- Motion: max 200ms transitions; respect `prefers-reduced-motion`

## Accessibility callouts (in addition to default WCAG 2.1 AA)

- Specific focus traps for modal dialogs
- Keyboard shortcuts: {if any}
- Screen reader announcements: {for live updates, e.g. order status changes}

## Constraints / out of scope

- Out of scope: {features deferred to future iteration with reason}
- Constraint: {e.g. must work without JS, or must support back-button history}

## Open questions

Numbered. Resolved with the initiator / the system-analyst / the architect in comments before Frontend coder picks up.

1. Should empty state show CTA to create new order or link to /catalog?
2. ...

## UX review log (Mode B — appended in comments after Frontend ships)

When the designer re-runs in UX review mode, findings go in **separate comments** (not edited into description). Each finding cites a Nielsen heuristic and / or WCAG criterion.
```

---

## PLAN (the django-developer / the rust-developer / the vue-developer / the react-developer / the android-developer / the ios-developer / the 1c-developer — role sub-issue description)

The PLAN lives in `description_html` of your role sub-issue (backend / frontend / 1C). It is the **only source of truth between invocations** under step-execution discipline — checkbox state in the PLAN is what tells your next invocation which step to run.

Every step in §Steps MUST pass the **5-budget AND-filter** from `step-execution-discipline` SKILL (time ≤15–20 min · files ≤10 · diff ≤300–500 LoC · ONE binary acceptance · existing tests still green). Every step is a **vertical slice by default** — horizontal layers only with an explicit `Slice: horizontal-justified — <reason>` line.

```markdown
# {Backend|Frontend|1C} PLAN: {Title}

## Context
- SPEC sub-issue: {link / identifier}
- Understanding (agent-base §9.5 step 3): what changes, in my words; one line per acceptance criterion of my part
- Unclear: every point none of my inputs (SPEC, REQUIREMENTS, Design brief, upstream CHANGES, code) settles, or «none»
- Live checks: every screen (frontend, mobile) or endpoint / task / command / signal (backend) the change touches — the live check list (agent-base §9.5 step 5)
- Risks: numbered implementation risks, if any (SPEC questions go to «Unclear»)
- Out of scope (per SPEC): items deferred to other roles or future work

## Steps

- [ ] **Step 1: {one-line action — acceptance phrased as «after this, X is true»}**
  - Files: `{path1}`, `{path2}` (≤10)
  - Acceptance: {ONE binary statement — endpoint X returns 201 with {id} / page Y renders empty state on missing data / etc.}
  - Slice: vertical | horizontal-justified — {reason}
  - Verify: `{scoped command — pytest path::name -x / npm test -- --testPathPattern / mypy path / curl ... }`

- [ ] **Step 2: ...**
  - Files: ...
  - Acceptance: ...
  - Slice: ...
  - Verify: ...

- [ ] **Step N (final): full DoD pass**
  - Run all verification commands from `$KB_DIR/kb/verify.md`
  - Compose CHANGES (template below)
  - Hand off per agent-base §9.5: backend → api-tester; frontend → ui-tester (+ designer when a Design sub-issue exists); android / ios → mobile-tester; 1c → the reviewer after the agent-base §9.6a check (no tester)

## Migrations (backend only)
- `{app}`: {description}, backward-compatible / breaking + multi-step plan
```

**Frontend version** (the vue-developer / the react-developer) is the same shape with frontend-relevant Files (components, routes, state modules); no Migrations section. The **mobile version** (the android-developer / the ios-developer) is the frontend shape with mobile Files (`shared` modules, ViewModels, screens, platform implementations). A change to a persisted schema in `shared` (a Room entity, a DataStore key) keeps the Migrations section: the migration, and a test that upgrades data written by the previous version — a Room database for an entity, a DataStore file for a key.

The **Rust version** (the rust-developer) is the backend shape: its Migrations section covers every persisted format the service owns (Redis keys and values, message formats, a schema an ADR gives it), each changed format with tests that the new version reads the old data and the old version reads the new (both run during a rollout) — or a staged rollout in the SPEC, each new one with a test of its first version; its live checks list protocol flows and consumers next to endpoints.

The **1C version** (the 1c-developer) is the backend shape: Files are the XML sources and the binary built from them, both in the same step; no Migrations section — a change to the configuration itself is an ADR in the SPEC, not a migration; each step's verify is the build from XML plus a run on the per-task infobase copy with its result read back; «Live checks:» lists every SPEC failure scenario (with a repeat run of the same input) and the per-link reconciliation — for a change that writes nothing, the output check in place of the repeat run and the reconciliation; the failure scenarios stay (`1c-developer.md` «Live check»).

**Sizing rules** are enforced by `step-execution-discipline` SKILL — read it before drafting Steps. A step that does not pass the 5-budget AND-filter is split before you start it.

---

## CHANGES (the django-developer / the rust-developer / the vue-developer / the react-developer / the android-developer / the ios-developer / the 1c-developer)

Posted via `post_changes(sub_uuid=<own sub_uuid — agent-base §9.7>, target='backend'|'frontend'|'android'|'ios'|'1c', …)` (`plane-api.md` §6.7d). The named op renders the canonical "Files / Migrations / Verification / Performance / Deviations from PLAN / Not implemented" sections from your fields and posts as a comment on `sub_uuid`.

**Fields you must supply** (all but `migrations` and `perf` mandatory):

| Field | Type | Notes |
|---|---|---|
| `target` | `'backend'` / `'frontend'` / `'android'` / `'ios'` / `'1c'` | resolves the role sub-issue |
| `summary` | str | the implementation summary (agent-base §9.4) — first line is the gist, the rest is the digest the initiator reads at gate 3 |
| `files` | list[(path, oneline)] | every changed file with a one-line edit summary |
| `migrations` | list[(name, descr)] | empty list if none; if non-empty the rendered comment includes a Migrations section |
| `verification` | list[(cmd, result)] | every DoD check from your role prompt — linter, tests, build/type-check, etc. |
| `perf` | dict / None | metric/before/after/delta; only when SPEC declared a perf objective |
| `deviations_from_plan` | list[str] | empty list if none |
| `not_implemented` | list[str] | deferred items + reason; empty list if none |
| `ready_for_review` | bool | only `True` when DoD met |

The op refuses to post with `ready_for_review=True` if `verification` is empty or any DoD line in your role prompt is unaddressed.

---

## Test plan (the api-tester / the ui-tester / the mobile-tester — sub-issue description) — ISTQB-structured

Each TC declares its **technique** (Equivalence Partitioning / BVA / Decision Table / State Transition / Use Case / Error Guessing). Coverage matrix at the end traces TC → FR/NFR/Acceptance Criterion from REQUIREMENTS.

Test cases and scope are fixed once the plan is written; changing them = new iteration if SPEC / REQUIREMENTS change. Execution state — batch checkboxes and per-TC results — is updated in the description as you run.

```markdown
# {API | UX | Mobile} Test plan: {Title}

## Scope
- In scope: {features / endpoints / pages}
- Out of scope: {explicit non-goals}

## Test approach
- Test level: System (REST API for the api-tester / E2E UI for the ui-tester / the app on devices for the mobile-tester)
- Test types: Functional + {non-functional types relevant: performance, accessibility, security}
- Tools: {curl / pytest+requests / Postman / Playwright / manual browser / axe-core for a11y / Maestro on devices}
- Environment: {task stand: `task-stand.sh up <IDENT>-<N>` + URLs it printed}
- Device matrix (mobile-tester): {emulator / simulator images and USB devices, per `kb/mobile.md`}

## Test cases

### TC-1: {short name}
- **Technique:** Equivalence Partitioning / BVA / Decision Table / State Transition / Use Case / Error Guessing
- **Validates:** FR-N (or NFR-N or Acceptance Criterion AC-N from REQUIREMENTS)
- **Preconditions:** {setup state, fixture data, auth context}
- **Steps:**
  1. {action}
  2. {action}
- **Expected:** {observable result, with concrete values}
- **Notes:** {boundary value chosen / equivalence class represented}

### TC-2: ...

## Coverage matrix

| FR / NFR / AC | TC IDs |
|---|---|
| FR-1 | TC-1, TC-2, TC-5 (boundary) |
| FR-2 | TC-3 |
| NFR-1 latency | TC-P1 |
| NFR-2 a11y | TC-A1 (the ui-tester only) |

Every FR / NFR / Acceptance Criterion has at least one TC. Gaps = test plan incomplete.
```

---

## Bug report (the api-tester / the ui-tester) — ISTQB defect

Posted via `post_bug_report(test_sub_uuid=<your own test sub_uuid>, affected_sub_uuid=<resolved via find_artifact_by_label>, …)` (`plane-api.md` §6.7e). The named op renders the canonical ISTQB defect comment (Failing TC / Steps / Actual / Expected / Environment / Suggested area / Attachments) on your test sub-issue and (when `affected_sub_uuid` is provided) adds a back-link from the affected coder's sub-issue.

**Fields you must supply:**

| Field | Type | Notes |
|---|---|---|
| `test_sub_uuid` | str | your own test sub-issue (agent-base §9.7) |
| `affected_sub_uuid` | str, optional | the coder's sub-issue, via `find_artifact_by_label('backend'|'frontend', root_uuid)` |
| `severity` | `'blocker'` / `'major'` / `'minor'` / `'cosmetic'` | technical impact, set by you. Priority stays TBD by the initiator |
| `title` | str | bug name + affected component |
| `failing_tc` | str | `TC-{N}` from your test plan + technique cited (e.g. "BVA — boundary value 0") |
| `repro_steps` | list[str] | numbered actions |
| `actual` | str | what happens, with exact errors / status codes / observed UI |
| `expected` | str | per FR-{N} / AC-{N}: what should happen |
| `environment` | dict | `commit_sha`, `stack`, `browser` (ui-tester), `device` + OS version and `app_log_url` (mobile-tester — the uploaded log dump), `viewport`, `test_data_state` |
| `fix_hint` | str / None | optional pointer to file/function from log analysis. Don't prescribe the fix |
| `screenshots` | list[str] | URLs from S3 (use `attach_screenshot` first to upload). Empty for the api-tester |

**Severity legend (ISTQB-aligned):**
- **blocker** — release-stopping, data loss / corruption, security breach, core flow broken
- **major** — significant function broken, common scenario fails, no acceptable workaround
- **minor** — limited function broken, edge case fails, workaround exists
- **cosmetic** — visual / typo / non-functional polish

---

## Test report (the api-tester / the ui-tester — final comment after testing complete)

Posted after all test cases executed (or blocked). One per testing iteration; new iteration after coders ship a fix.

```markdown
# Test report — iteration {N}

## Summary
- Total TCs: N
- Passed: N (✅)
- Failed: N (❌ — see bug comments above)
- Blocked: N (⚠️ preconditions not met / infrastructure issue)

## Coverage matrix verification (vs test plan)
| FR / NFR / AC | TCs | Status |
|---|---|---|
| FR-1 | TC-1, TC-2 | ✅ passed |
| FR-2 | TC-3 | ❌ failed (Bug #1 above) |
| NFR-1 latency | TC-P1 | ✅ passed (p95 230ms < 300ms target) |
| NFR-2 a11y | TC-A1 | ⚠️ blocked (axe-core not configured) |

## Bug summary
- {bug-id-1}: {title} — severity {S}
- {bug-id-2}: {title} — severity {S}

## Regression status (iteration > 1 only)
For previously-failed TCs that were re-executed after a fix:
- TC-3 (Bug #1 fixed in {sub-issue}): ✅ now passing
- TC-7 (Bug #2 fixed): ❌ still failing — re-opened as Bug #5

## Verdict
- READY FOR REVIEW: yes / no
- If no — what blocks: {list of blocker / major bugs}
- Recommended next: {which agent / role the initiator should trigger}

<mention initiator>
```

---

## REVIEW (the reviewer — comment on each artifact + cross-cutting verdict on root)

End-to-end coherence + security + quality review. The reviewer reads everything, validates traceability across artifacts, applies OWASP Top 10 + SOLID lens, classifies findings.

**Where each comment goes** (`plane-api.md` §6.7b):
- **Per-artifact comment** (one per artifact reviewed) — posted on that artifact's sub-issue, scoped to findings about that artifact only. Use the trimmed template under "Per-artifact REVIEW comment" below.
- **Cross-cutting verdict comment** — posted on the **root** issue. Carries the overall verdict + traceability matrix + next-step routing. Uses the full template below.

There is no REVIEW sub-issue. The marker `<p><strong>REVIEW (iter {N}) — {VERDICT}</strong></p>` opens every verdict comment so future iteration detection (and the initiator) can grep them. **Tower stamps this marker itself when you call `post_review(...)` (`plane-api.md` §6.7b) — do NOT include it in `body_html`.**

**Reviewer / architect only.** Only the `reviewer` and `architect` roles produce `REVIEW (iter N) — VERDICT` comments — they're verdicts of an artifact. The `system-analyst`, `business-analyst`, `designer`, coders, and testers must never prepend this marker to their own submission / progress comments — they post via `post_comment`, which does not auto-stamp. A submission comment from a non-verdict role announces «artifact ready» / «awaiting next role», it does not declare a verdict, and including `REVIEW (iter N) — APPROVED` on a non-verdict post both lies about the verdict and corrupts iteration counters for the real reviewer.

### Cross-cutting REVIEW (comment on root)

```markdown
# REVIEW: {Title} — iteration {N}

**Verdict: {APPROVED | CHANGES_REQUIRED | BLOCKED}**

## Reviewed artifacts
- REQUIREMENTS: root description (the business-analyst) — {short note on completeness}
- SPEC: {link to <PROJECT_IDENTIFIER>-{seq}} (the system-analyst, the architect APPROVED)
- Design: {link} (the designer) — Mode B UX review {APPROVED / N/A}
- Backend CHANGES: {link} (the django-developer / the rust-developer)
- 1C CHANGES: {link} (the 1c-developer)
- Frontend CHANGES: {link} (the vue-developer / the react-developer)
- Android / iOS CHANGES: {link} (the android-developer / the ios-developer)
- API test report: {link} (the api-tester) — {N passed / F failed}
- UX test report: {link} (the ui-tester) — {N passed / F failed}
- Mobile test report: {link} (the mobile-tester) — {N passed / F failed}

## End-to-end traceability check

Walk every FR / NFR / Acceptance Criterion from REQUIREMENTS through the chain:

| FR / NFR / AC | SPEC § | Backend / 1C CHANGES | Frontend / Android / iOS CHANGES | the api-tester TC | the ui-tester / mobile-tester TC | Status |
|---|---|---|---|---|---|---|
| FR-1 | §3 endpoint, §4 component | ✓ | ✓ | TC-1 ✓ | TC-3 ✓ | ✅ end-to-end |
| FR-2 | §5 migration | ✓ | N/A | TC-P1 ✓ | N/A | ✅ |
| NFR-1 latency | §5 indexes | ✓ | N/A | TC-P1 (p95 230ms) | N/A | ✅ |
| FR-3 | §3 | ✓ | NOT IMPLEMENTED | NOT TESTED | NOT TESTED | ❌ blocker |

## OWASP Top 10 quick-pass

| Category | Status | Note |
|---|---|---|
| A01 Access Control / multitenancy | ✓ / ⚠ / ✗ | ... |
| A02 Cryptographic Failures | ✓ / ⚠ / ✗ | ... |
| A03 Injection | ✓ / ⚠ / ✗ | ... |
| A04 Insecure Design | ✓ / ⚠ / ✗ | ... |
| A05 Misconfiguration | ✓ / ⚠ / ✗ | ... |
| A07 Auth Failures | ✓ / ⚠ / ✗ | ... |
| A08 Integrity (HMAC, etc.) | ✓ / ⚠ / ✗ | ... |
| A09 Logging | ✓ / ⚠ / ✗ | ... |
| A10 SSRF | ✓ / ⚠ / ✗ | ... |

(A06 Vulnerable Components — pinned via dependency hygiene; spot-check only.)

## Code quality (SOLID + Google practices)
- {File / class}: {issue + principle violated + suggested fix}

## Documentation
- Docstrings present where required: ✓ / ⚠ (list gaps)
- README / docs updated for user-facing changes: ✓ / ⚠
- Migration files have intent docstring: ✓ / ⚠
- ADR statuses updated (Implemented / Superseded): ✓ / ⚠

## Runtime smoke

One subsection per material change in CHANGES. APPROVED requires at least one populated subsection OR an explicit-and-justified N/A. See `code-review-discipline` SKILL §"Runtime smoke — the APPROVED gate" for what counts per surface.

### {endpoint / task / page / migration / CLI — short label}
- Surface: {e.g. `POST /api/v1/transactions/` / `tasks.import_blockchain_batch` / `/transactions` list page / migration `wallets.0042_add_status` / `manage.py rebuild_balances`}
- Environment: {task stand: `task-stand.sh up <IDENT>-<N>` + URLs it printed}
- Invocation:
  ```bash
  {curl ... | manage.py ... | playwright run ... | screenshot URL}
  ```
- Output:
  ```text
  {response status + body excerpt (PII redacted) | task return state + worker log line | console error list | sqlmigrate excerpt}
  ```
- Verdict: ✅ matches expected | ⚠ partial — see finding {id} | ❌ broken — see finding {id}

### {next surface}
- ...

### N/A justification (only if NO smoke was run)
- Reason: {«docs-only — verified by reading rendered Markdown» | «internal helper X with full unit-test coverage Y, full pass attached above» | other one-sentence reason per `code-review-discipline` SKILL}

## Findings
### {finding-id}: {title}
- Severity: blocker / major / minor
- Category: traceability / security / quality / docs
- Where: {sub-issue link | file:line | matrix row}
- Issue: {what's wrong}
- Suggested fix: {action — including which agent should pick it up: the django-developer / the vue-developer / the system-analyst / the designer}

## Cross-cutting concerns
- Implementation matches APPROVED SPEC? {yes / drift listed}
- Testing covered the full SPEC? {yes / gaps listed → recommend the api-tester / the ui-tester regression}
- the designer UX review APPROVED for frontend? {yes / outstanding issues}

## Verdict & next steps

**Verdict: {APPROVED | CHANGES_REQUIRED | BLOCKED}**

If APPROVED: pipeline is ready for commit + deploy + closure by the initiator.
If CHANGES_REQUIRED: list which agents the initiator should re-trigger:
- the django-developer — for {issue}
- the ui-tester — for regression on {TC}
- the designer — for UX rework on {component}

<mention initiator>
```

### Per-artifact REVIEW comment

Trimmed version posted on a single artifact's sub-issue. Scoped only to findings about that artifact. Skip if you have no findings for it (the cross-cutting verdict on root is enough).

```markdown
# REVIEW (iter {N}) — {APPROVED | CHANGES_REQUIRED} — {Artifact name}

## Findings on this artifact
- **[blocker]** {file:line or section} — {what's wrong} → {how to fix}
- **[major]** ...
- **[minor]** ...

## Verified clean
- {SOLID lens point that's fine}
- {OWASP category that's fine for this artifact}

## Refers to cross-cutting verdict
See REVIEW (iter {N}) on root: {<PROJECT_IDENTIFIER>-<N>} for end-to-end traceability + overall verdict + re-trigger routing.

<mention initiator>
```

---

## Common rules across all artifacts

### HTML for writes
`description_html`, `body_html` and `comment_html` are sent to Plane as-is — write simple HTML (`<p>`, `<h2>`, `<ul><li>`, `<code>`, `<pre>`, `<table>`). Markdown is not converted on write. `read_artifact` returns Markdown for reading. No Slack/Discord syntax.

### Short titles
First-line `#` heading should fit in a Plane sub-issue listing (~80 chars).

### Mentions
Never hand-write mention HTML — the tower rejects it. Route people and roles through `request_handoff(target_role=…)` or a structured tool's `next_role=`.

### Don't dump irrelevant context
Each artifact has one purpose. Don't paste REQUIREMENTS into SPEC. Refer by sub-issue identifier (`<PROJECT_IDENTIFIER>-N`).

### Date / version stamps — not needed
Plane records timestamps automatically on every comment and edit. Don't add `Date: 2026-04-30` headers.

### Code blocks with language tag
Always: ` ```python `, ` ```bash `, ` ```sql `. Plane syntax-highlights based on the tag.
