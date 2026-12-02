# La Tour d'Alex — portfolio 3D

Étape 1 du brief (`BRIEF.md`) : le prototype porté à l'identique dans un projet Vite.
Three.js est volontairement figé en **0.128.0** (même version que le prototype) pour garder exactement le même rendu.

## Lancer
```bash
npm install
npm run dev      # http://localhost:5173
npm run build    # sortie dans dist/
```

## Ajouter des images
Dans `src/main.js`, objet `IMAGES` : `IMAGES['01'] = ['/img/duo-1.jpg', '/img/duo-2.jpg']`
(fichiers à mettre dans `public/img/`). Les 2 premières images remplissent les 2 cadres de la salle, toutes servent à la galerie (clic sur un cadre en mode 360°).

## Prochaines étapes
Voir la section 10 de `BRIEF.md`.
