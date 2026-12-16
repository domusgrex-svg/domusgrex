import { useState } from "react";
import { Link } from "react-router-dom";
import { motion, useReducedMotion } from "framer-motion";
import { ArrowUpRight } from "lucide-react";
import { PLATFORMS } from "@/data/platforms";
import { PlatformMark, StatusBadge } from "@/components/StatusBadge";

const PREVIEW_CONTENT = {
  myprofile: {
    heading: "Alex Morgan",
    subheading: "Creative strategist",
    items: ["About me", "Work & projects", "Get in touch"],
    badge: "PROFILE READY",
  },
  mayordomo: {
    heading: "Find a trusted pro",
    subheading: "Home services near you",
    items: ["Home cleaning", "Repairs & maintenance", "Moving help"],
    badge: "LOCAL SERVICES",
  },
  edomo: {
    heading: "Your learning path",
    subheading: "Continue where you left off",
    items: ["Project fundamentals", "Team communication", "View certificates"],
    badge: "COURSE PROGRESS",
  },
  edomii: {
    heading: "Keep learning",
    subheading: "Small lessons. Steady progress.",
    items: ["Today's lesson", "Your learning streak", "Explore courses"],
    badge: "LESSON 04",
  },
  opsdomo: {
    heading: "Team schedule",
    subheading: "Monday · 8:00 AM – 4:00 PM",
    items: ["Front desk · 2 people", "Operations · 4 people", "Break coverage · Set"],
    badge: "WEEK AT A GLANCE",
  },
  domiq: {
    heading: "Sales overview",
    subheading: "A clearer view of your relationships",
    items: ["New leads · 24", "Follow-ups · 08", "Opportunities · 12"],
    badge: "PIPELINE",
  },
  rimrod: {
    heading: "Stories worth staying for",
    subheading: "Discover a new voice",
    items: ["The Quiet Between", "Letters from the coast", "Read your saved stories"],
    badge: "NOW READING",
  },
};

const PREVIEW_ACCENTS = {
  myprofile: "#006274",
  mayordomo: "#2092a0",
  edomo: "#0187a6",
  edomii: "#006274",
  opsdomo: "#002d5b",
  domiq: "#2092a0",
  rimrod: "#012c43",
};

const PHONE_PLATFORMS = new Set(["myprofile", "edomii", "rimrod"]);

function PhonePreview({ content }) {
  return (
    <div className="showcase-phone" aria-hidden="true">
      <div className="showcase-phone__screen">
        <div className="showcase-phone__status">
          <span>9:41</span>
          <span className="showcase-phone__signal"><i /><i /><i /></span>
        </div>
        <div className="showcase-phone__brand">
          <span className="showcase-phone__brand-dot" />
          <span>domusgrex</span>
        </div>
        <span className="showcase-phone__badge">{content.badge}</span>
        <h3>{content.heading}</h3>
        <p>{content.subheading}</p>
        <div className="showcase-phone__avatar">{content.heading.slice(0, 1)}</div>
        <div className="showcase-phone__items">
          {content.items.map((item, index) => (
            <div className="showcase-phone__item" key={item}>
              <span className="showcase-phone__item-icon">{String(index + 1).padStart(2, "0")}</span>
              <span>{item}</span>
              <span className="showcase-phone__chevron">›</span>
            </div>
          ))}
        </div>
        <div className="showcase-phone__bottom">
          <span />
          <span />
          <span />
        </div>
      </div>
    </div>
  );
}

