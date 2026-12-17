# Obstacle-avoiding car | New Mansoura University
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
"""Draws the report's figures into figures/: diagrams as hand-written SVG, charts with matplotlib,
and the photo pairs with Pillow. Run by build_report.py; every number comes from DATA below."""
import math, os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))          # the "Obstacle Avoiding Car" folder
OUT = os.path.join(HERE, "figures")
CREDIT = "(c) 2026 Marrwan Gamal Danewar. All rights reserved."

# the colours of the slides and the lesson page
INK, MUTED, RED, RULE, PANEL = "#16191D", "#525A63", "#C81E16", "#D2D7DC", "#E4E7EA"
PWR, V5, SIG, GREEN = "#D62828", "#F08A24", "#2F6FD0", "#2E9E4F"
FONT = "Segoe UI, Arial, sans-serif"

# measured in the Webots simulation (see the report's Results and Turning sections)
DATA = {
    "crashes": {"Video code": (118, 73, 9), "Upgraded code": (23, 6, 5)},   # front, back, side
    "stuck_s": {"Video code": 371, "Upgraded code": 7},                     # of 1,440 s
    "distance_m": {"Video code": 426, "Upgraded code": 374},
    "turn_right": {200: 69.2, 250: 97.2, 300: 118.9, 400: 160.6, 900: 354.2},
    "turn_left": {200: 75.5, 250: 95.6, 300: 114.7, 400: 161.9},
}
TOTAL_S = 6 * 240


# ---------- tiny SVG helpers ----------
def T(x, y, s, size=13, anchor="start", weight="normal", fill=INK, family=FONT, style=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
            f'fill="{fill}" font-family="{family}" {style}>{escape(s)}</text>')


def box(x, y, w, h, title, sub=None, fill="#FFFFFF", stroke=INK, r=7, tsize=14, tfill=INK, sfill=MUTED):
    cy = y + h / 2 + (-3 if sub else 5)
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
    out += T(x + w / 2, cy, title, tsize, "middle", "600", tfill)
    if sub:
        out += T(x + w / 2, cy + 17, sub, 11, "middle", fill=sfill)
    return out


def line(pts, color=INK, width=2, arrow=None, dash=None):
    d = " ".join(f"{'M' if i == 0 else 'L'}{x},{y}" for i, (x, y) in enumerate(pts))
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    out = (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
           f'stroke-linejoin="round" stroke-linecap="round"{extra}/>')
    if arrow:  # a filled head drawn as its own triangle: renders the same everywhere
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        out += head(x2, y2, math.atan2(y2 - y1, x2 - x1), color, 6 + width * 1.6)
    return out


def head(x, y, ang, color, size=10):
    a, b = ang + math.radians(152), ang - math.radians(152)
    return (f'<path d="M{x:.1f},{y:.1f} L{x + size * math.cos(a):.1f},{y + size * math.sin(a):.1f} '
            f'L{x + size * math.cos(b):.1f},{y + size * math.sin(b):.1f} z" fill="{color}"/>')


def save(name, w, h, body, label):
    svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n<!-- {label}. {CREDIT} -->\n'
           f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
           f'<title>{escape(label)}</title><desc>{CREDIT}</desc>{body}</svg>\n')
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


