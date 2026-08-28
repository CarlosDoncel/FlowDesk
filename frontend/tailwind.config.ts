import type { Config } from "tailwindcss";

export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: {
          DEFAULT: "#0B0E14",
          surface: "#12161F",
          elevated: "#1A1F2B",
          hover: "#20263380",
        },
        border: {
          DEFAULT: "#232838",
          subtle: "#1A1F2B",
        },
        text: {
          primary: "#E6E8EE",
          secondary: "#8B93A7",
          muted: "#5B6272",
        },
        brand: {
          DEFAULT: "#5B8DEF",
          50: "#EEF3FE",
          400: "#7BA4F3",
          500: "#5B8DEF",
          600: "#4A7CE0",
          700: "#3A67C2",
        },
        qa: {
          DEFAULT: "#34D399",
          500: "#34D399",
          600: "#22B586",
        },
        danger: { DEFAULT: "#F87171", 600: "#EF4444" },
        warning: { DEFAULT: "#FBBF24", 600: "#F59E0B" },
        info: { DEFAULT: "#22D3EE", 600: "#06B6D4" },
      },
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        sans: ["'Inter'", "sans-serif"],
        mono: ["'JetBrains Mono'", "monospace"],
      },
      backgroundImage: {
        seam: "linear-gradient(90deg, #5B8DEF 0%, #34D399 100%)",
        "seam-vertical": "linear-gradient(180deg, #5B8DEF 0%, #34D399 100%)",
      },
      borderRadius: {
        lg: "10px",
        xl: "14px",
      },
      boxShadow: {
        panel: "0 1px 0 0 rgba(255,255,255,0.02) inset",
      },
    },
  },
  plugins: [],
} satisfies Config;
