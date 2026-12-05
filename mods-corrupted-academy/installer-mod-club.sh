#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MOD_SRC="$SCRIPT_DIR/venus_club"
CA_DIR="${1:-$HOME/Téléchargements/CorruptedAcademy-0.6012c-pc}"
GP_DIR="${2:-}"
VCHH_DATA="${3:-}"

if [[ ! -d "$CA_DIR/game" ]]; then
  echo "ERREUR: Dossier CorruptedAcademy introuvable : $CA_DIR"
  echo "Usage: $0 [/chemin/vers/CorruptedAcademy-0.6012c-pc] [/chemin/vers/Girlpacks] [/chemin/vers/Venus's Club Happy Hour_Data]"
  exit 1
fi

# 1. Recherche automatique du dossier Girlpacks de VenusClub-Linux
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

# 2. Recherche automatique du dossier Unity Data de Venus's Club Happy Hour
if [[ -z "$VCHH_DATA" ]]; then
  for cand in \
    "$HOME/Téléchargements/VenusClub-Linux/Venus's Club Happy Hour_Data" \
    "$HOME/Téléchargements/VenusClub-Linux/Venus's Club_Data" \
    "$HOME/Downloads/VenusClub-Linux/Venus's Club Happy Hour_Data"
  do
    if [[ -d "$cand" ]]; then
      VCHH_DATA="$cand"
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
  echo "[INFO] Aucun dossier Girlpacks externe trouvé."
fi

# 3. Extraction automatique (mise en cache) des vrais visuels UI de VCHH
UI_CACHE="${VC_UI_CACHE:-$HOME/.cache/venus_club_ui_assets}"
mkdir -p "$UI_CACHE"

if [[ -n "$VCHH_DATA" && -d "$VCHH_DATA" ]]; then
  COUNT_PNG="$(find "$UI_CACHE" -maxdepth 1 -name '*.png' 2>/dev/null | wc -l || echo 0)"
  if [[ "$COUNT_PNG" -lt 100 ]]; then
    echo "[INFO] Extraction des visuels originaux de Venus's Club Happy Hour (~30s la 1ère fois)..."
    PY_BIN="python3"
    if ! python3 -c "import UnityPy" >/dev/null 2>&1; then
      VENV_DIR="$HOME/.cache/venus_club_venv"
      if [[ ! -x "$VENV_DIR/bin/python" ]]; then
        python3 -m venv "$VENV_DIR"
        "$VENV_DIR/bin/pip" install -q --upgrade pip
        "$VENV_DIR/bin/pip" install -q UnityPy Pillow
      fi
      PY_BIN="$VENV_DIR/bin/python"
    fi
    "$PY_BIN" "$SCRIPT_DIR/extract_vchh_assets.py" --unity-data "$VCHH_DATA" --out "$UI_CACHE"
  else
    echo "[OK] Cache des $COUNT_PNG textures UI déjà prêt ($UI_CACHE)."
  fi
  ln -sfn "$UI_CACHE" "$TARGET_MOD/ui_assets"
  echo "[OK] Visuels UI officiels liés dans $TARGET_MOD/ui_assets"
else
  echo "[INFO] Dossier Venus's Club Happy Hour_Data non trouvé : fallback visuel utilisé."
fi

echo "[OK] Mod Venus's Club installé dans : $TARGET_MOD"
echo "Pour lancer le jeu :"
echo "  cd \"$CA_DIR\" && ./CorruptedAcademy.sh"
