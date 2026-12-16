import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { LogOut, RefreshCw } from "lucide-react";
import { INQUIRY_CATEGORIES, PLATFORMS } from "@/data/platforms";
import { authClient, authErrorMessage, fetchAdminSubmissions, fetchCurrentAdmin } from "@/lib/auth";
import { usePageMeta } from "@/lib/seo";

const categoryLabel = (v) => INQUIRY_CATEGORIES.find((c) => c.value === v)?.label || v;
const platformLabel = (v) => PLATFORMS.find((p) => p.slug === v)?.name || v;

export default function AdminDashboard() {
  usePageMeta("Admin dashboard", "domusgrex.ltd inquiries dashboard.");
  const [auth, setAuth] = useState(null); // null = checking
  const [submissions, setSubmissions] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [openId, setOpenId] = useState(null);
  const navigate = useNavigate();

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const rows = await fetchAdminSubmissions();
      setSubmissions(rows);
    } catch (err) {
      if (err.status === 401 || err.status === 403) {
        navigate("/admin/login", { replace: true });
        return;
      }
      setError(authErrorMessage(err, "Could not load inquiries. Please try again."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    (async () => {
      try {
        const user = await fetchCurrentAdmin();
        setAuth(user);
        await load();
      } catch {
        navigate("/admin/login", { replace: true });
      }
    })();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const logout = async () => {
    try {
      const result = await authClient.signOut();
      if (result?.error) throw result.error;
      navigate("/admin/login", { replace: true });
    } catch (err) {
      setError(authErrorMessage(err, "Could not sign out. Please try again."));
    }
  };

  if (!auth) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-mist" data-testid="admin-loading">
        <p className="text-sm text-graphite">Checking session…</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-mist" data-testid="admin-dashboard">
      <header className="border-b border-fog bg-white">
        <div className="mx-auto flex h-[68px] max-w-[1200px] items-center justify-between px-5 sm:px-8">
          <div className="flex items-center gap-4">
            <img src="/assets/domusgrex-logo.png" alt="domusgrex.ltd logo" width="571" height="68" className="h-7 w-auto" />
            <span className="rounded-full bg-cloud px-3 py-1 font-display text-xs font-bold uppercase tracking-[0.08em] text-navy">Admin</span>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/" data-testid="admin-view-site-link" className="hidden min-h-[40px] items-center rounded-lg px-4 text-sm font-medium text-graphite hover:text-navy sm:inline-flex">
              View site
            </Link>
            <button
              type="button"
              onClick={logout}
              data-testid="admin-logout-button"
              className="inline-flex min-h-[40px] items-center gap-2 rounded-lg border border-fog bg-white px-4 text-sm font-semibold text-navy transition-colors hover:border-teal-deep"
            >
              <LogOut size={15} aria-hidden="true" />
              Sign out
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-[1200px] px-5 py-10 sm:px-8">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="font-display text-3xl font-bold text-navy">Inquiries</h1>
            <p className="mt-1 text-sm text-graphite">
              Signed in as {auth.email} · {submissions.length} {submissions.length === 1 ? "inquiry" : "inquiries"}
            </p>
          </div>
          <button
            type="button"
            onClick={load}
            data-testid="admin-refresh-button"
            className="inline-flex min-h-[44px] items-center gap-2 rounded-lg bg-navy px-5 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-teal-deep"
          >
            <RefreshCw size={15} aria-hidden="true" />
            Refresh
          </button>
        </div>

        {error && (
          <div role="alert" data-testid="admin-error" className="mt-6 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800">
            {error}
          </div>
        )}

        {loading ? (
          <p className="mt-10 text-sm text-graphite" data-testid="admin-loading-list">Loading inquiries…</p>
        ) : submissions.length === 0 ? (
          <div className="mt-10 rounded-2xl border border-fog bg-white p-12 text-center shadow-card" data-testid="admin-empty-state">
            <h2 className="font-display text-xl font-bold text-navy">No inquiries yet</h2>
            <p className="mt-2 text-sm text-graphite">
              New contact-form submissions will appear here, with consent timestamps and routing details.
            </p>
          </div>
        ) : (
          <ul className="mt-8 space-y-4" data-testid="admin-submissions-list">
            {submissions.map((s) => (
              <li key={s.id} className="rounded-2xl border border-fog bg-white shadow-card" data-testid={`admin-submission-${s.id}`}>
                <button
                  type="button"
                  onClick={() => setOpenId(openId === s.id ? null : s.id)}
                  aria-expanded={openId === s.id}
                  data-testid={`admin-submission-toggle-${s.id}`}
                  className="flex w-full flex-wrap items-center gap-x-6 gap-y-2 rounded-2xl px-6 py-5 text-left"
                >
                  <span className="rounded-full bg-cloud px-3 py-1 font-display text-xs font-bold uppercase tracking-[0.06em] text-navy">
                    {categoryLabel(s.category)}
                  </span>
                  {s.platform && (
                    <span className="rounded-full border border-fog px-3 py-1 text-xs font-semibold text-graphite">
                      {platformLabel(s.platform)}
                    </span>
                  )}
                  <span className="font-semibold text-navy">{s.name}</span>
                  <span className="text-sm text-graphite">{s.email}</span>
                  <span className="ml-auto text-xs text-graphite">
                    {s.created_at ? new Date(s.created_at).toLocaleString() : ""}
                  </span>
                </button>
                {openId === s.id && (
                  <div className="space-y-4 border-t border-fog/70 px-6 py-5 text-sm" data-testid={`admin-submission-detail-${s.id}`}>
                    {s.organization && <p><span className="font-semibold text-navy">Organization:</span> <span className="text-graphite">{s.organization}</span></p>}
                    <div>
                      <p className="font-semibold text-navy">Message</p>
                      <p className="mt-1 whitespace-pre-wrap leading-relaxed text-graphite">{s.message}</p>
                    </div>
                    <div className="grid gap-2 border-t border-fog/70 pt-4 text-xs text-graphite sm:grid-cols-2">
                      <p>Consent: <span className="font-semibold text-navy">{s.consent ? "Yes" : "No"}</span></p>
                      <p>Consent time: <span className="font-semibold text-navy">{s.consent_at ? new Date(s.consent_at).toLocaleString() : "—"}</span></p>
                      <p>Policy version: <span className="font-semibold text-navy">{s.policy_version}</span></p>
                      <p>Fingerprint: <span className="font-semibold text-navy">{s.fingerprint}</span></p>
                    </div>
                  </div>
                )}
              </li>
            ))}
          </ul>
        )}
      </main>
    </div>
  );
}
