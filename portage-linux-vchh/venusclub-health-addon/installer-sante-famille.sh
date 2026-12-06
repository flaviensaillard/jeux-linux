#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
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
if [[ ! -s "$PLUGIN" ]]; then
  echo "DLL Santé & Familles absente : $PLUGIN" >&2
  exit 2
fi

if [[ ! -x "$DEST/run_bepinex.sh" ]]; then
  TMP="$(mktemp -d)"
  trap 'rm -rf "$TMP"' EXIT
  curl -fL -o "$TMP/bepinex.zip" \
    "https://github.com/BepInEx/BepInEx/releases/download/v5.4.23.6/BepInEx_linux_x64_5.4.23.6.zip"
  unzip -o -q "$TMP/bepinex.zip" -d "$DEST"
fi

mkdir -p "$DEST/BepInEx/plugins/VenusClubHealth"
install -m 0644 "$PLUGIN" "$DEST/BepInEx/plugins/VenusClubHealth/VenusClubHealth.dll"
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
echo "Lancement intégré : cd \"$DEST\" && ./Lancer_VenusClub_Linux.sh"
echo "Lancement vanilla : cd \"$DEST\" && ./Lancer_VenusClub_Linux_Vanilla.sh"
