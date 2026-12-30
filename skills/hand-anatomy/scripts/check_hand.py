#!/usr/bin/env python3
"""Check one anatomical hand per capture. Python 3.10+, standard library."""
import argparse
import json
import math
import sys
from pathlib import Path

# Tuning values for ordinary game poses, in degrees unless specified.
LIMITS = {
    "length_ratio": 0.06, "normal": 30, "aim": 25, "wrist": 85,
    "spread": 42, "hinge_drift": 25, "thumb_mcp": 90, "thumb_ip": 100,
    "mcp": [-45, 105], "pip": [-15, 125], "dip": [-30, 95],
    "speed": 1350, "jump_floor": 45, "pole": 65, "thumb_reverse": 30,
}
DIGITS = ("thumb", "index", "middle", "ring", "little")
BASES = (1, 5, 9, 13, 17)
EDGES = [(0 if i in BASES else i - 1, i) for i in range(1, 21)]
EPS = 1e-10


class Invalid(ValueError):
    """The input cannot be measured without guessing."""


def require(test, message):
    if not test:
        raise Invalid(message)


def keys(obj, allowed, where):
    require(isinstance(obj, dict), f"{where} must be an object")
    extra = set(obj) - set(allowed.split())
    require(not extra, f"{where}: unknown fields {sorted(extra)}")


def number(x, where):
    require(type(x) in (float, int) and math.isfinite(x) and abs(x) <= 1e15,
            f"{where} must be a finite number of magnitude <= 1e15")
    return x


