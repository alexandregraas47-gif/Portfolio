# ORION — Brief de transfert pour l’IA du portfolio

**Destination :** portfolio professionnel d’Alexandre, Wix. **Projet :** prototype personnel Windows, développé en novembre 2026 avec assistance IA. **État documenté :** V15, dernière archive de démarrage révisé du 29 novembre 2026 ; pas de validation physique ultérieure établie. Ne pas modifier le logiciel, le dépôt privé ni les autres pages du portfolio.

## 1. Mission et positionnement

Créer une page projet immersive, bilingue FR/EN, cohérente avec la page GlobalCareer existante. ORION est une expérimentation de product design et d’intelligence artificielle locale : comment transformer un assistant conversationnel en compagnon informatique capable de comprendre une intention, d’utiliser des outils et de donner un retour vérifiable ? Le projet répond au désir d’un assistant personnel inspiré de JARVIS, indépendant autant que possible des services cloud et des abonnements payants. Il ne s’agit ni d’une entreprise ni d’un produit commercial ni d’un assistant général autonome déjà finalisé.

**Rôle d’Alexandre :** Project Creator · AI-assisted Product Builder · Product Designer · Product Manager · Creative Direction. Alexandre définit la vision, l’identité, les fonctionnalités, les contraintes, les critères d’acceptation, teste les versions sur son ordinateur et pilote les arbitrages. ChatGPT intervient dans la conception technique et la production du code ; Claude a contribué aux audits, benchmarks et lots de développement ; Gemini a apporté des pistes d’architecture et de perception. Ne pas présenter Alexandre comme l’auteur manuel de tout le code ni inventer d’équipe, de clients ou de déploiement commercial.

## 2. Parcours produit et état réel

| Domaine | Ce qui existe / a été observé | Ce qui reste à confirmer ou développer |
|---|---|---|
| Interface | Overlay Windows Electron/Three.js, noyau circulaire bleu-grenat-or, écusson Barça dans le prototype, particules, modes compact/agrandi, états écoute/analyse/parole, panneau texte et mémoire. | Le rendu cinématographique des concept arts n’est pas le rendu exact du logiciel ; interaction gestuelle du noyau non achevée. |
| Voix | Faster-Whisper Medium GPU pour le français ; Piper voix masculine, synthèse persistante ; wake word ORION et conversation continue testés dans les anciennes versions. L’utilisateur a confirmé le contrôle musical vocal, dont mise en pause rapide. | Erreurs de transcription (homophones, noms propres) et fiabilité inégale ; interruption vocale pendant la parole non entièrement réalisée. |
| Réveil V15 | Double clap + « Bonjour ORION » ; double clap + « Au revoir » pour la veille. Détecteur acoustique, logique d’état, révision des indications et animation de transition dans l’archive. | Première V15 : réveil physique en échec chez l’utilisateur. Démarrage révisé livré, pas de test réel concluant documenté. Ne jamais présenter le double clap comme validé. |
| IA locale | Ollama, Qwen2.5 7B, appels d’outils natifs, contexte, garde-fous et confirmations. Comparaison de Qwen3, Qwen3.5 et Ministral. | Compréhension générale et planification complexe encore irrégulières ; pas de fiabilité universelle démontrée. |
| Contrôle Windows | Ouverture/fermeture d’applications, Spotify, calculatrice, navigation de fenêtres, actions bornées. Ouverture Chrome observée ; musique et pause confirmées par l’utilisateur ; résultats de calcul affichés dans les versions précédentes. | Clic sur profil Chrome initialement en échec ; correctif de sélection des profils par nom livré mais non validé physiquement. Contrôle complet de tous logiciels, écriture et clics arbitraires non établis. |
| Vision de l’écran | Capture de fenêtre + lecture UI Automation + modèle Qwen2.5-VL 3B ; description réelle de l’Explorateur confirmée dans une version antérieure. | Boucle universelle observation → action → vérification non achevée. |
| Web | Outils de recherche, lecture bornée de pages publiques HTTPS, restitution d’extraits et synthèse séparée du planificateur. | La recherche a déjà ouvert Google sans synthèse correcte. La nouvelle lecture/synthèse reste à valider de bout en bout ; pas de navigateur autonome universel. |
| Mémoire | Souvenirs locaux persistants, contexte récent, panneau de consultation/modification/suppression. | Apprentissage proactif des habitudes et suivi long terme avancé restent des ambitions. |
| Caméra et gestes | Module MediaPipe/OpenCV sur demande, traitement local, détection présence/orientation de tête ; gestes paume = arrêt/annulation, pouce haut/bas = volume. Dépendances proposées via installateur. | Pas de validation caméra/gestes sur matériel documentée. Pas d’identification faciale nominative, pas d’enregistrement des images ni de manipulation gestuelle complète de l’hologramme. |
| Sécurité | Contrôle PC désactivé par défaut, actions bornées, confirmations sensibles, refus d’ambiguïtés, caméra sur demande, mémoire locale, web public borné, sauvegarde installateur. | Tests de sécurité et d’intégration supplémentaires nécessaires ; aucune certification. |

