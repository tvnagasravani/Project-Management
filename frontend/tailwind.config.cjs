/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        clinical: {
          dark: "#f8fafc",      // Soft light slate off-white
          panel: "#ffffff",     // Clean pure white panels
          border: "#e2e8f0",    // Crisp light gray borders
          text: "#0f172a",      // Deep slate dark active text
          muted: "#64748b",     // Slate muted text
          
          // Diagnostic Colors (High contrast on light backgrounds)
          critical: "#dc2626",  // Rich Red
          high: "#ea580c",      // Rich Orange
          moderate: "#d97706",  // Amber Gold
          low: "#059669",       // Emerald Green
          discharge: "#0d9488",  // Clean Teal
          
          glow: {
            critical: "0 4px 20px rgba(220, 38, 38, 0.12)",
            high: "0 4px 20px rgba(234, 88, 12, 0.12)",
            moderate: "0 4px 20px rgba(217, 119, 6, 0.1)",
            low: "0 4px 20px rgba(5, 150, 105, 0.1)",
            discharge: "0 4px 20px rgba(13, 148, 136, 0.1)",
          }
        }
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        display: ["Outfit", "sans-serif"],
      },
      animation: {
        "pulse-slow": "pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        "glow-pulse": "glowPulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        "fade-in": "fadeIn 0.3s ease-out forwards",
      },
      keyframes: {
        glowPulse: {
          "0%, 100%": {
            boxShadow: "0 0 5px rgba(220, 38, 38, 0.1)",
            borderColor: "rgba(220, 38, 38, 0.2)"
          },
          "50%": {
            boxShadow: "0 0 15px rgba(220, 38, 38, 0.3)",
            borderColor: "rgba(220, 38, 38, 0.6)"
          }
        },
        fadeIn: {
          "0%": { opacity: 0, transform: "translateY(10px)" },
          "100%": { opacity: 1, transform: "translateY(0)" }
        }
      }
    },
  },
  plugins: [],
}