function DashboardPreview({ content }) {
  return (
    <div className="showcase-dashboard" aria-hidden="true">
      <div className="showcase-dashboard__topbar">
        <span className="showcase-dashboard__mark">d.</span>
        <div className="showcase-dashboard__window-dots"><i /><i /><i /></div>
        <span className="showcase-dashboard__avatar">DG</span>
      </div>
      <div className="showcase-dashboard__body">
        <div className="showcase-dashboard__sidebar">
          <span className="is-current" />
          <span />
          <span />
          <span />
          <span />
        </div>
        <div className="showcase-dashboard__main">
          <span className="showcase-dashboard__badge">{content.badge}</span>
          <h3>{content.heading}</h3>
          <p>{content.subheading}</p>
          <div className="showcase-dashboard__stats">
            {content.items.map((item, index) => (
              <div className="showcase-dashboard__stat" key={item}>
                <span>{index === 0 ? "ACTIVE" : index === 1 ? "IN REVIEW" : "ON TRACK"}</span>
                <strong>{String(index + 8).padStart(2, "0")}</strong>
                <small>{item}</small>
              </div>
            ))}
          </div>
          <div className="showcase-dashboard__chart">
            {[34, 52, 42, 68, 55, 82, 61, 91, 73, 100, 79, 88].map((height, index) => (
              <span key={index} style={{ height: `${height}%` }} />
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

function PlatformPreview({ platform }) {
  const content = PREVIEW_CONTENT[platform.slug];
  const isPhone = PHONE_PLATFORMS.has(platform.slug);
  const reduceMotion = useReducedMotion();

  return (
    <div className="platform-showcase__stage" style={{ "--preview-accent": PREVIEW_ACCENTS[platform.slug] }}>
      <div className="platform-showcase__halo" aria-hidden="true" />
      <motion.div
        key={platform.slug}
        className={`platform-showcase__object ${isPhone ? "platform-showcase__object--phone" : ""}`}
        initial={reduceMotion ? false : {
          opacity: 0,
          y: 24,
          rotateX: isPhone ? 14 : 9,
          rotateY: isPhone ? -18 : 12,
          rotateZ: isPhone ? -7 : 2,
          scale: 0.94,
        }}
        animate={reduceMotion ? {
          opacity: 1,
          y: 0,
          rotateX: 0,
          rotateY: 0,
          rotateZ: isPhone ? -5 : 0,
          scale: 1,
        } : {
          opacity: 1,
          y: [0, -5, 0],
          rotateX: isPhone ? [3, -3, 3] : [2, -2, 2],
          rotateY: isPhone ? [-8, 4, -8] : [6, -3, 6],
          rotateZ: isPhone ? [-5, -2, -5] : [0, 0, 0],
          scale: 1,
        }}
        transition={reduceMotion ? { duration: 0.01 } : {
          opacity: { duration: 0.35 },
          y: { duration: 6, repeat: Infinity, ease: "easeInOut" },
          rotateX: { duration: 7, repeat: Infinity, ease: "easeInOut" },
          rotateY: { duration: 8, repeat: Infinity, ease: "easeInOut" },
          rotateZ: { duration: 8, repeat: Infinity, ease: "easeInOut" },
          scale: { duration: 0.35 },
        }}
        style={{ transformPerspective: 1000, transformStyle: "preserve-3d" }}
      >
        {isPhone ? <PhonePreview content={content} /> : <DashboardPreview content={content} />}
      </motion.div>
      <motion.div
        key={`${platform.slug}-caption`}
        className="platform-showcase__caption"
        initial={{ opacity: 0, x: 10 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.3, delay: 0.12 }}
      >
        <span className="platform-showcase__caption-dot" />
        <span>{content.badge}</span>
      </motion.div>
    </div>
  );
}

export default function PlatformShowcase() {
  const [activePlatform, setActivePlatform] = useState(PLATFORMS[0]);

  return (
    <div className="platform-showcase">
      <div className="platform-showcase__list" role="group" aria-label="Choose a platform to preview">
        {PLATFORMS.map((platform, index) => {
          const isActive = platform.slug === activePlatform.slug;
          return (
            <button
              key={platform.slug}
              type="button"
              data-testid={`platform-preview-${platform.slug}`}
              aria-pressed={isActive}
              onMouseEnter={() => setActivePlatform(platform)}
              onFocus={() => setActivePlatform(platform)}
              onClick={() => setActivePlatform(platform)}
              className={`platform-showcase__option ${isActive ? "is-active" : ""}`}
            >
              <span className="platform-showcase__number">{String(index + 1).padStart(2, "0")}</span>
              <span className="platform-showcase__option-copy">
                <span className="platform-showcase__name">
                  <PlatformMark platform={platform} markClass="h-6 max-w-[130px]" />
                </span>
                <span className="platform-showcase__focus">{platform.focus}</span>
              </span>
              <ArrowUpRight size={17} aria-hidden="true" className="platform-showcase__arrow" />
            </button>
          );
        })}
      </div>

      <div className="platform-showcase__details">
        <PlatformPreview platform={activePlatform} />
        <div className="platform-showcase__footer">
          <div>
            <p className="platform-showcase__eyebrow">{activePlatform.focus}</p>
            <p className="platform-showcase__description">{activePlatform.description}</p>
          </div>
          <div className="platform-showcase__actions">
            <StatusBadge status={activePlatform.status} />
            <Link
              to={`/platforms/${activePlatform.slug}`}
              data-testid={`platform-preview-details-${activePlatform.slug}`}
              className="platform-showcase__details-link"
              aria-label={`Discover ${activePlatform.name}`}
            >
              Discover <ArrowUpRight size={15} aria-hidden="true" />
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
