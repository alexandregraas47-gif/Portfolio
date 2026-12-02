import { defineConfig } from 'vite';
export default defineConfig({
  build: { target: 'es2020', chunkSizeWarningLimit: 1200 },
  // three-mesh-bvh charge ses workers via new URL(...) : ne pas le pré-empaqueter en dev
  optimizeDeps: { exclude: ['three-mesh-bvh', 'three-gpu-pathtracer'] },
  worker: { format: 'es' },
});