def car(cx, cy, s=1.0, wheel_arrows=None):
    """The red 3-wheel car from above, facing up. wheel_arrows = (left, right): +1 forward, -1 back."""
    p = lambda x, y: f"{cx + x * s:.1f},{cy + y * s:.1f}"
    out = (f'<path d="M{p(-46, 52)} L{p(-46, -20)} Q{p(-46, -56)} {p(0, -60)} Q{p(46, -56)} {p(46, -20)} '
           f'L{p(46, 52)} Q{p(0, 62)} {p(-46, 52)} z" fill="#D63A2F" stroke="#8E1F17" stroke-width="{1.6 * s:.1f}"/>')
    for sx in (-1, 1):  # the 2 driven wheels sit at the front
        out += (f'<rect x="{cx + (sx * 55 - 9) * s:.1f}" y="{cy - 40 * s:.1f}" width="{18 * s:.1f}" '
                f'height="{40 * s:.1f}" rx="{4 * s:.1f}" fill="#22262B"/>')
    out += f'<circle cx="{cx}" cy="{cy + 44 * s:.1f}" r="{7 * s:.1f}" fill="#22262B"/>'            # ball caster
    for i in range(3):  # the 3 green 18650 cells at the back
        out += (f'<rect x="{cx - 27 * s:.1f}" y="{cy + (8 + i * 11) * s:.1f}" width="{54 * s:.1f}" '
                f'height="{9 * s:.1f}" rx="{4 * s:.1f}" fill="#3FAE5A" stroke="#257A3A" stroke-width="{0.8 * s:.1f}"/>')
    out += (f'<rect x="{cx - 24 * s:.1f}" y="{cy - 28 * s:.1f}" width="{48 * s:.1f}" height="{30 * s:.1f}" '
            f'rx="{3 * s:.1f}" fill="#1D5FA8"/>')                                                 # Arduino
    out += (f'<rect x="{cx - 17 * s:.1f}" y="{cy - 66 * s:.1f}" width="{34 * s:.1f}" height="{10 * s:.1f}" '
            f'rx="{2 * s:.1f}" fill="{SIG}"/>')                                                   # HC-SR04
    for sx in (-1, 1):
        out += f'<circle cx="{cx + sx * 9 * s:.1f}" cy="{cy - 67 * s:.1f}" r="{5 * s:.1f}" fill="#C9CED4"/>'
    if wheel_arrows:
        for sx, d in zip((-1, 1), wheel_arrows):
            x = cx + sx * 76 * s
            col = GREEN if d > 0 else PWR
            y0, y1 = (cy + 2 * s, cy - 44 * s) if d > 0 else (cy - 44 * s, cy + 2 * s)
            out += line([(x, y0), (x, y1)], col, 3.2 * s, arrow=True)
    return out


# ---------- the figures ----------
def fig_system():
    b = ""
    b += box(15, 40, 150, 70, "Battery", "3 × 18650 cells · 11.1 V", fill="#FFF4F2", stroke=PWR)
    b += box(205, 50, 90, 50, "Switch")
    b += box(370, 20, 240, 150, "L298N", "motor driver")
    b += T(490, 142, "+12V in · 5 V out · OUT1–OUT4", 11, "middle", fill=MUTED)
    b += box(655, 25, 115, 55, "Right motor", "OUT1, OUT2")
    b += box(655, 110, 115, 55, "Left motor", "OUT3, OUT4")
    b += box(370, 290, 240, 110, "Arduino Uno R3", "runs the code, over and over", fill="#F2F6FC", stroke=SIG)
    b += box(30, 225, 135, 65, "HC-SR04", "ultrasonic sensor")
    b += box(30, 335, 135, 65, "SG90 servo", "turns the sensor")
    # battery power
    b += line([(165, 75), (205, 75)], PWR, 4)
    b += line([(295, 75), (370, 75)], PWR, 4, arrow=True) + T(332, 66, "+12V in", 11, "middle", fill=PWR)
    b += line([(595, 170), (595, 290)], PWR, 4, arrow=True) + T(603, 235, "+12V → VIN", 11, fill=PWR)
    # motor outputs
    b += line([(610, 52), (655, 52)], INK, 3, arrow=True) + line([(610, 137), (655, 137)], INK, 3, arrow=True)
    # 5 V through the breadboard
    b += line([(395, 170), (395, 205), (97, 205), (97, 225)], V5, 3, arrow=True)
    b += line([(97, 205), (12, 205), (12, 367), (30, 367)], V5, 3, arrow=True)
    b += T(250, 198, "5 V and GND, through the breadboard", 11, "middle", fill="#B45F0C")
    # signals
    b += line([(450, 290), (450, 170)], SIG, 2.5, arrow=True)
    b += T(458, 222, "ENA 11 · IN1 10 · IN2 9", 11, fill=SIG) + T(458, 238, "IN3 8 · IN4 7 · ENB 6", 11, fill=SIG)
    b += line([(370, 315), (255, 315), (255, 257), (165, 257)], SIG, 2.5, arrow=True)
    b += T(210, 250, "D3 trig · D2 echo", 11, "middle", fill=SIG)
    b += line([(370, 367), (165, 367)], SIG, 2.5, arrow=True) + T(268, 360, "D5 signal", 11, "middle", fill=SIG)
    # legend
    y = 438
    for i, (col, w, s) in enumerate([(PWR, 4, "battery power"), (V5, 3, "5 V"), (INK, 3, "to the motors"),
                                     (SIG, 2.5, "signals from the Arduino")]):
        x = (15, 145, 215, 345)[i]
        b += line([(x, y - 4), (x + 28, y - 4)], col, w) + T(x + 36, y, s, 11.5, fill=MUTED)
    b += T(770, y, "All grounds (GND) are joined.", 11.5, "end", fill=MUTED)
    save("fig_system.svg", 780, 450, b, "Block diagram: how the parts of the car connect")


