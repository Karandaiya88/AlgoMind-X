import type { Config } from "tailwindcss";

// Design tokens — see docs/Design.md for the full rationale ("Lab Notebook
// + REPL Trace" concept). Keep in sync if either changes.
const config: Config = {
  darkMode: "class",
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "../../packages/ui/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        ink: "#14130F", // base background — warm graphite-black
        paper: "#1D1B17", // elevated surfaces (cards, code blocks)
        paper2: "#252219", // nested/hover surfaces
        rule: "#35322B", // borders, hairlines, gridlines
        chalk: "#F3EFE6", // primary text — warm off-white
        fog: "#A39B8B", // secondary/muted text
        dust: "#6B6459", // disabled/tertiary text
        signal: {
          DEFAULT: "#E8A33D", // amber accent — primary interactive color
          dim: "#B87F2C",
          bright: "#F5B95C",
        },
        moss: "#7FA287", // success / visited / completed
        brick: "#C1584A", // error / reject / negative
        wire: "#5C8AA6", // info / secondary structural accent (edges, links)
        category: {
          sorting: "#E8A33D",
          "graph-mst": "#7FA287",
          "graph-shortest-path": "#5C8AA6",
          "graph-traversal": "#B491C8",
          dp: "#D4A857",
          backtracking: "#C1584A",
        },
      },
      fontFamily: {
        display: ["var(--font-spectral)", "serif"],
        body: ["var(--font-plex-sans)", "sans-serif"],
        mono: ["var(--font-plex-mono)", "monospace"],
      },
      borderRadius: {
        sm: "3px",
        md: "5px",
        lg: "8px",
      },
      keyframes: {
        blink: {
          "0%, 49%": { opacity: "1" },
          "50%, 100%": { opacity: "0" },
        },
      },
      animation: {
        blink: "blink 1s step-start infinite",
      },
    },
  },
  plugins: [],
};

export default config;
