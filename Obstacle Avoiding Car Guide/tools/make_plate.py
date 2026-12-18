# Obstacle-avoiding car | New Mansoura University
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
"""Cut file for the car's plate and its 4 motor holders, in 3 mm acrylic.

    python tools/make_plate.py        (run from the guide folder)

The plate copies the common store plate of the 2WD robot car kit: same outline
(210 x 150 mm: shallow rear arc, half-ellipse wing), same holes and slots. The maker
never published a drawing, so it was measured pixel by pixel from top-view product
photos of the plate: a clear one, square to the camera, for every size and position,
and a coloured one to cross-check. Curves were fitted to the traced edges.

Writes, in cutting/:
  obstacle_car_plate.dxf        for the laser or CNC: layers CUT and ENGRAVE, millimetres
  obstacle_car_plate_1to1.pdf   print at 100 % on A4 for the paper test
  obstacle_car_plate.png        picture for the guide
It checks the geometry first and stops if anything is too thin, overlaps, or would
not hold the motor or clear the wheel.

Axes: x forward from the rear tip of the plate, y to the car's left, millimetres.
"""
import math
import os

import ezdxf
import matplotlib
from ezdxf import path as ezpath
from ezdxf.addons import text2path
from ezdxf.enums import TextEntityAlignment
from ezdxf.fonts import fonts
from ezdxf.math import Matrix44, bulge_to_arc
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

NAME = "Marrwan Gamal Danewar"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "cutting")
DXF, PDF, PNG = (os.path.join(OUT, "obstacle_car_plate" + s) for s in (".dxf", "_1to1.pdf", ".png"))

T = 3.0          # acrylic thickness
WEB = 2.0        # thinnest acrylic between a cut and an edge or another cut (the factory plate has 2 mm webs)

# ---- outline (measured) ----
HALF_W = 50.0                                  # body: 100 mm wide
REAR_R, REAR_FILLET = 147.0, 10.0              # rear: shallow arc through x = 0, rounded into the sides
WING_X, WING_A, WING_B = 174.5, 35.5, 75.0     # wing: half-ellipse from x = 174.5, 150 mm wide

# ---- motor and its 2 holders (TT motor, DAGU DG01D drawing) ----
MOTOR_T, MOTOR_H, MOTOR_L = 18.8, 22.5, 64.2   # thickness (along y), height, length with can
HOLDER_X = 110.5              # inner holder slot and edge notch line up here
SLOT_Y, SLOT_L, SLOT_W = 28.1, 11.0, 3.3       # inner holder slot
NOTCH = (104.3, 116.7, 1.3)   # outer holder sits in this edge notch: from x, to x, depth
SHAFT_X = HOLDER_X + 20.6     # bolt holes are 20.6 mm behind the shaft
GAP = 1.0                     # motor top to plate bottom: room for the nut
STEM_W, STEM_H = 9.6, 29.0    # holder part below the plate top
BAR_W, BAR_H = 16.0, 4.5      # holder part above the plate: rests on it
HOLE_DEPTH = (T + GAP + 2.5, T + GAP + 2.5 + 17.5)   # bolt holes below the plate top, 17.5 apart
M3 = 3.4
WHEEL_R, WHEEL_W, NUT = 32.5, 26.5, 2.4
PLATE_BOTTOM_Z = WHEEL_R + MOTOR_H / 2 + GAP

