# Circuit board, revision D

Handheld board, 66 x 100 mm, 2 layers, for the Luckfox Pico and the 1.54" ST7789 screen. Same screen and button pins as [the breadboard](../docs/wiring.md).

- Open in KiCad 10: [kicad/retro_pocket.kicad_pro](kicad/retro_pocket.kicad_pro). Schematic as PDF: [schematic.pdf](schematic.pdf).
- Factory files: [gerbers.zip](factory/gerbers.zip) (board), [BOM.csv](factory/BOM.csv) (parts with LCSC numbers), [CPL.csv](factory/CPL.csv) (positions for machine assembly).
- Whole board in 3D with the models of the LCSC parts, for measuring in CAD: [retro_pocket_rev_d.step](3d/retro_pocket_rev_d.step). Without Luckfox, screen, battery and speaker.
- Checked on 26 December 2026: [electrical check](reports/erc.rpt) 0 errors, [board check](reports/drc.rpt) 0 errors, 0 open connections, board matches schematic. Four warnings remain, all about silkscreen: the USB connector outline passes the board edge, and the screen outline crosses two pads. **No board has been built or tested yet.**
- All 25 LCSC part numbers were in stock on 26 December 2026.

![Board seen at an angle (render)](../docs/images/pcb-angle.png)

| Charger and booster (render) | Schematic ([PDF](schematic.pdf)) |
| :---: | :---: |
| <img src="../docs/images/pcb-power-closeup.png" width="260" alt="Close view of the charger and booster"> | ![Schematic](../docs/images/schematic.png) |

## How the parts are placed (revision D)

The arrangement was guided by photos of three finished products: the NES Classic mainboard, a TP4056 charger module and a PAM8302A amplifier module.

1. **Front = player side:** screen, buttons, three lights. All electronics and the battery are on the back.
2. **Each chip has its small parts right at the pin they serve**, in straight rows with equal gaps:
   - Charger: the two capacitors at one end, two resistors at the other, the two LED resistors directly under their pins.
   - Power switch: two equal transistors in one row, gate parts straight above.
   - Booster: coil and diode in one row, chip and capacitors in the next, feedback resistors under the chip. Same idea as [TI's layout example, page 17](https://www.ti.com/lit/ds/symlink/tps61046.pdf).
   - Sound: two equal columns run down into the amplifier.
3. **One line:** USB plug, charger, coil, booster and battery plug share one centre line. The sound part has its own on the other side.
4. **Wide copper areas** carry the power, not thin tracks. The battery track on the front is 1.6 mm wide.
5. **Clean print:** part names are not on the board. They are in the [assembly drawing](assembly.pdf), large and with values.

**There is no battery protection circuit on this board. Use only a battery that has its own protection circuit.** Without one, nothing on this board stops the battery from being emptied too far.

The printed case is in [case](../case/README.md). Older revisions: [design log](../docs/design-log.md).

**Assembly:** the front has only 11 buttons and 3 LEDs. Order machine assembly for the back only and solder the front by hand, or pay for both sides.

## What is on it

| Part | Job |
| --- | --- |
| USB-C (J1) | charging only, no data. Use the Luckfox's own USB-C for adb |
| TP4056 | charges the battery with 500 mA. Red LED = charging, green = full |
| AO3401A x2, slide switch | uses USB when it is plugged in, else the battery; real on/off |
| MT3608 | makes 5.1 V for the Luckfox pin 39 |
| PAM8302A | loudspeaker amplifier, 8 ohm speaker |
| 8 game buttons + VOL+, VOL-, MENU | XKB TS-1187A |

New pins: AMP_EN 5, VOL+ 6, VOL- 7, sound 9 and 10, MENU 19, battery level 32 (22k/10k divider from the switched supply, SARADC_IN1).

## Sound

The RV1103 can play sound by itself on pins 9 and 10 (AUD_DSM). Tested on the real board with [dsm_test.c](../firmware/emulator/dsm_test.c): 440 Hz and 1000 Hz tones were measured on both pins, in opposite phase. The emulator now plays its game sound there, and VOL+, VOL-, MENU and AMP_EN are in its code ([details](../firmware/README.md)). The amplifier and speaker are not tested.

## Before you order

1. **Screen module:** the board outline is now 31.5 x 43.7 mm. The glass size is from published data, the board height and pin position from a photo. A few mm of error does no harm here: the nearest front parts are 7 mm to the side and 10 mm below. Only the 8 pins (2.54 mm) must match.
2. **For the 19 mm case,** solder the Luckfox onto the back with its own pin strips, without the two 1x20 sockets (rows 17.78 mm apart), and solder the screen without a socket.
3. Buy the Luckfox Pico and the screen module yourself; for the screen, BOM.csv lists only an 8-pin strip (J3). Everything else is in BOM.csv, except the speaker (8 ohm, about 20 x 30 mm) and battery (3.7 V LiPo **with protection circuit** and PH 2.0 plug, at most 30 x 35 x 6 mm for the 19 mm case). The print on the board says 30 x 40 mm and 800 mAh: that is the space on the board, but the case has less room.
4. BOM.csv does not list the Luckfox sockets with the machine-placed parts: solder J2, J3, J4 and U5 by hand. No sockets are needed.
5. In the factory's preview, check (most parts are on the bottom side) the direction of U1, U3, U4, Q1, Q2, D1-D5 and J1. Machine rotation values can differ from KiCad's.

## First power-on

1. Without the Luckfox: measure + and - of the battery plug against the marks on the back. Battery plugs are not all wired the same way, and a reversed battery destroys the board.
2. Switch on, measure pin 39 against pin 38: 5.0 to 5.2 V. Only then solder in the Luckfox.
3. Stop if anything gets hot. Do not leave the first charge alone.

## Make it again

`scripts/parts.py` holds every part and connection. In Git Bash: `scripts/sch.sh <work>`, `scripts/route.sh <work>`, `scripts/export.sh <work>`. They expect KiCad 10 on Windows, Python with PyMuPDF, and Freerouting 2.4.1 in the folder named by the variable `FREEROUTING`. `sch.sh` rewrites the schematic, so changes made by hand in KiCad are lost.
