import { Link, useParams } from "react-router-dom";
import { ArrowUpRight, Check, ChevronRight, Minus } from "lucide-react";
import { getPlatform, PLATFORMS } from "@/data/platforms";
import { Reveal, Stagger, StaggerItem } from "@/components/motion";
import { StatusBadge, VisitButton, PlatformMark } from "@/components/StatusBadge";
import { usePageMeta } from "@/lib/seo";
import NotFound from "@/pages/NotFound";

export default function PlatformDetail() {
  const { slug } = useParams();
  const platform = getPlatform(slug);

  usePageMeta(
    platform ? platform.name : "Platform",
    platform ? `${platform.name} — ${platform.focus}. A domusgrex.ltd platform.` : undefined,
  );

  if (!platform) return <NotFound />;

  const others = PLATFORMS.filter((p) => p.slug !== platform.slug);

  return (
    <div className="bg-white pt-[var(--nav-h)]" data-testid={`platform-detail-${platform.slug}`}>
      {/* Masthead */}
      <section className="relative overflow-hidden bg-midnight text-white">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 opacity-80"
          style={{
            backgroundImage:
              "radial-gradient(70% 90% at 92% 0%, rgba(108,196,210,0.24) 0%, rgba(1,44,67,0) 58%), radial-gradient(60% 80% at 0% 100%, rgba(0,98,116,0.45) 0%, rgba(1,44,67,0) 62%)",
          }}
        />
        <div className="shell relative py-12 lg:py-16">
          <nav aria-label="Breadcrumb" className="text-[12.5px] text-white/60">
            <ol className="flex flex-wrap items-center gap-1.5">
              <li><Link to="/" data-testid="breadcrumb-home-link" className="transition-colors hover:text-teal-aqua">Home</Link></li>
              <li aria-hidden="true"><ChevronRight size={13} /></li>
              <li><Link to="/platforms" data-testid="breadcrumb-platforms-link" className="transition-colors hover:text-teal-aqua">Our Platforms</Link></li>
              <li aria-hidden="true"><ChevronRight size={13} /></li>
              <li aria-current="page" className="text-teal-aqua">{platform.name}</li>
            </ol>
          </nav>

          <div className="mt-10 flex flex-wrap items-end gap-x-8 gap-y-6">
            <div className="flex h-[84px] w-[196px] items-center justify-start rounded-xl bg-white px-6 shadow-[0_20px_50px_-30px_rgba(0,0,0,0.7)]">
              <PlatformMark platform={platform} markClass="h-11" />
            </div>
            <div>
              <h1 className="font-display text-[clamp(2rem,4.5vw,3.35rem)] font-bold leading-[1.04] tracking-[-0.03em]">{platform.name}</h1>
              <p className="mt-2 font-display text-[11.5px] font-bold uppercase tracking-[0.18em] text-teal-aqua">{platform.focus}</p>
            </div>
            <StatusBadge status={platform.status} className="!border-white/25 !bg-white/10 !text-white sm:mb-2 sm:ml-auto" />
          </div>

          <p className="mt-8 max-w-[64ch] text-[15px] leading-relaxed text-white/78 sm:text-base">{platform.description}</p>

          <div className="mt-9 flex flex-wrap items-center gap-4">
            <VisitButton platform={platform} className={platform.externalUrl ? "" : "!border-white/25 !bg-transparent !text-white/85"} />
            {!platform.externalUrl && (
              <p className="text-[13px] text-white/55">
                Opens at its own address when it launches.{" "}
                <Link
                  to="/contact"
                  data-testid={`${platform.slug}-notify-link`}
                  className="font-semibold text-teal-aqua underline-offset-4 hover:underline"
                >
                  Request a demonstration
                </Link>
              </p>
            )}
          </div>
        </div>
      </section>

      {/* Body */}
      <section className="shell py-16 lg:py-20">
        <div className="grid gap-14 lg:grid-cols-[1.55fr_1fr] lg:gap-16">
          <div className="min-w-0 space-y-14">
            <Reveal>
              <div>
                <div className="flex items-center gap-3">
                  <span className="numeral">01</span>
                  <span className="h-px flex-1 bg-[color:var(--hairline)]" aria-hidden="true" />
                </div>
                <h2 className="mt-5 font-display text-[clamp(1.35rem,2.4vw,1.85rem)] font-bold tracking-[-0.02em] text-navy">Who it serves</h2>
                <p className="mt-4 max-w-[64ch] text-[15px] leading-relaxed text-graphite">{platform.audience}</p>
              </div>
            </Reveal>

            <Reveal>
              <div>
                <div className="flex items-center gap-3">
                  <span className="numeral">02</span>
                  <span className="h-px flex-1 bg-[color:var(--hairline)]" aria-hidden="true" />
                </div>
                <h2 className="mt-5 font-display text-[clamp(1.35rem,2.4vw,1.85rem)] font-bold tracking-[-0.02em] text-navy">Key features</h2>
                <ul className="mt-6 grid gap-px overflow-hidden rounded-xl border border-[color:var(--hairline)] bg-[color:var(--hairline)] sm:grid-cols-2">
                  {platform.keyFeatures.map((f) => (
                    <li key={f} className="flex items-start gap-3 bg-white p-5">
                      <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-teal-deep/10" aria-hidden="true">
                        <Check size={12} className="text-teal-deep" strokeWidth={3} />
                      </span>
                      <span className="text-[13.5px] leading-relaxed text-navy">{f}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </Reveal>

            <Reveal>
              <div>
                <div className="flex items-center gap-3">
                  <span className="numeral">03</span>
                  <span className="h-px flex-1 bg-[color:var(--hairline)]" aria-hidden="true" />
                </div>
                <h2 className="mt-5 font-display text-[clamp(1.35rem,2.4vw,1.85rem)] font-bold tracking-[-0.02em] text-navy">How it works</h2>
                <ol className="mt-6 divide-y divide-[color:var(--hairline)] border-y border-[color:var(--hairline)]">
                  {platform.howItWorks.map((step, i) => (
                    <li key={step} className="group flex items-baseline gap-5 py-5 transition-colors hover:bg-mist/50">
                      <span aria-hidden="true" className="font-display text-[13px] font-bold tabular-nums tracking-[0.08em] text-teal-deep/60 transition-colors group-hover:text-teal-deep">
                        {String(i + 1).padStart(2, "0")}
                      </span>
                      <p className="text-[13.5px] leading-relaxed text-graphite">{step}</p>
                    </li>
                  ))}
                </ol>
              </div>
            </Reveal>

            <Reveal>
              <div>
                <div className="flex items-center gap-3">
                  <span className="numeral">04</span>
                  <span className="h-px flex-1 bg-[color:var(--hairline)]" aria-hidden="true" />
                </div>
                <h2 className="mt-5 font-display text-[clamp(1.35rem,2.4vw,1.85rem)] font-bold tracking-[-0.02em] text-navy">Benefits</h2>
                <div className="mt-6 grid gap-px overflow-hidden rounded-xl border border-[color:var(--hairline)] bg-[color:var(--hairline)] sm:grid-cols-3">
                  {platform.benefits.map((b) => (
                    <div key={b} className="bg-white p-6">
                      <p className="text-[13px] leading-relaxed text-navy">{b}</p>
                    </div>
                  ))}
                </div>
              </div>
            </Reveal>

            <Reveal>
              <div>
                <div className="flex items-center gap-3">
                  <span className="numeral">05</span>
                  <span className="h-px flex-1 bg-[color:var(--hairline)]" aria-hidden="true" />
                </div>
                <h2 className="mt-5 font-display text-[clamp(1.35rem,2.4vw,1.85rem)] font-bold tracking-[-0.02em] text-navy">Frequently asked questions</h2>
                <dl className="mt-6 divide-y divide-[color:var(--hairline)] border-y border-[color:var(--hairline)]">
                  {platform.faqs.map((faq) => (
                    <div key={faq.q} className="py-6">
                      <dt className="flex items-start gap-3 font-display text-[15px] font-semibold text-navy">
                        <Minus size={15} className="mt-1 shrink-0 text-teal" aria-hidden="true" />
                        {faq.q}
                      </dt>
                      <dd className="mt-2.5 pl-[27px] text-[13.5px] leading-relaxed text-graphite">{faq.a}</dd>
                    </div>
                  ))}
                </dl>
              </div>
            </Reveal>
          </div>

          <aside className="min-w-0 space-y-5 lg:sticky lg:top-[calc(var(--nav-h)+2rem)] lg:self-start">
            <Reveal>
              <div className="rounded-xl border border-[color:var(--hairline)] bg-mist/50 p-7">
                <p className="eyebrow">At a glance</p>
                <dl className="mt-5 space-y-4 text-[13px]">
                  <div className="flex items-center justify-between gap-4 border-b border-[color:var(--hairline)] pb-3">
                    <dt className="text-graphite">Status</dt>
                    <dd><StatusBadge status={platform.status} /></dd>
                  </div>
                  <div className="border-b border-[color:var(--hairline)] pb-3">
                    <dt className="text-graphite">Focus</dt>
                    <dd className="mt-1 font-medium text-navy">{platform.focus}</dd>
                  </div>
                  <div>
                    <dt className="text-graphite">Availability</dt>
                    <dd className="mt-1 font-medium text-navy">
                      {platform.externalUrl ? "Open now" : "Coming at launch"}
                    </dd>
                  </div>
                </dl>

                {platform.externalUrl && (
                  <a
                    data-testid={`external-${platform.slug}-link`}
                    href={platform.externalUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="btn btn-primary mt-6 w-full"
                  >
                    Open {platform.name}
                    <ArrowUpRight size={15} aria-hidden="true" />
                  </a>
                )}

                <div className="mt-6 space-y-2.5 border-t border-[color:var(--hairline)] pt-5 text-[13px]">
                  {platform.privacyUrl ? (
                    <a href={platform.privacyUrl} data-testid={`${platform.slug}-privacy-link`} className="block min-h-[32px] font-medium text-teal-deep hover:text-navy">Platform privacy policy</a>
                  ) : (
                    <p className="text-graphite">Platform privacy policy: published with launch</p>
                  )}
                  {platform.termsUrl ? (
                    <a href={platform.termsUrl} data-testid={`${platform.slug}-terms-link`} className="block min-h-[32px] font-medium text-teal-deep hover:text-navy">Platform terms</a>
                  ) : (
                    <p className="text-graphite">Platform terms: published with launch</p>
                  )}
                  <Link to="/privacy" data-testid={`${platform.slug}-corporate-privacy-link`} className="block min-h-[32px] font-medium text-teal-deep hover:text-navy">
                    domusgrex.ltd corporate privacy policy
                  </Link>
                </div>
              </div>
            </Reveal>

            <Reveal delay={0.08}>
              <div className="rounded-xl border border-[color:var(--hairline)] p-7">
                <h2 className="font-display text-[11px] font-bold uppercase tracking-[0.14em] text-navy/70">Also in the portfolio</h2>
                <ul className="mt-4 divide-y divide-[color:var(--hairline)]">
                  {others.map((p) => (
                    <li key={p.slug}>
                      <Link
                        to={`/platforms/${p.slug}`}
                        data-testid={`related-${p.slug}-link`}
                        className="group flex min-h-[44px] items-center justify-between gap-3 py-2.5 text-[13px] font-medium text-navy transition-colors hover:text-teal-deep"
                      >
                        <span className="truncate">{p.name} <span className="text-graphite">· {p.focus}</span></span>
                        <ChevronRight size={14} aria-hidden="true" className="shrink-0 text-teal-deep/70 transition-transform duration-200 group-hover:translate-x-0.5" />
                      </Link>
                    </li>
                  ))}
                </ul>
                <Link to="/contact" className="link-arrow mt-6 !text-[12.5px]">
                  Talk to this platform team <ArrowUpRight size={14} aria-hidden="true" />
                </Link>
              </div>
            </Reveal>
          </aside>
        </div>
      </section>
    </div>
  );
}
