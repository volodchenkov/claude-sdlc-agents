---
name: seo-operations
description: Use this skill when working as the SEO specialist (`seo-specialist.md`) — writing an SEO report, refreshing SEO data under API quotas, checking a site's readiness for AI search and AI agents (ChatGPT, Perplexity, Google AI Overviews, Yandex Alice / YandexGPT, GigaChat), working with Yandex (Webmaster, Wordstat), or checking SEO parity before and after a site migration.
---

# SEO operations

The method the SEO specialist follows on top of the `claude-seo` plugin. `claude-seo` covers Google and Western AI engines; this skill adds the report format, data discipline, the Russian engines, AI-agent readiness and migration parity.

| Need | Read |
|---|---|
| AI search and AI-agent readiness | `references/ai-readiness.md` |
| Yandex, GigaChat, other Russian engines | `references/ru-search.md` |
| A migration (new stack, new host, new CMS) | `references/migration-parity.md` |

---

## Data discipline

- **Count first.** Before any external API run, print: records to process, requests needed, quota left (or "quota not exposed by the provider"). Then run.
- **One request per record.** A second variant only after the first failed.
- **Test runs:** a separate key when the provider allows it, and a cap of 100 requests.
- **Raw data is written only by the refresh commands in `kb/seo.md`.** Nothing edits or deletes files there by hand. Derived tables go next to the report, with the command that produced them.
- **Every number keeps its source:** file and row, command and output, or URL with access date.
- **Data age is part of the finding.** "Indexed pages: 1 240 (Search Console, 26.11)" — never a bare number.

---

## Report format

Reports are for an owner who is not an SEO specialist. Plain words; every term explained once.

```markdown
# <Mode>: <site> — <YYYY-MM-DD>

## In short
3–5 lines: what was checked, the main finding, the main action.

## Findings
### <Finding>
- **What:** the fact, with numbers and their sources.
- **What it means:** the effect on traffic, leads or risk, in plain words.
- **What to do:** the action, who does it (pipeline / content / owner).

## Actions by priority
| # | Action | Why (data) | Effect estimate | Effort | Who |
|---|---|---|---|---|---|

## Issues for the pipeline
One block per action that changes code or content: what, where, why, the check that proves it done. Filed only on the owner's yes.

## Data used
| Source | Period | Refreshed | Path / command |
|---|---|---|---|

## Not checked
What was out of scope or blocked, and why.
```

Priorities: P0 — losing traffic or indexing now; P1 — clear gain with data behind it; P2 — improvement without a measured gain yet.

---

## Estimates

An effect estimate is the gain over today, with its arithmetic and inputs: "+~220 clicks/month = 3 clusters × 4 000 impressions/month × 2.5 % CTR at position 5 (our Search Console median for that position, 28 days to 26.11) − 80 clicks/month these pages get now". No input from the project's data → write "not estimated" rather than a borrowed industry number.
