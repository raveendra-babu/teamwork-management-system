/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: '#14243A',
          50: '#EEF2F7',
          100: '#D6E0EC',
          700: '#1D3352',
          800: '#172A44',
          900: '#14243A',
          950: '#0E1929',
        },
        brand: {
          DEFAULT: '#2563EB',
          50: '#EFF6FF',
          100: '#DBEAFE',
          500: '#3B82F6',
          600: '#2563EB',
          700: '#1D4ED8',
        },
        surface: {
          bg: '#F4F6FA',
          card: '#FFFFFF',
          border: '#E2E8F0',
        },
        ink: {
          DEFAULT: '#172033',
          muted: '#5A677D',
          subtle: '#8491A5',
        },
        success: '#16A34A',
        warning: '#F59E0B',
        danger: '#DC2626',
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', '-apple-system', 'Segoe UI', 'sans-serif'],
      },
      boxShadow: {
        card: '0 1px 2px 0 rgba(20, 36, 58, 0.04), 0 1px 3px 0 rgba(20, 36, 58, 0.05)',
        'card-hover': '0 4px 12px -2px rgba(20, 36, 58, 0.08), 0 2px 4px -2px rgba(20, 36, 58, 0.04)',
        dropdown: '0 10px 30px -5px rgba(20, 36, 58, 0.14), 0 4px 10px -2px rgba(20, 36, 58, 0.06)',
      },
    },
  },
  plugins: [],
};