def arc(cx, cy, r, a0, a1, color, width=2.2, dash=None):
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 0 1 {x1:.1f},{y1:.1f}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round"{extra}/>')


def fig_sonar():
    b = ""
    # the sensor, side on, facing right
    b += '<rect x="34" y="38" width="14" height="114" rx="3" fill="#1D5FA8"/>'
    for y, lab in ((72, "T"), (118, "R")):
        b += f'<rect x="48" y="{y - 16}" width="24" height="32" rx="4" fill="#C9CED4" stroke="#8A929B"/>'
        b += T(60, y + 5, lab, 12, "middle", "700", INK)
    b += T(52, 172, "HC-SR04", 12, "middle", "600")
    # the obstacle
    b += f'<rect x="520" y="26" width="28" height="134" rx="3" fill="{PANEL}" stroke="{MUTED}" stroke-width="1.4"/>'
    b += T(534, 18, "obstacle", 12, "middle", fill=MUTED)
    for r in (16, 28, 40):                               # sound leaves T ...
        b += arc(72, 72, r, -32, 32, PWR, 2)
        b += arc(520, 118, r, 148, 212, SIG, 2)            # ... and bounces back from the obstacle
    b += line([(118, 72), (516, 72)], PWR, 2.4, arrow=True)
    b += line([(474, 118), (78, 118)], SIG, 2.4, arrow=True, dash="7 5")
    b += T(300, 62, "sound out (a short click)", 12, "middle", fill=PWR)
    b += T(300, 140, "echo back", 12, "middle", fill=SIG)
    b += line([(84, 188), (512, 188)], INK, 1.4, arrow=True) + line([(512, 188), (84, 188)], INK, 1.4, arrow=True)
    b += f'<rect x="270" y="180" width="56" height="16" fill="#FFFFFF"/>' + T(298, 193, "d", 14, "middle", "700")
    # the formula
    b += f'<rect x="585" y="34" width="185" height="126" rx="8" fill="#FFF4F2" stroke="{RED}" stroke-width="1.4"/>'
    b += T(677, 64, "d = t × 0.034 ÷ 2", 16, "middle", "700", RED, family="Consolas, monospace")
    b += T(600, 94, "t: echo time in µs", 11.5, fill=INK)
    b += T(600, 114, "0.034 cm per µs: speed of sound", 11.5, fill=INK)
    b += T(600, 134, "÷ 2: there and back", 11.5, fill=INK)
    # timing diagram
    b += T(20, 248, "TRIG (pin 3)", 12, weight="600") + T(20, 308, "ECHO (pin 2)", 12, weight="600")
    b += line([(130, 252), (170, 252), (170, 228), (200, 228), (200, 252), (760, 252)], PWR, 2.2)
    b += T(185, 220, "10 µs", 11, "middle", fill=PWR)
    b += line([(130, 312), (230, 312), (230, 284), (560, 284), (560, 312), (760, 312)], SIG, 2.2)
    b += T(395, 278, "high for t µs: 1,176 µs for 20 cm, 1,470 µs for 25 cm", 11.5, "middle", fill=SIG)
    b += T(760, 336, "No echo within 25,000 µs: the code returns 200, “nothing close”.", 11.5, "end", fill=MUTED)
    save("fig_sonar.svg", 780, 345, b, "How the ultrasonic sensor measures distance")


