import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import axios from "axios";
import { ArrowRight, CheckCircle2, Clock, Mail, ShieldCheck } from "lucide-react";
import { INQUIRY_CATEGORIES, PLATFORMS, SITE } from "@/data/platforms";
import { Reveal } from "@/components/motion";
import { usePageMeta } from "@/lib/seo";

const API = "/api";

const initialForm = {
  category: "",
  platform: "",
  name: "",
  email: "",
  organization: "",
  message: "",
  consent: false,
  website: "", // honeypot
};

function validate(form) {
  const errors = {};
  if (!form.category) errors.category = "Please choose an inquiry category.";
  if (form.category === "platform-support" && !form.platform) errors.platform = "Please choose the platform your message is about.";
  if (!form.name.trim()) errors.name = "Please enter your name.";
  if (!form.email.trim()) errors.email = "Please enter your email address.";
  else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())) errors.email = "Please enter a valid email address.";
  if (!form.message.trim()) errors.message = "Please tell us how we can help.";
  else if (form.message.trim().length < 10) errors.message = "Please add a little more detail (at least 10 characters).";
  if (!form.consent) errors.consent = "Please confirm you agree to the privacy policy.";
  return errors;
}

function formatApiErrorDetail(detail) {
  if (detail == null) return "Something went wrong. Please try again.";
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) return detail.map((e) => (e && typeof e.msg === "string" ? e.msg : JSON.stringify(e))).filter(Boolean).join(" ");
  if (detail && typeof detail.msg === "string") return detail.msg;
  return String(detail);
}

const ASSURANCES = [
  { icon: Clock, title: "Routed to the right team", text: "General, demo, partnership, press, support and privacy requests each have a defined owner." },
  { icon: ShieldCheck, title: "Consent recorded", text: "Your privacy choice is stored with a timestamp and the policy version shown to you." },
  { icon: Mail, title: "Prefer email?", text: "Write to us directly and we will reply from the same address." },
];

