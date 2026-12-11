import path from 'node:path'
import tailwindcss from '@tailwindcss/vite'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

const base = process.env.BASE_PATH || '/'

// Node versions that ship the experimental Web Storage API define a global
// `localStorage` that stays undefined unless --localstorage-file is given. That
// global shadows the jsdom storage inside test workers, so jsdom-backed tests
// see `window.localStorage === undefined`. Disable it for the workers only.
const isNodeWebStorageShadowingJsdom =
  'localStorage' in globalThis && typeof globalThis.localStorage === 'undefined'

export default defineConfig({
  base,
  plugins: [tailwindcss(), vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/test/setup.ts',
    poolOptions: {
      forks: {
        execArgv: isNodeWebStorageShadowingJsdom ? ['--no-experimental-webstorage'] : [],
      },
    },
  },
})
