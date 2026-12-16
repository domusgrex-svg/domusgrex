import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { Reveal } from "@/components/motion";
import { usePageMeta } from "@/lib/seo";

export default function NotFound() {
  usePageMeta("Page not found", "The page you were looking for does not exist on domusgrex.ltd.");

  return (
    <div className="wash relative overflow-hidden pt-[var(--nav-h)]" data-testid="not-found-page">
      <div aria-hidden="true" className="grid-lines pointer-events-none absolute inset-0 opacity-60" />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -right-20 top-10 hidden h-[420px] w-[420px] rounded-full border border-navy/[0.07] lg:block"
      />
      <section className="shell-tight relative py-24 lg:py-32">
        <Reveal>
          <p className="font-display text-[11px] font-bold uppercase tracking-[0.22em] text-teal-deep">Error 404</p>
          <p className="mt-6 font-display text-[clamp(4rem,14vw,9rem)] font-bold leading-[0.85] tracking-[-0.05em] text-navy/[0.12]" aria-hidden="true">
            404
          </p>
          <h1 className="display-sm mt-2 max-w-[20ch]">This page isn't part of the blueprint.</h1>
        </Reveal>
        <Reveal delay={0.08}>
          <p className="lead mt-6 max-w-[52ch]">
            The address you followed doesn't match any page on domusgrex.ltd. It may have moved, or the link may be outdated.
          </p>
          <div className="mt-9 flex flex-wrap gap-3">
            <Link to="/" data-testid="not-found-home-link" className="btn btn-primary group">
              Back to home
              <ArrowRight size={16} aria-hidden="true" className="transition-transform duration-200 group-hover:translate-x-1" />
            </Link>
            <Link to="/platforms" data-testid="not-found-platforms-link" className="btn btn-ghost">
              Explore platforms
            </Link>
          </div>
        </Reveal>
      </section>
    </div>
  );
}
