/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Darker, cleaner backgrounds for professional look
        'chat-bg': '#0f172a', // Slate 900
        'sidebar-bg': '#020617', // Slate 950
        'input-bg': '#1e293b', // Slate 800
        'bubble-user': '#2563eb', // Blue 600
        'bubble-agent': '#1e293b', // Slate 800
        
        // Neon Accents
        'neon-blue': '#00f3ff',
        'neon-purple': '#bc13fe',
        'neon-green': '#0aff0a',
        'neon-red': '#ff003c',
      },
      boxShadow: {
        'glow-blue': '0 0 15px rgba(0, 243, 255, 0.5)',
        'glow-purple': '0 0 15px rgba(188, 19, 254, 0.5)',
        'glow-green': '0 0 15px rgba(10, 255, 10, 0.5)',
        'glow-red': '0 0 15px rgba(255, 0, 60, 0.5)',
        'glow-input': '0 0 10px rgba(0, 243, 255, 0.3)',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'], // Professional font
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      }
    },
  },
  plugins: [],
}