# Obstacle-avoiding car | New Mansoura University
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
"""Builds the A4 project report PDF, then checks the PDF itself.
usage: python build_report.py        (run from anywhere; needs weasyprint, matplotlib, pillow, pymupdf)"""
import html, os, re, sys
from weasyprint import HTML

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figures  # noqa: E402

HERE = figures.HERE
ROOT = figures.ROOT
PDF = os.path.join(ROOT, "Report", "Obstacle Avoiding Car - Project Report.pdf")
REPO = "https://github.com/marrwan2005-coder/obstacle-avoiding-car"
NAME = "Marrwan Gamal Danewar"
SKETCH = os.path.join(ROOT, "Obstacle Avoiding Car Guide", "code", "step4_obstacle_car_upgraded",
                      "step4_obstacle_car_upgraded.ino")
rel = lambda *p: "../../" + "/".join(p)          # a repo file, seen from Report/source

# id, picture, caption. The order here is the order in the report: figure numbers follow it.
FIGS = [
    ("system", "figures/fig_system.svg", "How the parts connect. Red lines carry battery power, orange lines 5 V, "
     "black lines power to the motors, and blue lines signals from the Arduino."),
    ("wiring", rel("Obstacle Avoiding Car Guide", "wiring", "obstacle_car_wiring.png"),
     "The full wiring diagram, drawn in Fritzing: 24 wires. The build guide lists each one."),
    ("sonar", "figures/fig_sonar.svg", "How the HC-SR04 measures distance. The code sends a 10 µs pulse on TRIG, "
     "then times how long ECHO stays high."),
    ("scan", "figures/fig_scan.svg", "Where the servo points the sensor. Left: the base code looks right and left "
     "only when something is close. Right: the upgraded code also scans while it drives."),
    ("moves", "figures/fig_moves.svg", "The four moves, and the L298N pins for each. Turning the two wheels "
     "opposite ways spins the car on the spot."),
    ("flow", "figures/fig_flow.svg", "The decision loop of the base car code (step3_obstacle_car.ino): "
     "one question, two paths."),
    ("stuck", "figures/fig_stuck.svg", "The stuck check of the upgraded code: if the distance ahead stops "
     "changing for 1.5 s, the car backs up and turns."),
    ("twin", "figures/twin.jpg", "The real car (left) and its model in Webots (right): the same plate, "
     "wheels, sensor height and pins."),
    ("arena", rel("Lesson", "img", "upgraded_code.jpg"), "The Webots test arena from above. The referee’s "
     "scoreboard at the top counts crashes and the time stuck."),
    ("tests", "figures/tests.jpg", "The two hardware tests in the simulation. Left: Step 1 drives forward 1 m, "
     "back 1 m, then spins right and left. Right: Step 2, with the car parked 20 cm from the blue box."),
    ("results", "figures/fig_results.svg", "Driving results for each program over the same 6 starts × 240 s "
     "(1,440 s)."),
    ("side", rel("Lesson", "img", "side_by_side.jpg"), "The same start, 30 s in: the base code (left) "
     "already has 4 crashes; the upgraded code (right) has none."),
    ("turns", "figures/fig_turns.svg", "Angle turned against turn time: 9 timed spins of the red 3-wheel car "
     "in Webots."),
]
FIG_NO = {fid: i + 1 for i, (fid, _, _) in enumerate(FIGS)}

