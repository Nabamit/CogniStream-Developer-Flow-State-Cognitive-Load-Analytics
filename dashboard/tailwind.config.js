import headless from "@headlessui/tailwindcss";

// Chart colours. They were chosen to stay distinguishable for colour-blind readers.
const chart = { "team-a": "#257de0", "team-b": "#f47230", focus: "#6a4ce2" };

/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}", "./node_modules/@tremor/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        ...chart,
        "focus-short": "#bcaef4",
        lost: "#ec4647",
        // The names Tremor components look for
        tremor: {
          brand: { faint: "#f4f1fe", muted: "#ddd5fb", subtle: "#9887ef", DEFAULT: "#6a4ce2", emphasis: "#5538c8", inverted: "#ffffff" },
          background: { muted: "#f7f7f9", subtle: "#efeff3", DEFAULT: "#ffffff", emphasis: "#3b3b46" },
          border: { DEFAULT: "#e4e4ea" },
          ring: { DEFAULT: "#e4e4ea" },
          content: { subtle: "#8b8b98", DEFAULT: "#5f5f6c", emphasis: "#3b3b46", strong: "#17171f", inverted: "#ffffff" },
        },
      },
      boxShadow: { "tremor-input": "none", "tremor-card": "none", "tremor-dropdown": "0 4px 12px rgb(0 0 0 / 0.1)" },
      borderRadius: { "tremor-small": "0.375rem", "tremor-default": "0.5rem", "tremor-full": "9999px" },
      fontSize: {
        "tremor-label": ["0.75rem", { lineHeight: "1rem" }],
        "tremor-default": ["0.875rem", { lineHeight: "1.25rem" }],
        "tremor-title": ["1.125rem", { lineHeight: "1.75rem" }],
        "tremor-metric": ["1.875rem", { lineHeight: "2.25rem" }],
      },
    },
  },
  // Tremor builds these class names while running, so Tailwind cannot see them.
  safelist: Object.keys(chart).flatMap((c) => ["bg", "fill", "stroke", "text", "border", "ring"].map((p) => `${p}-${c}`)),
  plugins: [headless],
};
