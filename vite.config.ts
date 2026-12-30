import { defineConfig } from 'vite';
import { reviewServer } from './tools/review-server.ts';
export default defineConfig({ plugins: [reviewServer()], server: { host: '127.0.0.1', port: 5180, strictPort: true }, build: { target: 'es2023', chunkSizeWarningLimit: 6000 }, optimizeDeps: { include: ['three/webgpu', 'three/tsl'] } });