CSS = """
@page { size: A4; margin: 24mm 20mm 22mm 20mm;
  @top-left { content: string(chapter); font: 8pt 'Segoe UI', sans-serif; color: #8A929B; }
  @top-right { content: "Obstacle-Avoiding Car · Project report"; font: 8pt 'Segoe UI', sans-serif; color: #8A929B; }
  @bottom-left { content: "© 2026 Marrwan Gamal Danewar. All rights reserved."; font: 7.5pt 'Segoe UI', sans-serif; color: #8A929B; }
  @bottom-right { content: "page " counter(page) " of " counter(pages); font: 7.5pt 'Segoe UI', sans-serif; color: #8A929B; } }
@page cover { margin: 0; @top-left { content: none; } @top-right { content: none; }
  @bottom-left { content: none; } @bottom-right { content: none; } }
@page front { @top-left { content: none; } }
html { font: 10.5pt/1.5 'Segoe UI', sans-serif; color: #16191D; }
body { margin: 0; }
h1, h2, .title { font-family: Georgia, serif; font-weight: bold; color: #16191D; }
h1 { font-size: 19pt; line-height: 1.2; margin: 9mm 0 3mm; padding-bottom: 2mm; border-bottom: 1.2pt solid #C81E16;
     string-set: chapter content(text); break-after: avoid; }
h1 .num { color: #C81E16; }
h2 { font-size: 12.5pt; margin: 6mm 0 2mm; break-after: avoid; }
p { margin: 0 0 2.6mm; orphans: 3; widows: 3; }
ul, ol { margin: 0 0 3mm; padding-left: 6mm; }
li { margin: 0 0 1.2mm; }
a { color: inherit; text-decoration: none; }
code { font: 9pt Consolas, monospace; background: #F1F2F4; padding: 0 1.2pt; border-radius: 2pt; }
.newpage { break-before: page; }
figure { margin: 4mm 0 5mm; break-inside: avoid; }
figure img { display: block; width: 100%; }
figure.photo img { border-radius: 2mm; }
figcaption { font-size: 9pt; line-height: 1.4; color: #525A63; margin-top: 2.2mm; }
figcaption b { color: #16191D; }
table { width: 100%; border-collapse: collapse; font-size: 9.4pt; line-height: 1.4; margin: 2mm 0 5mm; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th { text-align: left; font-weight: 600; border-bottom: 1.1pt solid #16191D; padding: 3pt 6pt 3pt 0; }
td { border-bottom: 0.5pt solid #D2D7DC; padding: 3.5pt 6pt 3.5pt 0; vertical-align: top; }
td.n, th.n { text-align: right; }
.cap { font-size: 9pt; color: #525A63; margin: 3mm 0 1mm; }
.cap b { color: #16191D; }
.note { border-left: 3pt solid #C81E16; background: #FFF4F2; padding: 3mm 4mm; margin: 4mm 0; break-inside: avoid; }
.note p:last-child { margin: 0; }
.eq { font: bold 12.5pt Consolas, monospace; color: #C81E16; text-align: center; margin: 4mm 0; }
pre { font: 8.2pt/1.42 Consolas, monospace; background: #F4F5F6; border-left: 2.5pt solid #D2D7DC;
      padding: 2.5mm 3.5mm; margin: 2mm 0 4mm; white-space: pre-wrap; }
pre.short { break-inside: avoid; }
pre .l { display: block; }
pre .new { background: #FDECEA; color: #8E1F17; }
.toc { margin: 0 0 6mm; padding: 0; list-style: none; }
.toc { font-size: 10pt; }
.toc li { margin: 0 0 0.9mm; }
.toc li.sub { padding-left: 7mm; font-size: 9.2pt; color: #525A63; }
.toc a::after { content: leader('.') target-counter(attr(href), page); color: #525A63; }
.abstract { font-size: 10.5pt; }
.keywords { font-size: 9.3pt; color: #525A63; }
.refs li { margin-bottom: 2mm; }
.refs .url { color: #525A63; font-size: 9pt; word-break: break-all; }
.qr { display: flex; align-items: center; gap: 6mm; margin-top: 5mm; break-inside: avoid; }
.qr img { width: 32mm; }
/* the cover */
.cover { page: cover; height: 297mm; position: relative; padding: 0 20mm; box-sizing: border-box; overflow: hidden; }
.cover .bar { position: absolute; top: 0; left: 0; width: 210mm; height: 7mm; background: #C81E16; }
.cover .uni { display: flex; align-items: center; gap: 5mm; padding-top: 20mm; }
.cover .uni img { width: 24mm; }
.cover .uni b { display: block; font-size: 12pt; letter-spacing: 1.2pt; text-transform: uppercase; }
.cover .uni span { font-size: 10pt; color: #525A63; }
.cover .title { font-size: 40pt; line-height: 1.08; margin: 16mm 0 4mm; bookmark-level: 1; bookmark-label: "Cover"; }
.cover .subtitle { font-size: 14pt; line-height: 1.4; color: #525A63; margin: 0 0 10mm; max-width: 150mm; }
.cover .pair { display: flex; gap: 6mm; }
.cover .pair figure { margin: 0; flex: 1; }
.cover .pair img { border-radius: 2mm; }
.cover .pair figcaption { font-size: 9.5pt; }
.cover .meta { position: absolute; left: 20mm; right: 20mm; bottom: 22mm; font-size: 10.5pt; margin: 0; }
.cover .meta td { border-bottom: 0.5pt solid #D2D7DC; padding: 2.6mm 0; }
.cover .meta td:first-child { width: 40mm; color: #525A63; }
.cover .copy { position: absolute; left: 20mm; bottom: 10mm; font-size: 8pt; color: #8A929B; margin: 0; }
.front { page: front; }
.front h2 { margin: 5mm 0 2mm; }
"""


