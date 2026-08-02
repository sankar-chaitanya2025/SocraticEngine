"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import SocratesMark from "@/components/SocratesMark";

interface UserProfile {
  id: number;
  username: string;
  email: string;
}

interface TopicRow {
  tag: string;
  label: string;
  successRate: number; // 0–1
  zone: "mastered" | "learning" | "too_difficult" | "new";
}

const TOPICS: Omit<TopicRow, "successRate" | "zone">[] = [
  { tag: "pointers",      label: "Pointers & References" },
  { tag: "arrays",        label: "Arrays" },
  { tag: "strings",       label: "Strings" },
  { tag: "linked_lists",  label: "Linked Lists" },
  { tag: "stacks_queues", label: "Stacks & Queues" },
  { tag: "recursion",     label: "Recursion" },
  { tag: "sorting",       label: "Sorting Algorithms" },
  { tag: "trees",         label: "Trees" },
];

const ZONE_LABELS: Record<string, string> = {
  mastered: "MASTERED",
  learning: "LEARNING",
  too_difficult: "STRUGGLING",
  new: "NOT STARTED",
};

const ZONE_COLORS: Record<string, string> = {
  mastered: "var(--verdigris-500)",
  learning: "var(--bronze-500)",
  too_difficult: "var(--terracotta-700)",
  new: "var(--slate-500)",
};

export default function DashboardPage() {
  const router = useRouter();
  const [user, setUser] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [topics, setTopics] = useState<TopicRow[]>(
    TOPICS.map((t) => ({ ...t, successRate: 0, zone: "new" as const }))
  );

  const fetchUser = useCallback(async () => {
    const token = localStorage.getItem("se_token");
    if (!token) { router.replace("/login"); return; }

    try {
      const res = await fetch("http://localhost:8000/api/v1/auth/me", {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!res.ok) { router.replace("/login"); return; }
      const data: UserProfile = await res.json();
      setUser(data);
    } catch {
      router.replace("/login");
    } finally {
      setLoading(false);
    }
  }, [router]);

  useEffect(() => { fetchUser(); }, [fetchUser]);

  const handleLogout = () => {
    localStorage.removeItem("se_token");
    router.replace("/login");
  };

  const handleTopicClick = (tag: string) => {
    router.push(`/practice/${tag}`);
  };

  if (loading) {
    return (
      <div
        style={{
          minHeight: "100vh",
          backgroundColor: "var(--ink-950)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          color: "var(--bronze-500)",
        }}
      >
        <SocratesMark size={48} thinking={true} />
      </div>
    );
  }

  return (
    <div style={{ minHeight: "100vh", backgroundColor: "var(--ink-950)" }}>
      {/* Header */}
      <header
        style={{
          borderBottom: "1px solid var(--border-hairline)",
          padding: "0 2rem",
          height: "52px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: "0.75rem", color: "var(--bronze-500)" }}>
          <SocratesMark size={24} />
          <span
            className="font-display"
            style={{ fontSize: "1rem", fontWeight: 600, color: "var(--marble-100)", letterSpacing: "-0.01em" }}
          >
            SocraticEngine
          </span>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: "1.5rem" }}>
          <span
            className="font-body eyebrow"
            style={{ color: "var(--slate-500)", fontSize: "0.6875rem" }}
          >
            {user?.email}
          </span>
          <button onClick={handleLogout} className="btn-ghost" id="btn-logout" style={{ padding: "0.375rem 0.75rem" }}>
            Sign out
          </button>
        </div>
      </header>

      {/* Main */}
      <main className="animate-fade-rise" style={{ maxWidth: "720px", margin: "0 auto", padding: "3rem 2rem" }}>
        {/* Page title */}
        <div style={{ marginBottom: "2.5rem" }}>
          <p className="eyebrow" style={{ marginBottom: "0.5rem" }}>
            Welcome back, {user?.username}
          </p>
          <h1
            className="font-display"
            style={{ fontSize: "2.25rem", fontWeight: 600, color: "var(--marble-100)", letterSpacing: "-0.02em" }}
          >
            Your Topics
          </h1>
          <p className="font-body" style={{ fontSize: "0.875rem", color: "var(--slate-500)", marginTop: "0.5rem" }}>
            Choose a topic to continue your Socratic session.
          </p>
        </div>

        {/* Topic list */}
        <div style={{ border: "1px solid var(--border-hairline)" }}>
          {topics.map((topic, i) => (
            <button
              key={topic.tag}
              id={`topic-${topic.tag}`}
              onClick={() => handleTopicClick(topic.tag)}
              style={{
                display: "grid",
                gridTemplateColumns: "1fr auto",
                alignItems: "center",
                gap: "1.5rem",
                width: "100%",
                padding: "1.25rem 1.5rem",
                borderTop: i === 0 ? "none" : "1px solid var(--border-hairline)",
                background: "transparent",
                cursor: "pointer",
                textAlign: "left",
                transition: "background-color 150ms ease",
              }}
              onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = "rgba(169,130,74,0.04)")}
              onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = "transparent")}
            >
              <div>
                <div style={{ display: "flex", alignItems: "center", gap: "0.75rem", marginBottom: "0.5rem" }}>
                  <span
                    className="font-body"
                    style={{ fontSize: "0.9375rem", color: "var(--marble-100)", fontWeight: 500 }}
                  >
                    {topic.label}
                  </span>
                  {/* Zone eyebrow */}
                  <span
                    className="font-body eyebrow"
                    style={{ color: ZONE_COLORS[topic.zone], fontSize: "0.625rem" }}
                  >
                    {ZONE_LABELS[topic.zone]}
                  </span>
                </div>
                {/* Mastery bar */}
                <div
                  style={{
                    height: "2px",
                    backgroundColor: "rgba(107,104,96,0.2)",
                    borderRadius: "1px",
                    overflow: "hidden",
                    width: "200px",
                  }}
                >
                  <div
                    style={{
                      height: "100%",
                      width: `${topic.successRate * 100}%`,
                      backgroundColor: ZONE_COLORS[topic.zone],
                      transition: "width 600ms ease",
                    }}
                  />
                </div>
              </div>
              {/* Arrow */}
              <span style={{ color: "var(--slate-500)", fontSize: "1rem", lineHeight: 1 }}>→</span>
            </button>
          ))}
        </div>
      </main>
    </div>
  );
}
