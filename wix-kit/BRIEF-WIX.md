# Kit Wix · Portfolio d'Alexandre Graas

> **IMPORTANT — LANGUAGE: the portfolio is in ENGLISH. Write every page, title, button and caption in English** (translate the French content of this brief; the final English texts for KSI Airlines, Saturn Hospitality Group and Fashion Lab are ready in `FICHES-KSI-SATURN-FASHIONLAB.md`). **DUO by UNSEEN has been removed from the portfolio: do not include it.**
> Ready-made interactive case-study pages (bilingual, English by default): `globalcareer/page/` and `orion/page/`.


À donner tel quel à l'assistant qui construit le site sur Wix, avec le dossier `images/`.

---

## 1. Prompt prêt à coller

> Tu vas m'aider à créer mon portfolio sur Wix (Wix Studio ou l'éditeur Wix, comme tu préfères), **dans l'esprit du site d'Apple** : fond blanc ou noir, très grandes typographies, beaucoup d'espace, une seule idée par section, de grandes images, aucune décoration inutile.
> Je suis **Alexandre Graas**, étudiant en double diplôme MSc / Programme Grande École **Brand & Marketing Management** à **ICN Business School** (campus de Berlin). Je cherche **un stage ou un emploi en brand / marketing / produit**, idéalement à l'international. Le site doit être **en ligne vite** : mieux vaut une version simple et propre qu'une version parfaite trop tard.
> Utilise **uniquement** les textes et les images de ce kit. **N'invente aucun chiffre, client, résultat ou témoignage.** Laisse les champs marqués « À COMPLÉTER » visibles pour moi, ne les remplis pas.
> Suis la structure de la section 3, la direction artistique de la section 2 et les textes de la section 4. Guide-moi pas à pas (quel modèle choisir, quelle section créer, quoi coller où).

---

## 2. Direction artistique (façon apple.com)

