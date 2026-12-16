import { useEffect, useMemo, useRef, useState } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { ArrowUpRight, Menu, Search, X } from "lucide-react";
import { PLATFORMS, SITE } from "@/data/platforms";
import { ScrollProgress } from "@/components/motion";
import { PlatformMark, StatusBadge } from "@/components/StatusBadge";

const NAV = [
  { to: "/", label: "Home" },
  { to: "/platforms", label: "Our Platforms" },
  { to: "/blog", label: "Blog" },
  { to: "/about", label: "About" },
  { to: "/contact", label: "Contact" },
];

const slugify = (label) => label.toLowerCase().replace(/\s+/g, "-");

export default function Header() {
  const [open, setOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [scrolled, setScrolled] = useState(false);
  const location = useLocation();
  const searchInput = useRef(null);
  const searchItems = useMemo(
    () => [
      ...NAV.map((item) => ({ label: item.label, detail: "Company", to: item.to })),
      ...PLATFORMS.map((platform) => ({
        label: platform.name,
        detail: platform.focus,
        to: `/platforms/${platform.slug}`,
      })),
    ],
    [],
  );
  const searchResults = searchItems.filter((item) =>
    `${item.label} ${item.detail}`.toLowerCase().includes(searchQuery.trim().toLowerCase()),
  );

  useEffect(() => {
    setOpen(false);
    setSearchOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 12);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    const onKey = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setSearchOpen(true);
      } else if (e.key === "Escape") {
        setSearchOpen(false);
        setOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    if (searchOpen) searchInput.current?.focus();
    else setSearchQuery("");
  }, [searchOpen]);

  const solid = scrolled || open || searchOpen;
  const isHome = location.pathname === "/";

  return (
    <header
      className={`fixed inset-x-0 top-0 z-50 border-b ${isHome ? "home-header" : solid ? "glass shadow-[0_10px_40px_-28px_rgba(0,45,91,0.55)]" : "border-transparent bg-mist/55 backdrop-blur-md"}`}
      style={{ transition: "background-color .35s ease, border-color .35s ease, box-shadow .35s ease" }}
    >
      <div className="shell flex h-[calc(var(--nav-h)-1px)] items-center justify-between gap-6">
        <Link to="/" data-testid="header-logo-link" aria-label="domusgrex.ltd home" className="group flex shrink-0 items-center gap-3">
          <img
            src="/assets/domusgrex-logo.png"
            alt="domusgrex.ltd logo"
            width="571"
            height="68"
            className="h-[25px] w-auto sm:h-[30px] lg:h-[34px]"
          />
        </Link>

        <div className="flex items-center gap-3">
          <button
            type="button"
            data-testid="header-search-button"
            aria-label="Search the site"
            onClick={() => setSearchOpen(true)}
            className="inline-flex h-11 w-11 items-center justify-center rounded-lg border border-[color:var(--hairline)] bg-white/70 text-navy transition-colors hover:bg-white hover:text-teal-deep"
          >
            <Search size={18} aria-hidden="true" />
          </button>
          <button
            type="button"
            data-testid="mobile-menu-toggle"
            aria-expanded={open}
            aria-controls="mobile-nav"
            aria-label={open ? "Close menu" : "Open menu"}
            onClick={() => setOpen((v) => !v)}
            className="inline-flex h-11 w-11 items-center justify-center rounded-lg border border-[color:var(--hairline)] bg-white text-navy transition-colors hover:bg-mist"
          >
            {open ? <X size={19} aria-hidden="true" /> : <Menu size={19} aria-hidden="true" />}
          </button>
        </div>
      </div>

      <ScrollProgress className={`absolute inset-x-0 bottom-0 ${solid ? "opacity-100" : "opacity-0"}`} />

      <AnimatePresence>
        {searchOpen && (
          <motion.div
            key="site-search"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-[70] flex items-start justify-center bg-midnight/45 px-4 pt-[12vh] backdrop-blur-sm"
            onMouseDown={(event) => {
              if (event.target === event.currentTarget) setSearchOpen(false);
            }}
          >
            <motion.section
              role="dialog"
              aria-modal="true"
              aria-labelledby="site-search-title"
              initial={{ opacity: 0, y: 12, scale: 0.99 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 8, scale: 0.99 }}
              transition={{ duration: 0.18 }}
              className="w-full max-w-2xl overflow-hidden rounded-xl border border-[color:var(--hairline)] bg-white shadow-[0_30px_90px_-30px_rgba(1,44,67,0.5)]"
            >
              <h2 id="site-search-title" className="sr-only">Search domusgrex.ltd</h2>
              <div className="flex items-center gap-3 border-b border-[color:var(--hairline)] px-5">
                <Search size={19} aria-hidden="true" className="shrink-0 text-teal-deep" />
                <input
                  ref={searchInput}
                  type="search"
                  value={searchQuery}
                  onChange={(event) => setSearchQuery(event.target.value)}
                  placeholder="Search platforms and pages"
                  aria-label="Search platforms and pages"
                  data-testid="site-search-input"
                  className="h-16 min-w-0 flex-1 bg-transparent text-[16px] text-navy outline-none placeholder:text-graphite/55"
                />
                <button
                  type="button"
                  data-testid="site-search-close-button"
                  aria-label="Close search"
                  onClick={() => setSearchOpen(false)}
                  className="inline-flex h-9 w-9 items-center justify-center rounded-md text-graphite transition-colors hover:bg-mist hover:text-navy"
                >
                  <X size={18} aria-hidden="true" />
                </button>
              </div>
              <div className="max-h-[55vh] overflow-y-auto p-3">
                <p className="px-3 pb-2 pt-1 font-display text-[10px] font-bold uppercase tracking-[0.18em] text-graphite/70">
                  {searchQuery ? "Results" : "Explore"}
                </p>
                {searchResults.length ? (
                  <ul>
                    {searchResults.map((item) => (
                      <li key={`${item.to}-${item.label}`}>
                        <Link
                          to={item.to}
                          data-testid={`search-result-${slugify(item.label)}`}
                          onClick={() => setSearchOpen(false)}
                          className="group flex min-h-14 items-center justify-between gap-4 rounded-lg px-3 py-2 transition-colors hover:bg-mist"
                        >
                          <span>
                            <span className="block font-display text-sm font-semibold text-navy group-hover:text-teal-deep">{item.label}</span>
                            <span className="mt-0.5 block text-xs text-graphite">{item.detail}</span>
                          </span>
                          <ArrowUpRight size={16} aria-hidden="true" className="shrink-0 text-teal-deep" />
                        </Link>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="px-3 py-8 text-sm text-graphite">
                    No results for “{searchQuery}”. Try a platform name or topic.
                  </p>
                )}
              </div>
              <div className="flex items-center justify-between border-t border-[color:var(--hairline)] bg-mist/60 px-5 py-3 text-[11px] text-graphite">
                <span>Search {SITE.name}</span>
                <span>Press Esc to close</span>
              </div>
            </motion.section>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Full-site menu */}
      <AnimatePresence>
        {open && (
          <motion.nav
            id="mobile-nav"
            aria-label="Site menu"
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.28, ease: [0.22, 1, 0.36, 1] }}
            className="max-h-[calc(100vh-var(--nav-h))] overflow-y-auto border-t border-[color:var(--hairline)] bg-white"
          >
            <div className="shell grid gap-8 py-6 md:grid-cols-[0.7fr_1.3fr] md:gap-12 md:py-9">
              <div>
                <p className="eyebrow mb-3">Company</p>
                <nav aria-label="Company menu" className="space-y-1">
                  {NAV.map((item) => (
                    <NavLink
                      key={item.to}
                      to={item.to}
                      end={item.to === "/"}
                      data-testid={`mobile-nav-${slugify(item.label)}-link`}
                      className={({ isActive }) =>
                        `flex min-h-[48px] items-center justify-between rounded-lg px-4 font-display text-[15px] font-semibold transition-colors ${
                          isActive ? "bg-cloud text-navy" : "text-graphite hover:bg-mist"
                        }`
                      }
                    >
                      {item.label}
                      <ArrowUpRight size={15} aria-hidden="true" className="text-teal-deep" />
                    </NavLink>
                  ))}
                </nav>
                <Link
                  to="/contact"
                  data-testid="mobile-nav-contact-cta"
                  className="mt-4 flex min-h-[50px] items-center justify-center gap-2 rounded-lg bg-navy px-4 font-display text-[15px] font-semibold text-white transition-colors hover:bg-teal-deep"
                >
                  Talk to us <ArrowUpRight size={15} aria-hidden="true" />
                </Link>
              </div>
              <div>
                <div className="mb-3 flex items-center justify-between gap-4">
                  <p className="eyebrow">Platforms</p>
                  <Link to="/platforms" data-testid="menu-all-platforms-link" className="link-arrow text-xs">
                    Full portfolio <ArrowUpRight size={14} aria-hidden="true" />
                  </Link>
                </div>
                <ul className="grid gap-1 sm:grid-cols-2">
                  {PLATFORMS.map((platform) => (
                    <li key={platform.slug}>
                      <Link
                        to={`/platforms/${platform.slug}`}
                        data-testid={`menu-platform-${platform.slug}`}
                        className="group flex min-h-[56px] items-center gap-3 rounded-lg px-3 py-2 transition-colors hover:bg-mist"
                      >
                        <span className="flex w-[100px] shrink-0 items-center">
                          <PlatformMark platform={platform} markClass="h-6 max-w-[100px]" />
                        </span>
                        <span className="min-w-0 flex-1 truncate text-xs text-graphite">{platform.focus}</span>
                        <StatusBadge status={platform.status} className="hidden xl:inline-flex" />
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </motion.nav>
        )}
      </AnimatePresence>
    </header>
  );
}