# ---- holes and slots (measured; last value 1 = also at -y) ----
SMALL, MID, WING, TINY = 3.2, 5.0, 2.5, 2.0
HOLES = [  # x, y, diameter, mirrored
    (6.0, 6.7, SMALL, 1), (6.3, 15.1, SMALL, 1), (7.5, 27.0, SMALL, 1), (13.6, 45.2, SMALL, 1),   # rear row
    (18.7, 19.8, SMALL, 1), (30.5, 15.5, SMALL, 1),                                               # caster
    (60.8, 45.5, SMALL, 1), (74.7, 45.5, SMALL, 1), (85.3, 45.5, SMALL, 1), (90.8, 45.5, SMALL, 1),  # side rows
    (69.1, 37.3, MID, 1), (99.6, 14.4, MID, 1), (148.4, 33.2, MID, 1),
    (117.0, 0.0, SMALL, 0), (131.3, 0.0, SMALL, 0), (146.2, 0.0, SMALL, 0),
    (131.3, 11.2, SMALL, 1), (131.3, 32.7, SMALL, 1),                                             # beside the crosses
    (153.5, 24.1, SMALL, 1), (160.4, 39.9, SMALL, 1), (166.3, 42.0, SMALL, 1),
    (179.3, 0.0, 19.0, 0),                                                                        # wire hole
    (180.6, 53.9, WING, 1), (190.6, 58.9, WING, 1), (194.4, 53.2, WING, 1), (198.4, 47.5, WING, 1),
    (190.8, 24.5, WING, 1), (205.4, 6.9, TINY, 1),
]
SLOTS = [  # x, y, length, width, angle (deg), mirrored
    (64.0, 18.8, 13.5, 3.4, 90, 1), (188.75, 49.95, 32.5, 3.4, -59, 1), (197.0, 0.0, 64.5, 3.9, 90, 0),
]
RECTS = [  # x, y, size along x, size along y, mirrored
    (38.6, 40.1, 3.7, 8.0, 1), (46.4, 40.1, 3.7, 8.0, 1), (54.2, 40.1, 3.7, 8.0, 1),
    (175.1, 25.0, 8.0, 3.7, 1), (175.1, 32.8, 8.0, 3.7, 1), (175.1, 40.65, 8.0, 3.7, 1),
    (103.2, 0.0, 13.0, 9.0, 0),                                                              # switch
    (HOLDER_X, SLOT_Y, SLOT_L, SLOT_W, 1),                                                   # inner holders
]
CROSS = (131.5, 22.0, 19.5, 5.7, 14.0, 5.7)   # speed-sensor holes: x, y, arm along x (l, w), arm along y (l, w)


def ellipse_arcs(cx, cy, a, b, t0, t1, n):
    """Part of an ellipse as n short arcs (bulged vertices), from angle t0 to t1, end point left out."""
    pts = []
    for k in range(n):
        ta, tb = t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n
        p0 = (cx + a * math.cos(ta), cy + b * math.sin(ta))
        p1 = (cx + a * math.cos(tb), cy + b * math.sin(tb))
        m = (cx + a * math.cos((ta + tb) / 2), cy + b * math.sin((ta + tb) / 2))
        c = math.dist(p0, p1)
        s = ((p1[0] - p0[0]) * (m[1] - p0[1]) - (p1[1] - p0[1]) * (m[0] - p0[0])) / c
        pts.append((*p0, -2 * s / c))
    return pts


def plate_outline():
    """Counter-clockwise (x, y, bulge) list; a bulge rounds the segment that starts there."""
    x0, x1, d = NOTCH
    c, r = REAR_R, REAR_FILLET                                  # rear arc centre (c, 0), through x = 0
    fx = c - math.sqrt((c - r) ** 2 - (HALF_W - r) ** 2)        # corner fillet centres (fx, +-(HALF_W - r))
    ang = math.atan2(HALF_W - r, fx - c)                        # arc meets fillet on this ray from (c, 0)
    tx, ty = c + c * math.cos(ang), c * math.sin(ang)
    b_fil, b_arc = math.tan((ang - math.pi / 2) / 4), math.tan((math.pi - ang) / 2)
    v = [(fx, -HALF_W, 0.0), (x0, -HALF_W, 0.0), (x0, -HALF_W + d, 0.0), (x1, -HALF_W + d, 0.0),
         (x1, -HALF_W, 0.0), (WING_X, -HALF_W, 0.0)]
    v += ellipse_arcs(WING_X, 0.0, WING_A, WING_B, -math.pi / 2, math.pi / 2, 24)
    v += [(WING_X, WING_B, 0.0), (WING_X, HALF_W, 0.0), (x1, HALF_W, 0.0), (x1, HALF_W - d, 0.0),
          (x0, HALF_W - d, 0.0), (x0, HALF_W, 0.0), (fx, HALF_W, b_fil), (tx, ty, b_arc), (tx, -ty, b_fil)]
    return v


def slot(cx, cy, length, width, angle_deg=0.0):
    a = math.radians(angle_deg)
    u, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    s, w = (length - width) / 2, width / 2
    p = lambda i, j: (cx + u[0] * i + n[0] * j, cy + u[1] * i + n[1] * j)  # noqa: E731
    return [(*p(-s, -w), 0.0), (*p(s, -w), 1.0), (*p(s, w), 0.0), (*p(-s, w), 1.0)]


