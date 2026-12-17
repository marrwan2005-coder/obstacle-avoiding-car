# Obstacle-avoiding car | New Mansoura University
# Prepared by Marrwan Gamal Danewar, 2026. Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
# The car code below is Mahade DIY's, unchanged.
"""
YOUR car's code, exactly as in the video (Obstacles_avoiding_robot_car.ino, Mahade DIY),
copied line by line into Python so Webots can run it. Only the language changed, not the logic.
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


# -------- SETUP --------
def setup():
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


# -------- LOOP --------
def loop():
    frontDist = getDistance()

    if frontDist > 25:
        forward()
    else:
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
        # (the only added line: a print, like Serial.println, so you can watch it in the Console)
        print(f"obstacle! right={rightDist}cm left={leftDist}cm -> turn "
              f"{'right' if rightDist > leftDist else 'left'}")
        if rightDist > leftDist:
            turnRight()
        else:
            turnLeft()

        stopCar()
        delay(100)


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
