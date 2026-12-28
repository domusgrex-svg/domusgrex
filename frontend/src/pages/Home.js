import { useRef, useState } from "react";
import { Link } from "react-router-dom";
import { PLATFORMS } from "@/data/platforms";
import { PlatformMark } from "@/components/StatusBadge";
import HomeGuide from "@/components/HomeGuide";
import { usePageMeta } from "@/lib/seo";

function PlatformLink({ platform, landingRef, onSelect }) {
  const resetPointerPose = () => {
    const landing = landingRef.current;
    landing?.style.setProperty("--feature-tilt-x", "0deg");
    landing?.style.setProperty("--feature-tilt-y", "0deg");
    landing?.style.setProperty("--feature-shift-x", "0px");
    landing?.style.setProperty("--feature-shift-y", "0px");
  };

  const setPointerPose = (event) => {
    const bounds = event.currentTarget.getBoundingClientRect();
    const x = Math.max(0, Math.min(1, (event.clientX - bounds.left) / bounds.width));
    const y = Math.max(0, Math.min(1, (event.clientY - bounds.top) / bounds.height));
    const landing = landingRef.current;

    landing?.style.setProperty("--feature-tilt-x", `${((0.5 - y) * 22).toFixed(2)}deg`);
    landing?.style.setProperty("--feature-tilt-y", `${((x - 0.5) * 28).toFixed(2)}deg`);
    landing?.style.setProperty("--feature-shift-x", `${((x - 0.5) * 20).toFixed(2)}px`);
    landing?.style.setProperty("--feature-shift-y", `${((y - 0.5) * 20).toFixed(2)}px`);
  };

  const handlePointerEnter = (event) => {
    onSelect(platform);
    setPointerPose(event);
  };

  const handlePointerLeave = () => {
    onSelect(null);
    resetPointerPose();
  };

  return (
    <Link
      to={`/platforms/${platform.slug}`}
      className="home-platform"
      aria-label={`Discover ${platform.name}`}
      onPointerEnter={handlePointerEnter}
      onPointerMove={setPointerPose}
      onPointerLeave={handlePointerLeave}
      onFocus={() => {
        onSelect(platform);
        resetPointerPose();
      }}
      onBlur={handlePointerLeave}
    >
      <span className="home-platform__name">{platform.name}</span>
    </Link>
  );
}

export default function Home() {
  const landingRef = useRef(null);
  const [activePlatform, setActivePlatform] = useState(null);
  const [brandTransitioning, setBrandTransitioning] = useState(false);

  usePageMeta(
    "",
    "domusgrex.ltd is a Canadian multi-platform technology, media and business solutions company. Connecting Ideas. Creating Solutions.",
  );

  return (
    <>
    <section ref={landingRef} className="home-landing" data-testid="hero-section">
      <div className="home-landing__hero" aria-live="polite">
        {activePlatform ? (
          <div
            key={activePlatform.slug}
            className="home-feature"
            data-testid="home-product-stage"
            aria-label={`${activePlatform.name} animated feature`}
          >
            <span className="home-feature__orbit home-feature__orbit--outer" aria-hidden="true" />
            <span className="home-feature__orbit home-feature__orbit--inner" aria-hidden="true" />
            <div className="home-feature__mark">
              <PlatformMark platform={activePlatform} markClass="home-feature__logo" />
            </div>
          </div>
        ) : (
          <div
            className={`home-brand-card${brandTransitioning ? " home-brand-card--transitioning" : ""}`}
            tabIndex={0}
            role="group"
            aria-label="domusgrex.ltd introduction"
            onPointerEnter={() => setBrandTransitioning(true)}
            onPointerLeave={() => setBrandTransitioning(false)}
            onFocus={() => setBrandTransitioning(true)}
            onBlur={() => setBrandTransitioning(false)}
          >
            <div className="home-brand-card__inner">
              <div className="home-brand-card__face home-brand-card__face--front">
                <img
                  src="/assets/domusgrex-logo.png"
                  alt="domusgrex.ltd"
                  width="571"
                  height="68"
                />
              </div>
              <div className="home-brand-card__face home-brand-card__face--back">
                <h1 data-testid="hero-headline">
                  Practical technology
                  <br />
                  for people and businesses.
                </h1>
              </div>
            </div>
          </div>
        )}
      </div>

      <nav className="home-landing__platforms" aria-label="Our platforms">
        <div className="home-landing__platform-list">
          {PLATFORMS.map((platform) => (
            <PlatformLink
              key={platform.slug}
              platform={platform}
              landingRef={landingRef}
              onSelect={setActivePlatform}
            />
          ))}
        </div>
      </nav>
    </section>
    <HomeGuide />
    </>
  );
}
