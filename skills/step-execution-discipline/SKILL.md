---
name: step-execution-discipline
description: Use this skill when a coder (django-developer / vue-developer / react-developer / android-developer / ios-developer / rust-developer / 1c-developer), the devops-engineer or a tester (api-tester / ui-tester / mobile-tester) drafts a multi-step PLAN. Encodes how to size steps with the 5-budget AND-filter and the vertical-slice rule. Executing the PLAN is `agent-base` §9.5 step 3a.
---

# Step-Execution Discipline

Multi-step PLANs are how the team avoids 14-step single-run burnouts: tokens burn, sessions hang on step 4, no visible progress, no resume point. This skill encodes the contract.

This skill covers sizing: how to decompose a SPEC into the right number of steps with the right edges. Executing the PLAN — the steps in order in one session, a checkpoint, the final pass — is `agent-base` §9.5 step 3a; the checkbox state in the PLAN sub-issue description is the resume point.


---

## Sizing

You author the PLAN. The SA produces SPEC with acceptance criteria; only you know what's hard. Don't ask SA to pre-size — they don't know the codebase shape you're about to touch.

### 5-budget AND-filter (every step must pass ALL five)

| Budget | Limit | Why |
|---|---|---|
| **Time** | ≤15–20 min wall-clock work | Beyond this, hang risk + context bloat + retry chains land in the wrong place |
| **Files** | ≤10 touched | More = mixing concerns; next-step diff becomes unreadable |
| **Diff** | ≤300–500 net LoC | More = reviewer (human or agent) can't track between-step delta |
| **Acceptance** | exactly ONE binary statement | «After this step, endpoint X returns 201 with {id}». NOT «feature works», NOT «tests pass» — that's not a step, that's a goal |
| **Verifiability** | compiles + existing tests still green | Next step starts on a working tree, not on a half-broken one |

A draft step violating any budget → split further. Recursion until clean. The filter is AND, not OR.

### Vertical slices by default

Each step is a **thin vertical pass through all layers** (model + migration + view + minimal smoke), not a horizontal layer (all models, then all APIs, then all UI).

❌ Horizontal (wrong):
```
1. All models
2. All migrations
3. All endpoints
4. All serializers
5. All UI
```
After step 1 nothing works. Until step 5 nothing works. No demoable point.

✅ Vertical (right):
```
1. POST /transactions creates record (model + migration + view + 1 smoke)
2. GET /transactions returns list (filter on tenant)
3. UI: transactions list page
4. UI: create-transaction form
```
Each step ships something demoable. Pipeline can pause at any step with the product in a working state.

**Horizontal only with explicit justification** in PLAN: «not demoable, but justified because <reason>» — e.g. a shared helper that two later vertical slices both consume. If you can't articulate why, it's wrong.

### Anti-patterns to refuse

| Anti-pattern | Why it's wrong |
|---|---|
| «Step: implement feature X» | That's the whole task, not a step |
| «Step: make tests pass» | That's an acceptance criterion, not a step |
| «Step: rename variable on line 42» | Cold-start overhead > the work itself |
| «Step: refactor module Y» | Not verifiable mid-way; either nothing works during or after |
| «Step: cleanup» | Vague. Either it has a concrete edit list (then write it) or it isn't a step |

---

## When to draft a multi-step PLAN at all

Not every task needs step-execution. The trigger is the **existence of multi-step work**, not its size.

- Single-file typo / lint fix / dep bump → a one-step PLAN (agent-base §9.5 requires the PLAN before code), then CHANGES. Exception: `pipeline:doc-only` runs need no PLAN (`plane-api.md` §6.13b).
- Anything that touches >1 file with >1 acceptance criterion → PLAN, even if it's only 2-3 steps. Visibility + resume-on-fail beats overhead.

If unsure: draft the PLAN. Worst case the PLAN has 2 steps — cheap. Best case you caught that «trivial» work was actually 6 steps in disguise.

---

## Cross-references

- `artifact-templates` skill — PLAN template (includes Files / Acceptance / Slice per step)
- `plane-operations` skill — `request_handoff`, `update_sub_issue_description`, re-entry detection
- `documentation-discipline` — final-pass DoD includes doc updates
- `code-review-discipline` — what reviewer checks when you hand off final CHANGES