## 3. Architecture à visualiser

Microphone → détection acoustique / reconnaissance vocale Faster-Whisper → Qwen2.5 7B via Ollama → validation des paramètres et autorisations → outils Windows / Web / Vision / Mémoire → résultat observé → synthèse vocale Piper et interface Electron/Three.js. Le module caméra (MediaPipe + OpenCV) fonctionne séparément sur CPU et envoie des événements de gestes, présence et orientation. Les images du bureau sont traitées à la demande ; un modèle visuel distinct a été utilisé. L’activation par double clap est un détecteur acoustique distinct du LLM. Ce diagramme décrit une architecture prototypée, pas une garantie de fonctionnement complet.

**Contraintes de conception :** Windows, Intel Core 7 240H, RTX 4050 Laptop 6 Go VRAM, 32 Go RAM. Objectif local-first, traitement hors ligne lorsque possible, aucun achat matériel ni abonnement API supplémentaire pour cette expérimentation. Les recherches web nécessitent Internet et transmettent les requêtes aux services/sites concernés. Ne pas dire « 100 % hors ligne » ou « confidentialité garantie » : mémoire locale non chiffrée, accès web externe, limites de sécurité.

**Stack :** Python, Electron, JavaScript, Three.js, Ollama, Qwen2.5 7B, Qwen2.5-VL 3B, faster-whisper, Piper, sounddevice, Windows UI Automation/PowerShell, OpenCV, MediaPipe, GitHub privé. Modules séparés pour autorisations, outils, mémoire, perception et exécution. Le dépôt et le code source complet ne sont pas inclus dans ce kit.

## 4. Le challenge technique : le bon enseignement

Le projet a progressé d’une interface vocale vers un assistant à outils. La difficulté majeure n’était pas seulement la puissance du LLM mais son intégration : un modèle pouvait comprendre « mais de la musique » dans un test isolé et échouer dans l’application. Les benchmarks ont conduit à conserver provisoirement Qwen2.5 7B et à simplifier la couche d’orchestration, avec des actions déterministes pour certains ordres clairs, une mémoire de contexte et une validation indépendante des autorisations. L’utilisateur a ensuite confirmé lecture musicale et pause à la voix. Le projet illustre aussi la différence entre des tests logiciels simulés et les tests physiques : la V15 a démarré, mais le réveil acoustique initial n’a pas fonctionné comme attendu. Le démarrage révisé a été livré sans validation physique documentée. Mettre l’accent sur démarche d’itération, apprentissage et validation réelle, pas sur un nombre de versions.

