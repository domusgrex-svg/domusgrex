import { Link } from "react-router-dom";
import { ArrowUpRight } from "lucide-react";
import { STATUS_LABELS } from "@/data/platforms";

const badgeStyles = {
  live: "border-teal-deep/35 bg-teal-deep/[0.08] text-teal-deep",
  beta: "border-navy/25 bg-navy/[0.06] text-navy",
  "in-development": "border-[color:var(--hairline)] bg-white text-graphite",
  planned: "border-[color:var(--hairline)] bg-cloud text-graphite",
};

const dotStyles = {
  live: "bg-teal-deep",
  beta: "bg-navy",
  "in-development": "bg-teal",
  planned: "bg-graphite/50",
};

export function StatusBadge({ status, className = "" }) {
  return (
    <span
      data-testid={`status-badge-${status}`}
      className={`inline-flex items-center gap-2 rounded-full border px-3 py-[5px] font-display text-[10px] font-bold uppercase tracking-[0.13em] ${
        badgeStyles[status] || badgeStyles.planned
      } ${className}`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${dotStyles[status] || dotStyles.planned}`} aria-hidden="true" />
      {STATUS_LABELS[status] || status}
    </span>
  );
}

// Renders the platform's own logo (uploaded artwork) or its wordmark, normalized to one height and one alignment.
export function PlatformMark({ platform, markClass = "h-10", imgClassName }) {
  if (platform.logo) {
    return (
      <img
        src={platform.logo}
        alt={`${platform.name} logo`}
        className={`${markClass} w-auto max-w-[180px] shrink-0 object-contain object-left ${imgClassName || ""}`}
      />
    );
  }
  return (
    <span className={`inline-flex ${markClass} items-center font-display text-2xl font-bold leading-none tracking-[-0.02em] text-navy`}>
      {platform.name}
    </span>
  );
}

// Logo plate: keeps every mark on the same optical baseline inside a hairline tile.
export function PlatformMarkSlot({ platform, markClass = "h-10", slotClass = "" }) {
  return (
    <div className={`flex items-center justify-start ${slotClass || ""}`}>
      <PlatformMark platform={platform} markClass={markClass} />
    </div>
  );
}

export function VisitButton({ platform, className = "" }) {
  if (platform.externalUrl) {
    return (
      <a
        data-testid={`visit-${platform.slug}-link`}
        href={platform.externalUrl}
        target="_blank"
        rel="noopener noreferrer"
        className={`btn btn-primary ${className}`}
      >
        Visit {platform.name}
        <ArrowUpRight size={15} aria-hidden="true" />
      </a>
    );
  }
  return (
    <span
      data-testid={`visit-${platform.slug}-coming-soon`}
      aria-disabled="true"
      title={`${platform.name} will open at its own address when it launches.`}
      className={`btn cursor-not-allowed border border-[color:var(--hairline)] bg-white/70 text-graphite ${className}`}
    >
      <span className="h-1.5 w-1.5 rounded-full bg-teal" aria-hidden="true" />
      Coming soon
    </span>
  );
}

export function PlatformLink({ platform, children, className }) {
  return (
    <Link
      data-testid={`learn-more-${platform.slug}-link`}
      to={`/platforms/${platform.slug}`}
      className={`group/link link-arrow min-h-[40px] ${className || ""}`}
    >
      {children || "Learn more"}
      <ArrowUpRight size={15} aria-hidden="true" className="transition-transform duration-200 group-hover/link:translate-x-0.5 group-hover/link:-translate-y-0.5" />
    </Link>
  );
}
