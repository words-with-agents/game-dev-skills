"""Regression cases for both sides, frame conventions, anatomy and CLI output."""
import copy
import json
import math
import random
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "skills" / "hand-anatomy"
sys.path.insert(0, str(SKILL / "scripts"))
from check_hand import Invalid, add, angle, check, cross, dot, norm, scale, sub, unit


def load(name):
    return json.loads((SKILL / "assets/examples" / (name + ".json")).read_text())


def mapped(doc, transform, offset, handedness=1):
    """Change origin or coordinates for an entire capture."""
    if handedness == -1:
        doc["space"] = "LH" if doc["space"] == "RH" else "RH"

    def point(v):
        return list(add(transform(v), offset))

    for f in [doc["rest"], *doc["frames"]]:
        f["points"] = list(map(point, f["points"]))
        for key in ("elbow", "shoulder", "pole"):
            if key in f:
                f[key] = point(f[key])
        f["palm"] = list(transform(f["palm"]))
        f["basis"] = [list(transform(b)) for b in f["basis"]]
        if handedness == -1:
            f["basis"][2] = list(scale(f["basis"][2], -1))
        if "thumb_axis" in f:
            f["thumb_axis"] = list(scale(transform(f["thumb_axis"]), handedness))
        if "target" in f:
            tg = f["target"]
            for key in ("palm", "forward"):
                tg[key] = list(transform(tg[key]))
            tg["wrist"] = point(tg["wrist"])
        for c in f.get("contacts", []):
            c["normal"] = list(transform(c["normal"]))
            c["pad"] = point(c["pad"])
            c["surface"] = point(c["surface"])
    return doc


def flags(data):
    return {i["code"] for i in check(data)["issues"]}


