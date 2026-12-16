#!/usr/bin/env node
/**
 * Daily SEO monitor (marketing/seo/kpi-checklist.md). No dependencies.
 *
 *   node scripts/seo-daily.mjs [baseUrl] [--commit]
 *
 * 1. Crawls robots.txt, sitemap.xml and every URL: status, response time, title, description, canonical,
 *    noindex, H1 count, JSON-LD. Checks that every post in content/blog/*.md whose date (Toronto) has come
 *    is in the sitemap, and checks every link found on the crawled pages for 4xx/5xx (broken links).
 * 2. If GSC_KEY_FILE points to a Google service-account JSON key with read access to the Search Console
 *    property (GSC_SITE, default https://domusgrex.ltd/), pulls clicks, impressions, CTR, average position,
 *    top queries/pages and the ranks of the TRACKED keywords.
 * 3. Writes marketing/seo/reports/YYYY-MM-DD.md and appends a row to marketing/seo/kpi-log.csv.
 *    With --commit it commits and pushes only those two files.
 */
import { createSign } from "node:crypto";
import { readFileSync, writeFileSync, existsSync, mkdirSync, readdirSync } from "node:fs";
import { execFileSync } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const COMMIT = args.includes("--commit");
const BASE = (args.find((a) => /^https?:\/\//.test(a)) ?? "https://domusgrex.ltd").replace(/\/$/, "");
const OUT_DIR = path.join(ROOT, "marketing", "seo");
const today = new Date().toISOString().slice(0, 10);

/** Keywords from the 30-day plan whose Google rank we follow (lowercase, exact query match). */
const TRACKED = [
  "domusgrex",
  "domusgrex.ltd",
  "digital business card",
  "nfc vs qr code business card",
  "employee vs independent contractor canada",
  "how to choose a contractor",
  "what is a learning management system",
  "employee training plan template",
  "microlearning",
  "what is a crm",
  "crm for small business canada",
  "casl compliance",
  "pipeda small business",
  "how to publish a short story online",
  "privacy policy for small business website",
  "small business cybersecurity canada",
  "sales pipeline stages",
  "new employee onboarding checklist",
  "free online courses with certificates canada",
  "website accessibility small business ontario",
]

// ---------- crawl ----------
async function get(url, method = "GET") {
  const t0 = performance.now();
  try {
    const res = await fetch(url, { method, redirect: "manual", headers: { "user-agent": "DomusGrex-SEO-Monitor/1.0 (+https://domusgrex.ltd)" }, signal: AbortSignal.timeout(25_000) });
    const body = method === "GET" && ((res.headers.get("content-type") ?? "").includes("text") || url.endsWith(".xml")) ? await res.text() : "";
    return { status: res.status, ms: Math.round(performance.now() - t0), body, location: res.headers.get("location") };
  } catch (e) {
    return { status: 0, ms: Math.round(performance.now() - t0), body: "", error: String(e?.message ?? e) };
  }
}

const pick = (re, s) => (s.match(re)?.[1] ?? "").trim();
const decode = (s) => s.replace(/&amp;/g, "&").replace(/&#x27;|&#39;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, "<").replace(/&gt;/g, ">");

function inspect(url, r, expected = url) {
  const h = r.body;
  const title = decode(pick(/<title[^>]*>([^<]*)<\/title>/i, h));
  const desc = decode(pick(/<meta[^>]+name="description"[^>]+content="([^"]*)"/i, h));
  const canonical = pick(/<link[^>]+rel="canonical"[^>]+href="([^"]*)"/i, h);
  const noindex = /<meta[^>]+name="robots"[^>]+content="[^"]*noindex/i.test(h);
  const h1 = (h.match(/<h1[\s>]/gi) ?? []).length;
  const ld = (h.match(/application\/ld\+json/gi) ?? []).length;
  const issues = [];
  if (r.status !== 200) issues.push(`HTTP ${r.status || r.error}`);
  else {
    if (!title) issues.push("no <title>");
    if (!desc) issues.push("no meta description");
    if (!canonical) issues.push("no canonical");
    else if (canonical.replace(/\/$/, "") !== expected.replace(/\/$/, "")) issues.push(`canonical points elsewhere (${canonical})`);
    if (noindex) issues.push("noindex on a sitemap URL");
    if (h1 === 0) issues.push("no H1");
  }
  const notes = [];
  if (title.length > 65) notes.push(`title ${title.length} chars`);
  if (desc && (desc.length < 70 || desc.length > 170)) notes.push(`description ${desc.length} chars`);
  return { url, status: r.status, ms: r.ms, title, desc, h1, ld, issues, notes };
}

async function pool(items, n, fn) {
  const out = new Array(items.length);
  let i = 0;
  await Promise.all(Array.from({ length: n }, async () => { while (i < items.length) { const k = i++; out[k] = await fn(items[k]); } }));
  return out;
}

/** Posts whose publish date (America/Toronto) has come, from content/blog/*.md front matter. */
function duePosts() {
  const dir = path.join(ROOT, "content", "blog");
  const todayTO = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Toronto" }).format(new Date()); // YYYY-MM-DD
  const due = [];
  for (const f of readdirSync(dir).filter((f) => f.endsWith(".md")).sort()) {
    const fm = readFileSync(path.join(dir, f), "utf8").replace(/\r\n/g, "\n").match(/^---\n([\s\S]*?)\n---/);
    const date = fm?.[1].match(/^date:\s*(\d{4}-\d{2}-\d{2})/m)?.[1];
    if (date && date <= todayTO) due.push({ slug: f.replace(/\.md$/, ""), at: Date.parse(date), publishedAt: date });
  }
  return due;
}

/** Every distinct link on the crawled pages (internal + outbound), checked once. */
async function checkLinks(pages) {
  const links = new Map(); // url -> first page it was seen on
  for (const p of pages) {
    for (const m of p.body.matchAll(/<a\s[^>]*href="([^"#]+)/gi)) {
      let u;
      try { u = new URL(decode(m[1]), p.url); } catch { continue; }
      if (!/^https?:$/.test(u.protocol)) continue;
      if (u.origin === new URL(BASE).origin && /^\/(admin|api)(\/|$)/.test(u.pathname)) continue;
      if (!links.has(u.href)) links.set(u.href, p.url);
    }
  }
  const checked = await pool([...links.keys()], 6, async (u) => {
    let r = await get(u, "HEAD");
    if (r.status === 405 || r.status === 403 || r.status === 0) r = await get(u);
    if (r.status >= 300 && r.status < 400 && r.location) r = await get(new URL(r.location, u).href); // one redirect hop
    return { url: u, from: links.get(u), status: r.status, error: r.error };
  });
  // Sites that refuse bots (no answer, 401/403, 429) are listed as "unreachable", not broken: check those by hand.
  const blocked = (c) => c.status === 0 || c.status === 401 || c.status === 403 || c.status === 429;
  return { total: links.size, broken: checked.filter((c) => c.status >= 400 && !blocked(c)), unreachable: checked.filter(blocked) };
}

// ---------- Search Console ----------
async function gscToken(keyFile) {
  const key = JSON.parse(readFileSync(keyFile, "utf8"));
  const b64 = (o) => Buffer.from(typeof o === "string" ? o : JSON.stringify(o)).toString("base64url");
  const iat = Math.floor(Date.now() / 1000);
  const unsigned = `${b64({ alg: "RS256", typ: "JWT" })}.${b64({ iss: key.client_email, scope: "https://www.googleapis.com/auth/webmasters.readonly", aud: "https://oauth2.googleapis.com/token", iat, exp: iat + 3600 })}`;
  const sig = createSign("RSA-SHA256").update(unsigned).sign(key.private_key).toString("base64url");
  const res = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer", assertion: `${unsigned}.${sig}` }),
  });
  if (!res.ok) throw new Error(`token: ${res.status} ${await res.text()}`);
  return (await res.json()).access_token;
}

