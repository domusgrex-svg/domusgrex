import { useEffect } from "react";
import { useLocation } from "react-router-dom";
import { SITE } from "@/data/platforms";

// The server writes each page's title/description/canonical (backend/site.py) and embeds the
// same table as JSON, so client-side navigation shows exactly what crawlers see.
let SERVER = null;
function serverPages() {
  if (SERVER) return SERVER;
  try {
    SERVER = JSON.parse(document.getElementById("seo-pages")?.textContent || "{}");
  } catch {
    SERVER = {};
  }
  return SERVER;
}

function setMeta(selector, attr, value, create) {
  let tag = document.head.querySelector(selector);
  if (!tag && create) {
    tag = document.createElement(create.tag);
    Object.entries(create.attrs).forEach(([k, v]) => tag.setAttribute(k, v));
    document.head.appendChild(tag);
  }
  if (tag) tag.setAttribute(attr, value);
}

export function usePageMeta(title, description) {
  const { pathname } = useLocation();
  useEffect(() => {
    const path = pathname.replace(/\/+$/, "") || "/";
    const { pages = {}, base = SITE.domain, noAds = [] } = serverPages();
    // Forms and legal text carry no ads: pause requests there, also when reached from inside the app.
    if (window.adsbygoogle) window.adsbygoogle.pauseAdRequests = noAds.includes(path) ? 1 : 0;
    const known = pages[path];
    const fullTitle = known?.title || (title ? `${title} | ${SITE.name}` : `${SITE.name} | ${SITE.headline}`);
    const desc = known?.description || description || SITE.tagline;
    document.title = fullTitle;
    setMeta('meta[name="description"]', "content", desc, { tag: "meta", attrs: { name: "description" } });
    setMeta('meta[property="og:title"]', "content", fullTitle);
    setMeta('meta[property="og:description"]', "content", desc);
    if (known) {
      setMeta('link[rel="canonical"]', "href", `${base}${path}`, { tag: "link", attrs: { rel: "canonical" } });
      setMeta('meta[property="og:url"]', "content", `${base}${path}`);
    }
  }, [pathname, title, description]);
}

export function ScrollToTop() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [pathname]);
  return null;
}
