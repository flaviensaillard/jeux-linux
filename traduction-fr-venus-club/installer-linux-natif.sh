#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GAME_DIR="${1:-$HOME/Téléchargements/Linux}"

if [ ! -f "$GAME_DIR/Venus's Club.x86_64" ]; then
  echo "Erreur : fichier \"Venus's Club.x86_64\" introuvable dans : $GAME_DIR"
  echo "Usage : ./installer-linux-natif.sh \"/chemin/vers/Linux\""
  exit 1
fi

echo "Dossier Linux du jeu : $GAME_DIR"
cd "$GAME_DIR"

TMP_DL="$(mktemp -d)"
trap 'rm -rf "$TMP_DL"' EXIT

echo "[1/4] Téléchargement de BepInEx Linux x64 (v5.4.23.6)..."
curl -fL -o "$TMP_DL/bepinex.zip" \
  "https://github.com/BepInEx/BepInEx/releases/download/v5.4.23.6/BepInEx_linux_x64_5.4.23.6.zip"

echo "[2/4] Téléchargement de XUnity.AutoTranslator (v5.6.4)..."
curl -fL -o "$TMP_DL/xunity.zip" \
  "https://github.com/bbepis/XUnity.AutoTranslator/releases/download/v5.6.4/XUnity.AutoTranslator-BepInEx-5.6.4.zip"

echo "[3/4] Extraction de BepInEx et XUnity (sans toucher aux fichiers du jeu)..."
unzip -o -q "$TMP_DL/bepinex.zip" -d "$GAME_DIR"
unzip -o -q "$TMP_DL/xunity.zip" -d "$GAME_DIR"

echo "[4/4] Installation de la traduction française intégrale..."
mkdir -p "$GAME_DIR/BepInEx/config" "$GAME_DIR/BepInEx/Translation/fr/Text"
cp "$SCRIPT_DIR/BepInEx/config/AutoTranslatorConfig.ini" "$GAME_DIR/BepInEx/config/AutoTranslatorConfig.ini"
cp "$SCRIPT_DIR/BepInEx/Translation/fr/Text/VenusClub_FR_Complet.txt" "$GAME_DIR/BepInEx/Translation/fr/Text/VenusClub_FR_Complet.txt"

chmod +x "$GAME_DIR/Venus's Club.x86_64" "$GAME_DIR/run_bepinex.sh"

# Création d'un lanceur simple pour éviter les soucis d'apostrophe/espace
cat > "$GAME_DIR/Lancer_VenusClub_FR.sh" <<'EOF'
#!/usr/bin/env bash
cd "$(dirname "${BASH_SOURCE[0]}")"
chmod +x "Venus's Club.x86_64" run_bepinex.sh
exec ./run_bepinex.sh "./Venus's Club.x86_64"
EOF
chmod +x "$GAME_DIR/Lancer_VenusClub_FR.sh"

echo ""
echo "Tout est installé proprement !"
echo "Pour lancer le jeu en français :"
echo "  cd \"$GAME_DIR\" && ./Lancer_VenusClub_FR.sh"
