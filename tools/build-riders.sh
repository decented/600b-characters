#!/usr/bin/env bash
# Build every council rider the Rootzoll way, from the council's own 3D avatars.
#   tools/build-riders.sh [id ...]
# Downloads each avatar named in roster.json (checked against its SHA-256, which is the
# blossom URL's last segment) into $CACHE/models, auto-rigs and seats it (rig_and_seat.py), adds the
# Pecking Order clips (game_clips.py) and writes riders/<id>.glb.
# The avatars (about 0.85 GB) stay in the cache; the repo keeps only the game-ready riders.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
art=$(cd "$here/.." && pwd)
CACHE=${CACHE:-$HOME/.cache/pecking-order}
models=$CACHE/council-models build=$CACHE/council-build
mkdir -p "$models" "$build"
ids=("$@")
if ((${#ids[@]} == 0)); then
    mapfile -t ids < <(python3 -c 'import json,sys;[print(m["id"]) for m in json.load(open(sys.argv[1]))]' "$art/roster.json")
fi
for id in "${ids[@]}"; do
    url=$(python3 -c 'import json,sys;print(next(m["model"] for m in json.load(open(sys.argv[1])) if m["id"]==sys.argv[2]))' "$art/roster.json" "$id")
    src=$models/$id.glb
    if [[ ! -f $src ]] || [[ $(sha256sum "$src" | cut -d' ' -f1) != "${url##*/}" ]]; then
        curl -fsSL --max-time 600 -o "$src.part" "$url"
        [[ $(sha256sum "$src.part" | cut -d' ' -f1) == "${url##*/}" ]] || { echo "$id: checksum mismatch" >&2; exit 1; }
        mv "$src.part" "$src"
    fi
done
build_one() {
    local id=$1
    nice blender -b --python-exit-code 1 -P "$here/rig_and_seat.py" -- "$models/$id.glb" "$build/$id.ride.glb" 10000 1024 >"$build/$id.log" 2>&1 &&
        nice blender -b --python-exit-code 1 -P "$here/game_clips.py" -- "$build/$id.ride.glb" "$art/riders/$id.glb" >>"$build/$id.log" 2>&1 &&
        echo "$id ok" || { echo "$id FAILED (see $build/$id.log)"; return 1; }
}
export -f build_one
export here models build art
printf '%s\n' "${ids[@]}" | xargs -P "${JOBS:-4}" -I{} bash -c 'build_one {}'
