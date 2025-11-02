/** @type {import('tailwindcss').Config} */
export default {
  content: ['./src/**/*.{html,js,svelte,ts}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Paleta de cores dark theme - Dark Purple and Golden
        dark: {
          bg: {
            primary: '#1a0b2e', // Deep dark purple
            secondary: '#2d1b4e', // Medium dark purple
            tertiary: '#3d2a5e', // Lighter purple
          },
          text: {
            primary: '#f5f5dc', // Cream/beige (works well on purple)
            secondary: '#d4af37', // Golden
            tertiary: '#b8941f', // Darker golden
          },
          accent: {
            blue: '#d4af37', // Golden blue replacement
            purple: '#8b5cf6', // Keep purple accent
            green: '#d4af37', // Golden green replacement
            red: '#f39c12', // Golden-orange for warnings/errors
          },
        },
        // Paleta de cores light theme - White and Golden
        light: {
          bg: {
            primary: '#ffffff', // Pure white
            secondary: '#fafafa', // Off-white
            tertiary: '#f5f5f5', // Light gray
          },
          text: {
            primary: '#1a1a1a', // Dark text
            secondary: '#4a4a4a', // Medium gray
            tertiary: '#6a6a6a', // Lighter gray
          },
          accent: {
            blue: '#d4af37', // Golden blue replacement
            purple: '#b8941f', // Darker golden purple replacement
            green: '#d4af37', // Golden green replacement
            red: '#c1770d', // Darker golden-orange for warnings/errors
          },
        },
      },
      animation: {
        'fade-in': 'fadeIn 0.5s ease-in-out',
        'slide-up': 'slideUp 0.5s ease-out',
        'count-up': 'countUp 2s ease-out',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%': { transform: 'translateY(20px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        countUp: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
      },
    },
  },
  plugins: [],
}

