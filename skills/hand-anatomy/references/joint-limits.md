# Game pose tolerances and interpretation

These are adjustable review thresholds for a human-like game rig. They are heuristics, not medical ranges. Tune them against approved poses for the actual style, gloves, scale and motion. Keep an intentionally broken pose that must still fail.

| Limit key | Default | What to inspect |
| --- | --- | --- |
| `length_ratio` | 0.06 | LENGTH, absolute fractional drift on 20 rest edges or supplied arm segments. Wrist-to-base edges approximate palm shape and may move during cupping or opposition |
| `normal` | 30° | PALM_AXIS, SIDE_MISMATCH. Check independently measured palmar direction against the declared side |
| `aim` | 25° | PALM_TARGET or FINGER_TARGET. Compare palm and longitudinal direction to the expected grip |
| `wrist` | 85° | WRIST_BEND, total forearm-to-hand angle. Pure axial twist needs a second reference |
| `pole` | 65° | ELBOW_POLE, separation around shoulder-to-wrist axis |
| `mcp`, `pip`, `dip` | [−45,105], [−15,125], [−30,95]° | CURL, long-finger signed flexion. Positive into palm |
| `spread`, `hinge_drift` | 42°, 25° | SPREAD, proximal deviation from open wrist ray. HINGE_DRIFT, departure of each segment from curl plane |
| `thumb_mcp`, `thumb_ip` | 90°, 100° | THUMB_BEND, unsigned change between adjacent segments |
| `thumb_reverse` | 30° | THUMB_REVERSE, permitted extension with a calibrated positive IP hinge |
| `speed`, `jump_floor` | 1350°/s, 45° | POSE_JUMP, axis change larger than both the floor and speed × elapsed time |

Example overrides in the top-level document:

```json
{"limits": {"length_ratio": 0.035, "pip": [-10, 118], "aim": 12}}
```

## How to read flags

- REFLECTED_BASIS means a negative normalized determinant. SHEARED_BASIS flags absolute determinant below 0.98 after column normalization. Zero columns or collapsed bones invalidate the capture. A normalized determinant cannot detect pure scale. Inspect lengths too.
- THUMB_AXIS flags an IP hinge nearly parallel to a phalanx (absolute cosine ≥ 0.95). Its signed bend is skipped so a bad marker cannot hide other failures.
- THUMB_SIDE checks the basal thumb in the open rest pose only. KNUCKLE_ORDER checks successive projections from index to little. A wrong label can contaminate several angles. Fix mapping first.
- The approximate finger hinge uses the flat projection of the proximal bone and the palm-facing direction. The signed angle is `atan2(h · (u × v), u · v)` after projection onto the plane perpendicular to hinge h. At high flexion the projection can collapse. The script falls back to the wrist ray and records missing spread. Confirm these cases with local bone axes.
- WRIST_TARGET uses distance to the desired wrist. UNREACHABLE measures distance outside the two-bone reach interval. Both compare to the target tolerance. Consider moving the prop or shoulder before stretching bones.
- GAP and PENETRATION are signed local distances, positive outside and negative inside. SLIDE measures the magnitude of the tangential offset. Compare each to the individual contact tolerance.
- The palm/forward jump test measures two directions, not every finger, elbow or full rotation. A low sampling rate can miss fast problems. A threshold crossing is a candidate for review. A passing result says nothing about unmeasured skin or scene collisions.
