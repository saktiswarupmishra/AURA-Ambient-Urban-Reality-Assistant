/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        aura: {
          bg: "#06080f",
          surface: "#0d1117",
          card: "#161b22",
          border: "#21262d",
          "border-light": "#30363d",
          text: "#e6edf3",
          "text-muted": "#8b949e",
          "text-dim": "#484f58",
          // Brand gradient colors
          cyan: "#00d4ff",
          blue: "#0066ff",
          purple: "#8b5cf6",
          violet: "#a855f7",
          pink: "#ec4899",
          emerald: "#10b981",
          amber: "#f59e0b",
          red: "#ef4444",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Fira Code", "monospace"],
      },
      backgroundImage: {
        "aura-gradient": "linear-gradient(135deg, #00d4ff 0%, #0066ff 30%, #8b5cf6 70%, #ec4899 100%)",
        "aura-gradient-subtle": "linear-gradient(135deg, rgba(0,212,255,0.15) 0%, rgba(0,102,255,0.15) 30%, rgba(139,92,246,0.15) 70%, rgba(236,72,153,0.15) 100%)",
        "glass-gradient": "linear-gradient(135deg, rgba(255,255,255,0.03), rgba(255,255,255,0.01))",
      },
      boxShadow: {
        "aura-glow": "0 0 30px rgba(0,212,255,0.15), 0 0 60px rgba(139,92,246,0.1)",
        "aura-glow-sm": "0 0 15px rgba(0,212,255,0.1)",
        "glass": "0 8px 32px 0 rgba(0,0,0,0.37)",
      },
      animation: {
        "pulse-slow": "pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        "glow": "glow 3s ease-in-out infinite alternate",
        "float": "float 6s ease-in-out infinite",
        "slide-up": "slideUp 0.5s ease-out",
        "slide-in-right": "slideInRight 0.4s ease-out",
        "fade-in": "fadeIn 0.4s ease-out",
        "spin-slow": "spin 8s linear infinite",
      },
      keyframes: {
        glow: {
          "0%": { boxShadow: "0 0 15px rgba(0,212,255,0.1)" },
          "100%": { boxShadow: "0 0 30px rgba(139,92,246,0.2)" },
        },
        float: {
          "0%, 100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(-8px)" },
        },
        slideUp: {
          "0%": { opacity: "0", transform: "translateY(20px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        slideInRight: {
          "0%": { opacity: "0", transform: "translateX(20px)" },
          "100%": { opacity: "1", transform: "translateX(0)" },
        },
        fadeIn: {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
      },
      backdropBlur: {
        xs: "2px",
      },
    },
  },
  plugins: [],
};
