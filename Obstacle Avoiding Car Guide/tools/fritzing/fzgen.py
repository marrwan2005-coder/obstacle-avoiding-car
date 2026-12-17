# Obstacle-avoiding car | New Mansoura University
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
"""Generate a Fritzing .fzz from a part list + wire list.
Pin positions are measured from Fritzing's own SVG export (no guessing):
  pass 1: parts only, unrotated  -> part sizes (to rotate about the centre)
  pass 2: parts only, rotated     -> every connector's scene position
  pass 3: parts + wires           -> the final sketch, exported to SVG
Scene units: px at 90 dpi. Export units: 1/1000 in.
"""
import os, re, sys, zipfile, subprocess, shutil, html, xml.etree.ElementTree as ET
from svgelements import SVG

FZ_EXE = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "Fritzing", "Fritzing.exe")
CORE = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "Fritzing", "fritzing-parts", "core").replace("\\", "/") + "/"
K = 1000 / 90  # export units per scene px


def load_fzp(path):
    r = ET.parse(path).getroot()
    layer = r.find("./views/breadboardView/layers/layer").get("layerId")
    cons = {}
    for c in r.find("connectors"):
        p = c.find("./views/breadboardView/p")
        cons[c.get("id")] = dict(name=c.get("name"), svg=p.get("svgId"), term=p.get("terminalId"), leg=p.get("legId"))
    return r.get("moduleId"), layer, cons


class Part:
    def __init__(self, key, fzp, x, y, rot=0, title=None, custom_dir=None, label=None, idx=None):
        self.key, self.x, self.y, self.rot, self.title = key, x, y, rot, title or key
        self.custom_dir, self.label = custom_dir, label  # label: (dx, dy, fontSize) for a visible part label
        self.fzp = fzp if os.path.isabs(fzp) else (os.path.join(custom_dir, fzp) if custom_dir else CORE + fzp)
        self.module, self.layer, self.cons = load_fzp(self.fzp)
        self.idx, self.size = idx, None


def _transform_xml(p):
    if not p.rot or p.size is None:
        return ""
    w, h = p.size
    m = {90: (0, 1, -1, 0, w / 2 + h / 2, h / 2 - w / 2), 180: (-1, 0, 0, -1, w, h),
         270: (0, -1, 1, 0, w / 2 - h / 2, h / 2 + w / 2)}[p.rot]
    return (f'<transform m11="{m[0]}" m12="{m[1]}" m13="0" m21="{m[2]}" m22="{m[3]}" m23="0" '
            f'm31="{m[4]:.4f}" m32="{m[5]:.4f}" m33="1"/>')