def ray(x, y, deg, length, color, width=2.4, dash=None):
    ex, ey = x + length * math.cos(math.radians(deg)), y - length * math.sin(math.radians(deg))
    return line([(x, y), (ex, ey)], color, width, arrow=True, dash=dash), (ex, ey)


def fig_scan():
    b = ""
    for px, title in ((0, "When something is close (video code)"), (395, "While driving (upgraded code)")):
        b += f'<rect x="{px + 4}" y="4" width="381" height="322" rx="10" fill="#FAFAFB" stroke="{RULE}"/>'
        b += T(px + 194, 30, title, 13.5, "middle", "600")
    # (a) look right, then left
    sx, sy = 194, 195
    b += car(sx, sy + 56, 0.85)
    for deg, lab, anchor, dx, dy in ((10, "write(10): right", "end", 8, -10), (170, "write(170): left", "start", -8, -10),
                                     (90, "write(90): ahead", "start", 8, 4)):
        r, (ex, ey) = ray(sx, sy, deg, 150, RED if deg != 90 else INK)
        b += r + T(ex + dx, ey + dy, lab, 11.5, anchor, fill=RED if deg != 90 else INK, family="Consolas, monospace")
    b += T(194, 320, "1 look right · 2 look left · 3 turn to the side with more space", 11, "middle", fill=MUTED)
    # (b) scan while driving
    sx, sy = 589, 195
    b += car(sx, sy + 56, 0.85)
    for deg, lab, anchor, dx, dy in ((90, "1 and 3: ahead (90)", "start", 8, 2), (125, "2: 35° left (125)", "end", -6, -4),
                                     (55, "4: 35° right (55)", "start", 6, -4)):
        r, (ex, ey) = ray(sx, sy, deg, 150, SIG)
        b += r + T(ex + dx, ey + dy, lab, 11.5, anchor, fill=SIG)
    b += arc(sx, sy, 62, -125, -90, SIG, 1.6) + T(sx - 22, sy - 72, "35°", 11, "middle", fill=SIG)
    b += arc(sx, sy, 62, -90, -55, SIG, 1.6) + T(sx + 22, sy - 72, "35°", 11, "middle", fill=SIG)
    b += T(589, 320, "100 ms at each angle, round and round", 11, "middle", fill=MUTED)
    save("fig_scan.svg", 780, 330, b, "Where the servo points the sensor")


def fig_moves():
    b = ""
    moves = [("Forward", (1, 1), ("IN1 HIGH · IN2 LOW", "IN3 HIGH · IN4 LOW"), 0),
             ("Backward", (-1, -1), ("IN1 LOW · IN2 HIGH", "IN3 LOW · IN4 HIGH"), 0),
             ("Turn right", (1, -1), ("IN1 LOW · IN2 HIGH", "IN3 HIGH · IN4 LOW"), 1),
             ("Turn left", (-1, 1), ("IN1 HIGH · IN2 LOW", "IN3 LOW · IN4 HIGH"), -1)]
    for i, (name, arrows, pins, spin) in enumerate(moves):
        cx = 97 + i * 195
        b += f'<rect x="{cx - 92}" y="4" width="184" height="262" rx="10" fill="#FAFAFB" stroke="{RULE}"/>'
        b += car(cx, 100, 0.8, wheel_arrows=arrows)
        if spin:  # a curved arrow round the car shows the spin
            a0, a1 = (-60, 20) if spin > 0 else (240, 160)
            b += arc(cx, 100, 82, min(a0, a1), max(a0, a1), SIG, 2.2)
            ang = math.radians(a1)
            hx, hy = cx + 82 * math.cos(ang), 100 + 82 * math.sin(ang)
            b += head(hx, hy, ang + (math.pi / 2 if spin > 0 else -math.pi / 2), SIG, 11)
        b += T(cx, 196, name, 14, "middle", "700")
        b += T(cx, 220, "Right: " + pins[0], 10.5, "middle", fill=INK, family="Consolas, monospace")
        b += T(cx, 240, "Left:  " + pins[1], 10.5, "middle", fill=INK, family="Consolas, monospace")
    b += line([(10, 290), (38, 290)], GREEN, 3.2, arrow=True) + T(46, 294, "wheel turns forward", 11.5, fill=MUTED)
    b += line([(210, 290), (238, 290)], PWR, 3.2, arrow=True) + T(246, 294, "wheel turns backward", 11.5, fill=MUTED)
    b += T(770, 294, "ENA and ENB set the speed: 140 of 255 for both motors.", 11.5, "end", fill=MUTED)
    save("fig_moves.svg", 780, 302, b, "The four moves and the L298N pins for each")


