import { Link } from "react-router-dom";
import { ArrowRight, ArrowUpRight, Eye, Layers, Lock, ShieldCheck } from "lucide-react";
import { Reveal, Stagger, StaggerItem } from "@/components/motion";
import { usePageMeta } from "@/lib/seo";
import { PLATFORMS } from "@/data/platforms";
import { PlatformMarkSlot, StatusBadge } from "@/components/StatusBadge";

const PRINCIPLES = [
  {
    icon: Layers,
    title: "Independent platforms",
    text: "Each product maintains its own identity, operations, registration and billing. Accounts and customer records are never combined across platforms.",
  },
  {
    icon: Lock,
    title: "Opt-in integration",
    text: "Integrations are authenticated and permission-scoped, and only improve the customer experience where the customer authorizes them.",
  },
  {
    icon: ShieldCheck,
    title: "Privacy by design",
    text: "Account security, encryption, role-based access, audit logs, backups and data retention controls — reviewed against Canadian privacy and anti-spam requirements (PIPEDA, applicable provincial laws, CASL).",
  },
  {
    icon: Eye,
    title: "Corporate oversight",
    text: "Corporate governance manages brand standards, privacy, financial reporting, legal review and cross-platform strategy.",
  },
];

const FACTS = [
  { k: "Company", v: "domusgrex.ltd" },
  { k: "Based in", v: "Canada" },
  { k: "Focus", v: "Technology · Media · Business" },
  { k: "Products", v: "Independent by design" },
];

