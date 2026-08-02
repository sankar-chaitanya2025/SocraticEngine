"use client";

import { useEffect, useRef, useState } from "react";

interface SocratesMarkProps {
  size?: number;
  thinking?: boolean;
  className?: string;
}

export default function SocratesMark({
  size = 28,
  thinking = false,
  className = "",
}: SocratesMarkProps) {
  const pathRef = useRef<SVGPathElement>(null);
  const [phase, setPhase] = useState<"idle" | "drawing" | "pulsing" | "fading">("idle");
  const [prefersReducedMotion, setPrefersReducedMotion] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    setPrefersReducedMotion(mq.matches);
    const handler = (e: MediaQueryListEvent) => setPrefersReducedMotion(e.matches);
    mq.addEventListener("change", handler);
    return () => mq.removeEventListener("change", handler);
  }, []);

  useEffect(() => {
    if (thinking) {
      if (prefersReducedMotion) {
        setPhase("pulsing");
        return;
      }
      setPhase("drawing");
      const drawTimer = setTimeout(() => setPhase("pulsing"), 900);
      return () => clearTimeout(drawTimer);
    } else {
      if (phase === "pulsing" || phase === "drawing") {
        if (prefersReducedMotion) {
          setPhase("idle");
          return;
        }
        setPhase("fading");
        const fadeTimer = setTimeout(() => setPhase("idle"), 200);
        return () => clearTimeout(fadeTimer);
      }
    }
  }, [thinking, prefersReducedMotion]);

  // Continuous-stroke Socrates profile (bust, classical proportions, engraving style)
  // Single connected path — head, brow, nose, lips, beard, neck, bust
  const socratesPath = `
    M 52 15
    C 52 15 58 12 62 16
    C 66 20 65 28 63 32
    C 68 30 70 26 69 22
    C 71 18 74 20 73 25
    C 72 30 68 36 64 38
    C 63 44 62 50 60 54
    C 58 52 55 50 56 45
    C 54 42 51 40 50 36
    C 46 35 43 32 44 27
    C 42 24 40 18 44 15
    C 47 11 50 13 52 15
    Z
    M 50 36
    C 49 40 47 46 46 52
    C 44 58 43 62 42 66
    C 45 65 52 64 58 64
    C 64 64 68 65 70 67
    C 68 62 66 56 64 50
    C 63 46 62 42 61 38
    M 46 52
    C 44 54 40 56 38 60
    C 35 64 34 70 35 76
    C 40 78 50 80 58 80
    C 66 80 74 78 76 76
    C 76 70 74 64 71 60
    C 69 56 66 54 64 52
    M 48 30
    C 50 29 53 29 55 30
    M 52 34
    C 53 35 54 35 55 34
    M 45 25
    C 46 24 48 24 49 25
    M 56 26
    C 58 25 60 25 61 26
    M 50 38
    C 48 42 47 46 48 50
    C 50 48 54 48 56 50
    C 57 46 56 42 55 38
  `;

  const strokeLength = 1000;

  const getStrokeStyle = () => {
    if (phase === "drawing") {
      return {
        strokeDasharray: strokeLength,
        strokeDashoffset: 0,
        animation: `socratesDraw 900ms ease-out forwards`,
        opacity: 1,
      };
    }
    if (phase === "pulsing") {
      return {
        strokeDasharray: "none",
        strokeDashoffset: 0,
        animation: `socratesPulse 2.2s ease-in-out infinite`,
        opacity: 0.55,
      };
    }
    if (phase === "fading") {
      return {
        opacity: 0,
        transition: "opacity 200ms ease-out",
      };
    }
    return { opacity: 1 };
  };

  return (
    <>
      <style>{`
        @keyframes socratesDraw {
          from { stroke-dashoffset: ${strokeLength}; }
          to   { stroke-dashoffset: 0; }
        }
        @keyframes socratesPulse {
          0%, 100% { opacity: 0.55; }
          50%       { opacity: 1;    }
        }
      `}</style>
      <svg
        width={size}
        height={size}
        viewBox="0 0 100 100"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className={className}
        aria-label="Socrates"
        role="img"
      >
        {thinking && (
          <radialGradient id="thinkVignette" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#15130F" stopOpacity="0" />
            <stop offset="100%" stopColor="#111109" stopOpacity="1" />
          </radialGradient>
        )}
        {thinking && (
          <circle cx="50" cy="50" r="50" fill="url(#thinkVignette)" />
        )}
        <path
          ref={pathRef}
          d={socratesPath}
          stroke="currentColor"
          strokeWidth="1.5"
          strokeLinecap="round"
          strokeLinejoin="round"
          fill="none"
          style={getStrokeStyle()}
        />
      </svg>
    </>
  );
}
