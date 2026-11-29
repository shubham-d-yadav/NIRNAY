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
        ivory: {
          50: "#FAF9F6",
          100: "#F5F4F0",
          200: "#EBE9E1",
          300: "#DDD9CE",
        },
        charcoal: {
          800: "#2B2D31",
          900: "#1C1D21",
          950: "#121316",
        },
        burnt: {
          500: "#D9531E",
          600: "#C34413",
          700: "#A9380E",
        },
      },
      fontFamily: {
        sans: ["var(--font-inter)", "var(--font-noto-dev)", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "Roboto", "sans-serif"],
        devanagari: ["var(--font-noto-dev)", "sans-serif"],
      },
    },
  },
  plugins: [],
} satisfies Config;
