import { Link } from "react-router-dom";
import { Mail } from "lucide-react";
import { SITE, PLATFORMS } from "@/data/platforms";

const slugify = (label) => label.toLowerCase().replace(/\s+/g, "-");

export default function Footer() {
  return (
    <footer className="bg-midnight text-white" data-testid="site-footer">
      <div className="shell">
        <div className="grid gap-10 py-12 md:grid-cols-2 lg:grid-cols-[1.5fr_1fr_1fr_0.9fr]">
          <div>
            <div className="inline-flex items-center rounded-lg bg-white px-3 py-2.5">
              <img src="/assets/domusgrex-logo.png" alt="domusgrex.ltd logo" width="571" height="68" className="h-[26px] w-auto" />
            </div>
            <p className="mt-6 max-w-[34ch] text-sm leading-relaxed text-white/70">
              {SITE.tagline} A Canadian multi-platform technology, media and business solutions company.
            </p>
            <a
              href={`mailto:${SITE.email}`}
              data-testid="footer-email-link"
              className="mt-5 inline-flex min-h-[40px] items-center gap-2 text-sm text-white/75 transition-colors hover:text-white"
            >
              <Mail size={15} aria-hidden="true" />
              {SITE.email}
            </a>
          </div>

          <nav aria-label="Company">
            <h2 className="font-display text-xs font-semibold text-white">Company</h2>
            <ul className="mt-5 space-y-1">
              {[
                { to: "/", label: "Home" },
                { to: "/platforms", label: "Our Platforms" },
                { to: "/blog", label: "Blog" },
                { to: "/about", label: "About" },
                { to: "/contact", label: "Contact" },
              ].map((l) => (
                <li key={l.to}>
                  <Link
                    to={l.to}
                    data-testid={`footer-${slugify(l.label)}-link`}
                    className="inline-flex min-h-[32px] items-center text-sm text-white/65 transition-colors hover:text-white"
                  >
                    {l.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>

          <nav aria-label="Platforms">
            <h2 className="font-display text-xs font-semibold text-white">Platforms</h2>
            <ul className="mt-5 grid grid-cols-2 gap-x-4 gap-y-1 lg:grid-cols-1">
              {PLATFORMS.map((p) => (
                <li key={p.slug}>
                  <Link
                    to={`/platforms/${p.slug}`}
                    data-testid={`footer-platform-${p.slug}-link`}
                    className="inline-flex min-h-[30px] items-center text-sm text-white/65 transition-colors hover:text-white"
                  >
                    {p.name}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>

          <nav aria-label="Legal">
            <h2 className="font-display text-xs font-semibold text-white">Legal</h2>
            <ul className="mt-5 space-y-1">
              {[
                { to: "/privacy", label: "Privacy Policy" },
                { to: "/terms", label: "Terms of Use" },
                { to: "/accessibility", label: "Accessibility" },
              ].map((l) => (
                <li key={l.to}>
                  <Link
                    to={l.to}
                    data-testid={`footer-${slugify(l.label)}-link`}
                    className="inline-flex min-h-[32px] items-center text-sm text-white/65 transition-colors hover:text-white"
                  >
                    {l.label}
                  </Link>
                </li>
              ))}
              <li>
                <a
                  href="#ad-choices"
                  data-ad-choices=""
                  data-testid="footer-ad-choices-link"
                  className="inline-flex min-h-[32px] items-center text-sm text-white/65 transition-colors hover:text-white"
                >
                  Ad choices
                </a>
              </li>
            </ul>
            <p className="mt-6 max-w-[26ch] text-xs leading-relaxed text-white/65">
              Legal pages are drafts pending legal review. Social links will appear here as official channels are maintained.
            </p>
          </nav>
        </div>

        <div className="flex flex-col gap-3 border-t border-white/15 py-6 text-xs text-white/55 sm:flex-row sm:items-center sm:justify-between">
          <p data-testid="footer-copyright">© {new Date().getFullYear()} domusgrex.ltd. All rights reserved.</p>
          <p>Canada · Technology, Media &amp; Business Solutions</p>
        </div>
      </div>
    </footer>
  );
}
