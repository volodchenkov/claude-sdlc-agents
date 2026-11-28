# AI search and AI-agent readiness

Two different questions:
1. **AI search** — does the site's content get into answers of ChatGPT, Perplexity, Claude, Google AI Overviews, Yandex Alice / YandexGPT, GigaChat?
2. **AI agents** — can an agent acting for a user (browsing, comparing, filling a form) read the site and complete the user's task?

Bot names change; operators add and rename them. **Every bot name in a report comes from the operator's own documentation, opened in this session, or from the site's access logs.** Third-party bot lists are leads, not sources — they contradict each other and the operators.

---

## 1. Access: robots.txt, WAF, logs

For each engine that matters for the project's markets (`kb/seo.md`):

| Check | How |
|---|---|
| robots.txt allows the engine's search / answer bot | Fetch `/robots.txt`; match the rules against the operator's documented user-agent tokens |
| No WAF / CDN / bot-protection rule blocks it | Access logs: requests from the bot and their status codes; 403 / 429 / challenge pages are a block |
| The bot actually comes (crawlers only — robots.txt tokens that make no requests, such as `YandexAdditional` or `Google-Extended`, are checked in robots.txt alone) | Access logs over 30 days: requests per bot, pages hit. A user-agent string can be faked: count a request as the bot's only after the check the operator documents (reverse DNS, published IP ranges); unverified requests are reported apart |
| Training vs answering is a separate decision | Some operators split the token for model training from the one for search answers; blocking training must not block answers |

Western engines: run `claude-seo:seo-geo` — it carries the operator tokens (GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended …). Re-check each against the operator's page before recommending a rule.

Russian engines: `ru-search.md`.

---

## 2. Content an answer engine can use

- The main content is in the server-rendered HTML. Fetch a page without JavaScript (`curl`): what is missing there is missing for bots that do not run JavaScript. Google renders JavaScript — check Google separately on the rendered page (Search Console URL Inspection, `claude-seo:seo-google`), so a client-rendered block fails for the non-rendering bots, not for Google.
- Facts an answer needs are in text, not only in images or widgets: prices "from", dates, durations, conditions, locations.
- One page answers one question fully; headings name the question; the answer is in the first paragraph under the heading.
- Structured data (schema.org) for the business, products / offers, FAQ, breadcrumbs — valid (`claude-seo:seo-schema`).
- `llms.txt` at the root: an index of the key pages for language models ([llmstxt.org](https://llmstxt.org)). A proposal, not a standard any engine is documented to require — recommend it as cheap, never as a ranking factor.
- Brand: the name, the address, the contacts are the same everywhere (site, maps, directories, social profiles).

## 3. Visibility in answers

Ask each engine the market's head queries from the semantic core (10–20 queries, same wording, same date) and record: is the site cited, which page, which competitors are. Repeat monthly in the results mode. Manual sampling is a sample — say so in the report.

---

## 4. Readiness for AI agents

An agent comes to do a task: find an offer, compare, book, ask a question. Run `claude-seo:seo-agentic` (Lighthouse Agentic Browsing, access policy, discovery files, WebMCP); the checks below are the minimum a report covers either way.

| Check | Why |
|---|---|
| Key flows work without JavaScript-only traps: search, listing, offer page reachable by plain URLs with parameters | Agents follow links and fill forms; state hidden in client memory is invisible |
| Search and filter parameters live in the URL and are stable | An agent (and a user) can share and reopen the exact result |
| Forms: every field has a label, a type, a clear error message | Agents fill forms by labels |
| Prices and availability are in the HTML and in structured data (`Offer`: price, currency, availability, validity) | An agent compares offers from the page, not from a screenshot |
| No CAPTCHA or bot wall on read-only pages | Reading must work; protect actions (booking, payment), not reading |
| Clear contact path for what an agent cannot finish (phone, messenger, form) | The agent hands the user over instead of failing silently |
| Agent-facing protocols (e.g. WebMCP) | Optional for sites with forms or transactions; `seo-agentic` keeps the dated vendor matrix — re-verify it (`refresh`) before recommending, label as experimental |

## 5. Report

Per engine: access (robots / WAF / logs), cited or not on the sample, what blocks it. Per agent check: pass / fail with the page that fails. Actions go to the pipeline as issues.
