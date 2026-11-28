# Russian search and AI engines

`claude-seo` is built around Google. For a Russian-language market, Yandex comes first, and Russian AI assistants need their own checks.

---

## Yandex

**Sources:**
- Yandex Webmaster — indexing, excluded pages and reasons, search queries, ИКС (site quality index), regional settings, sitemap status, crawl stats.
- Wordstat (directly or through the Yandex Direct API) — demand. Broad match counts include every longer phrase; compare exact and broad before calling a phrase "big".
- Yandex SERP (Yandex Search API / XML) — who ranks.

**Specifics to check in the technical audit:**
- Region: the site's region in Webmaster matches the market; regional subdomains or pages are deliberate.
- `Clean-param` in robots.txt only for parameters that do not change the page content (tracking, session, sort order) — Yandex directive, Webmaster help «Clean-param». Filters that open distinct indexable pages stay out of it.
- Mirrors: `www` / non-`www`, `http` / `https`, the main mirror set in Webmaster.

**AI answers — Alice / YandexGPT.** From Yandex's robot list (Webmaster help, «Проверить, что робот принадлежит Яндексу», `yandex.ru/support/webmaster/ru/robot-workings/check-yandex-robots`, checked 28.11.2026):
- `YandexAdditional` (also `YandexAdditionalBot`) — a robots.txt token, not a crawler: it makes no requests. It controls whether a page's content is shown in quick answers with YandexGPT and in answers of «Поиск с Алисой». It applies to pages indexed by the main search robot. Blocking it removes the site from those answers; blocking `YandexBot` removes it from search and from them.
- `YandexUserproxy` — proxies user actions in Yandex services (button presses, downloading a page for translation). Blocking it breaks those user-initiated actions.

Re-open that page before each audit: the list changes.

---

## GigaChat (Sber)

As of 28.11.2026 Sber publishes no documentation for site owners about a crawler or a robots.txt token (checked: `developers.sber.ru/docs/ru/gigachat`, GigaChat API guides). Third-party sources contradict each other: one says there is no public crawler, others name `GigachatBot` or `GigaChat`.

So:
1. Check the site's access logs (30 days) for user-agents containing `giga`, `sber`, `salute`; record what comes, from which IPs, to which pages, with which status.
2. A rule in robots.txt for GigaChat only for a user-agent seen in the logs; mark it `unverified: no operator documentation` in the report.
3. Visibility: sample the head queries in GigaChat (web search on) as in `ai-readiness.md` §3.

---

## Other Russian engines

For any other assistant the market uses: the operator's documentation first, the logs second, a manual sample of answers third. No operator page and nothing in the logs → no rule, and the report says so.
