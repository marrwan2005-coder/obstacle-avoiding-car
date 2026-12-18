# Your Obstacle-Avoiding Car, in Webots

*By Marrwan Gamal Danewar · New Mansoura University · Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr*

This is **your car** in the Webots simulator, running the same code as the real car:

- 1 red acrylic plate, about 19 × 15 cm, with a wide curved front, like your car
- 2 yellow TT gear motors with 65 mm wheels at the front, and 1 ball caster at the back (3 wheels, like your car)
- L298N motor driver, Arduino Uno R3, mini breadboard
- HC-SR04 ultrasonic sensor on an SG90 servo, at the front, 7.5 cm above the floor
- 3 × 18650 batteries (11.1 V) at the back, with an on/off switch

The simulator runs **your exact code** (`step3_obstacle_car.ino` from the guide), with the same pins and numbers.

> The folder is called `ROS` only because you named it that. The project does not use ROS (Robot Operating System).

## What's in this folder

```
ROS/
  worlds/obstacle_car.wbt                       the 3D world: arena, obstacles, your car
  controllers/step1_motor_test/step1_motor_test.py    guide Step 1 (motor test), line by line in Python
  controllers/step2_sensor_test/step2_sensor_test.py  guide Step 2 (sensor + servo test), line by line in Python
  controllers/base_code/base_code.py            YOUR base code (guide Step 9), line by line in Python
  controllers/upgraded_code/upgraded_code.py    your code + 2 upgrades (marked "NEW")
  controllers/referee/referee.py                invisible helper: counts crashes, shows the scoreboard
  libraries/arduino.py                          a "fake Arduino": lets Python use digitalWrite, delay, Servo...
  arduino/upgraded_code/upgraded_code.ino       the upgraded code for your real Arduino
  video/your_code.mp4                           90 s of your code
  video/upgraded_code.mp4                       90 s of the upgraded code, same start
  video/side_by_side.mp4                        both at once
  video/step1_motor_test.mp4                    15 s of the motor test: forward, back, spin right, spin left
  video/step2_sensor_test.mp4                   10 s of the sensor test, car parked 20 cm from the blue box
  video/gif/                                    short moving pictures (GIF) of 4 of these videos, for the GitHub page
  old_2wd_version/                              my first attempt (a 2WD car with other pins). Don't upload it.
```

---

## Part 1: Run the simulation

1. Open **Webots**.
2. **File → Open World...** and pick `ROS/worlds/obstacle_car.wbt`.
3. Press **▶ (Run)**. The car waits 1 second (your `delay(1000)` in `setup()`), then drives.
4. Read the scoreboard at the top left: time, crashes, and how long the car has been **stuck against something**.
5. Read the **Console** at the bottom:
   - `obstacle! right=27cm left=39cm -> turn left` means it saw something, looked right and left, and picked the side with more space.
   - `[referee] CRASH #3 at 47.7s (front)` means the car touched something, and which part of the car touched.
   - `stuck! (nothing changes ahead)` (upgraded code only) means it noticed it wasn't moving.
6. Buttons: **⏸ pause**, **⏮ reset**, **⏩ fast**. Drag the mouse to move the camera, scroll to zoom.

### Switch to the upgraded code

1. Press **⏮ reset** first, so the time goes back to 0.
2. In the scene tree on the left, open **DEF CAR Robot** and click **controller "base_code"**.
3. Click **Select...** and choose **upgraded_code**.
4. Save the world (**Ctrl+S**). Saving at time 0 keeps the car's start position.
   If Webots warns "The simulation has run!", press **Cancel**, reset, and save again.

### Run the guide's test sketches (Step 1 and Step 2)

Do the same 4 steps, but pick **step1_motor_test** or **step2_sensor_test**.

- **Step 1** drives on the floor here (on the real car the wheels are in the air). It goes forward 1 m, back 1 m, then spins right and left. The Console prints each move.
  From the normal start it bumps into the small green cylinder after about 70 cm. That's fine: this test only checks that the wheels turn the right way. For a clean run, hold **Shift** and drag the car to open floor first (**⏮ reset** puts it back).
- **Step 2** keeps the motors off. The sensor looks right, then left, then straight, and prints the distance 4 times a second. At the normal start it looks across the arena, so it prints about 252 cm: the far wall. (200 would mean no echo at all.) Hold **Shift** and drag the car near a box to see the number change. That is your "hand in front of the sensor".

