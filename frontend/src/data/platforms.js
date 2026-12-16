// Single source of truth for the domusgrex.ltd platform portfolio (spec 9.3).
// All content is drawn only from Sections 4 and 7 of the master specification.
// Status defaults to "in-development" — never mark "live" until the owner confirms.

export const SITE = {
  name: "domusgrex.ltd",
  tagline: "Connecting Ideas. Creating Solutions.",
  headline: "Practical technology for people and businesses.",
  email: "domusgrex@gmail.com",
  domain: "https://domusgrex.ltd",
};

export const INQUIRY_CATEGORIES = [
  { value: "general", label: "General inquiry" },
  { value: "demo", label: "Request a demonstration" },
  { value: "partnership", label: "Partnership / business inquiry" },
  { value: "press", label: "Press / media" },
  { value: "platform-support", label: "Platform support routing" },
  { value: "privacy", label: "Privacy request" },
];

export const STATUS_LABELS = {
  live: "Live",
  beta: "Beta",
  "in-development": "In development",
  planned: "Planned",
};

export const PLATFORMS = [
  {
    slug: "myprofile",
    name: "MyProfile",
    focus: "Digital identity and networking",
    icon: "IdCard",
    logo: "/assets/logo-myprofile.png",
    logoShape: "rounded",
    description:
      "Public professional and business profiles with shareable links, QR codes and optional NFC-enabled cards. MyProfile covers profile management, contact sharing and optional integrations.",
    audience: "Individuals and businesses that want a public professional or business profile they can share by link, QR code or NFC card.",
    keyFeatures: [
      "Public professional and business profiles",
      "Shareable profile links and QR codes",
      "Optional NFC-enabled cards",
      "Profile management and contact sharing",
      "Optional integrations",
    ],
    howItWorks: [
      "Sign up or sign in and create a profile",
      "Add identity, links and contact details",
      "Preview the profile, then publish it",
      "Share by QR code or link",
      "Manage analytics and optional card orders",
    ],
    benefits: [
      "You control which profile fields are public",
      "NFC and physical cards, and paid add-ons, are always optional",
      "One shareable link or QR code carries your public profile",
    ],
    faqs: [
      {
        q: "Do I need an NFC card to use MyProfile?",
        a: "No. NFC-enabled and physical cards are optional add-ons; the shareable link and QR code work on their own.",
      },
      {
        q: "Who can see my profile information?",
        a: "You control which fields are public. Profile management lets you decide what is visible.",
      },
    ],
    externalUrl: "",
    privacyUrl: "",
    termsUrl: "",
    status: "in-development",
  },
  {
    slug: "mayordomo",
    name: "Mayordomo",
    focus: "Service discovery marketplace",
    icon: "Handshake",
    logo: "/assets/logo-mayordomo.png",
    description:
      "A marketplace where independent providers create service listings, and customers discover, compare, request and book services. The marketplace operator is not the provider's employer.",
    audience: "Customers looking for local services, and independent service providers who want to list, take requests and book work.",
    keyFeatures: [
      "Service listings created by independent providers",
      "Discovery, comparison and search with filters",
      "Provider profiles with verification details",
      "Service requests, booking and reviews",
      "Trust & Safety and support modules",
    ],
    howItWorks: [
      "Customers browse and filter providers, then view profiles and verification",
      "Customers request a service and confirm terms",
      "Providers register, complete applicable checks and create listings",
      "Providers set service area and availability, accept requests and complete work",
      "Service completion is followed by review or dispute handling",
    ],
    benefits: [
      "Providers are independent — the marketplace operator is not the provider's employer",
      "Customers can compare providers before requesting a service",
      "Clear request, booking and review flow for both sides",
    ],
    faqs: [
      {
        q: "Is Mayordomo the employer of its service providers?",
        a: "No. Providers are independent; the marketplace operator is not the provider's employer.",
      },
      {
        q: "How do customers choose a provider?",
        a: "Customers browse categories, filter providers, and view each provider's profile and verification details before requesting a service.",
      },
    ],
    externalUrl: "",
    privacyUrl: "",
    termsUrl: "",
    status: "in-development",
  },
  {
    slug: "edomo",
    name: "eDomo",
    focus: "Education and organizational learning",
    icon: "GraduationCap",
    logo: "/assets/logo-edomo.png",
    description:
      "A Learning Academy with free self-paced courses, plus a B2B LMS with enrollment, course delivery, progress tracking, certificates and organizational reporting.",
    audience: "Individual learners looking for free self-paced courses, and organizations that need a learning management system for their teams.",
    keyFeatures: [
      "Learning Academy and free self-paced courses",
      "B2B LMS with enrollment and course delivery",
      "Progress tracking and assessments",
      "Certificates when eligible",
      "Organizational reporting with exports",
    ],
    howItWorks: [
      "Learners choose the Academy or Free Courses and enroll",
      "Learners study, complete assessments and track progress",
      "Certificates are issued when eligible",
      "Organizations register, choose an LMS plan and invite users",
      "Organizations assign training, track completion and export reports",
    ],
    benefits: [
      "Free self-paced courses alongside the Learning Academy",
      "One LMS covers enrollment, delivery, progress and certificates",
      "Organizational reporting shows completion across teams",
    ],
    faqs: [
      {
        q: "Are there free courses on eDomo?",
        a: "Yes. eDomo includes free self-paced courses alongside the Learning Academy and the organizational LMS.",
      },
      {
        q: "What can organizations do with the LMS?",
        a: "Organizations register, choose an LMS plan, invite users, assign training, track completion and export reports.",
      },
    ],
    externalUrl: "",
    privacyUrl: "",
    termsUrl: "",
    status: "in-development",
  },
  {
    slug: "edomii",
    name: "eDomii",
    focus: "Mobile learning experience",
    icon: "Smartphone",
    wordmark: true,
    description:
      "The companion mobile learning application for eDomo, with lessons, progress, token-based access, daily rewards and eligible referral free tokens.",
    audience: "eDomo learners who want to study on mobile, with token-based lesson access and daily rewards.",
    keyFeatures: [
      "Mobile lessons and course catalog",
      "Token-based access with a wallet and ledger",
      "Daily rewards and eligible referral free tokens",
      "Progress tracking and notifications",
      "Server-validated token awards and spending",
    ],
    howItWorks: [
      "Install the app and create an account or sign in",
      "Choose a language and course, then receive eligible tokens",
      "Start lessons and consume tokens where required",
      "Track progress and earn eligible rewards",
      "Continue learning with daily rewards and eligible referral tokens",
    ],
    benefits: [
      "Purchased tokens do not expire unless clearly disclosed and lawful",
      "Token awards, spending and expiry rules are validated by the server",
      "Daily rewards and eligible referrals return free tokens",
    ],
    faqs: [
      {
        q: "Do purchased tokens expire?",
        a: "Purchased tokens should not expire unless clearly disclosed and lawful.",
      },
      {
        q: "How do referral tokens work?",
        a: "Eligible referrals grant free tokens. All token awards, spending and expiry rules are validated by the server.",
      },
    ],
    externalUrl: "",
    privacyUrl: "",
    termsUrl: "",
    status: "in-development",
  },
  {
    slug: "opsdomo",
    name: "OpsDomo",
    focus: "Workforce management",
    icon: "CalendarClock",
    logo: "/assets/logo-opsdomo.png",
    description:
      "Onboarding, availability, scheduling, attendance, timesheets, sector-specific labor reporting, forms and optional self-paced employee certification.",
    audience: "Organizations that need to schedule teams, track attendance and timesheets, and report on labor — with industry-specific options.",
    keyFeatures: [
      "Employee onboarding and availability capture",
      "Schedule publishing and clock in/out attendance",
      "Timesheet approval and report export",
      "Sector-specific labor reporting and forms",
      "Optional self-paced employee certification add-on",
    ],
    howItWorks: [
      "Set up the organization, select the industry, and configure locations and roles",
      "Invite employees and capture availability",
      "Publish schedules and record clock in/out",
      "Approve timesheets and export reports or payroll inputs",
      "Add optional self-paced employee certification",
    ],
    benefits: [
      "A free plan may support up to five users",
      "Hospitality-only sales and labor analytics remain optional",
      "Scheduling, attendance and timesheets live in one flow",
    ],
    faqs: [
      {
        q: "Is there a free plan?",
        a: "A free plan may support up to five users.",
      },
      {
        q: "Are hospitality analytics required?",
        a: "No. Hospitality-only sales and labor analytics remain an optional module.",
      },
    ],
    externalUrl: "",
    privacyUrl: "",
    termsUrl: "",
    status: "in-development",
  },
  {
    slug: "domiq",
    name: "DomIQ",
    focus: "Customer relationship management",
    icon: "Users",
    logo: "/assets/logo-domiq.png",
    description:
      "Leads, contacts, accounts, pipelines, activities, customer timeline, assignments, follow-ups, reporting and industry templates.",
    audience: "Teams that manage leads, customers and pipelines — with templates for healthcare, construction and trades, manufacturing, transportation, education, field services, staffing and custom industries.",
    keyFeatures: [
      "Leads, contacts and accounts in one system",
      "Pipeline, activity and customer timeline tracking",
      "Assignments, tasks and follow-ups",
      "Reporting and industry templates",
      "Users, roles and settings",
    ],
    howItWorks: [
      "Set up the organization and select an industry and subcategory",
      "Import or create leads and contacts, then assign owners",
      "Track activity and pipeline, and follow up",
      "Close deals and manage the customer lifecycle",
      "Review reports and manage users and roles",
    ],
    benefits: [
      "Industry templates cover healthcare (with healthcare subcategories), construction & trades, manufacturing, transportation, education, field services, staffing and custom setups",
      "A single customer timeline connects activities, follow-ups and deals",
      "Ownership and assignments keep follow-ups clear",
    ],
    faqs: [
      {
        q: "Which industries does DomIQ support?",
        a: "Healthcare (with healthcare subcategories), Construction & Trades, Manufacturing, Transportation, Education, Field Services, Staffing and Other/Custom.",
      },
      {
        q: "Can leads be imported?",
        a: "Yes. Organizations can import or create leads and contacts, then assign owners and track pipeline.",
      },
    ],
    externalUrl: "",
    privacyUrl: "",
    termsUrl: "",
    status: "in-development",
  },
  {
    slug: "rimrod",
    name: "rimrod",
    focus: "Creator media and short-story publishing",
    icon: "PenLine",
    wordmark: true,
    description:
      "Creator profiles, short-form media and user-authored short stories — with publishing, discovery, engagement and moderation.",
    audience: "Creators publishing short-form media and original short stories, and readers and viewers discovering work by genre and tag.",
    keyFeatures: [
      "Creator profiles with short-form media and short stories",
      "Rich-text story editor with drafts, autosave and revision history",
      "Chapter and series options, cover images and genre tags",
      "Discovery, engagement and author attribution",
      "Moderation queues, reporting, appeals and community guidelines",
    ],
    howItWorks: [
      "Creators sign up, set up a profile, and create a video or write an original short story",
      "Add title, genre tags, audience and content notices, then preview and publish",
      "Readers discover work, browse by genre or tag, and follow, save, react or comment",
      "Reports, copyright complaints and spam are handled through moderation queues and appeals",
    ],
    benefits: [
      "Creators keep ownership of their stories under clear licensing terms",
      "Publishing visibility, audience settings and content notices give creators control",
      "Reporting, age-appropriate controls and moderation protect the community",
    ],
    faqs: [
      {
        q: "Who owns stories published on rimrod?",
        a: "Stories carry author attribution, and creator ownership and licensing terms apply.",
      },
      {
        q: "How is content moderated?",
        a: "Through reporting, age-appropriate controls, copyright complaints, plagiarism and spam response, moderation queues, appeals and community guidelines.",
      },
    ],
    externalUrl: "",
    privacyUrl: "",
    termsUrl: "",
    status: "in-development",
  },
];

export const getPlatform = (slug) => PLATFORMS.find((p) => p.slug === slug);
