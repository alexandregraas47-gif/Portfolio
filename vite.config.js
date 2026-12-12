import { defineConfig } from 'vite';
export default defineConfig({
  base: './', // chemins relatifs : marche à la racine d'un domaine comme dans un sous-dossier
  build: { target: 'es2020' },
});
