import { defineConfig } from 'vitest/config';
import path from 'path';

export default defineConfig({
  resolve: {
    alias: {
      $lib: path.resolve('./src/lib'),
      $app: path.resolve('./node_modules/@sveltejs/kit/src/runtime/app'),
    },
  },
  test: {
    include: ['src/**/*.{test,spec}.{js,ts}'],
    environment: 'jsdom',
    globals: true,
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html', 'lcov'],
      reportsDirectory: './test-reports/coverage',
      exclude: [
        'node_modules/',
        'src/app.d.ts',
        'src/app.html',
        '**/*.d.ts',
        '**/*.config.{js,ts}',
        '**/__tests__/**',
      ],
    },
  },
});

