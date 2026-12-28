# Chip board: the same console without the Luckfox module

The RV1103 processor sits directly on the board. Screen, buttons, USB, power switch and screws are at the same places as on [revision D](../hardware/README.md), and the chip uses the same signals.

> [!IMPORTANT]
> **This board has never been built or tested.** Build [revision D](../hardware/README.md) first; it uses a module that already works. A clean check only means that the drawing is consistent.

| Front | Back |
| :---: | :---: |
| ![Front of the chip board (render)](../docs/images/chip/board-front.jpg) | ![Back of the chip board (render)](../docs/images/chip/board-back.jpg) |

*Renders with the 3D models of the LCSC parts. The screen module is not shown.*

## Compared with revision D

| | Revision D | Chip board |
| --- | --- | --- |
| Processor | Luckfox Pico module, 21 x 51 mm | RV1103G1, 9 x 9 mm, 64 MB memory inside |
| Supplies | Battery, 5 V booster, module's own regulators | Battery straight to 0.9, 1.8 and 3.3 V |
| USB-C | Charging only; the module has a second one for data | One socket for charging and data |
| Memory card | In the module, case must be opened | Socket at the top edge |
| Layers | 2 | 4 |
| Extra pins | None | 10 holes, see [below](#extra-pins) |
| Wired network | None | 5 pads for an outside socket, see [below](#ethernet-pads) |
| Assembly | Possible by hand | By machine: pins are 0.35 mm apart, parts on both sides |

## Files

| File | Use |
| --- | --- |
| [kicad](kicad) | KiCad 10 project |
| [schematic.pdf](schematic.pdf) | 4 pages: overview, power, processor, outside parts |
| [gerbers.zip](factory/gerbers.zip), [BOM.csv](factory/BOM.csv), [CPL.csv](factory/CPL.csv) | Board production and machine assembly |
| [retro_chip_board.step](3d/retro_chip_board.step) | Whole board in 3D, for measuring in CAD. Without screen, battery and speaker |
| [models](models) | 3D models of the LCSC parts, used by the KiCad project |
| [order.md](order.md) | Settings, questions for the factory, direction of each chip |
| [drc.rpt](reports/drc.rpt), [erc.rpt](reports/erc.rpt) | KiCad's reports |

![Overview page of the schematic](../docs/images/chip/schematic-1.jpg)

![Processor page of the schematic](../docs/images/chip/schematic-3.jpg)

| Copper, back | Copper, front |
| :---: | :---: |
| ![Back copper](../docs/images/chip/copper-back.jpg) | ![Front copper](../docs/images/chip/copper-front.jpg) |

## USB

The USB-C socket is wired to the processor (D+ and D- through the protection part U1 and 2.2 ohm), so the same cable charges, programs and copies files.

- **Programming:** hold RECOVERY, plug in USB and switch on. The chip then waits for Rockchip's tool on the computer.
- **Files and programs:** with Linux running, `adb push` over the same cable, if the image has adb on as the Luckfox image does. Or take out the memory card and copy on a computer.
- Not tried on this board, because it has not been built.

## Extra pins

A free header, **J6**, sits on the back below the test pads: 2 x 5 holes, 2.54 mm apart. It comes empty; solder wires or pins yourself. Names as printed on the board, seen from the back, left to right:

| Top row | Chip | Level | Can also be |
| --- | --- | --- | --- |
| UP | GPIO1_C5, pin 60 | 3.3 V | UART4 TX, PWM9. Shared with the volume-up button |
| DN | GPIO1_C4, pin 61 | 3.3 V | UART4 RX, PWM8. Shared with the volume-down button |
| 3V | 3.3 V supply | | For small sensors |
| G | Ground | | |
| VSW | Battery or USB, after the power switch | 3.4 to 5 V | |

| Bottom row | Chip | Level | Can also be |
| --- | --- | --- | --- |
| C5 | GPIO3_C5, pin 2 | **1.8 V only** | |
| C6 | GPIO3_C6, pin 3 | **1.8 V only** | PWM7 |
| C7 | GPIO3_C7, pin 4 | **1.8 V only** | I2C4 SCL, UART5 TX |
| D0 | GPIO3_D0, pin 5 | **1.8 V only** | I2C4 SDA, UART5 RX |
| 1V8 | 1.8 V supply | | Under 100 mA, thin track |

- **Never put 3.3 V on C5, C6, C7 or D0**: it can destroy the chip. 3.3 V modules need a level shifter there. The chip has no free 3.3 V pin left, so UP and DN are shared with buttons. When they are used for something else, do not press those buttons: they connect the pin to ground.
- I2C needs its own pull-up resistors to 1V8.
- SPI at 3.3 V: the screen holes (J4) carry SPI0. TX, RX and G beside J6 are the serial console, 115200 baud, 3.3 V.
- Pins fitted here do not fit in the case: the battery and speaker lie next to them. For the case use thin wires with tape over the solder joints.
- Each other use must be switched on in the Linux device tree. Not tried.

## Ethernet pads

Five bare solder pads, **J7**, on the back between the screen holes and the chip, 2.54 mm apart, print "LAN". They are the chip's own 10/100 Mbit network port, for later use. Top to bottom:

| Pad | Chip | Goes to the network socket (RJ45 pin) |
| --- | --- | --- |
| RX- | pin 67 | RD-, pin 6 |
| RX+ | pin 68 | RD+, pin 3 |
| G | Ground | Ground |
| TX- | pin 69 | TD-, pin 2 |
| TX+ | pin 70 | TD+, pin 1 |

- **Never join a network cable directly to these pads.** A transformer must sit between: use an RJ45 socket with the transformer inside (10/100, "MagJack") on a small board of its own.
- The transformer's two centre taps each go through their own 10 nF capacitor to ground, not to 3.3 V, as on the Luckfox Pico Plus. Ready-made boards with a network chip (W5500, ENC28J60, LAN8720) do not fit these pads.
- Keep the wires short (about 5 cm or less) and twist RX- with RX+ and TX- with TX+.
- The port must be switched on in the Linux device tree. The Luckfox Pico Plus uses the same port and is the example to follow.
- The case has no opening for a network socket.
- Not built, not tried. The tracks are calculated at 102 ohm on the back (wanted: 100); the two tracks of a pair differ by about 3 mm, too little to matter at this speed.

## What was checked (28 December 2026)

- KiCad: electrical check 0 errors, board check 0 errors, 0 open connections, board matches schematic. 6 small warnings remain: 5 about white print, 1 because the print around J6 was left out.
- The drawn circuit was read back and compared with the chip's pin list and with revision D: supplies, all 21 signals, voltages at worst tolerance, switch-on order.
- The chip's solder pads were compared with JLCPCB's own part. All 89 pads and pin names agree.
- The 3D models of the LCSC parts were laid over the board: their pads match, and nothing touches the case ([result](../case_chip/check_real.txt)). The coils keep KiCad's model, because LCSC's model shows a taller type.
- Sizes were compared with JLCPCB's published limits. Two points need their answer: see [order.md](order.md).

## Choices

| Choice | Why |
| --- | --- |
| 0.900 V for the logic | Middle of the allowed 0.85 to 0.95 V |
| 0.9 V starts 1.8 V, 1.8 V starts 3.3 V | The order does not depend on chip tolerances |
| Amplifier on the battery side | No booster needed. A little less loud |
| Card-detect pin always low | The console always starts from the card |
| 1k in six button lines | These pins can be driven by the chip at start |

The pair of USB tracks is calculated at 93 ohm with layer build JLC04161H-7628 (wanted: 90). Card tracks differ by up to 9.7 mm in length, more than the chip guide's 3.05 mm. That is accepted for normal 3.3 V card speeds only.

## Not certain

1. **Have one board made without the processor (U5)** and measure 0.9, 1.8 and 3.3 V and their order at the test pads before a board with the chip gets power.
2. The Linux image was made for the Luckfox module and has not been tried here.
3. The software must switch off at about 3.4 V battery. This is not written yet.
4. Use only a battery **with its own protection circuit**, as on revision D.

The back shell for this board is in [case_chip](../case_chip/README.md).

## Scripts

The circuit, placement and copper are described in `scripts/` (`circuit.py`, `pages.py`, `placement.py`, `copper.py`). They need a private drawing tool that is not in this repository, so they are here to read, not to run. To change the board, edit the KiCad project.