def diamond(cx, cy, w, h, s1, s2=None):
    pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
    out = f'<polygon points="{pts}" fill="#FFF4F2" stroke="{RED}" stroke-width="1.6"/>'
    if s2:
        return out + T(cx, cy - 3, s1, 13, "middle", "600") + T(cx, cy + 14, s2, 13, "middle", "600")
    return out + T(cx, cy + 5, s1, 13, "middle", "600")


def fig_flow():
    b, X = "", 300
    b += f'<rect x="{X - 120}" y="12" width="240" height="40" rx="20" fill="{PANEL}" stroke="{MUTED}" stroke-width="1.4"/>'
    b += T(X, 37, "Start: servo points ahead", 13, "middle", "600")
    b += line([(X, 52), (X, 85)], INK, 1.8, arrow=True)
    b += box(X - 110, 85, 220, 42, "Measure the distance ahead")
    b += line([(X, 127), (X, 160)], INK, 1.8, arrow=True)
    b += diamond(X, 205, 240, 90, "Anything closer", "than 25 cm?")
    b += line([(X + 120, 205), (470, 205)], INK, 1.8, arrow=True) + T(445, 197, "no", 12, "middle", fill=MUTED)
    b += box(470, 184, 170, 42, "Drive forward", fill=GREEN, stroke=GREEN, tfill="#FFFFFF")
    b += line([(555, 184), (555, 106), (X + 110, 106)], INK, 1.8, arrow=True)
    b += line([(X, 250), (X, 285)], INK, 1.8, arrow=True) + T(X + 14, 272, "yes", 12, fill=MUTED)
    b += box(X - 125, 285, 250, 42, "Stop, then back up 350 ms", fill=RED, stroke=RED, tfill="#FFFFFF")
    b += line([(X, 327), (X, 357)], INK, 1.8, arrow=True)
    b += box(X - 125, 357, 250, 42, "Look right (10°), then left (170°)")
    b += line([(X, 399), (X, 430)], INK, 1.8, arrow=True)
    b += diamond(X, 475, 240, 90, "More space", "on the right?")
    b += line([(X - 120, 475), (170, 475), (170, 510)], INK, 1.8, arrow=True) + T(X - 135, 467, "yes", 12, "middle", fill=MUTED)
    b += line([(X + 120, 475), (430, 475), (430, 510)], INK, 1.8, arrow=True) + T(X + 135, 467, "no", 12, "middle", fill=MUTED)
    b += box(95, 510, 150, 42, "Turn right 400 ms")
    b += box(355, 510, 150, 42, "Turn left 400 ms")
    b += line([(170, 552), (170, 575), (30, 575)], INK, 1.8) + line([(430, 552), (430, 575), (170, 575)], INK, 1.8)
    b += line([(30, 575), (30, 106), (X - 110, 106)], INK, 1.8, arrow=True)
    b += T(40, 340, "start again", 11.5, fill=MUTED, style='transform="rotate(-90 40 340)"')
    b += T(565, 150, "measure again", 11.5, fill=MUTED)
    save("fig_flow.svg", 660, 590, b, "The decision loop of the car code")


