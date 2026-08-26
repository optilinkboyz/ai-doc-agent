"use client";

import { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import {
  api,
  ApiError,
  Document,
  DocumentationRun,
  Repository,
  RepositoryAnalytics,
} from "@/lib/api";
import { ScoreBadge } from "@/components/ScoreBadge";
import { useAuth } from "@/lib/useAuth";

export default function RepositoryDetailPage() {
  const params = useParams<{ id: string }>();
  const repositoryId = Number(params.id);
  const { isAuthenticated, loading: authLoading } = useAuth();

  const [repo, setRepo] = useState<Repository | null>(null);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [runs, setRuns] = useState<DocumentationRun[]>([]);
  const [analytics, setAnalytics] = useState<RepositoryAnalytics | null>(null);
  const [syncing, setSyncing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [expanded, setExpanded] = useState<number | null>(null);

  const load = useCallback(() => {
    api.getRepository(repositoryId).then(setRepo).catch(() => setRepo(null));
    api.listDocuments(repositoryId).then(setDocuments).catch(() => setDocuments([]));
    api.listRuns(repositoryId).then(setRuns).catch(() => setRuns([]));
    api.getRepositoryAnalytics(repositoryId).then(setAnalytics).catch(() => setAnalytics(null));
  }, [repositoryId]);

  useEffect(() => {
    if (isAuthenticated && repositoryId) load();
  }, [isAuthenticated, repositoryId, load]);

  async function handleSync() {
    setSyncing(true);
    setError(null);
    try {
      await api.syncRepository(repositoryId);
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Sync failed");
    } finally {
      setSyncing(false);
    }
  }

  if (authLoading || !isAuthenticated) return null;

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h1>{repo?.full_name ?? "Loading..."}</h1>
        <button className="btn" onClick={handleSync} disabled={syncing}>
          {syncing ? "Syncing..." : "Sync now"}
        </button>
      </div>
      {error && <p className="error">{error}</p>}

      {analytics && (
        <div className="stat-grid">
          <div className="stat">
            <div className="value">{analytics.run_count}</div>
            <div className="label">Runs</div>
          </div>
          <div className="stat">
            <div className="value">{analytics.average_score ?? "--"}</div>
            <div className="label">Avg. score</div>
          </div>
          <div className="stat">
            <div className="value">{analytics.average_revisions}</div>
            <div className="label">Avg. revisions</div>
          </div>
        </div>
      )}

      <h2>Documents</h2>
      {documents.length === 0 && <div className="empty">No documentation generated yet.</div>}
      {documents.map((doc) => (
        <div key={doc.id} className="card">
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              cursor: "pointer",
            }}
            onClick={() => setExpanded(expanded === doc.id ? null : doc.id)}
          >
            <strong>{doc.title}</strong>
            <ScoreBadge score={doc.health_score} />
          </div>
          {expanded === doc.id && <pre className="doc-content">{doc.content}</pre>}
        </div>
      ))}

      <h2>Runs</h2>
      {runs.length === 0 && <div className="empty">No pipeline runs yet.</div>}
      {runs.map((run) => (
        <div
          key={run.id}
          className="card"
          style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}
        >
          <div>
            <code>{run.commit_sha.slice(0, 7)}</code>{" "}
            <span style={{ color: "var(--text-dim)" }}>
              {run.status} &middot; {run.revisions} revision(s)
            </span>
          </div>
          <ScoreBadge score={run.qa_score} />
        </div>
      ))}
    </div>
  );
}
