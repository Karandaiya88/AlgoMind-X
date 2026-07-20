import type { Config } from "tailwindcss";

// Design tokens sourced directly from docs/Design.md — keep in sync.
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
        bg: {
          primary: "#0B0E14",
          secondary: "#12161F",
          tertiary: "#1A1F2B",
        },
        border: {
          DEFAULT: "#232936",
        },
        text: {
          primary: "#F5F7FA",
          secondary: "#9AA4B2",
          disabled: "#5A6472",
        },
        accent: {
          primary: "#6366F1",
          "primary-hover": "#4F46E5",
          secondary: "#14B8A6",
        },
        success: "#22C55E",
        warning: "#F59E0B",
        error: "#EF4444",
        info: "#3B82F6",
        category: {
          sorting: "#6366F1",
          "graph-mst": "#14B8A6",
          "graph-shortest-path": "#3B82F6",
          "graph-traversal": "#8B5CF6",
          dp: "#F59E0B",
          backtracking: "#EC4899",
        },
      },
      fontFamily: {
        heading: ["var(--font-poppins)", "sans-serif"],
        body: ["var(--font-inter)", "sans-serif"],
        mono: ["var(--font-jetbrains-mono)", "monospace"],
      },
      borderRadius: {
        sm: "6px",
        md: "10px",
        lg: "16px",
      },
    },
  },
  plugins: [],
};

export default config;
