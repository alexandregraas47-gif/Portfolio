import { defineConfig } from 'vite';
export default defineConfig({
  base: './', // chemins relatifs : marche à la racine d'un domaine comme dans un sous-dossier
  build: { target: 'es2020', chunkSizeWarningLimit: 1200 },
  // three-mesh-bvh charge ses workers via new URL(...) : ne pas le pré-empaqueter en dev
  optimizeDeps: { exclude: ['three-mesh-bvh', 'three-gpu-pathtracer'] },
  worker: { format: 'es' },
});
