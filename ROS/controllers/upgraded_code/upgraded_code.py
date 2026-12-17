# Obstacle-avoiding car | New Mansoura University
# By Marrwan Gamal Danewar, 2026. Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
# Changes and comments (c) 2026 Marrwan Gamal Danewar. The original car code is by Mahade DIY.
"""
Your video code + 2 upgrades. Everything else is exactly the video code.
Every change is marked  # NEW  so you can see what is different.
The Arduino version is arduino/upgraded_code/upgraded_code.ino (same lines, same NEW marks).
"""
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "..", "libraries"))
from arduino import *  # noqa: F401,F403  fake Arduino for Webots: digitalWrite, delay, Servo, ...

# -------- ULTRASONIC --------
trigPin = 3
echoPin = 2

# -------- MOTOR DRIVER --------
IN1 = 10
IN2 = 9
IN3 = 8
IN4 = 7

ENA = 11
ENB = 6

# -------- SERVO --------
servoPin = 5
myServo = Servo()

# -------- SPEED --------
speedLeft = 140
speedRight = 140

# NEW 1: look around while driving. Looking only straight ahead misses two things:
#  - slanted walls: the sound bounces away like light off a mirror and never comes back
#  - box corners in front of the car's front corners: the sound beam is only ~30 degrees wide,
#    so up close it sees the middle of the bumper, not its edges
# 35 degrees to each side fills that gap (tested in Webots: 25, 30, 35 and 45 degrees).
SCAN_ANGLES = [90, 125, 90, 55]  # servo angles: ahead, left, ahead, right
scanIndex = 0

# NEW 2: if the distance straight ahead stops changing, the car is probably not moving -> stuck
# (for example a wheel rubbing a box the sensor can't see).
# Limit: with no echo (open space over ~4 m) the reading is always 200, so it "doesn't change"
# either. Then the car turns every couple of seconds.
# Without wheel sensors it can't tell the difference.
STUCK_TIME = 1500  # ms
lastAheadDist = 0
lastProgressTime = 0


# -------- SETUP --------
def setup():
    global lastProgressTime
    pinMode(trigPin, OUTPUT)
    pinMode(echoPin, INPUT)

    pinMode(IN1, OUTPUT)
    pinMode(IN2, OUTPUT)
    pinMode(IN3, OUTPUT)
    pinMode(IN4, OUTPUT)

    pinMode(ENA, OUTPUT)
    pinMode(ENB, OUTPUT)

    myServo.attach(servoPin)
    myServo.write(90)

    stopCar()
    delay(1000)
    lastProgressTime = millis()  # NEW 2


# -------- LOOP --------
def loop():
    global scanIndex, lastAheadDist, lastProgressTime

    # NEW 1: point the sensor at the next scan angle, give the servo time to get there
    angle = SCAN_ANGLES[scanIndex]
    scanIndex = (scanIndex + 1) % len(SCAN_ANGLES)
    myServo.write(angle)
    delay(100)

    frontDist = getDistance()

    # NEW 2: when looking straight ahead, check that the distance is still changing
    if angle == 90 and abs(frontDist - lastAheadDist) > 5:
        lastAheadDist = frontDist
        lastProgressTime = millis()
    stuck = millis() - lastProgressTime > STUCK_TIME

    if frontDist > 25 and not stuck:  # NEW 2: "and not stuck"
        forward()
    else:
        if stuck:  # NEW 2
            print("stuck! (nothing changes ahead)")
        # STOP
        stopCar()
        delay(100)

        # SMALL BACKWARD (create turning space)
        backward()
        delay(350)  # adjust if needed (200-400)

        stopCar()
        delay(100)

        # SCAN LEFT & RIGHT
        rightDist = lookRight()
        leftDist = lookLeft()

        delay(100)

        # DECIDE DIRECTION
        # YOUR TURN (see README, "Exercise"): if BOTH sides are closer than 25 cm, it's a dead end,
        # and a 90 degree turn just faces another wall. Add an "if" here that turns the car around.
        print(f"obstacle! right={rightDist}cm left={leftDist}cm -> turn "
              f"{'right' if rightDist > leftDist else 'left'}")
        if rightDist > leftDist:
            turnRight()
        else:
            turnLeft()

        stopCar()
        delay(100)
        lastProgressTime = millis()  # NEW 2: fresh start after turning


# -------- ULTRASONIC --------
def getDistance():
    digitalWrite(trigPin, LOW)
    delayMicroseconds(2)

    digitalWrite(trigPin, HIGH)
    delayMicroseconds(10)
    digitalWrite(trigPin, LOW)

    duration = pulseIn(echoPin, HIGH, 25000)

    if duration == 0:
        return 200

    return int(duration * 0.034 / 2)


# -------- SCAN SERVO --------
def lookRight():
    myServo.write(10)
    delay(300)
    d = getDistance()
    myServo.write(90)
    delay(200)
    return d


def lookLeft():
    myServo.write(170)
    delay(300)
    d = getDistance()
    myServo.write(90)
    delay(200)
    return d


# -------- MOVEMENTS --------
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

    delay(400)


def turnLeft():
    analogWrite(ENA, speedRight)
    analogWrite(ENB, speedLeft)

    digitalWrite(IN1, HIGH)
    digitalWrite(IN2, LOW)

    digitalWrite(IN3, LOW)
    digitalWrite(IN4, HIGH)

    delay(400)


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
