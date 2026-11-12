# Kinisi Motor Controller

Implemented revision (fabrication hold): [v0.3.1 — USB-C, surface-mount bulk capacitors, and USB voltage sensing](README_V0.3.1.md).

Current Gerbers, drill files, SMD BOM and position file: [manufacturing/](manufacturing/README.md).
Regenerate them after saving in KiCad with `python manufacturing/generate.py`.

Kinisi motor controller is based on STM32F405 microcontroller controller. The controller can control up to 4 brushed DC motors with encoders. It offers platform obstruction which is means user doesn’t need to control each individual motor form main computer, but rather it can control up to four motors as a whole by sending high level commands like set target speed or distance for a platform.

![Board 3d view](/view3d.png)

Features:
* Controls 4 motors
* Receives readings from 4 encoders
* Supports encoders with wide range of supply voltage (3.3V, 5V, custom) 

Interfaces:
* USB Serial device
* I2C
* CAN
* 4x GPIO
