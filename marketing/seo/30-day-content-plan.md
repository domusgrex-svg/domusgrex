# domusgrex.ltd: 30-day SEO content plan (16 Dec 2026 – 14 Jan 2027)

Prepared 15 Dec 2026 · Site: https://domusgrex.ltd · Blog: https://domusgrex.ltd/blog

## 1. What the site is and who it's for

**domusgrex.ltd** is a Canadian technology, media and business solutions company ("Connecting Ideas. Creating
Solutions."). The corporate site presents seven independent platforms, **all currently in development**:

| Platform | Focus | Natural audience |
|---|---|---|
| MyProfile | Digital identity: public profiles, links, QR codes, optional NFC cards | Professionals, freelancers, small business owners |
| Mayordomo | Service discovery marketplace (independent providers) | Households and small businesses hiring local services; independent providers |
| eDomo | Learning Academy (free self-paced courses) + business LMS | Learners; employers and training managers |
| eDomii | Mobile learning app for eDomo (tokens, daily rewards) | Learners on phones |
| OpsDomo | Workforce management (scheduling, attendance, timesheets) | Small employers, shift managers (OpsDomo has its own blog at opsdomo.ltd) |
| DomIQ | CRM with industry templates | Small sales teams in trades, healthcare, staffing, field services |
| rimrod | Creator media and short-story publishing | Writers, creators, readers |

**Target audience segments**

| Segment | Who | What they search for |
|---|---|---|
| Small business owners (1–50 staff), Canada | Trades, services, clinics, shops, agencies | "how to…" hire, train, follow up, stay compliant (privacy, CASL, accessibility) |
| Independent professionals & providers | Freelancers, contractors, cleaners, consultants | contractor status, getting clients, reviews, digital business cards |
| Training & HR leads | People who onboard and train teams | LMS, training plans, onboarding checklists, tracking certifications |
| Learners | Adults building skills or a language | free courses with certificates, microlearning, study habits |
| Creators & writers | New and hobby writers, short-form creators | publishing a short story, copyright, building an audience |

**Content principles**

- Answer one real question per article, fully, with a worked example, table or checklist. Canada-first (Ontario detail where rules differ by province).
- Facts from official or primary sources (Canada.ca, priv.gc.ca, ised-isde.canada.ca, ontario.ca, CRA, WSIB, W3C). Link them. Never invent figures; when numbers change yearly, say "check the current rate" and link the source.
- **Never say or imply a platform is live, launched or downloadable.** Describe platforms only with the facts on `/platforms/<slug>` and say they are in development. No pricing, plans, fees, trials or subscription wording (enforced by `tests/test_site.py`).
- 900–2,200 words, 3+ `##` sections, 1+ external source, links to 2+ earlier posts and to one `/platforms/<slug>`, `/platforms`, `/about` or `/contact`.
- The page template adds the "general information, not advice" disclaimer.

## 2. Keyword clusters (pillar → supporting topics)

Search volumes aren't available without a paid keyword tool; priorities are set by search intent, Canadian specificity
(less competition than US-wide results) and fit with a platform. Re-rank monthly from Search Console queries.

| # | Cluster | Pillar keyword | Supporting keywords | Platform |
|---|---|---|---|---|
| A | Digital identity & networking | digital business card | nfc vs qr code business card, qr code business card, professional email signature, linkedin profile tips, networking event follow-up | MyProfile |
| B | Local services & independent work | how to choose a contractor | employee vs independent contractor canada, wsib clearance certificate, questions to ask a cleaning service, start a service business canada, independent contractor agreement, customer reviews | Mayordomo |
| C | Learning & training | what is a learning management system | employee training plan template, onboarding checklist, free online courses with certificates canada, track training and certifications, measure training effectiveness | eDomo, OpsDomo |
| D | Mobile & self-directed learning | microlearning | daily learning habit, learn a language on your phone, new year learning goals | eDomii |
| E | Workforce basics | employee onboarding checklist | holiday shift scheduling, timesheet basics | OpsDomo |
| F | CRM & sales follow-up | what is a crm | crm for small business canada, sales pipeline stages, lead follow-up email, spreadsheet to crm, crm for trades | DomIQ |
| G | Creators & publishing | how to publish a short story online | copyright canada writers, write a short story, content moderation basics | rimrod |
| H | Privacy, compliance & security | pipeda small business | casl compliance, privacy policy for small business website, small business cybersecurity canada, phishing scams, website accessibility ontario | All (trust) |
| I | Small business technology | choose small business software | year-end business checklist canada, digital tools for small business | All |

## 3. Customer questions to answer (from the contact-form categories, platform FAQs and common searches)

- Is the person I'm hiring an employee or a contractor, and does it matter?
- What should I check before I let a contractor or cleaner into my home or office?
- Do I need a digital business card, and is NFC worth it over a QR code?
- What's an LMS, and when does a small team need one?
- How do I build a training plan and prove people completed it?
- How do I stop losing leads because nobody followed up?
- Can I email everyone who ever gave me their address? (CASL)
- What does a small business actually have to do under PIPEDA?
- How do I publish my writing online without giving away my rights?
- Which security basics matter most for a five-person business?

## 4. The 30-day calendar

Launch set (published 15 Dec 2026, live): digital business card guide · NFC vs QR code business cards ·
employee vs independent contractor (CRA) · how to choose a local service provider · what is an LMS ·
employee training plan template · microlearning on your phone · what is a CRM · CASL for small businesses ·
PIPEDA basics · how to publish a short story online.

One new article a day. The daily writer (see `docs/automation.md`) takes the **first row whose Status is "To write"**,
writes `content/blog/<slug>.md` with `date:` = that row's date, and sets the row to "Published".

| Day | Date | Status | Slug | Title (working) | Primary keyword | Cluster | Customer question it answers |
|---|---|---|---|---|---|---|---|
| 1 | 2026-12-16 | Published | `networking-event-contact-sharing` | How to Swap Contact Details at Networking Events (Without Losing Them) | networking event follow up | A | What's the fastest way to exchange details and actually follow up? |
| 2 | 2026-12-17 | Published | `questions-to-ask-cleaning-service` | 15 Questions to Ask Before Hiring a Cleaning Service | questions to ask a cleaning service | B | How do I pick a reliable cleaner for my home or office? |
| 3 | 2026-12-18 | Published | `new-employee-onboarding-checklist` | New Employee Onboarding Checklist: Day 1, Week 1, Month 1 | new employee onboarding checklist | C | What should a new hire's first month look like? |
| 4 | 2026-12-19 | Published | `sales-pipeline-stages` | Sales Pipeline Stages Explained for Service Businesses | sales pipeline stages | F | Which stages should my pipeline have? |
| 5 | 2026-12-20 | Published | `privacy-policy-small-business-website` | How to Write a Privacy Policy for a Small Business Website | privacy policy for small business website | H | What has to be in my website's privacy policy? |
| 6 | 2026-12-21 | Published | `new-year-learning-goals` | New Year Learning Goals: A 30-Day Plan You'll Actually Keep | new year learning goals | D | How do I stick to a learning resolution? |
| 7 | 2026-12-22 | Published | `lead-follow-up-email` | How to Write a Lead Follow-Up Email That Gets a Reply | lead follow up email | F | What should I send after a quote or inquiry? (CASL-safe) |
| 8 | 2026-12-23 | Published | `holiday-shift-scheduling-small-team` | Holiday Shift Scheduling for Small Teams: A Fair Rotation | holiday shift scheduling | E | How do I split holiday shifts fairly? |
| 9 | 2026-12-24 | Published | `copyright-basics-canadian-creators` | Copyright Basics for Canadian Writers and Creators | copyright canada writers | G | Do I own what I post, and how long does copyright last? |
| 10 | 2026-12-25 | Published | `professional-email-signature` | How to Set Up a Professional Email Signature | professional email signature | A | What belongs in an email signature? |
| 11 | 2026-12-26 | Published | `start-local-service-business-canada` | How to Start a Local Service Business in Canada: First Steps | start a service business canada | B | What do I need to register and set up? (link CRA business number and GST/HST pages) |
| 12 | 2026-12-27 | Published | `free-online-courses-with-certificates` | Free Online Courses With Certificates: How to Judge Their Value | free online courses with certificates canada | C | Are free certificates worth anything to employers? |
| 13 | 2026-12-28 | Published | `small-business-cybersecurity-basics` | Cybersecurity Basics for Small Businesses: The Controls That Matter | small business cybersecurity canada | H | Which security steps matter most? (Canadian Centre for Cyber Security baseline) |
| 14 | 2026-12-29 | Published | `track-employee-training-certifications` | How to Track Employee Training and Certification Expiry Dates | track employee certifications | C | How do I know whose training is about to expire? |
| 15 | 2026-12-30 | To write | `get-more-customer-reviews` | How to Get More Customer Reviews (the Honest Way) | how to get more customer reviews | B | How do I get reviews without breaking platform or Competition Bureau rules? |
| 16 | 2026-12-31 | To write | `year-end-checklist-small-business-canada` | Year-End Admin Checklist for Canadian Small Businesses | year end checklist small business canada | I | What should I tidy up before January? (no hard-coded tax figures) |
| 17 | 2027-01-01 | To write | `build-a-daily-learning-habit` | How to Build a Daily Learning Habit That Lasts | daily learning habit | D | How do I make learning automatic? |
| 18 | 2027-01-02 | To write | `choose-small-business-software` | How to Choose Software for Your Small Business: A Buyer's Checklist | choose small business software | I | How do I compare tools without regret? |
| 19 | 2027-01-03 | To write | `write-a-short-story-step-by-step` | How to Write a Short Story: A Step-by-Step Guide for Beginners | how to write a short story | G | Where do I start with my first story? |
| 20 | 2027-01-04 | To write | `spreadsheet-to-crm` | Moving Customer Data From Spreadsheets to a CRM | spreadsheet to crm | F | How do I migrate without losing history? |
| 21 | 2027-01-05 | To write | `website-accessibility-small-business` | Website Accessibility for Small Businesses: WCAG in Plain Language | website accessibility small business ontario | H | Does my site have to be accessible, and where do I start? |
| 22 | 2027-01-06 | To write | `linkedin-profile-vs-digital-business-card` | LinkedIn Profile vs Digital Business Card: Do You Need Both? | linkedin profile tips | A | Isn't LinkedIn enough? |
| 23 | 2027-01-07 | To write | `independent-contractor-agreement-checklist` | Independent Contractor Agreements: What to Include | independent contractor agreement canada | B | What goes in a contractor agreement? (not legal advice) |
| 24 | 2027-01-08 | To write | `timesheet-basics-small-business` | Timesheets 101: Tracking Hours Accurately in a Small Business | timesheet basics | E | How do I record hours properly? |
| 25 | 2027-01-09 | To write | `measure-training-effectiveness` | How to Measure Whether Training Worked | measure training effectiveness | C | How do I know training changed anything? |
| 26 | 2027-01-10 | To write | `content-moderation-basics` | Content Moderation Basics for Online Communities | content moderation basics | G | How do communities handle reports and appeals? |
| 27 | 2027-01-11 | To write | `crm-for-trades-and-field-services` | CRM for Trades and Field Services: What's Different | crm for trades | F | Does a contractor need a different CRM setup? |
| 28 | 2027-01-12 | To write | `qr-code-best-practices-print` | QR Code Best Practices for Printed Marketing | qr code best practices | A | How big should a QR code be, and why won't mine scan? |
| 29 | 2027-01-13 | To write | `phishing-scams-small-business` | Phishing Scams Targeting Small Businesses: How to Spot and Stop Them | phishing scams small business | H | What do these scams look like and what do I do? |
| 30 | 2027-01-14 | To write | `seo-month-one-review` | (Internal, not published) Month-one review and next month's plan | n/a | n/a | Use Search Console queries and the reports to write the next 30 rows. Mark this row Published once the new plan is added. |

## 5. On-page checklist for every article

- [ ] Title ≤ 65 characters, primary keyword near the start
- [ ] Meta description 120–160 characters with the keyword and a reason to click (the test allows 70–165)
- [ ] Slug = short keyword phrase
- [ ] One H1 (template), 3+ H2 sections, keyword in the first 100 words
- [ ] A worked example, table or checklist
- [ ] Links to 2+ earlier posts, one platform/about/contact page, and 1+ official source
- [ ] Platforms described only as "in development", using facts from `/platforms/<slug>`; no pricing wording; no invented facts or figures
- [ ] `uv run pytest -q tests/test_site.py` passes

## 6. Distribution (owner, optional, 10 min/week)

- Share the week's best article on LinkedIn (company page + personal) with one takeaway in the post text.
- Answer one matching question a week in a relevant community, linking only when the article truly answers it.
- Ask one partner a month (accountant, chamber of commerce, business association, writing group) to link a useful guide.
- Cross-link from opsdomo.ltd's blog to the training and onboarding guides here, and back.