def sketch_xml(parts, wires=(), notes=(), rotate=True):
    segs = []  # one Fritzing wire per straight piece; a bent wire = pieces joined end to end
    for w in wires:
        pts = w.get("pts") or [w["start"], (w["start"][0] + w["d"][0], w["start"][1] + w["d"][1])]
        n = len(pts) - 1
        for k in range(n):
            segs.append(dict(w, idx=w["idx"] + k, p0=pts[k], p1=pts[k + 1],
                             e0=(w["a"], w["ac"]) if k == 0 else ("wire", w["idx"] + k - 1),
                             e1=(w["b"], w["bc"]) if k == n - 1 else ("wire", w["idx"] + k + 1),
                             cp=w.get("cp") if n == 1 and not w.get("pts") else None))
    conns = {p.key: [] for p in parts}
    for sg in segs:
        for end, (pk, cid) in ((0, sg["e0"]), (1, sg["e1"])):
            if pk != "wire":
                conns[pk].append((cid, end, sg["idx"]))
    out = []
    for p in parts:
        cx = "".join(f'<connector connectorId="{cid}" layer="{p.layer}"><geometry x="0" y="0"/><connects>'
                     f'<connect connectorId="connector{end}" modelIndex="{wi}" layer="breadboardWire"/></connects></connector>'
                     for cid, end, wi in conns[p.key])
        tr = _transform_xml(p) if rotate else ""
        lab = ""
        if p.label:
            lx, ly, fs = p.label
            lab = (f'<titleGeometry visible="true" x="{p.x + lx}" y="{p.y + ly}" z="12.5" xOffset="0" yOffset="0" '
                   f'textColor="#000000" fontSize="{fs}"><displayKey key=""/></titleGeometry>')
        path = f"part.{os.path.basename(p.fzp)}" if p.custom_dir else p.fzp
        out.append(f'<instance moduleIdRef="{p.module}" modelIndex="{p.idx}" path="{html.escape(path)}">'
                   f'<title>{html.escape(p.title)}</title><views>'
                   f'<breadboardView layer="{p.layer}"><geometry z="2.5" x="{p.x}" y="{p.y}">{tr}</geometry>{lab}<connectors>{cx}</connectors></breadboardView>'
                   f'<pcbView layer="copper0"><geometry z="5.5" x="{p.x}" y="{p.y}"/></pcbView>'
                   f'<schematicView layer="schematic"><geometry z="2.5" x="{p.x}" y="{p.y}"/></schematicView></views></instance>')
    lay = {p.key: p for p in parts}
    def end_xml(cid, e):
        pk, c = e
        if pk == "wire":  # joined to the next/previous piece of the same wire
            other = "connector1" if cid == "connector0" else "connector0"
            return f'<connect connectorId="{other}" modelIndex="{c}" layer="breadboardWire"/>'
        P = lay[pk]
        return f'<connect connectorId="{c}" modelIndex="{P.idx}" layer="{P.layer}"/>'
    for sg in segs:
        (x0, y0), (x1, y1) = sg["p0"], sg["p1"]
        bz = ""
        if sg.get("cp"):
            (c0x, c0y), (c1x, c1y) = sg["cp"]
            bz = f'<bezier><cp0 x="{c0x:.3f}" y="{c0y:.3f}"/><cp1 x="{c1x:.3f}" y="{c1y:.3f}"/></bezier>'
        out.append(f'<instance moduleIdRef="WireModuleID" modelIndex="{sg["idx"]}" path=":/resources/parts/core/wire.fzp">'
                   f'<title>{html.escape(sg.get("title", "Wire" + str(sg["idx"])))}</title><views>'
                   f'<breadboardView layer="breadboardWire"><geometry z="{3.5 + sg["idx"] * 1e-5:.5f}" x="{x0:.3f}" y="{y0:.3f}" x1="0" y1="0" x2="{x1 - x0:.3f}" y2="{y1 - y0:.3f}" wireFlags="64"/>'
                   f'<wireExtras mils="22.2222" color="{sg["color"]}" opacity="1" banded="0">{bz}</wireExtras><connectors>'
                   f'<connector connectorId="connector0" layer="breadboardWire"><geometry x="0" y="0"/><connects>{end_xml("connector0", sg["e0"])}</connects></connector>'
                   f'<connector connectorId="connector1" layer="breadboardWire"><geometry x="0" y="0"/><connects>{end_xml("connector1", sg["e1"])}</connects></connector>'
                   f'</connectors></breadboardView></views></instance>')
    for i, n in enumerate(notes):
        body = "".join(f'<p style=" margin-top:0px; margin-bottom:0px;">{line}</p>' for line in n["lines"])
        doc = (f'<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.0//EN" "http://www.w3.org/TR/REC-html40/strict.dtd">'
               f'<html><head><meta name="qrichtext" content="1" /></head><body style=" font-family:\'Droid Sans\'; font-size:{n.get("pt", 9)}pt;">{body}</body></html>')
        out.append(f'<instance moduleIdRef="NoteModuleID" modelIndex="{9000 + i}" path=":/resources/parts/core/note.fzp">'
                   f'<title>Note{i + 1}</title><text>{html.escape(doc)}</text><views><breadboardView layer="breadboardNote">'
                   f'<geometry z="6.5" x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}"/></breadboardView></views></instance>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<module fritzingVersion="1.0.5" icon=".png"><views>'
            '<view name="breadboardView" backgroundColor="#ffffff" gridSize="0.05in" showGrid="1" alignToGrid="1" viewFromBelow="0"/>'
            '<view name="schematicView" backgroundColor="#ffffff" gridSize="0.1in" showGrid="1" alignToGrid="1" viewFromBelow="0"/>'
            '<view name="pcbView" backgroundColor="#333333" gridSize="0.05in" showGrid="1" alignToGrid="1" viewFromBelow="0"/>'
            f'</views><instances>{"".join(out)}</instances></module>')


