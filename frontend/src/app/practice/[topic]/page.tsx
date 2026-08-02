"use client";

import { useEffect, useState, useRef, useCallback } from "react";
import { useRouter, useParams } from "next/navigation";
import dynamic from "next/dynamic";
import SocratesMark from "@/components/SocratesMark";

const MonacoEditor = dynamic(() => import("@monaco-editor/react"), { ssr: false });

interface SubmissionResult {
  evaluation: {
    is_correct: boolean;
    error_category: string | null;
    socratic_feedback: string;
  };
  routing: {
    zone: string;
    utility_score: number;
    success_rate: number;
    target_difficulty_hint: string;
  };
  next_problem: {
    problem_type: string;
    question: string;
    options?: { text: string; is_correct: boolean }[];
    starter_code?: string;
  } | null;
  execution_result: {
    stdout: string;
    stderr: string;
    exit_code: number;
    execution_time_ms: number;
    status: string;
  };
  generation_failed: boolean;
}

const TOPIC_LABELS: Record<string, string> = {
  pointers: "Pointers & References",
  arrays: "Arrays",
  strings: "Strings",
  linked_lists: "Linked Lists",
  stacks_queues: "Stacks & Queues",
  recursion: "Recursion",
  sorting: "Sorting Algorithms",
  trees: "Trees",
};

const STARTER_PROBLEM: Record<string, { question: string; starter_code: string }> = {
  default: {
    question: "Write a C program that reads two integers from stdin and prints their sum.",
    starter_code: `#include <stdio.h>\n\nint main() {\n    // your code here\n    return 0;\n}`,
  },
};

const ZONE_COLORS: Record<string, string> = {
  mastered: "var(--verdigris-500)",
  learning: "var(--bronze-500)",
  too_difficult: "var(--terracotta-700)",
};

