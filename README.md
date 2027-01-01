# sdlc-agents

[![version](https://img.shields.io/badge/version-0.8.1-blue)](.claude-plugin/plugin.json)
[![runtimes](https://img.shields.io/badge/runtimes-Claude%20Code%20%7C%20Codex%20%7C%20Antigravity-black)](#runtimes--run-across-claude-codex-and-antigravity)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

> **Multi-runtime Agentic SDLC pack** — 16 engineering pipeline roles + 4 meta-agents + 13 methodology skills grounded in **BABOK, C4, DDD, ISTQB, OWASP, and WCAG**.
>
> No vendor lock-in: run the same SDLC pipeline across **Claude Code**, **OpenAI Codex**, and **Antigravity (`agy`)**, with competing models reviewing each other's code. Works standalone in 2 minutes or as a full autonomous pipeline with [Plane Conductor](https://github.com/volodchenkov/plane-conductor) and self-hosted [Plane](https://plane.so).

---

## Why this exists

Most AI coding setups break down past toy tasks for the same three reasons:
1. **No engineering discipline** — agents jump straight to code without requirements, specs, architecture review, or live verification.
2. **Single-model tunnel vision** — the same model that wrote a subtle bug rationalizes it away during self-review.
3. **Vendor lock-in** — prompts, workflows, and tool harnesses are hardwired to one CLI and one subscription.

**`sdlc-agents` + [Plane Conductor](https://github.com/volodchenkov/plane-conductor)** solves this as a complete open-source stack:
- **Open-source tracker ([Plane](https://plane.so))** — self-hosted, free, clean sub-issue model for structured artifacts (`REQUIREMENTS`, `SPEC`, `DESIGN`, `PLAN`, `TESTS`, `REVIEW`) instead of corporate Jira bloat.
- **Orchestrator ([Plane Conductor](https://github.com/volodchenkov/plane-conductor))** — listens to `@mention` webhooks, manages worktrees, deduplicates races, and spawns the right role on the right runtime.
- **Methodology & roles (this repo)** — strict phase gates, 3 human decision points, cross-model diff review (`Claude ↔ Codex ↔ Gemini`), and zero project-specific rules inside prompts.
- **Project truth in your own repo (`AGENTS.md` + `kb/`)** — following the [agents.md](https://agents.md/) convention, populated from `template/`.

---

## How the pipeline works

```mermaid
flowchart LR
    H1["Human<br/>@ba new feature"] --> BA["Business Analyst<br/>(BABOK v3)"]
    BA --> G1{{"Gate 1<br/>Requirements OK"}}
    G1 --> SA["System Analyst<br/>(C4 / DDD / ADR)"]
    SA --> AR["Architect<br/>(8-area review)"]
    AR --> DS["Designer<br/>(WCAG / HIG)"]
    DS --> G2{{"Gate 2<br/>SPEC_APPROVED"}}
    G2 --> C["Coders in worktrees<br/>(Claude / Codex / AGY)"]
    C --> XR["Cross-model review<br/>(competing CLI)"]
    XR --> T["API / UI / Mobile Testers<br/>(live task stand)"]
    T --> R["Final Reviewer<br/>(OWASP + live smoke)"]
    R --> G3{{"Gate 3<br/>Accept & Merge MR"}}
```

You stay in control at **three explicit human gates** (requirements lock, `SPEC_APPROVED`, final acceptance) while specialized agents run the middle autonomously — one runtime can implement while a competing runtime reviews the diff.

---

## Battle-tested design decisions

Every rule in this pack comes from running multi-agent SDLC in production across Django, Vue, React, Rust, Android/iOS, and DevOps repositories:

- **Cross-model review beats self-review.** A Claude coder's final pass is reviewed by `codex-review` (behaviour bugs + project conventions); a Codex coder's diff is reviewed by `claude-review`; an Antigravity coder uses `codex-review` with `claude-review` fallback. Findings are treated as **input, not a blind to-do list** — fix what breaks the task or rules, answer the rest with evidence.
- **Live smoke is mandatory before `APPROVED`.** Paper-only code reviews repeatedly passed broken runtime code (`default_storage` crashes, swallowed exceptions, broken screens). Coders and reviewers must exercise changed endpoints and inspect rendered screenshots on an isolated task stand before handing off.
- **One session per task, not forced restarts.** Measuring 226 production coder runs showed that artificial session-budget restarts wasted a median of 341k input-token equivalents (~84% of a session's cost) just re-reading context. Sessions now run to completion with checkpoints and re-entry recovery.
- **Project knowledge stays out of prompts.** Stack versions, multi-tenancy rules, migration commands, and verify scripts live in your repo's `AGENTS.md` + `kb/`. Swap stacks without touching a single agent prompt.
- **Built-in cost & session telemetry.** `tools/pipeline_cost.py` and `tools/session_stats.py` measure token spend, cache efficiency, self-handoffs, and review loops per role, project, and issue.

---

## Quick start

### Option A — Try in 2 minutes (standalone, no Plane required)

All **4 meta-agents** (`project-manager`, `zuse`, `alan`, `paige`) already work directly in their own workflows (`alan` in `articles/`/`posts/`/`research/`, `paige` per `kb/seo.md`), and all **16 SDLC pipeline roles** now also work standalone with zero tracker setup via [`runtimes/standalone.md`](runtimes/standalone.md). When `mcp__plane-tower__*` is absent, pipeline roles store artifacts in local gitignored `.sdlc/<slug>/` files (`REQUIREMENTS.md`, `SPEC.md`, `ARCH_REVIEW.md`, `PLAN-*.md`, `CHANGES-*.md`, `TESTS-*.md`, `REVIEW.md`) and pause at all 3 human gates directly in chat.

Run a single pipeline role directly, or let **`project-manager` (Tron)** orchestrate the 16-role pipeline locally — and when you outgrow manual tabs, drop in Plane Conductor (Option B) with the exact same roles and KB.

#### Claude Code
```bash
claude plugin marketplace add volodchenkov/sdlc-agents
claude plugin install sdlc-agents@sdlc-agents-marketplace

# Let project-manager (Tron) orchestrate the pipeline locally (no Plane needed)
claude --agent project-manager

# Or invoke any pipeline role / meta-agent directly
claude --agent business-analyst
claude --agent architect
claude --agent django-developer
claude --agent zuse     # prompt & skill architect
```

#### Antigravity (`agy`)
Build and install the native Antigravity plugin bundle (converts all 20 agents to Antigravity frontmatter, bundles all 13 skills, and appends `runtimes/agy.md` automatically):
```bash
git clone https://github.com/volodchenkov/sdlc-agents.git ~/Projects/sdlc-agents
python3 ~/Projects/sdlc-agents/tools/build_agy_plugin.py --install

# Verify all 20 agents are registered and invoke any role directly
agy agents
agy --agent project-manager
agy --agent business-analyst
```
*(Why a builder script? Raw `agy plugin install` imports the 13 skills but skips `agents/*.md` because Claude Code frontmatter uses comma-separated `tools:` strings and `sonnet`/`opus` model tiers. `build_agy_plugin.py` converts them cleanly with zero third-party dependencies.)*

#### OpenAI Codex
Register the reusable methodology skills in `~/.codex/skills/` so Codex discovers `AGENTS.md` and `skills/*/SKILL.md` natively:
```bash
git clone https://github.com/volodchenkov/sdlc-agents.git ~/Projects/sdlc-agents
mkdir -p ~/.codex/skills
ln -s ~/Projects/sdlc-agents/skills/* ~/.codex/skills/
```
*(In Option B, Plane Conductor appends `runtimes/codex.md` together with the role's `Skills:` path block; to run a pipeline role standalone in `codex exec`, include `runtimes/standalone.md`, `runtimes/codex.md`, and a `Skills:` block listing `agent-base` (with its `pipeline.md`, for a coder also `coder.md`), `artifact-templates`, and that role's `skills_extra` paths.)*

#### Add project KB to your repo (optional for first trial; recommended for real projects)
```bash
cp ~/Projects/sdlc-agents/template/AGENTS.md  /your/project/
cp -r ~/Projects/sdlc-agents/template/kb      /your/project/
```
Fill in `# Fill in:` blocks in `AGENTS.md` and `kb/*.md`, then commit.

---

### Option B — Full autonomous pipeline (with Plane Conductor)

[Plane Conductor](https://github.com/volodchenkov/plane-conductor) receives Plane `@<nickname>` webhooks, resolves the role and runtime, injects `$KB_DIR` and `Skills:`, and spawns the agent subprocess.

1. Install the plugin (Option A above) and copy `template/` into your target project repo.
2. *(Optional)* Paste `template/PROJECT_DESCRIPTION.md` into your Plane project's **Settings → Description** for operational context (repo URLs, staging, pipeline notes).
3. Wire up your Plane Conductor workspace YAML (`conductor.d/<slug>.yaml`):

```yaml
prompts_dir: ~/.claude/plugins/.../sdlc-agents/agents   # or your project's .claude/agents
kb_dir:      /your/project                              # AGENTS.md + kb/ live here

agents:
  - { nickname: castor,  prompt_role: business-analyst }
  - { nickname: sark,    prompt_role: system-analyst }
  - { nickname: flynn,   prompt_role: architect }
  - { nickname: quorra,  prompt_role: designer }
  - { nickname: rinzler, prompt_role: django-developer }
  - { nickname: ram,     prompt_role: vue-developer }
  - { nickname: beck,    prompt_role: react-developer, runtime: codex }
  - { nickname: yori,    prompt_role: api-tester }
  - { nickname: gem,     prompt_role: ui-tester }
  - { nickname: zed,     prompt_role: android-developer }
  - { nickname: mara,    prompt_role: ios-developer }
  - { nickname: link,    prompt_role: mobile-tester }
  - { nickname: dyson,   prompt_role: rust-developer }
  - { nickname: tesler,  prompt_role: 1c-developer }
  - { nickname: dumont,  prompt_role: reviewer }
```

*(Nicknames live in your Plane workspace and `conductor.yaml`; the prompts themselves are nickname-agnostic.)*

#### Optional: dev-tooling bootstrap

`setup.sh` at the repo root is a one-shot helper for new machines: it checks for `gh` / `glab` / `kubectl` / `helm` / `jq` / `helm-diff`, verifies `plane-tower` MCP registration, and (with consent) merges the read-only Bash allowlist from `docs/settings-allowlist.json` into `~/.claude/settings.json`.

---

## What's inside

### `agents/` — 20 generic agent definitions

#### SDLC pipeline (16) — triggered by Plane `@`-mentions via Plane Conductor, or run standalone via `.sdlc/<slug>/`

| File (`--agent <name>`) | Role | Methodology |
|---|---|---|
| `business-analyst.md` | Business Analyst | BABOK v3 (4 requirement types, MoSCoW, INVEST, 5 Whys) |
| `system-analyst.md` | System Analyst | C4 + DDD bounded contexts + REST + IEEE 29148 + ADR |
| `architect.md` | Architect | SOLID + DDD + ADR governance + 8-area review checklist |
| `designer.md` | UX/UI Designer | WCAG 2.1 AA + Nielsen heuristics + Material 3 / Apple HIG |
| `django-developer.md` | Django backend developer | project-conventions-driven |
| `vue-developer.md` | Vue developer (Vue 2 / Vue 3) | project-conventions-driven |
| `react-developer.md` | React / Next.js developer | project-conventions-driven |
| `android-developer.md` | Kotlin Multiplatform + Android (Compose) developer | house mobile stack (`template/kb/mobile.md`) |
| `ios-developer.md` | iOS (SwiftUI) developer (runs on macOS host) | house mobile stack (`template/kb/mobile.md`) |
| `rust-developer.md` | Rust services developer (gateways, cores, protocol workers) | house Rust stack and gates (`template/kb/rust.md`) |
| `1c-developer.md` | 1C:Enterprise 8.3 developer (external processors, reports, extensions) | sources as XML in git, per-task infobase copy, per-link reconciliation (`template/kb/1c.md`); in Plane mode needs Plane Conductor with the `1c` role key and `artifact:1c` / `role:1c-developer` in the workspace's `labels` |
| `mobile-tester.md` | Mobile tester — emulator, simulator, USB devices | ISTQB + Maestro + Material 3 / Apple HIG |
| `api-tester.md` | API Tester | ISTQB Foundation (EP, BVA, decision tables, state transition, use-case) |
| `ui-tester.md` | UX/E2E Tester | ISTQB + WCAG 2.1 AA |
| `reviewer.md` | Final Reviewer | OWASP Top 10 + SOLID + Google review checklist + live smoke |
| `devops-engineer.md` | DevOps / infrastructure engineer | IaC (OpenTofu, Argo CD, Crossplane); never applies to prod — plan in CI, human applies |

#### Meta-agents (4) — invoked directly by the user

| File | `name:` (alias) | What it does |
|---|---|---|
| `project-manager.md` | `project-manager` *(persona: Tron)* | Personal tech lead / PM. Triages work into S-size FIX / Plane or standalone pipeline / Engineering route. Reads GitHub, GitLab, kubectl, helm freely; state changes require approval. |
| `prompt-architect.md` | `zuse` | Designs and audits agent prompts, skills, and KB docs. Plan-then-edit; runs a 9-block audit before changing any prompt. |
| `content-writer.md` | `alan` | Researches demand and drafts articles / LinkedIn posts from verified facts: brief first, sourced fact sheet, humanizer pass, `[YOU]` voice slots. Companion plugins: [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills), [blader/humanizer](https://github.com/blader/humanizer). |
| `seo-specialist.md` | `paige` | Technical SEO & AI-search readiness audit, semantic core, migration parity, page briefs. Reads `kb/seo.md`; files fixes as issues. Companion plugin: [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo). |

Meta-agents declare explicit MCP tool allowlists (except `tron`, which inherits all configured servers). Uninstalled MCP servers are safely ignored:

| Server name | Upstream | Granted to |
|---|---|---|
| `tavily` | [tavily-ai/tavily-mcp](https://github.com/tavily-ai/tavily-mcp) | zuse, alan, paige |
| `perplexity` | [perplexityai/modelcontextprotocol](https://github.com/perplexityai/modelcontextprotocol) | zuse, alan, paige |
| `exa` | [exa-labs/exa-mcp-server](https://github.com/exa-labs/exa-mcp-server) | zuse, alan, paige |
| `brave-search` | [brave/brave-search-mcp-server](https://github.com/brave/brave-search-mcp-server) | zuse, alan, paige |
| `firecrawl` | [firecrawl/firecrawl-mcp-server](https://github.com/firecrawl/firecrawl-mcp-server) | zuse, alan, paige |
| `playwright` | [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | zuse, paige |
| `chrome-devtools` | [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) | zuse, paige |
| `google-analytics` | [googleanalytics/google-analytics-mcp](https://github.com/googleanalytics/google-analytics-mcp) | alan, paige |
| `search-console` | [saurabhsharma2u/search-console-mcp](https://github.com/saurabhsharma2u/search-console-mcp) | alan, paige |

---

### `skills/` — 13 reusable methodology & protocol skills

| Skill | Used by | Encodes |
|---|---|---|
| `babok-elicitation` | business-analyst | BABOK v3 elicitation + analysis knowledge areas |
| `system-design-techniques` | system-analyst | C4, DDD bounded contexts, REST conventions, ADR pattern |
| `architecture-review-framework` | architect | 8-area review checklist, SOLID + DDD lenses, ADR governance |
| `ux-design-discipline` | designer | WCAG 2.1 AA, Nielsen heuristics, platform conventions |
| `documentation-discipline` | coders | docstrings, OpenAPI docs, README updates, ADR status, migration notes |
| `istqb-test-design` | api-tester, ui-tester | EP / BVA / decision tables / state transition / use case |
| `code-review-discipline` | reviewer | OWASP Top 10, SOLID, Google review checklist, cross-trace, live smoke |
| `artifact-templates` | every agent | canonical Markdown templates for every artifact type |
| `seo-operations` | seo-specialist | SEO report format, API quota discipline, AI-search readiness, migration parity |
| `agent-base` | every agent | session start, project context, common STOPs; `pipeline.md` for pipeline roles — gates, review rounds; `coder.md` for coders — worktree flow |
| `step-execution-discipline` | coders, testers | sizing PLAN steps, checkbox state in the PLAN sub-issue |
| `iac-discipline` | devops-engineer | OpenTofu / Argo CD / Crossplane stack, blast-radius classes, `tofu plan` review |
| `plane-operations` | every agent | Plane MCP protocol (pickup, sub-issue, comments, mentions, re-entry) |

---

### `runtimes/` — run across Claude, Codex, and Antigravity

One core set of prompts and skills, plus thin runtime overlays appended by Plane Conductor when a role runs outside Claude Code:

- [`runtimes/codex.md`](runtimes/codex.md) (`Runtime: codex` / `codex exec`): skills read by path from the `Skills:` block, explicit `CLAUDE.md` reads, no slash-commands or subagents, second-model diff review via `claude-review` (with `code-review-discipline` fallback).
- [`runtimes/agy.md`](runtimes/agy.md) (`Runtime: agy` / `agy -p`): skills read in full via `read_file` (handling Antigravity's 24 KB auto-load / 46 KB read limits), tool-name mapping, explicit `CLAUDE.md` reads, native `invoke_subagent`, second-model diff review via `codex-review` with `claude-review` fallback.
- [`runtimes/standalone.md`](runtimes/standalone.md) (no-Plane mode, composable with any runtime): replaces Plane issues/comments with local gitignored `.sdlc/<slug>/*.md` artifacts and chat gates so all 20 agents work standalone or via `tron` without setting up a tracker first.

---

### `template/` — project KB template

```text
template/
├── AGENTS.md                  # entry point: index, routing table, project rules at a glance
├── PROJECT_DESCRIPTION.md     # draft of the Plane project description (operational layer)
└── kb/
    ├── stack.md               # languages, frameworks, libs, versions
    ├── conventions.md         # lint, types, naming, TDD policy
    ├── architecture.md        # services / bounded contexts / import contracts
    ├── verify.md              # commands for lint, tests, builds, viewports
    ├── multitenancy.md        # tenant isolation rules (or "N/A")
    ├── migrate.md             # DB migration discipline
    ├── frontends.md           # per-frontend stacks, build commands
    ├── mobile.md              # mobile stack, hosts, device matrix (if any)
    ├── rust.md                # Rust stack, infra crate, gates (if any)
    ├── 1c.md                  # 1C configuration, build, infobase copy, OData
    ├── document.md            # docstring style, doc-generation tool
    ├── seo.md                 # SEO profile (read by seo-specialist)
    ├── journal/               # operational troubleshooting journal
    └── domain/                # ad-hoc domain knowledge files
```

---

### `tools/` — telemetry & validation

- `tools/build_agy_plugin.py` — builds and installs a native Antigravity (`agy`) plugin bundle (all 20 agents + 13 skills + `runtimes/agy.md`).
- `tools/pipeline_cost.py` — per-role, per-project, and per-issue token usage (cache write/read, input/output, self-handoffs, cross-review runs) from pipeline transcripts.
- `tools/session_stats.py` — session duration and context growth statistics.
- `tools/check_frontmatter.py` & `tools/check_version_bump.sh` — pre-commit / pre-push quality gates.

---

## Adapting to your own stack

- **Different roles?** Add or edit files in `agents/` and update your `conductor.yaml` roster.
- **Different methodologies?** Swap skill bodies in `skills/` while keeping the skill slug.
- **Different stack?** Fill in `kb/stack.md`, `kb/conventions.md`, `kb/frontends.md`, `kb/migrate.md`. Coder prompts are stack-conventions-driven.
- **No multi-tenancy or monolith?** Set `kb/multitenancy.md` / `kb/architecture.md` to `"N/A"` — agents skip those checks automatically.
- **Optional Django companion skills:** `django-developer` can automatically leverage `django-models`, `celery-patterns`, `pytest-django-patterns`, and `systematic-debugging` (recommended source: [kjnez/claude-code-django](https://github.com/kjnez/claude-code-django), MIT) when installed, and falls back to first principles + `$KB_DIR/kb/` without them.

---

## Status

`v0.8.2` — 20 agents (16 SDLC pipeline + 4 meta), 13 methodology skills, 3 runtimes (Claude Code, Codex, Antigravity) + standalone no-Plane mode, KB & Plane templates, and cost/session telemetry tools. Used daily in production across multiple multi-service repositories.

PRs and issues welcome — especially new runtime overlays, tracker adapters, or methodology skills.

---

## License

[MIT](LICENSE) © 2026 Dmitry Volodchenkov
