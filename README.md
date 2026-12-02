# La Tour d'Alex — portfolio 3D

Étape 1 du brief (`BRIEF.md`) : le prototype porté à l'identique dans un projet Vite.
Three.js 0.187, rendu physique. Réglages de lumière en tête de `src/main.js` (`EXPOSURE`, `LIGHT`).

- `src/realism.js` : éclairage HDRI (CC0, paquet `@pmndrs/assets`), matières PBR, post-traitement,
  niveau de qualité (`?q=low` / `?q=high` pour forcer).
- `src/photo.js` : **mode photo**. À l'arrêt, l'image est recalculée en path tracing et devient
  photo-réaliste en quelques secondes (ordinateurs seulement ; `?photo=0` pour couper, `?photo=1` pour forcer).
- `npm run textures` régénère les textures de matières (`public/tex/`, procédurales, sans droits).

## Lancer
```bash
npm install
npm run dev      # http://localhost:5173
npm run build    # sortie dans dist/
npm run images   # prépare les images (voir plus bas)
```

## Modifier le contenu

Tout le contenu est dans [`src/content.json`](src/content.json) : textes, tags, chips, teinte
de l'étage (`bg`), objet 3D (`exhibit`), rôle, coéquipiers, images, et en haut l'email,
le LinkedIn et le PDF (`site`).

**Ajouter un projet** = ajouter une entrée dans `projects` (l'ordre du tableau = l'ordre des
étages, du haut vers le bas). Objets disponibles pour `exhibit` : `duo`, `dream`, `closet`,
`bento`, `mazic`, `heart`, `plane`, `bag`, `blocks`, `globe`, `contact`.

## Ajouter des images

1. Déposer les fichiers (PNG, JPG… exports Canva, photos) dans `raw/<slug>/`, où `<slug>`
   est le champ `slug` du projet (ex. `raw/duo/affiche.png`).
2. Les lister dans `images` du projet, sans extension, dans l'ordre voulu :
   `"images": ["affiche", "flacons", "persona"]`.
3. `npm run images` : crée `public/img/<slug>/<nom>-1600.webp` (galerie) et `-1024.webp`
   (cadre mural), et signale les oublis (image listée mais absente, ou l'inverse).

Les 2 premières images vont sur les cadres de la salle ; toutes sont dans la galerie, qui
s'ouvre d'un clic sur un cadre (à l'arrêt dans la salle ou en mode 360°).
Les fichiers de `raw/` ne sont pas versionnés ; ceux de `public/img/` le sont.

## Prochaines étapes
Voir la section 10 de `BRIEF.md`.
