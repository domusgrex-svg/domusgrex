import { Link } from "react-router-dom";
import { PLATFORMS, STATUS_LABELS } from "@/data/platforms";

// Written content under the home landing. Facts come from data/platforms.js and the About page: keep them in step.
const NEEDS = [
  {
    need: "I want one link that introduces me or my business",
    slug: "myprofile",
    text: "A public profile gathers your contact details and links in one place. You choose which fields people can see, then share it with a link or a QR code. A card with an NFC chip is optional.",
  },
  {
    need: "I need to find a local service, or I offer one",
    slug: "mayordomo",
    text: "Customers can compare independent providers before they send a request. Providers list their own services, set their area and availability, and decide which requests to accept.",
  },
  {
    need: "I want to learn, or train a team",
    slug: "edomo",
    text: "Individuals can take free self-paced courses. Organizations get a learning management system to assign training, follow completion and export reports.",
  },
  {
    need: "I'd rather study on my phone",
    slug: "edomii",
    text: "The mobile companion to eDomo brings lessons, progress and daily rewards to a phone. Lessons use tokens, and some of those are free.",
  },
  {
    need: "I schedule people for a living",
    slug: "opsdomo",
    text: "Availability, schedules, clock-ins and timesheets sit in one flow, so there is no retyping from one to the next. Industry-specific reports are there if you need them.",
  },
  {
    need: "Our leads and customers live in a spreadsheet",
    slug: "domiq",
    text: "A CRM keeps contacts, deals and follow-ups together, with a single timeline for each customer. Templates give several industries a starting point.",
  },
  {
    need: "I write or make short videos",
    slug: "rimrod",
    text: "Creators can publish short-form media and original short stories, with drafts, chapters and revision history. Readers browse by genre or tag, and authors stay credited.",
  },
];

const TOPICS = [
  ["Digital identity", "how to set up a professional profile, and what to leave out of it"],
  ["Customers and sales", "choosing a CRM, following up on time and keeping records tidy"],
  ["Work and scheduling", "planning shifts, onboarding new staff and keeping accurate timesheets"],
  ["Learning", "building a training habit, alone or as a team"],
  ["Privacy", "what Canadian small businesses should know about looking after personal information"],
];

export default function HomeGuide() {
  const platform = (slug) => PLATFORMS.find((p) => p.slug === slug);
  return (
    <div className="bg-white" data-testid="home-guide">
      <section className="shell section" aria-labelledby="home-about-heading">
        <div className="grid gap-10 lg:grid-cols-[0.8fr_1.2fr] lg:gap-20">
          <h2 id="home-about-heading" className="display-sm max-w-[18ch]">Seven products, each built for one job.</h2>
          <div className="max-w-[65ch] space-y-5 text-[16px] leading-[1.75] text-graphite">
            <p>
              domusgrex.ltd is a Canadian technology, media and business solutions company. We're developing separate
              platforms for digital profiles, local services, learning, workforce management, customer relationships and
              creative publishing.
            </p>
            <p>
              We keep them separate on purpose. A restaurant that needs a staff schedule shouldn't have to buy a whole
              suite to get one, and a writer's account shouldn't be tied to a company's customer list. Each product has
              its own registration and its own records. Where two of them can work together, the connection is something
              you switch on, with permission for a specific purpose.
            </p>
            <p>
              The platforms shown here are marked {STATUS_LABELS["in-development"].toLowerCase()}, and each one will
              open at its own address as it launches. If you'd like to see one sooner,{" "}
              <Link to="/contact" className="font-medium text-teal-deep underline underline-offset-4">ask for a demonstration</Link>.
            </p>
          </div>
        </div>
      </section>

      <section className="bg-mist" aria-labelledby="home-needs-heading">
        <div className="shell section">
          <h2 id="home-needs-heading" className="display-sm max-w-[24ch]">Start with what you need to do.</h2>
          <div className="mt-10 border-t border-[color:var(--hairline)]">
            {NEEDS.map(({ need, slug, text }) => (
              <article
                key={slug}
                className="grid gap-3 border-b border-[color:var(--hairline)] py-7 lg:grid-cols-[0.8fr_1.2fr] lg:gap-20"
              >
                <h3 className="font-display text-lg font-semibold tracking-[-0.01em] text-navy">{need}</h3>
                <div className="max-w-[65ch]">
                  <p className="text-[15.5px] leading-[1.7] text-graphite">{text}</p>
                  <Link to={`/platforms/${slug}`} className="link-arrow mt-3">
                    More about {platform(slug).name}
                  </Link>
                </div>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section className="shell section" aria-labelledby="home-blog-heading">
        <div className="grid gap-10 lg:grid-cols-[0.8fr_1.2fr] lg:gap-20">
          <h2 id="home-blog-heading" className="display-sm max-w-[18ch]">Guides you can use without our products.</h2>
          <div className="max-w-[65ch] text-[16px] leading-[1.75] text-graphite">
            <p>
              Our blog is written for Canadian small businesses, professionals, learners and creators. Each guide
              explains one task in plain language, and many include a checklist, a table or a worked example.
            </p>
            <ul className="mt-5 space-y-2">
              {TOPICS.map(([name, text]) => (
                <li key={name}>
                  <strong className="font-semibold text-navy">{name}:</strong> {text}.
                </li>
              ))}
            </ul>
            {/* The blog is rendered by the server, so this is a full page load. */}
            <a href="/blog" className="btn btn-primary mt-8">Read the guides</a>
          </div>
        </div>
      </section>
    </div>
  );
}
