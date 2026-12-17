# Obstacle-Avoiding Car

*By Marrwan Gamal Danewar · New Mansoura University, 2026*
*Supervised by Dr. Mohamed Eleraky and Eng. Yousef Gabr.*

<p align="center">
  <img src="Obstacle%20Avoiding%20Car%20Guide/photos/my_car.jpg" alt="The real car: a red plate with the ultrasonic sensor on a servo at the front" height="300">
  <img src="Lesson/img/sim_car.jpg" alt="The same red 3-wheel car in the Webots simulation" height="300">
</p>

An Arduino Uno car that sees with sound. An HC-SR04 ultrasonic sensor sits on an SG90 servo, so it can look right and left. An L298N drives the two front motors, and a ball caster holds the back. It runs on 3 × 18650 cells (11.1 V). Every step was tested first in a Webots simulation.

| Folder | What is in it |
|---|---|
| [Obstacle Avoiding Car Guide](Obstacle%20Avoiding%20Car%20Guide/) | Step-by-step build guide (GUIDE.md / GUIDE.pdf), the 4 Arduino sketches, the Fritzing wiring file |
| [ROS](ROS/) | The Webots simulation: world, controllers, and the test videos |
| [Presentation](Presentation/) | The animated lesson slides (PowerPoint and PDF) |
| [Lesson](Lesson/) | The same lesson as one web page (open `index.html`) |
| [Report](Report/) | The project report (PDF) |

## Start here

1. Read the guide: [GUIDE.pdf](Obstacle%20Avoiding%20Car%20Guide/GUIDE.pdf).
2. Wire the car from the Fritzing file, then upload the sketches in order: step 1 (motors), step 2 (sensor), step 4 (the upgraded car).
3. To run the simulation, open `ROS/worlds/obstacle_car.wbt` in Webots.

## Credits

The pins and the base car code follow the [Mahade DIY video](https://youtu.be/i__QrLiV8xE). The changes, upgrades, simulation, guide, slides and report are by Marrwan Gamal Danewar.

© 2026 Marrwan Gamal Danewar. All rights reserved. This project is public to read, not open source: see [LICENSE](LICENSE). Copying or changing it needs written permission.
