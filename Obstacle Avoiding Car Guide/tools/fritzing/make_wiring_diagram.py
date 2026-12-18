# Obstacle-avoiding car | New Mansoura University
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
"""Builds wiring/obstacle_car_wiring.fzz (+ _breadboard.svg and .png) with tidy right-angle wires:
parts in rows, every wire in its own lane, no wire across a part.
Needs Fritzing 1.0.x installed. Run from the guide folder:  python tools/fritzing/make_wiring_diagram.py
Each wire's "via" = (first direction 'v' or 'h', [lane coordinates]); fzgen.ortho turns it into corners."""
import sys, os, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fzgen as F
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "parts", "")
WIRING = os.path.join(HERE, "..", "..", "wiring")

parts = [
    F.Part("uno", "arduino_Uno_Rev3(fix).fzp", 610, 350, title="Arduino Uno"),
    F.Part("l298n", "RCcar_L298N_Module_v1.fzp", 350, 120, custom_dir=P + "l298n", title="L298N motor driver"),
    F.Part("mR", "gear-motor_2.fzp", 68.9, 123, rot=180, title="RIGHT motor", label=(80, -24, 9)),
    F.Part("mL", "gear-motor_2.fzp", 541.3, 123, title="LEFT motor", label=(80, -24, 9)),
    F.Part("sonar", "hc-sr04_bf8299a_002.fzp", 900, 200, title="HC-SR04"),
    F.Part("servo", "Dagu DGServo 9g (Top view).fzp", 915, 110, title="SG90 servo", label=(192, 10, 9)),
    F.Part("bb", "miniBreadboard.fzp", 915.6 - 18.1, 400 + 18.1, rot=90, title="mini breadboard"),
    F.Part("bat", "RCcar_18650x3_Holder_v1.fzp", 0, 450, custom_dir=P + "battery", title="3 x 18650 battery"),
    F.Part("sw", "basic-toggle-switch.fzp", 320, 400, title="ON/OFF switch", label=(-105, 8, 9)),
]
RED, BLACK = "#cc1414", "#404040"
def W(a, ac, b, bc, color, via, title):
    return dict(a=a, ac=ac, b=b, bc=bc, color=color, via=via, title=title)

U, L = "uno", "l298n"
wires = [
    # power
    W("bat", "connector0", "sw", "connector1", RED, ("h", []), "1 battery + to switch"),
    W("sw", "connector2", L, "connector4", RED, ("v", [445, 363, 280]), "2 switch to L298N +12V"),
    W("bat", "connector1", L, "connector5", BLACK, ("h", [381, 288]), "3 battery - to L298N GND"),
    W(L, "connector4", U, "connector90", RED, ("v", [580]), "4 L298N +12V to Arduino VIN"),
    W(L, "connector5", U, "connector57", BLACK, ("v", [338]), "5 L298N GND to Arduino GND"),
    W(L, "connector6", "bb", "A1", RED, ("v", [600, 1105, 395]), "6 L298N +5V to breadboard 5V"),
    W(U, "connector89", "bb", "J1", BLACK, ("v", [555, 900, 395]), "7 Arduino GND to breadboard GND"),
    # motors
    W(L, "connector0", "mR", "connector1", RED, ("h", [330]), "8 OUT1 to right motor"),
    W(L, "connector1", "mR", "connector0", BLACK, ("h", [330]), "9 OUT2 to right motor"),
    W(L, "connector2", "mL", "connector0", BLACK, ("h", [522]), "10 OUT3 to left motor"),
    W(L, "connector3", "mL", "connector1", RED, ("h", [522]), "11 OUT4 to left motor"),
    # L298N control pins -> Arduino, a flat ribbon
    W(L, "connector7", U, "connector54", "#ab58a2", ("v", [329]), "12 ENA to D11"),
    W(L, "connector8", U, "connector53", "#418dd9", ("v", [320]), "13 IN1 to D10"),
    W(L, "connector9", U, "connector52", "#47cc79", ("v", [311]), "14 IN2 to D9"),
    W(L, "connector10", U, "connector51", "#ffe24d", ("v", [302]), "15 IN3 to D8"),
    W(L, "connector11", U, "connector68", "#33c4ff", ("v", [293]), "16 IN4 to D7"),
    W(L, "connector12", U, "connector67", "#999999", ("v", [284]), "17 ENB to D6"),
    # sensor: VCC loops over the sensor so TRIG/ECHO can leave to the left without crossing it
    W("sonar", "connector0", "bb", "C1", RED, ("v", [289, 890, 190, 1075, 375]), "18 sensor VCC to 5V"),
    W("sonar", "connector1", U, "connector64", "#ffb3d9", ("v", [300]), "19 TRIG to D3"),
    W("sonar", "connector2", U, "connector63", "#a38a00", ("v", [309]), "20 ECHO to D2"),
    W("sonar", "connector3", "bb", "H1", BLACK, ("v", [320]), "21 sensor GND to GND"),
    # servo
    W("servo", "connector2", U, "connector66", "#ff7033", ("h", []), "22 servo signal to D5"),
    W("servo", "connector1", "bb", "B1", RED, ("h", [935, 84, 1095, 385]), "23 servo + to 5V"),
    W("servo", "connector0", "bb", "G1", "#8c3b00", ("h", [943, 95, 1085, 330]), "24 servo - to GND"),
]
notes = [
    dict(x=0, y=0, w=320, h=80, lines=["<b>Obstacle-avoiding car: wiring</b>", "Pins match the sketches in code/.",
         "Arduino VIN goes to the L298N +12V screw.", "By Marrwan Gamal Danewar, New Mansoura University."]),
    dict(x=10, y=290, w=236, h=90, lines=["<b>Before wiring:</b> pull the ENA and ENB", "jumper caps off the L298N.",
         "Wire ENA/ENB on the IN1-IN4 row,", "never on the 5V pins behind them.", "Keep the 5V-EN jumper on."]),
    dict(x=880, y=615, w=230, h=48, lines=["<b>Breadboard</b>, top row:", "left 5 holes = GND, right 5 holes = 5V."]),
]
out_dir = tempfile.mkdtemp(prefix="fz_")
final, svg, pos = F.build(out_dir, "obstacle_car_wiring", parts, wires, notes)
import pymupdf
for f in (final, svg):
    shutil.copy(f, WIRING)
page = pymupdf.open(svg)[0]
zoom = 2400 / page.rect.width
page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False).save(os.path.join(WIRING, "obstacle_car_wiring.png"))
shutil.rmtree(out_dir, ignore_errors=True)
print("wrote wiring/obstacle_car_wiring.fzz, _breadboard.svg and .png")