def vector(v, where):
    require(isinstance(v, list) and len(v) == 3, f"{where} needs [x,y,z]")
    return tuple(number(x, where) for x in v)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def scale(a, k):
    return tuple(x * k for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return (y*w - z*v, z*u - x*w, x*v - y*u)


def norm(a):
    return math.hypot(*a)


def unit(a, where):
    length = norm(a)
    require(length > EPS, f"{where}: zero-length or degenerate vector")
    return scale(a, 1 / length)


def angle(u, v):
    return math.degrees(math.atan2(norm(cross(u, v)), dot(u, v)))


def reject(v, axis):
    return sub(v, scale(axis, dot(v, axis)))


def limits_for(raw):
    keys(raw, " ".join(LIMITS), "limits")
    for key, value in raw.items():
        if isinstance(LIMITS[key], list):
            require(isinstance(value, list) and len(value) == 2, key + " needs [min,max]")
            lo, hi = [number(v, key) for v in value]
            require(-180 <= lo < hi <= 180, "invalid " + key + " interval")
        else:
            cap = 1 if key == "length_ratio" else 1e15 if key == "speed" else 180
            require(0 <= number(value, key) <= cap, "invalid limit " + key)
    return {**LIMITS, **raw}


def fit_grip(normal, forward, wrist, target_normal, target_forward, target_wrist):
    """Align two orthonormal frames in the ORIGINAL coordinates, with no scaling."""
    def axes(n, f):
        # Prioritize the measured palm. Re-orthogonalize the longitudinal axis.
        y = unit(reject(f, n), "grip.forward")
        return (cross(y, n), y, n)

    source = axes(normal, forward)
    dest = axes(target_normal, target_forward)
    # D * S^T, where axes are columns. No arbitrary Euler sign choices.
    rows = [[dot(a, b) for b in zip(*source)] for a in zip(*dest)]
    delta = sub(target_wrist, [dot(r, wrist) for r in rows])
    return {"rotation_rows": rows, "translation": list(delta)}


def check(data):
    keys(data, "version side space rest frames limits", "capture")
    require(type(data.get("version")) is int and data["version"] == 1, "expected version 1")
    side, space = data.get("side"), data.get("space")
    require(side in ("right", "left"), "side must be right or left")
    require(space in ("RH", "LH"), "space must be RH or LH")
    sign = 1 if side == "right" else -1
    parity = 1 if space == "RH" else -1
    limits = limits_for(data.get("limits", {}))
    frames = data.get("frames")
    require(isinstance(frames, list) and frames, "frames must be a non-empty array")
    result = {"side": side, "space": space, "samples": [], "issues": [], "gaps": {}}
    previous = None

    def change(v):
        return (v[0], v[1], parity * v[2])

    def vec(raw, name):
        return change(vector(raw, location + "." + name))

    def direction(raw, name):
        return unit(vec(raw, name), location + "." + name)

    def issue(code, joint, value, limit):
        result["issues"].append({"frame": index, "code": code, "at": joint,
                                 "value": round(value, 6), "limit": limit})

    def gap(name):
        result["gaps"].setdefault(name, []).append(index)

    def upper(code, at, value, key):
        if value > limits[key] + 1e-7:
            issue(code, at, value, limits[key])

    for index, frame in enumerate([data.get("rest"), *frames], start=-1):
        start = len(result["issues"])
        rest = index == -1
        location = "rest" if rest else f"frames[{index}]"
        keys(frame, "points palm basis elbow shoulder" if rest else
             "points palm basis elbow shoulder pole target contacts t thumb_axis", location)
        if not rest:
            t = number(frame.get("t", 0) if len(frames) == 1 else frame.get("t"), location + ".t")
            require(previous is None or t > previous[0], location + ": t must increase")
        raw = frame.get("points")
        require(isinstance(raw, list) and len(raw) == 21, location + " needs 21 points")
        p = [vec(v, f"points[{j}]") for j, v in enumerate(raw)]
        lengths = [norm(sub(p[b], p[a])) for a, b in EDGES]
        for (a, b), length in zip(EDGES, lengths):
            require(length > EPS, f"{location}: collapsed segment {a}-{b}")
        radial = unit(sub(p[5], p[0]), location)
        ulnar = unit(sub(p[17], p[0]), location)
        raw_normal = cross(radial, ulnar)
        require(norm(raw_normal) > 0.08, location + ": unreliable palm triangle 0,5,17")
        palm = scale(unit(raw_normal, location), sign)
        forward = unit(add(radial, ulnar), location)
        across = unit(sub(radial, ulnar), location)  # little to index
        width = norm(sub(p[5], p[17]))
        metrics = {}
        sample = {"frame": index, "metrics": metrics,
                  "palm_from_points": list(change(palm)), "forward": list(change(forward))}
        result["samples"].append(sample)
        # Independent skin/rig marker is essential for a true side test.
        if "palm" in frame:
            observed = direction(frame["palm"], "palm")
            mismatch = angle(palm, observed)
            metrics["palm_error"] = mismatch
            upper("SIDE_MISMATCH" if mismatch > 90 else "PALM_AXIS",
                  "palm", mismatch, "normal")
        else:
            gap("independent_palm")
            observed = palm
        if "basis" in frame:
            matrix = frame["basis"]
            require(isinstance(matrix, list) and len(matrix) == 3, location + ": expected 3 columns")
            # Matrix maps local to world WITHIN the original coordinate convention.
            axes = [unit(vector(v, location + ".basis"), location + ".basis") for v in matrix]
            det = dot(cross(axes[0], axes[1]), axes[2])
            metrics["basis_det"] = det
            if det < 0:
                issue("REFLECTED_BASIS", "hand", det, 0)
            if abs(det) < 0.98:
                issue("SHEARED_BASIS", "hand", abs(det), 0.98)
        else:
            gap("basis")
        # A monotone knuckle row catches many exporter mistakes before angle tests.
        for a in (5, 9, 13):
            order = dot(sub(p[a], p[a + 4]), across) / width
            if order <= 0:
                issue("KNUCKLE_ORDER", f"{a}-{a+4}", order, 0)
        arm = None
        if "shoulder" in frame or "pole" in frame:
            shoulder = vec(frame.get("shoulder"), "shoulder")
            elbow = vec(frame.get("elbow"), "elbow")
            arm = [norm(sub(shoulder, elbow)), norm(sub(p[0], elbow))]
            require(min(arm) > EPS, location + ": collapsed arm bone")
        if rest:
            if "elbow" in frame:
                require(arm is not None, "rest arm needs shoulder and elbow together")
            ref_arm = arm
            reference = lengths
            for j in (1, 2):
                offset = dot(sub(p[j], p[0]), across) / width
                if offset <= 0:
                    issue("THUMB_SIDE", str(j), offset, 0)
            rest_count = len(result["issues"])
            continue

        sample["t"] = t
        for (a, b), length, baseline in zip(EDGES, lengths, reference):
            delta = abs(length / baseline - 1)
            metrics[f"length_{a}_{b}"] = delta
            upper("LENGTH", f"{a}-{b}", delta, "length_ratio")
        if "elbow" in frame:
            forearm = unit(sub(p[0], vec(frame["elbow"], "elbow")), location + ".forearm")
            metrics["wrist"] = angle(forearm, forward)
            upper("WRIST_BEND", "wrist", metrics["wrist"], "wrist")
        else:
            gap("elbow")
        if arm and ref_arm:
            for name, length, baseline in zip(("upper_arm", "forearm"), arm, ref_arm):
                metrics["length_" + name] = abs(length / baseline - 1)
                upper("LENGTH", name, metrics["length_" + name], "length_ratio")
        elif arm or ref_arm:
            gap("arm_reference")
        if "pole" in frame:
            # Pole is a world position, not a local direction.
            axis = unit(sub(p[0], shoulder), location + ".shoulder_to_wrist")
            actual = reject(sub(elbow, shoulder), axis)
            wanted = reject(sub(vec(frame["pole"], "pole"), shoulder), axis)
            if min(norm(actual), norm(wanted)) < 0.015 * sum(arm):
                gap("pole_singular")
            else:
                metrics["pole"] = angle(actual, wanted)
                upper("ELBOW_POLE", "elbow", metrics["pole"], "pole")
        elif arm:
            gap("pole")
        if "target" in frame:
            target = frame["target"]
            keys(target, "palm forward wrist tolerance", location + ".target")
            tp = direction(target.get("palm"), "target.palm")
            tf = direction(target.get("forward"), "target.forward")
            require(abs(dot(tp, tf)) < 0.1, location + ": target axes must be perpendicular")
            metrics["target_palm"] = angle(observed, tp)
            metrics["target_forward"] = angle(forward, tf)
            upper("PALM_TARGET", "palm", metrics["target_palm"], "aim")
            upper("FINGER_TARGET", "forward", metrics["target_forward"], "aim")
            if "wrist" in target or "tolerance" in target:
                tol = number(target.get("tolerance"), "target.tolerance")
                require(tol >= 0, "negative wrist tolerance")
                tw = vec(target.get("wrist"), "target.wrist")
                distance = norm(sub(p[0], tw))
                if arm and ref_arm:
                    reach = norm(sub(tw, shoulder))
                    miss = max(reach - sum(ref_arm), abs(ref_arm[0] - ref_arm[1]) - reach)
                    if miss > tol + EPS:
                        issue("UNREACHABLE", "target.wrist", miss, tol)
                metrics["wrist_distance"] = distance
                if distance > tol + EPS:
                    issue("WRIST_TARGET", "wrist", distance, tol)
            else:
                tw = p[0]
                gap("target_wrist")
            unsafe = {"SIDE_MISMATCH", "PALM_AXIS", "KNUCKLE_ORDER", "THUMB_SIDE",
                      "REFLECTED_BASIS", "SHEARED_BASIS", "LENGTH", "UNREACHABLE"}
            if ("palm" in frame and "palm" in data["rest"]
                    and abs(dot(observed, forward)) < 0.98
                    and not any(i["code"] in unsafe for i in result["issues"][:rest_count])
                    and not any(i["code"] in unsafe for i in result["issues"][start:])):
                sample["grip_delta"] = fit_grip(*map(change, (observed, forward, p[0], tp, tf, tw)))
        else:
            gap("target")
        contacts = frame.get("contacts", [])
        require(isinstance(contacts, list), location + ": contacts must be an array")
        if not contacts:
            gap("contacts")
        for j, c in enumerate(contacts):
            keys(c, "pad surface normal tolerance landmark", location + ".contact")
            contact = f"contact[{j}]"
            if "landmark" in c:
                label = c["landmark"]
                require(type(label) is int and 0 <= label < 21, "contact.landmark must be 0..20")
                contact += f"/P{label}"
            offset = sub(vec(c.get("pad"), "pad"), vec(c.get("surface"), "surface"))
            out = direction(c.get("normal"), "normal")
            tol = number(c.get("tolerance"), "contact.tolerance")
            require(tol >= 0, "negative contact tolerance")
            error = dot(offset, out)
            slide = norm(reject(offset, out))
            metrics[f"contact_{j}_normal"] = error
            metrics[f"contact_{j}_slide"] = slide
            if abs(error) > tol + EPS:
                issue("GAP" if error > 0 else "PENETRATION", contact, error, tol)
            if slide > tol + EPS:
                issue("SLIDE", contact, slide, tol)

        for name, base in zip(DIGITS, BASES):
            bones = [unit(sub(p[i+1], p[i]), location) for i in range(base, base+3)]
            if name == "thumb":
                for k, joint in enumerate(("thumb_mcp", "thumb_ip")):
                    bend = angle(bones[k], bones[k+1])
                    metrics[joint] = bend
                    upper("THUMB_BEND", joint, bend, joint)
                if "thumb_axis" in frame:
                    axis = direction(frame["thumb_axis"], "thumb_axis")
                    alignment = max(abs(dot(axis, b)) for b in bones[1:])
                    if alignment >= 0.95:
                        issue("THUMB_AXIS", "thumb_ip", alignment, 0.95)
                        gap("thumb_ip_signed")
                        continue
                    # An oriented axis is axial (parity matters).
                    signed = parity * dot(axis, cross(bones[1], bones[2]))
                    signed_bend = math.degrees(math.atan2(signed,
                        dot(reject(bones[1], axis), reject(bones[2], axis))))
                    metrics["thumb_ip_signed"] = signed_bend
                    if signed_bend < -limits["thumb_reverse"]:
                        issue("THUMB_REVERSE", "thumb_ip", signed_bend, -limits["thumb_reverse"])
                else:
                    gap("thumb_axis")
                continue
            # Infer the curl plane from the proximal segment where observable.
            # Near 90 degrees of flexion, spread becomes ambiguous. Use the palm
            # ray as a fallback and flag that approximation explicitly.
            base_ray = unit(reject(sub(p[base], p[0]), palm), location + "." + name)
            flat = reject(bones[0], palm)
            if norm(flat) < 0.25 or dot(flat, base_ray) < 0:
                ray = base_ray
                gap(name + "_spread")
            else:
                ray = unit(flat, name)
                spread = angle(ray, base_ray)
                metrics[name + "_spread"] = spread
                upper("SPREAD", name, spread, "spread")
            hinge = unit(cross(ray, palm), name)
            for a, b, joint in zip([ray, *bones[:2]], bones, ("mcp", "pip", "dip")):
                label = name + "_" + joint
                drift = math.degrees(math.asin(min(1, abs(dot(b, hinge)))))
                metrics[label + "_drift"] = drift
                upper("HINGE_DRIFT", label, drift, "hinge_drift")
                u, v = reject(a, hinge), reject(b, hinge)
                if min(norm(u), norm(v)) < 0.1:
                    gap(label + "_curl")
                    continue
                flex = math.degrees(math.atan2(dot(hinge, cross(u, v)), dot(u, v)))
                metrics[label] = flex
                lo, hi = limits[joint]
                if not lo - 1e-7 <= flex <= hi + 1e-7:
                    issue("CURL", label, flex, [lo, hi])
        if previous is not None:
            dt = t - previous[0]
            for label, now, then in (("palm", observed, previous[1]), ("forward", forward, previous[2])):
                arc = angle(now, then)
                metrics[label + "_step"] = arc
                if arc > limits["jump_floor"] and dt * limits["speed"] < arc:
                    issue("POSE_JUMP", label, arc, max(limits["jump_floor"], dt * limits["speed"]))
        previous = (t, observed, forward)
        for key in metrics:
            metrics[key] = round(metrics[key], 6)
    result["status"] = "fail" if result["issues"] else "partial" if result["gaps"] else "pass"
    return result


def unique(pairs):
    mapping = {}
    for key, value in pairs:
        require(key not in mapping, f"duplicate field {key}")
        mapping[key] = value
    return mapping


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path, help="v1 hand JSON")
    parser.add_argument("--json", action="store_true", help="machine-readable measurements")
    parser.add_argument("--strict", action="store_true", help="return 3 for missing evidence")
    parser.add_argument("--svg", type=Path, help="draw one sample as an orthographic SVG")
    parser.add_argument("--frame", type=int, default=0, help="sample to draw, zero-based")
    args = parser.parse_args()
    try:
        data = json.loads(args.capture.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        report = check(data)
        if args.svg:
            from draw_hand import draw
            require(0 <= args.frame < len(data["frames"]), "invalid --frame")
            require(args.svg.suffix.lower() == ".svg" and not args.svg.exists(),
                    "--svg needs a new .svg path")
            svg = draw(data, report, args.frame)
            with args.svg.open("x", encoding="utf-8") as file:
                file.write(svg)
    except (ValueError, OSError, OverflowError, RecursionError) as error:
        if args.json:
            print(json.dumps({"status": "invalid", "error": str(error)}))
        else:
            print("INVALID:", error, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2, allow_nan=False))
    else:
        print(report["status"].upper(), report["side"], len(report["samples"])-1, "frame(s)")
        for i in report["issues"]:
            print("  {frame}: {code} at {at} = {value} (limit {limit})".format(**i))
        for name, frames in report["gaps"].items():
            print(f"  Unchecked {name} in {len(frames)} sample(s)")
    if report["issues"]:
        return 1
    return 3 if args.strict and report["gaps"] else 0


if __name__ == "__main__":
    sys.exit(main())
