#!/bin/sh
# Rebuild models/, textures/, catalog.json, MODELS.md from Sweet Home 3D .sh3f/.sh3t packs.
# Usage: tools/build.sh <dir-with-sh3f-and-sh3t-files> [workdir]
set -e
SRC=$1; W=${2:-$(mktemp -d)}; REPO=$(cd "$(dirname "$0")/.." && pwd); T="$REPO/tools"
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
mkdir -p "$W/raw"
for f in "$SRC"/*.sh3f "$SRC"/*.sh3t; do n=$(basename "$f"); mkdir -p "$W/raw/$n"; unzip -q -o "$f" -d "$W/raw/$n"; done
python3 -I "$T/parse.py" "$W/raw" "$W/jobs.json"
N=$(python3 -I -c "import json,sys;print(len(json.load(open(sys.argv[1]))['models']))" "$W/jobs.json")
rm -f "$W"/res*.jsonl; P=6; C=$(( (N + P - 1) / P ))
for i in $(seq 0 $((P-1))); do
  "$B" -b --factory-startup -P "$T/convert.py" -- "$W/jobs.json" "$W/out" $((i*C)) $(((i+1)*C)) "$W/res$i.jsonl" > "$W/log$i.txt" 2>&1 &
done; wait
rm -rf "$REPO/models" "$REPO/textures"
python3 -I "$T/finalize.py" "$W" "$REPO"
# Preview: $B -b --factory-startup -P tools/render.py -- /tmp/r%02d.png models/x/y.glb ...
