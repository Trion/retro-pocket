# Retro Pocket

**A Game Boy handheld you can build: own circuit board, own emulator, own 3D-printed case.**

[![Release](https://img.shields.io/github/v/release/Trion/retro-pocket)](https://github.com/Trion/retro-pocket/releases) ![License: MIT](https://img.shields.io/badge/license-MIT-blue) ![KiCad 10](https://img.shields.io/badge/KiCad-10-314CB0)

| Printed case (photo) | Board, front (render) | Board, back (render) |
| :---: | :---: | :---: |
| ![Printed case held in a hand, white and grey with red A and B buttons](docs/images/printed-front.jpg) | ![Front of the board](docs/images/pcb-front.png) | ![Back of the board](docs/images/pcb-back.png) |

It runs on a [Luckfox Pico](https://wiki.luckfox.com/Luckfox-Pico-Plus-Mini/), a $12 Linux board, with a 1.54" screen. Made for the [Retro Board Jam](https://fabplane.com/retro-board-jam), December 2026.

**[Download](https://github.com/Trion/retro-pocket/releases)** · [Build one](#build-one) · [Wiring](docs/wiring.md) · [Circuit board](hardware/README.md) · [Case](case/README.md) · [Firmware](firmware/README.md) · [Design log](docs/design-log.md)

## Status

| Part | State |
| --- | --- |
| Emulator, screen, buttons, sound signal | ✅ Works on a breadboard, about 60 pictures per second |
| Case and soft cover | ✅ Printed. Not yet tried with the electronics inside |
| Circuit board, revision D | 🟡 Ready to order, not built yet. KiCad checks: 0 errors |
| Amplifier and speaker | 🟡 Not tested yet |
| Chip board and its back shell | 🟡 Designed, not built yet. KiCad checks: 0 errors |

![Max Pirate Extra Boom title screen, Waternet menu and Waternet level](docs/images/screens.png)

*Taken from the emulator running on the Luckfox Pico. Both games, Max Pirate: Extra Boom! and Waternet, are open source and included.*

## Specifications

| | |
| --- | --- |
| Computer | Luckfox Pico: RV1103, Arm Cortex-A7, 64 MB memory, Linux from a microSD card |
| Screen | 1.54", 240 x 240, ST7789 |
| Controls | Cross, A, B, SELECT, START, MENU, VOL+, VOL- |
| Sound | PAM8302A amplifier, 8 ohm speaker |
| Power | 3.7 V LiPo battery, USB-C charging at about 500 mA |
| Board | 66 x 100 mm, 2 layers, all parts from LCSC |
| Case | 71 x 105 x 19 mm, printed without supports |

Battery life has not been measured.

## How it works

```mermaid
flowchart LR
  USB[USB-C] --> CHG[TP4056 charger] --> BAT[LiPo battery]
  USB --> PATH[Power path and switch]
  BAT --> PATH --> BOOST[MT3608, 5.1 V]
  BOOST --> SOC[Luckfox Pico RV1103]
  BOOST --> AMP[PAM8302A amplifier]
  SD[microSD: Linux and games] --> SOC
  BTN[11 buttons] --> SOC
  SOC -->|SPI, 50 MHz| LCD[ST7789 screen]
  SOC -->|pins 9 and 10| FILT[RC filter] --> AMP --> SPK[Speaker]
```

- **Sound without a sound chip:** the processor's own digital output goes through a simple filter to the amplifier.
- **Full speed:** the emulator talks to the screen directly and sends only the rows that changed.
- **Emulator core:** [Peanut-GB](https://github.com/deltabeard/Peanut-GB). Screen, sound, buttons and saving were written for this project.

## Build one

1. **Try it on a breadboard:** follow [wiring and setup](docs/wiring.md).
2. **Order the board:** use the revision D files from the [release](https://github.com/Trion/retro-pocket/releases). Read [before you order](hardware/README.md#before-you-order).
3. **Print the case:** front shell first, to check that the screen and board fit. [Print files and shopping list](case/README.md).
4. **Test the power** before the Luckfox goes in: [first power-on](hardware/README.md#first-power-on).
5. **Solder the modules and close the case:** [assembly](case/README.md#assembly).

> [!WARNING]
> Use only a LiPo battery **with its own protection circuit**; this board has none. Check + and - before you plug it in: a reversed battery destroys the board. Do not leave the first charge alone.

## Chip board

The next version has the RV1103 processor directly on a 4-layer board. It adds one USB-C for charging and data, a memory card slot at the top, and extra pins and Ethernet pads for other projects. Build revision D first. [Details](hardware_chip/README.md)

| Front (render) | Back (render) | Back shell (render) |
| :---: | :---: | :---: |
| ![Chip board, front](docs/images/chip/board-front.jpg) | ![Chip board, back](docs/images/chip/board-back.jpg) | ![Back shell with card slot](docs/images/chip/case-back.jpg) |

## What is in this repository

| Folder | Contents |
| --- | --- |
| [docs](docs) | Wiring, setup, design log, pictures |
| [firmware](firmware) | Emulator, start script, test tools, two free games |
| [hardware](hardware) | Revision D: KiCad project and factory files |
| [case](case), [cover_tpu](cover_tpu) | Case and soft cover for revision D |
| [hardware_chip](hardware_chip) | Chip board: KiCad project and factory files |
| [case_chip](case_chip) | Back shell and soft cover for the chip board |

## Credits and license

Designed together with Claude, an AI by Anthropic: [who did what](docs/design-log.md#how-ai-was-used).

[MIT](LICENSE) for everything made for this project. Parts by other people keep their own licenses: [THIRD_PARTY.md](THIRD_PARTY.md).

Game Boy is a trademark of Nintendo. This project is not connected with Nintendo, Luckfox or Rockchip. No commercial games are included.
