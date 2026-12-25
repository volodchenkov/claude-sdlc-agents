# Rust services

> Fill in: the Inventory, the `infra` operations table and the Commands for
> this project. Read by rust-developer, system-analyst, architect, api-tester
> and reviewer.
>
> House default stack for Rust services (gateways, cores, protocol workers)
> next to Redis, RabbitMQ, ClickHouse and PostgreSQL. Copy into a project's
> `kb/` and fill in the **Inventory**; the crates below are locked — a
> deviation needs an ADR in the SPEC that names the reason. Rows marked
> **open** are not chosen yet: the first SPEC that needs one decides it by an
> ADR after a run on the bench.
>
> Versions: the latest stable on 2026-12-22, checked against crates.io.
> Re-check them at project bootstrap; never pin a version from memory.

## Inventory

> Fill in: one row per Rust service in this repo.

| Service | Crate path | Talks to | Purpose |
|---|---|---|---|
| `<name>` | `crates/<dir>` | Redis, RabbitMQ | <one-line purpose> |

## Architecture (locked)

- One cargo workspace per repo; services are binary crates, shared code is library crates.
- **`crates/infra` is the only path to Redis, RabbitMQ, ClickHouse and PostgreSQL.** It exposes the project's operations (the table below), not the clients, and re-exports no client type: a service calls `infra::publish_confirmed(..)`, never `lapin` or `redis`. Only `infra` may depend on a client crate — the gates below make any other dependency a red build.
- **What `infra` guarantees, each with an integration test in `crates/infra/tests/`:**
  - publish is `mandatory` and returns only after the broker's publisher confirm; a `basic.return` (no queue bound — RabbitMQ confirms an unroutable message too), a nack or a timeout is an error to the caller;
  - every message carries an id the publisher creates once per logical message and keeps across its retries and restarts (stored with the outgoing message, never regenerated on retry);
  - a consumer acks only after its handler returned `Ok`; every delivery whose id this consumer has already applied — a redelivery or a publisher's retry after a lost confirm — is acked without running the handler again (the applied-id record is keyed by the logical consumer — the subscription, shared by all its replicas — and the id, so each subscription applies a message once whichever replica gets it); claiming the id and applying the effect is one atomic conditional step, so two concurrent deliveries cannot both apply it;
  - a multi-key Redis update is one Lua script whose keys share one hash tag on a stable identifier (`{<account-id>}`, never a value that can change, such as a current owner), so it runs on one cluster slot; a script checks every precondition before its first write (Redis does not roll a failed script back); an update across hash tags is not one script — its design is an ADR in the SPEC;
  - ClickHouse writes go through a batcher that flushes on size or on its window, whichever comes first (both are settings) — a window flush may carry a single row; nothing writes past the batcher; a consumer acks a message only after the flush holding its row succeeded;
  - every call has a timeout; no call blocks the async runtime.
- A store whose schema another service owns (PostgreSQL behind Django, as a rule) is neither read nor written from Rust without an ADR in the SPEC.
- No state that must survive a restart lives in process memory — it lives in Redis, the queue or the database.

## `infra` operations

> Fill in: one row per operation; each has its integration test.

| Operation | Store | Guarantee | Test |
|---|---|---|---|
| `<publish_confirmed>` | RabbitMQ | returns after confirm | `crates/infra/tests/<file>.rs` |

## Crates

