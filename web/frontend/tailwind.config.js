import daisyui from "daisyui";

export default {
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  safelist: ["animate-fade-slide-in", "animate-fade-slide-up"],
  theme: {
    extend: {
      colors: {
        custom_primary: "#d4af37",   // Oro
        custom_secondary: "#b0b0b0", // Plata
        custom_accent: "#a8a8a8",
      },
      keyframes: {
        fadeSlideIn: {
          "0%": { opacity: "0", transform: "translateY(24px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        fadeSlideUp: {
          "0%": { opacity: "0", transform: "translateY(40px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        "fade-slide-in": "fadeSlideIn 0.8s ease-out forwards",
        "fade-slide-up": "fadeSlideUp 0.8s ease-out forwards",
      },
    },
  },
  plugins: [daisyui],
  daisyui: {
    themes: [
      {
        dark: {
          primary: "#d4af37",
          secondary: "#b0b0b0",
          accent: "#a8a8a8",
          neutral: "#1f2937",
          "base-100": "#111827",
          info: "#3ABFF8",
          success: "#36D399",
          warning: "#FBBD23",
          error: "#F87272",
        },
      },
      "light",
    ],
  },
};
