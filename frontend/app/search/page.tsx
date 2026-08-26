"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { api, ApiError, SearchResult } from "@/lib/api";
import { useAuth } from "@/lib/useAuth";

export default function SearchPage() {
  const { isAuthenticated, loading: authLoading } = useAuth();
  const router = useRouter();

  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[] | null>(null);
  const [searching, setSearching] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.replace("/");
    }
  }, [authLoading, isAuthenticated, router]);

  async function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    if (!query.trim()) return;
    setSearching(true);
    setError(null);
    try {
      setResults(await api.search(query.trim()));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Search failed");
    } finally {
      setSearching(false);
    }
  }

  if (authLoading || !isAuthenticated) return null;

  return (
    <div>
      <h1>Search</h1>
      <form onSubmit={handleSearch} style={{ display: "flex", gap: 8, marginBottom: 24 }}>
        <input
          type="text"
          placeholder="Search generated documentation..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button className="btn" type="submit" disabled={searching || !query.trim()}>
          {searching ? "Searching..." : "Search"}
        </button>
      </form>
      {error && <p className="error">{error}</p>}

      {results !== null && results.length === 0 && (
        <div className="empty">No results. Try a different query.</div>
      )}
      {results?.map((result) => (
        <Link
          key={result.id}
          href={`/repos/${result.metadata.repository_id}`}
          className="card"
          style={{ display: "block" }}
        >
          <strong>{result.metadata.title}</strong>
          <p style={{ color: "var(--text-dim)", fontSize: "0.85rem", marginTop: 6 }}>
            {result.content.slice(0, 220)}
            {result.content.length > 220 ? "..." : ""}
          </p>
        </Link>
      ))}
    </div>
  );
}
