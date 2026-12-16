import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { Reveal } from "@/components/motion";
import { usePageMeta } from "@/lib/seo";
import { SITE } from "@/data/platforms";

const DRAFT_BANNER = (
  <div role="note" className="flex items-start gap-3 rounded-lg border border-teal/35 bg-cloud px-5 py-4 text-[13px] font-medium leading-relaxed text-navy">
    <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-teal" aria-hidden="true" />
    <span>
      Draft — pending legal review. This page is a working draft structured for Canadian requirements and does not
      constitute legal advice or a finalized policy.
    </span>
  </div>
);

const PAGES = {
  privacy: {
    title: "Privacy Policy",
    meta: "Draft privacy policy for domusgrex.ltd — structured for PIPEDA, applicable provincial laws and CASL.",
    sections: [
      {
        h: "Who we are",
        body: [
          `domusgrex.ltd is a Canadian multi-platform technology, media and business solutions company. This draft policy explains how the corporate website and its blog handle personal information. Each domusgrex.ltd platform maintains its own privacy practices, published with that platform.`,
        ],
      },
      {
        h: "What we collect",
        body: [
          "When you submit the contact form we collect: your inquiry category, name, email address, organization (optional), message, your privacy consent choice, and the date and time of that consent. We also record the privacy-policy version shown to you and a non-identifying request fingerprint used only for spam analysis.",
          "We do not collect payment details on this website, and we do not combine corporate website inquiries with accounts on any domusgrex.ltd platform.",
        ],
      },
      {
        h: "How we use it",
        body: [
          "We use submitted information to respond to your inquiry, route platform support requests to the appropriate platform team, and protect the contact form from spam and abuse. Electronic messages are handled with CASL requirements in mind; you can withdraw consent at any time by contacting us.",
        ],
      },
      {
        h: "Cookies and advertising",
        body: [
          "Our website and blog show ads served by Google AdSense. Google and its partners are third-party vendors that may use cookies, web beacons or similar technologies to serve ads based on your prior visits to this website or other websites. Google's use of advertising cookies enables it and its partners to serve ads to you based on your visits to this and other sites on the Internet.",
          "When you first visit, we ask whether you allow advertising cookies. Until you choose \u201cAllow\u201d, Google is told not to use advertising cookies or personalised advertising on your visit (Google Consent Mode); ads may still appear, but they are not personalised. You can change your choice at any time with the \u201cAd choices\u201d link in the footer. Your choice is stored only in your browser.",
          "You can opt out of personalised advertising from Google at https://adssettings.google.com, and learn how Google uses information from sites that use its services at https://policies.google.com/technologies/ads. You can also opt out of some third-party vendors' use of cookies for personalised advertising at https://www.aboutads.info/choices or https://youradchoices.ca.",
          "The website itself uses no analytics or tracking cookies. The administrator sign-in uses one strictly necessary session cookie, only for site administrators.",
        ],
      },
      {
        h: "Retention and your rights",
        body: [
          "Inquiry records are retained only as long as needed to respond and for reasonable record-keeping, then deleted or anonymized. Under PIPEDA and applicable provincial laws you may request access to, or correction or deletion of, your personal information.",
        ],
      },
      {
        h: "Contact",
        body: [
          `Privacy requests can be sent through the contact form (choose “Privacy request”) or by email to ${SITE.email}.`,
        ],
      },
    ],
  },
  terms: {
    title: "Terms of Use",
    meta: "Draft terms of use for the domusgrex.ltd corporate website.",
    sections: [
      {
        h: "The website",
        body: [
          "This corporate website presents domusgrex.ltd and its platform portfolio for discovery and contact purposes. Content describes products that are live, in beta, in development or planned, and each product is labeled with its actual status.",
        ],
      },
      {
        h: "Platform independence",
        body: [
          "Each domusgrex.ltd platform (MyProfile, Mayordomo, eDomo, eDomii, OpsDomo, DomIQ and rimrod) is an independent product with its own registration, terms, privacy practices and onboarding. Nothing on this website merges accounts or customer data across platforms. Where a marketplace is involved, the marketplace operator is not the provider's employer.",
        ],
      },
      {
        h: "Acceptable use",
        body: [
          "You agree not to misuse this website, including by submitting false information through the contact form, attempting to access administrative areas without authorization, or interfering with the site's operation or security controls.",
        ],
      },
      {
        h: "Intellectual property",
        body: [
          "The domusgrex.ltd name, logo and website content are the property of domusgrex.ltd. You may not reproduce the logo or brand assets without written permission.",
        ],
      },
      {
        h: "Liability",
        body: [
          "This website is provided “as is”. Statements about platforms in development or planned describe intent, not availability. Finalized terms will be published after legal review.",
        ],
      },
    ],
  },
  accessibility: {
    title: "Accessibility Statement",
    meta: "Accessibility statement for domusgrex.ltd — WCAG 2.2 AA target.",
    sections: [
      {
        h: "Our commitment",
        body: [
          "domusgrex.ltd aims for WCAG 2.2 Level AA on this website. The site is built mobile-first with semantic landmarks, keyboard-operable navigation, a skip-to-content link, visible focus indicators and verified color-contrast pairs from the brand palette.",
        ],
      },
      {
        h: "Measures in place",
        body: [
          "Touch targets are at least 44 × 44 pixels, form fields have visible labels and inline error messages, status badges include text (not color alone), motion respects your system's reduced-motion setting, and images carry meaningful alternative text.",
        ],
      },
      {
        h: "Known limitations and feedback",
        body: [
          `This website is newly published and continues to be tested. If you encounter an accessibility barrier, tell us through the contact form or email ${SITE.email} and we will address it.`,
        ],
      },
    ],
  },
};

