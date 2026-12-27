/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        paper: '#F5F5F5',
        ink: '#1F2937',
        muted: '#6B7280',
        yellow: '#FFD54F',
        sky: '#4FC3F7',
        line: '#E5E7EB',
        danger: '#EF4444',
        success: '#22C55E',
      },
      fontFamily: {
        sans: ['DM Sans', 'system-ui', 'sans-serif'],
        display: ['Manrope', 'DM Sans', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        soft: '0 16px 48px rgba(15, 23, 42, 0.08)',
      },
    },
  },
  plugins: [],
}