WIDTH = {"system": 94, "wiring": 88, "flow": 84, "arena": 84, "stuck": 96, "turns": 94}  # % of the text width; 100 if not listed


def fig(fid):
    src, cap = next((s, c) for f, s, c in FIGS if f == fid)
    w = WIDTH.get(fid, 100)
    cls = ' class="photo"' if src.endswith((".jpg", ".png")) else ""
    alt = re.sub(r"<[^>]+>", "", cap).split(". ")[0]
    return (f'<figure id="fig-{fid}"{cls}><img src="{src}" alt="{html.escape(alt)}" style="width:{w}%;margin:0 auto">'
            f'<figcaption><b>Figure {FIG_NO[fid]}.</b> {cap}</figcaption></figure>')


def sketch_lines():
    with open(SKETCH, encoding="utf-8") as f:
        return f.read().rstrip("\n").split("\n")


def code(lines, short=True):
    body = "".join(f'<span class="l{" new" if "NEW" in ln else ""}">{html.escape(ln) or " "}</span>' for ln in lines)
    return f'<pre class="{"short" if short else ""}">{body}</pre>'


def excerpt(start, end):
    """The sketch's lines from the first one containing `start` to the next one containing `end`."""
    lines = sketch_lines()
    i = next(k for k, ln in enumerate(lines) if start in ln)
    j = next(k for k in range(i, len(lines)) if end in lines[k])
    return code(lines[i:j + 1])


