# Guide pas-à-pas : Connecter Alpaca (IA locale) sur Linux Mint au jeu

Ce guide explique exactement comment démarrer **Alpaca** sur ton PC **Linux Mint**, télécharger un modèle de langue français/multilingue gratuit (100 % local, hors-ligne, privé), et le relier au jeu **Corrupted Academy × Venus's Club**.

---

## Comment ça fonctionne ?
- **Alpaca** est une interface graphique Linux pour **Ollama** (le moteur qui fait tourner l'IA localement sur ton processeur ou ta carte graphique).
- Quand Alpaca est ouvert et qu'Ollama tourne, il écoute automatiquement sur ton PC à l'adresse :
  `http://127.0.0.1:11434`
- Le serveur du jeu (`./lancer-jeu.sh`) se connecte directement à cette adresse pour générer les dialogues libres, la mémoire de chaque fille, les médiations à 3 et les briefings de Nicole.

---

## Étape 1 : Démarrer Alpaca sur Linux Mint
1. Ouvre le **Menu Démarrer** de Linux Mint (en bas à gauche) et cherche **Alpaca**.
2. Lance **Alpaca**.
   - Si tu l'as installé via Flatpak / Logithèque, tu peux aussi le lancer depuis un terminal avec :
     ```bash
     flatpak run com.jeffser.Alpaca
     ```
3. Au premier démarrage, Alpaca te propose de configurer son moteur (**Ollama intégré** ou **Ollama système**) :
   - Choisis **« Intégré / Managed Ollama »** (le plus simple : Alpaca gère tout tout seul tant que la fenêtre d'Alpaca reste ouverte, même minimisée !).
   - *(Alternative si tu préfères qu'Ollama tourne tout le temps en tâche de fond sans garder Alpaca ouvert : installe Ollama via `curl -fsSL https://ollama.com/install.sh | sh` dans le terminal, puis choisis « Ollama externe : http://127.0.0.1:11434 » dans Alpaca.)*

---

## Étape 2 : Télécharger un modèle adapté (dans Alpaca)
1. Dans Alpaca, clique sur l'icône **« Gérer les modèles »** (ou le menu **Models / Modèles** en haut à gauche).
2. Selon la puissance de ton PC (RAM / Carte graphique), télécharge **un seul** de ces modèles (ils parlent très bien français) :
   - **PC léger (8 Go de RAM, sans grosse carte graphique)** :
     - Cherche **`llama3.2:3b`** ou **`qwen2.5:3b`** (~2 Go à télécharger, réponses rapides).
   - **PC moyen / bon (16 Go de RAM ou carte GPU 6–8 Go VRAM) — RECOMMANDÉ** :
     - Cherche **`llama3.1:8b`** ou **`mistral:7b`** ou **`qwen2.5:7b`** (~4,7 Go, excellent niveau de jeu de rôle en français et très bonne mémoire !).
   - **PC puissant (32 Go+ RAM / GPU 12 Go+ VRAM)** :
     - Cherche **`mistral-nemo:12b`** ou **`gemma2:9b`**.
3. Clique sur **Télécharger / Pull**, attends la fin du téléchargement, puis envoie un petit `"Bonjour"` dans Alpaca juste pour vérifier que le modèle répond bien.

---

## Étape 3 : Vérifier que le serveur local d'Alpaca répond
*(Optionnel, juste pour être sûr à 100 %)*
Ouvre un terminal sur Linux Mint et tape :
```bash
curl http://127.0.0.1:11434/api/tags
```
Si tu vois s'afficher une liste JSON avec le nom de ton modèle (ex. `"name": "llama3.1:8b"`), c'est parfait !

*(Note : si tu utilises le Flatpak d'Alpaca avec Ollama intégré, vérifie dans les paramètres d'Alpaca que l'option « Exposer / Écouter sur le port 11434 » est bien activée, et laisse Alpaca ouvert en arrière-plan pendant que tu joues.)*

---

## Étape 4 : Activer la connexion dans le jeu
1. Lance le jeu normalement avec `./lancer-jeu.sh`.
2. Va dans l'onglet **Parler** (en haut) ou dans **Galerie / Saves** :
   - Coche **« Activer la connexion Alpaca »**.
   - Laisse l'URL sur `http://127.0.0.1:11434`.
   - Clique sur **« Tester Alpaca »** : le jeu détecte automatiquement tes modèles installés dans Alpaca et t'affiche un menu déroulant pour choisir celui que tu veux !
3. Sélectionne n'importe quelle fille, tape ton message librement et profite des dialogues dynamiques avec mémoire persistante !

---

## En cas de souci
- **Le bouton « Tester Alpaca » dit « Connexion impossible »** :
  1. Vérifie qu'Alpaca est bien **ouvert** (ou qu'`ollama serve` tourne).
  2. Si Alpaca utilise un autre port que `11434`, regarde dans les Préférences d'Alpaca → « Instance URL / Port » et reporte exactement la même adresse dans **Galerie / Saves** du jeu.
- **Si Alpaca est éteint** : le jeu ne plante jamais ! Il bascule automatiquement sur le **Mode Hybride Hors-ligne** et continue d'enregistrer tes conversations et promesses.