export default function Contact() {
  usePageMeta("Contact", "Contact domusgrex.ltd — general inquiries, demonstrations, partnerships, press, platform support routing and privacy requests.");
  const [form, setForm] = useState(initialForm);
  const [errors, setErrors] = useState({});
  const [status, setStatus] = useState("idle"); // idle | submitting | success | error
  const [serverError, setServerError] = useState("");
  const mountedAt = useRef(Date.now());

  useEffect(() => {
    if (form.category !== "platform-support" && form.platform) setForm((f) => ({ ...f, platform: "" }));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [form.category]);

  const set = (key) => (e) => {
    const value = e.target.type === "checkbox" ? e.target.checked : e.target.value;
    setForm((f) => ({ ...f, [key]: value }));
  };

  const blur = (key) => () => {
    const errs = validate({ ...form, consent: true }); // validate only this field's rule
    setErrors((prev) => {
      const next = { ...prev };
      if (key === "name") errs.name ? (next.name = errs.name) : delete next.name;
      if (key === "email") errs.email ? (next.email = errs.email) : delete next.email;
      if (key === "message") errs.message ? (next.message = errs.message) : delete next.message;
      return next;
    });
  };

  const onSubmit = async (e) => {
    e.preventDefault();
    setServerError("");
    const errs = validate(form);
    setErrors(errs);
    if (Object.keys(errs).length > 0) {
      setStatus("error");
      return;
    }
    setStatus("submitting");
    try {
      await axios.post(`${API}/contact`, {
        category: form.category,
        platform: form.platform || null,
        name: form.name.trim(),
        email: form.email.trim(),
        organization: form.organization.trim() || null,
        message: form.message.trim(),
        consent: form.consent,
        website: form.website,
        elapsed_ms: Date.now() - mountedAt.current,
      });
      setStatus("success");
    } catch (err) {
      setServerError(formatApiErrorDetail(err.response?.data?.detail));
      setStatus("error");
    }
  };

  if (status === "success") {
    return (
      <div className="bg-white pt-[var(--nav-h)]" data-testid="contact-success-page">
        <section className="wash relative overflow-hidden">
          <div aria-hidden="true" className="grid-lines pointer-events-none absolute inset-0 opacity-60" />
          <div className="shell-tight relative flex flex-col items-start py-24 lg:py-32">
            <span className="flex h-14 w-14 items-center justify-center rounded-full border border-teal/30 bg-teal-deep/[0.08]">
              <CheckCircle2 size={26} className="text-teal-deep" aria-hidden="true" />
            </span>
            <p className="eyebrow mt-8">Message sent</p>
            <h1 className="display-sm mt-4">Message received.</h1>
            <p className="lead mt-5 max-w-[56ch]">
              Thank you for contacting domusgrex.ltd. Your inquiry has been recorded with your consent, and the right
              team will review it. If your message needs platform support routing, we'll direct it to the appropriate platform team.
            </p>
            <div className="mt-9 flex flex-wrap gap-3">
              <Link to="/" data-testid="contact-success-home-link" className="btn btn-primary group">
                Back to home
                <ArrowRight size={16} aria-hidden="true" className="transition-transform duration-200 group-hover:translate-x-1" />
              </Link>
              <Link to="/platforms" className="btn btn-ghost">
                Review the portfolio
              </Link>
            </div>
          </div>
        </section>
      </div>
    );
  }

  return (
    <div className="bg-white pt-[var(--nav-h)]" data-testid="contact-page">
      <section className="wash relative overflow-hidden border-b border-[color:var(--hairline)]">
        <div aria-hidden="true" className="grid-lines pointer-events-none absolute inset-0 opacity-60" />
        <div className="shell relative grid gap-14 py-16 lg:grid-cols-[0.92fr_1.08fr] lg:gap-16 lg:py-20">
          {/* Left: context */}
          <div>
            <Reveal>
              <p className="eyebrow">Contact</p>
              <h1 className="display-sm mt-5 max-w-[18ch]">Tell us what you're looking for.</h1>
              <p className="lead mt-6 max-w-[50ch]">
                General inquiries, demonstration requests, partnerships, press, platform support routing and privacy
                requests all start here. We route each message to the right team.
              </p>
            </Reveal>

            <Reveal delay={0.08}>
              <ul className="mt-10 space-y-px overflow-hidden rounded-xl border border-[color:var(--hairline)] bg-[color:var(--hairline)]">
                {ASSURANCES.map((a) => (
                  <li key={a.title} className="flex items-start gap-4 bg-white/90 p-5">
                    <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-teal-deep/[0.08] text-teal-deep">
                      <a.icon size={16} aria-hidden="true" />
                    </span>
                    <div>
                      <p className="font-display text-[13.5px] font-semibold text-navy">{a.title}</p>
                      <p className="mt-1 text-[13px] leading-relaxed text-graphite">{a.text}</p>
                    </div>
                  </li>
                ))}
              </ul>
            </Reveal>

            <Reveal delay={0.14}>
              <div className="mt-6 rounded-xl bg-midnight p-6 text-white">
                <p className="font-display text-[11px] font-bold uppercase tracking-[0.16em] text-teal-aqua">Direct email</p>
                <a
                  href={`mailto:${SITE.email}`}
                  data-testid="contact-email-link"
                  className="mt-3 inline-flex min-h-[40px] items-center gap-2.5 font-display text-[15px] font-semibold text-white transition-colors hover:text-teal-aqua"
                >
                  <Mail size={16} aria-hidden="true" />
                  {SITE.email}
                </a>
                <p className="mt-4 border-t border-white/10 pt-4 text-[12.5px] leading-relaxed text-white/60">
                  domusgrex.ltd is a Canadian company. Privacy requests are handled under PIPEDA and applicable
                  provincial law; electronic messages follow CASL requirements.
                </p>
              </div>
            </Reveal>
          </div>

          {/* Right: form */}
          <Reveal delay={0.06}>
            <form
              onSubmit={onSubmit}
              noValidate
              className="rounded-xl border border-[color:var(--hairline)] bg-white/95 p-6 shadow-[0_26px_60px_-40px_rgba(0,45,91,0.55)] backdrop-blur sm:p-9"
              data-testid="contact-form"
            >
              <div className="flex items-center justify-between border-b border-[color:var(--hairline)] pb-5">
                <h2 className="font-display text-[15px] font-semibold text-navy">Send a message</h2>
                <span className="font-display text-[10px] font-bold uppercase tracking-[0.16em] text-graphite">
                  * Required
                </span>
              </div>

              {(status === "error" && (Object.keys(errors).length > 0 || serverError)) && (
                <div role="alert" data-testid="contact-error-summary" className="mt-5 rounded-lg border border-red-200 bg-red-50 p-4 text-[13px] text-red-800">
                  <p className="font-semibold">Please review the form:</p>
                  <ul className="mt-1 list-inside list-disc space-y-0.5">
                    {Object.values(errors).map((msg) => <li key={msg}>{msg}</li>)}
                    {serverError && <li>{serverError}</li>}
                  </ul>
                </div>
              )}

              {/* Honeypot — invisible to humans */}
              <div aria-hidden="true" className="absolute -left-[9999px] top-auto h-px w-px overflow-hidden">
                <label htmlFor="contact-website">Website</label>
                <input
                  id="contact-website"
                  type="text"
                  tabIndex={-1}
                  autoComplete="off"
                  value={form.website}
                  onChange={set("website")}
                />
              </div>

              <div className="mt-6 space-y-5">
                <div>
                  <label htmlFor="contact-category" className="field-label">
                    Inquiry category <span aria-hidden="true" className="text-teal-deep">*</span>
                  </label>
                  <select
                    id="contact-category"
                    data-testid="contact-category-select"
                    value={form.category}
                    onChange={set("category")}
                    aria-invalid={!!errors.category}
                    aria-describedby={errors.category ? "contact-category-error" : undefined}
                    className="field mt-2"
                  >
                    <option value="">Choose a category…</option>
                    {INQUIRY_CATEGORIES.map((c) => <option key={c.value} value={c.value}>{c.label}</option>)}
                  </select>
                  {errors.category && <p id="contact-category-error" data-testid="contact-category-error" className="mt-1.5 text-[13px] text-red-700">{errors.category}</p>}
                </div>

                {form.category === "platform-support" && (
                  <div>
                    <label htmlFor="contact-platform" className="field-label">
                      Platform <span aria-hidden="true" className="text-teal-deep">*</span>
                    </label>
                    <select
                      id="contact-platform"
                      data-testid="contact-platform-select"
                      value={form.platform}
                      onChange={set("platform")}
                      aria-invalid={!!errors.platform}
                      aria-describedby={errors.platform ? "contact-platform-error" : undefined}
                      className="field mt-2"
                    >
                      <option value="">Choose a platform…</option>
                      {PLATFORMS.map((p) => <option key={p.slug} value={p.slug}>{p.name}</option>)}
                    </select>
                    {errors.platform && <p id="contact-platform-error" data-testid="contact-platform-error" className="mt-1.5 text-[13px] text-red-700">{errors.platform}</p>}
                  </div>
                )}

                <div className="grid gap-5 sm:grid-cols-2">
                  <div>
                    <label htmlFor="contact-name" className="field-label">
                      Name <span aria-hidden="true" className="text-teal-deep">*</span>
                    </label>
                    <input
                      id="contact-name"
                      data-testid="contact-name-input"
                      type="text"
                      autoComplete="name"
                      value={form.name}
                      onChange={set("name")}
                      onBlur={blur("name")}
                      aria-invalid={!!errors.name}
                      aria-describedby={errors.name ? "contact-name-error" : undefined}
                      className="field mt-2"
                    />
                    {errors.name && <p id="contact-name-error" data-testid="contact-name-error" className="mt-1.5 text-[13px] text-red-700">{errors.name}</p>}
                  </div>
                  <div>
                    <label htmlFor="contact-email" className="field-label">
                      Email <span aria-hidden="true" className="text-teal-deep">*</span>
                    </label>
                    <input
                      id="contact-email"
                      data-testid="contact-email-input"
                      type="email"
                      autoComplete="email"
                      value={form.email}
                      onChange={set("email")}
                      onBlur={blur("email")}
                      aria-invalid={!!errors.email}
                      aria-describedby={errors.email ? "contact-email-error" : undefined}
                      className="field mt-2"
                    />
                    {errors.email && <p id="contact-email-error" data-testid="contact-email-error" className="mt-1.5 text-[13px] text-red-700">{errors.email}</p>}
                  </div>
                </div>

                <div>
                  <label htmlFor="contact-organization" className="field-label">
                    Organization <span className="font-sans text-[11px] font-normal normal-case tracking-normal text-graphite">(optional)</span>
                  </label>
                  <input
                    id="contact-organization"
                    data-testid="contact-organization-input"
                    type="text"
                    autoComplete="organization"
                    value={form.organization}
                    onChange={set("organization")}
                    className="field mt-2"
                  />
                </div>

                <div>
                  <label htmlFor="contact-message" className="field-label">
                    Message <span aria-hidden="true" className="text-teal-deep">*</span>
                  </label>
                  <textarea
                    id="contact-message"
                    data-testid="contact-message-input"
                    rows={6}
                    value={form.message}
                    onChange={set("message")}
                    onBlur={blur("message")}
                    aria-invalid={!!errors.message}
                    aria-describedby={errors.message ? "contact-message-error" : undefined}
                    className="field mt-2 py-3 leading-relaxed"
                  />
                  {errors.message && <p id="contact-message-error" data-testid="contact-message-error" className="mt-1.5 text-[13px] text-red-700">{errors.message}</p>}
                </div>

                <div>
                  <label htmlFor="contact-consent" className="flex cursor-pointer items-start gap-3 rounded-lg border border-[color:var(--hairline)] bg-mist/60 p-4">
                    <input
                      id="contact-consent"
                      data-testid="contact-consent-checkbox"
                      type="checkbox"
                      checked={form.consent}
                      onChange={set("consent")}
                      aria-invalid={!!errors.consent}
                      aria-describedby={errors.consent ? "contact-consent-error" : undefined}
                      className="mt-0.5 h-[18px] w-[18px] shrink-0 rounded border-fog accent-teal-deep"
                    />
                    <span className="text-[13px] leading-relaxed text-graphite">
                      I agree that domusgrex.ltd may store and process this inquiry as described in the{" "}
                      <Link to="/privacy" data-testid="contact-privacy-link" className="font-semibold text-teal-deep underline-offset-2 hover:underline">privacy policy</Link>. <span aria-hidden="true" className="text-teal-deep">*</span>
                    </span>
                  </label>
                  {errors.consent && <p id="contact-consent-error" data-testid="contact-consent-error" className="mt-1.5 text-[13px] text-red-700">{errors.consent}</p>}
                </div>

                <button
                  type="submit"
                  data-testid="contact-submit-button"
                  disabled={status === "submitting"}
                  className="btn btn-primary group w-full disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:translate-y-0 disabled:hover:bg-navy disabled:hover:shadow-none"
                >
                  {status === "submitting" ? "Sending…" : "Send message"}
                  {status !== "submitting" && (
                    <ArrowRight size={16} aria-hidden="true" className="transition-transform duration-200 group-hover:translate-x-1" />
                  )}
                </button>
                <p className="text-center text-[11.5px] leading-relaxed text-graphite">
                  We reply from {SITE.email}. This form is protected against automated spam.
                </p>
              </div>
            </form>
          </Reveal>
        </div>
      </section>
    </div>
  );
}
