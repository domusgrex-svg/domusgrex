"""Public website plumbing: SEO head tags, robots.txt, the dynamic sitemap, the blog, RSS and ads.

Nothing here touches the database, so it works (and is tested) without one.

Blog posts are Markdown files in content/blog/<slug>.md with a front-matter block:

    ---
    title: How to choose a CRM for a small business in Canada
    description: 150-ish characters for search results.
    date: 2026-12-16
    updated: 2026-12-20
    tags: CRM, Small business
    keyword: crm for small business canada
    ---
    Markdown body…

date = publish date (America/Toronto); a future date keeps the post hidden until that day.
updated is optional. tags are comma separated. keyword = the main search phrase the post targets.
A post goes live by itself on its date: the blog index, the post page, the sitemap and the RSS
feed all filter by "date <= today" on every request, so no redeploy is needed for that.
"""

from __future__ import annotations

import html
import json
import math
import os
import re
from dataclasses import dataclass, field
from datetime import date, datetime, time
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

import markdown as md
from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response

from backend.settings import DEFAULT_FRONTEND_DIST, ROOT_DIR, site_url

BLOG_DIR = Path(os.environ.get("BLOG_DIR", ROOT_DIR / "content" / "blog"))
PRERENDER_DIR = ROOT_DIR / "content" / "prerender"
TZ = ZoneInfo("America/Toronto")
ADSENSE_CLIENT = "ca-pub-1484749824320611"
BRAND = "domusgrex.ltd"
ORG_NAME = "Domus Grex"
EMAIL = "domusgrex@gmail.com"
PER_PAGE = 12


def today() -> date:
    return datetime.now(TZ).date()


def esc(s) -> str:
    return html.escape(str(s or ""), quote=True)


# ================================================================= page metadata
# Mirrors frontend/src/data/platforms.js (tests/test_site.py checks the slugs match).
PLATFORMS: list[dict] = [
    {"slug": "myprofile", "name": "MyProfile", "focus": "Digital identity and networking",
     "description": "Public professional and business profiles with shareable links, QR codes and optional "
                    "NFC-enabled cards, with profile management and contact sharing."},
    {"slug": "mayordomo", "name": "Mayordomo", "focus": "Service discovery marketplace",
     "description": "A marketplace where independent providers list services and customers discover, compare, "
                    "request and book them."},
    {"slug": "edomo", "name": "eDomo", "focus": "Education and organizational learning",
     "description": "A Learning Academy with free self-paced courses, plus a B2B learning management system with "
                    "enrollment, progress tracking, certificates and reporting."},
    {"slug": "edomii", "name": "eDomii", "focus": "Mobile learning experience",
     "description": "The companion mobile learning app for eDomo: lessons, progress, token-based access and "
                    "daily rewards."},
    {"slug": "opsdomo", "name": "OpsDomo", "focus": "Workforce management",
     "description": "Onboarding, availability, scheduling, attendance, timesheets, labour reporting and optional "
                    "self-paced employee certification."},
    {"slug": "domiq", "name": "DomIQ", "focus": "Customer relationship management",
     "description": "Leads, contacts, accounts, pipelines, activities, a customer timeline, follow-ups, reporting "
                    "and industry templates."},
    {"slug": "rimrod", "name": "rimrod", "focus": "Creator media and short-story publishing",
     "description": "Creator profiles, short-form media and user-authored short stories, with publishing, "
                    "discovery, engagement and moderation."},
]

