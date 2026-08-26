const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem("documind_token");
}

export function setToken(token: string) {
  window.localStorage.setItem("documind_token", token);
}

export function clearToken() {
  window.localStorage.removeItem("documind_token");
}

export function hasToken(): boolean {
  return getToken() !== null;
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(init.headers as Record<string, string> | undefined),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const response = await fetch(`${API_URL}${path}`, { ...init, headers });

  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body = await response.json();
      detail = body.detail ?? detail;
    } catch {
      // response had no JSON body
    }
    throw new ApiError(response.status, detail);
  }

  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export interface User {
  id: number;
  email: string;
  name: string;
  role: string;
  department_id: number | null;
  created_at: string;
}

export interface Repository {
  id: number;
  full_name: string;
  default_branch: string;
  last_processed_sha: string | null;
  department_id: number | null;
  created_at: string;
}

export interface DocumentationRun {
  id: number;
  repository_id: number;
  commit_sha: string;
  status: string;
  qa_score: number | null;
  revisions: number;
  error: string | null;
  created_at: string;
  completed_at: string | null;
}

export interface Document {
  id: number;
  repository_id: number;
  run_id: number;
  title: string;
  content: string;
  health_score: number;
  created_at: string;
}

export interface SearchResult {
  id: string;
  content: string;
  metadata: { repository_id: number; document_id: number; title: string };
  distance: number | null;
}

export interface PlatformOverview {
  total_repositories: number;
  total_documents: number;
  average_health_score: number;
  total_runs: number;
  failed_runs: number;
}

export interface RepositoryAnalytics {
  repository_id: number;
  run_count: number;
  average_score: number | null;
  average_revisions: number;
  trend: {
    run_id: number;
    commit_sha: string;
    score: number | null;
    status: string;
    created_at: string;
  }[];
}

export const api = {
  loginUrl: () => `${API_URL}/auth/login`,
  me: () => request<User>("/auth/me"),

  listRepositories: () => request<Repository[]>("/repos"),
  registerRepository: (full_name: string, default_branch = "main") =>
    request<Repository>("/repos", {
      method: "POST",
      body: JSON.stringify({ full_name, default_branch }),
    }),
  getRepository: (id: number) => request<Repository>(`/repos/${id}`),
  syncRepository: (id: number) =>
    request<DocumentationRun>(`/repos/${id}/sync`, { method: "POST" }),
  listDocuments: (id: number) => request<Document[]>(`/repos/${id}/documents`),
  listRuns: (id: number) => request<DocumentationRun[]>(`/repos/${id}/runs`),
  getRepositoryAnalytics: (id: number) =>
    request<RepositoryAnalytics>(`/repos/${id}/analytics`),

  search: (q: string, repository_id?: number) => {
    const params = new URLSearchParams({ q });
    if (repository_id) params.set("repository_id", String(repository_id));
    return request<SearchResult[]>(`/search?${params.toString()}`);
  },

  overview: () => request<PlatformOverview>("/analytics/overview"),
};
