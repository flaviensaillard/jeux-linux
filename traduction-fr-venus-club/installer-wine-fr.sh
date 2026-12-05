#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GAME_DIR="${1:-$HOME/Téléchargements/VCHH v9.5.0.1}"

if [ ! -f "$GAME_DIR/Venus's Club Happy Hour.exe" ]; then
  echo "Erreur : \"Venus's Club Happy Hour.exe\" introuvable dans : $GAME_DIR"
  echo "Usage : ./installer-wine-fr.sh \"/chemin/vers/VCHH v9.5.0.1\""
  exit 1
fi

echo "Dossier Wine détecté : $GAME_DIR"
cd "$GAME_DIR"

TMP_DL="$(mktemp -d)"
trap 'rm -rf "$TMP_DL"' EXIT

if [ ! -f "$GAME_DIR/winhttp.dll" ] || [ ! -d "$GAME_DIR/BepInEx/core" ]; then
  echo "[1/3] Téléchargement de BepInEx Windows x64 (v5.4.23.6)..."
  curl -fL -o "$TMP_DL/bepinex_win.zip" \
    "https://github.com/BepInEx/BepInEx/releases/download/v5.4.23.6/BepInEx_win_x64_5.4.23.6.zip"
  unzip -o -q "$TMP_DL/bepinex_win.zip" -d "$GAME_DIR"
else
  echo "[1/3] BepInEx déjà présent, conservé tel quel."
fi

if [ ! -d "$GAME_DIR/BepInEx/plugins/XUnity.AutoTranslator" ]; then
  echo "[2/3] Téléchargement de XUnity.AutoTranslator (v5.6.4)..."
  curl -fL -o "$TMP_DL/xunity.zip" \
    "https://github.com/bbepis/XUnity.AutoTranslator/releases/download/v5.6.4/XUnity.AutoTranslator-BepInEx-5.6.4.zip"
  unzip -o -q "$TMP_DL/xunity.zip" -d "$GAME_DIR"
else
  echo "[2/3] XUnity.AutoTranslator déjà présent, conservé tel quel."
fi

echo "[3/3] Installation de la traduction française intégrale..."
mkdir -p "$GAME_DIR/BepInEx/config" "$GAME_DIR/BepInEx/Translation/fr/Text"
if [ -f "$GAME_DIR/BepInEx/config/AutoTranslatorConfig.ini" ] && [ ! -f "$GAME_DIR/BepInEx/config/AutoTranslatorConfig.ini.bak" ]; then
  cp "$GAME_DIR/BepInEx/config/AutoTranslatorConfig.ini" "$GAME_DIR/BepInEx/config/AutoTranslatorConfig.ini.bak"
fi
cp "$SCRIPT_DIR/BepInEx/config/AutoTranslatorConfig.ini" "$GAME_DIR/BepInEx/config/AutoTranslatorConfig.ini"
cp "$SCRIPT_DIR/BepInEx/Translation/fr/Text/VenusClub_FR_Complet.txt" "$GAME_DIR/BepInEx/Translation/fr/Text/VenusClub_FR_Complet.txt"

# Lanceur Wine avec :
# - winhttp=n,b : charge BepInEx + traduction FR sous Wine
# - d3d11,d3d10core,dxgi,d3d9=b : utilise WineD3D (évite tout blocage DXVK)
# - explorer /desktop=Venus,1280x720 -screen-fullscreen 0 : contourne le bug NVIDIA RandR
cat > "$GAME_DIR/Lancer_VenusClub_Wine_FR.sh" <<'EOF'
#!/usr/bin/env bash
cd "$(dirname "${BASH_SOURCE[0]}")"
WINEDLLOVERRIDES="winhttp=n,b;d3d11,d3d10core,dxgi,d3d9=b" wine explorer /desktop=Venus,1280x720 "Venus's Club Happy Hour.exe" -screen-fullscreen 0
EOF
chmod +x "$GAME_DIR/Lancer_VenusClub_Wine_FR.sh"

echo ""
echo "Installation terminée ! Pour lancer le jeu en français avec Wine :"
echo "  cd \"$GAME_DIR\" && ./Lancer_VenusClub_Wine_FR.sh"
