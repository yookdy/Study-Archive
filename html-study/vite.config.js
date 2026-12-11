import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  root: process.env.INIT_CWD || '.',
  plugins: [react()],
});