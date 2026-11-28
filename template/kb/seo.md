# SEO profile

> Fill in: the facts the SEO specialist (`agents/seo-specialist.md`) needs about
> this project's sites. The agent holds the method; this file holds the facts.
> Write `N/A` with a reason for a section that does not apply. Keep secrets out:
> name where a credential lives, never its value.

## Sites

| Site | Prod URL | Stage URL | Languages | Markets (countries) | Rendered by |
|---|---|---|---|---|---|
| <name> | https://… | https://… or «none yet» | ru, en | RU, US | <repo / service> |

## Engines per market

| Market | Search engines | AI answer engines |
|---|---|---|
| <RU> | Yandex, Google | Alice / YandexGPT, GigaChat, ChatGPT |

## Data sources

| Source | What | Refresh command | Quota | Credential lives in | Last refresh |
|---|---|---|---|---|---|
| Search Console | queries, pages, indexing | `<command>` | <limit/day> | <path or vault key> | <date> |

Raw data directory (read-only): `<path>`.

## Outputs

- Reports: `<dir>` — one dated file per session.
- Server access logs for bot checks: `<where, how to read them>`.

## Who implements

- Code and template fixes: `<pipeline / Plane project>`; issues filed by `<who>` on the owner's yes.
- Content: `<flow or team>`.

## Decisions

Standing decisions the agent must respect, one line each with a date: «URLs and meta stay unchanged during the migration to <stack> — 2026-11-28».

## History

One line per session: date — mode — report path — decision.
