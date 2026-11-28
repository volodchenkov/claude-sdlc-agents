# Migration parity

A migration (new frontend, new backend, new host, new CMS) that "changes nothing for SEO" still changes how pages are rendered. The goal is proof: **every page the search engines know answers the same way after the switch.**

---

## 1. Page list

The union of:
- every URL in the current sitemaps;
- pages with impressions in Search Console and Yandex Webmaster over the last 90 days;
- pages the engines report as indexed (Search Console page indexing export, Webmaster «Pages in search»), with or without impressions — these exports can be samples, so the list is «every URL we know of», never «the whole index»;
- redirect sources the site serves today (old URLs that 301 somewhere);
- every indexed URL with parameters known from Search Console, Webmaster or the logs (filters, origins, pagination); a parameter pattern with no known indexed URL gets one sample.

Record the count per source. If the list must be cut, pages with traffic go first, and the report states the parity result covers only the checked set — never «safe for the whole site».

## 2. Snapshot per page

For each URL, fetched without JavaScript and with the engines' user-agent where the site varies by it. When the two snapshots come from different hosts (prod vs stage), map the stage origin to the prod origin first, then compare; everything after the origin — path, case, trailing slash, query — is compared exactly.

| Field | Compare |
|---|---|
| Status code and the redirect chain (every hop, query string kept; targets origin-mapped) | exact |
| Final URL: path, case, trailing slash, query (origin-mapped) | exact |
| `<title>`, meta description, meta robots, `X-Robots-Tag` | exact |
| `rel=canonical`, `hreflang` set (origin-mapped) | exact. Targets on the stage host are also listed separately before the switch, and the pipeline confirms each comes from configuration; on prod after the switch they point to the prod host |
| H1 and the main text, whitespace-normalized | exact; a difference shows the changed fragment |
| Structured data: types and key fields | exact |
| Internal links from the page: the set of targets (origin-mapped) | exact. Absolute links to the stage host are also listed separately before the switch, and the pipeline confirms each comes from configuration, not a hard-coded host; after the switch, any link on prod to the stage host is a bug |
| `robots.txt`: every directive of the file the new stack will serve on prod; sitemaps: URLs listed | exact (a stage that blocks crawlers on purpose is compared through its prod config, not its stage file) |
| Response time | report only |

## 3. Before the switch — prod vs new stack

1. Snapshot prod (this is the baseline; keep it with the report).
2. Snapshot the new stack (stage) for the same paths, in the same run as step 1. Redirects on stage are followed only while they stay on the stage host; a redirect to a third-party host (payment, SSO) is recorded as its target URL and not followed, in both snapshots alike; a redirect to the prod host is recorded (origin-mapped) and its target path is then fetched on stage, so every stage page is tested on the new stack.
3. Diff page by page. Every difference is a bug for the pipeline unless the owner accepts it in writing.
4. Completeness first: each snapshot has a result for every URL in the list. A failed fetch, a timeout or a source that could not be read is a blocker, listed in the report — never an empty diff line.
5. The switch is safe for the known URLs when the list was not cut, both snapshots are complete, and the diff is empty or every remaining line is accepted. The report names the list's sources and size; a cut list gives a result for the checked URLs only. Unknown URLs are covered by the after-switch watch (§4).

No stage yet → take the prod baseline now as a reference. Before the switch is approved, both snapshots are taken again in one run: prod content changes, and an old baseline can let stage pass against content prod no longer serves.

## 4. After the switch

1. Same snapshot on prod; diff against the baseline — the exact-URL snapshots from §2 are the comparison. `claude-seo:seo-drift` is for ongoing tracking of top pages only: it can key `/page` and `/page/` to one baseline, so record each baseline ID at `baseline` time and pass it to `compare --baseline-id`.
2. Indexing watch, against the same period before the switch: indexed pages, crawl errors, impressions, clicks — Search Console and Yandex Webmaster — at day 3, week 2, week 4.
3. A drop on a page group → the report names the pages and the snapshot fields that changed.
