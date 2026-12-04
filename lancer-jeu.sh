#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Chemins par défaut sur Linux Mint pour lire tes vidéos locales sans les copier
export CORRUPTED_SCHOOL_DIR="${CORRUPTED_SCHOOL_DIR:-$HOME/Téléchargements/CorruptedSchool/game}"
export CLUB_LIBERTE_DIR="${CLUB_LIBERTE_DIR:-$HOME/Téléchargements/Club-liberté}"

if ! command -v node >/dev/null 2>&1; then
  echo "Node.js n'est pas installé. Installe-le avec : sudo apt update && sudo apt install -y nodejs npm"
  exit 1
fi

if [ ! -d "node_modules" ]; then
  echo "Installation des dépendances..."
  npm install
fi

echo "Lancement de Corrupted Academy × Venus's Club sur http://localhost:5173"
echo "Dossier vidéos Académie : $CORRUPTED_SCHOOL_DIR"
echo "Dossier vidéos Club     : $CLUB_LIBERTE_DIR"

(sleep 2 && xdg-open "http://localhost:5173" >/dev/null 2>&1 || true) &
npm run dev
