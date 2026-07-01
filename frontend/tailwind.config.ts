import type { Config } from 'tailwindcss'

const config: Config = {
  content: ['./app/**/*.{ts,tsx}', './lib/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        base: '#0d0d13',
        surface: '#15151f',
        accent: '#4f8dff',
      },
    },
  },
  plugins: [],
}

export default config
