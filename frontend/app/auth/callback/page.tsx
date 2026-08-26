"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { setToken } from "@/lib/api";

export default function AuthCallbackPage() {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const hash = window.location.hash.replace(/^#/, "");
    const params = new URLSearchParams(hash);
    const token = params.get("token");

    if (!token) {
      setError("No token was returned from sign-in. Please try again.");
      return;
    }

    setToken(token);
    router.replace("/dashboard");
  }, [router]);

  if (error) {
    return (
      <div className="error">
        {error} <Link href="/">Back to sign-in</Link>
      </div>
    );
  }

  return <p style={{ color: "var(--text-dim)" }}>Signing you in...</p>;
}