BODY = r"""
<section class="cover">
  <div class="bar"></div>
  <div class="uni"><img src="figures/nmu_logo.png" alt="New Mansoura University logo">
    <div><b>New Mansoura University</b><span>Project report · December 2026</span></div></div>
  <div class="title">Obstacle-Avoiding Car</div>
  <p class="subtitle">An Arduino Uno car that sees with sound, designed and tested in a Webots simulation</p>
  <div class="pair">
    <figure><img src="figures/cover_real.jpg" alt="The real red car"><figcaption>The real car</figcaption></figure>
    <figure><img src="figures/cover_sim.jpg" alt="The same car in Webots"><figcaption>Its twin in the Webots simulation</figcaption></figure>
  </div>
  <table class="meta">
    <tr><td>Prepared by</td><td><b>Marrwan Gamal Danewar</b></td></tr>
    <tr><td>Supervised by</td><td>Dr. Mohamed Eleraky<br>Eng. Yousef Gabr</td></tr>
    <tr><td>University</td><td>New Mansoura University</td></tr>
    <tr><td>Date</td><td>December 2026</td></tr>
  </table>
  <p class="copy">© 2026 Marrwan Gamal Danewar. All rights reserved.</p>
</section>

<section class="front">
<h2 style="margin-top:0">Abstract</h2>
<p class="abstract">This report describes a small car that drives around a room and steers away from obstacles.
An Arduino Uno reads an HC-SR04 ultrasonic sensor, which an SG90 servo turns to look right, left and ahead.
An L298N driver runs two motors, and three 18650 cells power the car. Before running on the real car, every program was tested in a
Webots model of the same car, with the same pins and the same code. Each program drove 1,440 s in the
simulation, from 6 starting spots. The base code crashed 200 times and spent 26% of the time stuck.
Two small changes, looking around while driving and a stuck check, cut this to 34 crashes and under 1% of the
time stuck. The simulation also showed that the code’s 400 ms turn spins this 3-wheel car about 161°. A
250 ms turn is suggested for the upgraded code only: with the base code, it raised the time stuck to 83%.</p>
<p class="keywords"><b>Keywords:</b> Arduino Uno, HC-SR04, L298N, SG90 servo, obstacle avoidance, Webots, simulation</p>

<h2>Contents</h2>
<ul class="toc">
  <li><a href="#s1">1 Introduction</a></li>
  <li><a href="#s2">2 Hardware</a></li>
  <li><a href="#s3">3 How the car works</a></li>
  <li><a href="#s4">4 The upgraded code</a></li>
  <li><a href="#s5">5 Simulation method</a></li>
  <li><a href="#s6">6 Tests and results</a></li>
  <li><a href="#s7">7 Turning on three wheels</a></li>
  <li><a href="#s8">8 Limits</a></li>
  <li><a href="#s9">9 Conclusion and next steps</a></li>
  <li><a href="#refs">References</a></li>
  <li><a href="#appA">Appendix A: Project files</a></li>
  <li><a href="#appB">Appendix B: The upgraded code</a></li>
</ul>
<h2>Figures</h2>
<ul class="toc">{{figlist}}</ul>
</section>

<h1 id="s1" class="newpage"><span class="num">1</span>Introduction</h1>
<h2>1.1 Aim</h2>
<p>The project built an Arduino Uno car that drives around a room and steers away from obstacles. It uses one
ultrasonic sensor. The car
itself is red: one acrylic plate, two driven wheels at the front, a ball caster at the back and 3 × 18650 cells.</p>
<p>A Webots simulation [1] of the same car, with the same pins and the same code, tested every program before it
runs on the real car. The simulation also compared the base code with an upgraded version.</p>
<h2>1.2 The system at a glance</h2>
<p>[[fig:system]] shows how the parts connect. The battery drives the motors through the L298N and also powers
the Arduino. The Arduino reads the sensor, turns the servo, and tells the L298N which way each wheel turns.</p>
{{fig:system}}
<h2>1.3 What the project produced</h2>
<ul>
  <li>The real car, and a 25-page build guide with a Fritzing wiring diagram.</li>
  <li>Four Arduino sketches: a motor test, a sensor test, the base car code, and the upgraded code.</li>
  <li>A Webots simulation of the car, with recorded test runs.</li>
  <li>Lesson slides, a lesson web page, and this report. All of it is on GitHub (Appendix A).</li>
</ul>

<h1 id="s2"><span class="num">2</span>Hardware</h1>
<h2>2.1 Parts</h2>
<p>The car has 7 kinds of parts, and each does one job. The pins are the same on the real car and in the
simulation.</p>
<table>
  <thead><tr><th>Part</th><th>Job</th><th>Arduino pins</th></tr></thead>
  <tr><td>HC-SR04 ultrasonic sensor</td><td>Sends a click of sound and times the echo</td><td>TRIG 3, ECHO 2</td></tr>
  <tr><td>SG90 servo</td><td>Turns the sensor to look right, left and ahead</td><td>5</td></tr>
  <tr><td>Arduino Uno R3 [2]</td><td>Runs the code, over and over</td><td>All of the above</td></tr>
  <tr><td>L298N motor driver [3]</td><td>Turns the Arduino’s weak signals into battery power for the motors</td>
      <td>Right motor: ENA 11, IN1 10, IN2 9<br>Left motor: ENB 6, IN3 8, IN4 7</td></tr>
  <tr><td>2 TT gear motors and wheels</td><td>Drive the car; turning them opposite ways spins it on the spot</td><td>Through the L298N</td></tr>
  <tr><td>Ball caster</td><td>Holds up the back and rolls any way</td><td>None</td></tr>
  <tr><td>3 × 18650 cells (11.1 V)</td><td>Power everything, through an on/off switch</td><td>None</td></tr>
</table>
<h2>2.2 Wiring</h2>
<p>[[fig:wiring]] is the full wiring diagram, drawn in Fritzing. It has 24 wires. The build guide lists every
wire in a table and builds the car in 12 steps.</p>
{{fig:wiring}}
<h2>2.3 Power</h2>
<ul>
  <li>The battery (11.1 V, or 12.6 V when the cells are full) goes through the switch to the L298N’s +12V input.
      The L298N uses it to drive the motors.</li>
  <li>The same switched wire powers the Arduino, through its VIN pin.</li>
  <li>The L298N’s small 5 V regulator feeds the breadboard. The sensor and the servo take their power there.</li>
  <li>All grounds are joined. Without a shared ground, the signals do not work.</li>
</ul>
<div class="note"><p><b>The VIN fix.</b> It looks natural to connect VIN to the L298N’s +5V screw. But VIN needs at least
7 V, because it goes through the Arduino’s own 5 V regulator. With only 5 V in, the Arduino runs at about 4 V
and can reset when the servo moves. So here VIN goes to the +12V screw: the battery, after the switch.</p></div>

<h1 id="s3" class="newpage"><span class="num">3</span>How the car works</h1>
<h2>3.1 Measuring distance with sound</h2>
<p>The HC-SR04 sends a short click of sound and listens for its echo ([[fig:sonar]]). The Arduino starts it
with a 10 µs pulse on TRIG, then times how long ECHO stays high.</p>
{{fig:sonar}}
<p class="eq">distance (cm) = echo time (µs) × 0.034 ÷ 2</p>
<p>Sound travels 0.034 cm every microsecond, and the echo goes there and back, so the code divides by 2. A wall
20 cm away echoes after 1,176 µs, and the stop distance of 25 cm after 1,470 µs. If no echo returns within
25,000 µs, the code returns 200, which the car reads as “nothing close”. This is the whole function:</p>
{{code:distance}}
<h2>3.2 Looking around</h2>
<p>The sensor sits on an SG90 servo, so it can look in other directions without turning the car.
<code>myServo.write(90)</code> points it ahead, <code>write(10)</code> to the right and <code>write(170)</code>
to the left ([[fig:scan]], left). The servo needs a moment to get there, so the code waits 300 ms before it
measures.</p>
{{fig:scan}}
<h2>3.3 Driving</h2>
<p>Each motor has two direction pins on the L298N: IN1 and IN2 for the right motor, IN3 and IN4 for the left.
One HIGH and one LOW turns the wheel; swapping them turns it the other way. ENA and ENB set the speed with PWM:
140 of 255 for both motors. Turning the two wheels opposite ways spins the car on the spot ([[fig:moves]]).</p>
{{fig:moves}}
<h2>3.4 The decision loop</h2>
<p>The Arduino runs <code>loop()</code> over and over. Each time round, it asks one question: is anything closer
than 25 cm ([[fig:flow]])? With nothing close, the car keeps driving. Otherwise it stops, backs up for 350 ms,
looks right and left, and turns for 400 ms toward the side with more space.</p>
{{fig:flow}}

<h1 id="s4"><span class="num">4</span>The upgraded code</h1>
<p>The upgraded sketch, <code>step4_obstacle_car_upgraded.ino</code>, is the base code plus two changes. Every
changed line is marked <code>// NEW</code>. The wiring does not change. Appendix B prints the whole sketch.</p>
<h2>4.1 Look while driving</h2>
<p>The base code looks only straight ahead while it drives. That misses two things: slanted walls, where the
sound bounces away like light off a mirror, and boxes in front of the car’s front corners, because the sound
beam is only about 30° wide. The upgraded code keeps the servo moving while it drives: ahead, 35° left, ahead,
35° right, 100 ms each ([[fig:scan]], right). Webots tests of 25°, 30°, 35° and 45° picked 35°.</p>
{{code:scan}}
<h2>4.2 Stuck check</h2>
<p>Sometimes a wheel rubs a box that the sensor cannot see, and the car pushes without moving. The upgraded code
watches the distance straight ahead. If it changes by no more than 5 cm for 1.5 s, the car counts as stuck: it
backs up and turns, as it does for an obstacle ([[fig:stuck]]).</p>
{{fig:stuck}}
{{code:stuck}}
<p>One limit: with no echo at all (open space beyond about 4 m), the reading is always 200, so it does not change
either. Then the car turns every couple of seconds. Without wheel sensors, it cannot tell the two apart.</p>

<h1 id="s5"><span class="num">5</span>Simulation method</h1>
<p>The tests ran in a Webots model of the real car, built to its shape and running its exact code
([[fig:twin]]). The parts that matter for driving were matched:</p>
<ul>
  <li><b>Body:</b> one red plate, about 19 × 15 cm with a curved front, sized from a photo of the car.</li>
  <li><b>Wheels:</b> 2 driven wheels at the front, 14.6 cm apart, and a ball caster at the back.</li>
  <li><b>Sensor:</b> on a servo at the front, 7.5 cm above the floor.</li>
  <li><b>Code:</b> each Arduino sketch was ported line by line to a Webots controller in Python. A small library
      stands in for the Arduino functions (<code>digitalWrite</code>, <code>analogWrite</code>, <code>pulseIn</code>,
      <code>delay</code>, the servo) and keeps the same pins.</li>
</ul>
{{fig:twin}}
<p>The arena has walls, boxes, two cylinders and a slanted board ([[fig:arena]]). A referee program counts every
crash and the time the car spends stuck against something. The simulation is deterministic: the same start
always gives the same result.</p>
<p>Each program drove from 6 starting spots for 240 s each: 1,440 s in total. Each program was also
recorded for 90 s from the same start.</p>
{{fig:arena}}

<h1 id="s6"><span class="num">6</span>Tests and results</h1>
<h2>6.1 Hardware tests</h2>
<p>Both hardware tests passed in the simulation: the motors drive straight both ways, and the sensor reads the
right distance in all 3 directions ([[fig:tests]]).</p>
<table>
  <thead><tr><th>Test</th><th>What it checks</th><th>Result in the simulation</th></tr></thead>
  <tr><td>Step 1, forward</td><td>Both wheels turn forward</td><td>99.6 cm, straight</td></tr>
  <tr><td>Step 1, backward</td><td>Both wheels turn backward</td><td>100.0 cm, straight</td></tr>
  <tr><td>Step 2, servo at 10 (right)</td><td>The sensor sees the far wall</td><td>213 cm</td></tr>
  <tr><td>Step 2, servo at 170 (left)</td><td>The sensor sees the near wall</td><td>89 cm</td></tr>
  <tr><td>Step 2, servo at 90 (ahead)</td><td>The sensor sees a box placed 20 cm away</td><td>20 cm</td></tr>
</table>
{{fig:tests}}
<p>On the real car, Step 1 runs with the wheels lifted off the table, and Step 2 prints its readings to the
Serial Monitor.</p>
<h2>6.2 Driving results</h2>
<p>Over the same 6 starts × 240 s, the upgraded code cut crashes from 200 to 34, and the time stuck from 26% to
under 1% ([[fig:results]]).</p>
<table>
  <thead><tr><th>Program</th><th class="n">Crashes</th><th class="n">Front / back / side</th>
    <th class="n">Distance driven</th><th class="n">Time stuck</th></tr></thead>
  <tr><td>Base code</td><td class="n">200</td><td class="n">118 / 73 / 9</td><td class="n">426 m</td>
    <td class="n">371 s of 1,440 s (26%)</td></tr>
  <tr><td>Upgraded code</td><td class="n">34</td><td class="n">23 / 6 / 5</td><td class="n">374 m</td>
    <td class="n">7 s (under 1%)</td></tr>
</table>
{{fig:results}}
<p>The base code gets stuck mostly in corners and against slanted walls. In the simulation, sound that hits a
surface at a slant does not come back, so the car reads “nothing close” and keeps pushing. Its back crashes come
from the tail swinging round as the car pivots.</p>
<p>In the recorded 90 s runs, the base code drove 28.7 m with 16 crashes, and the upgraded code 24.9 m with none
([[fig:side]]).</p>
{{fig:side}}

<h1 id="s7"><span class="num">7</span>Turning on three wheels</h1>
<p>The code’s <code>delay(400)</code> turn spins this 3-wheel car about 161°, almost twice a right angle
(90°). A 250 ms turn is the closest to a right angle ([[fig:turns]]).</p>
{{fig:turns}}
<table>
  <thead><tr><th>Turn time</th><th class="n">Right turn</th><th class="n">Left turn</th></tr></thead>
  {{turnrows}}
</table>
<p>Four wheels scrub sideways when a car spins, which slows the turn. Two wheels and a ball caster spin freely, so
the same delay turns further. To try it with the upgraded code, change <code>delay(400)</code> to <code>delay(250)</code> inside
<code>turnRight()</code> and <code>turnLeft()</code>. Keep 400 ms with the base code: with 250 ms it was stuck 83% of the time, not 26%. Backing up for 350 ms moves the car 17.7 cm, which is
enough to clear the obstacle before it looks around.</p>

<h1 id="s8"><span class="num">8</span>Limits</h1>
<p>No result here has been checked on the real car yet, so treat the numbers as a guide to the size of the
difference, not as exact values.</p>
<ul>
  <li><b>Sizes are estimates.</b> The plate and the wheel track were measured from a photo, so the real car’s
      turns will differ.</li>
  <li><b>The simulated sensor is stricter.</b> A Webots sonar ray that meets a surface at more than 22.5°
      returns no echo [4]. A real HC-SR04 often hears corners better, so the simulation may make the base code
      look worse in corners.</li>
  <li><b>Grip, motors and battery are simplified.</b> Real floors, worn tyres, two slightly different motors and a
      draining battery all change speed and turns.</li>
  <li><b>The 35° scan was not re-tuned.</b> That angle was chosen on an earlier 4-wheel model of the car.</li>
</ul>

<h1 id="s9"><span class="num">9</span>Conclusion and next steps</h1>
<p>The base code avoids obstacles in open space, but in the simulation it spends about a quarter of its time
stuck among boxes and corners. Two small changes, looking while driving and a stuck check, fixed most of that:
34 crashes instead of 200, and under 1% of the time stuck.</p>
<ol>
  <li>Run Step 1 and Step 2 on the real car, and compare with the table in section 6.1.</li>
  <li>Time a real 400 ms turn on your floor, then set the turn delay of the upgraded code (start at 250 ms).</li>
  <li>Upload the upgraded code and count crashes in a room for a few minutes.</li>
  <li>Try the dead-end challenge: turn around when both sides are blocked (the answer is in Appendix A of the
      build guide).</li>
</ol>

<h1 id="refs">References</h1>
<ol class="refs">
  <li>Cyberbotics. <i>Webots: open-source robot simulator</i>. <span class="url">https://cyberbotics.com/</span></li>
  <li>Arduino. <i>Arduino UNO R3 documentation</i>. <span class="url">https://docs.arduino.cc/hardware/uno-rev3/</span></li>
  <li>STMicroelectronics. <i>L298: dual full-bridge driver</i>, datasheet.
      <span class="url">https://www.st.com/resource/en/datasheet/l298.pdf</span></li>
  <li>Cyberbotics. <i>Webots reference manual: DistanceSensor</i>.
      <span class="url">https://cyberbotics.com/doc/reference/distancesensor</span></li>
  <li>Marrwan Gamal Danewar. <i>Obstacle-avoiding car: project files</i>. <span class="url">{{repo}}</span></li>
</ol>

<h1 id="appA" class="newpage">Appendix A: Project files</h1>
<p>Everything sits in the <code>Obstacle Avoiding Car</code> folder, and on GitHub [5].</p>
<table>
  <thead><tr><th>What</th><th>Where</th></tr></thead>
  {{filerows}}
</table>
<div class="qr"><img src="{{qr}}" alt="QR code to the project on GitHub">
  <p>Scan to open the project on GitHub:<br><b>{{repo_short}}</b></p></div>

<h1 id="appB" class="newpage">Appendix B: The upgraded code</h1>
<p><code>step4_obstacle_car_upgraded.ino</code>, in full. The lines marked <code>// NEW</code> (shaded) are the
upgrades; everything else is the base code.</p>
{{code:full}}
"""

