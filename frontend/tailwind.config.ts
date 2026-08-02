import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#15130F",
        },
        marble: {
          100: "#EDE8DD",
        },
        bronze: {
          500: "#A9824A",
          400: "#BA9360", // ~8% lighter for hover
        },
        verdigris: {
          500: "#5E7B6C",
        },
        terracotta: {
          700: "#7A4632",
        },
        slate: {
          500: "#6B6860",
        },
      },
      fontFamily: {
        display: ["var(--font-fraunces)", "Georgia", "serif"],
        body: ["var(--font-plex-sans)", "system-ui", "sans-serif"],
        mono: ["var(--font-plex-mono)", "Menlo", "monospace"],
      },
      fontSize: {
        // Display scale
        "display-xl": ["3rem", { lineHeight: "1.1", fontWeight: "600" }],
        "display-lg": ["2.25rem", { lineHeight: "1.15", fontWeight: "600" }],
        "display-md": ["1.75rem", { lineHeight: "1.2", fontWeight: "500" }],
        // Body scale
        "body-base": ["1rem", { lineHeight: "1.6" }],
        "body-sm": ["0.875rem", { lineHeight: "1.5" }],
        // Mono scale
        "mono-base": ["0.875rem", { lineHeight: "1.6" }],
        "mono-sm": ["0.8125rem", { lineHeight: "1.5" }],
      },
      borderColor: {
        DEFAULT: "rgba(107, 104, 96, 0.3)", // slate-500 at 30%
      },
      animation: {
        "draw-in": "drawIn 900ms ease-out forwards",
        "ambient-pulse": "ambientPulse 2.2s ease-in-out infinite",
        "fade-out": "fadeOut 200ms ease-out forwards",
        "fade-rise": "fadeRise 400ms ease-out forwards",
      },
      keyframes: {
        drawIn: {
          "0%": { strokeDashoffset: "1000" },
          "100%": { strokeDashoffset: "0" },
        },
        ambientPulse: {
          "0%, 100%": { opacity: "0.55" },
          "50%": { opacity: "1" },
        },
        fadeOut: {
          "0%": { opacity: "1" },
          "100%": { opacity: "0" },
        },
        fadeRise: {
          "0%": { opacity: "0", transform: "translateY(16px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
    },
  },
  plugins: [],
};

export default config;