PAGES: dict[str, dict] = {
    "/": {"title": "domusgrex.ltd | Canadian Technology, Media & Business Platforms",
          "description": "domusgrex.ltd is a Canadian technology, media and business solutions company building "
                         "seven platforms for profiles, services, learning, workforce, CRM and creators."},
    "/platforms": {"title": "Our Platforms: MyProfile, eDomo, OpsDomo, DomIQ & More | domusgrex.ltd",
                   "description": "Seven independent platforms from domusgrex.ltd: digital profiles, a services "
                                  "marketplace, learning, mobile learning, workforce management, CRM and creator media."},
    "/about": {"title": "About domusgrex.ltd | Connecting Ideas. Creating Solutions.",
               "description": "Who we are: a Canadian multi-platform technology, media and business solutions "
                              "company building practical tools for people and businesses."},
    "/contact": {"title": "Contact domusgrex.ltd | Demos, Partnerships, Press & Support",
                 "description": "Send domusgrex.ltd a message: general questions, demonstrations, partnerships, "
                                "press, platform support routing and privacy requests."},
    "/blog": {"title": "Blog | Practical Technology Guides for Canadian Businesses | domusgrex.ltd",
              "description": "Plain-language guides for Canadian small businesses, professionals, learners and "
                             "creators: digital profiles, CRM, training, scheduling, privacy and more."},
    "/privacy": {"title": "Privacy Policy | domusgrex.ltd",
                 "description": "How the domusgrex.ltd website handles personal information, cookies and "
                                "advertising, and how to make a privacy request."},
    "/terms": {"title": "Terms of Use | domusgrex.ltd",
               "description": "The terms that apply when you use the domusgrex.ltd corporate website and blog."},
    "/accessibility": {"title": "Accessibility Statement | domusgrex.ltd",
                       "description": "domusgrex.ltd aims for WCAG 2.2 AA: keyboard access, contrast, reduced "
                                      "motion and how to report an accessibility barrier."},
}
for _p in PLATFORMS:
    PAGES[f"/platforms/{_p['slug']}"] = {
        "title": f"{_p['name']}: {_p['focus']} | domusgrex.ltd",
        "description": _p["description"],
    }

H1 = {"/": "Practical technology for people and businesses", "/platforms": "Our platforms",
      "/about": "About domusgrex.ltd", "/contact": "Contact domusgrex.ltd", "/privacy": "Privacy Policy",
      "/terms": "Terms of Use", "/accessibility": "Accessibility Statement"}
NAV_LINKS = [("/", "Home"), ("/platforms", "Our Platforms"), ("/blog", "Blog"), ("/about", "About"),
             ("/contact", "Contact")]
LEGAL_LINKS = [("/privacy", "Privacy Policy"), ("/terms", "Terms of Use"), ("/accessibility", "Accessibility")]
# Real pages that are a form or legal text, not articles: no ad code (AdSense "low value content").
NO_ADS = ("/contact", "/privacy", "/terms", "/accessibility")
PRIVATE_SPA = {"/admin": "Admin", "/admin/login": "Admin sign in"}


def spa_status(path: str) -> tuple[int, dict, bool]:
    """(status, meta, indexable) for a path the SPA renders."""
    p = "/" + path.strip("/") if path.strip("/") else "/"
    if p in PAGES and p != "/blog":
        return 200, PAGES[p], True
    if p in PRIVATE_SPA:
        return 200, {"title": f"{PRIVATE_SPA[p]} | {BRAND}", "description": PAGES["/"]["description"]}, False
    return 404, {"title": f"Page not found | {BRAND}",
                 "description": "This page doesn't exist. Head back to the domusgrex.ltd home page."}, False


def _jsonld(obj) -> str:
    return ('<script type="application/ld+json">'
            + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>")


def org_jsonld() -> dict:
    base = site_url()
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": f"{base}/#org", "name": BRAND, "alternateName": ORG_NAME,
         "url": f"{base}/", "logo": f"{base}/assets/domusgrex-logo.png", "email": EMAIL,
         "slogan": "Connecting Ideas. Creating Solutions.",
         "address": {"@type": "PostalAddress", "addressCountry": "CA"}},
        {"@type": "WebSite", "@id": f"{base}/#site", "name": BRAND, "url": f"{base}/",
         "publisher": {"@id": f"{base}/#org"}, "inLanguage": "en-CA"},
    ]}