**Données internes facultatives, uniquement avec contexte :** le mini-benchmark natif de 14 scénarios simulés donnait 12/14 automatiques pour Qwen2.5 puis 13/14 après correction manuelle d’un faux négatif sur l’erreur Word ; Ministral 10/14. Latence moyenne à chaud 1,33 s vs 0,77 s dans ce test, non équivalente à une latence vocale complète. Les scores ne sont pas des mesures de production. L’archive révisée annonce 168 tests automatisés réussis en environnement de développement ; 163 tests précédents ont aussi été observés sur le PC pendant l’installation. Ce ne sont ni 168 usages réels ni une validation globale. Recommandation : ne pas transformer ces chiffres en KPI marketing, préférer expliquer la méthode.

## 5. Structure éditoriale recommandée

1. **Hero : ORION / Local intelligence, personal by design.** Noyau circulaire, typographie premium, bref résumé et statut « Personal prototype · AI-assisted development ». Utiliser un vrai visuel de l’interface, éventuellement accompagné du concept art explicitement légendé.
2. **The vision / La vision** : passer du chatbot à un assistant capable d’écouter, de comprendre et d’agir, avec contrôle et confidentialité.
3. **Inside ORION / Dans ORION** : diagramme animé simple (voix, cerveau, sécurité, outils, retour), accessible sans animation.
4. **From voice to action / De la voix à l’action** : exemples réels (musique, pause, calculatrice, ouverture d’application) avec capture de conversation ; ne pas inventer d’enregistrements ni de démonstration vidéo.
5. **Perception & interaction** : vision de fenêtre, double clap et gestes, avec statut « expérimental / à valider » sur les fonctions non confirmées. Une animation illustrative de deux claps → salut → noyau lumineux est permise si étiquetée simulation de design et n’accède à aucun micro/caméra du visiteur.
6. **Design identity / Identité visuelle** : planche concept et vraie capture côte à côte, distinguer concept du produit. Noir profond, bleu électrique, grenat/rubis, or chaud, glow mesuré ; pas de décor gratuit qui masque l’interface.
7. **Engineering decisions / Arbitrages** : local-first, contraintes GPU, comparaison de modèles, retour d’expérience sur fiabilité, itérations, protection des actions. Mettre en avant la pensée produit.
8. **My role & next steps / Mon rôle et la suite** : rôle d’Alexandre, transparence sur assistance IA, feuille de route (réveil robuste, interactions visuelles, autonomie contrôlée, finition). Statut prototype privé ; aucun faux bouton Download, Live Demo, GitHub public.

## 6. Textes prêts à publier

### Français — titre et introduction
**ORION — L’intelligence locale, pensée pour moi.**
Un prototype d’assistant personnel Windows qui explore les interactions vocales, l’intelligence artificielle locale et l’automatisation du quotidien. Inspiré des interfaces futuristes de la science-fiction, ORION réunit un noyau visuel personnalisé, une conversation vocale et des outils informatiques dans une expérience pensée autour de l’utilisateur. Développé avec l’assistance de l’IA, ce projet expérimental privilégie le contrôle des actions et la maîtrise des données plutôt qu’une dépendance systématique au cloud.

### English — title and introduction
**ORION — Local intelligence, personal by design.**
A personal Windows assistant prototype exploring voice interaction, local AI and everyday computer automation. Inspired by science-fiction interfaces, ORION brings a distinctive visual core, voice conversation and desktop tools into a user-centred experience. Built with AI-assisted development, this experimental project prioritises user control and local processing rather than relying on cloud services for every interaction.

### Français — mon rôle et apprentissage
J’ai défini la vision produit, l’identité visuelle, les interactions et les contraintes techniques, puis piloté les choix d’architecture, les benchmarks et les essais sur mon ordinateur. Ce projet m’a appris à transformer une ambition créative en spécifications concrètes, à arbitrer entre performance et fiabilité, et à distinguer les fonctionnalités implémentées des fonctionnalités réellement validées. Le code a été développé avec assistance IA.

### English — my role and learnings
I defined the product vision, visual identity, interaction model and technical constraints, then led architecture decisions, benchmarks and hands-on testing on my own computer. ORION taught me how to translate a creative ambition into concrete requirements, balance performance against reliability, and distinguish implemented features from capabilities proven in real use. The code was developed with AI assistance.

