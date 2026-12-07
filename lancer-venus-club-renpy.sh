#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GAME_DIR="$ROOT_DIR/venus_club_renpy"

# Relie les ressources et fiches déjà présentes dans le dépôt, sans les dupliquer.
mkdir -p "$GAME_DIR/game/images"
ln -sfn "$ROOT_DIR/public/assets/club" "$GAME_DIR/game/images/club"
ln -sfn "$ROOT_DIR/public/assets/academy" "$GAME_DIR/game/images/academy"
ln -sfn "$ROOT_DIR/girlpacks" "$GAME_DIR/girlpacks"

# Réutilise le runtime Ren'Py déjà installé par CorruptedSchool, sinon le SDK local.
RENPY_ENGINE_DIR=""
for candidate in \
  "${RENPY_HOME:-}" \
  "$HOME/Games/CorruptedSchool" \
  "$HOME/Téléchargements/CorruptedSchool" \
  "$HOME/Downloads/CorruptedSchool" \
  "$HOME/renpy" \
  "$HOME"/renpy-8* \
  "/opt/renpy" \
  "/tmp/games/CorruptedSchool"; do
  if [[ -n "$candidate" && -d "$candidate/renpy" && -d "$candidate/lib" ]]; then
    RENPY_ENGINE_DIR="$candidate"
    break
  fi
done

if [[ -n "$RENPY_ENGINE_DIR" ]]; then
  PY_BIN="$RENPY_ENGINE_DIR/lib/py3-linux-x86_64/python"
  if [[ -x "$PY_BIN" ]]; then
    ln -sfn "$RENPY_ENGINE_DIR/renpy" "$GAME_DIR/renpy"
    ln -sfn "$RENPY_ENGINE_DIR/lib" "$GAME_DIR/lib"
    export RENPY_ENGINE_DIR
    exec "$PY_BIN" "$GAME_DIR/run_venus_club.py" "$GAME_DIR" "$@"
  fi
fi

if command -v renpy >/dev/null 2>&1; then
  exec renpy "$GAME_DIR" "$@"
fi

echo "Ren'Py 8 n'a pas été trouvé."
echo "Lancez avec le chemin de votre installation :"
echo "  RENPY_HOME=\"$HOME/Games/CorruptedSchool\" ./lancer-venus-club-renpy.sh"
exit 1
