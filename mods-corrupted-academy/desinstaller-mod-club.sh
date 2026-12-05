#!/usr/bin/env bash
set -euo pipefail

CA_DIR="${1:-$HOME/Téléchargements/CorruptedAcademy-0.6012c-pc}"
TARGET_MOD="$CA_DIR/game/_mods/venus_club"

if [[ -d "$TARGET_MOD" ]]; then
  rm -rf "$TARGET_MOD"
  echo "[OK] Mod Venus's Club désinstallé proprement de : $CA_DIR"
else
  echo "[INFO] Mod non présent dans : $TARGET_MOD"
fi