def head_tags(path: str, meta: dict, indexable: bool, og_type: str = "website",
              image: str | None = None, extra: str = "") -> str:
    base = site_url()
    url = base + path
    img = image or f"{base}/assets/domusgrex-hero-reference.png"
    t, d = esc(meta["title"]), esc(meta["description"])
    out = [
        f"<title>{t}</title>",
        f'<meta name="description" content="{d}">',
        f'<meta name="robots" content="{"index, follow, max-image-preview:large" if indexable else "noindex, nofollow"}">',
    ]
    if indexable:
        out.append(f'<link rel="canonical" href="{esc(url)}">')
    out += [
        f'<meta property="og:site_name" content="{BRAND}">',
        f'<meta property="og:type" content="{og_type}">',
        f'<meta property="og:title" content="{t}">',
        f'<meta property="og:description" content="{d}">',
        f'<meta property="og:url" content="{esc(url)}">',
        f'<meta property="og:image" content="{esc(img)}">',
        '<meta property="og:locale" content="en_CA">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{t}">',
        f'<meta name="twitter:description" content="{d}">',
        f'<meta name="twitter:image" content="{esc(img)}">',
        f'<link rel="alternate" type="application/rss+xml" title="{BRAND} Blog" href="{base}/blog/feed.xml">',
    ]
    return "\n".join(out) + ("\n" + extra if extra else "")


def ads_head(serve_ads: bool = True) -> str:
    """AdSense verification tag on every page; the ad code itself only where ads may run.

    serve_ads is True only for indexable 200 pages with publisher content (the public site and
    the blog). Error pages, the admin screens and NO_ADS pages get no ad code. Consent Mode: no advertising
    cookies and no personalised ads until the visitor allows them (frontend/public/site/consent.js)."""
    verify = f'<meta name="google-adsense-account" content="{ADSENSE_CLIENT}">'
    if not serve_ads:
        return verify
    return verify + f"""
<script>
window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
(function(){{var c=null;try{{c=localStorage.getItem("dg_ads_consent")}}catch(e){{}}
var g=c==="granted"?"granted":"denied";
gtag("consent","default",{{ad_storage:g,ad_user_data:g,ad_personalization:g,analytics_storage:"denied"}});
}})();
</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}" crossorigin="anonymous"></script>"""


CONSENT_SCRIPT = '<script defer src="/site/consent.js"></script>'

# ================================================================= SPA shell

_STRIP_RE = [
    re.compile(r"<title>.*?</title>\s*", re.S),
    re.compile(r'<meta\s+name="description"[^>]*>\s*', re.S),
    re.compile(r'<link\s+rel="canonical"[^>]*>\s*', re.S),
    re.compile(r'<meta\s+property="og:[^"]*"[^>]*>\s*', re.S),
    re.compile(r'<meta\s+name="twitter:[^"]*"[^>]*>\s*', re.S),
    re.compile(r'<script type="application/ld\+json">.*?</script>\s*', re.S),
]


def _dist() -> Path:
    return Path(os.environ.get("FRONTEND_DIST") or DEFAULT_FRONTEND_DIST)


_TEMPLATE: dict[str, tuple[float, str]] = {}


def index_template(dist: Path | None = None) -> str | None:
    """The built index.html with its static SEO tags removed (the server writes them per route)."""
    f = Path(dist or _dist()) / "index.html"
    try:
        mtime = f.stat().st_mtime
    except OSError:
        return None
    key = str(f)
    hit = _TEMPLATE.get(key)
    if hit and hit[0] == mtime:
        return hit[1]
    raw = f.read_text(encoding="utf-8")
    for rx in _STRIP_RE:
        raw = rx.sub("", raw)
    _TEMPLATE[key] = (mtime, raw)
    return raw


def _snapshot_name(p: str) -> str:
    return "index" if p == "/" else p.strip("/").replace("/", "__")


_SNAP_CACHE: dict[str, tuple[float, str]] = {}


