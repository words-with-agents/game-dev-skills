# Game Dev Skills

A collection of reusable agent skills for building and debugging games. Each skill lives in its own folder and includes the instructions and tools it needs. Install only the skills that fit your project.

[Español](README.es.md) · [Contributing](CONTRIBUTING.md)

## Available skills

| Skill | When to use it | Resources |
| --- | --- | --- |
| [hand-anatomy](docs/hand-anatomy/README.md) | Fix reversed hands, impossible finger bends, wrist flips and slipping grips in first- or third-person games | [Instructions](skills/hand-anatomy/SKILL.md) · [Visual guide](skills/hand-anatomy/references/landmarks.svg) · [Pose checker](skills/hand-anatomy/scripts/check_hand.py) |

## Install

Choose a skill by name. This example installs Hand Anatomy in the current project for Codex.

```sh
npx skills add words-with-agents/game-dev-skills --skill hand-anatomy -a codex
```

Add `-g` to make it available across projects. For other agents, omit `-a codex` to choose a client. For a manual installation, copy a complete folder from [skills](skills) into the client's skills directory. Keep references, scripts and assets together.

## Example

> Use $hand-anatomy to find out why the support hand turns backward when the player picks up a box. Compare the final game camera with a side view. Preserve the existing rig and verify the fix during release.

![Hand Anatomy reference showing both hands, palms and backs](skills/hand-anatomy/references/sides.svg)

Hand Anatomy accepts a common 3D capture format. It includes a Blender exporter, a JavaScript adapter and [sampling notes](skills/hand-anatomy/references/coordinate-systems.md) for s&box, Unity, Unreal, Godot, Three.js and Blender. Follow the [worked example](docs/hand-anatomy/README.md) to reproduce a 180° grip flip without a game engine.

## Validate a checkout

Run from the repository root with Python 3.10 or later. No Python packages are required.

```sh
python scripts/check_repo.py
```

The runner checks the collection layout, local links and structured files, then runs the Python regression tests for each skill. See the individual guides for optional integration tests.
