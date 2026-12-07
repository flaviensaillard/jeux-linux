#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GAME="${1:-}"
APP_NAME="Venus's Club Happy Hour"
if [[ -z "$GAME" ]]; then
  for candidate in "$HOME/Téléchargements/VenusClub-Linux" "$HOME/Downloads/VenusClub-Linux"; do
    if [[ -x "$candidate/${APP_NAME}.x86_64" && -d "$candidate/${APP_NAME}_Data" ]]; then
      GAME="$candidate"
      break
    fi
  done
fi
if [[ -z "$GAME" || ! -x "$GAME/${APP_NAME}.x86_64" || ! -d "$GAME/${APP_NAME}_Data" ]]; then
  echo "Usage: $0 /chemin/vers/VenusClub-Linux" >&2
  echo "Le dossier doit contenir ${APP_NAME}.x86_64 et ${APP_NAME}_Data/." >&2
  exit 2
fi
PLUGIN="$HERE/release/VenusClubPlanningPortraits.dll"
if [[ ! -s "$PLUGIN" ]]; then
  echo "DLL autonome des miniatures absente : $PLUGIN" >&2
  exit 2
fi
PLUGIN_ROOT="$GAME/BepInEx/plugins"
TARGET_DIR="$PLUGIN_ROOT/VenusClubPlanningPortraits"
TARGET="$TARGET_DIR/VenusClubPlanningPortraits.dll"
STAMP="$(date +%Y%m%d-%H%M%S)"
mkdir -p "$TARGET_DIR"
while IFS= read -r -d '' old_plugin; do
  if [[ "$(basename "$old_plugin")" == VenusClubPlanningPortraits*.dll ]] || \
     grep -aFq 'arena.venusclub.planningportraits' "$old_plugin"; then
    if [[ "$old_plugin" != "$TARGET" ]]; then
      cp -a "$old_plugin" "$old_plugin.bak.$STAMP"
      rm -- "$old_plugin"
    fi
  fi
done < <(find "$PLUGIN_ROOT" -type f -iname '*.dll' -print0 2>/dev/null || true)
if [[ -f "$TARGET" ]]; then
  cp -a "$TARGET" "$TARGET.bak.$STAMP"
fi
install -m 0644 "$PLUGIN" "$TARGET"
echo "Correcteur autonome du planning installé : $TARGET"
echo "La DLL Santé & Familles n'a pas été modifiée. Sauvegardes éventuelles : .bak.$STAMP"
echo "Ferme puis relance le jeu avec le lanceur BepInEx habituel."
