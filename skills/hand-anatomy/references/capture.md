# Capture v1

Use one UTF-8 JSON document per hand. For a working specimen, copy the **structure** of [right.json](../assets/examples/right.json). Provide positions and directions as finite arrays of three numbers. Keep all samples in one orthonormal world or model space, one scale and one unit. Avoid screen coordinates, mixed spaces and changing camera transforms. Subtract a common origin before exporting huge world coordinates.

| Field | Meaning |
| --- | --- |
| `version` | Integer 1 |
| `side` | `left` or `right` from the character's perspective |
| `space` | `RH` or `LH` for coordinate convention, independent of anatomical side |
| `rest` | A verified open calibration sample from the same model |
| `frames` | Nonempty list of motion samples in time order |
| `limits` | Optional subset of [tuning values](joint-limits.md) |

## Every sample

Supply `points` as an ordered array of exactly 21 positions. The [diagram](landmarks.svg) uses the [MediaPipe landmark order](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/tasks/python/vision/hand_landmarker.py). Measure pivots in 3D and true endpoints at the tips. Use helper sockets where terminal bones stop early.

| IDs | Digit | From proximal to distal |
| --- | --- | --- |
| 0 | Wrist | Joint center |
| 1–4 | Thumb | CMC, MCP, IP, tip |
| 5–8 | Index | MCP, PIP, DIP, tip |
| 9–12 | Middle | MCP, PIP, DIP, tip |
| 13–16 | Ring | MCP, PIP, DIP, tip |
| 17–20 | Little | MCP, PIP, DIP, tip |

Recommended independent evidence:

- `palm` is a direction from back of hand toward the palmar surface. Use two calibrated attachments or a transformed surface marker. Deriving it from landmarks 0, 5 and 17 would make the side check circular.
- `basis` is a list of three columns of the accumulated hand transform in native space, X then Y then Z, including signed scale. Do not extract them from a quaternion alone. Both spaces must have the same coordinate parity.
- Add both `shoulder` and `elbow` positions to rest and motion for arm length and reach tests. Omit both from rest if only a motion elbow is available.

## Motion only

- `t` is seconds, strictly increasing. Optional for a single frame. Split discontinuous cuts and teleports.
- `elbow` enables the overall wrist bend test. Add `shoulder` and `pole` (the expected elbow-side **point**) to check the bend plane. An almost straight arm has no reliable pole.
- `thumb_axis` is the instantaneous positive IP curl axis in the native numeric cross-product convention. Verify with a small known flexion and use the sign of `dot(axis, proximal × distal)`. An axis calculated from the suspect bend itself hides reversal.
- `target` contains desired, perpendicular directions `palm` and `forward` from a separate calibrated prop socket. Forward means wrist toward the knuckle fan, even in a fist. Optionally add both `wrist` position and absolute `tolerance` for wrist drift and reach. Use the same distance units as the points.
- `contacts` is an array of active skin constraints. Each holds a measured `pad` position, a corresponding `surface` anchor on the prop, its outward `normal` direction, and a nonnegative distance `tolerance`. Add optional integer `landmark` (0–20) to identify the nearest digit or pad in issue reports. Track each surface anchor in prop space through time and export it in the chosen space. Nearest-point rematching hides sliding. Omit released pads.

Only points and, for sequences, time are mandatory within samples. Missing evidence is reported by name in `gaps`. Arm length and pole tests are opt-in when shoulder data is present. A free hand may legitimately have no target or contacts. A single frame cannot test motion.

## Command line

```sh
python scripts/check_hand.py assets/examples/right.json --strict
python scripts/check_hand.py assets/examples/flipped.json --frame 1 --svg frame-1.svg
python scripts/check_hand.py assets/examples/left.json --json
```

The SVG uses expected axes when available, then measured or inferred axes. It centers the wrist and overlays the measured palm direction as a dashed line. Overlapping joint IDs are hidden. Compare distances in JSON, since drawings scale independently. The selected frame only controls the drawing. The report always evaluates every frame.

| Exit | Result |
| --- | --- |
| 0 | No flags. Read `status` for pass or partial |
| 1 | At least one measured issue, including rest errors |
| 2 | Invalid input, degenerate geometry or output error |
| 3 | `--strict` with gaps and no measured issue |

`--json` emits `samples` with per-frame metrics, directions and optional `grip_delta`, plus `issues` and `gaps`. Rest uses frame −1. The CLI writes SVGs exclusively to new paths. Use shell redirection for JSON and keep input and output separate.