export default function PracticePage() {
  const router = useRouter();
  const params = useParams();
  const topicTag = params.topic as string;

  const [code, setCode] = useState(STARTER_PROBLEM.default.starter_code);
  const [question, setQuestion] = useState(STARTER_PROBLEM.default.question);
  const [referenceCode, setReferenceCode] = useState("");
  const [thinking, setThinking] = useState(false);
  const [result, setResult] = useState<SubmissionResult | null>(null);
  const [token, setToken] = useState<string | null>(null);

  useEffect(() => {
    const t = localStorage.getItem("se_token");
    if (!t) { router.replace("/login"); return; }
    setToken(t);
  }, [router]);

  const handleSubmit = useCallback(async () => {
    if (!token || thinking) return;
    setThinking(true);
    setResult(null);

    try {
      const res = await fetch("http://localhost:8000/api/v1/submit", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          topic_tag: topicTag,
          problem_statement: question,
          reference_solution: referenceCode || code,
          student_code: code,
        }),
      });

      if (res.status === 401) { router.replace("/login"); return; }
      const data = await res.json();
      
      if (!res.ok) {
        alert(`Backend Error: ${data.detail || "Unknown error"}\n\nDid you forget to start Ollama?`);
        return;
      }
      
      setResult(data);

      // Load next problem into editor
      if (data.next_problem?.starter_code) {
        setCode(data.next_problem.starter_code);
        setReferenceCode("");
      }
      if (data.next_problem?.question) {
        setQuestion(data.next_problem.question);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setThinking(false);
    }
  }, [token, thinking, code, question, referenceCode, topicTag, router]);

  const statusColor = result
    ? result.evaluation.is_correct
      ? "var(--verdigris-500)"
      : "var(--terracotta-700)"
    : "var(--slate-500)";

  const zoneColor = result ? ZONE_COLORS[result.routing.zone] ?? "var(--slate-500)" : "var(--slate-500)";

  return (
    <div style={{ minHeight: "100vh", backgroundColor: "var(--ink-950)", display: "flex", flexDirection: "column" }}>
      {/* Header */}
      <header
        style={{
          borderBottom: "1px solid var(--border-hairline)",
          padding: "0 1.5rem",
          height: "52px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          flexShrink: 0,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
          <button
            onClick={() => router.push("/dashboard")}
            style={{ background: "none", border: "none", cursor: "pointer", color: "var(--slate-500)", fontSize: "0.875rem", fontFamily: "var(--font-plex-sans)" }}
            id="btn-back-dashboard"
          >
            ← Dashboard
          </button>
          <span style={{ color: "var(--border-hairline)" }}>|</span>
          <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", color: "var(--bronze-500)" }}>
            <SocratesMark size={20} thinking={thinking} />
          </div>
          <span
            className="font-body eyebrow"
            style={{ color: "var(--marble-100)", fontSize: "0.6875rem" }}
          >
            {TOPIC_LABELS[topicTag] ?? topicTag}
          </span>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: "1rem" }}>
          {result && (
            <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
              <span className="eyebrow" style={{ color: zoneColor, fontSize: "0.6875rem" }}>
                {result.routing.zone.replace("_", " ").toUpperCase()}
              </span>
              <span style={{ color: "var(--border-hairline)" }}>·</span>
              <span className="eyebrow font-mono" style={{ color: "var(--slate-500)", fontSize: "0.6875rem" }}>
                {(result.routing.success_rate * 100).toFixed(0)}% mastery
              </span>
            </div>
          )}
          <button
            onClick={handleSubmit}
            disabled={thinking}
            className="btn-primary"
            id="btn-submit"
            style={{ opacity: thinking ? 0.6 : 1, cursor: thinking ? "not-allowed" : "pointer" }}
          >
            {thinking ? "Evaluating..." : "Submit"}
          </button>
        </div>
      </header>

      {/* 3-zone grid */}
      <div
        style={{
          flex: 1,
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gridTemplateRows: "1fr auto",
          gridTemplateAreas: `"problem editor" "output feedback"`,
          minHeight: 0,
        }}
        className="practice-grid"
      >
        {/* Problem pane */}
        <div
          style={{
            gridArea: "problem",
            borderRight: "1px solid var(--border-hairline)",
            borderBottom: "1px solid var(--border-hairline)",
            padding: "1.75rem",
            overflowY: "auto",
          }}
        >
          <p className="eyebrow" style={{ marginBottom: "0.75rem" }}>Problem</p>
          <p
            className="font-body"
            style={{ fontSize: "0.9375rem", color: "var(--marble-100)", lineHeight: 1.7 }}
          >
            {question}
          </p>

          {/* MCQ options */}
          {result?.next_problem?.problem_type === "mcq" && result.next_problem.options && (
            <div style={{ marginTop: "1.5rem", display: "flex", flexDirection: "column", gap: "0.5rem" }}>
              {result.next_problem.options.map((opt, i) => (
                <div
                  key={i}
                  style={{
                    padding: "0.75rem 1rem",
                    border: "1px solid var(--border-hairline)",
                    borderRadius: "2px",
                    cursor: "default",
                    fontFamily: "var(--font-plex-sans)",
                    fontSize: "0.875rem",
                    color: "var(--marble-100)",
                  }}
                >
                  {String.fromCharCode(65 + i)}. {opt.text}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Editor pane */}
        <div
          style={{
            gridArea: "editor",
            borderBottom: "1px solid var(--border-hairline)",
            display: "flex",
            flexDirection: "column",
            minHeight: "300px",
          }}
        >
          <div style={{ padding: "0.5rem 1rem", borderBottom: "1px solid var(--border-hairline)" }}>
            <p className="eyebrow">Editor</p>
          </div>
          <div style={{ flex: 1 }}>
            <MonacoEditor
              height="100%"
              language="c"
              value={code}
              onChange={(val) => setCode(val ?? "")}
              theme="vs-dark"
              options={{
                fontFamily: "IBM Plex Mono, Menlo, monospace",
                fontSize: 13,
                lineHeight: 20,
                minimap: { enabled: false },
                scrollBeyondLastLine: false,
                padding: { top: 16, bottom: 16 },
                renderLineHighlight: "none",
                overviewRulerBorder: false,
                hideCursorInOverviewRuler: true,
                scrollbar: { vertical: "hidden", horizontal: "hidden" },
              }}
            />
          </div>
        </div>

        {/* Output pane */}
        <div
          style={{
            gridArea: "output",
            borderRight: "1px solid var(--border-hairline)",
            padding: "1.25rem 1.5rem",
            minHeight: "200px",
            overflowY: "auto",
            backgroundColor: "var(--ink-950)",
          }}
        >
          <p className="eyebrow" style={{ marginBottom: "0.75rem" }}>Output</p>
          {thinking && (
            <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", color: "var(--slate-500)" }}>
              <span className="font-mono" style={{ fontSize: "0.8125rem" }}>Running…</span>
            </div>
          )}
          {result && (
            <div>
              <div style={{ display: "flex", alignItems: "center", gap: "0.75rem", marginBottom: "0.5rem" }}>
                <span
                  className="eyebrow"
                  style={{ color: statusColor }}
                >
                  {result.evaluation.is_correct ? "CORRECT" : result.evaluation.error_category?.toUpperCase() ?? "ERROR"}
                </span>
                <span className="font-mono" style={{ fontSize: "0.75rem", color: "var(--slate-500)" }}>
                  exit {result.execution_result.exit_code} · {result.execution_result.execution_time_ms.toFixed(0)}ms
                </span>
              </div>
              {result.execution_result.stdout && (
                <pre
                  className="font-mono"
                  style={{
                    fontSize: "0.8125rem",
                    color: "var(--marble-100)",
                    backgroundColor: "rgba(237,232,221,0.03)",
                    border: "1px solid var(--border-hairline)",
                    padding: "0.75rem",
                    borderRadius: "2px",
                    whiteSpace: "pre-wrap",
                    wordBreak: "break-word",
                    marginBottom: "0.5rem",
                  }}
                >
                  {result.execution_result.stdout}
                </pre>
              )}
              {result.execution_result.stderr && (
                <pre
                  className="font-mono"
                  style={{
                    fontSize: "0.8125rem",
                    color: "var(--terracotta-700)",
                    backgroundColor: "rgba(122,70,50,0.06)",
                    border: "1px solid rgba(122,70,50,0.3)",
                    padding: "0.75rem",
                    borderRadius: "2px",
                    whiteSpace: "pre-wrap",
                    wordBreak: "break-word",
                  }}
                >
                  {result.execution_result.stderr}
                </pre>
              )}
            </div>
          )}
        </div>

        {/* Socratic feedback pane */}
        <div
          style={{
            gridArea: "feedback",
            padding: "1.25rem 1.5rem",
            minHeight: "200px",
            overflowY: "auto",
            backgroundColor: "rgba(237,232,221,0.02)",
          }}
        >
          <p className="eyebrow" style={{ marginBottom: "0.75rem" }}>Socratic Feedback</p>
          {thinking && (
            <div style={{ display: "flex", alignItems: "center", gap: "0.75rem", color: "var(--bronze-500)" }}>
              <SocratesMark size={32} thinking={true} />
              <span className="font-body" style={{ fontSize: "0.875rem", color: "var(--slate-500)" }}>
                The teacher is considering…
              </span>
            </div>
          )}
          {!thinking && result && (
            <p
              className="font-display"
              style={{
                fontSize: "1rem",
                fontStyle: "italic",
                fontWeight: 300,
                color: "var(--marble-100)",
                lineHeight: 1.8,
              }}
            >
              {result.evaluation.socratic_feedback}
            </p>
          )}
          {!thinking && !result && (
            <p
              className="font-body"
              style={{ fontSize: "0.875rem", color: "var(--slate-500)", fontStyle: "italic" }}
            >
              Submit your code to receive Socratic guidance.
            </p>
          )}
        </div>
      </div>

      {/* Mobile stacking */}
      <style>{`
        @media (max-width: 768px) {
          .practice-grid {
            grid-template-columns: 1fr !important;
            grid-template-rows: auto !important;
            grid-template-areas: "problem" "editor" "output" "feedback" !important;
          }
        }
      `}</style>
    </div>
  );
}