class HandTests(unittest.TestCase):
    def setUp(self):
        self.data = load("right")
        self.frame = self.data["frames"][0]
        self.points = self.frame["points"]

    def test_both_approved_examples(self):
        for name in ("left", "right"):
            report = check(load(name))
            self.assertEqual(report["status"], "pass")
            metrics = report["samples"][1]["metrics"]
            self.assertAlmostEqual(metrics["index_pip"], 41, places=3)
            self.assertAlmostEqual(metrics["ring_dip"], 24, places=3)

    def test_flip_is_not_a_reflection(self):
        bad = load("flipped")
        self.assertEqual(flags(bad), {"PALM_TARGET", "GAP", "SLIDE", "POSE_JUMP"})
        self.assertEqual({i["frame"] for i in check(bad)["issues"]}, {1})

    def test_100_rigid_changes_of_frame(self):
        rng = random.Random(731)
        for i in range(100):
            axis = unit([rng.uniform(-1, 1) for _ in range(3)], "rotation")
            c = math.cos(i)
            s = math.sin(i)

            def rotate(v):
                return add(add(scale(v, c), scale(cross(axis, v), s)), scale(axis, (1-c)*dot(axis, v)))

            d = mapped(load(("left", "right")[i % 2]), rotate, [i*3, 5, -127])
            self.assertEqual(check(d)["status"], "pass")

    def test_native_lh(self):
        for name in ("left", "right", "flipped"):
            d = load(name)
            old = check(d)
            new = check(mapped(d, lambda v: [v[0], v[1], -v[2]], [1, 2, 3], -1))
            self.assertEqual(old["status"], new["status"])
            self.assertEqual(old["issues"], new["issues"])
            self.assertEqual(old["samples"][-1]["metrics"], new["samples"][-1]["metrics"])

    def test_delta_preserves_lengths_and_hits_target(self):
        for parity in (1, -1):
            d = mapped(load("flipped"), lambda v: [v[0], v[1], v[2]*parity], [54, 7, -13], parity)
            frame = d["frames"][1]
            frame["target"]["wrist"][1] -= 2
            sample = check(d)["samples"][-1]
            R = sample["grip_delta"]["rotation_rows"]
            shift = sample["grip_delta"]["translation"]
            self.assertAlmostEqual(dot(cross(*R[:2]), R[2]), 1.0)

            def rot(p):
                return [dot(row, p) for row in R]

            self.assertLess(angle(rot(frame["palm"]), frame["target"]["palm"]), 1e-6)
            self.assertLess(angle(rot(sample["forward"]), frame["target"]["forward"]), 1e-6)
            wrist = add(rot(frame["points"][0]), shift)
            self.assertLess(math.dist(wrist, frame["target"]["wrist"]), 1e-6)
            v = sub(frame["points"][8], frame["points"][0])
            self.assertAlmostEqual(norm(rot(v)), norm(v))

    def test_mirror(self):
        for p in self.points:
            p[0] *= -1
        self.frame["basis"][0][0] = -1
        self.assertIn("SIDE_MISMATCH", flags(self.data))
        self.assertIn("REFLECTED_BASIS", flags(self.data))
        self.assertNotIn("grip_delta", check(self.data)["samples"][1])

    def test_bad_rest(self):
        self.data["rest"]["points"][1][0] *= -1
        self.assertIn("THUMB_SIDE", flags(self.data))
        self.assertNotIn("grip_delta", check(self.data)["samples"][1])

    def test_knuckle_order(self):
        self.points[9], self.points[13] = self.points[13], self.points[9]
        self.assertIn("KNUCKLE_ORDER", flags(self.data))

    def test_stretched(self):
        self.points[8][1] += 5
        self.assertIn("LENGTH", flags(self.data))
        self.assertNotIn("grip_delta", check(self.data)["samples"][1])

    def test_reverse_pip_without_stretch(self):
        for j in (7, 8):
            x, y, z = sub(self.points[j], self.points[6])
            self.points[j] = list(add(self.points[6], [x, z, -y]))
        self.assertEqual(flags(self.data), {"CURL"})
        self.assertEqual(check(self.data)["issues"][0]["at"], "index_pip")

    def test_sideways(self):
        self.points[8] = list(add(self.points[7], [18, 0, 0]))
        self.assertIn("HINGE_DRIFT", flags(self.data))

    def test_thumb(self):
        self.points[4] = list(add(self.points[3], [0, 0, -19]))
        self.assertIn("THUMB_REVERSE", flags(self.data))
        self.points[4] = list(self.points[2])
        self.assertIn("THUMB_BEND", flags(self.data))

    def test_wrist(self):
        self.frame["elbow"] = [0, 245, 0]
        self.assertIn("WRIST_BEND", flags(self.data))

    def test_reach(self):
        self.frame["target"]["wrist"] = [1000, 10, 0]
        self.assertEqual(flags(self.data), {"WRIST_TARGET", "UNREACHABLE"})
        self.assertNotIn("grip_delta", check(self.data)["samples"][1])

    def test_elbow(self):
        self.frame["pole"] = self.frame["shoulder"]
        self.assertIn("pole_singular", check(self.data)["gaps"])
        self.frame["pole"] = [200, -245, -200]
        self.assertIn("ELBOW_POLE", flags(self.data))

    def test_shear(self):
        self.frame["basis"][0] = [1, 1, 0]
        self.assertIn("SHEARED_BASIS", flags(self.data))

    def test_contact_sign_and_slide(self):
        contact = self.frame["contacts"][0]
        for pad, expected in (([60,74,16], "GAP"), ([65,74,20], "SLIDE"), ([60,74,24], "PENETRATION")):
            contact["pad"] = pad
            self.assertEqual(flags(self.data), {expected})
        contact["pad"] = [60,74,22]
        self.assertEqual(flags(self.data), set())

    def test_contact_landmark(self):
        c = self.frame["contacts"][0]
        c["pad"][2] = 28
        self.assertEqual(check(self.data)["issues"][0]["at"], "contact[0]/P3")
        c["landmark"] = 21
        with self.assertRaises(Invalid):
            check(self.data)

    def test_axis_fault_keeps_other_diagnostics(self):
        self.frame["thumb_axis"] = list(sub(self.points[4], self.points[3]))
        self.frame["palm"] = [0,0,-1]
        self.assertTrue({"THUMB_AXIS", "SIDE_MISMATCH"}.issubset(flags(self.data)))

    def test_partial(self):
        del self.frame["palm"]
        report = check(self.data)
        self.assertEqual(report["status"], "partial")
        self.assertEqual(report["gaps"]["independent_palm"], [0])
        self.assertNotIn("grip_delta", report["samples"][1])

    def test_threshold_override(self):
        self.data["limits"] = {"pip": [-10, 45]}
        self.assertEqual(flags(self.data), {"CURL"})

    def test_reject_invalid_geometry(self):
        for v in ([0, 0, 0], [1, True, 0], [1, math.nan, 0], [0, 1], "wrong", [0, 0, 1e16]):
            self.frame["palm"] = v
            with self.assertRaises(Invalid):
                check(self.data)

    def test_degenerate_triangles(self):
        self.points[17] = list(self.points[5])
        with self.assertRaises(Invalid):
            check(self.data)
        self.points[17] = [0,0,0]
        with self.assertRaises(Invalid):
            check(self.data)

    def test_time_and_schema(self):
        self.data["frames"].append(copy.deepcopy(self.frame))
        with self.assertRaises(Invalid):
            check(self.data)
        self.data["frames"].pop()
        for bad in ({"frames": []}, {"side": "R"}, {"version": True}, {"extra": []},
                    {"space": "X"}, {"limits": {"mcp": [1, -1]}}, {"limits": {"oops": 1}}):
            with self.assertRaises(Invalid):
                check({**self.data, **bad})

    def test_command_line(self):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "drawing.svg"
            src = Path(folder) / "input.json"

            def run(expected, *args):
                result = subprocess.run([sys.executable, str(SKILL/"scripts/check_hand.py"),
                                         str(src), "--json", *args], text=True, capture_output=True)
                self.assertEqual(result.returncode, expected, result.stderr)
                return json.loads(result.stdout)["status"]

            src.write_text(json.dumps(self.data))
            self.assertEqual(run(0, "--strict", "--svg", dest), "pass")
            ET.parse(dest)
            self.assertEqual(run(2, "--svg", dest), "invalid")
            del self.frame["elbow"], self.frame["shoulder"], self.frame["pole"]
            src.write_text(json.dumps(self.data))
            self.assertEqual(run(3, "--strict"), "partial")
            self.assertEqual(run(0), "partial")
            src.write_text(json.dumps(load("flipped")))
            self.assertEqual(run(1), "fail")
            src.write_text('{"side":"right","side":"left"}')
            self.assertEqual(run(2), "invalid")


if __name__ == "__main__":
    unittest.main()
