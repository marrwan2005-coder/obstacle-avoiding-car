# Obstacle-Avoiding Car

*By Marrwan Gamal Danewar · New Mansoura University, 2026*
*Supervised by Dr. Mohamed Eleraky.*

<p align="center">
  <img src="Obstacle%20Avoiding%20Car%20Guide/photos/my_car.jpg" alt="The real car: a red plate with the ultrasonic sensor on a servo at the front" height="300">
  <img src="Lesson/img/sim_car.jpg" alt="The same red 3-wheel car in the Webots simulation" height="300">
</p>

An Arduino Uno car that sees with sound. An HC-SR04 ultrasonic sensor sits on an SG90 servo, so it can look right and left. An L298N drives the two front motors, and a ball caster holds the back. It runs on 3 × 18650 cells (11.1 V). Every step was tested first in a Webots simulation.

| Folder | What is in it |
|---|---|
| [Obstacle Avoiding Car Guide](Obstacle%20Avoiding%20Car%20Guide/) | Step-by-step build guide (GUIDE.md / GUIDE.pdf, which opens with a cover; GUIDE_cover.pdf is the cover alone, to print), the 4 Arduino sketches, the Fritzing wiring file, and a laser/CNC cut file for the plate (`cutting/`) |
| [ROS](ROS/) | The Webots simulation: world, controllers, and the test videos |
| [Presentation](Presentation/) | The animated lesson slides (PowerPoint and PDF), and a video of them |
| [Lesson](Lesson/) | The same lesson as one web page (open `index.html`) |
| [Report](Report/) | The project report (PDF) |
| [Banner](Banner/) | Print banner, 80 × 120 cm: JPG at 72 dpi, and a print-ready PDF (5 mm bleed, sharp text and QR), with the GitHub QR code |

## Watch it

The slides are animated. Here the wiring slide draws itself, at 2× speed.
[Watch the whole lesson as a video](Presentation/Obstacle%20Avoiding%20Car%20-%20Lesson%20%28video%29.mp4) (MP4, 2 min 15 s, 3.4 MB).

<p align="center">
  <a href="Presentation/Obstacle%20Avoiding%20Car%20-%20Lesson%20%28video%29.mp4"><img src="Presentation/preview/animation.gif" alt="Lesson slides: the four motor moves, then the whole circuit schematic drawing itself wire by wire" width="640"></a>
</p>

The simulation in Webots. Click a picture to open its full video.

| Step 1: motor test (1.5× speed) | Step 2: sensor test |
|---|---|
| <a href="ROS/video/step1_motor_test.mp4"><img src="ROS/video/gif/step1_motor_test.gif" alt="Simulated car drives forward, back, then spins right and left"></a> | <a href="ROS/video/step2_sensor_test.mp4"><img src="ROS/video/gif/step2_sensor_test.gif" alt="Simulated car parked by a blue box, the sensor turning right, left and ahead"></a> |

**The upgraded car, 40 seconds at 3× speed:**

<p align="center">
  <a href="ROS/video/upgraded_code.mp4"><img src="ROS/video/gif/upgraded_code.gif" alt="Top view of the arena: the red car drives around boxes, posts and a plank without getting stuck" width="640"></a>
</p>

**The base code (left) and the upgraded code (right), same start, 3× speed:**

<p align="center">
  <a href="ROS/video/side_by_side.mp4"><img src="ROS/video/gif/side_by_side.gif" alt="Two arenas side by side with scoreboards: the base code and the upgraded code" width="800"></a>
</p>

## Start here

1. Read the guide: [GUIDE.pdf](Obstacle%20Avoiding%20Car%20Guide/GUIDE.pdf).
2. Wire the car from the Fritzing file, then upload the sketches in order: step 1 (motors), step 2 (sensor), step 4 (the upgraded car).
3. To run the simulation, open `ROS/worlds/obstacle_car.wbt` in Webots.

## Credits

The car, the code upgrades, the simulation, the guide, the slides and the report are by Marrwan Gamal Danewar.

© 2026 Marrwan Gamal Danewar. All rights reserved. This project is public to read, not open source: see [LICENSE](LICENSE). Copying or changing it needs written permission.
