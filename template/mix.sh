#!/usr/bin/env bash
# Usage: template/mix.sh render.mp4 voice.wav music.wav sfx.wav caps.ass DURATION out.mp4
# voice.wav should already be loudness-normalized (see PIPELINE.md step 5).
set -euo pipefail
V=$1; VO=$2; MU=$3; FX=$4; CAPS=$5; DUR=$6; OUT=$7
ffmpeg -loglevel error -y -i "$V" -i "$VO" -i "$MU" -i "$FX" -filter_complex \
"[1:a]apad,asplit[v1][v2];[2:a]volume=0.20[m];[m][v1]sidechaincompress=threshold=0.025:ratio=5:attack=15:release=250[md];[3:a]volume=0.9[s];[v2][md][s]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[a];[0:v]ass=${CAPS}[vv]" \
-map "[vv]" -map "[a]" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -t "$DUR" -movflags +faststart "${OUT%.mp4}.tmp.mp4"
mv "${OUT%.mp4}.tmp.mp4" "$OUT"
echo "wrote $OUT"