def prerendered(p: str) -> str | None:
    """Rendered HTML of a public page saved by scripts/prerender.py, or None if there is none."""
    f = PRERENDER_DIR / f"{_snapshot_name(p)}.html"
    try:
        mtime = f.stat().st_mtime
    except OSError:
        return None
    hit = _SNAP_CACHE.get(p)
    if hit and hit[0] == mtime:
        return hit[1]
    html_ = f.read_text(encoding="utf-8")
    _SNAP_CACHE[p] = (mtime, html_)
    return html_


def _fallback(p: str, meta: dict) -> str:
    """Readable page content for crawlers that don't run JavaScript; React replaces it on load."""
    parts = [f'<h1>{esc(H1.get(p, meta["title"].split(" | ")[0]))}</h1><p>{esc(meta["description"])}</p>']
    plat = next((x for x in PLATFORMS if p == f"/platforms/{x['slug']}"), None)
    if p in ("/", "/platforms", "/about") or plat:
        items = "".join(f'<li><a href="/platforms/{x["slug"]}">{esc(x["name"])}</a>: {esc(x["focus"])}. '
                        f'{esc(x["description"])}</li>' for x in PLATFORMS if x is not plat)
        parts.append(f'<h2>{"Other platforms" if plat else "The platforms"}</h2><ul>{items}</ul>')
    posts = "".join(f'<li><a href="{q.url}">{esc(q.title)}</a></li>' for q in published_posts()[:6])
    if posts:
        parts.append(f"<h2>Latest guides</h2><ul>{posts}</ul>")
    links = "".join(f'<li><a href="{u}">{esc(n)}</a></li>' for u, n in NAV_LINKS + LEGAL_LINKS if u != p)
    parts.append(f'<nav aria-label="Site"><ul>{links}</ul></nav>')
    return f'<main class="prerender" style="max-width:860px;margin:0 auto;padding:120px 20px 60px">{"".join(parts)}</main>'


def spa_page(path: str, dist: Path | None = None) -> HTMLResponse | None:
    template = index_template(dist)
    if template is None:
        return None
    status, meta, indexable = spa_status(path)
    p = "/" + path.strip("/") if path.strip("/") else "/"
    extra = [ads_head(serve_ads=indexable and status == 200 and p not in NO_ADS),
             '<script id="seo-pages" type="application/json">'
             + json.dumps({"pages": PAGES, "brand": BRAND, "base": site_url(), "noAds": NO_ADS}).replace("</", "<\\/") + "</script>"]
    if indexable:
        extra.append(CONSENT_SCRIPT)
    if p == "/":
        extra.append(_jsonld(org_jsonld()))
    head = head_tags(p, meta, indexable, extra="\n".join(extra))
    page = template.replace("</head>", head + "\n</head>", 1)
    if indexable:
        snap = prerendered(p)
        body = f'<div class="prerender" style="display:contents">{snap}</div>' if snap else _fallback(p, meta)
        page = page.replace('<div id="root"></div>', f'<div id="root">{body}</div>', 1)
    headers = {"Cache-Control": "no-cache"}
    if not indexable:
        headers["X-Robots-Tag"] = "noindex"
    return HTMLResponse(page, status_code=status, headers=headers)


# ================================================================= blog


@dataclass
class Post:
    slug: str
    title: str
    description: str
    date: date
    updated: date | None
    tags: list[str]
    keyword: str
    body_md: str
    html: str = ""
    toc: list[tuple[str, str]] = field(default_factory=list)
    words: int = 0

    @property
    def url(self) -> str:
        return f"/blog/{self.slug}"

    @property
    def minutes(self) -> int:
        return max(1, math.ceil(self.words / 230))

    @property
    def lastmod(self) -> date:
        return self.updated or self.date


SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REQUIRED = ("title", "description", "date")


class PostError(ValueError):
    pass


