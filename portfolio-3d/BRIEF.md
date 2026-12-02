# Brief — « La Tour d'Alex » : portfolio 3D immersif (version production)

## 0. Contexte
Alexandre Graas (« Alex »), étudiant ICN Business School (Grande École + MSc Brand & Marketing Management, Nancy puis Berlin). Ce site sert à **présenter ses projets et expériences à l'école** (pas un CV, pas une candidature). Il doit refléter sa créativité : effet « waouh », style des portfolios motion design vus sur TikTok.

**Référence fournie : `voyage3d.html`** (prototype fonctionnel, un seul fichier, Three.js r128 via CDN). Le comportement, la structure des étages, la caméra et le mode 360° sont déjà codés dedans : **le lire en entier avant de commencer**. Le but est de le reconstruire proprement, de le rendre rapide et robuste, et d'y mettre les vraies images.

## 1. Concept
Tour d'entreprise. Le visiteur commence dans le bureau d'Alex (dernier étage), prend l'ascenseur **vers le bas** (scroll = descente), et chaque étage est une salle dédiée à un projet ou une expérience. Arrivée au rez-de-chaussée : « Parlons-en. » (contact).

Étages (12, du haut vers le bas) :
| Étage | Contenu | Objet 3D sur socle |
|---|---|---|
| 0 (haut) | Mon bureau | bureau + écran « ALEX / Brand & marketing / Portfolio 2026 » |
| 01 | DUO by UNSEEN (Brand Management, projet final) | deux flacons imbriqués |
| 02 | The Accessible Dream (campagne ICN) | anneaux + flèche |
| 03 | Fashion Lab (Business Models & Entrepreneurship) | cintre + t-shirt |
| 04 | Umami Bento (étude de marché 2025) | bento |
| 05 | MAZIC (étude qualitative 2024) | casque + égaliseur animé |
| 06 | Child'N'Fun (association 2024) | cœur extrudé + billes |
| 07 | Celestia Airways (compagnie fictive, 2 sites web) | avion |
| 08 | Printemps (expérience pro) | sac |
| 09 | Bandai (expérience pro) | briques |
| 10 | Port Douglas, Australie (volontariat 2 mois, Wildlife Habitat) | globe |
| RDC | Contact « Parlons-en. » | objet contact |

Textes, tags et chips : voir le tableau `STEPS` du prototype (source de vérité, à déplacer dans un fichier `content.json` ou `content.ts`).

## 2. Ce qui change par rapport au prototype
1. **Vraies images dans chaque salle** : 2 cadres muraux par étage (déjà prévus), et clic pour agrandir avec galerie (3–4 images par projet). Chaque projet a sa liste `images[]`.
2. **Mode 360° dans chaque pièce** (déjà prototypé) : bouton « Explorer en 360° » à l'arrêt d'un étage, la caméra entre au centre de la salle, glisser pour regarder autour, ▲▼ / molette / WASD pour marcher, clic sur un cadre = galerie, Échap = sortie. À ajouter : **gyroscope sur mobile** (DeviceOrientation, avec permission iOS), inertie au drag, collision simple avec le socle.
3. **Écrans** dans les salles : pour Celestia Airways, afficher captures des 2 sites + lien externe cliquable ; pour Fashion Lab, capture du site Wix.
4. **Contact réel** : email + LinkedIn cliquables (à fournir par Alex).
5. Vérification visuelle complète sur vrais appareils (le prototype n'a **jamais été vu par son auteur dans un rendu GPU réel** : s'attendre à ajuster échelles, éclairages, placement des cadres).

## 3. Stack technique recommandée
- **Vite + TypeScript + Three.js (version récente)**, modules ES, pas de CDN.
- Scroll : **Lenis** (ou scroll natif lissé comme dans le prototype), animations de timeline : **GSAP + ScrollTrigger** si utile, sinon garder la logique par phases du prototype (voir §4).
- Post-traitement léger et optionnel (bloom discret, vignette) via `postprocessing`, désactivé sur mobile bas de gamme.
- Environnement : `PMREMGenerator` (comme le prototype) ou HDRI compressé léger.
- Images : pipeline de build qui convertit en **WebP/AVIF**, 2 tailles (1600px galerie, 1024px texture murale), génération de mipmaps ; textures GPU compressées (KTX2/Basis) en option.
- Un seul `renderer`, un seul canvas plein écran, HUD en HTML/CSS au-dessus.
- Hébergement : **Cloudflare Pages ou Vercel**, domaine perso (ex. `alexandregraas.com` / `.fr` à acheter par Alex), HTTPS, compression Brotli, cache long sur les assets hashés.

