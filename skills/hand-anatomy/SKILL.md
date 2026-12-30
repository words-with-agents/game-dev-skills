---
name: hand-anatomy
description: Build, pose, debug and verify character hands in 3D games or animation. Use for reversed palms, wrong left/right hands, stretched fingers, impossible wrists, first-person viewmodels, procedural arms, two-hand IK, rigging, retargeting, skinning, finger curls, grabbing or prop contact in s&box, Unity, Unreal, Godot, Three.js or Blender. Also use for manos al revés, dedos deformes, muñecas torcidas and agarres.
---

# Hand anatomy

Treat the character's anatomical left and right as fixed. Keep the requested style and digit count. Compare the same action before and after each change. Work relative to the directory containing this file.

## Diagnose the first bad stage

1. Reproduce the issue with a frozen frame and record the actor, side, camera, prop and time. Inspect the open hand in bind pose, then the clip, retarget, IK, additive layers and final skin in order. Disable one stage at a time in a reversible test. Repair the earliest stage that breaks.
2. Open [hand sides](references/sides.svg) and [landmarks](references/landmarks.svg) as images. Rasterize SVGs temporarily if necessary. Check nails, creases, the thumb web, elbow and wrist. See [anatomy](references/anatomy.md) for modeling or creating hands from scratch.
3. Establish a separate rest frame per hand. Measure the palm-facing surface independently of the finger positions. Verify units, world transforms, the cumulative determinant and the real local hinge axes. Use [handedness](references/handedness.md) and [engine conventions and exporters](references/coordinate-systems.md). Never infer the character's side from screen X alone.
4. For a held object, read [grips and arm IK](references/grips.md) and inspect the [contact profiles](references/grips.svg). Define one transform owner per phase, an independent grip target per hand and a stable elbow pole. Pose the palm before fine-tuning the fingers.

## Measure the real asset

Export one capture per hand according to [capture format](references/capture.md). Use the same asset and scale for rest and motion. Start with a few failing frames and their neighbors. Sample the evaluated pose after all constraints. Use [Blender](scripts/blender_capture.py) with a copy of the [mapping template](assets/blender-map.json), the [JS adapter](scripts/capture.mjs), or a small engine-side exporter. Do not copy sample coordinates into a game.

Run from this skill directory with Python 3.10+ and write reports outside the skill. Replace the paths with real captures. Pick an unused SVG filename.

```sh
python scripts/check_hand.py capture.json --json > report.json
python scripts/check_hand.py capture.json --frame 0 --svg check-0.svg
```

Read the report even after a nonzero exit. Locate frame −1 (rest) errors first. Review the [limits and issue codes](references/joint-limits.md) before edits. Check the [numeric examples](assets/examples/right.json) only to understand the format. For a CLI self-test, the [left hand](assets/examples/left.json) passes and the [flipped grip](assets/examples/flipped.json) fails at frame 1.

- **Side or basis error** — inspect joint mapping, marker polarity, axis conversion and reflected ancestors. A rotation cannot repair a reflection.
- **Grip error with consistent side** — use the measured target and, when available, the reported rigid delta to propose a socket adjustment. Convert the result back to parent space. Keep the IK chain connected.
- **Correct bones with a bad silhouette** — inspect weights, twist bones, overlapping meshes, normals, corrective shapes and near-plane clipping. More wrist rotation can make this worse.
- **Missing evidence** — capture the missing markers when possible. For screenshots alone, partial rigs, mittens or a different finger count, use the visual and rig checks. Never invent joints or claim numerical clearance from a single view.

## Verify the fix

Repeat the failing input and follow the [validation checklist](references/validation.md). Compare both hands in first person and from a second camera during motion. Report the first failing stage, measured change, captures inspected, remaining gaps and the smallest durable fix. Separate numeric results from visual review. If the editor or mesh is unavailable, state what remains unverified.