def parse_post(path: Path) -> Post:
    raw = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    slug = path.stem
    if not SLUG_RE.match(slug):
        raise PostError(f"{path.name}: file name must be a lowercase-hyphen slug")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m:
        raise PostError(f"{path.name}: missing front matter (--- … ---)")
    meta: dict[str, str] = {}
    for line in m.group(1).split("\n"):
        if not line.strip():
            continue
        if ":" not in line:
            raise PostError(f"{path.name}: bad front-matter line: {line!r}")
        k, v = line.split(":", 1)
        meta[k.strip().lower()] = v.strip().strip('"').strip("'")
    for k in REQUIRED:
        if not meta.get(k):
            raise PostError(f"{path.name}: front matter needs '{k}'")
    try:
        d = date.fromisoformat(meta["date"])
        u = date.fromisoformat(meta["updated"]) if meta.get("updated") else None
    except ValueError as e:
        raise PostError(f"{path.name}: dates must be YYYY-MM-DD ({e})") from None
    tags = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    post = Post(slug=slug, title=meta["title"], description=meta["description"], date=d, updated=u,
                tags=tags, keyword=meta.get("keyword", ""), body_md=m.group(2).strip())
    conv = md.Markdown(extensions=["extra", "sane_lists", "toc", "smarty"],
                       extension_configs={"toc": {"toc_depth": "2"}})
    post.html = _post_process(conv.convert(post.body_md))
    post.toc = [(t["id"], html.unescape(t["name"])) for t in getattr(conv, "toc_tokens", []) if t.get("level") == 2]
    post.words = len(re.findall(r"\b\w+\b", re.sub(r"<[^>]+>", " ", post.html)))
    return post


def _post_process(h: str) -> str:
    """External links open safely in a new tab; tables scroll on phones."""
    def ext(m):
        tag = m.group(0)
        if 'href="http' in tag and "domusgrex.ltd" not in tag:
            tag = tag[:-1] + ' rel="noopener" target="_blank">'
        return tag
    h = re.sub(r"<a [^>]*>", ext, h)
    return h.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")


@lru_cache(maxsize=4)
def _all_posts_cached(stamp: tuple) -> tuple[Post, ...]:
    posts = [parse_post(p) for p in sorted(BLOG_DIR.glob("*.md"))]
    return tuple(sorted(posts, key=lambda p: (p.date, p.slug), reverse=True))


def all_posts() -> tuple[Post, ...]:
    """Every post file (published or scheduled), newest first. Re-read when a file changes."""
    if not BLOG_DIR.is_dir():
        return ()
    stamp = tuple((p.name, p.stat().st_mtime_ns) for p in sorted(BLOG_DIR.glob("*.md")))
    return _all_posts_cached(stamp)


def published_posts(on: date | None = None) -> list[Post]:
    on = on or today()
    return [p for p in all_posts() if p.date <= on]


def find_post(slug: str) -> Post | None:
    for p in published_posts():
        if p.slug == slug:
            return p
    return None


# ---------------------------------------------------------------- HTML


def _header() -> str:
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{u}"{cur if u == "/blog" else ""}>{esc(n)}</a>' for u, n in NAV_LINKS)
    return f"""<header class="site-head"><div class="wrap head-inner">
  <a class="brand" href="/" aria-label="domusgrex.ltd home"><img src="/assets/domusgrex-logo.png" alt="domusgrex.ltd" width="571" height="68"></a>
  <nav aria-label="Main">{links}</nav>
</div></header>"""


