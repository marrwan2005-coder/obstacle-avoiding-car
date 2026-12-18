# Obstacle-Avoiding Car: Full Build Guide

*By Marrwan Gamal Danewar · New Mansoura University · Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr*

Project files on GitHub: [github.com/marrwan2005-coder/obstacle-avoiding-car](https://github.com/marrwan2005-coder/obstacle-avoiding-car)

**Arduino Uno · HC-SR04 ultrasonic sensor on an SG90 servo · L298N motor driver · 2WD chassis · 3 × 18650 battery (11.1 V)**

![My car](photos/my_car.jpg)

## What it does

The car drives forward and keeps measuring the distance in front of it with sound.
When something is closer than 25 cm, it stops and backs up a little.
Then it turns the sensor to look right and left, and turns toward the side with more space.
Then it drives on.

One wire needs special care (the **VIN fix**, Step 4), and the guide explains why.

## What's in this folder

| File or folder | What it is |
|---|---|
| `GUIDE.md` / `GUIDE.pdf` | This guide (the PDF also has all the code) |
| `code/step1_motor_test/` | Test the motors (Step 6) |
| `code/step2_sensor_test/` | Test the sensor and the servo (Step 8) |
| `code/step3_obstacle_car/` | The base car code (Step 9) |
| `code/step4_obstacle_car_upgraded/` | The base code plus 2 upgrades (Step 11) |
| `wiring/obstacle_car_wiring.fzz` | The wiring diagram. Open it in Fritzing |
| `wiring/obstacle_car_wiring.png` | The same diagram as a picture |
| `wiring/custom_parts/` | The L298N module and the battery holder as Fritzing parts |
| `wiring/cable_routes.png` | Top view of the car: where the wire bundles run (Step 12) |
| `photos/my_car.jpg` | Your car |
| `cutting/` | Cut file for the plate and the motor holders, for a laser or a CNC (Appendix C) |
| `tools/` | Small programs that build the PDF, the wiring diagram, the top-view drawing and the plate cut file, and check the wiring |

---

## 1. Parts list

| # | Part | How many | Notes |
|---|---|---|---|
| 1 | 2WD robot car chassis kit | 1 | Acrylic plate, 2 yellow TT gear motors, 2 wheels, 1 caster wheel, screws. No kit? Cut the plate yourself (Appendix C) |
| 2 | Arduino Uno R3 + USB cable | 1 | The brain |
| 3 | L298N motor driver module | 1 | Red board with a black heatsink |
| 4 | HC-SR04 ultrasonic sensor | 1 | The "eyes" |
| 5 | SG90 micro servo, with its horns and screws | 1 | Turns the sensor left and right |
| 6 | Bracket that holds the sensor on the servo | 1 | Plastic bracket, or hot glue |
| 7 | Battery holder for 3 × 18650 cells, with red and black leads | 1 | 3 cells in series give 11.1 V |
| 8 | 18650 Li-ion cells | 3 | Protected cells are safest |
| 9 | Li-ion charger for 18650 cells | 1 | Never charge with anything else |
| 10 | ON/OFF switch | 1 | Slide or rocker switch, 2 A or more, with 2 wires already on it. Some battery holders have one built in |
| 11 | Mini breadboard (170 holes) | 1 | Optional. See Section 7 if you have none |
| 12 | Jumper wires, male-to-female, 20 cm | 10, plus a few spare | For the L298N pins and the sensor (wires 12–21) |
| 13 | Jumper wires, male-to-male, 20 cm | 7, plus a few spare | For the breadboard, the servo plug and the screw terminals (wires 4–7, 22–24) |
| 14 | Small zip ties (about 100 mm), electrical tape, and masking tape (for labels) | a bag | For tidying the wires (Step 12) |

**Tools:** small screwdrivers (cross and flat), double-sided tape or hot glue, small side cutters (to trim zip ties), a pen,
a computer with the **Arduino IDE**.
A **soldering iron** is needed only if your switch has no wires on it.
A **multimeter** is very useful for checking the battery voltage.

---

## 2. Safety first

- **Li-ion cells are strong.** A short circuit makes wires hot enough to burn you. Never let the red and black battery leads touch.
- Put the cells in the holder the right way round: **+ to +**.
- Charge the cells only with a **Li-ion charger**. Don't charge them while nobody watches.
- Use cells of the same kind and age. Charge them all fully, then put them in together. This way one cell can't run empty before the others.
- The Arduino's **VIN pin** and the **L298N** have **no protection against a reversed battery**. Reversed, the L298N shorts the battery: wires get hot and both boards can die. Check + and − twice before you switch on.
- Unplug the USB cable and **switch off** before you change any wire.
- Do the first tests with the **wheels in the air**: put the car on a box.
- Switch off and take the cells out when you are done.

---

## 3. The wiring diagram

![Wiring diagram](wiring/obstacle_car_wiring.png)

How to read it:

- The diagram is drawn in **Fritzing** (`wiring/obstacle_car_wiring.fzz`). Each wire ends on the pin it connects to.
  In print the pin names are tiny: use the wire table in Section 6, or zoom into `wiring/obstacle_car_wiring.png` on a screen.
- Every wire is straight, with square corners. A wire connects only at its two ends. Where two wires cross, they do **not** touch.
- Two screws take 2 wires each: **+12V** (wires 2 and 4) and **GND** (wires 3 and 5). In the diagram, those 2 wires meet just below the screw.
- The sensor's red VCC wire goes around the sensor. That only keeps it clear of the TRIG and ECHO wires.
- **Right** and **left** always mean the car's right and left, seen from behind, looking where the car drives.
- The diagram is not a map of the car. The RIGHT motor is drawn on the left, next to OUT1 and OUT2. Go by the labels, not by where a part sits in the picture. Step 12 has a top view of the real car.
- Behind ENA and ENB, the L298N has 2 small **5V** pins. The jumper caps sat on them. They stay empty.
- The mini breadboard is drawn turned sideways, so its 5-hole strips run left to right.
  The **left 5 holes of the top row are GND**. The **right 5 holes of the top row are 5V**.
  The two halves of a row are *not* connected to each other.

What the parts do, in short:

- The **battery** (3 cells, 11.1 V) goes through the **switch** to the L298N. The L298N uses it to drive the motors.
- The same switched battery wire also powers the **Arduino**, through its VIN pin.
- The L298N has a small **5 V regulator**. Its 5V output feeds the breadboard. The sensor and the servo get their power there.
- The Arduino tells the L298N, with 6 wires, which way and how fast each motor turns.
- The Arduino starts each sound pulse (TRIG), listens for the echo (ECHO), and moves the servo.
- **All grounds (GND) are connected together.** Without a shared ground, the signals don't work.

---

## 4. Build it, step by step

Each step names the wires it connects. The numbers match the full wire table in Section 6.

### Step 1: Build the chassis

1. Screw the 2 motors under the plate with their brackets. Push the wheels onto the motor shafts.
   No plate? Appendix C shows how to cut one.
2. Screw on the caster wheel at the other end of the car.
3. Fix the **battery holder** at the back, the **L298N** in the middle and the **Arduino** on one side. Use screws, spacers or double-sided tape.
   Have a mini breadboard? Stick it on a free spot near the L298N (it has sticky tape on its back).
   Make sure no metal screw touches the bottom of the Arduino or the L298N. That would short-circuit them.
4. Push the **servo** through the front slot. Put the **sensor** in its bracket on top of the servo, but don't tighten the horn screw yet (Step 8 centres it).
5. Fix the **switch** where you can reach it.

### Step 2: Prepare the L298N

1. **Pull off the ENA and ENB jumper caps.** They are the two small black caps at the two ends of the 6-pin header.
   If they stay on, the motors always run at full speed and the speed numbers in the code do nothing.
   Each cap sat on 2 pins: **ENA** (or **ENB**), and a **5V** pin behind it.
   ENA and ENB are the pins in the same row as IN1–IN4. Check the white labels on your board.
   **Never put an Arduino wire on a 5V pin.** That can burn out the Arduino pin. Keep the caps somewhere safe.
2. **Leave the 5V-EN jumper on.** It is the third cap, near the screw terminals. It switches on the L298N's 5 V regulator.

### Step 3: Motors to the L298N (wires 8–11)

1. **Right motor** → **OUT1** and **OUT2**.
2. **Left motor** → **OUT3** and **OUT4**.

In your photo the L298N's pin header faces the front of the car.
Then OUT1 and OUT2 are on the car's right side, right next to the right motor.
Don't worry which motor wire goes in which screw. Step 6 checks that.

### Step 4: Power wiring (wires 1–5)

Keep the cells **out** of the holder while you wire. They go in at Step 6.

1. **Battery +** (red lead) → the **middle pin** of the switch. (A 2-pin rocker switch: either pin.)
   Use a switch that already has wires on it, or solder them on and cover the joints with tape.
   Battery holder with its own switch? Use that one instead: the red lead goes straight to the L298N **+12V** screw.
2. One **side pin** of the switch → L298N **+12V** screw.
   ("+12V" is just the name of the motor-power input. 11.1 V, or 12.6 V when the cells are full, is fine there.)
3. **Battery −** (black lead) → L298N **GND** screw.
4. L298N **+12V** screw → Arduino **VIN**. **This is the VIN fix.**
5. L298N **GND** screw → Arduino **GND** (the GND pin next to pin 13).

Two wires go into the +12V screw, and two into the GND screw.
Wrap the bare wire around the jumper's metal pin, push both in, tighten the screw, and pull each wire gently to check.

> **Why the VIN fix?** It looks natural to connect VIN to the L298N **+5V** screw.
> But VIN needs at least 7 V, because it goes through the Arduino's own 5 V regulator.
> With only 5 V in, the Arduino runs at about 4 V and can reset when the servo moves.
> So here VIN goes to the **+12V** screw: the battery, after the switch.

### Step 5: L298N control pins to the Arduino (wires 12–17)

| L298N pin | Arduino pin | Job |
|---|---|---|
| ENA | D11 | Right motor speed |
| IN1 | D10 | Right motor direction |
| IN2 | D9 | Right motor direction |
| IN3 | D8 | Left motor direction |
| IN4 | D7 | Left motor direction |
| ENB | D6 | Left motor speed |

Use male-to-female jumpers: the female end goes on the L298N pin, the male end into the Arduino.
For **ENA** and **ENB**, use the pin in the row with IN1–IN4, not the 5V pin behind it (Step 2).
Not sure which is which? With the battery ON, a multimeter shows 5 V between the 5V pin and the GND screw.

### Step 6: Test the motors (`code/step1_motor_test`)

1. Install the **Arduino IDE**. Open `code/step1_motor_test/step1_motor_test.ino`.
2. **Put the car on a box, wheels in the air.** Put the cells in the holder, + to + (look at the marks in the holder).
3. Switch the battery **ON**. The power lights on the L298N and the Arduino come on.
   Something gets hot or smells? Switch off at once and check wires 1–5.
4. Plug in the USB cable. Choose **Tools → Board → Arduino AVR Boards → Arduino Uno**, and the right **Tools → Port**.
5. Click **Upload** (the → arrow). Open **Tools → Serial Monitor** and set it to **9600 baud**.
6. The monitor says what the wheels should do. Compare:

| Monitor says | The wheels should... |
|---|---|
| FORWARD | roll forward (the top of each wheel moves toward the front) |
| BACKWARD | roll backward |
| RIGHT | left wheel forward, right wheel backward |
| LEFT | right wheel forward, left wheel backward |

**Fixes.** Fix FORWARD first. Unplug the USB cable and switch off before each change, then run the test again.

- **A wheel turns the wrong way on FORWARD** (one or both): swap that motor's two wires at the L298N.
- **FORWARD is right, but right and left are mixed up** (for example, on RIGHT the *right* wheel goes forward): swap the whole pairs.
  Move the OUT1 wire to OUT3 and the OUT2 wire to OUT4. Move the OUT3 wire to OUT1 and the OUT4 wire to OUT2.
- **Wheels don't move, or only hum:** check the battery is charged, the switch is ON, and the ENA/ENB caps are off, with the wires on the ENA/ENB pins (not the 5V pins) going to D11 and D6.

The USB cable and the battery can be connected at the same time. With the switch ON, the Arduino uses the battery by itself.
With the switch OFF, a little USB power leaks out of VIN into the L298N. So always unplug the USB cable first, then switch off.

### Step 7: Sensor, servo and the breadboard (wires 6, 7, 18–24)

**Unplug the USB cable, then switch off.**

On a mini breadboard, each strip of **5 holes in a row** is connected inside.
Pick one 5-hole strip for **5V** and another for **GND**. Mark them with a pen: **+** and **−**.

1. L298N **+5V** screw → the **5V** strip. (Wire 6)
2. Arduino **GND** (on the POWER side of the board) → the **GND** strip. (Wire 7)
3. Sensor: **VCC** → 5V strip, **GND** → GND strip, **TRIG** → **D3**, **ECHO** → **D2**. (Wires 18–21)
4. Servo: **brown** → GND strip, **red** → 5V strip, **orange** → **D5**. (Wires 22–24)
   The servo plug is female: push male-to-male jumpers into it.

No breadboard? See **Section 7**.

### Step 8: Test the sensor and the servo (`code/step2_sensor_test`)

1. Car still on the box. Battery ON. Upload `step2_sensor_test`. Open the Serial Monitor (9600).
2. The servo turns the sensor to the **right**, then to the **left**, then **straight ahead**.
    - If it looks **left** when the monitor says "Looking RIGHT", the servo is mounted the other way round.
      Otherwise the car turns *toward* obstacles. Turn the servo over.
      Or swap 10 and 170 in `lookRight()` and `lookLeft()` in both car sketches, `step3_obstacle_car.ino` and `step4_obstacle_car_upgraded.ino`.
      (The step 2 test keeps its old names. That's OK.)
    - To watch the sweep again, press the Arduino's **RESET** button.
3. The servo now stays at 90 (straight ahead). **Centre the sensor now:** pull off the horn or bracket, put it back pointing straight forward, and tighten its small screw.
4. Move your hand in front of the sensor. The distance in cm must change.
    - `200` means "no echo": nothing in range, or a soft or slanted surface.
    - At 25 cm or closer the monitor says "the car would stop and turn".

### Step 9: The base car code (`code/step3_obstacle_car`)

1. Upload `step3_obstacle_car` (car on the box). The wheels start turning 1 second after the upload.
2. Unplug the USB cable. Switch off. Put the car on the floor. Switch on.
3. The car drives. When something is closer than 25 cm, it stops, backs up, looks right and left, and turns toward the free side.

### Step 10: Calibrate

Every car is a little different. Change one thing at a time, upload, test.
All of these are in `step3_obstacle_car.ino` (and the same lines in `step4_obstacle_car_upgraded.ino`).

| What you see | What to change |
|---|---|
| Too slow, or doesn't move on carpet | Charge the battery first. Then raise `speedLeft` and `speedRight`, but not above about 160 (Section 5). Then check the turns again |
| Drives in a curve **to the right** | The left wheel is faster: lower `speedLeft` by 5–10 |
| Drives in a curve **to the left** | Lower `speedRight` by 5–10 |
| Turns **more** than 90° when avoiding | Lower `delay(400)` in `turnRight()` and `turnLeft()`. Try 250: on 3 wheels the simulator turned about 160° with 400 ms, and about 95° with 250 ms. Do this only with the upgraded code (Step 11): the base code gets stuck much more with 90° turns (Section 13) |
| Turns **less** than 90° | Raise it (try 500) |
| Bumps into things before it stops | Raise the `25` in `if (frontDist > 25)` to 30–35 |
| Backs up too much or too little | Change `delay(350)` after `backward()` (try 200–400) |

Floors matter: tiles slip more than carpet. Calibrate on the floor where the car will drive.

### Step 11: The upgraded code (`code/step4_obstacle_car_upgraded`)

The base code works well in open space. In a room with boxes and corners it can get stuck.
`step4_obstacle_car_upgraded` is the base code plus 2 upgrades. Every changed line is marked `// NEW`.

1. **It looks around while driving.** The servo cycles through ahead → 35° left → ahead → 35° right.
   The sound beam is only about 30° wide, so looking only straight ahead misses things in front of the car's corners.
2. **Stuck check.** If the distance straight ahead doesn't change for 1.5 s, the car is probably not moving
   (for example a wheel rubbing a box). It then backs up, looks and turns, the same as for an obstacle.
   Limit: in open space with no echo (more than about 4 m), the reading stays at 200, so the car also turns every couple of seconds.

It also prints its decisions. Open the Serial Monitor with the USB cable plugged in, and the car on the box.

I tested both versions in a Webots simulation of your 3-wheel car (6 starting spots, 4 minutes each):

| | crashes | distance driven | time stuck against something |
|---|---|---|---|
| Base code (`step3`) | 200 | 426 m | 371 s of 1440 s (26%) |
| Upgraded code (`step4`) | 34 | 374 m | 7 s (under 1%) |

Your real car will give different numbers, but the same kind of difference.

### Step 12: Tidy the wires

Loose wires catch on things, slip off their pins, and get in front of the sensor.
Tidy them once the car drives well. Your photo shows long jumpers in high loops over the car: those are the ones to fix.

![Top view of the car: where the wires run](wiring/cable_routes.png)

This is a top view of your car, front at the top. Your parts may sit a little differently. The idea stays the same.

1. **Take a photo of the car first.** If a wire comes out later, the photo and the wire table (Section 6) show where it goes.
2. **Unplug the USB cable, then switch off.**
3. **Make 4 bundles.** The numbers match the picture.
    - **1 Power** (wires 1–5): battery → switch → L298N screws → Arduino VIN and GND. Wire 5 goes to the GND pin next to pin 13, not to a GND pin on the POWER side. Keep them short, along the edge of the plate.
    - **2 Motor control** (wires 12–17): the 6 wires from the L298N pins to D6–D11. Lay them side by side, flat, like a ribbon.
    - **3 Sensor and servo** (wires 18–24, plus 6 and 7 if you have a breadboard): to D2, D3 and D5. Their 5V and GND wires go to the breadboard, or to the Arduino and the L298N (Section 7).
      No breadboard? The servo's red wire goes to the L298N +5V screw, not to the Arduino.
      The picture shows the car without a breadboard. Have one? Keep wires 6 and 7 in this bundle.
    - **4 Motor wires** (wires 8–11): twist each motor's 2 wires together. Run them under the plate and up through a hole next to the L298N screws.
4. **Leave a slack loop at the sensor.** The sensor turns with the servo, from 10° to 170°, so its 4 wires (18–21) move. The servo's own cable does not.
   Give the 4 sensor wires a loose loop with about 3 cm of extra wire, right behind the sensor. A tight bundle stops the servo or pulls a plug off.
5. **Tie each bundle** every 5–8 cm with a small zip tie, and tie it to a hole in the plate. Pull the tie snug, not tight: a tight tie can cut into a wire. Cut the tails only after the test in item 11.
6. **Keep these places clear:**
    - the space in front of the sensor (its sound beam),
    - the wheels and the caster: keep wires about 1 cm away,
    - the top of the L298N heatsink: it gets warm.
7. **Shorten the long loops.** Fold extra length into the bundle instead of letting it arch over the car.
8. **Label the ends.** Wrap a small piece of masking tape around each wire near its plug, and write its number from Section 6 on it with a pen.
9. **Keep the USB port, the switch and the RESET button easy to reach.**
10. **Don't glue the plugs.** If a jumper keeps falling off, hold it with a bit of tape. You can still unplug it later.
11. **Test again, car on the box.** Upload `step1_motor_test`, then `step2_sensor_test`. Watch the servo sweep: no wire may pull or rub. All good? Cut the zip-tie tails.
    Then upload your car code again (`step3` or `step4`).

---

## 5. Battery notes (3 × 18650 cells)

Your car uses **3 cells in series: 11.1 V**. Put a cell in every slot: with one slot empty there is no power at all.
Measure the voltage with a multimeter across the L298N **+12V** and **GND** screws, with the switch ON.

| Battery state | Voltage (3 cells) |
|---|---|
| Full | 12.6 V |
| Normal | 11.1 V |
| **Recharge now** | **about 10.5 V** (3.5 V per cell) |
| Empty (stop!) | about 9.6 V |

- **Speed.** The L298N loses about 2 V inside itself. So speed 140 gives the motors about 5 V, and almost 6 V when the cells are full.
  Don't go above about 160: that is already about 6 V, the most TT motors are made for.
- **Keep the 5V-EN jumper on.** Full cells give 12.6 V. Some L298N guides say to take the 5V-EN jumper off above 12 V. Keep it on: without it, the sensor and the servo get no 5 V.
  Its 5 V regulator (the small black part marked 78M05, near the screw terminals) takes up to 35 V.
  But it gets hot once the servo moves: too hot to touch. That is normal here, and it protects itself from too much heat.
  Don't touch it while the car runs. The Arduino's VIN is fine with 12.6 V.

---

## 6. Full wire table (all 24 wires)

Wire colors are the ones in the Fritzing diagram. Use any colors you like, but red for + and black for GND helps a lot.

| # | From | To | Color |
|---|---|---|---|
| | **Power** | | |
| 1 | Battery + (red lead) | Switch, middle pin | red |
| 2 | Switch, side pin | L298N +12V | red |
| 3 | Battery − (black lead) | L298N GND | black |
| 4 | L298N +12V | Arduino VIN (the VIN fix) | red |
| 5 | L298N GND | Arduino GND (next to pin 13) | black |
| 6 | L298N +5V | Breadboard 5V strip | red |
| 7 | Arduino GND (POWER side) | Breadboard GND strip | black |
| | **Motors** | | |
| 8 | L298N OUT1 | Right motor | red |
| 9 | L298N OUT2 | Right motor | black |
| 10 | L298N OUT3 | Left motor | black |
| 11 | L298N OUT4 | Left motor | red |
| | **L298N control** | | |
| 12 | L298N ENA (cap removed; not the 5V pin) | Arduino D11 | purple |
| 13 | L298N IN1 | Arduino D10 | blue |
| 14 | L298N IN2 | Arduino D9 | green |
| 15 | L298N IN3 | Arduino D8 | yellow |
| 16 | L298N IN4 | Arduino D7 | light blue |
| 17 | L298N ENB (cap removed; not the 5V pin) | Arduino D6 | grey |
| | **Ultrasonic sensor (HC-SR04)** | | |
| 18 | Sensor VCC | Breadboard 5V strip | red |
| 19 | Sensor TRIG | Arduino D3 | pink |
| 20 | Sensor ECHO | Arduino D2 | dark yellow |
| 21 | Sensor GND | Breadboard GND strip | black |
| | **Servo (SG90)** | | |
| 22 | Servo orange (signal) | Arduino D5 | orange |
| 23 | Servo red (+) | Breadboard 5V strip | red |
| 24 | Servo brown (−) | Breadboard GND strip | brown |

I checked the Fritzing file with a small program. It rebuilds every connection from the file and compares it with this table and with the pin numbers in all 4 sketches. They all match.

---

## 7. No breadboard?

Your photo shows no breadboard. You can use the Arduino's own pins instead.
Change only wires 6, 7, 18, 21, 23 and 24, like this:

| # | From | To (instead of the breadboard) |
|---|---|---|
| 18 | Sensor VCC | Arduino **5V** |
| 21 | Sensor GND | Arduino **GND** (POWER side, first GND pin) |
| 23 | Servo red (+) | L298N **+5V** screw |
| 24 | Servo brown (−) | Arduino **GND** (POWER side, second GND pin) |
| 6, 7 | — | not needed |

Every other wire stays the same. The code doesn't change.
The sensor then gets its 5V from the Arduino. The servo gets it from the L298N.

---

## 8. How the code works

The whole car is this loop, repeated forever (`step3_obstacle_car.ino`):

```cpp
void loop() {
  int frontDist = getDistance();      // how far is the thing in front? (cm)
  if (frontDist > 25) {
    forward();                        // far away: keep driving
  } else {
    stopCar();   delay(100);
    backward();  delay(350);          // back up a little, to get room to turn
    stopCar();   delay(100);
    int rightDist = lookRight();      // servo to 10 degrees, measure
    int leftDist  = lookLeft();       // servo to 170 degrees, measure
    delay(100);
    if (rightDist > leftDist) turnRight();   // turn to the side with more space
    else                      turnLeft();
    stopCar();   delay(100);
  }
}
```

**Measuring distance** (`getDistance()`):

1. A 10 µs pulse on TRIG makes the sensor send 8 short sound "clicks" (40 kHz, too high to hear).
2. ECHO stays HIGH until the echo comes back. `pulseIn()` measures how long, in microseconds.
3. Sound travels 0.034 cm per microsecond. It goes there **and back**, so: `distance = time × 0.034 / 2`.
4. If no echo comes back within 25 ms (about 4 m), `pulseIn()` gives 0, and the code returns 200 ("all clear").

**Driving** (`forward()`, `turnRight()`...): `analogWrite(ENA, speed)` sets how fast (0–255).
IN1/IN2 set the right motor's direction, IN3/IN4 the left motor's: HIGH/LOW = forward, LOW/HIGH = backward.
A turn is one wheel forward and the other backward for 400 ms.

---

## 9. Troubleshooting

| Problem | Try this |
|---|---|
| Nothing happens, no lights | Switch ON? Cells charged and the right way round? A cell in every slot of the holder? Check wires 1–5. Wire 5 is the Arduino's only GND |
| Arduino on, motors never move | ENA/ENB caps off, and the wires on the ENA/ENB pins (not the 5V pins), going to D11/D6? Battery charged (above 10.5 V)? |
| Motors always at full speed | ENA/ENB jumper caps are still on. Pull them off |
| One wheel goes backward | Swap that motor's two wires at the L298N |
| Car turns *toward* obstacles | Servo mounted the other way (Step 8), or right and left motors swapped (Step 6) |
| Arduino restarts when the servo moves | Check the VIN fix: wire 4 goes to the +12V screw, not +5V. Check that wires 4 and 5 sit tight at both ends. Recharge the battery |
| Servo twitches | Recharge the battery. Add a 470 µF capacitor (16 V or more) across the breadboard 5V and GND strips. No breadboard: across the L298N +5V and GND screws. The leg by the stripe (−) goes to GND. It can burst if put in backwards. After some minutes of driving? The L298N's 5 V regulator may be too hot: switch off, let it cool, and check that no wire stops the servo |
| Distance is always 200 | TRIG and ECHO swapped or loose? Sensor powered (5V and GND)? |
| Distance jumps, or the car stops for nothing | The sensor sees the floor or the car itself. Tilt it up a little. A wire in front of the sensor? Tidy it (Step 12). Recharge the battery |
| A wire comes loose while driving | Push every jumper all the way in. Tidy and tie the wires (Step 12) |
| Car hits things with its front corners | Use the upgraded code (Step 11). Raise the 25 to 30 |
| Car gets stuck in corners | Use the upgraded code (Step 11) |
| Upload fails | Check Tools → Board and Tools → Port. Close the Serial Monitor and try again |

---

## 10. Exercise (your turn)

Open `code/step4_obstacle_car_upgraded/step4_obstacle_car_upgraded.ino`.
Find the `YOUR TURN` comment under `// DECIDE DIRECTION`.

Right now, if **both** sides are blocked (a dead end), the car turns only 90° and faces another wall.
Add an `if`: when `rightDist` **and** `leftDist` are both below 25, turn around instead.

- Hint 1: in C++, "and" is written `&&`. The condition goes in `( )`, the code in `{ }`, and an extra case is `else if`.
- Hint 2: once your turn is tuned to about 90° (Step 10), two `turnRight()` in a row turn the car around.
- Print a message with `Serial.println("...")` so you can see it happen in the Serial Monitor.

The answer is in Appendix A. Try it yourself first.

---

## 11. Use the GitHub repo

Everything in this project is in one place on GitHub: [github.com/marrwan2005-coder/obstacle-avoiding-car](https://github.com/marrwan2005-coder/obstacle-avoiding-car).

**Get a copy**

1. Open the link. Click the green **Code** button, then **Download ZIP**.
2. Right-click the ZIP file and choose **Extract All**. You get a folder called `obstacle-avoiding-car-main`.

Know Git? `git clone https://github.com/marrwan2005-coder/obstacle-avoiding-car.git` does the same.

**What's inside**

| Folder | What it is | Open it with |
|---|---|---|
| `Obstacle Avoiding Car Guide/` | This guide, the 4 Arduino sketches and the wiring diagram | A PDF reader, the Arduino IDE, Fritzing |
| `ROS/` | The Webots simulation of the car. "ROS" is only the folder's name: it doesn't use ROS software | Webots (Section 12) |
| `Lesson/` | A one-page lesson with the simulation videos | Double-click `index.html` |
| `Presentation/` | The slides as PowerPoint and PDF, and a video of them | PowerPoint or a PDF reader |
| `Report/` | The project report | A PDF reader |
| `README.md` | The front page you see on GitHub | A web browser |

**Where to start**

- Building the car? Follow this guide from Section 1.
- Want to see the code work first? Use the simulation (Section 12).
- Short on time? Open `Lesson/index.html`.

**Upload a sketch from your copy.** In the Arduino IDE, choose **File → Open** and pick, for example, `Obstacle Avoiding Car Guide/code/step1_motor_test/step1_motor_test.ino`.
Keep each `.ino` file in its own folder: the Arduino IDE needs the folder and the file to have the same name.

The repo is public so you can read it and learn from it. It is not open source: read `LICENSE` before you copy or share any part of it.

---

## 12. Use the simulation

The `ROS` folder has your car in **Webots**, a free robot simulator: the red plate, 2 driven wheels and a caster, the sensor on its servo.
It runs the same code as the real car. So you can try a change safely before you upload it.

**Set it up (once)**

1. Download Webots from [cyberbotics.com](https://cyberbotics.com/) and install it. This project uses Webots **R2027a**.
2. Open Webots. Choose **File → Open World...** and pick `ROS/worlds/obstacle_car.wbt` from your copy.

**Run it**

1. Press **▶ (Run)**. The car waits 1 second, then drives.
2. The scoreboard at the top left shows the time, the crashes, and how long the car has been **stuck against something** (touching a wall or a box).
3. The **Console** at the bottom shows what the car decides, for example `obstacle! right=27cm left=39cm -> turn left`.
   Every 10 s the referee prints a summary line, for example `[referee] 90s: ... driven 28.7 m, crashes: 16, touching for 1 s`.
4. Buttons: **⏸** pause, **⏮** reset (back to the start), **⏩** fast. Drag with the mouse to move the camera, and scroll to zoom.

**Choose which code runs**

| Code in the simulator (`ROS/controllers/`) | Same as this sketch |
|---|---|
| `step1_motor_test` | `step1_motor_test.ino` (Step 6) |
| `step2_sensor_test` | `step2_sensor_test.ino` (Step 8) |
| `base_code` | `step3_obstacle_car.ino` (Step 9) |
| `upgraded_code` | `step4_obstacle_car_upgraded.ino` (Step 11) |

1. Press **⏮** first, so the time goes back to 0.
2. In the scene tree on the left, open **DEF CAR Robot** and click **controller**.
3. Click **Select...**, choose the code, and save the world with **Ctrl+S**.

`step1_motor_test` bumps into the small green cylinder from the normal start. That's fine: it only checks that the wheels turn the right way. For a clean run, hold **Shift** and drag the car to open floor first. **⏮** puts it back.

**Change the code.** Webots runs Python, not Arduino C++. So each sketch has a Python twin with the same lines and the same numbers:
`ROS/controllers/base_code/base_code.py` is `step3_obstacle_car.ino`, and so on.
Open the `.py` file in any text editor, change it, save it, and press **⏮**. Webots starts your new code.
When the change works, make the same change in the `.ino` file and upload it to the car.

**Record a video.** `ROS/README.md` has a one-line command for that. Keep the screen on while it records: if the screen goes to sleep, the recording turns black.

More detail, and how the simulator imitates the Arduino: `ROS/README.md`.

---

## 13. Try one yourself: change the turn

A small experiment in the simulator. It takes about 5 minutes, and the answer is a surprise.

The base code turns for `delay(400)`. On your 3-wheel car, that is about **160°**, almost a U-turn.
A 90° turn sounds better. Test it:

1. Set the code to `base_code` (Section 12). Press **⏮**, then **▶**.
   Wait for the Console line that starts with `[referee] 90s:`, and write down its 3 numbers: driven, crashes, touching.
2. Open `ROS/controllers/base_code/base_code.py`. Find `delay(400)` in `turnRight()` and in `turnLeft()`. Change both to `delay(250)` (about 95°). Save.
3. Press **⏮**, then **▶**. Write down the `[referee] 90s:` numbers again.
4. Compare. The simulator does exactly the same thing every run, so you should get these numbers:

| Turn | Driven | Crashes | Stuck against something |
|---|---|---|---|
| `delay(400)`, about 160° | 28.7 m | 16 | 1 s |
| `delay(250)`, about 95° | 13.0 m | 6 | 64 s |

The "better" turn made the car get stuck. After a 90° turn, the car drives **along** the wall it just met.
A wheel rubs the wall, the rubber drags that side back, and the car turns into the wall again.
The sensor only looks ahead, so it never sees the wall. The big turn points the car away from the wall instead.

It isn't luck. Over 6 starting spots, 4 minutes each:

| Time stuck | Turn 400 ms | Turn 250 ms |
|---|---|---|
| Base code | 371 s (26%) | 1196 s (83%) |
| Upgraded code | 7 s (under 1%) | 20 s (1.4%) |

The upgraded code's stuck check frees the car with either turn. The big turn still crashed a little less: 34 times, against 60.
So: **with the base code, keep 400 ms.** With the upgraded code, both work. 250 ms gives real 90° turns, which the dead-end exercise (Section 10) needs.

Last, put `delay(400)` back, or try your own number. Change one thing at a time, and measure each time.

---

## 14. Mistakes we made, and how we fixed them

Every project has mistakes. Here are ours, so you can skip them.

1. **Arduino VIN on the L298N 5V screw.** The first wiring fed VIN from the L298N 5 V. VIN needs 7 V or more, so the Arduino ran at about 4 V and could reset when the servo moved.
   **Fix:** VIN goes to the **+12V** screw (Step 4).
2. **A turn time made for a 4-wheel car.** `delay(400)` turns a 4-wheel car about 90°. This 3-wheel car pivots on its front wheels, so the same 400 ms turns it about 160°.
   **Fix:** we measured the turns in the simulator (Step 10). Then we found the big turn helps the base code (mistake 5).
3. **The first simulation was a different car.** The first model had 2 wheels and other pins (it's kept in `ROS/old_2wd_version/`), and the next one had 4 wheels. Its turns and crashes didn't match the real car.
   **Fix:** we rebuilt it as this car: one red plate, 2 driven wheels and a caster, the same pins and the same code.
4. **"The simulator is wrong."** In the simulator, the car stuck on slanted walls. We thought the walls were too grippy, so we tested 3 grip values. The car stuck just as much.
   **Fix:** the cause was the code, not the simulator. The sensor can't see a slanted wall, because the sound bounces away like light off a mirror. It can't see a box beside the car either. The real HC-SR04 has the same limits. The upgraded code's stuck check frees the car (Step 11).
5. **"A 90° turn must be better."** With the base code, 90° turns made the car stuck 83% of the time, instead of 26%.
   **Fix:** keep 400 ms with the base code. Measure before you change (Section 13).
6. **Looking only straight ahead.** The sound beam is only about 30° wide. A box in front of the car's corner was never "in front" of the sensor, so the corner hit it.
   **Fix:** the upgraded code looks 35° left and right while it drives (Step 11).
7. **Corners in the simulator.** The Webots sonar can't hear sound that bounces twice, so it doesn't hear an inside corner. A real HC-SR04 often does.
   **Remember:** in corners, the simulator is harder than a real room.
8. **A black recording.** The PC screen went to sleep while the simulator was recording, and the recording turned black after that point.
   **Fix:** keep the screen on while you record.

---

## Appendix A: Exercise answer

Replace the `if`/`else` under `// DECIDE DIRECTION` with:

```cpp
    if (rightDist < 25 && leftDist < 25) {   // dead end: both sides blocked
      Serial.println("dead end -> turn around");
      turnRight();
      turnRight();                            // 2 x 90 degrees = about 180
    } else if (rightDist > leftDist) {
      turnRight();
    } else {
      turnLeft();
    }
```

## Appendix B: Using the Fritzing file

- Fritzing is already installed on your computer. Double-click `wiring/obstacle_car_wiring.fzz` and open the **Breadboard** view.
- The custom L298N and battery-holder parts are saved inside the .fzz file, so it opens on any computer.
- To use these parts in your own drawings, open `wiring/custom_parts/*.fzpz` with **File → Open**. They appear in the **MINE** parts bin.
- Only the Breadboard view is laid out. The Schematic and PCB views show the same parts, but they are not arranged.
- To build the diagram again from scratch, run `python tools/fritzing/make_wiring_diagram.py` in this folder. It needs Fritzing installed.

## Appendix C: Cut your own plate

The plate comes in the chassis kit (part 1). Can't buy the kit? Cut the plate yourself. The `cutting/` folder has the files.

![The plate and its 4 motor holders, all 3 mm acrylic](cutting/obstacle_car_plate.png)

| File | What it is |
|---|---|
| `cutting/obstacle_car_plate.dxf` | The cut file for a laser cutter or a CNC router. Sizes in millimetres |
| `cutting/obstacle_car_plate_1to1.pdf` | The same drawing on A4 paper, at real size |
| `tools/make_plate.py` | The program that draws and checks the 3 files |

**What it is.** A copy of the common 2WD kit plate: 210 × 150 mm, with the same outline, holes and slots.
The maker never published a drawing, so it was measured from photos of the plate. Every hole can be off by about 0.5 mm.
It also has the **4 motor holders** (the T-shaped pieces). All the parts fit on a 280 × 155 mm sheet of **3 mm acrylic**.

The DXF has 2 layers:

- **CUT**: cut all the way through. Cut the holes first and the outline last, so the plate does not move. Most laser software does this by itself.
- **ENGRAVE**: the name across the middle. Engrave it lightly, or switch the layer off.

**How the holders work.** Each motor uses 2 holders. The inner holder goes down through the holder slot. The outer one sits in the small notch in the plate edge.
The wide top of each holder rests on the plate. Two M3 bolts, 30 mm long, go through holder, motor and holder, with a nut on the end.
The cross-shaped hole above each motor is for a speed-sensor disc. You don't need it for this car.

**1. Do the paper test first.** Print the PDF at **100 %** ("Actual size", not "Fit to page").
Measure the black bar on the page. It must be 50 mm. If it isn't, fix the print setting before you go on.
Cut out the paper plate. Lay your motors, wheels and boards on it, and check that the holes line up.

**2. Laser cutter (best).** A laser cuts acrylic with smooth, clear edges. Use **cast** acrylic, 3 mm thick, and leave its protective film on while it cuts.
No laser at home? A makerspace, a FabLab or a laser-cutting shop can cut it. Send them the DXF and say: "3 mm acrylic, cut the CUT layer, engrave the ENGRAVE layer".

**3. CNC router.** It works too, with a few changes:

- Use a **2 mm single-flute bit made for plastic** ("O-flute"). Drill the 2 mm and 2.5 mm holes; the bit is too big to cut around them.
- Inside corners come out slightly round, because the bit is round. The parts still fit.
- Keep the plate on the bed with **tabs**, so it doesn't fly off at the end. Cut the inside shapes first and the outline last.
- Plunge slowly and move fast enough that the plastic chips instead of melting. Blow or vacuum the chips away.

**4. No machine?** Glue the paper print onto the acrylic, or onto 3–4 mm plywood. Drill the round holes, cut the outline with a fret saw, and file the edges smooth.

> **Safety:** wear safety glasses. Never leave a laser running alone: acrylic can catch fire.

**Change the plate.** Edit the numbers at the top of `tools/make_plate.py`, then run `python tools/make_plate.py` in this folder.
It checks the plate before it writes the files: holes too close, motor fit, wheel clearance.
If something is wrong, it stops and says what. It needs `pip install ezdxf shapely matplotlib`.

## Author

Marrwan Gamal Danewar, New Mansoura University. Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.

All the code, the simulation and this guide are on GitHub: [github.com/marrwan2005-coder/obstacle-avoiding-car](https://github.com/marrwan2005-coder/obstacle-avoiding-car). Scan the code to open it.

![GitHub QR code](photos/github_qr.png)

© 2026 Marrwan Gamal Danewar. All rights reserved.