def rect(cx, cy, lx, ly):
    return [(cx - lx / 2, cy - ly / 2, 0.0), (cx + lx / 2, cy - ly / 2, 0.0),
            (cx + lx / 2, cy + ly / 2, 0.0), (cx - lx / 2, cy + ly / 2, 0.0)]


def cross(cx, cy, lx, wx, ly, wy):
    a, b, c, e = lx / 2, wx / 2, ly / 2, wy / 2
    pts = [(a, -b), (a, b), (e, b), (e, c), (-e, c), (-e, b), (-a, b), (-a, -b), (-e, -b), (-e, -c), (e, -c), (e, -b)]
    return [(cx + x, cy + y, 0.0) for x, y in pts]


def fillet(a, p, b, r):
    """Round corner p between lines a-p and p-b: the 2 tangent points and the arc's bulge."""
    ux, uy, vx, vy = a[0] - p[0], a[1] - p[1], b[0] - p[0], b[1] - p[1]
    nu, nv = math.hypot(ux, uy), math.hypot(vx, vy)
    ux, uy, vx, vy = ux / nu, uy / nu, vx / nv, vy / nv
    half = math.acos(max(-1.0, min(1.0, ux * vx + uy * vy))) / 2
    t = r / math.tan(half)
    left = (p[0] - a[0]) * (b[1] - p[1]) - (p[1] - a[1]) * (b[0] - p[0]) > 0
    return (p[0] + ux * t, p[1] + uy * t), (p[0] + vx * t, p[1] + vy * t), math.tan((math.pi - 2 * half) / 4) * (1 if left else -1)


def holder(ox, oy):
    """Factory-style T holder, drawn flat. (ox, oy) = middle of the bar's bottom edge, the
    line that sits on the plate top. The stem goes down through the slot (or the edge
    notch), the bar rests on the plate. Top hole round, bottom hole a short slot for play."""
    sw, bw = STEM_W / 2, BAR_W / 2
    pts = [(-sw, -STEM_H), (sw, -STEM_H), (sw, 0.0), (bw, 0.0), (bw, BAR_H), (-bw, BAR_H), (-bw, 0.0), (-sw, 0.0)]
    radii = [1.0, 1.0, 0.5, 1.0, 1.0, 1.0, 1.0, 0.5]
    v = []
    for i in range(len(pts)):
        t1, t2, bu = fillet(pts[i - 1], pts[i], pts[(i + 1) % len(pts)], radii[i])
        v += [(t1[0] + ox, t1[1] + oy, bu), (t2[0] + ox, t2[1] + oy, 0.0)]
    top = (ox, oy - HOLE_DEPTH[0])
    low = slot(ox, oy - HOLE_DEPTH[1], 5.0, M3, 90)
    return v, top, low


def inside_cuts():
    cuts = []
    for x, y, d, m in HOLES:
        cuts += [("circle", (x, s * y, d), "hole") for s in ((1, -1) if m else (1,))]
    for x, y, ln, w, ang, m in SLOTS:
        cuts += [("poly", slot(x, s * y, ln, w, s * ang), "slot") for s in ((1, -1) if m else (1,))]
    for x, y, lx, ly, m in RECTS:
        lab = "holder slot" if (x, y) == (HOLDER_X, SLOT_Y) else "rect"
        cuts += [("poly", rect(x, s * y, lx, ly), lab) for s in ((1, -1) if m else (1,))]
    x, y, lx, wx, ly, wy = CROSS
    cuts += [("poly", cross(x, s * y, lx, wx, ly, wy), "speed sensor") for s in (1, -1)]
    return cuts


def flat(verts, step=0.15):
    """Points along a bulged closed polyline, for the checks and the drawings."""
    pts = []
    for i, (x0, y0, b) in enumerate(verts):
        x1, y1, _ = verts[(i + 1) % len(verts)]
        pts.append((x0, y0))
        if abs(b) > 1e-12:
            c, a0, a1, r = bulge_to_arc((x0, y0), (x1, y1), b)
            sweep = (a1 - a0) % (2 * math.pi)
            n = max(2, int(sweep * r / step))
            for k in range(1, n):
                a = a0 + sweep * k / n if b > 0 else a1 - sweep * k / n
                pts.append((c.x + r * math.cos(a), c.y + r * math.sin(a)))
    return pts