FILES = [  # what, where (checked to exist)
    ("Build guide, with the wiring and all 4 sketches", "Obstacle Avoiding Car Guide/GUIDE.pdf"),
    ("Arduino sketches", "Obstacle Avoiding Car Guide/code/"),
    ("Fritzing wiring diagram", "Obstacle Avoiding Car Guide/wiring/"),
    ("Webots simulation, and how to run it", "ROS/worlds/obstacle_car.wbt, ROS/README.md"),
    ("Simulation recordings", "ROS/video/"),
    ("Lesson web page", "Lesson/index.html"),
    ("Slides, with the simulation clips inside", "Presentation/Obstacle Avoiding Car - Lesson.pptx"),
    ("This report as a PDF", "Report/Obstacle Avoiding Car - Project Report.pdf"),
    ("The files that build this report", "Report/source/"),
]


def render_body():
    d = figures.DATA
    left = lambda ms: f"{d['turn_left'][ms]:.1f}°" if ms in d["turn_left"] else "–"
    rows = "".join(f'<tr><td>{ms} ms</td><td class="n">{d["turn_right"][ms]:.1f}°</td>'
                   f'<td class="n">{left(ms)}</td></tr>' for ms in d["turn_right"])
    filerows = ""
    for what, where in FILES:
        for p in where.split(", "):
            assert os.path.exists(os.path.join(ROOT, p)), f"missing: {p}"
        filerows += f"<tr><td>{what}</td><td><code>{html.escape(where)}</code></td></tr>"
    figlist = "".join(f'<li class="sub"><a href="#fig-{fid}">Figure {FIG_NO[fid]}. '
                      f'{html.escape(re.split(r"(?<=[a-z0-9)]): |\. ", cap)[0].rstrip("."))}</a></li>' for fid, _, cap in FIGS)
    full = sketch_lines()
    first = next(k for k, ln in enumerate(full) if ln.startswith("#include"))
    blocks = {
        "distance": excerpt("int getDistance() {", "}"),
        "scan": excerpt("const int SCAN_ANGLES[]", "int scanIndex = 0;") + excerpt("// NEW 1: point the sensor", "delay(100);"),
        "stuck": excerpt("const unsigned long STUCK_TIME", "const unsigned long STUCK_TIME")
                 + excerpt("// NEW 2: when looking straight ahead", "if (frontDist > 25 && !stuck)"),
        "full": code(full[first:], short=False),
    }
    body = BODY
    used = set(re.findall(r"\{\{fig:(\w+)\}\}", body))
    assert used == set(FIG_NO), f"figures placed vs listed differ: {used ^ set(FIG_NO)}"
    order = re.findall(r"\{\{fig:(\w+)\}\}", body)
    assert order == [f for f, _, _ in FIGS], "figures must appear in FIGS order"
    for fid in FIG_NO:
        assert f"[[fig:{fid}]]" in body, f"figure {fid} is never referred to in the text"
    body = re.sub(r'(<span class="num">\d+</span>)', r"\1 ", body)   # "3 How the car works" in the page header
    body = re.sub(r"\{\{fig:(\w+)\}\}", lambda m: fig(m.group(1)), body)
    body = re.sub(r"\[\[fig:(\w+)\]\]", lambda m: f'<a href="#fig-{m.group(1)}">Figure {FIG_NO[m.group(1)]}</a>', body)
    body = re.sub(r"\{\{code:(\w+)\}\}", lambda m: blocks[m.group(1)], body)
    qr = rel("Obstacle Avoiding Car Guide", "photos", "github_qr.png")
    for k, v in {"figlist": figlist, "turnrows": rows, "filerows": filerows, "repo": REPO,
                 "repo_short": REPO.replace("https://", ""), "qr": qr}.items():
        body = body.replace("{{" + k + "}}", v)
    assert "{{" not in body and "[[" not in body, "a placeholder was left"
    return body


