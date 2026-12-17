// Obstacle-avoiding car | New Mansoura University (old 2-wheel version, kept for reference)
// Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
// Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
/*
  Obstacle-avoiding RC car - Arduino Uno R3

  Hardware: HC-SR04 ultrasonic sensor on an SG90 servo, L298N motor driver, 2 DC gear motors.
  This sketch matches ROS/controllers/obstacle_avoider/obstacle_avoider.py (the Webots
  simulation) function by function, so what works in the simulation works here.
  Wiring: see ROS/README.md
*/
#include <Servo.h>

// ---- Pins ----
const int ENA = 5;   // left motor speed (PWM)
const int IN1 = 2;   // left motor direction
const int IN2 = 4;
const int ENB = 6;   // right motor speed (PWM)
const int IN3 = 7;   // right motor direction
const int IN4 = 8;
const int SERVO_PIN = 10;
const int TRIG_PIN = 12;
const int ECHO_PIN = 11;

// ---- Tuning: same names and values as in the simulation ----
const int STOP_DISTANCE_CM = 35;  // obstacle closer than this -> stop and look around
const int CRUISE_SPEED = 170;     // PWM while driving forward (0..255)
const int TURN_SPEED = 170;       // PWM while turning on the spot
const int BACKUP_TIME_MS = 400;   // how long to reverse after seeing an obstacle
const int TURN_90_TIME_MS = 280;  // how long a ~90 degree turn takes: CALIBRATE on your car!
const int LOOK_ANGLE = 70;        // how far the servo turns left/right when looking around
const int SCAN_ANGLES[] = {0, 45, 0, -45};  // sweep while driving (catches slanted walls)
const int SCAN_COUNT = 4;
const int SCAN_WAIT_MS = 100;     // time per scan step: the servo needs ~80 ms to turn 45 degrees
const unsigned long STUCK_TIME_MS = 1500;  // distance ahead unchanged this long = stuck
const int SERVO_CENTER = 90;      // servo angle that points the sensor straight ahead

Servo servo;

// Speed of each side, -255..255. Positive = forward, negative = backward.
void setMotor(int enPin, int inA, int inB, int pwm) {
  digitalWrite(inA, pwm > 0 ? HIGH : LOW);
  digitalWrite(inB, pwm < 0 ? HIGH : LOW);
  analogWrite(enPin, constrain(abs(pwm), 0, 255));
}

void drive(int leftPwm, int rightPwm) {
  setMotor(ENA, IN1, IN2, leftPwm);
  setMotor(ENB, IN3, IN4, rightPwm);
}

void stopCar() {
  drive(0, 0);
}

// HC-SR04 distance in cm. 400 means nothing in range (same as the simulation).
int readDistanceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);  // a 10 us pulse starts one measurement
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  unsigned long echoUs = pulseIn(ECHO_PIN, HIGH, 25000UL);  // give up after 25 ms (~4 m)
  if (echoUs == 0) return 400;   // no echo came back
  return echoUs / 58;            // sound needs 58 us per cm, there and back
}

// Turn the servo (0 = straight ahead, + = left, - = right) and measure there.
int look(int angleDeg, int waitMs) {
  servo.write(SERVO_CENTER + angleDeg);
  delay(waitMs);  // give the servo time to arrive
  return readDistanceCm();
}

// After an obstacle: which way should the car go? Return 'L', 'R' or 'B' (turn back).
char chooseDirection(int leftCm, int rightCm) {
  // TODO (your turn!): what if BOTH sides are blocked (a dead end)? Return 'B' for that case.
  return leftCm > rightCm ? 'L' : 'R';
}

void turn(char direction) {
  if (direction == 'L') {
    drive(-TURN_SPEED, TURN_SPEED);
    delay(TURN_90_TIME_MS);
  } else if (direction == 'R') {
    drive(TURN_SPEED, -TURN_SPEED);
    delay(TURN_90_TIME_MS);
  } else {  // 'B' = U-turn
    drive(TURN_SPEED, -TURN_SPEED);
    delay(2 * TURN_90_TIME_MS);
  }
  stopCar();
}

void avoidObstacle() {
  stopCar();
  drive(-CRUISE_SPEED, -CRUISE_SPEED);  // back up a little
  delay(BACKUP_TIME_MS);
  stopCar();
  int rightCm = look(-LOOK_ANGLE, 250);
  int leftCm = look(LOOK_ANGLE, 250);
  look(0, 250);
  char direction = chooseDirection(leftCm, rightCm);
  Serial.print("obstacle! left=");
  Serial.print(leftCm);
  Serial.print("cm right=");
  Serial.print(rightCm);
  Serial.print("cm -> turn ");
  Serial.println(direction);
  turn(direction);
}

int scanIndex = 0;
int lastAheadCm = 0;
unsigned long lastProgressMs = 0;

void setup() {
  pinMode(ENA, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(ENB, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  servo.attach(SERVO_PIN);
  Serial.begin(9600);
  stopCar();
  look(0, 250);
  delay(2000);  // 2 seconds to put the car on the floor
  lastProgressMs = millis();
}

void loop() {
  drive(CRUISE_SPEED, CRUISE_SPEED);
  int angle = SCAN_ANGLES[scanIndex];
  scanIndex = (scanIndex + 1) % SCAN_COUNT;
  int distance = look(angle, SCAN_WAIT_MS);  // short wait: the car keeps moving

  // If the distance straight ahead changes, the car is really moving.
  if (angle == 0 && abs(distance - lastAheadCm) > 5) {
    lastAheadCm = distance;
    lastProgressMs = millis();
  }
  bool stuck = millis() - lastProgressMs > STUCK_TIME_MS;

  if (distance < STOP_DISTANCE_CM || stuck) {
    if (stuck) Serial.println("stuck! (nothing changes ahead)");
    avoidObstacle();
    lastProgressMs = millis();
  }
}
