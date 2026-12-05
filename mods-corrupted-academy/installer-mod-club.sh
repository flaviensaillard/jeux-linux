#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MOD_SRC="$SCRIPT_DIR/venus_club"
CA_DIR="${1:-$HOME/Téléchargements/CorruptedAcademy-0.6012c-pc}"
GP_DIR="${2:-}"

if [[ ! -d "$CA_DIR/game" ]]; then
  echo "ERREUR: Dossier CorruptedAcademy introuvable : $CA_DIR"
  echo "Usage: $0 [/chemin/vers/CorruptedAcademy-0.6012c-pc] [/chemin/vers/Girlpacks]"
  exit 1
fi

# Recherche automatique du dossier Girlpacks de VenusClub-Linux
if [[ -z "$GP_DIR" ]]; then
  for cand in \
    "$HOME/Téléchargements/VenusClub-Linux/Girlpacks" \
    "$HOME/Téléchargements/Girlpacks" \
    "$HOME/Downloads/VenusClub-Linux/Girlpacks"
  do
    if [[ -d "$cand" ]]; then
      GP_DIR="$cand"
      break
    fi
  done
fi

TARGET_MOD="$CA_DIR/game/_mods/venus_club"
mkdir -p "$CA_DIR/game/_mods"
rm -rf "$TARGET_MOD"
cp -a "$MOD_SRC" "$TARGET_MOD"

if [[ -n "$GP_DIR" && -d "$GP_DIR" ]]; then
  ln -sfn "$GP_DIR" "$TARGET_MOD/girlpacks"
  echo "[OK] Girlpacks liés depuis : $GP_DIR"
else
  mkdir -p "$TARGET_MOD/girlpacks"
  echo "[INFO] Aucun dossier Girlpacks externe trouvé (vous pourrez le lier plus tard)."
fi

echo "[OK] Mod Venus's Club installé dans : $TARGET_MOD"
echo "Aucun fichier original de Corrupted Academy n'a été modifié."
echo "Pour lancer le jeu :"
echo "  cd \"$CA_DIR\" && ./CorruptedAcademy.sh"