def build():
    figures.build_all()
    doc = f"""<!DOCTYPE html>
<!-- Obstacle-avoiding car: project report. (c) 2026 {NAME}. All rights reserved. -->
<html lang="en"><head><meta charset="utf-8">
<title>Obstacle-Avoiding Car: Project Report</title>
<meta name="author" content="{NAME}">
<meta name="description" content="Project report, New Mansoura University. Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr. (c) 2026 {NAME}. All rights reserved.">
<meta name="keywords" content="Arduino, obstacle-avoiding car, HC-SR04, L298N, Webots, New Mansoura University">
<meta name="dcterms.created" content="2026-12-18">
<style>{CSS}</style></head><body>{render_body()}</body></html>"""
    HTML(string=doc, base_url=HERE + os.sep).write_pdf(PDF)
    return check()


def check():
    """Checks the PDF itself: every page credited, the printed numbers match DATA, no stray text."""
    import pymupdf
    d = pymupdf.open(PDF)
    pages = [p.get_text() for p in d]
    text = "\n".join(pages)
    flat = re.sub(r"\s+", " ", text)
    problems = []
    for i, t in enumerate(pages, 1):
        if NAME not in t:
            problems.append(f"page {i}: no name")
    D = figures.DATA
    must = [f"{sum(D['crashes']['Base code'])}", f"{sum(D['crashes']['Upgraded code'])}",
            f"{D['distance_m']['Base code']} m", f"{D['distance_m']['Upgraded code']} m",
            f"{D['stuck_s']['Base code']} s of 1,440 s (26%)", "Dr. Mohamed Eleraky", "Eng. Yousef Gabr",
            "New Mansoura University", "118 / 73 / 9", "23 / 6 / 5", "160.6°", "161.9°", "97.2°", "95.6°",
            REPO.replace("https://", "")]
    problems += [f"missing on the page: {m}" for m in must if m not in flat]
    # the report shows only the author's work: no other video, channel or tutorial (the ROS/video/ folder name is allowed)
    for w in re.findall(r"\w*(?:video|tutorial)\w*", flat.replace("ROS/video/", ""), re.I):
        problems.append(f"mention of a video: {w}")
    allowed = ("github.com/marrwan2005-coder", "cyberbotics.com", "docs.arduino.cc", "www.st.com")
    for host in re.findall(r"(?:https?://)?((?:[\w-]+\.)+(?:com|cc|be|org|net|io)\b(?:/[\w/.-]*)?)", flat):
        if not host.startswith(allowed):
            problems.append(f"link to another site: {host}")
    for bad in ("lorem", "todo", "{{", "[["):
        if bad.lower() in flat.lower():
            problems.append(f"stray text: {bad}")
    refs = {int(n) for n in re.findall(r"Figure (\d+)", flat)}
    if refs != set(range(1, len(FIGS) + 1)):
        problems.append(f"figure numbers on the page: {sorted(refs)}")
    meta = d.metadata
    if meta.get("author") != NAME:
        problems.append(f"author metadata: {meta.get('author')}")
    imgs = sum(len(p.get_images()) for p in d)
    print(f"{os.path.basename(PDF)}: {len(d)} pages, {imgs} images, {os.path.getsize(PDF) / 1e6:.1f} MB")
    for p in problems:
        print("  PROBLEM:", p)
    print("ALL CHECKS PASSED" if not problems else f"{len(problems)} PROBLEM(S)")
    return not problems


if __name__ == "__main__":
    sys.exit(0 if build() else 1)
