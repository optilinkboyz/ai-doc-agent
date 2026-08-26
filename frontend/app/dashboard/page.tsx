"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { api, ApiError, PlatformOverview, Repository } from "@/lib/api";
import { useAuth } from "@/lib/useAuth";

export default function DashboardPage() {
  const { isAuthenticated, loading: authLoading } = useAuth();
  const router = useRouter();

  const [repos, setRepos] = useState<Repository[] | null>(null);
  const [overview, setOverview] = useState<PlatformOverview | null>(null);
  const [fullName, setFullName] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.replace("/");
    }
  }, [authLoading, isAuthenticated, router]);

  const load = () => {
    api.listRepositories().then(setRepos).catch(() => setRepos([]));
    api.overview().then(setOverview).catch(() => setOverview(null));
  };

  useEffect(() => {
    if (isAuthenticated) load();
  }, [isAuthenticated]);

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await api.registerRepository(fullName.trim());
      setFullName("");
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to register repository");
    } finally {
      setSubmitting(false);
    }
  }

  if (authLoading || !isAuthenticated) return null;

  return (
    <div>
      <h1>Dashboard</h1>

      {overview && (
        <div className="stat-grid">
          <div className="stat">
            <div className="value">{overview.total_repositories}</div>
            <div className="label">Repositories</div>
          </div>
          <div className="stat">
            <div className="value">{overview.total_documents}</div>
            <div className="label">Documents</div>
          </div>
          <div className="stat">
            <div className="value">{overview.average_health_score}</div>
            <div className="label">Avg. Health Score</div>
          </div>
          <div className="stat">
            <div className="value">{overview.total_runs}</div>
            <div className="label">Pipeline Runs</div>
          </div>
        </div>
      )}

      <form onSubmit={handleAdd} style={{ display: "flex", gap: 8, marginBottom: 24 }}>
        <input
          type="text"
          placeholder="owner/repository"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          required
        />
        <button className="btn" type="submit" disabled={submitting || !fullName.trim()}>
          {submitting ? "Adding..." : "Add repo"}
        </button>
      </form>
      {error && <p className="error">{error}</p>}

      {repos === null && <p style={{ color: "var(--text-dim)" }}>Loading repositories...</p>}
      {repos !== null && repos.length === 0 && (
        <div className="empty">No repositories registered yet. Add one above to get started.</div>
      )}
      {repos?.map((repo) => (
        <Link key={repo.id} href={`/repos/${repo.id}`} className="card" style={{ display: "block" }}>
          <strong>{repo.full_name}</strong>
          <div style={{ color: "var(--text-dim)", fontSize: "0.85rem", marginTop: 4 }}>
            {repo.last_processed_sha
              ? `Last processed: ${repo.last_processed_sha.slice(0, 7)}`
              : "Not yet processed"}
          </div>
        </Link>
      ))}
    </div>
  );
}
