"""Save the rendered HTML of each public page so the server can send it in the first response.

Search and AdSense crawlers then read the whole page without running JavaScript; in the browser the
React app renders the same page over it. The Deploy workflow runs this after every deploy and commits
content/prerender/ when a page changed. By hand:

    python scripts/prerender.py                      # renders https://domusgrex.ltd
    python scripts/prerender.py http://localhost:8094

Needs Playwright with Chromium (pip install playwright && python -m playwright install chromium).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from backend.site import PAGES  # noqa: E402

OUT = ROOT / "content" / "prerender"
PATHS = [p for p in PAGES if p != "/blog"]
BLOCK = re.compile(r"googlesyndication|doubleclick|googleadservices|adtrafficquality|fundingchoices|google-analytics")


def name_for(path: str) -> str:
    return "index" if path == "/" else path.strip("/").replace("/", "__")


def clean(html: str) -> str:
    html = re.sub(r"(?is)<script\b.*?</script>", "", html)
    html = re.sub(r"(?is)<ins\b[^>]*adsbygoogle.*?</ins>", "", html)
    # entrance animations: show content in its final state
    html = re.sub(r'\sstyle="[^"]*opacity:\s*0[^"]*"', "", html)
    return html.strip() + "\n"


def main(base: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
        ctx.route(BLOCK, lambda r: r.abort())
        page = ctx.new_page()
        for path in PATHS:
            page.goto(base.rstrip("/") + path, wait_until="networkidle")
            # React has replaced the server copy once .prerender is gone
            page.wait_for_function("!document.querySelector('#root .prerender') && document.querySelector('#root h1')")
            for y in range(0, 20000, 700):  # trigger scroll reveals
                page.evaluate(f"window.scrollTo(0, {y})")
                page.wait_for_timeout(60)
            page.wait_for_timeout(800)
            html = clean(page.eval_on_selector("#root", "el => el.innerHTML"))
            h1s = len(re.findall(r"<h1\b", html))
            if h1s != 1:
                raise SystemExit(f"{path}: expected one <h1>, found {h1s}")
            (OUT / f"{name_for(path)}.html").write_text(html, encoding="utf-8", newline="\n")
            print(f"saved {path} ({len(html):,} bytes)")
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "https://domusgrex.ltd")