def shape(kind, data):
    if kind == "circle":
        x, y, d = data
        return Polygon(flat([(x - d / 2, y, 1.0), (x + d / 2, y, 1.0)]))
    return Polygon(flat(data))


def engraving():
    """My name and the university across the plate, as outlines (layer ENGRAVE)."""
    font = fonts.FontFace(family="Arial", weight=700)
    out = []
    for text, x in ((NAME.upper(), 84.5), ("NEW MANSOURA UNIVERSITY", 78.5)):
        paths = text2path.make_paths_from_str(text, font, size=2.5, align=TextEntityAlignment.MIDDLE_CENTER)
        m = Matrix44.z_rotate(math.radians(90)) @ Matrix44.translate(x, 0.0, 0)
        out += [p.transform(m) for p in paths]
    return out


def text_polys(text):
    return unary_union([Polygon([(v.x, v.y) for v in p.flattening(0.05)]).buffer(0)
                        for p in text if len(list(p.flattening(0.05))) > 2])


def build():
    plate_v = plate_outline()
    holders = [holder(x, y) for x in (238.0, 266.0) for y in (42.0, -8.0)]
    return plate_v, Polygon(flat(plate_v)), inside_cuts(), holders, engraving()


def check(plate_v, plate, cuts, holders, text):
    """Stops with an error if the part would not work. Returns a short report."""
    assert plate.is_valid, "plate outline is broken"
    x0, y0, x1, y1 = plate.bounds
    assert abs(x1 - x0 - 210) < 0.3 and abs(y1 - y0 - 150) < 0.3, "plate is not 210 x 150 mm"
    shapes = [shape(k, d) for k, d, _ in cuts]
    assert all(plate.contains(s) for s in shapes), "a hole is outside the plate"
    min_edge = min(plate.exterior.distance(s) for s in shapes)
    assert min_edge >= WEB - 1e-6, f"a hole is only {min_edge:.2f} mm from the edge"
    gaps = [shapes[i].distance(shapes[j]) for i in range(len(shapes)) for j in range(i + 1, len(shapes))]
    assert min(gaps) >= WEB - 1e-6, f"two holes are only {min(gaps):.2f} mm apart"
    # motor: clamped between the inner holder (against the slot's outer wall) and the outer
    # holder (against the bottom of the edge notch)
    clamp = (HALF_W - NOTCH[2]) - (SLOT_Y + SLOT_W / 2)
    assert MOTOR_T <= clamp <= MOTOR_T + 0.3, f"motor gap {clamp:.2f} mm does not fit an {MOTOR_T} mm motor"
    # holders: stem fits the slot and the notch, bar rests on the plate, holes 17.5 apart
    assert STEM_W + 1.0 <= SLOT_L and STEM_W + 2.0 <= NOTCH[1] - NOTCH[0], "holder stem too wide"
    assert BAR_W >= SLOT_L + 2 * WEB and BAR_W >= (NOTCH[1] - NOTCH[0]) + 2 * 1.5, "holder bar too short to rest on the plate"
    assert SLOT_W >= T + 0.3, "holder slot too tight for 3 mm acrylic"
    assert HOLE_DEPTH[1] - HOLE_DEPTH[0] == 17.5 and HOLE_DEPTH[0] - 3.2 >= T + 0.3, "bolt holes or nut room wrong"
    for v, top, low in holders:
        bp = Polygon(flat(v))
        for h in (shape("circle", (*top, M3)), shape("poly", low)):
            assert bp.contains(h) and bp.exterior.distance(h) >= WEB - 1e-6, "holder hole too close to its edge"
    # wheel: outside the outer holder and its nuts; it must miss the plate
    rim = HALF_W - NOTCH[2] + T + NUT
    z = PLATE_BOTTOM_Z - WHEEL_R
    span = math.sqrt(WHEEL_R ** 2 - z ** 2)
    wheel_gap = min(plate.distance(box(SHAFT_X - span, s * rim, SHAFT_X + span, s * (rim + WHEEL_W))) for s in (1, -1))
    assert wheel_gap >= 1.0, f"a wheel would rub the plate ({wheel_gap:.2f} mm)"
    # speed-sensor cross sits on the axle line, inside the motor's inner face
    assert abs(CROSS[0] - SHAFT_X) < 1.5 and CROSS[1] + CROSS[4] / 2 <= SLOT_Y + SLOT_W / 2, "speed-sensor hole off the axle"
    tx = text_polys(text)
    assert plate.buffer(-2).contains(tx) and tx.distance(unary_union(shapes)) > 1.5, "engraving hits a hole or the edge"
    return {"plate_mm": (round(x1 - x0, 2), round(y1 - y0, 2)), "cuts": len(cuts), "min_edge": min_edge,
            "min_gap": min(gaps), "motor_gap": clamp, "wheel_gap": wheel_gap, "axle_x": SHAFT_X}


