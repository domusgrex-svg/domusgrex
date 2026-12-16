# domusgrex.ltd automation

| What | Where it runs | When | Result |
|---|---|---|---|
| **Daily article** | Claude Code cloud scheduled task "domusgrex.ltd daily SEO article" (`trig_014qGMyUJoTU1ZcKYhrfdV87`, Sonnet 5.5, no connectors) | Every day, 07:15 America/Toronto | Writes the next "To write" row of `marketing/seo/30-day-content-plan.md` as `content/blog/<slug>.md`, runs the content tests, commits and pushes to `main` |
| **Deploy** | GitHub Actions `deploy.yml` | Every push to `main` (not for reports/docs-only changes) | Server-side tests, then build and restart on the VPS; refreshes page snapshots |
| **SEO daily report** | GitHub Actions `seo-daily.yml` | Every day, 14:30 UTC (09:30 Toronto) | Crawls the live site, checks every link, pulls Search Console data (once `GSC_KEY_JSON` is set), commits `marketing/seo/reports/<date>.md` + `kpi-log.csv` |
| **Database backup** | `backup` container on the VPS | Every 24 h | `/opt/domusgrex/deploy/backups`, 14 days kept |

## Rules for the daily article (the scheduled task follows these)
1. Take the first row of the plan table whose Status is `To write`. If its date is in the future, still write it now with that date: it stays hidden until that day. Write only ONE article per run.
2. Facts only from official or primary sources (Canada.ca/CRA, priv.gc.ca, ised-isde.canada.ca, ontario.ca, WSIB, W3C, standards bodies), checked with a web search the same day; link them. Never invent numbers; for figures that change yearly say "check the current rate" and link the source.
3. 900–2,200 words, 3+ `##` sections (no `#` heading: the template adds the H1), a worked example, table or checklist, links to 2+ already-published posts (`/blog/<slug>`, only posts dated on or before this one), and 1 link to `/platforms/<slug>`, `/platforms`, `/about` or `/contact`.
4. Platforms are all **in development**: never say or imply one is live, launched, available or downloadable, and describe them only with facts from `frontend/src/data/platforms.js`. No pricing, plans, fees, trials or subscription wording. Don't use the word "guarantee". (All enforced by `tests/test_site.py`.)
5. Front matter: `title` (20–75 chars), `description` (70–165 chars), `date` (the row's date), `tags`, `keyword` (the row's primary keyword).
6. Run `uv run pytest -q -p no:cacheprovider tests/test_site.py` and fix until it passes. Then set the row's Status to `Published`, commit ("Blog: <title>") and push to `main`. The Deploy workflow ships it.
7. Row 30 (`seo-month-one-review`) is the month-one review: read the latest reports in `marketing/seo/reports/`, append rows 31–60 to the plan table (same columns), mark row 30 `Published`. Don't create a blog file for it.

To pause: claude.ai/code → Scheduled tasks → disable the task. To stop the SEO report: GitHub → Actions → SEO daily report → Disable workflow.