def _footer() -> str:
    plats = "".join(f'<a href="/platforms/{p["slug"]}">{esc(p["name"])}</a>' for p in PLATFORMS)
    company = "".join(f'<a href="{u}">{esc(n)}</a>' for u, n in NAV_LINKS)
    legal = "".join(f'<a href="{u}">{esc(n)}</a>' for u, n in LEGAL_LINKS)
    return f"""<footer class="site-foot"><div class="wrap">
  <div class="foot-grid">
    <div><img src="/assets/domusgrex-logo.png" alt="domusgrex.ltd" width="571" height="68" class="foot-logo">
      <p>Connecting Ideas. Creating Solutions. A Canadian technology, media and business solutions company.</p>
      <p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
    <nav aria-label="Company"><h2>Company</h2>{company}</nav>
    <nav aria-label="Platforms"><h2>Platforms</h2>{plats}</nav>
    <nav aria-label="Legal"><h2>Legal</h2>{legal}<a href="#ad-choices" data-ad-choices>Ad choices</a></nav>
  </div>
  <p class="foot-legal">© {today().year} domusgrex.ltd. All rights reserved.</p>
</div></footer>"""


def _doc(path: str, meta: dict, body: str, og_type="website", jsonld: list | None = None,
         status: int = 200, indexable: bool = True) -> HTMLResponse:
    extra = [ads_head(serve_ads=indexable and status == 200)] + [_jsonld(j) for j in (jsonld or [])]
    page = f"""<!DOCTYPE html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#002D5B">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{head_tags(path, meta, indexable, og_type=og_type, extra=chr(10).join(extra))}
<link rel="stylesheet" href="/site/blog.css?v=2">
{CONSENT_SCRIPT}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
{_header()}
<main id="main">
{body}
</main>
{_footer()}
</body>
</html>"""
    headers = {"Cache-Control": "public, max-age=300"}
    if not indexable:
        headers["X-Robots-Tag"] = "noindex"
    return HTMLResponse(page, status_code=status, headers=headers)


def _fmt(d: date) -> str:
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def _card(p: Post) -> str:
    tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in p.tags[:3])
    return f"""<article class="post-card">
      <div class="post-meta"><time datetime="{p.date.isoformat()}">{_fmt(p.date)}</time> · {p.minutes} min read</div>
      <h2><a href="{p.url}">{esc(p.title)}</a></h2>
      <p>{esc(p.description)}</p>
      <div class="tags">{tags}</div>
    </article>"""


def _breadcrumbs(items: list[tuple[str, str]]) -> dict:
    base = site_url()
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": base + u}
                                for i, (n, u) in enumerate(items)]}


def blog_index(page: int) -> HTMLResponse:
    posts = published_posts()
    pages = max(1, math.ceil(len(posts) / PER_PAGE))
    if page < 1 or page > pages:
        raise HTTPException(404)
    chunk = posts[(page - 1) * PER_PAGE: page * PER_PAGE]
    path = "/blog" if page == 1 else f"/blog/page/{page}"
    meta = dict(PAGES["/blog"])
    if page > 1:
        meta = {"title": f"Blog, page {page} | domusgrex.ltd",
                "description": f"Page {page} of domusgrex.ltd's practical technology guides for Canadian "
                               "businesses, professionals, learners and creators."}
    nav = []
    if page > 1:
        nav.append(f'<a class="btn" rel="prev" href="{"/blog" if page == 2 else f"/blog/page/{page - 1}"}">← Newer</a>')
    if page < pages:
        nav.append(f'<a class="btn" rel="next" href="/blog/page/{page + 1}">Older →</a>')
    cards = "".join(_card(p) for p in chunk) or '<p class="empty">The first guides are on their way.</p>'
    body = f"""<section class="hero"><div class="wrap">
    <p class="eyebrow">Blog</p>
    <h1>Practical technology,<br><span class="accent">explained plainly.</span></h1>
    <p class="sub">Guides for Canadian small businesses, professionals, learners and creators: digital profiles, hiring local services, team training, scheduling, CRM, privacy and publishing.</p>
  </div></section>
  <section class="list"><div class="wrap">
    <div class="post-grid">{cards}</div>
    {f'<div class="pager">{"".join(nav)}</div>' if nav else ""}
  </div></section>"""
    ld = [{"@context": "https://schema.org", "@type": "Blog", "name": f"{BRAND} Blog",
           "url": site_url() + "/blog", "inLanguage": "en-CA",
           "publisher": {"@type": "Organization", "name": BRAND, "url": site_url() + "/"},
           "blogPost": [{"@type": "BlogPosting", "headline": p.title, "url": site_url() + p.url,
                         "datePublished": p.date.isoformat()} for p in chunk]},
          _breadcrumbs([("Home", "/"), ("Blog", "/blog")])]
    return _doc(path, meta, body, jsonld=ld)


