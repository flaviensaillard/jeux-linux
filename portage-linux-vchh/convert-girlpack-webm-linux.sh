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
  # Never re-encode our own generated compatible copies.
  [[ "$source" == *.vchh.mp4 ]] && continue
  target="${source}.vchh.mp4"
  if [[ -s "$target" ]]; then
    ((skipped+=1))
    continue
  fi

  # Keep originals intact. Explicit -f allows the temporary file to have a
  # unique suffix while ffmpeg still writes a valid MP4 container.
  tmp="${target}.tmp.$$"
  echo "Conversion en MP4 H.264/AAC : $source"
  if ffmpeg -nostdin -hide_banner -loglevel error -y -i "$source" \
      -map 0:v:0 -map '0:a:0?' -sn -dn \
      -vf 'scale=trunc(iw/2)*2:trunc(ih/2)*2' \
      -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p \
      -c:a aac -b:a 128k -movflags +faststart -f mp4 "$tmp"; then
    if [[ -s "$tmp" ]]; then
      mv -f -- "$tmp" "$target"
      ((converted+=1))
    else
      rm -f -- "$tmp"
      echo "Échec : sortie MP4 vide pour $source" >&2
      ((failed+=1))
    fi
  else
    rm -f -- "$tmp"
    echo "Échec de décodage/conversion : $source" >&2
    ((failed+=1))
  fi
done < <(find "$GAME_DIR/Girlpacks" -type f \( \
  -iname '*.mp4' -o -iname '*.m4v' -o -iname '*.mov' -o -iname '*.webm' \
  -o -iname '*.ogv' -o -iname '*.ogg' -o -iname '*.ogx' -o -iname '*.avi' \
  -o -iname '*.mpg' -o -iname '*.mpeg' -o -iname '*.wmv' -o -iname '*.mkv' \
  -o -iname '*.flv' -o -iname '*.3gp' -o -iname '*.3g2' -o -iname '*.ts' \
  -o -iname '*.m2ts' -o -iname '*.mts' -o -iname '*.vob' -o -iname '*.asf' \
  -o -iname '*.divx' -o -iname '*.f4v' -o -iname '*.mpe' -o -iname '*.mpv' \
  -o -iname '*.m2v' -o -iname '*.mxf' -o -iname '*.rm' -o -iname '*.rmvb' \
  -o -iname '*.amv' -o -iname '*.mjpeg' -o -iname '*.mjpg' -o -iname '*.nsv' \
  -o -iname '*.nut' -o -iname '*.roq' -o -iname '*.svi' -o -iname '*.dv' \
  -o -iname '*.yuv' -o -iname '*.h264' -o -iname '*.264' -o -iname '*.h265' \
  -o -iname '*.hevc' -o -iname '*.gif' \) -print0)

echo "Terminé : $converted convertie(s), $skipped déjà compatibles, $failed échec(s)."
if (( failed > 0 )); then
  echo "Les fichiers source restent intacts. Consulte les erreurs ffmpeg ci-dessus." >&2
  exit 1
fi
