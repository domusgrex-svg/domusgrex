// Built-in admin sign-in (backend/local_auth.py): an HttpOnly session cookie set by the server.

async function postJSON(url, body) {
  const response = await fetch(url, {
    method: "POST",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify(body || {}),
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(responseErrorMessage(data, `Request failed (HTTP ${response.status}).`));
    error.status = response.status;
    throw error;
  }
  return data;
}

export const signIn = (email, password) => postJSON("/api/auth/login", { email, password });
export const signOut = () => postJSON("/api/auth/logout");

export function responseErrorMessage(data, fallback) {
  if (typeof data?.detail === "string" && data.detail.trim()) return data.detail;
  if (typeof data?.message === "string" && data.message.trim()) return data.message;
  if (typeof data?.error === "string" && data.error.trim()) return data.error;
  return fallback;
}

export async function fetchCurrentAdmin() {
  const response = await fetch("/api/auth/me", { credentials: "same-origin", headers: { Accept: "application/json" } });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(responseErrorMessage(data, `Could not verify administrative access (HTTP ${response.status}).`));
    error.status = response.status;
    throw error;
  }
  return data.user;
}

export async function fetchAdminSubmissions() {
  const response = await fetch("/api/admin/submissions", { credentials: "same-origin", headers: { Accept: "application/json" } });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(responseErrorMessage(data, `Could not load inquiries (HTTP ${response.status}).`));
    error.status = response.status;
    throw error;
  }
  return data.submissions || [];
}

export function authErrorMessage(error, fallback) {
  const message = error?.message;
  return typeof message === "string" && message.trim() ? message : fallback;
}
