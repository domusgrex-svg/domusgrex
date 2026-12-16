# DomusGrex migration and redesign

## Context
Migrate the supplied `domusgrex-web-main.zip` from Emergent to Workshop, retain working features, and deliver a modern, dynamic interface with a verified production build. Planning only; source archive is not yet extracted or modified.

Initial findings: project directory is empty. Uploaded archive contains 132 entries, a React frontend using CRA/CRACO and Tailwind, a Python backend (`backend/server.py`), tests/configuration, assets, and Emergent-specific dependencies. Archive is being inspected read-only.

## Scope & Non-Goals
- Audit routes, data flows, authentication, external services, assets, and existing tests before implementation.
- Preserve existing business behavior while replacing platform-specific tooling and redesigning the interface.
- Do not promise zero errors; establish measurable production-build, regression, security, and deployment checks.
- Existing production data migration is not assumed until its source and availability are confirmed.

## Implementation Plan
1. Complete archive audit, especially `backend/server.py`, `backend/requirements.txt`, `frontend/package.json`, `frontend/src/`, deployment configuration, and tests.
2. Define migration details and UI direction based on actual product features.
3. Extract safely in build mode; retain reusable application logic and assets, remove Emergent-only dependencies, and establish Workshop-compatible startup and production deployment.
4. Redesign the interface and resolve audited functional/security issues.
5. Run production and end-to-end verification before handoff.

## Verification
- Production frontend build and backend import/startup checks.
- API tests and browser checks for every preserved core workflow.
- Responsive, accessibility, navigation, error-state, and browser-console checks.
- Verify external integrations and persistent data separately from demonstration fixtures.

## Pending decisions
- User requirements for existing accounts/live data and design constraints; ask after the initial source audit.

## Planning update — confirmed data preservation
The user requires preservation of existing admin accounts and contact submissions and can provide an export or arrange access. This supersedes the initial data-migration assumption above. Do not reset accounts, overwrite the source, or present a fresh database as a completed migration.

### Context: audit findings
- Public routes: `/`, `/platforms`, `/platforms/:slug`, `/about`, `/contact`, `/privacy`, `/terms`, `/accessibility`, and a 404 page; separate `/admin/login` and `/admin` routes.
- Existing reusable content: `frontend/src/data/platforms.js`, eight assets in `frontend/public/assets/`, SEO helper `frontend/src/lib/seo.js`, shared layout/components, legal copy, and portfolio descriptions/statuses.
- `backend/server.py` uses MongoDB/Motor, bcrypt password hashes, JWT authentication in an HttpOnly cookie, login throttling, contact throttling, and contact submissions. Collections referenced include `users`, `contact_submissions`, `login_attempts`, and `contact_rate_limits`.
- API contracts include POST `/api/auth/login`, POST `/api/auth/logout`, GET `/api/auth/me`, POST `/api/contact`, GET `/api/admin/submissions`, and GET `/api/`.
- Frontend API calls in `Contact.js`, `AdminLogin.js`, and `AdminDashboard.js` depend on `REACT_APP_BACKEND_URL`. Authentication currently uses Secure, SameSite=None cookies and configurable CORS; adjust for same-origin deployment with CSRF protection.
- CRA/CRACO and Emergent overlay/visual-edit packages are platform dependencies to remove. Pytest configuration exists, but meaningful automated coverage has not been established by this archive audit.

### Scope & Non-Goals: execution baseline
- Preserve all listed pages, portfolio identities/content, legal content, contact workflow, and protected admin workflow.
- Recommended UI: premium editorial technology studio; warm neutral surfaces, deep ink typography, a restrained brand accent, expressive display typography, generous spacing, crisp portfolio presentation, and purposeful transitions. Retain existing brand assets. Follow accessible, Apple-like clarity without reproducing a generic dashboard template.
- Dynamic behavior means responsive navigation, polished page/section transitions, accessible interactions, and reliable loading/empty/error/success states—not new AI features or additional business functionality.
- Use existing Neon connector `DB4BFAD9D5_DATABASE_URL` as the target, preserving source records through an explicit import. No new database provisioning required. Do not inspect secret values.
- Data access is an external prerequisite, not a reason to block independent UI work. Final migration/cutover remains blocked until source data and verification are available. No domain cutover or publishing without user approval.

