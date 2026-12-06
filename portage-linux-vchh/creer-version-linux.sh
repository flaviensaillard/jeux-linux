#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

WIN_SRC=""
OUT_DIR=""
LINUX_REF=""
SKIP_FR=0
SKIP_HEALTH=0

usage() {
  cat <<EOF
Usage: $0 [OPTIONS]
  --win-src PATH     Dossier de la build Windows (VCHH v9.5.0.1)
  --out PATH         Dossier de destination Linux (defaut: \$HOME/Téléchargements/VenusClub-Linux)
  --linux-ref PATH   Dossier d'une build Linux existante (ex: \$HOME/Téléchargements/Linux)
  --sans-fr          Ne pas installer la traduction FR (BepInEx reste utile au plugin)
  --sans-plugin      Ne pas installer le module Santé & Familles
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --win-src) WIN_SRC="$2"; shift 2 ;;
    --out) OUT_DIR="$2"; shift 2 ;;
    --linux-ref) LINUX_REF="$2"; shift 2 ;;
    --sans-fr) SKIP_FR=1; shift ;;
    --sans-plugin) SKIP_HEALTH=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *)
      if [[ -z "$WIN_SRC" ]]; then WIN_SRC="$1"; shift
      elif [[ -z "$OUT_DIR" ]]; then OUT_DIR="$1"; shift
      else echo "Argument inconnu: $1"; usage; exit 1; fi
      ;;
  esac
done

# 1) Recherche automatique de la build Windows VCHH v9.5.0.1
if [[ -z "$WIN_SRC" ]]; then
  for cand in \
    "$HOME/Téléchargements/test/VCHH v9.5.0.1" \
    "$HOME/Téléchargements/VCHH v9.5.0.1" \
    "$HOME/Downloads/VCHH v9.5.0.1" \
    "$HOME/Téléchargements/Club-liberte"
  do
    if [[ -d "$cand/Venus's Club Happy Hour_Data" ]]; then
      WIN_SRC="$cand"
      break
    fi
  done
fi

if [[ -z "$WIN_SRC" || ! -d "$WIN_SRC/Venus's Club Happy Hour_Data" ]]; then
  echo "ERREUR: Dossier Windows 'VCHH v9.5.0.1' introuvable."
  echo "Relancez avec: $0 --win-src \"/chemin/vers/VCHH v9.5.0.1\""
  exit 1
fi

OUT_DIR="${OUT_DIR:-$HOME/Téléchargements/VenusClub-Linux}"
OUT_REAL="$(readlink -f "$OUT_DIR" 2>/dev/null || echo "$OUT_DIR")"

# 2) Recherche automatique d'une build Linux existante (pour shaders TextMeshPro + unity_builtin_extra + runtime)
if [[ -z "$LINUX_REF" ]]; then
  for search_root in "$HOME/Téléchargements" "$HOME/Downloads" "$HOME/Games" "$HOME/Jeux" "$HOME/Bureau" "$HOME/Desktop"; do
    [[ -d "$search_root" ]] || continue
    while IFS= read -r res_file; do
      data_cand="$(dirname "$res_file")"
      cand_dir="$(dirname "$data_cand")"
      cand_real="$(readlink -f "$cand_dir" 2>/dev/null || echo "$cand_dir")"
      if [[ "$cand_real" != "$OUT_REAL" && "$data_cand" == *_Data ]]; then
        if find "$cand_dir" -maxdepth 1 -type f -name "*.x86_64" | grep -q . || [[ -f "$cand_dir/UnityPlayer.so" ]]; then
          LINUX_REF="$cand_dir"
          break 2
        fi
      fi
    done < <(find "$search_root" -maxdepth 4 -type f -name "resources.assets" 2>/dev/null || true)
    [[ -n "$LINUX_REF" ]] && break
  done
fi

