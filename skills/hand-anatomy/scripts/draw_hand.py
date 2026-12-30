"""Orthographic diagnostic views for check_hand. Only numeric capture data is drawn."""
import math


def draw(data, report, index):
    # Import locally to keep the CLI and the Python API both usable.
    from check_hand import sub, dot, norm, scale, unit, cross, reject, EDGES
    frame = data["frames"][index]
    metrics = report["samples"][index+1]
    parity = 1 if data["space"] == "RH" else -1
    target = frame.get("target", {})
    n = unit(target.get("palm", frame.get("palm", metrics["palm_from_points"])), "palm")
    if not target and norm(reject(metrics["forward"], n)) < 0.15:
        n = metrics["palm_from_points"]
    y = unit(reject(target.get("forward", metrics["forward"]), n), "view")
    x = scale(cross(y, n), parity)
    points = frame["points"]
    origin = points[0]
    size = max(math.dist(p, origin) for p in points)
    pos = [sub(p, origin) for p in points]
    observed = unit(frame.get("palm", metrics["palm_from_points"]), "palm")
    palette = ["#d85821", "#057968", "#2b61ad", "#8d4eaa", "#605c55"]
    panels = [("PALM", x), ("THUMB EDGE" if data["side"] == "right" else "LITTLE EDGE", scale(n, -1)),
              ("BACK", scale(x, -1))]
    ink = "#182f3a"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="678" viewBox="0 0 1440 678">',
           '<rect width="1440" height="678" fill="#efece5"/>',
           '<g font-family="DejaVu Sans,sans-serif" fill="#182f3a">']

    def label(xp, yp, value, font=15, color=ink, align="start"):
        out.append(f'<text x="{xp}" y="{yp}" text-anchor="{align}" font-size="{font}" '
                   f'font-weight="bold" fill="{color}">{value}</text>')

    def line(a, b, color, width=5, style=""):
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
                   f'stroke="{color}" stroke-width="{width}" stroke-linecap="round" {style}/>')

    label(32, 46, f'{data["side"].upper()}   /   FRAME {index}', 24)
    basis = "Target" if target else "Observed" if "palm" in frame else "Inferred"
    if not target and norm(reject(metrics["forward"], observed)) < 0.15:
        basis = "Inferred"
    label(1408, 44, basis + " axes   /   wrist centered   /   orthographic", 17, align="end")
    allv = pos + [scale(observed, 0.32*size), scale(n, 0.32*size)]
    extent = max(max(dot(v, h) for v in allv) - min(dot(v, h) for v in allv) for h in (x, y, n))
    zoom = 370 / extent
    for panel, (title, h) in enumerate(panels):
        start = 22 + 471*panel
        out.append(f'<rect x="{start}" y="73" width="454" height="475" rx="14" fill="#fffefb"/>')
        label(start+20, 109, title, 17)
        cx = start+227-zoom*(max(dot(v,h) for v in allv)+min(dot(v,h) for v in allv))/2
        cy = 331+zoom*(max(dot(v,y) for v in allv)+min(dot(v,y) for v in allv))/2

        def project(p):
            return cx + zoom*dot(p,h), cy - zoom*dot(p,y)

        def colour(j):
            return palette[(j-1)//4] if j else ink

        line((cx, 128), (cx, 526), "#d8dfe1", 1)
        line((start+18, cy), (start+436, cy), "#d8dfe1", 1)
        uv = [project(v) for v in pos]
        for j in (5, 9, 13):
            line(uv[j], uv[j+4], "#c2cdcf", 4)
        for a, b in EDGES:
            line(uv[a], uv[b], colour(b), 5)
        for j, (px, py) in enumerate(uv):
            if any(math.dist((px, py), v) < 23 for k, v in enumerate(uv) if j != k):
                out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{colour(j)}" '
                           'stroke="white" stroke-width="1"/>')
                continue
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="11" fill="{colour(j)}" '
                       'stroke="#fffefb" stroke-width="1.5"/>')
            label(round(px, 1), round(py+4, 1), j, 11, "white", "middle")
        if target:
            line(uv[0], project(allv[-1]), ink, 4)
        line(uv[0], project(allv[-2]), "#ff5a37", 3, 'stroke-dasharray="5 6"')
    for j, name in enumerate(("Thumb", "Index", "Middle", "Ring", "Little")):
        label(34+j*138, 591, name, 18, palette[j])
    normal = "Palm marker" if "palm" in frame else "Inferred palm"
    label(865, 591, "– –   " + normal, 16, "#c94427")
    if target:
        label(1156, 591, "━━   Expected palm", 16)
    flags = [i["code"] + " " + i["at"] for i in report["issues"] if i["frame"] in (-1, index)]
    msg = "   /   ".join(flags[:3]) or "No flags in this sample. Review the mesh and remaining coverage."
    label(34, 643, msg + (f"   + {len(flags)-3} more" if len(flags)>3 else ""), 16)
    return "\n".join(out + ["</g></svg>"])
