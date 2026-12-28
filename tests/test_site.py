"""Public site: SEO tags, sitemap, robots, RSS, ads, and the blog's content rules.

The content rules here are what the daily article routine must pass before it pushes
(see docs/automation.md).
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend import site
from backend.app import create_app
from backend.db import Database
from backend.settings import ROOT_DIR

INDEX = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Static title</title><meta name="description" content="static">
<link rel="canonical" href="https://domusgrex.ltd/"><meta property="og:title" content="static">
<script type="application/ld+json">{"a":1}</script>
<script type="module" src="/assets/index-abcdefgh.js"></script></head>
<body><div id="root"></div></body></html>"""

POSTS = site.all_posts()
PUBLISHED = site.published_posts()
FORBIDDEN = [  # platform-status and pricing claims the blog must never make
    r"\bnow available\b", r"\bavailable now\b", r"\bsign up (?:now|today)\b", r"\bdownload (?:it|the app) (?:now|today)\b",
    r"\bfree trial\b", r"\bper month\b", r"\b/mo\b", r"\bpricing\b", r"\bsubscription plans?\b",
    r"\b(?:MyProfile|Mayordomo|eDomo|eDomii|DomIQ|rimrod) (?:is|are) (?:live|launched|available)\b",
    r"\bguarantee[sd]?\b",
]


@pytest.fixture
def web(tmp_path):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text(INDEX, encoding="utf-8")
    (dist / "assets" / "index-abcdefgh.js").write_text("1", encoding="utf-8")
    (dist / "assets" / "domusgrex-logo.png").write_bytes(b"png")
    db = Database("sqlite+pysqlite:///:memory:")
    db.create_all()
    app = create_app(database_url="sqlite+pysqlite:///:memory:", frontend_dist=dist, create_schema=False)
    app.state.database = db
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c
    db.dispose()


# ---------------------------------------------------------------- pages


def test_home_has_server_written_seo_and_ads(web):
    r = web.get("/")
    assert r.status_code == 200
    h = r.text
    assert h.count("<title>") == 1 and site.PAGES["/"]["title"] in h
    assert "Static title" not in h and 'content="static"' not in h
    assert '<link rel="canonical" href="https://domusgrex.ltd/">' in h
    assert "adsbygoogle.js?client=ca-pub-1484749824320611" in h
    assert 'name="google-adsense-account"' in h
    assert '"@type": "Organization"' in h
    assert "<h1" in h  # crawler-readable content inside #root


@pytest.mark.parametrize("path", [p for p in site.PAGES if p != "/blog"])
def test_every_public_page_is_200_with_its_own_title(web, path):
    r = web.get(path)
    assert r.status_code == 200
    assert f"<title>{site.esc(site.PAGES[path]['title'])}</title>" in r.text
    assert f'<link rel="canonical" href="https://domusgrex.ltd{path}">' in r.text


def test_forms_and_legal_pages_carry_no_ad_code(web):
    for path in site.NO_ADS:
        r = web.get(path)
        assert r.status_code == 200 and 'name="google-adsense-account"' in r.text, path
        assert "adsbygoogle.js" not in r.text, path
    for path in ("/", "/about", "/platforms", "/platforms/myprofile"):
        assert "adsbygoogle.js" in web.get(path).text, path


def test_admin_is_noindex_without_ad_code(web):
    for path in ("/admin", "/admin/login"):
        r = web.get(path)
        assert r.status_code == 200
        assert r.headers["x-robots-tag"] == "noindex"
        assert "adsbygoogle.js" not in r.text
        assert "noindex, nofollow" in r.text


def test_unknown_page_is_a_real_404_without_ads(web):
    for path in ("/nope", "/platforms/unknown", "/blog/not-a-post"):
        r = web.get(path)
        assert r.status_code == 404, path
        assert "text/html" in r.headers["content-type"]
        assert "adsbygoogle.js" not in r.text
    assert web.get("/api/nope").status_code == 404
    assert web.get("/missing.png").status_code == 404


def test_hashed_assets_are_cached_forever(web):
    r = web.get("/assets/index-abcdefgh.js")
    assert "immutable" in r.headers["cache-control"]
    assert "immutable" not in web.get("/assets/domusgrex-logo.png").headers["cache-control"]


def test_platform_slugs_match_frontend_data():
    js = (ROOT_DIR / "frontend" / "src" / "data" / "platforms.js").read_text(encoding="utf-8")
    assert re.findall(r'slug: "([a-z0-9-]+)"', js) == [p["slug"] for p in site.PLATFORMS]


def test_ads_txt_has_the_publisher_line():
    txt = (ROOT_DIR / "frontend" / "public" / "ads.txt").read_text(encoding="utf-8")
    assert "google.com, pub-1484749824320611, DIRECT, f08c47fec0942fa0" in txt


def test_privacy_policy_discloses_advertising_cookies():
    js = (ROOT_DIR / "frontend" / "src" / "pages" / "Legal.js").read_text(encoding="utf-8")
    for needle in ("Google", "cookies", "adssettings.google.com", "policies.google.com/technologies/ads"):
        assert needle in js


# ---------------------------------------------------------------- xml


