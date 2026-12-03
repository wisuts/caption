#!/bin/bash
# Render one poster: build -> lint -> render video -> audio -> mux -> QA.
# Usage: bash render.sh <spec.json> <work_dir> [--no-music] [--draft]
# Output: <work_dir>/final.mp4, <work_dir>/final_sheet.jpg, QA table on screen, <work_dir>/credits.txt
set -e
SPEC="$1"; W="$2"; shift 2
SK="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PY:-$HOME/Developer/futureskill-video-kit/video-use/.venv/bin/python}"
NOMUSIC=""; Q="looks"
for a in "$@"; do [ "$a" = "--no-music" ] && NOMUSIC="--no-music"; [ "$a" = "--draft" ] && Q="draft"; done
mkdir -p "$W"; rm -f "$W/credits.txt"
if grep -q '"mode": *"hero"' "$SPEC"; then BUILDER=build_hero.py; elif grep -q '"mode": *"ticket"' "$SPEC"; then BUILDER=build_ticket.py; elif grep -q '"mode": *"tear"' "$SPEC"; then BUILDER=build_tear.py; elif grep -q '"mode": *"glance"' "$SPEC"; then BUILDER=build_glance.py; elif grep -q '"mode": *"card"' "$SPEC"; then BUILDER=build_card.py; else BUILDER=build_poster.py; fi
"$PY" "$SK/scripts/$BUILDER" --spec "$SPEC" --out "$W/hf"
(cd "$W/hf" && npx --yes hyperframes lint . && npx --yes hyperframes render . -o ../video.mp4 --quality "$Q" --quiet)
PY="$PY" "$PY" "$SK/scripts/make_audio.py" --beats "$W/beats.json" --out "$W/audio.wav" $NOMUSIC
ffmpeg -loglevel error -y -i "$W/video.mp4" -i "$W/audio.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "$W/final.mp4"
"$PY" "$SK/scripts/qa.py" "$W/final.mp4" --beats "$W/beats.json" --json "$W/qa.json"
echo "pictures listed in the spec (FutureSkill own course covers = OK for FutureSkill ads; cards beat uses the first 4):" >> "$W/credits.txt"; grep -o '"[^"]*\.\(jpg\|png\|webp\)"' "$SPEC" | sort -u >> "$W/credits.txt" || true