- **Couleurs :** blanc `#FFFFFF`, gris clair `#F5F5F7` (fonds de sections alternés), noir `#1D1D1F` (texte), gris `#6E6E73` (texte secondaire). Une seule couleur d'accent : **bleu nuit `#0B1A4A`** pour les boutons et les liens. Les sections « produit » (GlobalCareer, KSI) peuvent passer en fond noir `#000000` avec texte blanc, comme les pages iPhone Pro d'Apple.
- **Typographie :** une seule famille, sans empattement, proche de SF Pro : **Inter** (ou « Helvetica Neue » / « Poppins » si Inter n'est pas disponible). Titres très gras et très grands (64–96 px sur ordinateur, 40–48 px sur mobile), sous-titres moyens, texte courant 17–19 px.
- **Mise en page :** une colonne centrée, largeur max ~980 px pour le texte. Titre court + une phrase + une grande image. Beaucoup d'air entre les sections (120–160 px).
- **Images :** grandes, bord à bord ou dans des cartes à coins arrondis (18–24 px), sans cadre ni ombre lourde.
- **Boutons :** pilules arrondies, « Voir le projet › », « Me contacter › » (liens texte avec chevron, style Apple).
- **Animations :** sobres seulement (apparition en fondu au défilement). Pas de carrousel automatique.
- **Mobile d'abord :** tout doit être lisible sur téléphone (les recruteurs ouvrent souvent le lien sur mobile).

---

## 3. Structure du site

1. **Accueil**
   - Hero : « Alexandre Graas. » / sous-titre « Brand & marketing. Des marques qu'on a envie de vivre. » / ligne : « ICN Business School · Nancy → Berlin · En recherche de stage / emploi ». Boutons : « Voir mes projets › » et « Me contacter › ». Image : `00-bureau.jpg`.
   - **Projets à la une** (5 grandes cartes, une par section, en alternant fond clair / fond noir) : GlobalCareer, ORION, KSI Airlines × Saturn, Fashion Lab, Mercedes S-Class W223 simulator.
   - **Autres projets** (grille de cartes plus petites) : The Accessible Dream, Umami Bento, MAZIC, Child'N'Fun.
   - **Expériences** (liste sobre) : Printemps, Bandai, Port Douglas (Australie).
   - **Compétences** (une ligne de mots-clés) : Brand management · Positionnement · Identité visuelle · Stratégie de campagne · Études de marché · Product management · UX/UI · IA & automatisation.
   - **Contact** (bandeau final) : « Une idée, un projet ? Parlons-en. » + email + LinkedIn + CV.
2. **Une page par projet à la une** (même gabarit) : titre, catégorie, phrase d'accroche, grande image, « Le défi », « Ce que j'ai fait », « Mon rôle », compétences (puces), galerie, lien « Projet suivant › ».
3. **À propos** (optionnel si le temps manque) : parcours, langues, centres d'intérêt (À COMPLÉTER).
4. **Contact** : email, LinkedIn, bouton « Télécharger mon CV (PDF) ».

---

## 4. Contenus

### Contact (À COMPLÉTER)
- Email : À COMPLÉTER
- LinkedIn : À COMPLÉTER
- CV PDF : À COMPLÉTER
- Bonus : lien vers « La Tour d'Alex », mon portfolio immersif en 3D (lien À COMPLÉTER une fois partagé).

### ★ 11 · GlobalCareer — Projet personnel · Innovation digitale & IA
- **Page d'étude de cas prête :** `globalcareer/page/` (8 séquences au défilement, globe animé, voyage entre les villes, moteur de veille, Application Studio ; FR/EN, anglais par défaut). À intégrer via Ajouter > Intégrer > Code HTML / iframe, ou à reproduire en sections Wix.
- **Accroche :** *From career search to career journey.* Reimagining the international job search experience.
- **Le défi :** chercher un stage à l'international, c'est des offres éparpillées sur des dizaines de sites, des conditions de visa floues, des annonces expirées et des CV à réécrire sans fin.
- **La solution :** une application web qui transforme la recherche en voyage.
  - **Veille automatisée** deux fois par jour (09:00 et 17:00, heure de Berlin) : offres centralisées depuis plusieurs sources, doublons écartés, pistes classées selon mes critères.
  - **Globe interactif** : chaque offre devient une destination, avec une animation de vol depuis Berlin.
  - **Expérience inspirée de l'aviation premium** : bleu nuit, noir et champagne, interface façon écran de bord, identité sonore désactivable.
  - **Application Studio avec Google Gemini** : analyse de l'offre, CV et lettre adaptés, puis un audit IA qui traque les incohérences et les exagérations. Je garde la main : **aucune candidature n'est envoyée automatiquement.**
  - **Vérification et suivi** : disponibilité des annonces contrôlée quand c'est possible, favoris, candidatures, entretiens, réponses.
- **Technologie :** Python, GitHub Actions, Google Apps Script, Google Sheets, Gemini API, Three.js, Web Audio API.
- **Résultats :** prototype fonctionnel. Au 4 décembre 2026, **155 pistes détectées** (des opportunités repérées, pas toutes vérifiées ni compatibles).
- **Et après :** fiabiliser la qualification des offres, passer en multi-utilisateur, tester avec d'autres étudiants et des services carrières.
- **Mon rôle :** concept, product management, direction artistique, UX/UI, pilotage du développement assisté par IA, tests. *(Développé avec l'aide d'outils d'IA générative : ne pas le présenter comme un projet codé seul.)*
- **Compétences :** Product management · IA & automatisation · UX/UI · Gamification · Design thinking.
- **Images :** `11-globalcareer-salle.jpg`, `11-globalcareer-ecran-accueil.jpg`, `11-globalcareer-ecran-vol.jpg`, `11-globalcareer-ecran-offres.jpg`, `11-globalcareer-ecran-mobile.jpg`. (Captures réelles de l'interface, avec des données de démonstration.)

### ★ 12 · ORION — Projet personnel · IA locale & product design
- **Le brief complet est dans `orion/BRIEF_ORION.md`** (préparé avec le ChatGPT qui a accompagné le développement) : le suivre à la lettre, surtout les règles de transparence.
- **Accroche :** ORION — L'intelligence locale, pensée pour moi. / *Local intelligence, personal by design.*
- **Page prête à l'emploi :** `orion/page/` est une page d'étude de cas complète, bilingue FR/EN, avec noyau animé, architecture cliquable, fonctionnalités avec badges de statut et simulation du « double clap » (sans micro ni caméra). Sur Wix : soit l'intégrer via **Ajouter > Intégrer > Code HTML / iframe** (en hébergeant le dossier), soit reproduire sa structure en sections Wix.
- **Toujours distinguer :** « Capture réelle » (images 01 à 03), « Concept art » (04 et 05, non contractuels), « Expérimental · à valider » (réveil double clap, gestes caméra, web de bout en bout).
- **Ne pas** inventer de démo, de bouton Télécharger ou Live Demo, de chiffres marketing ; ne pas afficher les scores de benchmark comme des KPI.
- **Écusson FC Barcelona** visible sur certaines captures : appartient à son titulaire, aucune affiliation ; vérifier les droits avant publication publique.
- **Images :** `12-orion-salle.jpg` (3D render of the portfolio room), `12-orion-1_prototype_veille.png`, `12-orion-2_prototype_ecoute.png`, `12-orion-3_conversation_reelle.png` (captures réelles), `12-orion-4_concept_direction_artistique.png`, `12-orion-5_concept_planche_design.png` (concepts).
- À placer dans les **Projets à la une**, à côté de GlobalCareer (même gabarit premium, fond noir).

### ★ 07 · KSI × Saturn — Projet personnel · Création de marque
- **Accroche :** un groupe de luxe imaginé de A à Z.
- **Texte :** KSI Airlines, compagnie « hyper-premium » : quatre classes, sept avions, 32 hubs et son programme de fidélité KSI Horizon. Saturn Hospitality Group : cinq marques d'hôtels installées dans chaque hub KSI. Deux identités, bleu nuit et émeraude, reliées par l'or, et deux sites web en neuf langues.
- **Compétences :** Architecture de marque · Identité visuelle · Sites web · Direction artistique.
- **Partenaires (à afficher clairement sur la page KSI × Saturn et en pied de page) :** FC Barcelona (Pedri, Gavi, Raphinha), Charles Leclerc, SkyTeam, American Express et Accor sont de vrais noms utilisés dans des partenariats **imaginés** pour un projet étudiant : aucune affiliation, aucun sponsoring, aucune approbation, personne n'a été contacté, les marques appartiennent à leurs titulaires. Reprendre le texte « About the partners » des fiches.
- **Nom :** le groupe hôtelier s'appelle désormais **Saturn Hospitality Group** (ex-Meridian, trop proche d'une vraie chaîne).
- **Images :** `07-ksi-saturn-salle.jpg`, `07-ksi-site.jpg`, `07-ksi-visuel-avion.jpg`, `07-ksi-visuel-cabine.jpg`, `07-ksi-visuel-residence.jpg`, `07-saturn-visuel.jpg`, `07-ksi-partenariat-barca.jpg`.
- Liens vers les deux sites Wix : À COMPLÉTER.

### ★ 03 · Fashion Lab — Business Models & Entrepreneurship
- **Accroche :** ta garde-robe, stylée par l'IA.
- **Texte :** une app de styliste personnel IA qui transforme sa garde-robe en tenues, avec revente en un geste et récompenses. Sondage de 28 réponses, business model canvas, analyse de valeur durable, seuil de rentabilité, et un site web sur Wix.
- **Compétences :** App IA · Business model · Étude utilisateurs · Site Wix.
- **Images :** `03-fashion-lab-salle.jpg`, `03-fashion-lab-site.jpg`, `03-fashion-lab-app-1.jpg`, `03-fashion-lab-app-2.jpg`, `03-fashion-lab-sondage.jpg`.
- Lien vers le site Wix : À COMPLÉTER.

### 13 · Classe S W223 Brabus — Projet personnel · Simulateur Unreal Engine 5
- **Accroche :** une limousine de luxe, simulée jusque dans ses phares.
- **Texte :** un simulateur de conduite construit sous Unreal Engine 5 autour d'une Mercedes Classe S W223 Brabus, sur une autoroute allemande, de jour comme de nuit.
- **Ce qui fonctionne et a été vérifié en jeu :** phares Matrix (feux de route avec découpage autour de plusieurs véhicules, vérifié de nuit sur une voiture à environ 60 m), bascule jour/nuit, éclairage d'ambiance intérieur à plusieurs couleurs, portes, capot, coffre, sièges, vitres et toit animés, vues arrière et conducteur.
- **Aides à la conduite simulées :** Distronic (régulation de distance), surveillance d'angle mort, freinage d'urgence — **en cours d'amélioration** (le freinage d'urgence reste imprécis).
- **À venir :** mouvement physique des modules de phares, aires de repos et sorties à l'allemande, maintien de voie, son et accélération plus crédibles, version Windows empaquetée.
- **Méthode :** développement assisté par IA (scripts Python dans l'éditeur, Blueprints générés), test en jeu après chaque changement, état « vérifié / non vérifié » tenu à jour.
- **Mon rôle :** cahier des charges, direction artistique, pilotage du développement assisté par IA, tests.
- **Mention obligatoire :** projet personnel, sans affiliation avec Mercedes-Benz ni Brabus ; modèle 3D d'origine tiers (non créé par moi).
- **Ne pas publier :** chemins Windows, noms de fichiers ou de scripts internes, liste des touches.
- **Compétences :** Unreal Engine 5 · Expérience automobile · Design d'interaction · Pilotage de projet avec l'IA.
- **Images :** `13-w223-salle.jpg` (3D render of the portfolio room), `13-w223-autobahn.jpg`, `13-w223-interieur.jpg`, `13-w223-ambiance.jpg`, `13-w223-phares.jpg`, `13-w223-distronic.jpg`, `13-w223-anglemort.jpg`, `13-w223-portes.jpg`.

### 02 · The Accessible Dream — Branding · Campagne ICN
- Campagne de notoriété internationale pour ICN Business School : l'étudiant est le héros, ICN est la rampe de lancement. Trois piliers (Prove it, Live it, Reach it), un court-métrage, des Future Talks et la signature « Dream Big. Start Here. ».
- Avec Axelle Thomas, Adrita Dam, Gerardo Hidalgo.
- Compétences : Stratégie de campagne · Réseaux sociaux · Gestion de crise. Image : À COMPLÉTER (export Canva).

### 04 · Umami Bento — Étude de marché · 2025
- Étude de marché de la marque Umami Bento : marché du bento en Europe, offre, SWOT, PESTEL, segmentation avec persona, plan de communication et extensions de gamme (bento chauffant, gourdes).
- Compétences : Étude de marché · SWOT & PESTEL · Persona · Extension de gamme. Image : À COMPLÉTER.

### 05 · MAZIC — Étude qualitative · 2024
- Étude qualitative de MAZIC, une entreprise qui utilise la musique pour améliorer le bien-être au travail : ses offres, ses concurrents, ses clients, un guide d'entretien, un SWOT et une revue de littérature.
- Compétences : Entretiens · Concurrence · SWOT. Image : À COMPLÉTER.

### 06 · Child'N'Fun — Engagement associatif · ICN Business School · 2024
- **Accroche :** rendre le handicap visible, et l'inclusion concrète.
- **Contexte :** Child'N'Fun est l'association d'ICN qui aide des enfants en situation de handicap et met le handicap en lumière : activités adaptées, contact direct, sensibilisation à l'école, sur les réseaux et en conférence.
- **Nos valeurs :** Inclusion · Empathie · Égalité des chances · Autonomie.
- **Ce que nous avons fait (mandat 2023-2024) :**
  - **Ateliers à l'IME Raymond Carel (Vandœuvre)**, avec l'association Mekong : une matinée de peinture, jardinage et jeux de société. Retour positif de la directrice et des éducateurs, et validation d'une poursuite du partenariat.
  - **Visioconférence de sensibilisation** (1 h 30) avec des témoignages de Nicolas Zimmer et Nathalie Reis (directrice du CAPS). Peu de participants, mais un format posé pour la suite (présentiel ou hybride).
  - **Escape game avec le BDA** : préparé et promu (vidéo, affiche), puis annulé pour des contraintes d'organisation. Il a quand même fait connaître l'association.
  - **Ventes solidaires** au Village des Solidarités d'ICN et aux Journées Portes Ouvertes.
- **Méthode :** réunion de lancement (répartition des tâches, deadlines), communication (réseaux, e-mails), vérification, rétrospective.
- **Bilan honnête :** beaucoup d'obstacles pendant le mandat ; l'association doit se réinventer pour durer. Pistes : visites régulières à l'IME, nouveaux partenariats, conférence en présentiel, plus de notoriété.
- **Ce que ça m'a appris :** gestion de projet en équipe, partenariats avec des structures médico-sociales, communication de sensibilisation, et savoir tirer un bilan lucide.
- **Équipe :** Alexandre Graas, Noah Dal Borgo, Fatima Ez Zahraa Rakib, Rania Elksiouar, Cyril Taofifinua, Lyvan Tay, Jordy Mambert, Mathis Varinich.
- **Compétences :** Inclusion · Gestion de projet · Partenariats · Communication.
- **Images :** `06-childnfun-salle.jpg`, `06-childnfun-logo.jpg`, `06-childnfun-equipe-ime.jpg`, `06-childnfun-affiche-conference.jpg`, `06-childnfun-affiche-escape-game.jpg`, `06-childnfun-vente-solidaire.jpg`.
- ⚠️ Ne publier **aucune photo où l'on voit des enfants** (même floutés) : uniquement celles de ce kit.

### Expériences
- **Printemps** — Expérience professionnelle. Missions : À COMPLÉTER.
- **Bandai** — Expérience professionnelle. Missions : À COMPLÉTER.
- **Port Douglas, Australie** — Volontariat de 2 mois au Wildlife Habitat : nettoyage des enclos, préparation de la nourriture, accueil des visiteurs et logistique. Un terrain où l'on apprend la rigueur et le contact avec le public.

---

## 5. Règles

- Rien d'inventé : pas de faux chiffres, logos clients, témoignages ou récompenses.
- Pas de données personnelles en dehors de l'email et du LinkedIn choisis (pas de téléphone ni d'adresse).
- Titre SEO de l'accueil : « Alexandre Graas · Brand & Marketing Portfolio ». Description : « Portfolio d'Alexandre Graas, étudiant Brand & Marketing Management à ICN Business School : création de marque, campagnes, études de marché et innovation digitale. »
- Version 1 = Accueil + 4 pages projets + Contact. Le reste peut venir après.
