import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { authClient, authErrorMessage, fetchCurrentAdmin } from "@/lib/auth";
import { usePageMeta } from "@/lib/seo";

export default function AdminLogin() {
  usePageMeta("Admin sign in", "Sign in to the domusgrex.ltd admin dashboard.");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const result = await authClient.signIn.email({ email: email.trim(), password });
      if (result?.error) throw result.error;
      await fetchCurrentAdmin();
      navigate("/admin", { replace: true });
    } catch (err) {
      setError(authErrorMessage(err, "Sign-in failed. Please try again."));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-mist px-5" data-testid="admin-login-page">
      <div className="w-full max-w-[420px]">
        <div className="rounded-2xl border border-fog bg-white p-9 shadow-card">
          <img src="/assets/domusgrex-logo.png" alt="domusgrex.ltd logo" width="571" height="68" className="h-8 w-auto" />
          <h1 className="mt-8 font-display text-2xl font-bold text-navy">Admin sign in</h1>
          <p className="mt-2 text-sm text-graphite">Access the inquiries dashboard.</p>

          {error && (
            <div role="alert" data-testid="admin-login-error" className="mt-5 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800">
              {error}
            </div>
          )}

          <form onSubmit={onSubmit} className="mt-7 space-y-5" data-testid="admin-login-form">
            <div>
              <label htmlFor="admin-email" className="block text-sm font-semibold text-navy">Email</label>
              <input
                id="admin-email"
                data-testid="admin-email-input"
                type="email"
                autoComplete="username"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="mt-2 min-h-[48px] w-full rounded-lg border border-fog bg-white px-4 text-sm text-navy focus:border-teal-deep"
              />
            </div>
            <div>
              <label htmlFor="admin-password" className="block text-sm font-semibold text-navy">Password</label>
              <input
                id="admin-password"
                data-testid="admin-password-input"
                type="password"
                autoComplete="current-password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="mt-2 min-h-[48px] w-full rounded-lg border border-fog bg-white px-4 text-sm text-navy focus:border-teal-deep"
              />
            </div>
            <button
              type="submit"
              data-testid="admin-login-submit-button"
              disabled={busy}
              className="min-h-[48px] w-full rounded-lg bg-navy px-7 py-3 font-display text-sm font-semibold tracking-wide text-white transition-colors hover:bg-teal-deep disabled:cursor-not-allowed disabled:opacity-60"
            >
              {busy ? "Signing in…" : "Sign in"}
            </button>
          </form>
          <p className="mt-5 text-xs leading-relaxed text-graphite">
            Admin access is limited to owner-approved accounts. If your account is not authorized, contact the site owner to arrange access or account recovery.
          </p>
        </div>
        <p className="mt-6 text-center text-sm text-graphite">
          <Link to="/" data-testid="admin-login-back-link" className="font-medium text-teal-deep hover:text-navy">← Back to domusgrex.ltd</Link>
        </p>
      </div>
    </div>
  );
}
