# Ordering the RV1103 board at JLCPCB

Files in [factory](factory), made 2026-12-28. Nothing was uploaded or ordered. **The board has never been built or tested; build rev D first.**

| File | For |
| --- | --- |
| `gerbers.zip` | the bare board, 4 layers |
| `BOM.csv` | parts to be fitted, with LCSC numbers |
| `CPL.csv` | their positions |

## Ask JLCPCB first

1. Chip C5307358 (QFN-88, 0.35 mm pitch) has pads 0.15 mm wide, 0.20 mm apart, exactly as in your EasyEDA footprint of this chip. Your page says pads of 0.25 mm or more. Is this accepted?
2. The board is 66 x 100 mm, parts on both sides. Standard assembly wants 70 x 70 mm and rails. How should rails be added? The USB socket is at the top edge and the power switch at one side edge.
3. May the USB socket and the switch stand out over the board edge?

## Choices

- 4 layers, 1.6 mm, green, outer copper 1 oz, vias 0.45 / 0.20 mm. Layer order: F.Cu, In1, In2, B.Cu.
- Impedance control yes, layer build **JLC04161H-7628**. USB pair 0.2 mm wide, 0.15 mm apart, 90 ohm, on F.Cu and B.Cu.
- Assembly: **Standard, both sides** (124 parts on the back, 14 on the front).

## Check in their preview

Machine directions can differ from KiCad's. Compare with [this picture](../docs/images/chip/board-back.jpg), seen from the back, USB at the top. Pin 1 must be here:

| Part | Pin 1 |
| --- | --- |
| U5 (RV1103), U3, U4, U6 | top left |
| U1, U2, U7, Q2 | top right |
| Q1, Y1 | bottom left |
| J1 (USB) | bottom right |
| D3 | cathode (band) right |
| J2 (battery) | plus left |
| D1, D2, D4 (front side) | cathode left |

## Not in the lists

- J4, the screen: solder your own module by hand, without a socket (thin case).
- J6, the extra pins: 10 empty holes. J7, Ethernet: 5 bare pads.
- J5, the speaker: two wires. TP1-TP7 are bare test pads.

## Stock on 2026-12-28

RV1103G1: 13 at JLCPCB, $10.60 each. SD socket 1174, U3 4575 there. The other parts had plenty at LCSC, except C19702, which was 0 at LCSC but 8 million at JLCPCB. Check again on the day of ordering.

## First boards

Have one board made **without U5** and measure TP4, TP5, TP6 and their switch-on order, before a board with the chip gets power. See [README](README.md).
