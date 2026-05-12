/**
 * src/lib/api.ts
 * Typed fetch wrapper — no openapi-ts needed.
 * Usage: api.get<MyType>("/api/v1/...") or api.post<MyType>("/api/v1/...", body)
 */

const BASE = "";

function getToken(): string | null {
  return localStorage.getItem("synapwork_token");
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const token = getToken();
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    ...(body ? { body: JSON.stringify(body) } : {}),
  });

  if (res.status === 401) {
    // Token expired or invalid — redirect to login
    localStorage.removeItem("synapwork_token");
    window.location.href = "/login";
    throw new Error("Unauthorized");
  }

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }

  return res.json() as Promise<T>;
}

export const api = {
  get: <T>(path: string) => request<T>("GET", path),
  post: <T>(path: string, body?: unknown) => request<T>("POST", path, body),
  patch: <T>(path: string, body: unknown) => request<T>("PATCH", path, body),
  delete: <T>(path: string) => request<T>("DELETE", path),
};

/**
 * apiClient — shorthand used across pages.
 * GET by default; pass {method, body} for mutations.
 */
export async function apiClient<T>(
  path: string,
  options?: { method?: string; body?: string }
): Promise<T> {
  const token = getToken();
  const res = await fetch(`/api/v1${path}`, {
    method: options?.method ?? "GET",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    ...(options?.body ? { body: options.body } : {}),
  });

  if (res.status === 401) {
    localStorage.removeItem("synapwork_token");
    window.location.href = "/login";
    throw new Error("Unauthorized");
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

/** Token key used everywhere — single source of truth */
export const TOKEN_KEY = "synapwork_token";

/** OAuth2 form-encoded login — used by login.tsx */
export async function loginUser(email: string, password: string): Promise<string> {
  const form = new URLSearchParams({ username: email, password });
  const res = await fetch("/api/v1/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: form.toString(),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Login failed" }));
    throw new Error(err.detail || "Login failed");
  }
  const { access_token } = await res.json();
  return access_token;
}
