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
    exec "$PY_BIN" "$RENPY_GAME/run_unified.py" "$RENPY_GAME" "$@"
  fi
fi

if command -v renpy >/dev/null 2>&1; then
  echo "▶ Lancement avec le moteur Ren'Py système..."
  exec renpy "$RENPY_GAME" "$@"
fi

echo "❌ Aucun runtime Ren'Py trouvé."
echo "Indique le chemin de ton dossier CorruptedSchool ou Ren'Py SDK :"
echo "  RENPY_HOME=/home/anonym/Téléchargements/CorruptedSchool ./lancer-renpy.sh"
exit 1