def write_fzz(path, parts, wires=(), notes=(), rotate=True):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(os.path.basename(path)[:-4] + ".fz", sketch_xml(parts, wires, notes, rotate))
        done = set()
        for p in parts:
            if p.custom_dir and p.custom_dir not in done:
                done.add(p.custom_dir)
                base = os.path.basename(p.fzp)[:-4]
                z.write(p.fzp, "part." + os.path.basename(p.fzp))
                for view in ("breadboard", "schematic", "pcb", "icon"):
                    f = os.path.join(p.custom_dir, f"{base}_{view}.svg")
                    z.write(f, f"svg.{view}.{base}_{view}.svg")


def export(fzz):
    """Fritzing -svg exports every .fzz in a folder; give each its own folder."""
    folder = os.path.dirname(os.path.abspath(fzz))
    subprocess.run([FZ_EXE, "-svg", folder], check=True, timeout=180, capture_output=True)
    return fzz[:-4] + "_breadboard.svg"


def _parse_export(svg_path):
    s = open(svg_path, encoding="utf-8").read()
    pieces = re.split(r'(<g partID="(\d+)">)', s)
    out = [pieces[0]]
    for i in range(1, len(pieces), 3):
        pid = pieces[i + 1]
        out.append(f'<g partID="{pid}" id="part{pid}">')
        out.append(re.sub(r'\bid="([^"]*)"', lambda m: f'id="p{pid}_{m.group(1)}"', pieces[i + 2]))
    return SVG.parse(__import__("io").StringIO("".join(out)), reify=True, ppi=1000)


def _center(el):
    bb = el.bbox(transformed=True, with_stroke=False) if hasattr(el, "bbox") else None
    if bb:
        return (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    # the export turns empty terminal rects into <g x y width height/>: use those attributes
    v = el.values
    cx = float(v.get("x", 0)) + float(v.get("width", 0)) / 2
    cy = float(v.get("y", 0)) + float(v.get("height", 0)) / 2
    m = el.transform
    return m.a * cx + m.c * cy + m.e, m.b * cx + m.d * cy + m.f


def measure(svg_path, parts):
    """Return ({key: {cid: (x, y) scene px}}, {key: (w, h) px})."""
    svg = _parse_export(svg_path)
    ref = next(p for p in parts if not p.rot)
    g = svg.get_element_by_id(f"part{ref.idx * 10}")
    # the part group's first child is translate(pos - origin)
    tx = ty = None
    for e in g:
        tx, ty = e.transform.e, e.transform.f
        break
    pos, sizes, boxes = {}, {}, {}
    for p in parts:
        pid = p.idx * 10
        grp = svg.get_element_by_id(f"part{pid}")
        x0, y0, x1, y1 = grp.bbox(transformed=True, with_stroke=False)
        sizes[p.key] = ((x1 - x0) / K, (y1 - y0) / K)
        boxes[p.key] = (x0, y0, x1, y1)
        pos[p.key] = {}
        for cid, c in p.cons.items():
            def find(i):
                return svg.get_element_by_id(f"p{pid}_{i}") if i else None
            pin = find(c["svg"])
            if pin is None:
                continue
            pt = _center(pin)
            leg = find(c["leg"])
            term = find(c["term"])
            if leg is not None:  # exported as <g x1 y1 x2 y2/>: the tip is the end farther from the pin
                v, m = leg.values, leg.transform
                ends = [(float(v[f"x{i}"]), float(v[f"y{i}"])) for i in (1, 2)]
                ends = [(m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f) for x, y in ends]
                tip = max(ends, key=lambda q: (q[0] - pt[0]) ** 2 + (q[1] - pt[1]) ** 2)
                # shortcut: leg transform is sometimes wrong in the export; keep the pin if the tip is implausibly far
                if (tip[0] - pt[0]) ** 2 + (tip[1] - pt[1]) ** 2 < (40 * K) ** 2:
                    pt = tip
            elif term is not None:
                pt = _center(term)
            pos[p.key][cid] = pt
    # export -> scene: scene = export / K + origin, origin from the reference part
    ox, oy = ref.x - tx / K, ref.y - ty / K
    for k in pos:
        pos[k] = {cid: (x / K + ox, y / K + oy) for cid, (x, y) in pos[k].items()}
    global BOXES  # scene-px bounding box of each part, from the last measure()
    BOXES = {k: (a / K + ox, b / K + oy, c / K + ox, d / K + oy) for k, (a, b, c, d) in boxes.items()}
    return pos, sizes


DIRS = {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}


def ortho(a, b, axis, lanes):
    """Corner points from pin a to pin b: move along `axis` ('v' or 'h') to each lane in turn,
    then finish on b with the remaining two moves. Every piece is horizontal or vertical."""
    pts, (x, y) = [a], a
    for c in lanes:
        x, y = (x, c) if axis == "v" else (c, y)
        pts.append((x, y))
        axis = "h" if axis == "v" else "v"
    pts += [(x, b[1]), b] if axis == "v" else [(b[0], y), b]
    out = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - out[-1][0]) < 1e-6 and abs(p[1] - out[-1][1]) < 1e-6:
            continue
        if len(out) >= 2 and ((abs(out[-2][0] - out[-1][0]) < 1e-6 and abs(out[-1][0] - p[0]) < 1e-6) or
                              (abs(out[-2][1] - out[-1][1]) < 1e-6 and abs(out[-1][1] - p[1]) < 1e-6)):
            out[-1] = p  # straight on: drop the middle point
            continue
        out.append(p)
    for p, q in zip(out, out[1:]):
        assert abs(p[0] - q[0]) < 1e-6 or abs(p[1] - q[1]) < 1e-6, ("not a right angle", a, b, out)
    return out