def fig_stuck():
    b = ""
    x0, y0, w, h = 70, 30, 520, 180          # plot area
    sx = lambda t: x0 + t / 4.0 * w          # 0..4 s
    sy = lambda d: y0 + h - d / 140 * h      # 0..140 cm
    b += line([(x0, y0), (x0, y0 + h), (x0 + w, y0 + h)], INK, 1.4)
    for d in (0, 50, 100):
        b += T(x0 - 8, sy(d) + 4, f"{d}", 11, "end", fill=MUTED)
    for t in range(5):
        b += T(sx(t), y0 + h + 18, f"{t} s", 11, "middle", fill=MUTED)
    b += T(x0 - 52, y0 + h / 2, "distance ahead (cm)", 11, "middle", fill=MUTED,
           style=f'transform="rotate(-90 {x0 - 52} {y0 + h / 2})"')
    b += f'<rect x="{sx(1.2):.1f}" y="{y0}" width="{sx(2.7) - sx(1.2):.1f}" height="{h}" fill="#FFF4F2"/>'
    pts = [(0, 120), (1.2, 62), (2.7, 60)]
    b += line([(sx(t), sy(d)) for t, d in pts], SIG, 2.6)
    for t in (0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4):
        d = 120 - t / 1.2 * 58 if t <= 1.2 else 62 - (t - 1.2) / 1.5 * 2
        b += f'<circle cx="{sx(t):.1f}" cy="{sy(d):.1f}" r="3.6" fill="{SIG}"/>'
    b += line([(sx(1.2), y0 + 22), (sx(2.7), y0 + 22)], RED, 1.4, arrow=True)
    b += line([(sx(2.7), y0 + 22), (sx(1.2), y0 + 22)], RED, 1.4, arrow=True)
    b += T((sx(1.2) + sx(2.7)) / 2, y0 + 16, "1.5 s with less than 5 cm change", 11.5, "middle", "600", RED)
    b += line([(sx(2.7), sy(60) - 14), (sx(2.7), y0 + h)], RED, 1.6, dash="4 3")
    b += T(sx(0.15), sy(120) - 12, "driving: the distance falls", 11.5, fill=SIG)
    b += T((sx(1.2) + sx(2.7)) / 2, sy(60) + 30, "a wheel rubs a box:", 11.5, "middle", fill=INK)
    b += T((sx(1.2) + sx(2.7)) / 2, sy(60) + 46, "nothing changes", 11.5, "middle", fill=INK)
    # what happens next
    b += f'<rect x="610" y="70" width="160" height="96" rx="8" fill="{RED}"/>'
    b += T(690, 100, "Stuck!", 15, "middle", "700", "#FFFFFF")
    b += T(690, 124, "back up, look,", 12, "middle", fill="#FFFFFF") + T(690, 142, "and turn", 12, "middle", fill="#FFFFFF")
    b += line([(sx(2.7) + 4, 118), (606, 118)], RED, 1.8, arrow=True)
    b += T(780, 248, "A drawing of the idea, not measured data.", 11, "end", fill=MUTED)
    save("fig_stuck.svg", 780, 256, b, "The stuck check of the upgraded code")


# ---------- charts ----------
def _mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"svg.fonttype": "none", "font.family": "Segoe UI", "font.size": 9.5,
                         "axes.edgecolor": "#8A929B", "axes.labelcolor": MUTED, "xtick.color": MUTED,
                         "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                         "svg.hashsalt": "obstacle-car"})
    return plt


def _savefig(fig, name, title):
    fig.savefig(os.path.join(OUT, name), format="svg", bbox_inches="tight",
                metadata={"Title": title, "Creator": "Marrwan Gamal Danewar", "Rights": CREDIT, "Date": None})


def fig_results():
    plt = _mpl()
    names = list(DATA["crashes"])
    fig, axs = plt.subplots(1, 3, figsize=(7.8, 2.7), gridspec_kw={"wspace": 0.55})
    ax = axs[0]
    bottoms = [0, 0]
    for k, (lab, col) in enumerate((("front", RED), ("back", V5), ("side", "#8A929B"))):
        vals = [DATA["crashes"][n][k] for n in names]
        ax.bar(names, vals, 0.55, bottom=bottoms, color=col, label=lab)
        bottoms = [b + v for b, v in zip(bottoms, vals)]
    for i, tot in enumerate(bottoms):
        ax.text(i, tot + 5, f"{tot}", ha="center", fontsize=11, fontweight="bold", color=INK)
    ax.set_title("Crashes", loc="left", fontsize=11, color=INK, fontweight="bold")
    ax.set_ylim(0, 235)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    for ax, key, title, fmt in ((axs[1], "stuck_s", "Time stuck (s)", lambda v: f"{v} s\n{v / TOTAL_S:.0%}" if v / TOTAL_S >= 0.01 else f"{v} s\nunder 1%"),
                                (axs[2], "distance_m", "Distance driven (m)", lambda v: f"{v} m")):
        vals = [DATA[key][n] for n in names]
        ax.bar(names, vals, 0.55, color=["#8A929B", RED])
        for i, v in enumerate(vals):
            ax.text(i, v + max(vals) * 0.03, fmt(v), ha="center", va="bottom", fontsize=9.5, linespacing=1.15, fontweight="bold", color=INK)
        ax.set_title(title, loc="left", fontsize=11, color=INK, fontweight="bold")
        ax.set_ylim(0, max(vals) * 1.32)
    for ax in axs:
        ax.tick_params(axis="x", labelsize=9, colors=INK)
    _savefig(fig, "fig_results.svg", "Driving results: video code against upgraded code")
    plt.close(fig)


