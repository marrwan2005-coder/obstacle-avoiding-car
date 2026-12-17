// Obstacle-avoiding car | New Mansoura University
// By Marrwan Gamal Danewar, 2026. Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
// Changes and comments (c) 2026 Marrwan Gamal Danewar. The original car code is by Mahade DIY.
/*
  STEP 4 - Obstacle avoiding car: the video code (step 3) + 2 upgrades.
  Original: Obstacles_avoiding_robot_car.ino (Mahade DIY). Wiring and pins unchanged.
  Every change is marked  // NEW  - everything else is exactly the video code.
  The Webots twin of this file: ROS/controllers/upgraded_code/upgraded_code.py
*/
#include <Servo.h>

// -------- ULTRASONIC --------
#define trigPin 3
#define echoPin 2

// -------- MOTOR DRIVER --------
#define IN1 10
#define IN2 9
#define IN3 8
#define IN4 7

#define ENA 11
#define ENB 6

// -------- SERVO --------
#define servoPin 5
Servo myServo;

// -------- SPEED --------
int speedLeft = 140;
int speedRight = 140;

// NEW 1: look around while driving. Looking only straight ahead misses two things:
//  - slanted walls: the sound bounces away like light off a mirror and never comes back
//  - box corners in front of the car's front corners: the sound beam is only ~30 degrees wide,
//    so up close it sees the middle of the bumper, not its edges
// 35 degrees to each side fills that gap (tested in Webots: 25, 30, 35 and 45 degrees).
const int SCAN_ANGLES[] = {90, 125, 90, 55};  // servo angles: ahead, left, ahead, right
const int SCAN_COUNT = 4;
int scanIndex = 0;

// NEW 2: if the distance straight ahead stops changing, the car is probably not moving -> stuck
// (for example a wheel rubbing a box the sensor can't see).
// Limit: with no echo (open space over ~4 m) the reading is always 200, so it "doesn't change"
// either. Then the car turns every couple of seconds.
// Without wheel sensors it can't tell the difference.
const unsigned long STUCK_TIME = 1500;  // ms
int lastAheadDist = 0;
unsigned long lastProgressTime = 0;

// -------- SETUP --------
void setup() {
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);

  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  pinMode(ENA, OUTPUT);
  pinMode(ENB, OUTPUT);

  myServo.attach(servoPin);
  myServo.write(90);

  Serial.begin(9600);  // NEW: so you can watch the car's decisions in the Serial Monitor

  stopCar();
  delay(1000);
  lastProgressTime = millis();  // NEW 2
}

// -------- LOOP --------
void loop() {

  // NEW 1: point the sensor at the next scan angle, give the servo time to get there
  int angle = SCAN_ANGLES[scanIndex];
  scanIndex = (scanIndex + 1) % SCAN_COUNT;
  myServo.write(angle);
  delay(100);

  int frontDist = getDistance();

  // NEW 2: when looking straight ahead, check that the distance is still changing
  if (angle == 90 && abs(frontDist - lastAheadDist) > 5) {
    lastAheadDist = frontDist;
    lastProgressTime = millis();
  }
  bool stuck = millis() - lastProgressTime > STUCK_TIME;

  if (frontDist > 25 && !stuck) {  // NEW 2: "&& !stuck"
    forward();
  }
  else {
    if (stuck) Serial.println("stuck! (nothing changes ahead)");  // NEW

    // STOP
    stopCar();
    delay(100);

    // SMALL BACKWARD (create turning space)
    backward();
    delay(350);   // adjust if needed (200-400)

    stopCar();
    delay(100);

    // SCAN LEFT & RIGHT
    int rightDist = lookRight();
    int leftDist  = lookLeft();

    delay(100);

    // DECIDE DIRECTION
    // YOUR TURN (see the guide, "Exercise"): if BOTH sides are closer than 25 cm, it's a dead end,
    // and a 90 degree turn just faces another wall. Add an "if" here that turns the car around.
    Serial.print("obstacle! right=");  // NEW: 4 print lines
    Serial.print(rightDist);
    Serial.print("cm left=");
    Serial.println(leftDist);
    if (rightDist > leftDist) {
      turnRight();
    } else {
      turnLeft();
    }

    stopCar();
    delay(100);
    lastProgressTime = millis();  // NEW 2: fresh start after turning
  }
}

// -------- ULTRASONIC --------
int getDistance() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);

  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  long duration = pulseIn(echoPin, HIGH, 25000);

  if (duration == 0) return 200;

  return duration * 0.034 / 2;
}

// -------- SCAN SERVO --------
int lookRight() {
  myServo.write(10);
  delay(300);
  int d = getDistance();
  myServo.write(90);
  delay(200);
  return d;
}

int lookLeft() {
  myServo.write(170);
  delay(300);
  int d = getDistance();
  myServo.write(90);
  delay(200);
  return d;
}

// -------- MOVEMENTS --------
void forward() {
  analogWrite(ENA, speedRight);
  analogWrite(ENB, speedLeft);

  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);

  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}

void backward() {
  analogWrite(ENA, speedRight);
  analogWrite(ENB, speedLeft);

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);

  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

void turnRight() {
  analogWrite(ENA, speedRight);
  analogWrite(ENB, speedLeft);

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);

  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);

  delay(400);
}

void turnLeft() {
  analogWrite(ENA, speedRight);
  analogWrite(ENB, speedLeft);

  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);

  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);

  delay(400);
}

void stopCar() {
  analogWrite(ENA, 0);
  analogWrite(ENB, 0);

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}
