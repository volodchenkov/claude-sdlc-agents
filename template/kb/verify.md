# Verification commands

> Fill in: the commands agents run to verify their work — lint, tests,
> build, migration checks, type checks. These are the source of truth
> for `Definition of Done` in every coder agent.
>
> Define them as **slash-commands** in `<your-repo>/.claude/commands/`
> for stable invocation across sessions. Document them here.

## Slash-commands

List every project-specific slash-command and what it does. Each
docstring should reference how the command is implemented (which `make`
target, npm script, or shell snippet it wraps).

| Command | Purpose | Wraps |
|---|---|---|
| `/check-style` | Full lint (formatter + linter + framework checks) | `make.sh lint` |
| `/check-importlinter` | Import contracts only (faster) | `pre-commit run import-linter --all-files` |
| `/run-tests <service>` | Pytest for one service | `make.sh test-<service>` |
| `/run-tests-all` | Full parallel matrix (mirrors pre-commit) | `make.sh test-parallel` |
| `/check-migrations` | Pending-migrations across all apps | `manage.py makemigrations --check --dry-run --settings <canonical>` |
| `/run-django-check` | Quick Django sanity | `manage.py check --fail-level WARNING` |
| `/run-build-<frontend>` | Frontend typecheck + build | `<project>/yarn build` or `nuxi typecheck && nuxi build` |
| `/run-mobile-shared-tests` | KMP shared tests — `shared` enables Android host tests in its `androidLibrary` block (off by default in the KMP Android library plugin), else on Linux this runs no test | `./gradlew :shared:allTests` |
| `/run-build-android` | Android build + ktlint + Android Lint | `./gradlew :androidApp:assembleDebug ktlintCheck lint` |
| `/run-build-ios` | iOS build + tests + swift-format (macOS host) | `xcodebuild -project iosApp/iosApp.xcodeproj -scheme iosApp -destination 'platform=iOS Simulator,name=<device>' build test && swift format lint --strict --recursive iosApp` |
| `/check-rust` | Rust format, clippy and the escape check of `kb/rust.md` «Gates» | `cargo fmt --check && cargo clippy --workspace --all-targets --all-features -- -D warnings && <escape-check script>` |
| `/run-tests-rust` | Rust unit + integration tests (containers — needs Docker) | `cargo test --workspace --all-features` |
| `/check-deps` | `deny.toml` bans (client crates only in `infra`) and advisories — `kb/rust.md` «Gates» | `cargo deny check` |
| `/run-build-1c` | Build every changed 1C binary from its XML on the per-task infobase copy — `kb/1c.md` «Build» | `<build script from kb/1c.md>` |
| `/reconcile-1c` | Per-link reconciliation over OData — `kb/1c.md` «Reconciliation» | `<script>` |
| `/run-maestro` | Maestro flows on a booted emulator / simulator | `maestro test .maestro/` |

(Adjust to your project's actual commands.)

## Definition-of-Done command sequence

After all PLAN steps complete, agents run these in order:

1. `/check-style` — must exit 0
2. `/check-migrations` — must exit 0 (any pending in any app blocks deploy)
3. `/run-tests-all` — must pass (= what `git commit` runs in pre-commit)
4. (frontend) `/run-build-<frontend>` — must succeed
5. (mobile) `/run-mobile-shared-tests`, then `/run-build-android` (Linux host) or `/run-build-ios` (macOS host) — must succeed. A worktree that touches only the mobile app runs `/check-style` (the repo's pre-commit) and this step; steps 2–3 apply when it touches backend code

6. (Rust) `/check-rust`, `/check-deps`, `/run-tests-rust` — must exit 0. A worktree that touches only Rust crates runs `/check-style` (the repo's pre-commit), step 2 when the repo has Django apps (a pending migration blocks the deploy whoever left it) and this step; step 3 applies when it touches Django code

7. (1C) `/run-build-1c`, the scenario pass on the binaries it built, then `/reconcile-1c` on the per-task copy — must exit 0; a link not matched passes only in a group the SPEC lists as an expected exception. A change that writes nothing (a report) skips `/reconcile-1c`: its output is compared with the SPEC instead. A worktree that touches only 1C sources runs `/check-style` (the repo's pre-commit), step 2 when the repo has Django apps, and this step

Report actual command output in CHANGES "Verification" section. Don't claim "passed" without seeing it.

## Task stand (testers)

Testers run on a stand of the task's own, built from its worktrees on the pipeline host (agent-base §9.6). The backend repo provides one command, `scripts/task-stand.sh`; its `CLAUDE.md` gives the absolute path of the main checkout's copy, which agents call from anywhere (the script finds the task's backend and frontend worktrees by name, else runs `<base>` in its own checkout and says so — agents treat a part their task changed running from `<base>` as a gap, agent-base §9.6):

```
<absolute path>/task-stand.sh up <IDENT>-<N>     # free slot and ports, every service from the task's worktrees, waits until healthy, seeds, prints URLs and test accounts
<absolute path>/task-stand.sh down <IDENT>-<N>   # removes the stand and its volumes (the session that merges the task)
```

One stand per task: `up` takes a per-task lock; on a running stand it keeps the data, applies the branch's pending migrations first, then rebuilds / restarts the services whose worktree changed since the last `up` and re-runs the idempotent seed (restores the seed accounts — present, active, with the credentials the seed sets — touches nothing else); a refresh, a reseed or `down` never touches the stand while another agent's run on it is in progress, and every wait (health, build) has a deadline that ends `up` non-zero with the step that failed (the script tracks runs; how is the script's design), same ports — so testers and the reviewer calling it at once or again test the current code on the same stand. Every container, volume and network name carries the task, so `down` removes only this stand. Any failed step exits non-zero with the reason. Test accounts are ensured by the seed command (`manage.py seed_e2e` or the stack's equivalent) on every `up`, so they always exist. They live only there and in the output of `up`; here list their roles and logins for people — never passwords or codes (no secrets in the KB) — and change this line in the same commit as the seed.

- Accounts: `<role> — <login>` (fill in; credentials come from the output of `up`)

## Viewports (coders' screen pass, ui-tester)

- `<fill in>` (left empty → the defaults of agent-base §9.5 step 5)

## Screenshot store

Smoke screenshots (coders, reviewer) and bug screenshots (testers) go here; the URL goes into CHANGES or `post_bug_report(screenshots=[…])` (`plane-api.md` §6.10). Never base64 in a comment.

- Store: `<bucket / object storage and prefix>` (fill in)
- Upload: `<command that uploads a PNG and prints its URL>` (fill in; credentials from the environment, never in this file)
- URL lifetime: `<permanent, or expiry of a presigned link>` (fill in)

## Activation prerequisites

Most commands need a virtualenv / nvm / poetry shell active. Document:

- venv path: `<your venv path>` (or `pdm shell` / `poetry shell` / etc.)
- Frontend: `corepack enable` / `nvm use` / etc.
- Slash-commands handle activation automatically (each prepends `. <venv>/bin/activate`).

## Anti-patterns

- Filtered test runs (`pytest -k <name>`) for final verification — hides regressions in unrelated tests
- Lint-only verification — misses build / type / template errors
- Skipping `/check-migrations` because "my task didn't add a migration" — pending migrations from any app block deploy
