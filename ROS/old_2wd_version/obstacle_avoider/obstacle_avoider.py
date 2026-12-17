# Obstacle-avoiding car | New Mansoura University (old 2-wheel version, kept for reference)
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
"""
Obstacle-avoiding RC car - the car's "brain" in the Webots simulation.

This file matches arduino/obstacle_car/obstacle_car.ino function by function,
so anything you try here you can copy to the real car.
Units are the same as on the Arduino: distance in cm, motor speed in PWM (0..255).
"""
import math
import sys

from controller import Robot

# ---- Tuning: same names and values as in the Arduino sketch ----
STOP_DISTANCE_CM = 35   # obstacle closer than this -> stop and look around
CRUISE_SPEED = 170      # PWM while driving forward (0..255)
TURN_SPEED = 170        # PWM while turning on the spot
BACKUP_TIME_MS = 400    # how long to reverse after seeing an obstacle
TURN_90_TIME_MS = 280   # how long a ~90 degree turn takes (calibrate this on the real car!)
LOOK_ANGLE = 70         # how far the servo turns left/right when looking around (degrees)
# While driving, the sensor sweeps these angles. Looking only straight ahead misses walls hit
# at a slant: the sound bounces away instead of coming back.
SCAN_ANGLES = [0, 45, 0, -45]
SCAN_WAIT_MS = 100      # time per scan step: the servo needs ~80 ms to turn 45 degrees
STUCK_TIME_MS = 1500    # distance ahead unchanged this long while driving = the car is stuck

MAX_WHEEL_SPEED = 20.0  # rad/s of a yellow TT gear motor at PWM 255 (simulation only)

robot = Robot()
TIME_STEP = int(robot.getBasicTimeStep())

left_motor = robot.getDevice("left motor")
right_motor = robot.getDevice("right motor")
for motor in (left_motor, right_motor):
    motor.setPosition(float("inf"))  # spin freely, we only set the speed (like a DC motor)
    motor.setVelocity(0)
servo = robot.getDevice("servo")
sonar = robot.getDevice("sonar")
sonar.enable(TIME_STEP)


def delay(ms):
    """Same as Arduino delay(): wait, while the simulation keeps running."""
    end = robot.getTime() + ms / 1000
    while robot.getTime() < end:
        if robot.step(TIME_STEP) == -1:  # -1 = simulation closed
            sys.exit(0)


def millis():
    """Same as Arduino millis(): milliseconds since start."""
    return int(robot.getTime() * 1000)


def drive(left_pwm, right_pwm):
    """Speed of each side, -255..255. Positive = forward, negative = backward."""
    left_motor.setVelocity(MAX_WHEEL_SPEED * left_pwm / 255)
    right_motor.setVelocity(MAX_WHEEL_SPEED * right_pwm / 255)


def stop_car():
    drive(0, 0)


def read_distance_cm():
    """HC-SR04 distance in cm. 400 means nothing in range."""
    return sonar.getValue() * 100  # the simulated sensor gives meters


def look(angle_deg, wait_ms=250):
    """Turn the servo (0 = straight ahead, + = left, - = right) and measure there."""
    servo.setPosition(math.radians(angle_deg))
    delay(wait_ms)  # give the servo time to arrive and the sensor a fresh reading
    return read_distance_cm()


def choose_direction(left_cm, right_cm):
    """After an obstacle: which way should the car go? Return 'L', 'R' or 'B' (turn back)."""
    # TODO (your turn!): what if BOTH sides are blocked (a dead end)? Return 'B' for that case.
    return 'L' if left_cm > right_cm else 'R'


def turn(direction):
    if direction == 'L':
        drive(-TURN_SPEED, TURN_SPEED)
        delay(TURN_90_TIME_MS)
    elif direction == 'R':
        drive(TURN_SPEED, -TURN_SPEED)
        delay(TURN_90_TIME_MS)
    else:  # 'B' = U-turn
        drive(TURN_SPEED, -TURN_SPEED)
        delay(2 * TURN_90_TIME_MS)
    stop_car()


def avoid_obstacle():
    stop_car()
    drive(-CRUISE_SPEED, -CRUISE_SPEED)  # back up a little
    delay(BACKUP_TIME_MS)
    stop_car()
    right_cm = look(-LOOK_ANGLE)
    left_cm = look(LOOK_ANGLE)
    look(0)
    direction = choose_direction(left_cm, right_cm)
    print(f"obstacle! left={left_cm:.0f}cm right={right_cm:.0f}cm -> turn {direction}")
    turn(direction)


# ---- setup() ----
look(0)

# ---- loop() ----
scan_index = 0
last_ahead_cm = 0
last_progress_ms = millis()
while True:
    drive(CRUISE_SPEED, CRUISE_SPEED)
    angle = SCAN_ANGLES[scan_index]
    scan_index = (scan_index + 1) % len(SCAN_ANGLES)
    distance = look(angle, SCAN_WAIT_MS)  # short wait: the car keeps moving

    # If the distance straight ahead changes, the car is really moving.
    if angle == 0 and abs(distance - last_ahead_cm) > 5:
        last_ahead_cm = distance
        last_progress_ms = millis()
    stuck = millis() - last_progress_ms > STUCK_TIME_MS

    if distance < STOP_DISTANCE_CM or stuck:
        if stuck:
            print("stuck! (nothing changes ahead)")
        avoid_obstacle()
        last_progress_ms = millis()
