# domusgrex.ltd: SEO performance checklist

What to watch, how often, and what to do when a number moves. The daily part runs by itself
(GitHub Actions workflow **SEO daily report**, `scripts/seo-daily.mjs`, 14:30 UTC = 09:30 Toronto) and writes
`marketing/seo/reports/<date>.md` plus one row in `marketing/seo/kpi-log.csv`, and commits them to GitHub.
Search Console numbers need the one-time setup in section 5; until then those columns stay empty and the
report says so.

Google reports Search Console data with a 2–3 day delay, so "daily" search numbers are for three days ago.
Judge trends on 7-day and 28-day windows, never on one day.

## 1. Daily (automatic, about 2 minutes to read)

| # | Indicator | Source | Healthy | Act when |
|---|---|---|---|---|
| D1 | **Organic traffic: clicks** from Google web search | Search Console API | Rising 7-day total | 7-day clicks fall 20%+ week on week |
| D2 | **Search impressions** | Search Console API | Rising as new articles get indexed | Fall 20%+ week on week, or a new article has 0 impressions after 7 days |
| D3 | **Click-through rate (CTR)** = clicks ÷ impressions | Search Console API | Site average ≥ 2% at this stage | A page with 100+ impressions and CTR under 1%: rewrite its title and description |
| D4 | **Average position** | Search Console API | Improving | A tracked keyword drops 5+ places |
| D5 | **Keyword rankings** for the tracked list (`TRACKED` in `scripts/seo-daily.mjs`) | Search Console API | Entering top 50, then top 20 | Stuck beyond 50 after 4 weeks: strengthen the article or add a better one |
| D6 | **Striking-distance queries** (position 8–20, 5+ impressions) | Search Console API | A few new each week | Each one: add a section that answers that query to the ranking page |
| D7 | **Pages up**: every sitemap URL answers 200 | Monitor crawl | 100% | Any 4xx/5xx |
| D8 | **Indexability**: title, meta description, canonical, one H1, no stray `noindex` | Monitor crawl | 0 issues | Any new issue |
| D9 | **Response time** (HTML, server) | Monitor crawl | Median < 800 ms | Median > 1,500 ms |
| D10 | **Today's article is live** and in the sitemap | Monitor crawl vs `content/blog/*.md` dates | Yes | "missing from sitemap" in the report: check the latest **Deploy** run in GitHub Actions |
| D11 | robots.txt and sitemap.xml reachable, URL count | Monitor crawl | Count grows by one a day | Count drops |
| D12 | **Broken links**: every link on the crawled pages (internal and outbound) answers below 400 | Monitor link check | 0 broken | Any broken link: fix or replace it the same day. Sites that refuse bots (canada.ca, crtc.gc.ca, laws-lois.justice.gc.ca) are listed as "unreachable": open those by hand once a week |

## 2. Weekly (Mondays, 15 minutes)

- [ ] Search Console → Pages: indexed vs not indexed; read every new "Not indexed" reason ("Crawled – currently not indexed" on new articles is normal for 1–3 weeks). `/admin` is noindex on purpose.
- [ ] Search Console → Performance → Queries: new queries with impressions; add good ones to `TRACKED` and to the plan.
- [ ] Low-CTR pages (D3) → rewrite title/description, one change at a time, and note the date in the plan.
- [ ] URL Inspection → Request indexing for last week's new articles.
- [ ] Core Web Vitals (mobile, Search Console or PageSpeed Insights): LCP < 2.5 s, INP < 200 ms, CLS < 0.1.
- [ ] Bing Webmaster Tools: same quick look (Bing also feeds several AI assistants).
- [ ] Search Console → Links: new referring sites.
- [ ] GitHub → Actions: last 7 "Deploy" and "SEO daily report" runs are green.

## 3. Monthly

- [ ] Clicks, impressions, CTR, average position: this 28 days vs previous 28 days.
- [ ] Top 10 landing pages and top 20 queries; which cluster (plan section 2) is winning.
- [ ] Tracked keywords in top 3 / top 10 / top 50.
- [ ] Articles with zero impressions after 30 days: improve, merge or re-target.
- [ ] Contact-form inquiries that mention the blog (admin dashboard).
- [ ] AdSense: page RPM, policy centre (no warnings), ads.txt status "Authorized".
- [ ] Write next month's plan from real queries (Day 30 of the plan).

## 4. Targets for the first 30 days (realistic for a young site)

| KPI | Baseline (15 Dec 2026) | 30-day target |
|---|---|---|
| Published articles | 11 | 40 |
| Indexed pages | read from Search Console | 80%+ of sitemap URLs |
| Impressions / 28 days | read from Search Console | ×2 |
| Clicks / 28 days | read from Search Console | ×1.5 |
| Site CTR | read from Search Console | ≥ 2% |
| Tracked keywords in top 50 | 0 known (new host, new blog) | 5+ (mostly long-tail) |
| Crawl health | 0 errors | 0 errors every day |

Rankings are Google's decision; these are goals to steer by, not promises.

## 5. One-time setup so the monitor can read Search Console (owner, about 10 minutes)

1. Google Cloud console → pick the project you already use for the GrexPlayz/OpsDomo monitor → make sure **Google Search Console API** is enabled.
2. IAM → Service accounts → reuse that service account (or create `domusgrex-seo-monitor`) → Keys → Add key → JSON. Download it.
3. Search Console → add and verify the **domusgrex.ltd** property (Domain property via a DNS TXT record at Hostinger, or URL-prefix `https://domusgrex.ltd/`), then Settings → Users and permissions → Add user → the service account's email → permission **Restricted**.
4. GitHub → `domusgrex-svg/domusgrex` → Settings → Secrets and variables → Actions → New repository secret, name `GSC_KEY_JSON`, value = the whole JSON file.
   If the property is a **domain** property, also add a repository **variable** `GSC_SITE` = `sc-domain:domusgrex.ltd` (default is `https://domusgrex.ltd/`).

Never commit the key file.

## 6. Also submit (owner, once, after DNS points to the new server)

1. Search Console → Sitemaps → submit `https://domusgrex.ltd/sitemap.xml`.
2. Bing Webmaster Tools → import from Search Console (one click) → submit the same sitemap.
3. URL Inspection → Request indexing for `/`, `/platforms`, `/blog` and the 11 launch articles.

New articles need no manual step: the sitemap is generated on every request from the published posts,
so a post appears in it on its publish date automatically.