### Français — transparence
Prototype personnel en développement. Les visuels conceptuels et les animations du portfolio illustrent une direction de design ; ils ne représentent pas une démonstration en direct. Certaines fonctionnalités, notamment le réveil acoustique révisé et les gestes, restent à valider sur matériel.

### English — transparency
Personal prototype in development. Concept artwork and portfolio animations illustrate the intended design direction; they are not live demonstrations. Some capabilities, including the revised acoustic wake-up and gesture controls, still require hardware validation.

## 7. Visuels fournis — instructions d’intégration

Tous les fichiers sont dans `visuels/`. Les trois premières images sont de vraies captures recadrées afin d’écarter le bureau, les comptes et les échanges privés. Les deux suivantes sont des concepts existants, pas des captures du logiciel.

| Fichier | Type et usage | Légende FR / EN |
|---|---|---|
| `01_prototype_veille.png` | Vraie capture du noyau compact ; idéale pour carte projet, mockup desktop ou hero secondaire. | Prototype Windows en veille (interface existante) / Windows prototype in standby (existing interface). |
| `02_prototype_ecoute.png` | Vraie capture du panneau d’écoute, texte et contrôle PC. | Interface d’écoute et de contrôle / Listening and control interface. |
| `03_conversation_reelle.png` | Vraie capture d’un échange vocal antérieur, recadrée. | Conversation réelle dans un prototype antérieur / Real conversation in an earlier prototype. |
| `04_concept_direction_artistique.png` | Concept art IA plein écran, direction artistique cinématographique. | Concept visuel, non contractuel / Visual concept, not a live product screenshot. |
| `05_concept_planche_design.png` | Planche d’exploration visuelle IA. | Exploration de l’identité et des états visuels / Exploration of visual identity and interface states. |

Le logo FC Barcelona appartient à son titulaire. Il fait partie du prototype personnel inspiré du club ; aucune affiliation, licence, collaboration ou approbation n’est affirmée. Pour un portfolio public, privilégier une identité ORION indépendante dans les nouveaux éléments graphiques et vérifier les droits d’usage avant publication des visuels existants. Ne pas transformer les captures historiques pour les faire passer pour le logiciel final. Ne pas reproduire de marque Iron Man/Marvel dans les nouveaux éléments. Ajouter des textes alternatifs FR/EN et des légendes visibles.

## 8. Consignes d’exécution Wix

- Intégrer dans la navigation et la page projets existantes sans casser GlobalCareer ; respecter la structure, les styles et le sélecteur de langue FR/EN en place. Ne pas déduire une URL existante : vérifier la structure du site avant modification.
- Rendu desktop et mobile, animations légères (CSS/SVG si approprié), mode reduced-motion, images optimisées, lisibilité et contrastes. Les visuels d’interface doivent rester lisibles : éviter de les enfermer dans un petit mockup téléphone qui ferait croire à une application mobile.
- L’animation du noyau peut être interactive uniquement à titre illustratif (clic ou défilement), sans prétendre connecter l’assistant réel. Aucun accès micro/caméra, aucune collecte de données, aucune connexion à Ollama depuis le portfolio.
- Ne pas exposer chemins Windows, nom d’utilisateur système, dépôt privé, jetons, profils Chrome, logs, fichiers personnels ni code source. Ne pas modifier l’application ORION ou le dépôt.
- Ne pas inventer chiffres, utilisateurs, revenus, déploiement, fonctionnalités ou récompenses. Ne pas revendiquer une démonstration publique réussie. Publier uniquement dans le cadre des autorisations accordées par Alexandre ; vérifier le rendu avant de déclarer la page finalisée.

**Résultat attendu :** page de portfolio professionnelle et immersive, qui valorise la vision, le product management, la conception d’interactions, la direction artistique et l’expérimentation technique d’Alexandre, sans confondre prototype réel, expérimentation et vision future.
