// Obstacle-avoiding car | New Mansoura University
// By Marrwan Gamal Danewar, 2026. Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.
// Changes and comments (c) 2026 Marrwan Gamal Danewar. The original car code is by Mahade DIY.
// STEP 1 - Motor test. PUT THE CAR ON A BOX SO THE WHEELS ARE IN THE AIR!
// Based on the motor test sketch from the video (FW_BW_RT_LT), same pins,
// with messages added. Open Tools > Serial Monitor (9600 baud) to read
// what the wheels should be doing right now.

// -------- MOTOR DRIVER (L298N) --------
#define IN1 10   // right motor direction
#define IN2 9    // right motor direction
#define IN3 8    // left motor direction
#define IN4 7    // left motor direction
#define ENA 11   // right motor speed (PWM)
#define ENB 6    // left motor speed (PWM)

// -------- SPEED (0-255) --------
// If the car curves when it should go straight, lower the faster side a little.
int speedLeft = 140;
int speedRight = 140;

void setup() {
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  pinMode(ENA, OUTPUT);
  pinMode(ENB, OUTPUT);

  Serial.begin(9600);
  Serial.println("STEP 1: motor test. Wheels in the air!");
  stopCar();
  delay(2000);
}

void loop() {
  Serial.println("FORWARD  : both wheels roll forward");
  forward();
  delay(2000);
  stopCar();
  delay(1000);

  Serial.println("BACKWARD : both wheels roll backward");
  backward();
  delay(2000);
  stopCar();
  delay(1000);

  Serial.println("RIGHT    : left wheel forward, right wheel backward");
  turnRight();
  delay(1500);
  stopCar();
  delay(1000);

  Serial.println("LEFT     : right wheel forward, left wheel backward");
  turnLeft();
  delay(1500);
  stopCar();

  Serial.println("--- again in 3 seconds ---");
  delay(3000);
}

// -------- MOVEMENTS (the same as in the car code) --------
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
}

void turnLeft() {
  analogWrite(ENA, speedRight);
  analogWrite(ENB, speedLeft);
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

void stopCar() {
  analogWrite(ENA, 0);
  analogWrite(ENB, 0);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}
