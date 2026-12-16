# domusgrex.ltd — Product Requirements Document

## Original problem statement
"Please use the attached files to create domusgrex.ltd website. if there is any questions regarding auth, use google, apple, or own email to sign in. avoid to many questions and proceed building a full production build. make no mistakes." Plus the master spec: domusgrex-ltd-master-website-spec.md (Phase 1 corporate site). User choices: platforms marked "In development" (will be built next); contact form saves to admin dashboard with admin@domusgrex.ltd; domain domusgrex.ltd on Hostinger to be connected after. User also demanded Awwwards-level craft: kinetic hero, framer-motion, lenis, editorial marquee, parallax.

## Architecture
- Frontend: React (CRA + craco), Tailwind with brand tokens (Outfit display, DM Sans body), framer-motion (masked hero reveal, scroll reveals), lenis smooth scroll, react-router.
- Backend: FastAPI + Motor (MongoDB). JWT auth (httpOnly cookie), bcrypt, brute-force lockout, contact endpoint with honeypot + IP rate limit + min-submit-time + consent recording (timestamp + policy version + fingerprint).
- Single source of truth for the 7 platforms: /app/frontend/src/data/platforms.js (spec 9.3).
- Admin: /admin/login + /admin (inquiries dashboard), seeded admin from env.

## User personas
- Visitor exploring the corporate portfolio (B2B/B2C discovery).
- Prospective customer/partner submitting inquiries (demo, partnership, press, support routing, privacy).
- Site owner/admin reviewing inquiries.

## Core requirements (static)
- Pages: /, /platforms, /platforms/:slug ×7, /about, /contact, /privacy, /terms, /accessibility, custom 404, /admin.
- Brand fidelity: domusgrex.ltd name only (never "Inc."), supplied logo unaltered, strict palette, Outfit/DM Sans.
- Contact form: categories per spec 9.5, consent checkbox unchecked by default, anti-spam (honeypot, rate limit, min-time), consent stored with timestamp + policy version.
- Platform status badges visible; default "in-development"; no dead/# links — disabled "Coming soon" states.
- Legal pages marked "Draft — pending legal review".
- SEO: per-page titles/descriptions, OG tags, Organization JSON-LD, sitemap.xml, robots.txt.

## Implemented (2026-11-06)
- Full Phase 1 site: Home (kinetic masked hero, editorial marquee, platform bento, audiences, workflow, gradient CTA), Platforms index, 7 platform detail pages, About, Contact, 3 legal pages, 404.
- Contact API + MongoDB storage with consent records; admin JWT auth + inquiries dashboard.
- Anti-spam verified: honeypot, 3s min-submit, 5/15min IP rate limit, login brute-force lockout.
- Verified: backend endpoints via curl; contact form end-to-end via browser; admin login + dashboard; layouts at 375/768/1366px; no "Inc." in codebase.

## Implemented (2026-11-06, round 2 — minimalist redesign)
- Full visual redesign in the block.xyz style: white minimalist surfaces, hairline borders instead of cards, huge Outfit display type, editorial platform index lists on Home / Platforms / About.
- Added user-supplied HD platform logos (MyProfile, Mayordomo, eDomo, OpsDomo, DomIQ) — backgrounds keyed to transparent, upscaled; eDomii and rimrod use clean wordmarks pending their artwork.
- Brand palette unchanged (navy/teal/graphite on white + mist); corporate logo unaltered.
- Deployed to production: https://domusgrex-web.emergent.host (first deploy; Hostinger domain connection pending).

## Implemented (2026-11-06, round 3 — logo standardization)
- Platform logos normalized to one height and one left-aligned fixed-width slot (180px) via a shared PlatformMarkSlot component, used on Home, Platforms and About rows; platform detail header logo card also standardized.
- Live site moved to the custom domain https://domusgrex.ltd (Hostinger connected).

## Backlog / next tasks
- P0 (owner-supplied): external URLs + confirmed status for the 7 platforms; contact destination email confirmation; final legal text after review; real About facts; social links.
- P1: connect domusgrex.ltd Hostinger domain after deploy; email notification for new inquiries (Resend or SMTP).
- P1: Phase 2 — platform landing apps, auth, dashboards per spec Section 8.2.
- P2: analytics, sitemap lastmod automation, image AVIF/WebP variants, Lighthouse tuning.
