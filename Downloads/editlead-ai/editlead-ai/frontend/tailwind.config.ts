import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#121212",
        card: "#1E1E1E",
        panel: "#2B2D31",
        hover: "#3B3E45",
        border: "#444444",
        primaryText: "#E6E6E6",
        secondaryText: "#B0B0B0",
        accent: "#00B4FF",
        success: "#4CAF50",
        error: "#F44336",
      },
      borderRadius: {
        card: "12px",
      },
      boxShadow: {
        card: "0 1px 3px rgba(0,0,0,0.4)",
      },
    },
  },
  plugins: [],
};

export default config;
