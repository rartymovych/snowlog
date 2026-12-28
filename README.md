# SNOWLOG

**A pocket-sized snowboard data logger on a custom PCB.** It records motion, GPS position and speed, and battery voltage to a microSD card about 100 times a second, so a run can be replayed and analyzed afterwards.

![Status](https://img.shields.io/badge/V1.0-working-brightgreen) ![Board](https://img.shields.io/badge/PCB-KiCad-blue) ![MCU](https://img.shields.io/badge/MCU-Raspberry%20Pi%20Pico%202-c51a4a) ![Firmware](https://img.shields.io/badge/firmware-MicroPython-yellow)

![SNOWLOG with the lid off, showing the circuit board inside its orange case](docs/logger-open.jpg)

| In hand | Closed |
|---|---|
| ![The open logger resting in a hand](docs/logger-in-hand.jpg) | ![The closed orange case, with the GPS antenna showing through its window](docs/logger-closed.jpg) |

## How it fits together

```mermaid
flowchart LR
    USB[Micro-USB] --> CHG[MCP73831 charger]
    CHG <--> BAT[LiPo battery]
    BAT --> SW[Power switch and Schottky diode]
    SW --> PICO[Raspberry Pi Pico 2]
    IMU[LSM6DSO32 motion sensor] -- SPI1 --> PICO
    GPS[GPS module] -- UART0 --> PICO
    PICO -- SPI0 --> SD[microSD card]
```

| Part | What it does |
|---|---|
| Custom 75 x 70 mm two-layer PCB | Holds everything flat enough for a jacket pocket |
| Raspberry Pi Pico 2 (RP2350) | Reads the sensors and writes the log |
| LSM6DSO32 | 3-axis accelerometer and 3-axis gyroscope, sampled at 104 Hz |
| Adafruit Ultimate GPS | Position, speed, altitude and time |
| MCP73831 circuit | Charges the battery, built from individual parts on the board |
| 3D-printed PETG case | Protects the board and battery |

![The assembled board from above, with every part labeled](docs/logger-inside.jpg)

### The board

![Two bare boards, front and back. The back has snowboarder artwork and a QR code](docs/bare-boards.jpg)

*Front and back before any parts were soldered on. The QR code opens this page.*

### Schematic

![Schematic](docs/schematic.png)

[Open as a PDF](hardware/schematic.pdf)

### Case

![3D view of the case and lid](docs/case.png)

A two-part case with openings for the SD card, both USB ports, the power switch and the GPS antenna. It measures 84 x 76 x 27.5 mm closed and is held together with four M2.5 screws.

## The bug that made it better

V1 looked fine on two car drives, but the data showed it was missing samples. Every write to the SD card froze the loop. The fix was to let the motion sensor store samples in its own memory (a FIFO buffer) while the card was busy.

| | Before | After |
|---|---|---|
| Samples logged per second | 74 to 84 | about 101 |
| Gaps between samples | 130 to 290 ms, about once a second | none over 30 ms |

A hard landing lasts roughly 50 to 100 ms, so the first version could have missed one completely.

## Testing so far

- **Cold test:** 75 minutes, 45 of them in a freezer. 456,762 rows, longest gap 26 ms, no damaged rows.
- **Drop and throw test:** battery only, case closed. 13,444 rows, longest gap 25 ms.
- **Car drives:** first GPS fix in under 40 seconds, 5 to 8 satellites.
- **On snow:** planned for Mont Tremblant, Quebec, in late December 2026.

## What it logs

One CSV row per motion sample. GPS values repeat until the next fix.

```
t_ms, ax, ay, az, gx, gy, gz, utc, lat, lon, speed, alt, sats, fix, course, hdop, vsys
```

After the first GPS fix, the file is renamed with the UTC date and time.

## What's in this repo

```
hardware/          KiCad project and schematic PDF
hardware/gerbers/  files for having the board made
firmware/          main.py, the logger code
case/              case and lid, ready to 3D print
docs/              pictures used on this page
```

## Running it

1. Install MicroPython on the Raspberry Pi Pico 2.
2. Copy `firmware/main.py` to the Pico, and MicroPython's `sdcard` library to its `/lib` folder.
3. Put in a FAT32 microSD card (32 GB or smaller) and switch it on. The Pico's light blinks once a second while it's logging.

## How it was built

I built this with AI assistance (Claude) throughout, as a tutor and design reviewer.

- **What I did:** drew the schematic, laid out and hand-routed the PCB in KiCad, soldered and assembled the board, tested each part with a multimeter, and typed, tested and debugged the firmware on the hardware.
- **Where AI helped:** explaining parts and datasheets, reviewing the design, some design choices (such as the charger setup and the Schottky diode), and guiding the firmware, including its structure and many lines of code.

## Next

- [ ] First on-snow logs
- [ ] A viewer that turns a log into top speed, vertical drop, airtime and a trail map
- [ ] V2, designed to mount on the board. My biggest V1 lesson: measure the real parts before designing the case around them.
