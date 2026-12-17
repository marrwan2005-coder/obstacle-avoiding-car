# Obstacle-avoiding car | New Mansoura University
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
"""Rebuild the circuit from a .fzz (wires + part buses) and check it against the expected nets
and against the pin #defines in the Arduino sketches. usage: check_nets.py sketch.fzz sketch1.ino [...]"""
import sys, os, re, zipfile, xml.etree.ElementTree as ET
CORE = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "Fritzing", "fritzing-parts", "core")

def nets_of(fzz):
    z = zipfile.ZipFile(fzz)
    root = ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith(".fz"))))
    parent, names, wire_ids = {}, {}, set()
    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    def union(a, b): parent[find(a)] = find(b)
    for inst in root.iter("instance"):
        idx, mid, path, title = inst.get("modelIndex"), inst.get("moduleIdRef"), inst.get("path"), inst.findtext("title")
        if mid in ("WireModuleID", "NoteModuleID"):
            if mid == "WireModuleID":
                union((idx, "connector0"), (idx, "connector1"))  # one piece of wire
                for con in inst.find("views/breadboardView/connectors"):
                    ks = con.findall("connects/connect")
                    assert len(ks) == 1, (title, con.get("connectorId"), "loose or doubled wire end")
                    union((idx, con.get("connectorId")), (ks[0].get("modelIndex"), ks[0].get("connectorId")))
                wire_ids.add(idx)
            continue
        # our generator stores "part.X.fzp"; a file saved by Fritzing keeps full paths on the saving computer
        own = path if path in z.namelist() else "part." + os.path.basename(path)
        fzp = z.read(own) if own in z.namelist() else open(os.path.join(CORE, os.path.basename(path)), "rb").read()
        fr = ET.fromstring(fzp)
        for c in fr.iter("connector"):
            if c.get("id") and c.get("name") is not None:
                names[(idx, c.get("id"))] = f"{title}:{c.get('name')}"
        for b in fr.iter("bus"):
            m = [(idx, n.get("connectorId")) for n in b.findall("nodeMember")]
            for x in m[1:]: union(m[0], x)
        # every connect a part declares must be mirrored by the wire it names
        for c in inst.iter("connector"):
            for k in c.iter("connect"):
                w = root.find(f".//instance[@modelIndex='{k.get('modelIndex')}']")
                assert w is not None and any(e.get("modelIndex") == idx and e.get("connectorId") == c.get("connectorId")
                                             for e in w.iter("connect")), (title, c.get("connectorId"))
    groups = {}
    for node in list(parent):
        groups.setdefault(find(node), set()).add(node)
    out = []
    for g in groups.values():
        wired = {n for n in g}
        labels = {names.get(n, f"?{n}") for n in wired}
        out.append(labels)
    # keep only nets that a wire touches (bus-only groups like unused breadboard strips drop out)
    touched = set()
    for inst in root.iter("instance"):
        if inst.get("moduleIdRef") == "WireModuleID":
            for c in inst.iter("connect"): touched.add(find((c.get("modelIndex"), c.get("connectorId"))))
    return [{names.get(n, f"?{n}") for n in g if n[0] not in wire_ids} for r, g in groups.items() if r in touched]

def pin_defines(ino):
    return {m.group(1): int(m.group(2)) for m in re.finditer(r"#define\s+(\w+)\s+(\d+)", open(ino, encoding="utf-8").read())}

if __name__ == "__main__":
    nets = nets_of(sys.argv[1])
    U, L = "Arduino Uno:", "L298N motor driver:"
    def d(n): return {f"{U}D{n}", f"{U}D{n} PWM", f"{U}D{n} PWM/SS", f"{U}D{n} PWM/MOSI"}
    def has(net, *alts):  # each alternative set: at least one label of it is in the net
        return all(net & a for a in alts)
    def net_with(label):
        found = [n for n in nets if label in n]
        assert len(found) == 1, (label, found)
        return found[0]
    errors = []
    def expect(label, *must, exclude=()):
        n = net_with(label)
        for m in must:
            if not (n & (m if isinstance(m, set) else {m})): errors.append(f"{label}: missing {m}")
        for x in exclude:
            if any(lbl.startswith(x) for lbl in n): errors.append(f"{label}: must not touch {x}")
        return n
    # power
    expect("3 x 18650 battery:+", "ON/OFF switch:COM", exclude=(U, L))
    side = next(p for p in ("ON/OFF switch:L1", "ON/OFF switch:L2") if any(p in n for n in nets))  # either side pin works
    expect(side, f"{L}+12V", f"{U}VIN", exclude=("3 x 18650 battery", f"{L}GND", f"{L}+5V"))
    gnd = expect("3 x 18650 battery:-", f"{L}GND", f"{U}GND", "HC-SR04:GND", "SG90 servo:gnd",
                 exclude=(f"{L}+", f"{U}5V", f"{U}VIN", "HC-SR04:VCC", "SG90 servo:vcc"))
    expect(f"{L}+5V", "HC-SR04:VCC", "SG90 servo:vcc", exclude=(f"{L}+12V", f"{L}GND", f"{U}5V", f"{U}GND"))
    # motors
    expect(f"{L}OUT1", "RIGHT motor:pin 2"); expect(f"{L}OUT2", "RIGHT motor:pin 1")
    expect(f"{L}OUT3", "LEFT motor:pin 1"); expect(f"{L}OUT4", "LEFT motor:pin 2")
    # signals: diagram pin == sketch #define, in every sketch given
    sig = {"ENA": f"{L}ENA", "IN1": f"{L}IN1", "IN2": f"{L}IN2", "IN3": f"{L}IN3", "IN4": f"{L}IN4", "ENB": f"{L}ENB",
           "trigPin": "HC-SR04:TRIG", "echoPin": "HC-SR04:ECHO", "servoPin": "SG90 servo:pulse"}
    for ino in sys.argv[2:]:
        defs = pin_defines(ino)
        for name, label in sig.items():
            if name in defs:
                n = net_with(label)
                if not (n & d(defs[name])): errors.append(f"{os.path.basename(ino)}: {name}={defs[name]} but diagram has {sorted(n)}")
                if len({x for x in n if not x.startswith(U + "ICSP")}) != 2:  # D11 = ICSP MOSI inside the Uno
                    errors.append(f"{label}: net should have exactly 2 pins, has {sorted(n)}")
    for n in sorted(nets, key=lambda n: sorted(n)[0]):
        print(" -", " | ".join(sorted(x for x in n if "mini breadboard" not in x)), f"(+{sum('mini breadboard' in x for x in n)} breadboard holes)" if any("mini breadboard" in x for x in n) else "")
    print("NETS:", len(nets))
    assert not errors, "\n".join(errors)
    print("ALL CHECKS PASSED")
