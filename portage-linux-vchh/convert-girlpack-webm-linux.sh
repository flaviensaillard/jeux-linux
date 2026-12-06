#!/usr/bin/env bash
set -euo pipefail

GAME_DIR="${1:-}"
if [[ -z "$GAME_DIR" || ! -d "$GAME_DIR/Girlpacks" ]]; then
  echo "Usage: $0 /chemin/vers/VenusClub-Linux" >&2
  echo "Le dossier doit contenir Girlpacks/." >&2
  exit 2
fi
if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "ffmpeg est requis. Sur Linux Mint/Ubuntu : sudo apt install ffmpeg" >&2
  exit 2
fi

converted=0
skipped=0
failed=0
while IFS= read -r -d '' source; do
  target="${source%.*}.mp4"
  dir="$(dirname "$source")"
  target_name="$(basename "$target")"
  # Avoid creating a duplicate if a differently-cased MP4 already exists.
  existing="$(find "$dir" -maxdepth 1 -type f -iname "$target_name" -print -quit)"
  if [[ -n "$existing" ]]; then
    ((skipped+=1))
    continue
  fi
  tmp="${target}.vchh-tmp.mp4"
  echo "Conversion WebM -> MP4 : $source"
  if ffmpeg -nostdin -hide_banner -loglevel error -y -i "$source" \
      -map 0:v:0 -map '0:a?' -c:v libx264 -preset veryfast -crf 22 \
      -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart "$tmp"; then
    mv -n -- "$tmp" "$target"
    if [[ -e "$target" ]]; then ((converted+=1)); else ((skipped+=1)); fi
  else
    rm -f -- "$tmp"
    echo "Échec de conversion : $source" >&2
    ((failed+=1))
  fi
done < <(find "$GAME_DIR/Girlpacks" -type f -iname '*.webm' -print0)

echo "Terminé : $converted convertie(s), $skipped déjà disponibles, $failed échec(s)."
[[ "$failed" -eq 0 ]]
