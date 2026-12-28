# Retro Pocket

**A pocket game console built around a $12 Linux board: own circuit board, own emulator with sound, own printed case.**

![License: MIT](https://img.shields.io/badge/license-MIT-blue) ![KiCad 10](https://img.shields.io/badge/KiCad-10-314CB0) ![Board: 2 layers, 66 x 100 mm](https://img.shields.io/badge/PCB-2%20layers%2C%2066%20x%20100%20mm-6b2c5b) ![DRC: 0 errors](https://img.shields.io/badge/DRC-0%20errors-brightgreen) ![ERC: 0 errors](https://img.shields.io/badge/ERC-0%20errors-brightgreen)

| Printed case (photo) | Board, front (render) | Board, back (render) |
| :---: | :---: | :---: |
| ![Printed case held in a hand, white and grey with red A and B buttons](docs/images/printed-front.jpg) | ![Front of the board](docs/images/pcb-front.png) | ![Back of the board](docs/images/pcb-back.png) |

Retro Pocket plays Game Boy games on a [Luckfox Pico](https://wiki.luckfox.com/Luckfox-Pico-Plus-Mini/) (Rockchip RV1103) and a 1.54" screen. One board carries the buttons, battery charger, 5 V supply and loudspeaker amplifier. A second board, with the RV1103 chip soldered on instead of the module, is designed too. The design files, factory files, program and print files are all in this repository.

Made for the [Retro Board Jam](https://fabplane.com/retro-board-jam) (19 to 31 December 2026), with AI as the design partner.

**Download:** ready-packed board, case and program files are on the [releases page](https://github.com/Trion/retro-pocket/releases).

**Contents:** [Status](#status) · [Specifications](#specifications) · [Games running](#games-running) · [How it works](#how-it-works) · [Circuit board](#circuit-board) · [Chip board](#chip-board) · [Case](#case) · [Build one](#build-one) · [How AI was used](#how-ai-was-used) · [License](#license)

## Status

| Part | State | How it was checked |
| --- | --- | --- |
| Emulator, screen, buttons | **Works on real hardware** (breadboard) | About 59.5 pictures per second with the whole screen moving |
| Sound signal | **Works on real hardware** | Right notes measured on the output pins, no breaks, also after a restart |
| Circuit board, revision D | Ready to order, **not built yet** | [DRC](hardware/reports/drc.rpt): 0 errors, 4 silkscreen warnings, 0 open connections. [ERC](hardware/reports/erc.rpt): 0 errors |
| Chip board (RV1103 without the module) | Designed, **not built yet**. Build revision D first | [DRC](hardware_chip/reports/drc.rpt): 0 errors, 6 small warnings, 0 open connections. [ERC](hardware_chip/reports/erc.rpt): 0 errors |
| Amplifier and speaker | **Not tested yet** | Circuit only |
| Printed case | **Printed**, shells and buttons go together | [Photos and video](#case). Not yet tried with the board, screen or battery inside. [Fit check](case/check.txt) on the computer: 0 problems |
| Soft TPU cover | **Printed** | [Cover](cover_tpu/README.md) |
| Back shell for the chip board | Ready to print, **not printed yet** | [Fit check](case_chip/check.txt) on the computer: 0 problems |

## Specifications

For revision D with the Luckfox Pico.

| | |
| --- | --- |
| Computer | Luckfox Pico, RV1103, one Arm Cortex-A7 core, 64 MB memory, Linux 5.10 from a microSD card |
| Screen | 1.54", 240 x 240, ST7789, SPI at 50 MHz. Game picture 240 x 216 |
| Controls | Cross, A, B, SELECT, START, plus MENU, VOL+ and VOL- |
| Sound | The chip's own digital output, a filter, PAM8302A amplifier, 8 ohm speaker |
| Battery | One 3.7 V LiPo cell **with its own protection circuit**, PH 2.0 plug |
| Charging | USB-C, TP4056, about 500 mA. Red light = charging, green = full |
| Supply | MT3608 booster, 5.1 V by design. Uses USB when plugged in, otherwise the battery |
| Board | 66 x 100 mm, 2 layers, smallest hole 0.3 mm, thinnest track 0.187 mm |
| Parts | 25 kinds, all with LCSC part numbers. All were in stock on 26 December 2026 |
| Case | 71 x 105 x 19 mm, 4 prints without supports, 45 g of PLA |

Battery life has not been measured.

## Games running

![Max Pirate Extra Boom title screen, Waternet menu and Waternet level](docs/images/screens.png)

*Pictures taken from the emulator while it ran on the Luckfox Pico: Max Pirate: Extra Boom! and Waternet. Both games are open source ([MIT](firmware/games/maxpirateeb_LICENSE.txt), [MIT](firmware/games/waternet_LICENSE.txt)) and included.*

| The two modules | Breadboard prototype |
| :---: | :---: |
| ![1.54 inch ST7789 screen module and Luckfox Pico](docs/images/photo-parts.jpg) | ![Luckfox Pico and screen wired on a breadboard](docs/images/photo-breadboard.jpg) |

*The breadboard photo shows the first wiring, before the screen worked. A wire was in the wrong place.*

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

- **Sound without a sound chip.** The Luckfox Pico has no I2S pins, so common digital amplifiers do not work with it. Retro Pocket uses the RV1103's `AUD_DSM` output on header pins 9 and 10, then a simple filter and an analog-input amplifier.
- **Full speed over SPI.** The emulator skips the Linux screen driver. It sends 12-bit colour from its own thread, and only the picture rows that changed.
- **Real on/off.** The slide switch cuts the supply through a transistor. USB takes over from the battery by itself when plugged in.

The emulator core is [Peanut-GB](https://github.com/deltabeard/Peanut-GB). The screen output, sound unit, sound output, button handling and saving were written for this project: see [firmware](firmware/README.md).

## Circuit board

![Board seen at an angle](docs/images/pcb-angle.png)

The front has what the player touches and sees. All other electronics and the battery are on the back. Each chip has its small parts right at the pins they serve, and the USB plug, charger, booster and battery plug sit in one line.

<table><tr>
<td width="30%"><img src="docs/images/pcb-power-closeup.png" alt="Close view of the charger and booster"></td>
<td><img src="docs/images/schematic.png" alt="Schematic"></td>
</tr></table>

| File | Use |
| --- | --- |
| [hardware/kicad](hardware/kicad) | KiCad 10 project |
| [gerbers.zip](hardware/factory/gerbers.zip) | Board production |
| [BOM.csv](hardware/factory/BOM.csv), [CPL.csv](hardware/factory/CPL.csv) | Parts list and positions for machine assembly |
| [schematic.pdf](hardware/schematic.pdf), [assembly.pdf](hardware/assembly.pdf) | Schematic, and large drawings for hand soldering |
| [retro_pocket.step](hardware/factory/retro_pocket.step) | 3D model |

It took four revisions to get here. [The design log](docs/design-log.md) shows each one and what was wrong with it. Board details: [hardware](hardware/README.md).

## Chip board

The next step: the same console with the RV1103 processor directly on a 4-layer board. One USB-C for charging, programming and files, 10 holes with extra pins for other projects, pads for a wired network, a memory card socket at the top edge, and no 5 V booster. The front stays the same.

| Front (render) | Back (render) | New back shell (render) |
| :---: | :---: | :---: |
| ![Chip board, front](docs/images/chip/board-front.jpg) | ![Chip board, back](docs/images/chip/board-back.jpg) | ![Back shell with card slot](docs/images/chip/case-back.jpg) |

**Not built or tested.** It needs machine assembly and a careful first power test. Files, checks and open questions: [hardware_chip](hardware_chip/README.md). Back shell: [case_chip](case_chip/README.md).

## Case

The first print, still empty: no board or screen inside yet.

![Printed case turned in a hand](docs/images/printed-case.gif)

*[Sharper video, MP4](docs/images/printed-case.mp4)*

| Front shell with buttons | Back | Side |
| :---: | :---: | :---: |
| ![Printed front shell with all buttons in place](docs/images/printed-front-shell.jpg) | ![Printed back shell with vents and four screw holes](docs/images/printed-back.jpg) | ![Printed case from the side](docs/images/printed-side.jpg) |

The engraved button names came out faint on this print. The photos show a white front shell; the renders below show cream.

| Front (render) | Back (render) | Inside the back shell (render) |
| :---: | :---: | :---: |
| ![Front of the case](docs/images/case-front.png) | ![Back view](docs/images/case-back.png) | ![Inside the back shell](docs/images/case-inside.png) |

![All parts pulled apart](docs/images/case-exploded.png)

| Print | Colour | Time | PLA |
| --- | --- | --- | --- |
| [Front shell](case/print/1_front_shell.gcode.3mf) | Cream | 43 min | 17 g |
| [Back shell](case/print/2_back_shell.gcode.3mf) | Dark grey | 45 min | 24 g |
| [A and B buttons](case/print/3_red_buttons.gcode.3mf) | Red | 11 min | 1 g |
| [Other buttons](case/print/4_dark_buttons.gcode.3mf) | Dark grey | 17 min | 3 g |

These files are for a Bambu Lab A1 with a 0.4 mm nozzle. For other printers use the [STL files](case/print/parts). Details: [case](case/README.md).

A soft [TPU cover](cover_tpu/README.md) goes over the closed case:

<img src="docs/images/chip/cover-angle.jpg" width="300" alt="Case in a blue TPU cover (render)">

## Build one

These steps are for revision D.

1. **Try it on a breadboard first:** [wiring and software setup](docs/wiring.md). You need the Luckfox Pico, the screen, eight buttons and a microSD card.
2. **Order the board:** upload `gerbers.zip`, 2 layers, 1.6 mm. For machine assembly add `BOM.csv` and `CPL.csv`. Read [before you order](hardware/README.md#before-you-order).
3. **Print the front shell** and lay the screen and bare board in it. Print the rest when they fit.
4. **Test the power without the Luckfox:** check the battery's + and - against the marks, then look for 5.0 to 5.2 V on pin 39. See [first power-on](hardware/README.md#first-power-on).
5. **Solder the modules and close the case:** [assembly steps](case/README.md#assembly).

> [!WARNING]
> Use only a LiPo cell with its own protection circuit. This board has none. Battery plugs are not all wired the same way, and a reversed battery destroys the board. Do not leave the first charge alone.

You also need four M2.5 x 12 screws for plastic, a flat 8 ohm speaker (at most 20 x 30 x 5 mm) and a battery of at most 30 x 35 x 6 mm.

## Repository layout

```text
docs/            wiring and setup, design log, pictures
firmware/        emulator source and program, start script, test tools, two free games
hardware/        revision D: KiCad project, factory files, check reports, scripts
case/            case for revision D: print files, STL files, scripts
cover_tpu/       soft cover for that case
hardware_chip/   chip board: KiCad project, factory files, check reports
case_chip/       back shell and soft cover for the chip board
```

## How AI was used

The design was made in conversation with Claude (Anthropic) in Claude Code.

| The maker | The AI |
| --- | --- |
| Chose the idea, the modules, the size and the look | Read datasheets and proposed the circuit |
| Turned down the first part layouts and set the direction for the last one with photos of real boards | Wrote the scripts that draw the schematic and place the parts |
| Built the breadboard, found the wiring fault, printed the case, judged the picture on the real screen | Wrote the screen, sound and button code, and measured it on the connected board |
| Decided on batteries with built-in protection and on the 19 mm case | Designed the case and wrote its collision checks |

Tracks were routed with [Freerouting](https://github.com/freerouting/freerouting), and KiCad's own checks were run on the result. [The design log](docs/design-log.md) lists problems that were found and how they were solved.

## License

[MIT](LICENSE) for everything made for this project: hardware, firmware and case. Parts by other people keep their own licenses, listed in [THIRD_PARTY.md](THIRD_PARTY.md).

Game Boy is a trademark of Nintendo. This project is not connected with Nintendo, Luckfox or Rockchip. No commercial games are included.
