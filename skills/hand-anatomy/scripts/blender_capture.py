"""Export evaluated Blender bones and markers. Run inside Blender with --python."""
import json
import sys
from pathlib import Path

import bpy


def capture(config):
    scene = bpy.context.scene
    original = scene.frame_current, scene.frame_subframe
    rig = bpy.data.objects[config["armature"]]
    if rig.type != "ARMATURE" or len(config["landmarks"]) != 21:
        raise ValueError("Expected an armature and 21 landmarks")
    frames = config["frames"]
    if not frames or any(type(f) is not int for f in [config["rest_frame"], *frames]):
        raise ValueError("Use integer frame numbers")
    if any(b <= a for a, b in zip(frames, frames[1:])):
        raise ValueError("Capture frames in strictly increasing order")
    fps = scene.render.fps / scene.render.fps_base

    def sample(number, rest=False):
        scene.frame_set(number)
        deps = bpy.context.evaluated_depsgraph_get()
        armature = rig.evaluated_get(deps)
        bones = armature.pose.bones

        def point(ref):
            if isinstance(ref, str):
                return armature.matrix_world @ bones[ref].head
            if set(ref) == {"tail"}:
                return armature.matrix_world @ bones[ref["tail"]].tail
            if set(ref) == {"object"}:
                obj = bpy.data.objects[ref["object"]].evaluated_get(deps)
                return obj.matrix_world.translation.copy()
            raise ValueError(f"Unknown landmark {ref!r}")

        def arrow(refs):
            a, b = refs
            delta = point(b) - point(a)
            if delta.length < 1e-10:
                raise ValueError("Coincident direction markers")
            return list(delta.normalized())

        xyz = [list(point(ref)) for ref in config["landmarks"]]
        hand = armature.matrix_world @ bones[config["hand"]].matrix
        doc = {"points": xyz, "basis": [list(c) for c in hand.to_3x3().col]}
        if "palm" in config:
            doc["palm"] = arrow(config["palm"])
        if "shoulder" in config or not rest:
            for name in ("elbow", "shoulder"):
                if name in config:
                    doc[name] = list(point(config[name]))
        if rest:
            return doc
        doc["t"] = (number - frames[0]) / fps
        if "pole" in config:
            doc["pole"] = list(point(config["pole"]))
        if "thumb_axis" in config:
            doc["thumb_axis"] = arrow(config["thumb_axis"])
        if "target" in config:
            spec = config["target"]
            doc["target"] = {key: arrow(spec[key]) for key in ("palm", "forward")}
            if "wrist" in spec:
                doc["target"].update(wrist=list(point(spec["wrist"])), tolerance=spec["tolerance"])
        if "contacts" in config:
            doc["contacts"] = [
                dict(pad=list(point(c["pad"])), surface=list(point(c["surface"])),
                     normal=arrow(c["normal"]), tolerance=c["tolerance"],
                     **({"landmark": c["landmark"]} if "landmark" in c else {}))
                for c in config["contacts"]]
        return doc

    try:
        return {"version": 1, "side": config["side"], "space": "RH",
                "rest": sample(config["rest_frame"], True),
                "frames": [sample(n) for n in frames]}
    finally:
        scene.frame_set(original[0], subframe=original[1])


if __name__ == "__main__":
    config_path, output_path = map(Path, sys.argv[sys.argv.index("--") + 1:])
    document = capture(json.loads(config_path.read_text(encoding="utf-8-sig")))
    with output_path.open("x", encoding="utf-8") as file:
        json.dump(document, file, allow_nan=False, indent=2)
