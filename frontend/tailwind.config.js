/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
      },
      colors: {
        quantara: {
          bg: "#080B16",
          surface: "#101629",
          card: "#151D32",
          border: "#23304F",
          violet: "#8B5CF6",
          blue: "#3B82F6",
          cyan: "#22D3EE",
          text: "#F8FAFC",
          muted: "#94A3B8",
        },
      },
      boxShadow: {
        "neon-violet": "0 0 24px -6px rgba(139, 92, 246, 0.35)",
        "neon-cyan": "0 0 24px -6px rgba(34, 211, 238, 0.3)",
        "neon-blue": "0 0 24px -6px rgba(59, 130, 246, 0.3)",
      },
    },
  },
  plugins: [],
};