| Purpose | Crate | Version | Status |
|---|---|---|---|
| Async runtime | `tokio` | 1.55 | locked |
| HTTP server | `axum` | 0.8 | locked (`actix-web` is the alternative an ADR may pick) |
| Redis | `redis` (redis-rs), features `tokio-comp`, `cluster-async` | 1.8 | locked; Lua over an async cluster connection — confirm on the bench before the first script |
| RabbitMQ queues (AMQP 0.9.1) | `lapin` | 4.13 | locked |
| RabbitMQ streams | `rabbitmq-stream-client` | 0.11 | **open** — official client, 0.x, small user base: bench it, or feed ClickHouse from a queue via `lapin` |
| ClickHouse | `clickhouse` (official client) | 0.15 | locked |
| PostgreSQL (when an ADR allows Rust to read it) | `sqlx` | 0.9 | locked |
| SMPP | `rusmpp` 0.4 or `smpp34` 1.5 | — | **open** — both have a few thousand downloads: bench window, reconnect, long messages and encodings; failing both → own SMPP 3.4 implementation in `infra` |
| Logs and traces | `tracing` + `opentelemetry` | 0.1 / 0.33 | locked |
| Metrics | `metrics-exporter-prometheus` | 0.19 | locked |
| Integration tests | `testcontainers` + `testcontainers-modules` | 0.29 / 0.16 | locked |
| Errors | `thiserror` in library crates | 2.0 | locked |
| Serialization — JSON bodies, config, ClickHouse rows | `serde` (feature `derive`) + `serde_json` | 1.0 / 1.0 | locked |

`fred` (Redis) is not used: no release since 2025-02-27.

## Gates

Each rule of `rust-developer` is held by one of these. The gate files — `deny.toml`, `clippy.toml`, `[workspace.lints]`, `[workspace.dependencies]` — change only by an ADR in the SPEC; a project without these gates is not ready for the role.

| Rule | Gate |
|---|---|
| Stores only through `infra` | `deny.toml` `[bans] deny` lists each client crate (`redis`, `lapin`, `rabbitmq-stream-client`, `clickhouse`, `sqlx`) with `wrappers = ["infra"]`: only `infra` may depend on it directly, any other path to it is denied |
| Only the crates above | every member declares each dependency as `{ workspace = true }`; `[workspace.dependencies]` holds exactly the crates of this file plus the workspace's own crates (`infra`, shared libraries) as path dependencies (cargo-deny `allow` would not do: it applies to the whole graph, transitive crates included) |
| No `unwrap` / `expect` / `panic!` outside tests | `[workspace.lints.clippy]` `unwrap_used`, `expect_used`, `panic` = `deny`; every member sets `[lints] workspace = true` (members do not inherit without it); tests through `clippy.toml` `allow-unwrap-in-tests` / `allow-expect-in-tests` / `allow-panic-in-tests` = `true` |
| No local escape | the escape check in `/check-rust` fails on: a member without `[lints] workspace = true`, a dependency not `{ workspace = true }`, an `allow(` / `expect(` of the lints above in non-test code, a `clippy.toml` or `.clippy.toml` outside the workspace root |
| Guarantees of `infra` | integration tests against real Redis / RabbitMQ in containers, in the full suite and in CI |
| Advisories, format | `deny.toml` `[advisories]`; `cargo fmt --check`; clippy runs with `--all-targets --all-features`, the features the tests build |

## Bench

> Fill in: the simulator(s) the live check uses (an SMSC simulator, a provider stub), how to start them, where their logs are.

## Commands

The commands (`/check-rust`, `/check-deps`, `/run-tests-rust`) live in
`kb/verify.md` — the single source. Fill them in there at bootstrap.

## Sources (checked 2026-12-22)

- crates.io registry API — version, last release, downloads for every crate above.
- Clippy configuration — lookup order of `clippy.toml`, module-level `allow`: https://doc.rust-lang.org/clippy/configuration.html
- Clippy `allow-*-in-tests` options: https://doc.rust-lang.org/clippy/lint_configuration.html
- cargo-deny `[bans]` — `deny` with `wrappers`, `allow` over the whole graph: https://embarkstudios.github.io/cargo-deny/checks/bans/cfg.html
- Cargo workspace lints — members opt in with `[lints] workspace = true`: https://doc.rust-lang.org/cargo/reference/workspaces.html
- RabbitMQ publisher confirms (unroutable messages are confirmed; `mandatory` → `basic.return` before `basic.ack`), consumer acks: https://www.rabbitmq.com/docs/4.3/confirms
- redis-rs features: https://docs.rs/redis/1.8.5/redis/
- testcontainers: https://docs.rs/crate/testcontainers/0.29.2
