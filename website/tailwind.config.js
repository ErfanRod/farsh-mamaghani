/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        burgundy: {
          DEFAULT: '#5A1220',
          deep: '#410B16',
          crimson: '#7C1928',
        },
        navy: {
          DEFAULT: '#131D33',
          soft: '#1D2B49',
        },
        cream: {
          DEFAULT: '#F9F4EA',
          warm: '#F2E8D5',
        },
        ivory: '#FDFBF7',
        gold: {
          DEFAULT: '#C59B43',
          light: '#DFC078',
          dark: '#9A7428',
        },
      },
      fontFamily: {
        persian: ['"Vazirmatn"', 'Tahoma', 'Arial', 'sans-serif'],
      },
      boxShadow: {
        luxury: '0 18px 45px -15px rgba(19, 29, 51, 0.18)',
        gold: '0 10px 30px -10px rgba(197, 155, 67, 0.35)',
      },
    },
  },
  plugins: [],
};