## 4. Spécification de la caméra et du scroll (reprendre tel quel, c'est calé)
- 1 station = `STEP = max(640px, innerHeight*1.5)` de scroll. Hauteur totale = `(N-1)*STEP + innerHeight`.
- `smoothP += (cible - smoothP) * 0.08` (lissage). `u = smoothP*(N-1)`, `seg = floor(u)`, `f = u - seg`.
- Phases d'un segment (lissées par smoothstep) : arrêt dans la salle `0–.12` ; marche vers l'ascenseur `.12–.30` ; portes qui se ferment `.30–.40` ; descente `.40–.78` (léger tremblement) ; portes qui s'ouvrent `.78–.88` ; marche vers l'objet `.88–1.0`.
- Étage = groupe à `y=(N-1-k)*6`. Pièce : `x∈[1.85,22]`, `z∈[-6,6]`, caméra d'arrêt à `x=7.5`, regard sur l'objet à `x=14`, objet à `z=±2.2` en alternance (le panneau de texte HTML est du côté opposé). Mur d'ascenseur à `x=1.7`, baie vitrée à `x=22.1`, skyline derrière.
- FOV 55 avec « punch » proportionnel à la vitesse de scroll ; regard qui suit légèrement le pointeur ; `prefers-reduced-motion` : pas de lissage, pas de tremblement.
- Afficheur d'ascenseur HTML (▼ + numéro d'étage + nom) pendant la descente ; points de navigation à droite ; barre de progression en haut.
- Optimisation déjà prévue : seuls les étages à moins de 1,7 niveau de la caméra sont rendus (`group.visible`). Garder et généraliser (frustum culling, instanciation pour la skyline).

## 5. Direction artistique (charte)
- Couleurs : encre `#0A0E33`, cobalt `#2230F5`, papier `#F1EDFA`, rose `#FFC3E6`, pervenche `#8A94FF`. Chaque étage a une teinte d'accent (`bg` dans `STEPS`).
- Typo : **Archivo** (axes largeur/graisse) pour les titres en capitales massives, **Instrument Serif italique** pour les accents.
- Matériaux : verre/chrome/laqué (MeshPhysicalMaterial avec clearcoat), enseignes d'étage en CanvasTexture (numéro géant + titre + tag), moquette texturée, plafonds lumineux.
- Ton : sûr de lui, élégant, un peu déluré. Pas de jargon corporate creux.

## 6. Performance et robustesse (point critique : une présentation devant la classe, souvent sur un ordinateur d'école ou un téléphone)
- Cible : 60 fps desktop, **≥ 30 fps sur un téléphone milieu de gamme**. `pixelRatio` plafonné à 2 (1,5 sur mobile), qualité dynamique si le fps chute.
- Poids total de la première charge < 5 Mo ; images de galerie chargées à la demande ; préchargeur avec progression.
- **Repli sans WebGL** : version HTML statique lisible (déjà amorcée avec `.nogl`) + lien PDF.
- Mobile : textes lisibles (panneau semi-opaque), contrôles tactiles pour le 360°, pas de survol obligatoire, orientation portrait et paysage.
- Accessibilité : navigation clavier, `aria-label` sur les contrôles, contraste du texte, respect de `prefers-reduced-motion`, titre de page et métadonnées OpenGraph (image de partage).
- Tests : Chrome, Safari (iOS inclus), Firefox ; un ordinateur sans carte graphique dédiée.

## 7. Contenu à intégrer (en attente d'Alex)
- Images : exports Canva (PNG/JPG) des pages clés de chaque projet, 3–4 par projet ; photos pour Printemps, Bandai, Port Douglas.
- Une phrase de **rôle d'Alex** par projet (beaucoup sont des travaux de groupe : citer les coéquipiers là où c'est pertinent, ex. The Accessible Dream avec Axelle Thomas, Adrita Dam, Gerardo Hidalgo).
- Liens des 2 sites de Celestia Airways ; lien du site Wix de Fashion Lab.
- Printemps et Bandai : poste, dates, missions, résultats.
- Email et LinkedIn.
- Choix final du nom de domaine.

## 8. Livrables
1. Dépôt Git propre (README : installation, lancement, build, ajout d'un projet = ajout d'une entrée dans `content` + ses images).
2. Site déployé sur un domaine stable + version de secours (lien direct de l'hébergeur).
3. Script de préparation des images (dossier `raw/` → `public/img/` optimisé).
4. Checklist de test mobile/desktop remplie.

## 9. Hors périmètre / en parallèle
- **PDF du portfolio** : produit séparément (Canva, même charte et mêmes contenus), exporté en PDF ; lien de téléchargement à mettre sur le site.
- Pas de vidéo rendue (idée abandonnée au profit du site 3D).

## 10. Ordre de travail proposé
1. Reproduire le prototype à l'identique dans Vite/TS (parité visuelle et de comportement).
2. Passer le contenu dans un fichier de données ; brancher images et galerie.
3. Mode 360° complet (gyroscope, inertie, collisions).
4. Optimisation, repli, accessibilité.
5. Déploiement, domaine, tests sur appareils réels, ajustements fins avec Alex.
