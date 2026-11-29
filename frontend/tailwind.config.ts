import type { Config } from "tailwindcss";

export default {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          primary: "#145B57",
          primaryHover: "#0F4744",
          primaryDark: "#0A312F",
          background: "#F7F5F0",
          text: "#202522",
          accent: "#D97745",
          accentHover: "#C26334",
          surface: "#E6F0ED",
          muted: "#737B78",
          border: "#DDD8CE",
          success: "#27845A",
          warning: "#D99A2B",
          emergency: "#C83E3E",
        },
        // Keep legacy semantic tokens aligned to the official palette
        ivory: {
          50: "#F7F5F0",
          100: "#F0EDE6",
          200: "#E6E1D6",
          300: "#DDD8CE",
        },
        charcoal: {
          800: "#2E3430",
          900: "#202522",
          950: "#141816",
        },
        burnt: {
          500: "#D97745",
          600: "#C26334",
          700: "#A55128",
        },
      },
      fontFamily: {
        sans: [
          "var(--font-noto-sans)",
          "var(--font-noto-devanagari)",
          "var(--font-noto-bengali)",
          "var(--font-noto-tamil)",
          "Noto Sans",
          "system-ui",
          "sans-serif",
        ],
        devanagari: ["var(--font-noto-devanagari)", "var(--font-noto-sans)", "sans-serif"],
        bengali: ["var(--font-noto-bengali)", "var(--font-noto-sans)", "sans-serif"],
        tamil: ["var(--font-noto-tamil)", "var(--font-noto-sans)", "sans-serif"],
      },
    },
  },
  plugins: [],
} satisfies Config;
