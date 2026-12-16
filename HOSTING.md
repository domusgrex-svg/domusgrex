# Hosting domusgrex.ltd

- **Server:** Contabo VPS 77.216.170.17 (shared with grexplayz.com, grexmedia.ca, akrho.com and opsdomo.ltd). Key-only SSH: `ssh -i ~/.ssh/grexplayz_vps root@77.216.170.17`.
- **Stack:** `/opt/domusgrex/deploy/docker-compose.yml` (project `domusgrex`): `app` (FastAPI + the built React site + the blog, port 127.0.0.1:8094), `db` (PostgreSQL 17, volume `domusgrex_pgdata`), `backup` (daily `pg_dump` to `/opt/domusgrex/deploy/backups`, kept 14 days).
- **Secrets:** `/opt/domusgrex/deploy/.env` on the server only (`POSTGRES_PASSWORD`, `SITE_URL`). Never commit it. After editing: `docker compose up -d app`.
- **Admin sign-in:** built in (`backend/local_auth.py`), email + password, at `/admin/login`. Set or reset the password with `bash scripts/set-admin-password.sh` (hidden input; the email must be allowlisted, which the script does). No outside auth service (Neon Auth is gone).
- **HTTPS:** the grexplayz Caddy container serves the site via `/opt/caddy-sites/domusgrex.caddy` (copy of `deploy/domusgrex.caddy`), reaching the app as `domusgrex-app:8000` on the shared `edge` network. The deploy script installs it only once domusgrex.ltd resolves to the VPS; Caddy then gets the Let's Encrypt certificate by itself. The shared Caddy config is `/etc/caddy/conf/Caddyfile` (never reload `/etc/caddy/Caddyfile`).
- **DNS (Hostinger):** `@` A → `77.216.170.17`; `www` CNAME → `domusgrex.ltd`. No AAAA records for `@`/`www` (the old Workshop host had `2600:1901:0:be48::`). Leave MX/TXT records alone. After a DNS change, re-run the **Deploy** workflow (or the script) so Caddy picks up the site.

## Deploy
- Automatic: every push to `main` runs `.github/workflows/deploy.yml` (secrets `VPS_IP`, `VPS_SSH_KEY`).
- By hand from the repo root in Git Bash: `bash scripts/deploy-vps.sh`. It uploads the source, builds the production image (React build included), runs every test in it against a throwaway Postgres, then builds and restarts the app (database and secrets are kept). Nothing is deployed if a test fails. `SKIP_TESTS=1` skips tests; `TEST_ONLY=1` only tests.
- Staging check: `ssh -i ~/.ssh/grexplayz_vps -L 8094:127.0.0.1:8094 root@77.216.170.17`, then open http://localhost:8094.

## Data
- The Workshop/Neon database held only contact-form inquiries and the admin allowlist. They were not copied: the Neon connection string lives in the Workshop project and is not available here. If you want the old inquiries, export `dg_contact_submissions` from Workshop and restore it into the `db` container.
- Restore a backup: `gunzip -c backups/FILE.sql.gz | docker compose exec -T db psql -U domusgrex domusgrex` (in `/opt/domusgrex/deploy`).

## Blog, SEO and ads
- Posts: `content/blog/<slug>.md` (front matter documented in `backend/site.py`). A post is public from its `date` (Toronto time) without a redeploy; the sitemap, RSS feed and blog index update on every request.
- `/sitemap.xml`, `/robots.txt`, `/blog/feed.xml` and every page's title, description, canonical and structured data come from `backend/site.py`. Public pages also carry crawler-readable content (saved page copies in `content/prerender/`, refreshed by the Deploy workflow).
- AdSense: publisher `ca-pub-1484749824320611` (Auto ads). Verification meta tag on every page; the AdSense script on public pages and blog posts only (not admin or error pages); `frontend/public/ads.txt`; Consent Mode defaults to no ad cookies until a visitor allows them (`frontend/public/site/consent.js`, footer "Ad choices").
- Daily automation: see `docs/automation.md`.