### How the simulation runs Arduino code

Webots runs Python, not Arduino C++. So `libraries/arduino.py` pretends to be an Arduino:

- `analogWrite(ENA, 140)` + `digitalWrite(IN1, HIGH)` spins the simulated **right** wheel forward, as on the real L298N.
- `myServo.write(10)` turns the simulated servo to the right.
- `pulseIn()` returns the echo time from the simulated HC-SR04. It returns 0 if there's no echo, so your `getDistance()` returns 200, as on the real car.

The motor speed is 0.5 m/s at speed 140. Turns are different on 3 wheels.
A 4-wheel car scrubs its wheels sideways when it turns. That brakes the turn.
Your car pivots on its 2 front wheels while the caster slides, so the same `delay(400)` turns much further:

| | a 4-wheel car | simulation (your 3 wheels) |
|---|---|---|
| `turnRight()` 400 ms at speed 140 | about 90° | about 160° |
| `turnRight()` 250 ms at speed 140 | – | about 95° |
| 900 ms turn | "almost 180°" | about 355° |
| `backward()` 350 ms | (not measured) | 18 cm |
| driving speed at 140 | (not measured) | 0.5 m/s |

So on your real car, a turn of about 90° probably needs a shorter delay. Try `delay(250)` first, but only with the upgraded code (see "Calibrate" below). With your base code, keep 400 ms: in the simulator, 90° turns left it stuck 83% of the time instead of 26%.

### What the simulation found

I ran each version from 6 different starting spots, 4 minutes each, in the same arena:

| | crashes | distance driven | time stuck against something |
|---|---|---|---|
| **your code** | 200 | 426 m | **371 s of 1440 s (26%)** |
| **upgraded code** | 34 | 374 m | 7 s (under 1%) |

Your code works in open space. In a room with boxes and corners, it gets stuck for 3 reasons:

1. **Corners trap it (in the simulation).** The Webots sonar loses sound that hits a wall at a steep angle. Driving diagonally into a corner, both walls are at a steep angle, so no echo comes back and `getDistance()` returns 200 ("all clear"). The car pushes into the corner forever. A real HC-SR04 usually *does* hear an inside corner, because the two walls bounce the sound straight back. The real car still gets caught near corners, because of reason 3.
2. **Slanted walls are invisible.** This is true for the real sensor too: a smooth wall at a steep angle bounces the sound away, like light off a mirror. (The slanted plank in the arena.)
3. **The sound beam is narrow.** It's about 30° wide. Up close it covers only the middle of the bumper. A box in front of the car's front corner is never "in front" of the sensor, so the corner of the car hits it. The referee shows this as `(front)` crashes.

On 3 wheels, about 1 crash in 3 is `(back)`. The car spins around its front wheels, so the battery end swings wide. It also backs up without looking.

### The 2 upgrades

Open `controllers/upgraded_code/upgraded_code.py`. Everything is your code, except the lines marked `NEW`:

1. **Look around while driving.** Instead of only looking straight ahead, the servo cycles through ahead → 35° left → ahead → 35° right. That fills the gaps the narrow beam leaves. (On an earlier 4-wheel model I tested 25°, 30°, 35° and 45°; 35° crashed least. It also works well on 3 wheels.)
2. **Stuck check.** If the distance straight ahead doesn't change for 1.5 s, the car is probably not moving, even with the motors on. It treats that as an obstacle: back up, look, turn.
   Limit: with no echo at all (more than ~4 m of open space) the reading is always 200, so it also "doesn't change". Then the car turns away from open space every couple of seconds. Without wheel sensors it can't tell the two apart.

The crashes don't go to zero. One sonar can't see everything. But the car stops getting trapped.

### Exercise (your turn)

In `upgraded_code.py`, find the `YOUR TURN` comment under `# DECIDE DIRECTION`.
Right now, if **both** sides are blocked (a dead end), the car still turns only 90° and faces another wall.
Add an `if`: when `rightDist` and `leftDist` are **both** below 25, turn around instead.

