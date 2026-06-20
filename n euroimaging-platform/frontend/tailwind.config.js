/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eff6ff',
          100: '#dbeafe',
          200: '#bfdbfe',
          300: '#93c5fd',
          400: '#60a5fa',
          500: '#3b82f6', // Azul primario para neuroimagen
          600: '#2563eb',
          700: '#1d4ed8',
          950: '#1e3a8a'
        },
        medical: {
          teal: '#0d9488', // Teal profesional médico
          slate: '#475569',
          white: '#f8fafc'
        }
      },
    },
  },
  plugins: [],
}
