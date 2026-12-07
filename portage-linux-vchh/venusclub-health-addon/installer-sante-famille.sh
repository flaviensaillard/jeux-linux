#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORTAGE_DIR="$(cd "$HERE/.." && pwd)"
APP_NAME="Venus's Club Happy Hour"
DEST="${1:-}"
if [[ -z "$DEST" ]]; then
  for candidate in "$HOME/Téléchargements/VenusClub-Linux" "$HOME/Downloads/VenusClub-Linux"; do
    if [[ -x "$candidate/${APP_NAME}.x86_64" ]]; then DEST="$candidate"; break; fi
  done
fi
if [[ -z "$DEST" || ! -x "$DEST/${APP_NAME}.x86_64" || ! -d "$DEST/${APP_NAME}_Data" ]]; then
  echo "Usage: $0 /chemin/vers/VenusClub-Linux" >&2
  echo "Le dossier doit déjà contenir le lanceur Unity Linux et ${APP_NAME}_Data/." >&2
  exit 2
fi
PLUGIN="$HERE/release/VenusClubHealth.dll"
PORTRAIT_PLUGIN="$HERE/release/VenusClubPlanningPortraits.dll"
if [[ ! -s "$PLUGIN" ]]; then
  echo "DLL Santé & Familles absente : $PLUGIN" >&2
  exit 2
fi
if [[ ! -s "$PORTRAIT_PLUGIN" ]]; then
  echo "DLL autonome de miniatures du planning absente : $PORTRAIT_PLUGIN" >&2
  exit 2
fi
PATH_PATCHER="$PORTAGE_DIR/patch_vchh_linux_paths.py"
GAME_ASSEMBLY="$DEST/${APP_NAME}_Data/Managed/Assembly-CSharp.dll"
GAME_ASSETS="$DEST/${APP_NAME}_Data/globalgamemanagers.assets"
if [[ ! -s "$GAME_ASSEMBLY" ]]; then
  echo "Assembly-CSharp.dll introuvable : $GAME_ASSEMBLY" >&2
  exit 2
fi
if [[ ! -s "$GAME_ASSETS" ]]; then
  echo "globalgamemanagers.assets introuvable : $GAME_ASSETS" >&2
  exit 2
fi
if [[ ! -f "$PATH_PATCHER" ]]; then
  echo "Correctif de chemins Linux absent : $PATH_PATCHER" >&2
  exit 2
fi
if [[ -x "$PORTAGE_DIR/.venv_unitypy/bin/python" ]]; then
  UNITYPY_PYTHON="$PORTAGE_DIR/.venv_unitypy/bin/python"
elif python3 -c 'import UnityPy, dnfile' >/dev/null 2>&1; then
  UNITYPY_PYTHON="$(command -v python3)"
else
  echo "UnityPy et dnfile sont requis. Lance d'abord creer-version-linux.sh ou installe-les dans le même environnement Python." >&2
  exit 2
fi
"$UNITYPY_PYTHON" "$PATH_PATCHER" "$GAME_ASSEMBLY"
"$UNITYPY_PYTHON" "$PORTAGE_DIR/patch_vchh_main_menu_order.py" "$GAME_ASSETS"

if [[ ! -x "$DEST/run_bepinex.sh" ]]; then
  TMP="$(mktemp -d)"
  trap 'rm -rf "$TMP"' EXIT
  curl -fL -o "$TMP/bepinex.zip" \
    "https://github.com/BepInEx/BepInEx/releases/download/v5.4.23.6/BepInEx_linux_x64_5.4.23.6.zip"
  unzip -o -q "$TMP/bepinex.zip" -d "$DEST"
fi

PLUGIN_ROOT="$DEST/BepInEx/plugins"
PLUGIN_DIR="$PLUGIN_ROOT/VenusClubHealth"
PLUGIN_TARGET="$PLUGIN_DIR/VenusClubHealth.dll"
PLUGIN_BACKUP_STAMP="$(date +%Y%m%d-%H%M%S)"
mkdir -p "$PLUGIN_DIR"
while IFS= read -r -d '' old_plugin; do
  if [[ "$(basename "$old_plugin")" == VenusClubHealth*.dll ]] || \
     { grep -aFq 'arena.venusclub.health' "$old_plugin" && grep -aFq 'Santé & Familles' "$old_plugin"; }; then
    if [[ "$old_plugin" != "$PLUGIN_TARGET" ]]; then
      cp -a "$old_plugin" "$old_plugin.bak.$PLUGIN_BACKUP_STAMP"
      rm -- "$old_plugin"
    fi
  fi