def fig_turns():
    plt = _mpl()
    fig, ax = plt.subplots(figsize=(7.4, 3.1))
    r, l = DATA["turn_right"], DATA["turn_left"]
    ax.axhline(90, color="#8A929B", lw=1, ls="--")
    ax.text(915, 96, "90°: a right angle", ha="right", fontsize=9, color=MUTED)
    ax.plot(list(r), list(r.values()), "-o", color=RED, lw=1.8, ms=6, label="turn right")
    ax.plot(list(l), list(l.values()), "--s", color=SIG, lw=1.6, ms=5.5, label="turn left")
    ax.annotate("250 ms: about 96°", xy=(250, 96), xytext=(300, 30), fontsize=9.5, color=INK, fontweight="bold",
                arrowprops={"arrowstyle": "-", "color": INK, "lw": 0.8})
    ax.annotate("400 ms (the video): about 161°", xy=(400, 161), xytext=(470, 122), fontsize=9.5, color=INK,
                fontweight="bold", arrowprops={"arrowstyle": "-", "color": INK, "lw": 0.8})
    ax.set_xlim(150, 950)
    ax.set_ylim(0, 380)
    ax.set_yticks([0, 90, 180, 270, 360])
    ax.set_yticklabels([f"{v}°" for v in (0, 90, 180, 270, 360)])
    ax.set_xlabel("turn time: the delay inside turnRight() and turnLeft() (ms)")
    ax.set_ylabel("angle turned")
    ax.legend(frameon=False, loc="upper left")
    ax.grid(axis="y", color="#E4E7EA", lw=0.8)
    ax.set_axisbelow(True)
    _savefig(fig, "fig_turns.svg", "Angle turned against turn time")
    plt.close(fig)


# ---------- photo pairs ----------
def photo_pairs():
    from PIL import Image
    def pair(left, right, name, h=720, gap=24):
        ims = []
        for im in (left, right):
            im = im.convert("RGB")
            ims.append(im.resize((round(im.width * h / im.height), h), Image.LANCZOS))
        out = Image.new("RGB", (ims[0].width + gap + ims[1].width, h), "white")
        out.paste(ims[0], (0, 0))
        out.paste(ims[1], (ims[0].width + gap, 0))
        exif = Image.Exif()
        exif[0x013B], exif[0x8298] = "Marrwan Gamal Danewar", CREDIT        # Artist, Copyright
        exif[0x010E] = "Obstacle-avoiding car, New Mansoura University."      # ImageDescription
        out.save(os.path.join(OUT, name), quality=90, optimize=True, progressive=True, exif=exif)
    real = Image.open(os.path.join(ROOT, "Obstacle Avoiding Car Guide", "photos", "my_car.jpg"))
    real = real.crop((0, 330, 900, 1110))                  # the car, without most of the street
    pair(real, Image.open(os.path.join(ROOT, "Lesson", "img", "sim_car.jpg")), "twin.jpg")
    pair(Image.open(os.path.join(ROOT, "Lesson", "img", "step1.jpg")),
         Image.open(os.path.join(ROOT, "Lesson", "img", "step2.jpg")), "tests.jpg")


def build_all():
    os.makedirs(OUT, exist_ok=True)
    for f in (fig_system, fig_sonar, fig_scan, fig_moves, fig_flow, fig_stuck, fig_results, fig_turns, photo_pairs):
        f()


if __name__ == "__main__":
    build_all()
    print("figures written to", OUT)
