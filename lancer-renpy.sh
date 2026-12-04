#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RENPY_GAME="$ROOT_DIR/renpy_game"

# 1. Lier les images (aucune duplication)
mkdir -p "$RENPY_GAME/game/images"
ln -sfn "$ROOT_DIR/public/assets/academy" "$RENPY_GAME/game/images/academy"
ln -sfn "$ROOT_DIR/public/assets/club" "$RENPY_GAME/game/images/club"

# 2. Trouver un moteur Ren'Py 8.x déjà présent sur Linux Mint (CorruptedSchool ou SDK)
RENPY_ENGINE_DIR=""
for candidate in \
  "${RENPY_HOME:-}" \
  "$HOME/Games/CorruptedSchool" \
  "/mnt/data/home-anonym/Games/CorruptedSchool" \
  "/mnt/data/home-anonym/Téléchargements/CorruptedSchool" \
  "$HOME/Téléchargements/CorruptedSchool" \
  "$HOME/Downloads/CorruptedSchool" \
  "$HOME/renpy" \
  "$HOME/renpy-8"* \
  "/opt/renpy" \
  "/tmp/games/CorruptedSchool"; do
  if [ -n "$candidate" ] && [ -d "$candidate/renpy" ] && [ -d "$candidate/lib" ]; then
    RENPY_ENGINE_DIR="$candidate"
    break
  fi
done

if [ -n "$RENPY_ENGINE_DIR" ]; then
  echo "▶ Lancement Ren'Py natif avec le runtime : $RENPY_ENGINE_DIR"
  export RENPY_ENGINE_DIR
  PY_BIN="$RENPY_ENGINE_DIR/lib/py3-linux-x86_64/python"
  if [ -x "$PY_BIN" ]; then
    ln -sfn "$RENPY_ENGINE_DIR/renpy" "$RENPY_GAME/renpy"
    ln -sfn "$RENPY_ENGINE_DIR/lib" "$RENPY_GAME/lib"
    set +e
    "$PY_BIN" "$RENPY_GAME/run_unified.py" "$RENPY_GAME" "$@"
    rc=$?
    set -e
    if [ "$rc" -ne 0 ]; then
      echo "⚠ Erreur OpenGL/GLX détectée — bascule en mode compatible (Mesa software / safe-mode)..."
      set +e
      LIBGL_ALWAYS_SOFTWARE=1 "$PY_BIN" "$RENPY_GAME/run_unified.py" "$RENPY_GAME" "$@"
      rc2=$?
      set -e
      if [ "$rc2" -ne 0 ]; then
        "$PY_BIN" "$RENPY_GAME/run_unified.py" "$RENPY_GAME" --safe-mode "$@"
      fi
    fi
    exit 0
  fi
fi

if command -v renpy >/dev/null 2>&1; then
  echo "▶ Lancement avec le moteur Ren'Py système..."
  exec renpy "$RENPY_GAME" "$@"
fi

echo "❌ Aucun runtime Ren'Py trouvé."
echo "Indique le chemin de ton dossier CorruptedSchool ou Ren'Py SDK :"
echo "  RENPY_HOME=/home/anonym/Games/CorruptedSchool ./lancer-renpy.sh"
exit 1
