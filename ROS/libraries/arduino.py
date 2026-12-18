# Obstacle-avoiding car | New Mansoura University
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
"""
A tiny "fake Arduino" for Webots. You don't need to edit this file.

It lets the car controllers use the same calls as the real Arduino sketch
(pinMode, digitalWrite, analogWrite, delay, millis, pulseIn, Servo), so the code
reads almost line for line like the .ino file.

The wiring below is the real car's: L298N ENA/IN1/IN2 drive the RIGHT motor,
ENB/IN3/IN4 drive the LEFT motor. Just like on the real car, the pin numbers in
your code must match these wires.
"""
import math
import sys

from controller import Robot

HIGH, LOW = 1, 0
OUTPUT, INPUT = 1, 0

# The car's wiring (same as the real car)
ENA, IN1, IN2 = 11, 10, 9   # right motor
ENB, IN3, IN4 = 6, 8, 7     # left motor

# Wheel speed at PWM 255: TT gear motor fed by 3x18650 through the L298N (simulation only).
MAX_WHEEL_SPEED = 28.0  # rad/s

robot = Robot()
TIME_STEP = int(robot.getBasicTimeStep())

_left = [robot.getDevice("left motor")]    # 2 driven wheels + a caster, like your car
_right = [robot.getDevice("right motor")]
for _m in _left + _right:
    _m.setPosition(float("inf"))  # spin freely, we only set the speed (like a DC motor)
    _m.setVelocity(0)
_servo = robot.getDevice("servo")
_sonar = robot.getDevice("sonar")
_sonar.enable(TIME_STEP)
_pins = {}


def pinMode(pin, mode):
    pass  # nothing to set up in the simulation


def delay(ms):
    """Wait, while the simulation keeps running."""
    end = robot.getTime() + ms / 1000
    while robot.getTime() < end:
        if robot.step(TIME_STEP) == -1:  # -1 = simulation closed
            sys.exit(0)


def delayMicroseconds(us):
    pass  # far shorter than one simulation step


def millis():
    return int(robot.getTime() * 1000)


def _side_speed(en, in_a, in_b):
    direction = _pins.get(in_a, LOW) - _pins.get(in_b, LOW)  # +1 forward, -1 backward, 0 stop
    return direction * _pins.get(en, 0) / 255 * MAX_WHEEL_SPEED


def _update_motors():
    right = _side_speed(ENA, IN1, IN2)
    left = _side_speed(ENB, IN3, IN4)
    for m in _right:
        m.setVelocity(right)
    for m in _left:
        m.setVelocity(left)


def digitalWrite(pin, value):
    _pins[pin] = value
    _update_motors()


def analogWrite(pin, value):
    _pins[pin] = max(0, min(255, value))
    _update_motors()


def pulseIn(pin, level, timeout_us):
    """HC-SR04 echo time in microseconds, or 0 if no echo came back before the timeout."""
    distance_m = _sonar.getValue()  # the simulated sensor gives ~4 m when nothing echoes back
    echo_us = distance_m * 100 * 2 / 0.034  # sound: 0.034 cm per microsecond, there and back
    if distance_m > 3.9 or echo_us > timeout_us:
        delay(timeout_us / 1000)
        return 0
    delay(echo_us / 1000)
    return echo_us


class Servo:
    """SG90 servo: 90 = straight ahead, smaller = right, bigger = left."""

    def attach(self, pin):
        pass

    def write(self, angle):
        _servo.setPosition(math.radians(max(0, min(180, angle)) - 90))