def test_robots_and_sitemap(web):
    robots = web.get("/robots.txt").text
    assert "Disallow: /admin" in robots and "User-agent: Mediapartners-Google" in robots
    assert "Sitemap: https://domusgrex.ltd/sitemap.xml" in robots
    sm = web.get("/sitemap.xml")
    assert sm.status_code == 200 and "application/xml" in sm.headers["content-type"]
    for path in site.PAGES:
        assert f"<loc>https://domusgrex.ltd{path}</loc>" in sm.text
    for p in PUBLISHED:
        assert f"<loc>https://domusgrex.ltd{p.url}</loc>" in sm.text
    for p in POSTS:
        if p.date > site.today():
            assert p.url not in sm.text
    assert "/admin" not in sm.text


def test_head_requests_work_for_crawlers(web):
    # Crawlers and uptime checkers send HEAD; a 405 here looks like a broken page.
    for path in ("/sitemap.xml", "/robots.txt", "/blog/feed.xml", "/blog", PUBLISHED[0].url, "/", "/about"):
        r = web.head(path)
        assert r.status_code == 200, path
    assert web.head("/no-such-page").status_code == 404


def test_rss_feed(web):
    r = web.get("/blog/feed.xml")
    assert r.status_code == 200 and "<rss" in r.text
    if PUBLISHED:
        assert PUBLISHED[0].title.replace("&", "&amp;") in r.text


# ---------------------------------------------------------------- blog


def test_blog_index_and_posts_render(web):
    r = web.get("/blog")
    assert r.status_code == 200 and "adsbygoogle.js" in r.text
    for p in PUBLISHED:
        assert p.url in r.text or len(PUBLISHED) > site.PER_PAGE
        page = web.get(p.url)
        assert page.status_code == 200, p.slug
        assert page.text.count("<h1>") == 1
        assert '"@type": "BlogPosting"' in page.text
        assert f'<link rel="canonical" href="https://domusgrex.ltd{p.url}">' in page.text
    assert web.get("/blog/", follow_redirects=False).status_code == 301


def test_future_post_is_hidden(tmp_path, monkeypatch):
    blog = tmp_path / "blog"
    blog.mkdir()
    tomorrow = site.today() + timedelta(days=1)
    (blog / "later.md").write_text(f"---\ntitle: Later\ndescription: d\ndate: {tomorrow}\n---\nBody", encoding="utf-8")
    monkeypatch.setattr(site, "BLOG_DIR", blog)
    assert site.all_posts() and not site.published_posts()


def test_at_least_ten_articles_are_published():
    assert len(PUBLISHED) >= 10


def test_slugs_and_titles_are_unique():
    assert len({p.slug for p in POSTS}) == len(POSTS)
    assert len({p.title.lower() for p in POSTS}) == len(POSTS)


@pytest.mark.parametrize("post", POSTS, ids=[p.slug for p in POSTS])
def test_article_quality_rules(post):
    assert 20 <= len(post.title) <= 75, "title length"
    assert 70 <= len(post.description) <= 165, f"description is {len(post.description)} chars"
    assert post.keyword, "front matter needs a target keyword"
    assert post.tags, "front matter needs tags"
    assert 900 <= post.words <= 2200, f"{post.words} words"
    assert len(post.toc) >= 3, "needs 3+ ## sections"
    assert "<h1" not in post.html, "the page template supplies the only <h1>"
    text = post.body_md
    for rx in FORBIDDEN:
        assert not re.search(rx, text, re.I), f"forbidden claim matched {rx}"
    external = re.findall(r"\]\((https?://[^)\s]+)\)", text)
    assert external, "cite at least one official or primary source"
    internal = re.findall(r"\]\((/[^)\s#]*)", text)
    assert any(u.startswith("/platforms") or u in ("/contact", "/about") for u in internal), \
        "link to /platforms/<slug>, /platforms, /about or /contact"


@pytest.mark.parametrize("post", POSTS, ids=[p.slug for p in POSTS])
def test_internal_links_resolve(post):
    slugs = {p.slug for p in POSTS}
    for url in re.findall(r"\]\((/[^)\s#]*)", post.body_md):
        url = url.rstrip("/") or "/"
        if url.startswith("/blog/"):
            target = url.split("/")[2]
            assert target in slugs, f"{post.slug} links to missing post {url}"
            linked = next(p for p in POSTS if p.slug == target)
            assert linked.date <= post.date, f"{post.slug} links to {url}, which is published later"
        else:
            assert url in site.PAGES or url == "/blog", f"{post.slug} links to unknown page {url}"


def test_markdown_files_only_in_blog_dir():
    for f in site.BLOG_DIR.iterdir():
        assert f.suffix == ".md" and site.SLUG_RE.match(f.stem), f.name


def test_plan_rows_match_files():
    """Every 'Published' row in the content plan has its article file, and vice versa for plan slugs."""
    plan = (ROOT_DIR / "marketing" / "seo" / "30-day-content-plan.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\|\s*(\d+)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*(To write|Published)\s*\|\s*`([a-z0-9-]+)`\s*\|",
                      plan, re.M)
    assert len(rows) >= 30
    files = {p.slug: p for p in POSTS}
    for _n, day, status, slug in rows:
        if status == "Published" and slug != "seo-month-one-review":
            assert slug in files, f"plan says {slug} is published but content/blog/{slug}.md is missing"
            assert files[slug].date == date.fromisoformat(day), f"{slug}: date differs from the plan"