const dayStr = (offset) => new Date(Date.now() - offset * 86_400_000).toISOString().slice(0, 10);

async function gsc() {
  const keyFile = process.env.GSC_KEY_FILE;
  if (!keyFile) return { skipped: "GSC_KEY_FILE not set (see kpi-checklist.md section 5)" };
  if (!existsSync(keyFile)) return { skipped: `GSC_KEY_FILE not found: ${keyFile}` };
  const site = process.env.GSC_SITE ?? "https://domusgrex.ltd/";
  const token = await gscToken(keyFile);
  const q = async (body) => {
    const res = await fetch(`https://www.googleapis.com/webmasters/v3/sites/${encodeURIComponent(site)}/searchAnalytics/query`, {
      method: "POST",
      headers: { authorization: `Bearer ${token}`, "content-type": "application/json" },
      body: JSON.stringify({ type: "web", dataState: "all", ...body }),
    });
    if (!res.ok) throw new Error(`searchAnalytics: ${res.status} ${await res.text()}`);
    return (await res.json()).rows ?? [];
  };
  const total = async (from, to) => {
    const [r] = await q({ startDate: from, endDate: to });
    return r ? { clicks: r.clicks, impressions: r.impressions, ctr: r.ctr, position: r.position } : { clicks: 0, impressions: 0, ctr: 0, position: null };
  };
  const end = dayStr(3); // Search Console data lags 2–3 days
  const [day, d7, prev7, d28] = await Promise.all([
    total(end, end),
    total(dayStr(9), end),
    total(dayStr(16), dayStr(10)),
    total(dayStr(30), end),
  ]);
  const [queries, pages, allQ7] = await Promise.all([
    q({ startDate: dayStr(30), endDate: end, dimensions: ["query"], rowLimit: 25 }),
    q({ startDate: dayStr(30), endDate: end, dimensions: ["page"], rowLimit: 15 }),
    q({ startDate: dayStr(9), endDate: end, dimensions: ["query"], rowLimit: 5000 }),
  ]);
  const byQuery = new Map(allQ7.map((r) => [r.keys[0].toLowerCase(), r]));
  const tracked = TRACKED.map((k) => ({ keyword: k, row: byQuery.get(k) }));
  const striking = allQ7.filter((r) => r.position >= 8 && r.position <= 20 && r.impressions >= 5).sort((a, b) => b.impressions - a.impressions).slice(0, 10);
  const lowCtr = pages.filter((r) => r.impressions >= 100 && r.ctr < 0.01);
  return { site, end, day, d7, prev7, d28, queries, pages, tracked, striking, lowCtr };
}

