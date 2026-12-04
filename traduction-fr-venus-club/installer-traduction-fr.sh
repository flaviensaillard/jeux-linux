#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Recherche automatique du dossier de Venus's Club sur Linux Mint
CANDIDATES=(
  "${1:-}"
  "$HOME/Téléchargements/Club-liberté"
  "$HOME/Téléchargements/Club-liberte"
  "$HOME/Games/Club-liberté"
  "$HOME/Games/Club-liberte"
  "$HOME/Téléchargements/Venus's Club Happy Hour"
  "$HOME/Games/Venus's Club Happy Hour"
)

GAME_DIR=""
for dir in "${CANDIDATES[@]}"; do
  if [ -n "$dir" ] && [ -d "$dir/BepInEx" ]; then
    GAME_DIR="$dir"
    break
  fi
done

if [ -z "$GAME_DIR" ]; then
  echo "Impossible de trouver automatiquement le dossier de Venus's Club (contenant BepInEx/)."
  echo "Usage : ./installer-traduction-fr.sh \"/chemin/vers/ton/dossier/Club-liberté\""
  exit 1
fi

echo "Dossier du jeu détecté : $GAME_DIR"

# Sauvegarde préventive de l'ancienne config (sans toucher aux fichiers du jeu)
if [ -f "$GAME_DIR/BepInEx/config/AutoTranslatorConfig.ini" ] && [ ! -f "$GAME_DIR/BepInEx/config/AutoTranslatorConfig.ini.bak" ]; then
  cp "$GAME_DIR/BepInEx/config/AutoTranslatorConfig.ini" "$GAME_DIR/BepInEx/config/AutoTranslatorConfig.ini.bak"
  echo "Sauvegarde créée : BepInEx/config/AutoTranslatorConfig.ini.bak"
fi

mkdir -p "$GAME_DIR/BepInEx/config"
mkdir -p "$GAME_DIR/BepInEx/Translation/fr/Text"

cp "$SCRIPT_DIR/BepInEx/config/AutoTranslatorConfig.ini" "$GAME_DIR/BepInEx/config/AutoTranslatorConfig.ini"
cp "$SCRIPT_DIR/BepInEx/Translation/fr/Text/VenusClub_FR_Complet.txt" "$GAME_DIR/BepInEx/Translation/fr/Text/VenusClub_FR_Complet.txt"

echo ""
echo "Installation terminée avec succès (aucun fichier exécutable ou DLL du jeu n'a été modifié)."
echo "Fichiers installés :"
echo "  - $GAME_DIR/BepInEx/config/AutoTranslatorConfig.ini"
echo "  - $GAME_DIR/BepInEx/Translation/fr/Text/VenusClub_FR_Complet.txt"
echo ""
echo "Tu peux maintenant lancer Venus's Club Happy Hour normalement !"
echo "(En jeu, tu peux aussi recharger la traduction à chaud avec ALT+R.)"
