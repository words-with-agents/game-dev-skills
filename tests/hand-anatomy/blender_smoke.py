"""Run in a factory-startup Blender process. No scene is saved."""
import json
import sys
from pathlib import Path

import bpy

root = Path(__file__).resolve().parents[2] / "skills" / "hand-anatomy"
sys.path.insert(0, str(root / "scripts"))
from blender_capture import capture
from check_hand import check

config = json.loads((root / "assets/blender-map.json").read_text())
ref = json.loads((root / "assets/examples/right.json").read_text())["rest"]
rig = bpy.data.armatures.new("Bones")
obj = bpy.data.objects.new("Rig", rig)
scene = bpy.context.scene
scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
bpy.ops.object.mode_set(mode="EDIT")
coords = ref["points"]
for j, spec in enumerate(config["landmarks"]):
    if isinstance(spec, str):
        bone = rig.edit_bones.new(spec)
        bone.head, bone.tail = coords[j], coords[j + 1 if j else 9]
bone = rig.edit_bones.new("Forearm.R")
bone.head, bone.tail = ref["elbow"], coords[0]
bpy.ops.object.mode_set(mode="OBJECT")
for name, z in [("Back.R", -5), ("Palm.R", 5)]:
    marker = bpy.data.objects.new(name, None)
    scene.collection.objects.link(marker)
    marker.location.z = z
obj.location.x = 34
scene.frame_set(9, subframe=0.25)
doc = capture(config)
assert len(doc["frames"]) == 2 and doc["rest"]["points"][0] == [34, 0, 0]
assert check(doc)["status"] == "partial" and not check(doc)["issues"]
assert scene.frame_current == 9 and scene.frame_subframe == 0.25
print("Blender export OK")
