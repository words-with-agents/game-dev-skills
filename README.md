# Game Dev Skills

Reusable skills for building and debugging games with AI agents. Each skill includes its own instructions, tools and references. Use them with any agent that supports the [Agent Skills](https://agentskills.io/) format.

[Español](README.es.md) · [Contributing](CONTRIBUTING.md)

## Available skills

| Skill | When to use it | Resources |
| --- | --- | --- |
| [hand-anatomy](docs/hand-anatomy/README.md) | Fix reversed hands, impossible finger bends, wrist flips and slipping grips in first- or third-person games | [Instructions](skills/hand-anatomy/SKILL.md) · [Visual guide](skills/hand-anatomy/references/landmarks.svg) · [Pose checker](skills/hand-anatomy/scripts/check_hand.py) |

## Install

With Node.js installed, run this command from your game project.

```sh
npx skills add words-with-agents/game-dev-skills
```

Follow the installer prompts to choose skills and agents. To install only Hand Anatomy, append `--skill hand-anatomy`. Add `-g` to make the selected skills available across projects.

**Manual installation.** Copy each complete skill folder from [skills](skills) into your agent’s skills directory. If your agent lacks native skill support, ask it to read the relevant `SKILL.md` file from a local checkout.

## Example

> Use the hand-anatomy skill to find out why the support hand turns backward when the player picks up a box. Compare the final game camera with a side view. Preserve the existing rig and verify the fix during release.

![Hand Anatomy reference showing both hands, palms and backs](skills/hand-anatomy/references/sides.svg)

Hand Anatomy accepts a common 3D capture format. It includes a Blender exporter, a JavaScript adapter and [sampling notes](skills/hand-anatomy/references/coordinate-systems.md) for s&box, Unity, Unreal, Godot, Three.js and Blender. Follow the [worked example](docs/hand-anatomy/README.md) to reproduce a 180° grip flip without a game engine.

## Validate a checkout

Run from the repository root with Python 3.10 or later. No Python packages are required.

```sh
python scripts/check_repo.py
```

The runner checks the collection layout, local links and structured files, then runs the Python regression tests for each skill. See the individual guides for optional integration tests.
