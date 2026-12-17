# Obstacle-avoiding car | New Mansoura University
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
"""Top view of the car with its 4 wire bundles, for Step 12 of GUIDE.md (front at the top).

Run:  python tools/draw_cable_routes.py   ->  wiring/cable_routes.svg and wiring/cable_routes.png
The layout follows photos/my_car.jpg: Arduino on the car's left with its USB port at the back,
L298N behind the sensor, battery at the back. It is a route map, not a pin map.
"""
from math import hypot
from pathlib import Path
import pymupdf

OUT = Path(__file__).resolve().parent.parent / "wiring"
W, H = 1200, 1380
FONT = "Helvetica, Arial, sans-serif"
POWER, CONTROL, SENSOR, MOTOR, GREY = "#c62828", "#6a1b9a", "#2e7d32", "#ef6c00", "#78909c"
el = []


def add(s):
    el.append(s)


def rect(x, y, w, h, fill, stroke="none", sw=2, rx=0):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def text(x, y, s, size=20, fill="#263238", anchor="middle", bold=False):
    b = ' font-weight="bold"' if bold else ""
    add(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{b}>{s}</text>')


def path_d(pts):
    return "M " + " L ".join(f"{x} {y}" for x, y in pts)


def dashes(pts, color, width, on=14, off=10):
    """Draw the dashes as separate lines: PyMuPDF's SVG renderer ignores stroke-dasharray."""
    pos = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        seg, d = hypot(x2 - x1, y2 - y1), 0.0
        while d < seg - 1e-9:
            cyc = pos % (on + off)
            step = min((on - cyc) if cyc < on else (on + off - cyc), seg - d)
            if cyc < on:
                a, b = d / seg, (d + step) / seg
                add(f'<line x1="{x1 + (x2 - x1) * a:.1f}" y1="{y1 + (y2 - y1) * a:.1f}" x2="{x1 + (x2 - x1) * b:.1f}" '
                    f'y2="{y1 + (y2 - y1) * b:.1f}" stroke="{color}" stroke-width="{width}"/>')
            d, pos = d + step, pos + step


def band(d, color, width=14, core=None):
    """One wire bundle on top of the plate: a white casing keeps it readable where it crosses things."""
    style = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    add(f'<path d="{d}" {style} stroke="#ffffff" stroke-width="{width + 8}"/>')
    add(f'<path d="{d}" {style} stroke="{color}" stroke-width="{width}"/>')
    if core:  # power bundle: a red wire inside black
        add(f'<path d="{d}" {style} stroke="{core}" stroke-width="{width // 3}"/>')


def under(pts, color=MOTOR, width=10):
    """A bundle under the plate: dashed."""
    add(f'<path d="{path_d(pts)}" fill="none" stroke="#ffffff" stroke-width="{width + 6}" stroke-linecap="round"/>')
    dashes(pts, color, width)


def badge(x, y, n, color):
    add(f'<circle cx="{x}" cy="{y}" r="18" fill="{color}" stroke="#ffffff" stroke-width="3"/>')
    text(x, y + 8, n, 22, "#ffffff", bold=True)


def tie(x, y, vertical=False):
    rect(x - 4, y - 15, 8, 30, "#212121") if vertical else rect(x - 15, y - 4, 30, 8, "#212121")


def hole(x, y):
    add(f'<circle cx="{x}" cy="{y}" r="8" fill="#37474f" stroke="#ffffff" stroke-width="2"/>')


rect(0, 0, W, H, "#ffffff")

# --- keep-clear zones and the front arrow
beam = [(525, 322), (430, 40), (770, 40), (675, 322)]
add(f'<polygon points="{" ".join(f"{x},{y}" for x, y in beam)}" fill="#eef2f5"/>')
dashes(beam, GREY, 2, 10, 8)
text(600, 150, "Sensor beam", 28, "#546e7a", bold=True)
text(600, 186, "keep wires out of it", 22, "#546e7a")
add('<path d="M 110 210 L 110 80" stroke="#263238" stroke-width="7" fill="none"/>')
add('<polygon points="110,42 90,84 130,84" fill="#263238"/>')
text(110, 246, "FRONT", 26, bold=True)

for x in (190, 884):  # 1 cm around each wheel
    dashes([(x, 545), (x + 126, 545), (x + 126, 815), (x, 815), (x, 545)], GREY, 2, 10, 8)
for x in (205, 910):
    rect(x, 560, 85, 240, "#263238", rx=14)
    for y in range(576, 800, 22):
        add(f'<line x1="{x + 6}" y1="{y}" x2="{x + 79}" y2="{y}" stroke="#455a64" stroke-width="4"/>')
rect(290, 620, 10, 120, "#fdd835", "#f9a825", 1)
rect(900, 620, 10, 120, "#fdd835", "#f9a825", 1)
text(200, 848, "Keep wires", 18, "#546e7a")
text(200, 870, "away from wheels", 18, "#546e7a")

# --- plate (red acrylic, drawn light so the bundles stand out)
add('<path d="M 230 470 Q 600 250 970 470 L 970 520 L 900 540 L 900 1190 Q 900 1250 840 1250 '
    'L 360 1250 Q 300 1250 300 1190 L 300 540 L 230 520 Z" fill="#f6c7c3" stroke="#c62828" stroke-width="3"/>')
add(f'<circle cx="600" cy="1200" r="30" fill="none" stroke="{GREY}" stroke-width="2"/>')
text(600, 1206, "caster", 16, "#546e7a")

# --- bundle 4 under the plate: each motor's twisted pair runs to a hole next to its OUT screws.
# Drawn before the boards, so the Arduino hides it, just as it does on the real car.
under([(300, 735), (310, 745), (310, 880), (621, 880), (621, 560)])
under([(900, 690), (834, 612)])

# --- battery holder (3 cells, as in the video)
rect(420, 900, 360, 230, "#212121", rx=10)
for y in (914, 984, 1054):
    rect(436, y, 328, 62, "#43a047", rx=30)
text(600, 1094, "18650 battery", 22, "#ffffff", bold=True)
rect(842, 1132, 48, 40, "#263238", rx=5)  # ON/OFF switch at the back right edge
rect(854, 1140, 24, 24, "#eceff1", rx=3)
text(915, 1145, "ON/OFF switch:", 20, anchor="start", bold=True)
text(915, 1169, "easy to reach", 18, anchor="start")

# --- Arduino Uno: car's left, USB at the back, digital pins on the outer edge
rect(320, 540, 230, 300, "#00878f", "#005f66", 2, 10)
rect(338, 815, 55, 53, "#b0bec5", "#78909c", 2, 3)  # USB
text(365, 860, "USB", 14)
rect(470, 818, 50, 48, "#263238", rx=4)  # power jack
add('<circle cx="352" cy="795" r="9" fill="#eceff1" stroke="#455a64" stroke-width="2"/>')  # RESET
for y, h in ((560, 90), (655, 112)):
    rect(328, y, 14, h, "#212121")  # digital header (outer edge)
for y, h in ((556, 68), (634, 90)):
    rect(528, y, 14, h, "#212121")  # analog + power header (inner edge)
text(352, 584, "D2–D5", 16, "#ffffff", "start", True)
# pin y positions (USB at the back): outer D2-D5 589-622, D6-D7 633-644, D8-D11 661-694, GND (next to 13) 728;
# inner (POWER) header from the front: VIN 640, GND 651, GND 663, 5V 673
text(352, 690, "D6–D11", 16, "#ffffff", "start", True)
text(365, 758, "GND next to 13", 16, "#ffffff", "start", True)
text(522, 646, "VIN", 16, "#ffffff", "end", True)
text(522, 680, "GND 5V", 16, "#ffffff", "end", True)
text(435, 802, "Arduino", 24, "#ffffff", bold=True)
text(435, 828, "Uno", 24, "#ffffff", bold=True)

# --- L298N: behind the sensor, pins and power screws at its front edge, heatsink at the back
rect(630, 470, 180, 180, "#c62828", "#7f0000", 2, 8)
rect(660, 592, 120, 52, "#212121")
for x in range(670, 776, 12):
    add(f'<line x1="{x}" y1="596" x2="{x}" y2="640" stroke="#555555" stroke-width="3"/>')
for i in range(6):
    rect(642 + i * 13, 478, 9, 12, "#212121")
for i in range(3):
    rect(732 + i * 25, 474, 22, 24, "#1976d2", "#0d47a1", 1, 2)
rect(630, 520, 20, 60, "#1976d2", "#0d47a1", 1, 2)  # OUT3/OUT4
rect(790, 520, 20, 60, "#1976d2", "#0d47a1", 1, 2)  # OUT1/OUT2
text(720, 552, "L298N", 24, "#ffffff", bold=True)
text(720, 676, "Heatsink gets warm:", 17, "#37474f")
text(720, 697, "no wires on top", 17, "#37474f")

# --- servo with the sensor on top, at the front edge
rect(560, 340, 80, 100, "#90caf9", "#1565c0", 2, 6)
rect(500, 352, 200, 20, "#1565c0", rx=3)
rect(515, 318, 66, 36, "#cfd8dc", "#78909c", 2, 8)
rect(619, 318, 66, 36, "#cfd8dc", "#78909c", 2, 8)
text(712, 404, "Sensor", 20, anchor="start", bold=True)
text(712, 426, "on the servo", 18, anchor="start")

# --- bundle 1: power. Battery -> switch -> L298N screws; wire 4 to VIN, wire 5 to the GND next to pin 13
band("M 780 945 L 820 945 L 820 1152 L 842 1152", "#212121", 15, core=POWER)
band("M 780 1060 L 866 1060", "#212121", 15, core=POWER)
band("M 866 1132 L 866 466 L 781 466 L 781 478", "#212121", 15, core=POWER)
band("M 866 745 L 600 745 L 600 640 L 548 640", "#212121", 15, core=POWER)
band("M 600 745 L 600 770 L 360 770 L 346 752 L 346 728", "#212121", 8)
# --- bundle 2: the 6 motor-control wires, flat like a ribbon, to D6-D11
band("M 679 480 C 679 505, 610 512, 560 515 S 470 540, 465 580 L 465 626 Q 465 652, 439 652 L 346 652", CONTROL, 16)
# --- bundle 3: sensor + servo. The slack loop sits right behind the sensor, before anything splits off,
# because the sensor turns. Then: D2/D3/D5, a 5V/GND branch, and the servo + to the L298N +5V screw (Section 7).
band("M 640 430 L 660 455 L 743 455 L 743 476", SENSOR, 8)
text(754, 449, "servo +", 15, anchor="start", bold=True)
band("M 500 440 L 572 490 L 572 668 L 548 668", SENSOR, 10)
band("M 596 384 C 566 384, 520 392, 506 422 C 490 456, 432 470, 432 510 L 432 580 Q 432 604, 408 604 L 346 604", SENSOR, 14)
add('<circle cx="530" cy="410" r="20" fill="none" stroke="#ffffff" stroke-width="22"/>')
add(f'<circle cx="530" cy="410" r="20" fill="none" stroke="{SENSOR}" stroke-width="14"/>')
add('<line x1="336" y1="396" x2="508" y2="408" stroke="#263238" stroke-width="2"/>')
text(330, 400, "slack loop", 18, anchor="end", bold=True)
# --- bundle 4 above the plate: from each hole to the OUT screws
band("M 621 560 L 632 552", MOTOR, 10)
band("M 834 612 L 834 552 L 810 552", MOTOR, 10)
hole(621, 560)
hole(834, 612)

for y in (1000, 800, 600):
    tie(866, y)
tie(740, 745, vertical=True)
tie(638, 506, vertical=True)
tie(432, 562)
tie(572, 590)
badge(866, 900, "1", POWER)
badge(465, 600, "2", CONTROL)
badge(432, 535, "3", SENSOR)
badge(560, 880, "4", MOTOR)
badge(830, 702, "4", MOTOR)

# --- legend
y = 1300
for x, n, c, label in ((50, "1", POWER, "Power"), (200, "2", CONTROL, "Motor control"),
                       (405, "3", SENSOR, "Sensor + servo"), (610, "4", MOTOR, "Motor wires")):
    badge(x, y, n, c)
    text(x + 26, y + 7, label, 20, anchor="start")
under([(790, y), (850, y)])
text(862, y + 7, "= under the plate", 20, anchor="start")
tie(1060, y, vertical=True)
text(1076, y + 7, "zip tie", 20, anchor="start")
text(W - 30, H - 18, "© 2026 Marrwan Gamal Danewar · New Mansoura University", 16, "#78909c", anchor="end")

svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n' + "\n".join(el) + "\n</svg>\n"
(OUT / "cable_routes.svg").write_text(svg, encoding="utf-8")
doc = pymupdf.open(OUT / "cable_routes.svg")
pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(2, 2))
pix.save(OUT / "cable_routes.png")
assert (pix.width, pix.height) == (2 * W, 2 * H), (pix.width, pix.height)
print("wrote", OUT / "cable_routes.png", pix.width, pix.height)