def route(wires, pos):
    for i, w in enumerate(wires):
        w["idx"] = 5000 + i * 20  # room for up to 20 pieces per wire
        if w.get("via"):
            A, B = pos[w["a"]][w["ac"]], pos[w["b"]][w["bc"]]
            axis, lanes = w["via"](pos) if callable(w["via"]) else w["via"]
            w["pts"] = ortho(A, B, axis, lanes)
            assert len(w["pts"]) <= 21
            continue
        (ax, ay), (bx, by) = pos[w["a"]][w["ac"]], pos[w["b"]][w["bc"]]
        w["start"], w["d"] = (ax, ay), (bx - ax, by - ay)
        dist = (w["d"][0] ** 2 + w["d"][1] ** 2) ** 0.5
        L = w.get("L") or min(max(25, 0.45 * dist), 160)
        da, db = DIRS[w.get("da", "u")], DIRS[w.get("db", "u")]
        La, Lb = w.get("La", L), w.get("Lb", L)
        w["cp"] = ((da[0] * La, da[1] * La), (bx - ax + db[0] * Lb, by - ay + db[1] * Lb))
        if w.get("cpa"):  # absolute control points (scene px), for wires that must go around a part
            (p, q), (r, t) = w["cpa"]
            w["cp"] = ((p - ax, q - ay), (r - ax, t - ay))
    return wires


def build(workdir, name, parts, wires, notes=()):
    for i, p in enumerate(parts):
        p.idx = 1000 + i
    d1, d2, d3 = (os.path.join(workdir, s) for s in ("p1", "p2", name))
    for d in (d1, d2, d3):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
    _, sizes = measure(export(_w(d1, "p1", parts, rotate=False)), parts)
    for p in parts:
        p.size = sizes[p.key]
    pos, _ = measure(export(_w(d2, "p2", parts)), parts)
    route(wires, pos)
    final = _w(d3, name, parts, wires, notes)
    return final, export(final), pos


def _w(d, n, parts, wires=(), notes=(), rotate=True):
    f = os.path.join(d, n + ".fzz")
    write_fzz(f, parts, wires, notes, rotate)
    return f