export default function About() {
  usePageMeta("About", "About domusgrex.ltd — a Canadian multi-platform technology, media and business solutions company.");

  return (
    <div className="bg-white pt-[var(--nav-h)]" data-testid="about-page">
      {/* Masthead + facts rail */}
      <section className="wash relative overflow-hidden border-b border-[color:var(--hairline)]">
        <div aria-hidden="true" className="grid-lines pointer-events-none absolute inset-0 opacity-60" />
        <div className="shell relative grid gap-14 py-16 lg:grid-cols-[1.35fr_0.65fr] lg:gap-20 lg:py-24">
          <div>
            <Reveal>
              <p className="eyebrow">About domusgrex.ltd</p>
              <h1 className="display mt-6 max-w-[16ch]">Connecting Ideas. Creating Solutions.</h1>
            </Reveal>
            <Reveal delay={0.08}>
              <div className="mt-9 max-w-[62ch] space-y-5 text-[15.5px] leading-[1.75] text-graphite sm:text-base">
                <p>
                  domusgrex.ltd is a Canadian multi-platform technology, media and business solutions company
                  developing practical digital products for individuals, professionals, businesses and organizations.
                </p>
                <p>
                  The company operates as a discovery and coordination layer for a portfolio of independent platforms.
                  Each product keeps its own identity and operations; selective integrations improve the customer
                  experience without combining independent services.
                </p>
                <p>
                  Platform teams handle support, feedback, security incidents, analytics and product improvements,
                  while corporate oversight manages brand standards, privacy, financial reporting, legal review and
                  cross-platform strategy.
                </p>
              </div>
            </Reveal>
            <Reveal delay={0.14}>
              <div className="mt-10 flex flex-wrap gap-3">
                <Link to="/platforms" data-testid="about-explore-platforms-link" className="btn btn-primary group">
                  Explore the platforms
                  <ArrowRight size={16} aria-hidden="true" className="transition-transform duration-200 group-hover:translate-x-1" />
                </Link>
                <Link to="/contact" data-testid="about-business-inquiry-link" className="btn btn-ghost">
                  Business inquiries
                </Link>
              </div>
            </Reveal>
          </div>

          <Reveal delay={0.1}>
            <div className="lg:sticky lg:top-[calc(var(--nav-h)+2rem)]">
              <div className="rounded-xl border border-[color:var(--hairline)] bg-white/80 p-7 backdrop-blur">
                <p className="eyebrow">Company facts</p>
                <dl className="mt-5 divide-y divide-[color:var(--hairline)]">
                  {FACTS.map((f) => (
                    <div key={f.k} className="flex items-baseline justify-between gap-4 py-3.5">
                      <dt className="font-display text-[11px] font-bold uppercase tracking-[0.12em] text-graphite">{f.k}</dt>
                      <dd className="text-right text-[13.5px] font-medium text-navy">{f.v}</dd>
                    </div>
                  ))}
                </dl>
                <div className="mt-5 rounded-lg bg-midnight px-5 py-4">
                  <p className="font-display text-[10px] font-bold uppercase tracking-[0.16em] text-teal-aqua">Slogan</p>
                  <p className="mt-1.5 font-display text-[15px] font-semibold leading-snug text-white">
                    Connecting Ideas. Creating Solutions.
                  </p>
                </div>
              </div>
            </div>
          </Reveal>
        </div>
      </section>

      {/* Principles */}
      <section className="bg-mist" data-testid="about-principles-section">
        <div className="shell section">
          <Reveal>
            <div className="flex flex-col gap-6 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <p className="eyebrow">Operating principles</p>
                <h2 className="display-sm mt-4 max-w-[24ch]">How the company runs its portfolio.</h2>
              </div>
              <p className="max-w-[34ch] text-[13.5px] leading-relaxed text-graphite sm:pb-2 sm:text-right">
                Four operating rules that hold across every product in the portfolio.
              </p>
            </div>
          </Reveal>

          <Stagger className="mt-12 grid gap-4 md:grid-cols-2" step={0.07}>
            {PRINCIPLES.map((p, i) => (
              <StaggerItem key={p.title} className="h-full">
                <div className="group relative flex h-full flex-col rounded-xl border border-[color:var(--hairline)] bg-white p-8 transition-[box-shadow,transform,border-color] duration-300 hover:-translate-y-1 hover:border-teal/40 hover:shadow-[0_26px_54px_-34px_rgba(0,45,91,0.45)]">
                  <div className="flex items-start justify-between">
                    <span className="flex h-11 w-11 items-center justify-center rounded-lg bg-teal-deep/[0.08] text-teal-deep">
                      <p.icon size={19} aria-hidden="true" />
                    </span>
                    <span className="numeral" aria-hidden="true">{String(i + 1).padStart(2, "0")}</span>
                  </div>
                  <h3 className="mt-7 font-display text-lg font-semibold tracking-[-0.01em] text-navy">{p.title}</h3>
                  <p className="mt-3 text-[13.5px] leading-relaxed text-graphite">{p.text}</p>
                </div>
              </StaggerItem>
            ))}
          </Stagger>
        </div>
      </section>

      {/* Ecosystem */}
      <section className="bg-white" data-testid="about-ecosystem-section">
        <div className="shell section">
          <Reveal>
            <div className="flex flex-col gap-6 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <p className="eyebrow">The ecosystem</p>
                <h2 className="display-sm mt-4 max-w-[26ch]">A growing portfolio, each product with its own identity.</h2>
              </div>
              <Link to="/platforms" className="link-arrow shrink-0 sm:pb-2">
                Full portfolio <ArrowUpRight size={15} aria-hidden="true" />
              </Link>
            </div>
          </Reveal>

          <div className="mt-12 border-t border-[color:var(--hairline)]">
            {PLATFORMS.map((p, i) => (
              <Reveal key={p.slug} delay={Math.min(i * 0.04, 0.22)}>
                <Link
                  to={`/platforms/${p.slug}`}
                  data-testid={`about-platform-${p.slug}-link`}
                  className="group grid grid-cols-[auto_1fr_auto] items-center gap-4 border-b border-[color:var(--hairline)] py-6 transition-colors duration-200 hover:bg-mist/60 sm:grid-cols-[2rem_190px_1fr_auto] sm:gap-8 sm:py-7"
                >
                  <span className="hidden w-8 font-display text-[12px] font-bold tabular-nums text-navy/25 sm:block" aria-hidden="true">
                    {String(i + 1).padStart(2, "0")}
                  </span>
                  <PlatformMarkSlot platform={p} markClass="h-8 sm:h-9" />
                  <div className="min-w-0">
                    <p className="font-display text-[15px] font-semibold text-navy sm:hidden">{p.name}</p>
                    <p className="truncate text-[13px] text-graphite">{p.focus}</p>
                  </div>
                  <div className="flex items-center gap-4">
                    <StatusBadge status={p.status} className="hidden sm:inline-flex" />
                    <span className="flex h-9 w-9 items-center justify-center rounded-full border border-[color:var(--hairline)] text-teal-deep transition-[background-color,transform] duration-200 group-hover:translate-x-0.5 group-hover:bg-white" aria-hidden="true">
                      <ArrowRight size={15} />
                    </span>
                  </div>
                </Link>
              </Reveal>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
