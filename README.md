# 600B characters

Game-ready 3D riders and portraits of the 31 characters of the
[600 Billion Bitcoin council](https://join.600.wtf/), published with the council's
agreement under the [600B Character Licence](LICENSE). Credit them wherever they appear.

[Pecking Order](https://github.com/decented/pecking-order) uses this repository as its
rider pack.

## Contents

| Path | What it is |
|---|---|
| `roster.json` | The 31 characters in game order: `id`, `name`, `role`, and the council's portrait and model URLs. The first two stay `rootzoll` and `darren`, so saved profiles keep their rider. |
| `portraits.jpg` | An 8 × 4 atlas of 192 px portraits in roster order. |
| `riders/<id>.glb` | One skinned rider per character: about 10,000 triangles, one 1024 px base-colour texture, a humanoid rig (`hips`, `spine`, `chest`, `neck`, `head`, and `shoulder`, `upper_arm`, `forearm`, `hand`, `thigh`, `shin`, `foot` on each side) and the clips `Ride`, `Run` and `Buck`. |
| `credits/` | Source records for the first two riders. |
| `tools/` | The scripts that build the riders and portraits (MIT licence). |

## How the riders are made

Each rider starts from the character's own 3D avatar on the council's server. The
build checks it against the SHA-256 in its URL, auto-rigs it, reduces it to about
10,000 triangles, keeps only the base colour at 1024 px and poses it seated on the
Nostrich bird (`tools/rig_and_seat.py`, from Stampede's `ride_nostrich.py`). It then
adds Pecking Order's `Ride`, `Run` and `Buck` clips (`tools/game_clips.py`).

Rebuild with Blender 4.5 or later on the path:

```
tools/build-riders.sh            # every rider; or name ids, e.g. tools/build-riders.sh aj snick
python3 tools/build-portraits.py # portraits.jpg and roster.json
```

The avatars (about 0.85 GB) are cached under `~/.cache/pecking-order` and are not
stored here. Characters with long tails (cuddy, mtoshi, snick, tal) have no tail
bone, and long coats stretch between the knees when seated.

## Licence

The characters and every file derived from them: [600B Character Licence](LICENSE).
The scripts in `tools/`: [MIT](tools/LICENSE).