// ---------- report ----------
const pct = (x) => (x == null ? "" : `${(x * 100).toFixed(2)}%`);
const pos = (x) => (x == null ? "" : x.toFixed(1));
const median = (a) => { const s = [...a].sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : 0; };
const change = (a, b) => (b ? `${a >= b ? "+" : ""}${(((a - b) / b) * 100).toFixed(0)}%` : "n/a");

async function main() {
  const [robots, sitemap] = await Promise.all([get(`${BASE}/robots.txt`), get(`${BASE}/sitemap.xml`)]);
  let urls = [...sitemap.body.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1].trim());
  if (/<sitemapindex/i.test(sitemap.body)) {
    const children = await Promise.all(urls.map((u) => get(u)));
    urls = children.flatMap((c) => [...c.body.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1].trim()));
  }
  // Fetch from BASE even if the sitemap names another origin (staging checks); canonicals must still equal the sitemap URL.
  const toBase = (u) => u.replace(/^https?:\/\/[^/]+/, BASE);
  const raw = await pool(urls, 6, async (u) => ({ url: toBase(u), loc: u, r: await get(toBase(u)) }));
  const pages = raw.map(({ url, loc, r }) => inspect(url, r, loc));
  const linkCheck = await checkLinks(raw.map(({ url, r }) => ({ url, body: r.body })));
  const withIssues = pages.filter((p) => p.issues.length);
  const ms = pages.filter((p) => p.status === 200).map((p) => p.ms);
  const due = duePosts();
  const missingPosts = due.filter((p) => !urls.some((u) => u.endsWith(`/blog/${p.slug}`)));
  const latest = [...due].sort((a, b) => b.at - a.at)[0];

  let g;
  try { g = await gsc(); } catch (e) { g = { error: String(e?.message ?? e) }; }

  const L = [];
  L.push(`# SEO daily report: ${today}`, "", `Site: ${BASE} · generated ${new Date().toISOString()} by scripts/seo-daily.mjs`, "");
  L.push("## Search performance (Google Search Console)", "");
  if (g.skipped || g.error) L.push(`Not available: ${g.skipped ?? g.error}`, "");
  else {
    L.push(`Latest complete day: ${g.end} (data lags ~3 days).`, "");
    L.push("| Window | Clicks | Impressions | CTR | Avg position |", "|---|---|---|---|---|");
    L.push(`| ${g.end} | ${g.day.clicks} | ${g.day.impressions} | ${pct(g.day.ctr)} | ${pos(g.day.position)} |`);
    L.push(`| Last 7 days | ${g.d7.clicks} (${change(g.d7.clicks, g.prev7.clicks)} wk/wk) | ${g.d7.impressions} (${change(g.d7.impressions, g.prev7.impressions)} wk/wk) | ${pct(g.d7.ctr)} | ${pos(g.d7.position)} |`);
    L.push(`| Last 28 days | ${g.d28.clicks} | ${g.d28.impressions} | ${pct(g.d28.ctr)} | ${pos(g.d28.position)} |`, "");
    L.push("### Tracked keywords (last 7 days)", "", "| Keyword | Position | Impressions | Clicks |", "|---|---|---|---|");
    for (const t of g.tracked) L.push(`| ${t.keyword} | ${t.row ? pos(t.row.position) : "not ranking"} | ${t.row?.impressions ?? 0} | ${t.row?.clicks ?? 0} |`);
    L.push("", "### Top queries (28 days)", "", "| Query | Clicks | Impressions | CTR | Position |", "|---|---|---|---|---|");
    for (const r of g.queries) L.push(`| ${r.keys[0]} | ${r.clicks} | ${r.impressions} | ${pct(r.ctr)} | ${pos(r.position)} |`);
    L.push("", "### Top pages (28 days)", "", "| Page | Clicks | Impressions | CTR | Position |", "|---|---|---|---|---|");
    for (const r of g.pages) L.push(`| ${r.keys[0].replace(BASE, "")} | ${r.clicks} | ${r.impressions} | ${pct(r.ctr)} | ${pos(r.position)} |`);
    L.push("", "### To act on", "");
    L.push(...(g.striking.length ? g.striking.map((r) => `- Striking distance: "${r.keys[0]}" at ${pos(r.position)} (${r.impressions} impressions). Strengthen the page that ranks.`) : ["- No striking-distance queries yet."]));
    L.push(...g.lowCtr.map((r) => `- Low CTR: ${r.keys[0]} (${r.impressions} impressions, ${pct(r.ctr)}). Rewrite title/description.`));
    L.push("");
  }
  L.push("## Site health (crawl)", "");
  L.push(`- robots.txt: HTTP ${robots.status}${/sitemap:/i.test(robots.body) ? ", lists the sitemap" : ", **no Sitemap line**"}`);
  L.push(`- sitemap.xml: HTTP ${sitemap.status}, ${urls.length} URLs`);
  L.push(`- Pages answering 200: ${pages.filter((p) => p.status === 200).length}/${pages.length}`);
  L.push(`- Median response: ${median(ms)} ms (slowest: ${Math.max(0, ...ms)} ms)`);
  L.push(`- Pages with indexability issues: ${withIssues.length}`);
  L.push(`- Articles due: ${due.length}; missing from sitemap: ${missingPosts.length ? missingPosts.map((p) => p.slug).join(", ") : "none"}`);
  L.push(`- Links checked: ${linkCheck.total}; broken: ${linkCheck.broken.length}; unreachable from the monitor (bot-blocked, check by hand): ${linkCheck.unreachable.length ? linkCheck.unreachable.map((u) => u.url).join(", ") : "none"}`);
  if (latest) L.push(`- Newest article due: ${latest.slug} (${latest.publishedAt})`);
  L.push("");
  if (linkCheck.broken.length) {
    L.push("### Broken links", "", "| Link | Status | Found on |", "|---|---|---|");
    for (const b of linkCheck.broken) L.push(`| ${b.url} | ${b.status || b.error} | ${b.from.replace(BASE, "") || "/"} |`);
    L.push("");
  }
  if (withIssues.length) {
    L.push("### Issues", "", "| URL | Issues |", "|---|---|");
    for (const p of withIssues) L.push(`| ${p.url.replace(BASE, "") || "/"} | ${p.issues.join("; ")} |`);
    L.push("");
  }
  const noted = pages.filter((p) => p.notes.length);
  if (noted.length) {
    L.push(`### Notes (not errors): ${noted.length} pages with long titles or unusual description lengths`, "");
    for (const p of noted.slice(0, 15)) L.push(`- ${p.url.replace(BASE, "") || "/"}: ${p.notes.join(", ")}`);
    L.push("");
  }
  L.push("Manual weekly/monthly checks: see marketing/seo/kpi-checklist.md.", "");

  mkdirSync(path.join(OUT_DIR, "reports"), { recursive: true });
  const reportPath = path.join(OUT_DIR, "reports", `${today}.md`);
  writeFileSync(reportPath, L.join("\n"), "utf8");

  const csvPath = path.join(OUT_DIR, "kpi-log.csv");
  const header = "date,gsc_day,clicks_day,impressions_day,ctr_day,position_day,clicks_7d,impressions_7d,ctr_7d,position_7d,clicks_28d,impressions_28d,tracked_top10,tracked_top50,sitemap_urls,pages_ok,pages_with_issues,median_ms,articles_live,articles_missing,links_checked,links_broken\n";
  if (!existsSync(csvPath)) writeFileSync(csvPath, header, "utf8");
  const ok = !g.skipped && !g.error;
  const tTop = (n) => (ok ? g.tracked.filter((t) => t.row && t.row.position <= n).length : "");
  const row = [
    today, ok ? g.end : "", ok ? g.day.clicks : "", ok ? g.day.impressions : "", ok ? g.day.ctr.toFixed(4) : "", ok ? pos(g.day.position) : "",
    ok ? g.d7.clicks : "", ok ? g.d7.impressions : "", ok ? g.d7.ctr.toFixed(4) : "", ok ? pos(g.d7.position) : "",
    ok ? g.d28.clicks : "", ok ? g.d28.impressions : "", tTop(10), tTop(50),
    urls.length, pages.filter((p) => p.status === 200).length, withIssues.length, median(ms), due.length - missingPosts.length, missingPosts.length,
    linkCheck.total, linkCheck.broken.length,
  ];
  const existing = readFileSync(csvPath, "utf8").split("\n").filter((l) => l && !l.startsWith(`${today},`));
  writeFileSync(csvPath, [...existing, row.join(",")].join("\n") + "\n", "utf8");

  console.log(L.slice(0, 40).join("\n"));
  console.log(`\nReport: ${path.relative(ROOT, reportPath)}`);

  if (COMMIT) {
    const git = (...a) => execFileSync("git", a, { cwd: ROOT, encoding: "utf8" });
    const rel = [path.relative(ROOT, reportPath), path.relative(ROOT, csvPath)].map((p) => p.split(path.sep).join("/"));
    git("add", "--", ...rel);
    if (git("diff", "--cached", "--name-only", "--", ...rel).trim()) {
      git("commit", "-m", `SEO daily report ${today}`, "--", ...rel);
      try { git("push"); console.log("Committed and pushed."); } catch (e) { console.error(`Push failed: ${e.message}`); process.exitCode = 1; }
    }
  }
  if (withIssues.length || missingPosts.length || linkCheck.broken.length) process.exitCode = 2;
}

main().catch((e) => { console.error(e); process.exit(1); });
