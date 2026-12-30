[Game Dev Skills](../../README.md)

# Hand Anatomy

An agent skill for diagnosing reversed hands, impossible finger bends and drifting grips in 3D games. Give the agent a pose from your rig, a calibrated palm marker and the intended grip. It can tell a reflection from a 180° rotation, locate a bad joint by frame and check the fix.

[Español](README.es.md) · [Skill instructions](../../skills/hand-anatomy/SKILL.md) · [Capture format](../../skills/hand-anatomy/references/capture.md) · [Engine adapters](../../skills/hand-anatomy/references/coordinate-systems.md)

![Left and right hands from the palm and back, with thumb directions](../../skills/hand-anatomy/references/sides.svg)

## Install

From your game project, run the following command with Node.js available.

```sh
npx skills add words-with-agents/game-dev-skills --skill hand-anatomy -a codex
```

Add `-g` to install for all your Codex projects. For another agent, omit `-a codex` and choose the client interactively. To install manually, copy the **entire** [hand-anatomy folder](../../skills/hand-anatomy) into the client's skills directory. The checker uses only the Python 3.10+ standard library.

Try this in a game project:

> Use $hand-anatomy to fix the support hand when the player lifts a crate. Reproduce the first bad frame, inspect the final skeleton and skin, and compare the player camera with a side view. Preserve the existing animation when possible. Report before/after measurements and any checks you could not run.

## Reproduce a flipped grip

From a clone of this repository, run the examples without opening an engine.

```sh
cd skills/hand-anatomy
python scripts/check_hand.py assets/examples/right.json --strict
python scripts/check_hand.py assets/examples/flipped.json --frame 1 --svg inspect.svg
```

The first command passes. The second **intentionally exits with code 1**. The second frame is rotated by 180° around the long axis. The side is still right and no segment has stretched. The dashed palm direction opposes the target in the middle panel.

![Computed palm, edge and back projections of the bad frame](flipped.svg)

Use `--json` for issue codes, measured angles, contact offsets, unverified channels and a rigid alignment proposal when the inputs support one. The proposal preserves distances. Apply it to a hand goal in the correct space, run IK and capture the result again.

## Use a real rig

1. [Map 21 landmarks](../../skills/hand-anatomy/references/landmarks.svg) per hand. Capture a known open pose and the same joints after animation and constraints. Use [the Blender exporter](../../skills/hand-anatomy/scripts/blender_capture.py), [the JavaScript adapter](../../skills/hand-anatomy/scripts/capture.mjs) or an engine-side sampler. The [integration notes](../../skills/hand-anatomy/references/coordinate-systems.md) cover s&box, Unity, Unreal, Godot, Three.js and Blender.
2. Add independent evidence for the checks you need. A palm marker verifies anatomical side. A prop socket gives the desired orientation. The elbow, shoulder and pole enable arm checks. Surface markers measure gap, penetration and slip.
3. [Read the flags](../../skills/hand-anatomy/references/joint-limits.md) and review the [grip profile](../../skills/hand-anatomy/references/grips.svg). Use the same camera and action after the fix. Keep private captures out of source control.

The CLI reports missing core evidence as `partial`. Use `--strict` to fail on gaps. Limits are adjustable game heuristics. The checker cannot infer a unique 3D skeleton from a screenshot or prove an entire mesh collision-free from sparse points. A nonhuman digit count requires an adapted landmark map or visual inspection.

## Run the tests

From the repository root:

```sh
python -m unittest discover -s tests/hand-anatomy -v
node tests/hand-anatomy/adapter.mjs
blender -b --factory-startup --python-exit-code 1 --python tests/hand-anatomy/blender_smoke.py
```

The last two commands are optional integration checks. The JavaScript test uses synthetic world matrices. The Blender test builds a temporary armature in a factory-startup process. No game assets or remote services are required.
