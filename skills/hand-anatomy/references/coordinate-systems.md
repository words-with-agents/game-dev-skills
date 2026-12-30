# Export evaluated joints in a single space

Read the side, landmarks and optional channels in [capture v1](capture.md). Apply the model-to-world transform once. For a direction measured between markers, subtract their world positions. For a local pivot, transform as a point. Use the actual rest axes of the imported model. World forward is rarely the direction of a finger.

| Environment | Typical native world axes | Capture advice |
| --- | --- | --- |
| [s&box](https://sbox.game/dev/doc/editor/mcp-server) | RH, +X forward, +Y left, +Z up | Keep native inches or rescale every length and tolerance together |
| [Unity](https://docs.unity3d.com/Manual/QuaternionAndEulerRotationsInUnity.html) | LH, +X right, +Y up, +Z forward | Read final Transform positions after Animator and rig constraints. Keep native XYZ and declare LH |
| [Unreal](https://dev.epicgames.com/documentation/unreal-engine/coordinate-system-and-spaces-in-unreal-engine) | LH, +X forward, +Y right, +Z up | Request world-space socket or bone transforms on the evaluated skeletal mesh. Check missing names first |
| [Godot](https://docs.godotengine.org/en/stable/classes/class_skeleton3d.html) | RH, +Y up, camera looks along −Z | Multiply Skeleton3D global transform by the bone global pose, which is skeleton-relative. Sample after modifiers |
| [Three.js](https://threejs.org/docs/pages/Object3D.html) | RH, normally +Y up | Read world matrices after animation, IK and matrix propagation |
| [Blender](https://docs.blender.org/api/current/bpy.types.PoseBone.html) | RH, +Z up | Pose bone coordinates are in armature space. Use the evaluated object matrix |

For a custom pipeline, verify with an oriented test triangle. Set `space` for the **exported numbers**. An LH engine exporting an already converted RH asset needs RH in the capture. Never also flip the side label.

## s&box

Read the installed model's bone names first. Use the [final world transform overload](https://sbox.game/api/Sandbox.SkinnedModelRenderer/TryGetBoneTransform/) or the equivalent in the project's SDK. In an editor debug helper, call after the final animation update. Example C# fragment:

```csharp
static float[] Point(SkinnedModelRenderer body, string bone)
{
    if (!body.TryGetBoneTransform(bone, out var tx))
        throw new System.InvalidOperationException($"Missing bone {bone}");
    var p = tx.Position;
    return new[] { p.x, p.y, p.z };
}
```

Read each joint once per sample. For missing fingertip bones, transform a calibrated local end offset or read a tip attachment. Export the ordered positions as `points`. Calculate `palm` as the difference between two real surface markers. Use a held object's authored socket as the expected target, independent of the current hand. Capture both the first-person model and world model if both exist.

For [Citizen](https://sbox.game/dev/doc/assets/ready-to-use-assets/citizen-characters), inspect lower-arm twist weights and the animation graph's hand-to-hand IK rules before adding a second controller. Check whether a model-space target has been given a world pose. Use editor MCP screenshots if available. The editor must be running to verify play mode.

## Blender

Copy [blender-map.json](../assets/blender-map.json) and change all names and frame numbers to match the rig. The first entry in each digit chain identifies its actual pivot. A string reads a bone head. An object with `tail` reads a bone tail and one with `object` reads a world marker. Place Back.R and Palm.R opposite one another on the same patch and attach them to a verified surface or calibrated driver. Remove any unavailable optional channels and report the gaps.

```sh
blender -b rig.blend --python-exit-code 1 --python scripts/blender_capture.py -- rig-map.json capture.json
python scripts/check_hand.py capture.json --json
```

The exporter reads the evaluated dependency graph and restores the original time. It never saves the scene. The rest frame must actually contain the open hand. Optional `shoulder`, `elbow`, `pole`, target wrist and contact pad/surface accept point references. Direction fields (`palm`, `thumb_axis`, target axes, contact normal) use a pair of point references in start/end order. Target and active contacts apply to the whole selected range. Split ranges at grip changes.

## JavaScript and Three.js

Import [capture.mjs](../scripts/capture.mjs) from a debug tool. Use existing scene nodes or arrays for landmarks. Pass a Three.js hand node to retain the raw matrix columns. Update all scene roots before sampling. The remaining fields take plain capture JSON.

```js
import { snapshot, arrow } from './scripts/capture.mjs'
// rig contains landmarks, hand, backMarker and palmMarker.
// Run at a verified open rest frame.
scene.updateMatrixWorld(true)
const doc = { version: 1, side: 'right', space: 'RH', rest: snapshot(rig), frames: [] }
// Repeat after all pose updates, using monotonically increasing seconds.
function measure(t) {
  scene.updateMatrixWorld(true)
  const target = { palm: arrow(socket, palmAim), forward: arrow(socket, fingerAim) }
  doc.frames.push(snapshot({ ...rig, t, elbow, target }))
}
// Serialize JSON.stringify(doc) through the project's debug output.
```

The examples are sampling recipes. They do not install runtime hooks. Adapt the stage and bone names to the checked-out project.
