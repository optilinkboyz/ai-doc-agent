"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/useAuth";

export default function HomePage() {
  const { isAuthenticated, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && isAuthenticated) {
      router.replace("/dashboard");
    }
  }, [loading, isAuthenticated, router]);

  return (
    <div style={{ textAlign: "center", paddingTop: "10vh" }}>
      <h1 style={{ fontSize: "2.2rem", marginBottom: 8 }}>DocuMind AI</h1>
      <p style={{ color: "var(--text-dim)", marginBottom: 32 }}>
        Push a commit. Get reviewed documentation, indexed and searchable, automatically.
      </p>
      <a className="btn" href={api.loginUrl()}>
        Sign in with Google
      </a>
    </div>
  );
}