### Implementation Plan: concrete changes
1. **Establish baseline in build mode.** Safely extract the supplied archive into the project root, rejecting unsafe paths and excluding `.gitconfig`, secret files, and `.emergent/` runtime material. Inspect full source, `design_guidelines.json`, and existing tests/reports before changing behavior; retain source-content history. Initialize Git if needed, take a baseline commit, and work on a feature branch without pushing.
2. **Replace platform tooling.** Update `frontend/package.json`, replace `frontend/craco.config.js` with `frontend/vite.config.js`, add the Vite entry `frontend/index.html`, and adapt `frontend/src/index.js` as needed. Preserve `@/` aliases and Tailwind tokens in `frontend/tailwind.config.js`; remove Emergent-only scripts/plugins and CRA dependencies after checking references. Replace environment-specific API URLs with same-origin `/api` via a shared `frontend/src/lib/api.js` client. Manage Python dependencies through root `pyproject.toml` and uv rather than parallel uncontrolled manifests.
3. **Preserve persistence and authentication.** Adapt `backend/server.py`; add `backend/database.py` and explicit schema migrations under `backend/migrations/` for users, submissions, and persistent abuse-protection records. Use SQLAlchemy with the configured Neon connector; initialize through app startup/factory, not import-time database calls. Keep API response contracts stable. Preserve original Mongo IDs as unique source identifiers and API IDs where needed. Retain supported bcrypt hashes unchanged; require a secure recovery strategy if the supplied data proves incompatible. Retire unsafe automatic admin seeding, require a securely stored signing secret, invalidate old sessions, protect admin endpoints, implement same-origin CSRF defenses, atomic throttling, strict validation, and appropriate security headers.
4. **Import safely.** Add `backend/data_migration.py` with dry-run validation, transactional batches, idempotent imports, duplicate/conflict reporting, UTC timestamp preservation, and a count/checksum reconciliation report that excludes personal data and hashes. Accept MongoDB Extended JSON or BSON exports after checking the actual export format. Import users and submissions; retain necessary lockout state or apply a conservative transition policy. Store exports outside Git; never log credentials, hashes, or submission bodies. Take a target backup before import and use a final source write freeze/delta pass to prevent missed late submissions. Leave the old site and database intact until cutover is approved.
5. **Redesign all surfaces.** Update `frontend/src/App.js`, `App.css`, global styles, `components/layout/Header.js`, `Footer.js`, `components/motion.js`, `StatusBadge.js`, and pages `Home.js`, `Platforms.js`, `PlatformDetail.js`, `About.js`, `Contact.js`, `AdminLogin.js`, `AdminDashboard.js`, `Legal.js`, and `NotFound.js`. Reuse portfolio data, brand assets, SEO logic, form validation, and suitable existing UI primitives. Preserve legal wording and truthful platform statuses. Provide reduced-motion behavior, keyboard navigation, clear focus, semantic markup, mobile navigation, and non-blocking loading states. Avoid broken placeholder links and claims about unavailable portfolio products.
6. **Production runtime.** Add root `start.sh` with the conditional Workshop devguard and `$APP_PORT` binding. Use a Vite production build served by FastAPI on the same origin, route `/api` before SPA fallback, and ensure missing assets/API endpoints are not returned as HTML. Configure `.workshop/deploy.json` in build mode using the publishing skill when ready; avoid development-only servers in production. Add health/readiness checks that distinguish process health from database readiness.

### Verification: release gates
- Install reproducibly with lockfiles; run lint, backend tests, frontend tests, and `npm run build`. Audit dependencies and fix or explicitly report unresolved findings.
- Add API regression tests under `tests/` for valid/invalid contact submissions, persistence, spam limits, login failures/lockout, successful login, protected access, expiry/logout, CSRF, and database failure handling. Never exercise destructive tests against live data.
- Add browser end-to-end coverage for every public route, portfolio navigation, legal pages, mobile navigation, form validation/success/failure, admin login/submissions/logout, and direct-link refreshes. Check browser console errors, failed network requests, absent assets, and real 404 responses.
- Test at mobile/tablet/desktop sizes, keyboard-only use, reduced motion, contrast, and basic automated accessibility checks. Confirm titles, descriptions, canonical URLs where configured, sitemap/robots behavior, and external links.
- Verify production startup via `start.sh` and HTTP requests against both SPA routes and API health endpoints. Verify persisted records survive process restart.
- Reconcile source/target user and submission counts, source IDs, timestamps, and per-record canonical checksums; test import reruns and rollback on a nonproduction target. Ask the owner to verify existing-account login without revealing their password. Report any unavailable credentials, data access, or hosting prerequisites as blockers rather than claiming completion.
- Handoff must distinguish checks actually passed from checks blocked by access. Zero-error operation cannot be guaranteed; production readiness requires all applicable release gates to pass.

### External prerequisite and approval
Obtain a source MongoDB export through a secure transfer route or configured read-only access. No plaintext passwords or credentials in chat. Ready for user confirmation of the recommended migration/redesign plan; implementation has not begun.

## Approved revision — managed database and authentication
The user approved the redesign/migration plan, requested a new uncomplicated fully configured database, and subsequently confirmed “Database enabled.” The available connector is `domusgrex database` (`DB4BFAD9D5`) with managed Postgres and Neon Auth configuration. No separate new connector identity is visible, so do not claim a distinct database instance has been verified. In build mode confirm the enabled target is the intended new destination before any data import or changes to existing tables; never clear or replace existing records.

This revision supersedes earlier instructions to implement custom users, bcrypt password verification, JWT signing, and custom session handling:
- Use managed Neon Auth with `@neondatabase/neon-js/auth` and a same-origin `/api/neon-auth` proxy; no custom password table, password hashing, or JWT authentication flow.
- Add `frontend/src/lib/auth.js` for the auth client, adapting `AdminLogin.js` and `AdminDashboard.js` to managed sessions. Validate sessions server-side and enforce explicit administrator authorization; a signed-in user is not automatically an administrator. No first-visitor administrative access.
- Configure the database connection, schema migrations, contact-submission storage, necessary abuse-protection records, admin authorization, and health checks during implementation. Use the pooled connection for runtime and direct connection for migrations. Keep initialization in the application factory/lifespan.
- Configure proxy cookie handling correctly, preserving multiple Set-Cookie headers, validating origins, and testing session creation/logout on the app domain. Do not disclose connection strings or auth secret configuration.
- Preserve historical contact submissions and source identity metadata with the planned validated import. Existing admin identity migration must use a supported managed-auth import/recovery mechanism; raw Mongo bcrypt hash reuse is not assumed compatible. If managed auth cannot import credentials, provide secure owner-led account activation/recovery rather than silently discarding accounts or implementing a parallel auth system.
- Existing source export/read-only access remains required for historical data. Independent redesign and managed database preparation can proceed without it, but verified historical migration cannot.

Approval is already recorded; no further broad plan confirmation is needed. Planning mode remains active until switched to build mode. No application files, schema, accounts, or runtime have been changed by this planning session.

