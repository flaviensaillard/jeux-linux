# Feuille de route & Cahier des charges — Corrupted Academy × Venus's Club

Ce document consigne l'ensemble des évolutions validées pour le projet unifié **Corrupted Academy × Venus's Club Happy Hour**. Il regroupe les propositions de conception initiales, toutes les fonctionnalités demandées pour l'extension du jeu, ainsi que les pistes d'architecture et d'amélioration pour chaque module.

> **Règle permanente du dépôt** : les fichiers vidéo (`.mp4`, `.webm`, `.ogv`, `.mkv`, `.avi`, `.mov`, `.m4v`, `.rvideo`) restent **strictement exclus** de Git et des archives de transfert ; seuls les dossiers, configurations JSON, fiches, images légères (`.webp`/`.png`) et listes `*_fichiers.txt` sont conservés dans le dépôt.

---

## Vue d'ensemble des Chantiers

1. [Narratif, Événements & Dialogues IA (Alpaca / Ollama sur Linux Mint)](#1-narratif-événements--dialogues-ia-alpaca--ollama-sur-linux-mint)
2. [Santé, Contraception, Grossesse, MST & Congés](#2-santé-contraception-grossesse-mst--congés)
3. [Dynamique Sociale : Conflits entre Filles & Plaintes / Risques Juridiques](#3-dynamique-sociale--conflits-entre-filles--plaintes--risques-juridiques)
4. [Synergies Académie ↔ Club & Gameplay Avancé](#4-synergies-académie--club--gameplay-avancé)
5. [Fiches de Filles Éditables sur Disque & Outil Externe de Fusion GirlPacks](#5-fiches-de-filles-éditables-sur-disque--outil-externe-de-fusion-girlpacks)
6. [Console de Triche Centralisée, Audio, Médias Locaux & Cloud](#6-console-de-triche-centralisée-audio-médias-locaux--cloud)

---

## 1. Narratif, Événements & Dialogues IA (Alpaca / Ollama sur Linux Mint)

### Propositions retenues
- **Scènes dialoguées à choix multiples** aux moments clés (rencontre dans la rue, examen spécial, diplôme, première soirée au Club) influençant `affection`, `fear`, `obedience` et `corruption`.
- **Événements aléatoires de fin de phase/jour** (inspection PTA si `ptaSuspicion > 60`, rumeurs entre élèves, descentes de police, soirées à thème VIP).
- **Arcs narratifs personnels** suivant le cycle `street → academy → alumni → club`.
- **Génération dynamique de dialogues par IA locale (Alpaca sur Linux Mint)** :
  - Connexion via un proxy backend Vite (`/api/ai-dialogue`) vers le serveur local d'**Alpaca / Ollama** (`http://127.0.0.1:11434` par défaut, configurable dans les paramètres) afin d'éviter tout blocage CORS dans le navigateur.
  - Injection automatique du contexte réel du jeu dans le prompt système : identité et traits physiques de la fille, stade (`street`, `academy`, `club`, `mother`), humeur/énergie, état de santé (grossesse, fatigue, conflits actifs), historique récent et choix de tonalité (autoritaire, complice, séducteur, professionnel).
  - **Mode hybride fiable** : si Alpaca n'est pas lancé ou répond trop lentement, bascule transparente sur un moteur de dialogues scénarisés hors-ligne (fallback instantané) + bouton *Régénérer* et cache par scène pour éviter les répétitions.
  - **Sécurité & confidentialité** : 100 % local sur la machine Linux Mint de l'utilisateur, aucune fuite de données externes.

---

## 2. Santé, Contraception, Grossesse, MST & Congés

### 2.1 Gestion de la Contraception
- **Options par fille** (modifiables dans le Bureau / Infirmerie ou le Planning) :
  - *Aucune* (risque maximal de grossesse, aucune dépense, bonus de satisfaction pour certains clients/actes à risque).
  - *Préservatifs* (lié au stock de consommables du Club déjà présent dans le gameplay de cabine : réduit fortement les risques de grossesse et de MST, coût par acte).
  - *Pilule quotidienne* (coût journalier fixe, bloque quasi totalement la grossesse, ne protège pas contre les MST).
  - *Implant / Stérilet* (coût initial élevé, protection longue durée sans oubli possible).
- **Oublis & ruptures** : si l'humeur/énergie est trop basse ou si le stock de préservatifs tombe à zéro en plein service, bascule automatique sur un acte non protégé avec alerte en jeu.

### 2.2 Grossesse & Maternité
- **Conception** : calculée selon la contraception active, les actes pratiqués (`doCreampie`, etc.) et la fertilité.
- **Détection** : retard / test de grossesse disponible à l'infirmerie ou en pharmacie (évite de le savoir instantanément au jour 0, ajoute du réalisme et du suspense).
- **Évolution par trimestres / jours** :
  - *Phase précoce* : baisse modérée d'endurance, nausées aléatoires.
  - *Phase avancée* : certains actes acrobatiques ou intensifs sont bloqués/déconseillés ; hausse ou baisse d'attrait selon les préférences de certains clients VIP.
  - *Prévention légale / PTA* : à l'Académie, une grossesse visible fait exploser `ptaSuspicion` si aucun justificatif/congé ou couverture n'est activé !
- **Options de gestion** : congé maternité rémunéré/non rémunéré, transfert temporaire vers des rôles de *Back Office* (secrétaire, comptabilité, publicité, hôtesse), ou accompagnement médical.

### 2.3 Gestion des MST & Tests de Dépistage
- **Catalogue d'infections réalistes en jeu** (bénignes/curables rapidement vs nécessitant arrêt temporaire et traitement) :
  - Transmission possible via clients à risque (non filtrés par la sécurité) ou rapports non protégés, puis propagation possible entre partenaires si non traitées.
- **Tests de dépistage** :
  - *Test individuel* à la demande (coût fixe, résultat après 1 phase ou instantané en clinique privée).
  - *Campagne de dépistage régulière du Club / de l'Académie* (automatisée chaque semaine via une politique/amélioration médicale, réduit les plaintes clients et rassure la clientèle VIP).
- **Traitements & Quarantaine** : mise en arrêt automatique ou manuelle pendant 2 à 5 jours + frais médicaux ; continuer à faire travailler une fille malade augmente drastiquement les **plaintes clients**, la perte de réputation et les **risques de poursuites**.

### 2.4 Gestion des Congés & Absences
- **Types de congés** :
  - *Repos planifié / Vacances* (récupération rapide d'énergie, baisse des conflits et du stress, hausse de l'affection).
  - *Congé maladie / Quarantaine MST* (obligatoire ou recommandé jusqu'à guérison).
  - *Congé maternité* (avant et après terme).
  - *Suspension disciplinaire / Mise à pied* (suite à un conflit grave ou à une plainte).
- **Impact Planning** : indisponibilité visuelle claire dans `PlanningBackOfficeView`, possibilité de nommer une **remplaçante automatique** pour les postes critiques du Back Office.

---

## 3. Dynamique Sociale : Conflits entre Filles & Plaintes / Risques Juridiques

### 3.1 Conflits entre Filles
- **Système d'affinités et de rivalités** (`relationships: Record<girlId, number>` de `-100` à `+100`) :
  - *Déclencheurs* : jalousie sur les pourboires ou l'attention du joueur, choc de traits de personnalité, compétition sur un même client VIP, travail en binôme raté, ou transmission d'une MST entre filles partageant un client/scène.
  - *Effets en jeu* :
    - Baisse de moral et de qualité de prestation en cabine ; refus de participer à des scènes `GROUP` (`Threesome` / `Orgy`) avec sa rivale.
    - Bagarres ou sabotages en loge (perte d'énergie, dégâts matériels).
  - *Résolution* : médiation dans le bureau, attribution de congés décalés, séparation des créneaux de planning, ou au contraire transformation d'une rivalité en duo complice après réconciliation.

### 3.2 Plaintes des Clients & Risques de Poursuites
- **Motifs de plaintes** :
  - Attente trop longue en cabine (`patience` expirée) ou mauvais matching de traits/actes.
  - Fille fatiguée, malade (MST non dépistée), ou en conflit ouvert pendant la prestation.
  - Manque de sécurité / violation d'un consentement client ou escroquerie.
- **Jauge de Risque Juridique / Dossiers en cours (`legalRisk` & `lawsuits[]`)** :
  - Une plainte mineure peut être calmée immédiatement par l'hôtesse/secrétaire, un remboursement ou un geste commercial.
  - Des plaintes répétées ou graves (ex. : contamination MST, mineure/scandale académique, agression non maîtrisée) déclenchent une **mise en demeure / poursuite judiciaire** avec compte à rebours en jours.
- **Modes de résolution** :
  - *Accord à l'amiable* (coût financier important).
  - *Défense par Avocat / Influence* (utilise `influence`, réduit l'amende).
  - *Pression via Crime Service / Power Broker* (utilise `connection`, risque de scandale ou de représailles si échec).
  - *Risque maximal* : fermeture administrative temporaire d'un nombre de cabines, amende lourde, ou explosion de `ptaSuspicion`.

---

## 4. Synergies Académie ↔ Club & Gameplay Avancé

- **Double Vie (Élèves en stage nocturne)** : autoriser une élève avec bonne `obedience` + `corruption` à travailler ponctuellement la nuit au Club avant le diplôme (gros gains rapides, forte montée de `ptaSuspicion`).
- **Clients VIP liés à l'Académie** dans `BoothGameView` (membres du conseil, sponsors, relations des mères) : les satisfaire réduit `ptaSuspicion` ou débloque des règles spéciales.
- **Duos & Showcases en Cabine** : assigner mère + fille diplômée ou deux anciennes camarades ensemble pour des actes `GROUP` à fort bonus.
- **Améliorations UX** :
  - Raccourcis clavier (`1-6`, `Espace`) et **bilan détaillé de fin de service** dans `BoothGameView`.
  - Réactions uniques par trait et personnalité lors des examens (`ExamRoomView`).
  - Préréglages automatiques dans `PlanningBackOfficeView`.
  - Objectifs hebdomadaires renouvelables & mode **New Game+**.

---

## 5. Fiches de Filles Éditables sur Disque & Outil Externe de Fusion GirlPacks

### 5.1 Fiches de Filles Éditables dans les Dossiers & Synchronisées avec le Jeu
- **Dossier dédié** dans le projet / espace local Linux Mint (ex. `girlpacks/<girl_id>/fiche.json` + sous-dossiers `portraits/`, `videos/`).
- **Champs éditables directement dans les fichiers** (et modifiables en jeu via le Studio) :
  - Identité & physique : `firstName`, `lastName`, `age`, `height` (cm), `bustType`, `eyeColor`, `hairColor`, `bodyType`, `skinComplexion`, `traits[]`, `bio`.
  - Stats initiales Académie & Club, consentements, préférences de contraception, liens familiaux (ex. mère/fille), et chemins vers portraits/vidéos.
- **Prise en compte automatique par le jeu** :
  - Middleware Vite côté serveur local (`/api/girlpacks`) qui lit les dossiers présents sur disque au démarrage et propose un bouton **"Recharger les fiches depuis le disque"** en jeu (sans redémarrer le serveur).
  - Quand on modifie une fiche (`age`, `eyeColor`, `height`, etc.) dans le dossier ou dans l'éditeur en jeu, les changements sont répercutés sur le personnage actif et sauvegardables sur disque.
  - Validation automatique avec valeurs par défaut sûres pour éviter de corrompre une partie en cours si une fiche est éditée à la main.

### 5.2 Outil Externe de Fusion de Dossiers (`Corrupted Academy` + `Venus's Club`)
- **Objectif** : script/CLI autonome (Python ou Node.js, exécutable directement sur Linux Mint) capable d'inspecter des dossiers téléchargés séparément depuis le web pour **Corrupted Academy** et **Venus's Club** et de détecter automatiquement les **actrices communes** (comme *Elsa Jean*, *Alice*, etc.).
- **Fonctionnalités prévues de l'outil** :
  1. **Scan & Appariement intelligent** : normalise les noms (`elsa_jean`, `Elsa Jean`, `ElsaJean`), compare les métadonnées (`girl_config.json`, `Description.json`, `Bio.txt`) et liste les correspondances exactes et probables.
  2. **Fusion non destructive en un dossier unifié** :
     - Regroupe les métadonnées Académie + Club dans un `fiche.json` unifié (`corrupted-club-unified-v2`).
     - Classe proprement les médias dans `portraits/academy/`, `portraits/club/` et `videos/` (en conservant les vidéos **uniquement en local sur le disque Mint** et en générant un `fichiers_locaux.txt` si besoin d'archivage sans vidéos).
     - Résout les conflits de champs (priorité configurable, fusion des `traits[]`, calcul de la passerelle de stats via les mêmes formules que `statBridge.ts`).
  3. **Mode interactif / aperçu (`--dry-run`)** avant écriture + génération directe dans le dossier `girlpacks/` lu par le jeu.

---

## 6. Console de Triche Centralisée, Audio, Médias Locaux & Cloud

- **Panneau de Triche Centralisé (`CheatMenu`)** :
  - Accessible depuis un bouton discret (ou raccourci clavier dédié, activable/désactivable dans les Paramètres) afin de regrouper toutes les options de test et de confort :
    - Ressources : `+1000$ / +10 000$`, `+Réputation`, `+Prestige`, `+Influence`, `+Connexions`, `+PA (Nicole)`, `Réduire Suspicion PTA à 0`.
    - Filles : maxer les stats Académie ou Club d'une fille, débloquer tous les consentements, rendre éligible au diplôme immédiatement, restaurer toute l'énergie, guérir les MST, annuler les conflits ou déclencher/annuler une grossesse (pour tester tous les scénarios).
    - Monde & Temps : passer à la phase/au jour suivant sans coût, débloquer toutes les Règles / Politiques / Améliorations / Costumes, annuler les plaintes/poursuites.
- **Médias Locaux & Audio** :
  - Association automatique des vidéos locales par nom de fille, ouverture et acte via `/api/local-video`.
  - Bruitages discrets (Web Audio API) avec contrôle du volume et bouton Mute.
- **Sauvegarde Cloud & Partage (Supabase)** :
  - Sauvegarde cloud multi-machines en complément du `localStorage` et de l'export `.json`, plus bibliothèque de fiches GirlPacks (hors médias vidéo).

---

## Plan d'Attaque Recommandé (Par Phases)

- **Phase 1 — Fondations Données, Fiches Disque & Triche** :
  - Étendre `src/types/game.ts` (santé, contraception, grossesse, MST, congés, relations/conflits, plaintes/poursuites, config Alpaca).
  - Ajouter le chargeur/sauvegarde de fiches sur disque (`/api/girlpacks`) + l'édition live des fiches existantes.
  - Regrouper toutes les actions de triche dans un panneau dédié propre et activable.
- **Phase 2 — Outil Externe de Fusion GirlPacks (`tools/merge-girlpacks`)** :
  - Créer l'outil CLI exécutable sur Linux Mint pour fusionner automatiquement les dossiers *Corrupted Academy* et *Venus's Club* d'une même actrice vers le format unifié du jeu.
- **Phase 3 — Santé, Contraception, Grossesse, MST & Congés** :
  - Intégrer la boucle médicale complète (infirmerie, dépistage, contraception, suivi grossesse, congés et remplacement Back Office).
- **Phase 4 — Conflits entre Filles & Plaintes / Risques Juridiques** :
  - Ajouter le graphe d'affinités, événements de conflits en loge/cabine, plaintes clients et gestion des poursuites judiciaires.
- **Phase 5 — Moteur IA Alpaca (Linux Mint) & Scènes Narratives** :
  - Brancher `/api/ai-dialogue` sur Alpaca/Ollama local avec prompts contextuels et fallback hors-ligne, puis enrichir les scènes clés.
- **Phase 6 — Synergies Avancées, Audio & Finitions UX** :
  - Double vie des élèves, duos mère/fille en cabine, raccourcis clavier, bilan de soirée, bruitages et option sauvegarde cloud Supabase.
