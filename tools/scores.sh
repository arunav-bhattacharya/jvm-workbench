#!/usr/bin/env bash
# The background score of each story video, as a track of its own: web/video/story/score/<slug>.mp3.
# usage: tools/scores.sh [slug ...]     (no slug: every story video that has an MP4 and no score yet; FORCE=1 makes all again)
# The page plays it in step with the video, dips it under each spoken line, and lets the reader turn it off or set its
# level (Style menu, Audio and video). The file sits BELOW dB under the loudness of the video's voice, with a dip near
# 2.5 kHz to keep the words clear (the model: ai-engineer-from-zero, redo/pipeline/music.py).
# score.py needs numpy and scipy: PY names a Python that has them (default: the labs venv of ai-engineer-from-zero).
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PY:-$HOME/workspace/claude-code/ai-engineer-from-zero/labs/.venv/bin/python}"
BELOW="${BELOW:-19}"
OUT=web/video/story/score; W=build/score; mkdir -p "$OUT" "$W"
if [ $# -eq 0 ]; then set -- $(ls web/video/story/*.mp4 | sed 's|.*/||; s|\.mp4$||'); fi
for s in "$@"; do
  [ -f "$OUT/$s.mp3" ] && [ -z "${FORCE:-}" ] && continue
  [ -f "content/story/$s.json" ] || { echo "skip $s: no story"; continue; }
  python3 tools/score_timeline.py "$s" "$W/$s.timeline.json" >/dev/null
  seed=$(printf '%s' "$s" | cksum | cut -d' ' -f1)
  "$PY" tools/score.py "$W/$s.timeline.json" "$W/$s.wav" cinema "$seed" >/dev/null
  voice=$(ffmpeg -hide_banner -nostats -i "web/video/story/$s.mp4" -vn -af ebur128 -f null - 2>&1 | awk '/I:/ {v=$2} END {print v}')
  music=$(ffmpeg -hide_banner -nostats -i "$W/$s.wav" -af "equalizer=f=2500:t=q:w=1.2:g=-5,ebur128" -f null - 2>&1 | awk '/I:/ {v=$2} END {print v}')
  gain=$(python3 -c "print(round($voice - $BELOW - ($music), 2))")
  ffmpeg -hide_banner -loglevel error -y -i "$W/$s.wav" -af "equalizer=f=2500:t=q:w=1.2:g=-5,volume=${gain}dB,alimiter=limit=0.95" \
    -c:a libmp3lame -b:a 64k "$OUT/$s.mp3"
  rm -f "$W/$s.wav"
  echo "$s voice ${voice} LUFS, score ${gain} dB, $(du -k "$OUT/$s.mp3" | cut -f1) KB"
done