- Hint: once a turn is tuned to about 90° (try 250 ms), calling `turnRight()` twice turns the car around.
- Press **⏮ reset** in Webots to test it. Watch for your new message in the Console.
- When it works, copy the same `if` into `arduino/upgraded_code/upgraded_code.ino` (same `YOUR TURN` comment). In C++ the condition goes in `( )`, the body in `{ }`, `and` becomes `&&`, `elif` becomes `else if`, `print` becomes `Serial.println`, and each line ends with `;`.

### Record your own video

In PowerShell, from the `ROS` folder (records 90 simulated seconds to `video\my_run.mp4`):

```powershell
$env:RC_TEST_SECONDS="90"; $env:RC_VIDEO="$PWD\video\my_run.mp4"; & "$env:LOCALAPPDATA\Programs\Webots\msys64\ucrt64\bin\webots.exe" --batch --mode=fast --minimize --stdout worlds\obstacle_car.wbt; Remove-Item Env:RC_VIDEO, Env:RC_TEST_SECONDS
```

---

## Part 2: The real car

### Wiring

| From | To |
|---|---|
| HC-SR04 TRIG | Arduino D3 |
| HC-SR04 ECHO | Arduino D2 |
| HC-SR04 VCC / GND | breadboard 5V row / GND row |
| Servo signal (orange) | Arduino D5 |
| Servo red / brown | breadboard 5V row / GND row |
| L298N ENA | Arduino D11 (**pull off the jumper cap first**) |
| L298N IN1, IN2 | Arduino D10, D9 (right motors) |
| L298N IN3, IN4 | Arduino D8, D7 (left motors) |
| L298N ENB | Arduino D6 (**pull off the jumper cap first**) |
| L298N OUT1 / OUT2 | right motors: red / black |
| L298N OUT3 / OUT4 | left motors: black / red |
| Battery + | switch → L298N 12V |
| Battery − | L298N GND → Arduino GND → breadboard GND row |
| L298N 5V | breadboard 5V row, and Arduino VIN (see warning 2) |

### 3 things to watch

1. **ENA/ENB jumper caps.** Pull them off. If they stay on, the motors always run at full speed and `speedLeft`/`speedRight` do nothing.
2. **VIN wire.** Do not feed the Arduino **VIN** pin from the L298N **5V** output. VIN expects 7–12 V, because it goes through the Uno's own regulator. With 5 V in, the Uno runs at about 4 V. It usually works, but it can reset randomly when the servo moves. **Fix (one wire):** connect VIN to the L298N **12V** screw (battery +, after the switch). Leave the breadboard 5V wire where it is.
3. **Left motors backwards?** OUT3/OUT4 are easy to mix up. Test with the wheels in the air: if the left wheel spins backward on `forward()`, swap the two left-motor wires.

### Upload

1. Open `arduino/upgraded_code/upgraded_code.ino` in the Arduino IDE (or `step3_obstacle_car.ino`, the base code).
2. **Tools → Board → Arduino Uno**, **Tools → Port →** your COM port.
3. Click **Upload** (→).
4. The upgraded code prints its decisions. With USB connected and the wheels in the air, open **Tools → Serial Monitor** at 9600 baud.

### Calibrate (wheels in the air first, then on the floor)

1. **Motor test.** Upload the guide's `step1_motor_test.ino`: forward 2 s, backward 2 s, right 1.5 s, left 1.5 s. Run it first. Both wheels must match each step.
2. **Drives straight?** If it curves, lower the speed of the faster side: `speedLeft` or `speedRight` (that's why the code has two).
3. **Turn size.** A turn should be about 90°. Too much: lower `delay(400)` in `turnRight()`/`turnLeft()`. Too little: raise it. On 3 wheels, 400 ms is probably too much: the simulation turns about 160°. Try 250 first, with the upgraded code only. The base code needs the big turn to get away from walls. Floor type matters: tiles slip more than carpet.
4. **Looking the right way?** `lookRight()` uses `write(10)`. If the sensor looks left instead, swap 10 and 170.

If the Arduino resets when the servo moves, do the VIN fix above first. If it still resets, put an electrolytic capacitor (470 µF, rated 16 V or more) across the breadboard 5V and GND rows. The leg next to the stripe (−) goes to GND, the long leg (+) to 5V. Backwards, it can burst. It smooths the servo and sensor supply.

## Author

Marrwan Gamal Danewar, New Mansoura University. Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.

© 2026 Marrwan Gamal Danewar. All rights reserved.
