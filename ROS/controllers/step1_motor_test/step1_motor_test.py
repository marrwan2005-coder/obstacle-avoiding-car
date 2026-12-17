# Obstacle-avoiding car | New Mansoura University
# By Marrwan Gamal Danewar, 2026. Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
# Changes and comments (c) 2026 Marrwan Gamal Danewar. The original car code is by Mahade DIY.
"""
STEP 1 of the guide: the motor test (code/step1_motor_test/step1_motor_test.ino),
copied line by line into Python so Webots can run it. Only the language changed, not the logic.
On the real car the wheels are in the air. Here the car stands on the floor, so you can watch each move.
"""
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "..", "libraries"))
from arduino import *  # noqa: F401,F403  fake Arduino for Webots: digitalWrite, delay, Servo, ...

# -------- MOTOR DRIVER (L298N) --------
IN1 = 10  # right motor direction
IN2 = 9   # right motor direction
IN3 = 8   # left motor direction
IN4 = 7   # left motor direction
ENA = 11  # right motor speed (PWM)
ENB = 6   # left motor speed (PWM)

# -------- SPEED (0-255) --------
speedLeft = 140
speedRight = 140


def setup():
    pinMode(IN1, OUTPUT)
    pinMode(IN2, OUTPUT)
    pinMode(IN3, OUTPUT)
    pinMode(IN4, OUTPUT)
    pinMode(ENA, OUTPUT)
    pinMode(ENB, OUTPUT)

    print("STEP 1: motor test. Wheels in the air!")
    stopCar()
    delay(2000)


def loop():
    print("FORWARD  : both wheels roll forward")
    forward()
    delay(2000)
    stopCar()
    delay(1000)

    print("BACKWARD : both wheels roll backward")
    backward()
    delay(2000)
    stopCar()
    delay(1000)

    print("RIGHT    : left wheel forward, right wheel backward")
    turnRight()
    delay(1500)
    stopCar()
    delay(1000)

    print("LEFT     : right wheel forward, left wheel backward")
    turnLeft()
    delay(1500)
    stopCar()

    print("--- again in 3 seconds ---")
    delay(3000)


# -------- MOVEMENTS (the same as in the car code) --------
def forward():
    analogWrite(ENA, speedRight)
    analogWrite(ENB, speedLeft)
    digitalWrite(IN1, HIGH)
    digitalWrite(IN2, LOW)
    digitalWrite(IN3, HIGH)
    digitalWrite(IN4, LOW)


def backward():
    analogWrite(ENA, speedRight)
    analogWrite(ENB, speedLeft)
    digitalWrite(IN1, LOW)
    digitalWrite(IN2, HIGH)
    digitalWrite(IN3, LOW)
    digitalWrite(IN4, HIGH)


def turnRight():
    analogWrite(ENA, speedRight)
    analogWrite(ENB, speedLeft)
    digitalWrite(IN1, LOW)
    digitalWrite(IN2, HIGH)
    digitalWrite(IN3, HIGH)
    digitalWrite(IN4, LOW)


def turnLeft():
    analogWrite(ENA, speedRight)
    analogWrite(ENB, speedLeft)
    digitalWrite(IN1, HIGH)
    digitalWrite(IN2, LOW)
    digitalWrite(IN3, LOW)
    digitalWrite(IN4, HIGH)


def stopCar():
    analogWrite(ENA, 0)
    analogWrite(ENB, 0)
    digitalWrite(IN1, LOW)
    digitalWrite(IN2, LOW)
    digitalWrite(IN3, LOW)
    digitalWrite(IN4, LOW)


setup()
while True:
    loop()
