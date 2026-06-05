export type AuthUser = { id: number; email: string; full_name: string };
export type TokenResponse = { access_token: string; token_type: string; user: AuthUser };
export type RoleMatch = { role: string; match: number };
export type DashboardData = {
  profile: Record<string, unknown> | null;
  score: Record<string, number> | null;
  role_matches: RoleMatch[];
  latest_skill_gap: { existing_skills: string[]; missing_skills: string[]; priority_skills: string[]; target_role: string } | null;
  latest_roadmap: Record<string, { week: number; focus: string; outcome: string }[] | string> | null;
  latest_resume_review: { ats_score: number; missing_keywords: string[]; weak_bullet_points: string[]; formatting_issues: string[]; recommendations: string[] } | null;
  recent_activity: { action: string; details: Record<string, unknown>; created_at: string }[];
};

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export const tokenStore = {
  get: () => (typeof window === "undefined" ? null : localStorage.getItem("career_twin_token")),
  set: (token: string) => localStorage.setItem("career_twin_token", token),
  clear: () => localStorage.removeItem("career_twin_token")
};

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  const token = tokenStore.get();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (!(options.body instanceof FormData)) headers.set("Content-Type", "application/json");
  const response = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail ?? "Request failed");
  }
  return response.json();
}

export const api = {
  register: (payload: { email: string; full_name: string; password: string }) => request<TokenResponse>("/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload: { email: string; password: string }) => request<TokenResponse>("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  uploadResume: (file: File) => {
    const body = new FormData();
    body.append("file", file);
    return request<{ id: number; extracted: Record<string, unknown> }>("/resume/upload", { method: "POST", body });
  },
  generateCareer: () => request<{ profile: Record<string, unknown>; score: Record<string, unknown> }>("/career/generate", { method: "POST" }),
  dashboard: () => request<DashboardData>("/career/dashboard"),
  skillGap: (target_role: string) => request("/career/skill-gap", { method: "POST", body: JSON.stringify({ target_role }) }),
  roadmap: (target_role: string) => request("/career/roadmap", { method: "POST", body: JSON.stringify({ target_role }) }),
  review: () => request("/career/review", { method: "POST" })
};