done < <(find "$PLUGIN_ROOT" -type f -iname '*.dll' -print0)
if [[ -f "$PLUGIN_TARGET" ]]; then
  cp -a "$PLUGIN_TARGET" "$PLUGIN_TARGET.bak.$PLUGIN_BACKUP_STAMP"
fi
install -m 0644 "$PLUGIN" "$PLUGIN_TARGET"

PORTRAIT_PLUGIN_DIR="$PLUGIN_ROOT/VenusClubPlanningPortraits"
PORTRAIT_PLUGIN_TARGET="$PORTRAIT_PLUGIN_DIR/VenusClubPlanningPortraits.dll"
mkdir -p "$PORTRAIT_PLUGIN_DIR"
while IFS= read -r -d '' old_plugin; do
  if [[ "$(basename "$old_plugin")" == VenusClubPlanningPortraits*.dll ]] || \
     grep -aFq 'arena.venusclub.planningportraits' "$old_plugin"; then
    if [[ "$old_plugin" != "$PORTRAIT_PLUGIN_TARGET" ]]; then
      cp -a "$old_plugin" "$old_plugin.bak.$PLUGIN_BACKUP_STAMP"
      rm -- "$old_plugin"
    fi
  fi
done < <(find "$PLUGIN_ROOT" -type f -iname '*.dll' -print0)
if [[ -f "$PORTRAIT_PLUGIN_TARGET" ]]; then
  cp -a "$PORTRAIT_PLUGIN_TARGET" "$PORTRAIT_PLUGIN_TARGET.bak.$PLUGIN_BACKUP_STAMP"
fi
install -m 0644 "$PORTRAIT_PLUGIN" "$PORTRAIT_PLUGIN_TARGET"
echo "Anciennes copies des deux plugins conservées en .bak; une seule DLL active de chaque module sera chargée."
chmod +x "$DEST/run_bepinex.sh" "$DEST/${APP_NAME}.x86_64"

if [[ ! -e "$DEST/Lancer_VenusClub_Linux_Vanilla.sh" ]]; then
  cat > "$DEST/Lancer_VenusClub_Linux_Vanilla.sh" <<EOF
#!/usr/bin/env bash
cd "\$(dirname "\${BASH_SOURCE[0]}")"
export LC_NUMERIC=C
exec "./${APP_NAME}.x86_64" -force-glcore -force-gfx-direct -screen-fullscreen 0 -screen-width 1280 -screen-height 720 -logFile player_launch_vanilla.log
EOF
  chmod +x "$DEST/Lancer_VenusClub_Linux_Vanilla.sh"
fi

cat > "$DEST/Lancer_VenusClub_Linux.sh" <<EOF
#!/usr/bin/env bash
cd "\$(dirname "\${BASH_SOURCE[0]}")"
export LC_NUMERIC=C
exec ./run_bepinex.sh "./${APP_NAME}.x86_64" -force-glcore -force-gfx-direct -screen-fullscreen 0 -screen-width 1280 -screen-height 720 -logFile player_launch.log
EOF
chmod +x "$DEST/Lancer_VenusClub_Linux.sh"

echo "Extension Santé & Familles installée dans : $DEST/BepInEx/plugins/VenusClubHealth"
if [[ -x "$DEST/Lancer_VenusClub_Linux_FR.sh" ]]; then
  echo "Lancement français (traduction + extension) : cd \"$DEST\" && ./Lancer_VenusClub_Linux_FR.sh"
else
  echo "Lancement intégré : cd \"$DEST\" && ./Lancer_VenusClub_Linux.sh"
fi
echo "Lancement vanilla (sans extension) : cd \"$DEST\" && ./Lancer_VenusClub_Linux_Vanilla.sh"