def write_dxf(plate_v, cuts, holders, text):
    doc = ezdxf.new("R2010", setup=False)
    doc.units = ezdxf.units.MM
    doc.header["$MEASUREMENT"] = 1
    for k, v in (("Title", "Obstacle-avoiding car plate and 4 motor holders, 3 mm acrylic"),
                 ("Source", "Measured copy of the common 2WD robot car kit plate (210 x 150 mm)"),
                 ("Author", NAME), ("Copyright", f"Drawing (c) 2026 {NAME}"),
                 ("University", "New Mansoura University"),
                 ("Supervisors", "Dr. Mohamed Eleraky and Eng. Yousef Gabr")):
        doc.header.custom_vars.append(k, v)
    doc.layers.add("CUT", color=1)
    doc.layers.add("ENGRAVE", color=5)
    msp = doc.modelspace()
    poly = lambda v: msp.add_lwpolyline([(x, y, 0, 0, b) for x, y, b in v], format="xyseb", close=True, dxfattribs={"layer": "CUT"})  # noqa: E731
    poly(plate_v)
    for kind, data, _ in cuts:
        if kind == "circle":
            msp.add_circle(data[:2], data[2] / 2, dxfattribs={"layer": "CUT"})
        else:
            poly(data)
    for v, top, low in holders:
        poly(v)
        msp.add_circle(top, M3 / 2, dxfattribs={"layer": "CUT"})
        poly(low)
    ezpath.render_lwpolylines(msp, text, distance=0.02, dxfattribs={"layer": "ENGRAVE"})
    doc.saveas(DXF)


def check_dxf():
    doc = ezdxf.readfile(DXF)
    auditor = doc.audit()
    assert not auditor.has_errors, auditor.errors
    assert doc.header["$INSUNITS"] == 4, "units must be millimetres"
    msp = doc.modelspace()
    cut = msp.query('*[layer=="CUT"]')
    assert all(e.closed for e in cut if e.dxftype() == "LWPOLYLINE"), "an open cut line"
    assert not msp.query("TEXT MTEXT"), "text must be outlines, not DXF text"
    keys = [(e.dxftype(), str(e.dxf.center) if e.dxftype() == "CIRCLE" else str(list(e.get_points()))) for e in cut]
    assert len(keys) == len(set(keys)), "a shape is drawn twice (it would be cut twice)"
    return {"cut_entities": len(cut), "engrave_entities": len(msp.query('*[layer=="ENGRAVE"]'))}


