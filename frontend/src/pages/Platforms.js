import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowUpRight, LayoutGrid } from "lucide-react";
import { PLATFORMS } from "@/data/platforms";
import { Reveal, Stagger, StaggerItem } from "@/components/motion";
import { StatusBadge, PlatformLink, VisitButton, PlatformMarkSlot } from "@/components/StatusBadge";
import { usePageMeta } from "@/lib/seo";

export { PlatformMark } from "@/components/StatusBadge";

const FILTERS = [
  { value: "all", label: "All platforms" },
  { value: "identity", label: "Identity & media" },
  { value: "operations", label: "Business operations" },
];

const GROUPS = {
  identity: ["myprofile", "rimrod"],
  operations: ["mayordomo", "edomo", "edomii", "opsdomo", "domiq"],
};

export default function Platforms() {
  usePageMeta("Our Platforms", "Explore independent digital products from domusgrex.ltd across technology, media, learning and business.");
  const [filter, setFilter] = useState("all");

  const visible = useMemo(
    () => (filter === "all" ? PLATFORMS : PLATFORMS.filter((p) => GROUPS[filter]?.includes(p.slug))),
    [filter],
  );

  return (
    <div className="bg-white pt-[var(--nav-h)]" data-testid="platforms-page">
      {/* Page head */}
      <section className="wash relative overflow-hidden border-b border-[color:var(--hairline)]">
        <div aria-hidden="true" className="grid-lines pointer-events-none absolute inset-0 opacity-60" />
        <div className="shell relative py-16 lg:py-24">
          <Reveal>
            <div className="flex items-center gap-3">
              <span className="eyebrow">Our Platforms</span>
              <span className="h-px w-10 bg-teal/40" aria-hidden="true" />
              <span className="font-display text-[11px] font-semibold uppercase tracking-[0.16em] text-graphite">
                {PLATFORMS.length} products
              </span>
            </div>
            <h1 className="display mt-6 max-w-[20ch]">A portfolio of independent, practical products.</h1>
            <p className="lead mt-7 max-w-[62ch]">
              Each platform keeps its own identity, registration and operations. Selective, authorized integrations
              improve the customer experience without combining independent services.
            </p>
          </Reveal>

          <Reveal delay={0.1}>
            <div className="mt-12 flex flex-wrap items-center gap-2" role="group" aria-label="Filter platforms">
              <span className="mr-2 hidden items-center gap-2 font-display text-[11px] font-bold uppercase tracking-[0.16em] text-graphite sm:inline-flex">
                <LayoutGrid size={14} aria-hidden="true" />
                Filter
              </span>
              {FILTERS.map((f) => (
                <button
                  key={f.value}
                  type="button"
                  data-testid={`platforms-filter-${f.value}`}
                  onClick={() => setFilter(f.value)}
                  aria-pressed={filter === f.value}
                  className={`min-h-[40px] rounded-full border px-4 font-display text-[12.5px] font-semibold transition-[background-color,border-color,color] duration-200 ${
                    filter === f.value
                      ? "border-navy bg-navy text-white"
                      : "border-[color:var(--hairline)] bg-white/70 text-graphite hover:border-teal-deep hover:text-navy"
                  }`}
                >
                  {f.label}
                </button>
              ))}
            </div>
          </Reveal>
        </div>
      </section>

      {/* Index */}
      <section className="shell py-16 lg:py-20">
        <Stagger className="grid gap-4 sm:grid-cols-2" step={0.05}>
          {visible.map((p, i) => (
            <StaggerItem key={p.slug} className="h-full">
              <article
                data-testid={`platforms-card-${p.slug}`}
                className="group flex h-full flex-col rounded-xl border border-[color:var(--hairline)] bg-white p-7 transition-[box-shadow,transform,border-color] duration-300 hover:-translate-y-1 hover:border-teal/40 hover:shadow-[0_26px_54px_-34px_rgba(0,45,91,0.5)] sm:p-8"
              >
                <div className="flex items-start justify-between gap-5">
                  <span className="flex h-12 items-center">
                    <PlatformMarkSlot platform={p} markClass="h-9 sm:h-10" />
                  </span>
                  <div className="flex flex-col items-end gap-2.5">
                    <span className="numeral" aria-hidden="true">{String(i + 1).padStart(2, "0")}</span>
                    <StatusBadge status={p.status} />
                  </div>
                </div>

                <h2 className="mt-7 font-display text-xl font-bold tracking-[-0.02em] text-navy">{p.name}</h2>
                <p className="mt-1 font-display text-[13px] font-semibold text-teal-deep">{p.focus}</p>
                <p className="mt-4 text-[13.5px] leading-relaxed text-graphite">{p.description}</p>

                <p className="mt-4 border-t border-[color:var(--hairline)] pt-4 text-[13px] leading-relaxed text-graphite">
                  <span className="font-display text-[11px] font-bold uppercase tracking-[0.12em] text-navy/70">Who it serves</span>
                  <span className="mt-1.5 block">{p.audience}</span>
                </p>

                <div className="mt-auto flex flex-wrap items-center gap-x-6 gap-y-3 pt-7">
                  <PlatformLink platform={p} />
                  <VisitButton platform={p} className="ml-auto !min-h-[42px] !px-5 !text-[12.5px]" />
                </div>
              </article>
            </StaggerItem>
          ))}
        </Stagger>

        <Reveal delay={0.1}>
          <div className="mt-10 flex flex-col gap-6 rounded-xl border border-[color:var(--hairline)] bg-mist/60 p-7 sm:flex-row sm:items-center sm:justify-between">
            <p className="max-w-[70ch] text-[13px] leading-relaxed text-graphite">
              Products currently in development will open at their own addresses as they launch.
              Accounts and customer data are never merged across platforms.
            </p>
            <Link to="/contact" className="btn btn-ghost shrink-0 !min-h-[46px] !px-5 !text-[13px]">
              Request a demonstration
              <ArrowUpRight size={15} aria-hidden="true" />
            </Link>
          </div>
        </Reveal>

        <Reveal delay={0.14}>
          <div className="mt-12 grid gap-px overflow-hidden rounded-xl border border-[color:var(--hairline)] bg-[color:var(--hairline)] sm:grid-cols-3">
            {[
              { h: "Independent by default", t: "Separate accounts, billing and onboarding for every product." },
              { h: "Integrations on request", t: "Permission-scoped and authenticated — never automatic." },
              { h: "Corporate oversight", t: "Brand, privacy, legal review and cross-platform strategy." },
            ].map((c) => (
              <div key={c.h} className="bg-white px-6 py-6">
                <h2 className="font-display text-[13px] font-bold uppercase tracking-[0.12em] text-navy">{c.h}</h2>
                <p className="mt-2 text-[13px] leading-relaxed text-graphite">{c.t}</p>
              </div>
            ))}
          </div>
        </Reveal>
      </section>
    </div>
  );
}