export default function LegalPage({ page }) {
  const content = PAGES[page] || PAGES.privacy;
  usePageMeta(content.title, content.meta);

  return (
    <div className="bg-white pt-[var(--nav-h)]" data-testid={`legal-${page}-page`}>
      <section className="wash relative overflow-hidden border-b border-[color:var(--hairline)]">
        <div aria-hidden="true" className="grid-lines pointer-events-none absolute inset-0 opacity-50" />
        <div className="shell-tight relative py-14 lg:py-20">
          <Reveal>
            <p className="eyebrow">Legal</p>
            <h1 className="display-sm mt-4">{content.title}</h1>
            <div className="mt-7">{DRAFT_BANNER}</div>
          </Reveal>
        </div>
      </section>

      <section className="shell-tight py-14 lg:py-20">
        <div className="grid gap-10 lg:grid-cols-[150px_1fr] lg:gap-14">
          <nav aria-label="On this page" className="hidden lg:block">
            <p className="font-display text-[10px] font-bold uppercase tracking-[0.18em] text-graphite">On this page</p>
            <ol className="mt-4 space-y-2.5 border-l border-[color:var(--hairline)] pl-4">
              {content.sections.map((s, i) => (
                <li key={s.h}>
                  <a
                    href={`#legal-section-${i + 1}`}
                    className="block text-[12.5px] leading-snug text-graphite transition-colors hover:text-teal-deep"
                  >
                    <span className="mr-1.5 font-display text-[10px] font-bold tabular-nums text-graphite">
                      {String(i + 1).padStart(2, "0")}
                    </span>
                    {s.h}
                  </a>
                </li>
              ))}
            </ol>
          </nav>

          <div className="min-w-0 space-y-12">
            {content.sections.map((s, i) => (
              <Reveal key={s.h}>
                <section id={`legal-section-${i + 1}`}>
                  <div className="flex items-center gap-3">
                    <span className="numeral" aria-hidden="true">{String(i + 1).padStart(2, "0")}</span>
                    <span className="h-px flex-1 bg-[color:var(--hairline)]" aria-hidden="true" />
                  </div>
                  <h2 className="mt-4 font-display text-[clamp(1.2rem,2.2vw,1.5rem)] font-bold tracking-[-0.02em] text-navy">{s.h}</h2>
                  {s.body.map((p) => (
                    <p key={p.slice(0, 40)} className="mt-4 text-[15px] leading-[1.78] text-graphite">{p}</p>
                  ))}
                </section>
              </Reveal>
            ))}
          </div>
        </div>

        <Reveal>
          <div className="mt-16 flex flex-col gap-4 rounded-xl border border-[color:var(--hairline)] bg-mist/60 p-7 sm:flex-row sm:items-center sm:justify-between">
            <p className="text-[13.5px] text-graphite">
              Questions about this page?
            </p>
            <Link to="/contact" data-testid={`legal-${page}-contact-link`} className="link-arrow shrink-0">
              Contact domusgrex.ltd
              <ArrowRight size={15} aria-hidden="true" />
            </Link>
          </div>
        </Reveal>
      </section>
    </div>
  );
}
