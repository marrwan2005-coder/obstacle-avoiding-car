// Obstacle-avoiding car | New Mansoura University
// Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
// Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
// STEP 2 - Sensor and servo test. The motors stay off.
// Open Tools > Serial Monitor (9600 baud).
// 1) Watch the sensor: it must look RIGHT, then LEFT, then straight ahead.
// 2) Then move your hand in front of it and watch the distance change.

#include <Servo.h>

// -------- ULTRASONIC (HC-SR04) --------
#define trigPin 3
#define echoPin 2

// -------- SERVO (SG90) --------
#define servoPin 5
Servo myServo;

void setup() {
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  myServo.attach(servoPin);
  Serial.begin(9600);
  Serial.println("STEP 2: sensor + servo test");

  myServo.write(10);    // the car code uses 10 for "look right"
  delay(600);
  Serial.print("Looking RIGHT (10):   ");
  Serial.print(getDistance());
  Serial.println(" cm");

  myServo.write(170);   // and 170 for "look left"
  delay(800);
  Serial.print("Looking LEFT (170):   ");
  Serial.print(getDistance());
  Serial.println(" cm");

  myServo.write(90);    // 90 = straight ahead
  delay(600);
  Serial.println("Looking STRAIGHT (90). Move your hand in front of the sensor:");
}

void loop() {
  int d = getDistance();
  Serial.print("Distance: ");
  Serial.print(d);
  Serial.print(" cm");
  if (d == 200) {
    Serial.print("   (200 = no echo: nothing in range, or a slanted surface)");
  } else if (d <= 25) {
    Serial.print("   <- the car would stop and turn");
  }
  Serial.println();
  delay(250);
}

// The same distance function as the car code
int getDistance() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  long duration = pulseIn(echoPin, HIGH, 25000);  // wait at most 25 ms (about 4 m)
  if (duration == 0) return 200;                  // no echo came back

  return duration * 0.034 / 2;  // sound: 0.034 cm per microsecond, there and back
}