LINUX_REF_DATA=""
if [[ -n "$LINUX_REF" ]]; then
  for d in "$LINUX_REF"/*_Data; do
    if [[ -d "$d" ]]; then
      LINUX_REF_DATA="$d"
      break
    fi
  done
fi

echo "=== Conversion VCHH v9.5.0.1 (Windows) -> Linux Natif Unity 2019.4.38f1 ==="
echo "  Source Windows : $WIN_SRC"
echo "  Destination    : $OUT_DIR"
echo "  Réf. Linux     : ${LINUX_REF:-aucune détectée (téléchargement moteur Unity officiel)}"
echo ""

# Vérifications de base
for cmd in python3 curl unzip; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "ERREUR: '$cmd' est requis. Installez-le (ex: sudo apt install python3 curl unzip)."
    exit 1
  fi
done

mkdir -p "$OUT_DIR"
APP_NAME="Venus's Club Happy Hour"
TARGET_DATA="$OUT_DIR/${APP_NAME}_Data"
WIN_DATA="$WIN_SRC/${APP_NAME}_Data"
mkdir -p "$TARGET_DATA"

# 3) Copie / hardlinks des ressources du jeu sans modifier la source Windows
echo "[1/6] Copie des fichiers du jeu (hardlinks instantanés si même disque)..."
link_or_copy_dir() {
  local src="$1" dst="$2"
  rm -rf "$dst"
  if ! cp -al "$src" "$dst" 2>/dev/null; then
    cp -a "$src" "$dst"
  fi
}

if [[ -d "$WIN_SRC/Girlpacks" ]]; then
  link_or_copy_dir "$WIN_SRC/Girlpacks" "$OUT_DIR/Girlpacks"
fi
if [[ -d "$WIN_SRC/Musics" ]]; then
  link_or_copy_dir "$WIN_SRC/Musics" "$OUT_DIR/Musics"
fi

# Copie des gros fichiers binaires (.resS, .resource) par hardlink si possible
for f in "$WIN_DATA"/*; do
  base="$(basename "$f")"
  if [[ -f "$f" ]]; then
    if [[ "$base" == *.resS || "$base" == *.resource ]]; then
      ln -f "$f" "$TARGET_DATA/$base" 2>/dev/null || cp -a "$f" "$TARGET_DATA/$base"
    else
      cp -a "$f" "$TARGET_DATA/$base"
    fi
  fi
done

# Managed/ pur C# (identique entre Windows et Linux Mono)
rm -rf "$TARGET_DATA/Managed"
cp -a "$WIN_DATA/Managed" "$TARGET_DATA/Managed"

# 4) Récupération du runtime Unity Linux 2019.4.38f1 (fdbb7325fa47)
echo "[2/6] Préparation du moteur Unity Linux 2019.4.38f1 (fdbb7325fa47)..."
NEED_UNITY_DL=1
if [[ -n "$LINUX_REF" && -f "$LINUX_REF/UnityPlayer.so" ]] && grep -a -q "2019.4.38f1" "$LINUX_REF/UnityPlayer.so" 2>/dev/null; then
  REF_EXEC="$(find "$LINUX_REF" -maxdepth 1 -type f -name '*.x86_64' | head -n1 || true)"
  REF_MONO=""
  if [[ -d "$LINUX_REF/MonoBleedingEdge" ]]; then
    REF_MONO="$LINUX_REF/MonoBleedingEdge"
  elif [[ -n "$LINUX_REF_DATA" && -d "$LINUX_REF_DATA/MonoBleedingEdge" ]]; then
    REF_MONO="$LINUX_REF_DATA/MonoBleedingEdge"
  fi
  if [[ -n "$REF_EXEC" && -n "$REF_MONO" && -d "$LINUX_REF_DATA/Resources" ]]; then
    echo "  -> Runtime Unity 2019.4.38f1 complet trouvé dans $LINUX_REF !"
    cp -a "$REF_EXEC" "$OUT_DIR/${APP_NAME}.x86_64"
    cp -a "$LINUX_REF/UnityPlayer.so" "$OUT_DIR/UnityPlayer.so"
    rm -rf "$OUT_DIR/MonoBleedingEdge" "$TARGET_DATA/MonoBleedingEdge" "$TARGET_DATA/Resources"
    cp -a "$REF_MONO" "$OUT_DIR/MonoBleedingEdge"
    cp -a "$REF_MONO" "$TARGET_DATA/MonoBleedingEdge"
    cp -a "$LINUX_REF_DATA/Resources" "$TARGET_DATA/Resources"
    NEED_UNITY_DL=0
  else
    echo "  -> $LINUX_REF est incomplet (ex: MonoBleedingEdge manquant). Téléchargement du runtime officiel Unity..."
  fi
fi

if [[ "$NEED_UNITY_DL" -eq 1 ]]; then
  TMP_UNITY="$(mktemp -d)"
  trap 'rm -rf "$TMP_UNITY"' EXIT

  # Récupère l'URL officielle via l'API Unity Releases, avec fallback direct fdbb7325fa47
  UNITY_MOD_URL="$(python3 - <<'PYEOF'
import json, urllib.request
url = ""
try:
    req = urllib.request.urlopen("https://services.api.unity.com/unity/editor/release/v1/releases?version=2019.4.38f1", timeout=15)
    data = json.load(req)
    for rel in data.get("results", []):
        for dl in rel.get("downloads", []):
            for mod in dl.get("modules", []):
                if mod.get("id") == "linux-mono" and mod.get("url"):
                    url = mod["url"]
                    break
            if url: break
        if url: break
except Exception:
    pass
print(url)
PYEOF
)"

  CANDIDATES=()
  if [[ -n "$UNITY_MOD_URL" ]]; then
    CANDIDATES+=("$UNITY_MOD_URL")
  fi
  CANDIDATES+=(
    "https://download.unity3d.com/download_unity/fdbb7325fa47/LinuxEditorTargetInstaller/UnitySetup-Linux-Mono-Support-for-Editor-2019.4.38f1.tar.xz"
    "https://download.unity3d.com/download_unity/fdbb7325fa47/TargetSupportInstaller/UnitySetup-Linux-Mono-Support-for-Editor-2019.4.38f1.exe"
  )

  DL_OK=""
  for u in "${CANDIDATES[@]}"; do
    echo "  -> Téléchargement: $u"
    if [[ "$u" == *.tar.xz ]]; then
      if curl -fL --progress-bar -o "$TMP_UNITY/unity_linux.tar.xz" "$u"; then
        tar -xf "$TMP_UNITY/unity_linux.tar.xz" -C "$TMP_UNITY"
        DL_OK=1
        break
      fi
    else
      if ! command -v 7z >/dev/null 2>&1; then
        echo "  -> '7z' (p7zip-full) nécessaire pour extraire l'archive .exe Unity."
        echo "     Installez-le avec: sudo apt install p7zip-full"
        continue
      fi
      if curl -fL --progress-bar -o "$TMP_UNITY/unity_linux.exe" "$u"; then
        7z x -y -o"$TMP_UNITY" "$TMP_UNITY/unity_linux.exe" >/dev/null
        DL_OK=1
        break
      fi
    fi
  done

  if [[ -z "$DL_OK" ]]; then
    echo "ERREUR: Impossible de télécharger/extraire le module Unity 2019.4.38f1 Linux Mono."
    echo "Assurez-vous que 'p7zip-full' est installé (sudo apt install p7zip-full) et réessayez."
    exit 1
  fi

  # Localisation des binaires Player Linux Mono x64 NON-HEADLESS dans l'archive extraite
  echo "  -> Variations trouvées dans le module Unity :"
  find "$TMP_UNITY" -type f -name "LinuxPlayer" -printf '     %h\n' || true

  VAR_DIR="$(find "$TMP_UNITY" -type f -name "LinuxPlayer" -printf '%h\n' | grep -v -i 'headless' | grep -i 'nondevelopment' | head -n1 || true)"
  if [[ -z "$VAR_DIR" ]]; then
    VAR_DIR="$(find "$TMP_UNITY" -type f -name "LinuxPlayer" -printf '%h\n' | grep -v -i 'headless' | head -n1 || true)"
  fi

  if [[ -z "$VAR_DIR" || ! -f "$VAR_DIR/LinuxPlayer" ]]; then
    echo "ERREUR: LinuxPlayer graphique (non-headless) introuvable dans le module Unity téléchargé."
    exit 1
  fi
  echo "  -> Variation sélectionnée : $VAR_DIR"

  cp -a "$VAR_DIR/LinuxPlayer" "$OUT_DIR/${APP_NAME}.x86_64"
  if [[ -f "$VAR_DIR/UnityPlayer.so" ]]; then
    cp -a "$VAR_DIR/UnityPlayer.so" "$OUT_DIR/UnityPlayer.so"
  fi

  MONO_SRC=""
  if [[ -d "$VAR_DIR/Data/MonoBleedingEdge" ]]; then
    MONO_SRC="$VAR_DIR/Data/MonoBleedingEdge"
  else
    MONO_SRC="$(find "$TMP_UNITY" -type d -name "MonoBleedingEdge" | grep -v -i 'headless' | head -n1 || true)"
  fi
  if [[ -z "$MONO_SRC" || ! -d "$MONO_SRC" ]]; then
    echo "ERREUR: MonoBleedingEdge Linux introuvable dans le module Unity téléchargé."
    exit 1
  fi
  rm -rf "$OUT_DIR/MonoBleedingEdge" "$TARGET_DATA/MonoBleedingEdge"
  cp -a "$MONO_SRC" "$OUT_DIR/MonoBleedingEdge"
  cp -a "$MONO_SRC" "$TARGET_DATA/MonoBleedingEdge"

  rm -rf "$TARGET_DATA/Resources"
  mkdir -p "$TARGET_DATA/Resources"
  # Préserve unity_builtin_extra de la build source si le module Linux ne le fournit pas
  if [[ -f "$WIN_DATA/Resources/unity_builtin_extra" ]]; then
    cp -a "$WIN_DATA/Resources/unity_builtin_extra" "$TARGET_DATA/Resources/unity_builtin_extra"
  fi
  if [[ -d "$VAR_DIR/Data/Resources" ]]; then
    cp -a "$VAR_DIR/Data/Resources/"* "$TARGET_DATA/Resources/" || true
  fi
  if [[ ! -f "$TARGET_DATA/Resources/unity_builtin_extra" ]]; then
    BUILTIN_EXTRA="$(find "$TMP_UNITY" -type f -name "unity_builtin_extra" | grep -v -i 'headless' | head -n1 || true)"
    [[ -n "$BUILTIN_EXTRA" ]] && cp -a "$BUILTIN_EXTRA" "$TARGET_DATA/Resources/unity_builtin_extra"
  fi
  if [[ ! -f "$TARGET_DATA/Resources/unity default resources" ]]; then
    DEF_RES="$(find "$TMP_UNITY" -type f -name "unity default resources" | grep -v -i 'headless' | head -n1 || true)"
    [[ -n "$DEF_RES" ]] && cp -a "$DEF_RES" "$TARGET_DATA/Resources/unity default resources"
  fi
  echo "  -> Resources Linux installées :"
  ls -lh "$TARGET_DATA/Resources/"
fi

chmod +x "$OUT_DIR/${APP_NAME}.x86_64"

# 5) Patch UnityPy des 73 fichiers sérialisés (StandaloneLinux64, OpenGLCore, fenêtré, shaders Linux)
echo "[3/6] Environnement Python isolé pour UnityPy..."
VENV_DIR="$SCRIPT_DIR/.venv_unitypy"
if [[ ! -x "$VENV_DIR/bin/python" ]]; then
  if ! python3 -m venv "$VENV_DIR" 2>/dev/null; then
    echo "ERREUR: python3-venv manquant. Installez-le avec: sudo apt install python3-venv"
    exit 1
  fi
  "$VENV_DIR/bin/pip" install --quiet --upgrade pip
  "$VENV_DIR/bin/pip" install --quiet UnityPy dnfile
fi
if ! "$VENV_DIR/bin/python" -c 'import dnfile' >/dev/null 2>&1; then
  "$VENV_DIR/bin/pip" install --quiet dnfile
fi

echo "[4/6] Patch des assets Unity vers StandaloneLinux64 (OpenGLCore + fenêtré 1280x720)..."
PATCH_ARGS=(--data-dir "$TARGET_DATA")
if [[ -n "$LINUX_REF_DATA" && -f "$LINUX_REF_DATA/resources.assets" ]]; then
  PATCH_ARGS+=(--linux-ref-data "$LINUX_REF_DATA")
fi
"$VENV_DIR/bin/python" "$SCRIPT_DIR/patch_unity_linux.py" "${PATCH_ARGS[@]}"
"$VENV_DIR/bin/python" "$SCRIPT_DIR/patch_vchh_linux_paths.py" "$TARGET_DATA/Managed/Assembly-CSharp.dll"

# 5) BepInEx Linux : plugin Santé & Familles intégré au lanceur natif, traduction facultative
PLUGIN_DLL="$SCRIPT_DIR/venusclub-health-addon/release/VenusClubHealth.dll"
PLUGIN_INSTALLED=0
TRANSLATION_INSTALLED=0
NEED_BEPINEX=0
if [[ "$SKIP_FR" -eq 0 || ( "$SKIP_HEALTH" -eq 0 && -s "$PLUGIN_DLL" ) ]]; then
  NEED_BEPINEX=1
fi

if [[ "$NEED_BEPINEX" -eq 1 ]]; then
  echo "[5/6] Installation du runtime BepInEx Linux..."
  TMP_MODS="$(mktemp -d)"
  curl -fL -o "$TMP_MODS/bepinex.zip" \
    "https://github.com/BepInEx/BepInEx/releases/download/v5.4.23.6/BepInEx_linux_x64_5.4.23.6.zip"
  unzip -o -q "$TMP_MODS/bepinex.zip" -d "$OUT_DIR"

  if [[ "$SKIP_FR" -eq 0 ]]; then
    curl -fL -o "$TMP_MODS/xunity.zip" \
      "https://github.com/bbepis/XUnity.AutoTranslator/releases/download/v5.6.4/XUnity.AutoTranslator-BepInEx-5.6.4.zip"
    unzip -o -q "$TMP_MODS/xunity.zip" -d "$OUT_DIR"
    mkdir -p "$OUT_DIR/BepInEx/config" "$OUT_DIR/BepInEx/Translation/fr/Text"
    cp "$REPO_ROOT/traduction-fr-venus-club/BepInEx/config/AutoTranslatorConfig.ini" \
       "$OUT_DIR/BepInEx/config/AutoTranslatorConfig.ini"
    cp "$REPO_ROOT/traduction-fr-venus-club/BepInEx/Translation/fr/Text/VenusClub_FR_Complet.txt" \
       "$OUT_DIR/BepInEx/Translation/fr/Text/VenusClub_FR_Complet.txt"
    TRANSLATION_INSTALLED=1
  fi

  if [[ "$SKIP_HEALTH" -eq 0 ]]; then
    if [[ -s "$PLUGIN_DLL" ]]; then
      mkdir -p "$OUT_DIR/BepInEx/plugins/VenusClubHealth"
      install -m 0644 "$PLUGIN_DLL" "$OUT_DIR/BepInEx/plugins/VenusClubHealth/VenusClubHealth.dll"
      PLUGIN_INSTALLED=1
      echo "[OK] Santé & Familles installé dans BepInEx/plugins."
    else
      echo "[AVERTISSEMENT] DLL Santé & Familles absente : $PLUGIN_DLL"
      echo "                Construisez-la avec venusclub-health-addon/build.sh, puis relancez le portage."
    fi
  fi

  chmod +x "$OUT_DIR/run_bepinex.sh"
  if [[ "$TRANSLATION_INSTALLED" -eq 1 ]]; then
    cat > "$OUT_DIR/Lancer_VenusClub_Linux_FR.sh" <<EOF
#!/usr/bin/env bash
cd "\$(dirname "\${BASH_SOURCE[0]}")"
export LC_NUMERIC=C
chmod +x "${APP_NAME}.x86_64" run_bepinex.sh
exec ./run_bepinex.sh "./${APP_NAME}.x86_64" -force-glcore -force-gfx-direct -screen-fullscreen 0 -screen-width 1280 -screen-height 720 -logFile player_launch_fr.log
EOF
    chmod +x "$OUT_DIR/Lancer_VenusClub_Linux_FR.sh"
  fi
else
  echo "[5/6] BepInEx non requis (traduction et plugin désactivés)."
fi

# 6) Le lanceur Linux principal active l'extension comme une partie intégrée du jeu.
if [[ "$PLUGIN_INSTALLED" -eq 1 ]]; then
  cat > "$OUT_DIR/Lancer_VenusClub_Linux.sh" <<EOF
#!/usr/bin/env bash
cd "\$(dirname "\${BASH_SOURCE[0]}")"
export LC_NUMERIC=C
chmod +x "${APP_NAME}.x86_64" run_bepinex.sh
exec ./run_bepinex.sh "./${APP_NAME}.x86_64" -force-glcore -force-gfx-direct -screen-fullscreen 0 -screen-width 1280 -screen-height 720 -logFile player_launch.log
EOF
else
  cat > "$OUT_DIR/Lancer_VenusClub_Linux.sh" <<EOF
#!/usr/bin/env bash
cd "\$(dirname "\${BASH_SOURCE[0]}")"
export LC_NUMERIC=C
chmod +x "${APP_NAME}.x86_64"
exec "./${APP_NAME}.x86_64" -force-glcore -force-gfx-direct -screen-fullscreen 0 -screen-width 1280 -screen-height 720 -logFile player_launch.log
EOF
fi
chmod +x "$OUT_DIR/Lancer_VenusClub_Linux.sh"

# Lanceur toujours disponible pour démarrer le jeu original sans plugin ni traduction.
cat > "$OUT_DIR/Lancer_VenusClub_Linux_Vanilla.sh" <<EOF
#!/usr/bin/env bash
cd "\$(dirname "\${BASH_SOURCE[0]}")"
export LC_NUMERIC=C
chmod +x "${APP_NAME}.x86_64"
exec "./${APP_NAME}.x86_64" -force-glcore -force-gfx-direct -screen-fullscreen 0 -screen-width 1280 -screen-height 720 -logFile player_launch_vanilla.log
EOF
chmod +x "$OUT_DIR/Lancer_VenusClub_Linux_Vanilla.sh"

echo ""
echo "================================================================="
echo "Conversion Linux terminée avec succès dans :"
echo "  $OUT_DIR"
echo ""
echo "Pour lancer le jeu en version native Linux :"
echo "  - Version Linux intégrée : cd \"$OUT_DIR\" && ./Lancer_VenusClub_Linux.sh"
echo "  - Version vanilla       : cd \"$OUT_DIR\" && ./Lancer_VenusClub_Linux_Vanilla.sh"
if [[ -f "$OUT_DIR/Lancer_VenusClub_Linux_FR.sh" ]]; then
echo "  - Version française          : cd \"$OUT_DIR\" && ./Lancer_VenusClub_Linux_FR.sh"
fi
echo "En cas de souci, un log détaillé est écrit dans player_launch.log"
echo "================================================================="
