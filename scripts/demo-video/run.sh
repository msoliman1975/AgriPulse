#!/usr/bin/env bash
# Produce one demo clip end to end.
#   scripts/demo-video/run.sh scripts/demo-video/storyboards/01-overview.json
# Output: out/demo-video/<clip_id>/<clip_id>.mp4 and <clip_id>.ar.srt
# Steps can be re-run alone: TTS=0 skips the voice (reuses tts/), REC=0 reuses the recording.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
sb=$1
id=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$sb")
out=${OUT_DIR:-$here/../../out/demo-video}/$id
mkdir -p "$out"
[ "${TTS:-1}" = 1 ] && python3 "$here/tts.py" "$sb" "$out"
[ "${REC:-1}" = 1 ] && node "$here/record.cjs" "$sb" "$out"
node "$here/cards.cjs" "$sb" "$out"
python3 "$here/compose.py" "$sb" "$out"
[ "${CLEAN:-0}" = 1 ] && rm -rf "$out/frames"  # large; keep them to re-compose with REC=0
echo "done: $out/$id.mp4"