def draw(plate_v, cuts, holders, text, path, paper):
    """paper=True: A4 at exactly 1:1 for the paper test. Else: a picture for the guide."""
    if paper:
        fig = plt.figure(figsize=(297 / 25.4, 210 / 25.4))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(-10, 287)
        ax.set_ylim(-105, 105)
    else:
        fig = plt.figure(figsize=(10, 6.07), dpi=160)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(-8, 282)
        ax.set_ylim(-88, 88)
    ax.set_aspect("equal")
    ax.axis("off")
    lw = 0.6 if paper else 1.1
    fill, edge, hole_edge = ("#fbe4e2", "black", "black") if paper else ("#d0312d", "#8e1b18", "#5c0f0d")
    outline = lambda v, **kw: ax.fill(*zip(*flat(v)), **kw)  # noqa: E731
    outline(plate_v, facecolor=fill, edgecolor=edge, linewidth=lw)
    for kind, data, _ in cuts:
        v = [(data[0] - data[2] / 2, data[1], 1.0), (data[0] + data[2] / 2, data[1], 1.0)] if kind == "circle" else data
        outline(v, facecolor="white", edgecolor=hole_edge, linewidth=lw * 0.8)
    for v, top, low in holders:
        outline(v, facecolor=fill, edgecolor=edge, linewidth=lw)
        outline([(top[0] - M3 / 2, top[1], 1.0), (top[0] + M3 / 2, top[1], 1.0)], facecolor="white", edgecolor=hole_edge, linewidth=lw * 0.8)
        outline(low, facecolor="white", edgecolor=hole_edge, linewidth=lw * 0.8)
    for p in text:
        ax.plot(*zip(*[(v.x, v.y) for v in p.flattening(0.05)]), color="#1f4e9c" if paper else "#ffd9d6", linewidth=0.35)
    # where the motors and wheels go (not cut: only on these drawings)
    dash = dict(fill=False, linestyle=(0, (3, 2)), linewidth=0.6, edgecolor="#6b6b6b")
    inner, rim = SLOT_Y + SLOT_W / 2, HALF_W - NOTCH[2] + T + NUT
    for s in (1, -1):
        ax.add_patch(plt.Rectangle((SHAFT_X + 11.2 - MOTOR_L, inner if s > 0 else -inner - MOTOR_T), MOTOR_L, MOTOR_T, **dash))
        ax.add_patch(plt.Rectangle((SHAFT_X - WHEEL_R, rim if s > 0 else -rim - WHEEL_W), 2 * WHEEL_R, WHEEL_W, **dash))
    fs = 6.5 if paper else 7.5
    box_kw = dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none", alpha=0.85)
    labels = [(SHAFT_X, 67, "left wheel"), (SHAFT_X, -67, "right wheel"), (101, 39, "motor (under the plate)"),
              (HOLDER_X, 21, "holder slot"), (HOLDER_X, 56.5, "edge notch"), (CROSS[0], 6.5, "speed sensor"),
              (103.2, -9.5, "switch"), (179.3, -15.5, "wire hole")]
    for x, y, s in labels:
        ax.text(x, y, s, ha="center", va="center", fontsize=fs, color="#333333", bbox=box_kw)
    ax.text(252, 58, "4 motor holders", ha="center", fontsize=fs, color="#333333")
    if paper:
        ax.plot([0, 50], [-92, -92], color="black", linewidth=1.2)
        for x in (0, 50):
            ax.plot([x, x], [-94, -90], color="black", linewidth=1.2)
        ax.text(25, -88.5, "this bar must measure 50 mm", ha="center", fontsize=7)
        ax.text(0, 97, "Obstacle-avoiding car: plate (210 x 150 mm) and 4 motor holders, 3 mm acrylic. "
                "Print at 100 % (Actual size).", fontsize=8, weight="bold")
        ax.text(0, 91, "Paper test: cut it out, lay your motors and wheels on it, check every hole. "
                "Dashed lines show where parts sit: they are not cut.", fontsize=6.5)
        ax.text(0, -101, f"Drawing \u00a9 2026 {NAME}. New Mansoura University.  "
                "Pattern measured from the common 2WD kit plate.  File: cutting/obstacle_car_plate.dxf",
                fontsize=6, color="#555555")
        fig.savefig(path, metadata={"Title": "Obstacle-avoiding car plate (1:1)", "Author": NAME,
                                    "Subject": f"Drawing (c) 2026 {NAME}. New Mansoura University.", "Creator": NAME})
    else:
        ax.text(-6, -85, f"\u00a9 2026 {NAME}", fontsize=7, color="#555555")
        fig.savefig(path, dpi=160, metadata={"Author": NAME, "Copyright": f"(c) 2026 {NAME}. All rights reserved."})
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    plate_v, plate, cuts, holders, text = build()
    report = check(plate_v, plate, cuts, holders, text)
    write_dxf(plate_v, cuts, holders, text)
    report.update(check_dxf())
    draw(plate_v, cuts, holders, text, PDF, paper=True)
    draw(plate_v, cuts, holders, text, PNG, paper=False)
    print("PLATE CHECK PASSED", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in report.items()})