def _related(post: Post, n: int = 3) -> list[Post]:
    others = [p for p in published_posts() if p.slug != post.slug]
    others.sort(key=lambda p: (len(set(p.tags) & set(post.tags)), p.date), reverse=True)
    return others[:n]


def blog_post(slug: str) -> HTMLResponse:
    post = find_post(slug)
    if not post:
        raise HTTPException(404)
    base = site_url()
    toc = ""
    if len(post.toc) >= 3:
        toc = ('<nav class="toc" aria-label="On this page"><p class="toc-h">On this page</p><ol>'
               + "".join(f'<li><a href="#{esc(i)}">{esc(n)}</a></li>' for i, n in post.toc) + "</ol></nav>")
    rel = _related(post)
    rel_html = ""
    if rel:
        rel_html = ('<section class="related"><h2>Keep reading</h2><div class="post-grid">'
                    + "".join(_card(p) for p in rel) + "</div></section>")
    upd = (f' · Updated <time datetime="{post.updated.isoformat()}">{_fmt(post.updated)}</time>'
           if post.updated and post.updated != post.date else "")
    tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in post.tags)
    body = f"""<article class="post">
  <header class="hero post-hero"><div class="wrap narrow">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/blog">Blog</a></nav>
    <h1>{esc(post.title)}</h1>
    <p class="sub">{esc(post.description)}</p>
    <div class="post-meta">By the domusgrex.ltd team · <time datetime="{post.date.isoformat()}">{_fmt(post.date)}</time>{upd} · {post.minutes} min read</div>
  </div></header>
  <div class="wrap narrow body-wrap">
    {toc}
    <div class="prose">
{post.html}
    </div>
    <div class="tags post-tags">{tags}</div>
    <aside class="post-cta">
      <h2>Building something similar?</h2>
      <p>domusgrex.ltd builds practical platforms for profiles, local services, learning, workforce management, customer relationships and creators. See what each one does, or tell us what you need.</p>
      <p class="cta-row"><a class="btn btn-primary" href="/platforms">See our platforms</a> <a class="btn" href="/contact">Contact us</a></p>
    </aside>
    <p class="disclaimer">This article is general information, not legal, tax or professional advice. Rules differ by province and change over time; check the official sources linked above or ask a qualified professional before you act.</p>
    {rel_html}
  </div>
</article>"""
    ld = [{"@context": "https://schema.org", "@type": "BlogPosting",
           "headline": post.title, "description": post.description,
           "datePublished": post.date.isoformat(), "dateModified": post.lastmod.isoformat(),
           "mainEntityOfPage": base + post.url, "url": base + post.url,
           "image": base + "/assets/domusgrex-hero-reference.png", "inLanguage": "en-CA",
           "wordCount": post.words,
           "keywords": ", ".join([post.keyword] + post.tags if post.keyword else post.tags),
           "author": {"@type": "Organization", "name": "domusgrex.ltd team", "url": base + "/about"},
           "publisher": {"@type": "Organization", "name": BRAND, "url": base + "/",
                         "logo": {"@type": "ImageObject", "url": base + "/assets/domusgrex-logo.png"}}},
          _breadcrumbs([("Home", "/"), ("Blog", "/blog"), (post.title, post.url)])]
    full = f"{post.title} | {BRAND}"
    meta = {"title": full if len(full) <= 65 else post.title, "description": post.description}
    return _doc(post.url, meta, body, og_type="article", jsonld=ld)


