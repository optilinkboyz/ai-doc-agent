"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/useAuth";
import { clearToken } from "@/lib/api";

export function Nav() {
  const { user, isAuthenticated } = useAuth();
  const router = useRouter();

  return (
    <nav className="nav">
      <Link href="/" className="brand">
        DocuMind AI
      </Link>
      {isAuthenticated && (
        <div className="nav-links">
          <Link href="/dashboard">Dashboard</Link>
          <Link href="/search">Search</Link>
          {user && <span style={{ color: "var(--text-dim)" }}>{user.email}</span>}
          <button
            className="btn btn-secondary"
            onClick={() => {
              clearToken();
              router.push("/");
            }}
          >
            Sign out
          </button>
        </div>
      )}
    </nav>
  );
}
