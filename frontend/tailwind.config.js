/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        hitms: {
          primary: '#1e40af',
          secondary: '#0891b2',
        },
      },
    },
  },
  plugins: [],
}
