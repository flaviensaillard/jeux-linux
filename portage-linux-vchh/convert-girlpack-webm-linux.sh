#!/usr/bin/env bash
set -uo pipefail

INPUT_DIR="${1:-}"
if [[ -z "$INPUT_DIR" || ! -d "$INPUT_DIR" ]]; then
  echo "Usage : $0 /chemin/vers/VenusClub-Linux-ou-un-sous-dossier-video" >&2
  echo "Exemple : $0 \"$HOME/Téléchargements/VenusClub-Linux/Girlpacks/Nom/Videos\"" >&2
  exit 2
fi
if [[ -d "$INPUT_DIR/Girlpacks" ]]; then
  # Whole-game mode: convert every MP4 under Girlpacks/.
  VIDEO_DIR="$INPUT_DIR/Girlpacks"
  LOG_DIR="$INPUT_DIR"
else
  # Targeted mode: recursively convert only the supplied video folder.
  VIDEO_DIR="$INPUT_DIR"
  LOG_DIR="$INPUT_DIR"
fi
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  echo "ffmpeg et ffprobe sont requis. Sur Linux Mint/Ubuntu : sudo apt install ffmpeg" >&2
  exit 2
fi

# Fail before touching any source if this FFmpeg lacks the codecs we need.
if ! ffmpeg -hide_banner -v error -h encoder=libvpx >/dev/null 2>&1 || \
   ! ffmpeg -hide_banner -v error -h encoder=libvorbis >/dev/null 2>&1; then
  echo "Cette version de FFmpeg doit inclure les encodeurs libvpx et libvorbis." >&2
  exit 2
fi

STAMP="$(date +%Y%m%d-%H%M%S)"
LOG_FILE="$LOG_DIR/conversion-mp4-vers-webm-$STAMP.log"
exec > >(tee -a "$LOG_FILE") 2>&1

converted=0
already_webm=0
skipped_temp=0
failed=0
conflicts=0

mapfile -d '' -t SOURCES < <(find "$VIDEO_DIR" -type f -iname '*.mp4' -print0)
total=${#SOURCES[@]}
echo "Conversion MP4 → WebM VP8/Vorbis dans : $VIDEO_DIR"
echo "MP4 trouvés : $total"
echo "Les MP4 source seront supprimés uniquement après validation complète du WebM."
echo "Journal : $LOG_FILE"

for source in "${SOURCES[@]}"; do
  name="$(basename -- "$source")"
  name_lower="${name,,}"
  if [[ "$name_lower" == *.vchh-tmp.mp4 || "$name_lower" == *.tmp.*.mp4 ]]; then
    echo "IGNORÉ (fichier temporaire incomplet, MP4 conservé) : $source"
    ((skipped_temp+=1))
    continue
  fi

  stem="${source%.*}"
  target="$stem.webm"
  if [[ -e "$target" ]]; then
    # Never overwrite a pre-existing WebM. Keep both source and existing file
    # unless an unused alternate output name can be reserved safely.
    target="$stem.converti.webm"
    suffix=2
    while [[ -e "$target" ]]; do
      target="$stem.converti-$suffix.webm"
      ((suffix+=1))
    done
    ((conflicts+=1))
    echo "CIBLE EXISTANTE : une sortie distincte sera créée : $target"
  fi

  tmp="${target}.tmp.$$"
  rm -f -- "$tmp"
  index=$((converted + already_webm + failed + conflicts + skipped_temp + 1))
  echo "[$index/$total] Encode VP8/Vorbis : $source"

  if ! ffmpeg -nostdin -hide_banner -loglevel error -y -i "$source" \
      -map 0:v:0 -map '0:a:0?' -map_metadata 0 -sn -dn \
      -vf 'scale=trunc(iw/2)*2:trunc(ih/2)*2' \
      -c:v libvpx -deadline good -cpu-used 4 -crf 18 -b:v 0 -pix_fmt yuv420p \
      -c:a libvorbis -q:a 4 -f webm "$tmp"; then
    rm -f -- "$tmp"
    echo "ÉCHEC D'ENCODAGE — MP4 conservé : $source"
    ((failed+=1))
    continue
  fi

  video_codec="$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name \
    -of default=noprint_wrappers=1:nokey=1 "$tmp" 2>/dev/null | head -n 1 || true)"
  audio_codec="$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name \
    -of default=noprint_wrappers=1:nokey=1 "$tmp" 2>/dev/null | head -n 1 || true)"
  format_name="$(ffprobe -v error -show_entries format=format_name \
    -of default=noprint_wrappers=1:nokey=1 "$tmp" 2>/dev/null || true)"

  if [[ ! -s "$tmp" || "$video_codec" != "vp8" || "$format_name" != *webm* || \
        ( -n "$audio_codec" && "$audio_codec" != "vorbis" ) ]]; then
    rm -f -- "$tmp"
    echo "ÉCHEC DE VALIDATION (vidéo=$video_codec, audio=${audio_codec:-absent}, format=$format_name) — MP4 conservé : $source"
    ((failed+=1))
    continue
  fi

  # Decode the finished WebM once before deleting the user's source copy.
  if ! ffmpeg -nostdin -hide_banner -v error -i "$tmp" -map 0:v:0 -map '0:a:0?' -f null -; then
    rm -f -- "$tmp"
    echo "ÉCHEC DE DÉCODAGE DU WEBM — MP4 conservé : $source"
    ((failed+=1))
    continue
  fi

  if ! mv -- "$tmp" "$target"; then
    rm -f -- "$tmp"
    echo "ÉCHEC D'INSTALLATION DU WEBM — MP4 conservé : $source"
    ((failed+=1))
    continue
  fi

  if rm -- "$source"; then
    ((converted+=1))
    echo "OK : $target (VP8${audio_codec:+/Vorbis}) — MP4 source supprimé après validation."
  else
    echo "WEBM VALIDE, mais suppression MP4 refusée : $source"
    ((failed+=1))
  fi
done

echo
echo "Terminé : $converted converti(s) et MP4 supprimé(s), $failed échec(s), $skipped_temp temporaire(s) ignoré(s), $conflicts cible(s) WebM préexistante(s)."
echo "Journal complet : $LOG_FILE"
if (( failed > 0 || skipped_temp > 0 )); then
  echo "Les MP4 en échec/temporaire sont conservés; consulte le journal avant de les traiter manuellement." >&2
  exit 1
fi
