#!/bin/bash
# Check, voice and render one Spotlight video, and put it in web/video/spot/.
# Usage: videos/spot/render.sh <slug> [poster_seconds]        (the deck is videos/spot/<slug>.html)
# Needs: Google Chrome, ffmpeg, the explainer-video skill, its renderer copy with playwright-core
#        (EV_HOME, default ~/.cache/explainer-video), and a Python with mlx_audio for the Algieba voice
#        (VOICE_PY, default ~/voice-samples/.venv/bin/python). See brief/SPOTLIGHT.md.
set -e
cd "$(dirname "$0")"
SLUG=$1; PAT=${2:-}
[ -f "$SLUG.html" ] || { echo "no deck: videos/spot/$SLUG.html"; exit 2; }
R=${EV_HOME:-$HOME/.cache/explainer-video}
SK=${EV_SKILL:-$HOME/.claude/skills/explainer-video}
PY=${VOICE_PY:-$HOME/voice-samples/.venv/bin/python}
OUT=../../web/video/spot
mkdir -p "$OUT" "clips/$SLUG" "stills/$SLUG"

# 1. the frame check: stop if it prints a problem
NODE_PATH=$R/node_modules node "$SK/scripts/framecheck.cjs" "$SLUG.html" --stills "stills/$SLUG" | tee "stills/$SLUG/check.txt" | tail -4
grep -q "^0 problems" "stills/$SLUG/check.txt" || { echo "FAIL $SLUG: fix the frame problems first"; exit 1; }

# 2. one voice clip for each line (a clip that exists is kept)
node "$R/video/render.mjs" "$SLUG.html" --lines > "clips/$SLUG/lines.tsv"
"$PY" "$SK/scripts/voice_lines.py" "clips/$SLUG" < "clips/$SLUG/lines.tsv" 2>&1 | grep -v -i warning | tail -3

# 3. render 1920x1080 with the voice, and the captions as a WebVTT track (the player can switch them off),
#    then level the sound
grep -q -- "--vtt" "$R/video/render.mjs" || { echo "FAIL: this render.mjs has no --vtt option (see brief/SPOTLIGHT.md)"; exit 1; }
node "$R/video/render.mjs" "$SLUG.html" "stills/$SLUG/raw.mp4" --voice "clips/$SLUG" --vtt "stills/$SLUG/raw.vtt"
ffmpeg -loglevel error -y -i "stills/$SLUG/raw.mp4" -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:a aac -b:a 128k -ac 1 -ar 48000 \
  -movflags +faststart "$OUT/$SLUG.mp4"
cp "stills/$SLUG/raw.vtt" "$OUT/$SLUG.vtt"   # after the MP4, so a caption track never sits next to an old MP4 with captions in the picture
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/$SLUG.mp4")
T=${PAT:-$(python3 -c "print(round($D*0.45,2))")}
ffmpeg -loglevel error -y -ss "$T" -i "$OUT/$SLUG.mp4" -frames:v 1 -vf scale=1280:-1 -q:v 3 "$OUT/$SLUG.jpg"
printf '{"secs": %s, "res": "1920,1080"}\n' "$(python3 -c "print(round($D))")" > "$OUT/$SLUG.json"

# 4. frames of the MP4 for the last look: one frame for each 4 seconds
ffmpeg -loglevel error -y -i "$OUT/$SLUG.mp4" -vf "fps=1/4,scale=640:-1,tile=4x5" -frames:v 1 "stills/$SLUG/frames.png"
echo "$SLUG ${D%.*}s $(du -k "$OUT/$SLUG.mp4" | cut -f1)KB  look at: videos/spot/stills/$SLUG/sheet.png and frames.png"