# ================================================================= XML


def sitemap_xml() -> str:
    base = site_url()
    posts = published_posts()
    newest = posts[0].lastmod.isoformat() if posts else None
    rows = []
    for p in PAGES:
        lm = f"<lastmod>{newest}</lastmod>" if p == "/blog" and newest else ""
        rows.append(f"<url><loc>{base}{p}</loc>{lm}</url>")
    pages = max(1, math.ceil(len(posts) / PER_PAGE))
    for n in range(2, pages + 1):
        rows.append(f"<url><loc>{base}/blog/page/{n}</loc></url>")
    for p in posts:
        rows.append(f"<url><loc>{base}{p.url}</loc><lastmod>{p.lastmod.isoformat()}</lastmod></url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(rows) + "\n</urlset>\n")


def rss_xml() -> str:
    base = site_url()
    posts = published_posts()[:30]

    def rfc822(d: date) -> str:
        return datetime.combine(d, time(7, 0), TZ).strftime("%a, %d %b %Y %H:%M:%S %z")

    items = "".join(f"""
  <item>
    <title>{esc(p.title)}</title>
    <link>{base}{p.url}</link>
    <guid isPermaLink="true">{base}{p.url}</guid>
    <pubDate>{rfc822(p.date)}</pubDate>
    <description>{esc(p.description)}</description>
  </item>""" for p in posts)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>{BRAND} Blog</title>
  <link>{base}/blog</link>
  <atom:link href="{base}/blog/feed.xml" rel="self" type="application/rss+xml"/>
  <description>{esc(PAGES["/blog"]["description"])}</description>
  <language>en-ca</language>{items}
</channel>
</rss>
"""


def robots_txt() -> str:
    # Google's AdSense crawler ignores the "*" group, so it gets its own (same rules).
    rules = "Allow: /\nDisallow: /api/\nDisallow: /admin\n"
    return (f"User-agent: *\n{rules}\nUser-agent: Mediapartners-Google\n{rules}\n"
            f"Sitemap: {site_url()}/sitemap.xml\n")


# ================================================================= routes

router = APIRouter()


@router.api_route("/robots.txt", methods=["GET", "HEAD"], include_in_schema=False)
def robots():
    return PlainTextResponse(robots_txt(), headers={"Cache-Control": "public, max-age=3600"})


@router.api_route("/sitemap.xml", methods=["GET", "HEAD"], include_in_schema=False)
def sitemap():
    return Response(sitemap_xml(), media_type="application/xml", headers={"Cache-Control": "public, max-age=900"})


@router.api_route("/blog/feed.xml", methods=["GET", "HEAD"], include_in_schema=False)
def feed():
    return Response(rss_xml(), media_type="application/rss+xml", headers={"Cache-Control": "public, max-age=900"})


@router.api_route("/blog", methods=["GET", "HEAD"], include_in_schema=False)
def blog():
    return blog_index(1)


@router.api_route("/blog/", methods=["GET", "HEAD"], include_in_schema=False)
def blog_slash():
    return RedirectResponse("/blog", status_code=301)


@router.api_route("/blog/page/{n}", methods=["GET", "HEAD"], include_in_schema=False)
def blog_page(n: str):
    if not n.isdigit():
        raise HTTPException(404)
    if int(n) == 1:
        return RedirectResponse("/blog", status_code=301)
    return blog_index(int(n))


@router.api_route("/blog/{slug}", methods=["GET", "HEAD"], include_in_schema=False)
def blog_article(slug: str):
    if slug != slug.lower() and find_post(slug.lower()):
        return RedirectResponse(f"/blog/{slug.lower()}", status_code=301)
    return blog_post(slug)


@router.api_route("/blog/{slug}/", methods=["GET", "HEAD"], include_in_schema=False)
def blog_article_slash(slug: str):
    if find_post(slug):
        return RedirectResponse(f"/blog/{slug}", status_code=301)
    raise HTTPException(404)
