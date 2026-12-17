# Obstacle-avoiding car | New Mansoura University
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
"""
STEP 2 of the guide: the sensor and servo test (code/step2_sensor_test/step2_sensor_test.ino),
copied line by line into Python so Webots can run it. Only the language changed, not the logic.
The motors stay off. Watch the sensor look RIGHT, then LEFT, then straight ahead.
"""
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "..", "libraries"))
from arduino import *  # noqa: F401,F403  fake Arduino for Webots: digitalWrite, delay, Servo, ...

# -------- ULTRASONIC (HC-SR04) --------
trigPin = 3
echoPin = 2

# -------- SERVO (SG90) --------
servoPin = 5
myServo = Servo()


def setup():
    pinMode(trigPin, OUTPUT)
    pinMode(echoPin, INPUT)
    myServo.attach(servoPin)
    print("STEP 2: sensor + servo test")

    myServo.write(10)    # the car code uses 10 for "look right"
    delay(600)
    print(f"Looking RIGHT (10):   {getDistance()} cm")

    myServo.write(170)   # and 170 for "look left"
    delay(800)
    print(f"Looking LEFT (170):   {getDistance()} cm")

    myServo.write(90)    # 90 = straight ahead
    delay(600)
    print("Looking STRAIGHT (90). Move your hand in front of the sensor:")


def loop():
    d = getDistance()
    line = f"Distance: {d} cm"
    if d == 200:
        line += "   (200 = no echo: nothing in range, or a slanted surface)"
    elif d <= 25:
        line += "   <- the car would stop and turn"
    print(line)
    delay(250)


# The same distance function as the car code
def getDistance():
    digitalWrite(trigPin, LOW)
    delayMicroseconds(2)
    digitalWrite(trigPin, HIGH)
    delayMicroseconds(10)
    digitalWrite(trigPin, LOW)

    duration = pulseIn(echoPin, HIGH, 25000)  # wait at most 25 ms (about 4 m)
    if duration == 0:
        return 200                            # no echo came back

    return int(duration * 0.034 / 2)  # sound: 0.034 cm per microsecond, there and back


setup()
while True:
    loop()
