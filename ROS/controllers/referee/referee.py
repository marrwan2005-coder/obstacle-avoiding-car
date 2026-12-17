# Obstacle-avoiding car | New Mansoura University
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
"""
Referee - an invisible helper that watches the car and prints crashes.
You don't need to edit this file.

Optional, for automatic test runs (environment variables):
  RC_TEST_SECONDS=60       stop the simulation after 60 simulated seconds and print a summary
  RC_VIDEO=C:/path/run.mp4 record a video of the run (needs RC_TEST_SECONDS too)
"""
import math
import os

from controller import Supervisor

sup = Supervisor()
TIME_STEP = int(sup.getBasicTimeStep())
car = sup.getFromDef("CAR")
car.enableContactPointsTracking(TIME_STEP, True)

test_seconds = float(os.environ.get("RC_TEST_SECONDS", "0"))
video = os.environ.get("RC_VIDEO")
if video and test_seconds:
    sup.movieStartRecording(video, 1280, 720, 0, 75, 1, False)

crashes = 0
last_hit = -1.0  # time of the last contact, so one bump is counted once
travelled = 0.0
touching_time = 0.0  # seconds spent pressed against something
last = car.getPosition()
next_report = 10
code = car.getField("controller").getSFString()
title = {"video_code": "YOUR CODE (from the video)", "upgraded_code": "UPGRADED CODE",
         "step1_motor_test": "STEP 1: MOTOR TEST", "step2_sensor_test": "STEP 2: SENSOR TEST"}.get(code, code)

while sup.step(TIME_STEP) != -1:
    t = sup.getTime()
    # Wheels and caster touch the floor at height ~0. A contact higher up = the car hit something.
    hit = next((c.point for c in car.getContactPoints(True) if c.point[2] > 0.01), None)
    if hit:
        touching_time += TIME_STEP / 1000
        if t - last_hit > 1.0:
            crashes += 1
            # which part of the car touched? (contact point turned into the car's own front/left/up axes)
            pos, R = car.getPosition(), car.getOrientation()
            d = [hit[i] - pos[i] for i in range(3)]
            fwd, left = R[0] * d[0] + R[3] * d[1] + R[6] * d[2], R[1] * d[0] + R[4] * d[1] + R[7] * d[2]
            part = "front" if fwd > 0.09 else "back" if fwd < -0.05 else "left side" if left > 0 else "right side"  # plate: -0.07 to 0.12 m
            print(f"[referee] CRASH #{crashes} at {t:.1f}s ({part})")
        last_hit = t
    pos = car.getPosition()
    travelled += math.dist(pos[:2], last[:2])
    last = pos
    if round(t * 1000) % 250 == 0:  # scoreboard on the 3D view, 4 times a second
        sup.setLabel(0, f"{title}   time {t:.0f} s   crashes {crashes}   stuck against something {touching_time:.0f} s",
                     0.01, 0.01, 0.075, 0xFFFFFF, 0, "Arial")
    if t >= next_report:
        touching = " (touching something!)" if t - last_hit < 0.1 else ""
        print(f"[referee] {t:.0f}s: car at x={pos[0]:.2f} y={pos[1]:.2f}, driven {travelled:.1f} m, "
              f"crashes: {crashes}, touching for {touching_time:.0f} s{touching}")
        next_report += 10
    if test_seconds and t >= test_seconds:
        print(f"[referee] DONE {t:.0f}s: driven {travelled:.1f} m, crashes: {crashes}, touching for {touching_time:.0f} s")
        for _ in range(5):  # give the console a moment to show the summary before closing
            sup.step(TIME_STEP)
        if video:
            sup.movieStopRecording()
            while not sup.movieIsReady():
                sup.step(TIME_STEP)
            print("[referee] video failed" if sup.movieFailed() else f"[referee] video saved: {video}")
        sup.simulationQuit(0)
        break
