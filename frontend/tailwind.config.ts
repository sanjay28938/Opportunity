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
        brand: {
          50: "#eef2ff",
          100: "#e0e7ff",
          200: "#c7d2fe",
          300: "#a5b4fc",
          400: "#818cf8",
          500: "#6366f1",
          600: "#4f46e5",
          700: "#4338ca",
          800: "#3730a3",
          900: "#312e81",
        },
        edu: {
          brand: {
            DEFAULT: "#4f46e5",
            light: "#eef2ff",
            dark: "#4338ca",
          },
          curriculum: {
            DEFAULT: "#2563eb",
            light: "#eff6ff",
            dark: "#1d4ed8",
          },
          diagnostic: {
            DEFAULT: "#0d9488",
            light: "#f0fdfa",
            dark: "#0f766e",
          },
          success: {
            DEFAULT: "#059669",
            light: "#ecfdf5",
            dark: "#047857",
          },
          capstone: {
            DEFAULT: "#7c3aed",
            light: "#f5f3ff",
            dark: "#6d28d9",
          },
          alert: {
            DEFAULT: "#d97706",
            light: "#fffbeb",
            dark: "#b45309",
          },
          error: {
            DEFAULT: "#dc2626",
            light: "#fff1f2",
            dark: "#be123c",
          },
        },
      },
      boxShadow: {
        "2xs": "0 1px 2px 0 rgba(15, 23, 42, 0.04)",
        xs: "0 1px 2px 0 rgba(15, 23, 42, 0.05)",
      },
    },
  },
  plugins: [],
};

export default config;
