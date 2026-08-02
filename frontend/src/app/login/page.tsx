"use client";

import { useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import SocratesMark from "@/components/SocratesMark";
import { Suspense } from "react";

function LoginContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = searchParams.get("token");
    const err = searchParams.get("error");

    if (token) {
      localStorage.setItem("se_token", token);
      router.replace("/dashboard");
    }
    if (err) {
      setError(decodeURIComponent(err));
    }
  }, [searchParams, router]);

  const handleGoogleLogin = () => {
    window.location.href = "http://localhost:8000/api/v1/auth/google";
  };

  const handleDevLogin = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/v1/auth/dev-login", { method: "POST" });
      const data = await res.json();
      if (data.access_token) {
        localStorage.setItem("se_token", data.access_token);
        router.replace("/dashboard");
      }
    } catch (err) {
      setError("Dev login failed.");
    }
  };

  return (
    <main
      style={{
        minHeight: "100vh",
        backgroundColor: "var(--ink-950)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: "2rem",
      }}
    >
      <div className="animate-fade-rise" style={{ width: "100%", maxWidth: "360px" }}>
        {/* Login card */}
        <div
          className="panel-elevated"
          style={{
            padding: "3rem 2.5rem",
            borderRadius: "2px",
            textAlign: "center",
          }}
        >
          {/* Socrates mark + wordmark */}
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: "1rem",
              marginBottom: "2rem",
            }}
          >
            <div style={{ color: "var(--bronze-500)" }}>
              <SocratesMark size={40} />
            </div>
            <div>
              <h1
                className="font-display"
                style={{
                  fontSize: "1.75rem",
                  fontWeight: 600,
                  color: "var(--ink-950)",
                  lineHeight: 1.2,
                  letterSpacing: "-0.01em",
                }}
              >
                SocraticEngine
              </h1>
              <p
                className="font-body"
                style={{
                  fontSize: "0.875rem",
                  color: "var(--slate-500)",
                  marginTop: "0.25rem",
                }}
              >
                a Socratic tutor for C
              </p>
            </div>
          </div>

          <hr className="divider" style={{ marginBottom: "2rem", borderColor: "rgba(107,104,96,0.2)" }} />

          {/* Sign-in button */}
          <button
            onClick={handleGoogleLogin}
            className="btn-primary"
            style={{ width: "100%", justifyContent: "center", gap: "0.625rem" }}
            id="btn-google-signin"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
              <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#15130F" />
              <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#15130F" />
              <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l3.66-2.84z" fill="#15130F" />
              <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#15130F" />
            </svg>
            Sign in with Google
          </button>

          {/* Domain restriction notice */}
          <p
            className="font-body"
            style={{
              fontSize: "0.75rem",
              color: "var(--slate-500)",
              marginTop: "1rem",
              lineHeight: 1.5,
            }}
          >
            Only{" "}
            <span
              className="font-mono"
              style={{ fontSize: "0.75rem", color: "var(--bronze-500)" }}
            >
              @rguktn.ac.in
            </span>{" "}
            accounts are permitted.
          </p>

          <button
            onClick={handleDevLogin}
            className="btn-ghost"
            style={{ width: "100%", marginTop: "1rem", fontSize: "0.75rem", padding: "0.5rem" }}
          >
            Bypass Login (Dev Mode)
          </button>

          {/* Error slot */}
          {error && (
            <p
              className="font-body"
              style={{
                fontSize: "0.8125rem",
                color: "var(--terracotta-700)",
                marginTop: "1rem",
                padding: "0.625rem",
                border: "1px solid var(--terracotta-700)",
                borderRadius: "2px",
                backgroundColor: "rgba(122,70,50,0.08)",
              }}
              role="alert"
            >
              {error}
            </p>
          )}
        </div>
      </div>
    </main>
  );
}

export default function LoginPage() {
  return (
    <Suspense>
      <LoginContent />
    </Suspense>
  );
}
