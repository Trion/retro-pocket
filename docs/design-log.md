# Design log

Revision D and its case were made on 25 and 26 December 2026, the soft cover on 27 December, the chip board and its back shell on 27 and 28 December. This is what changed and why.

## Four board revisions

| | Front | Back | What was wrong or better |
| --- | --- | --- | --- |
| **A** | ![Revision A, front](images/revisions/rev-a-top.png) | ![Revision A, back](images/revisions/rev-a-bottom.png) | Small parts were spread around the screen in no clear order |
| **B** | ![Revision B, front](images/revisions/rev-b-top.png) | ![Revision B, back](images/revisions/rev-b-bottom.png) | Parts sorted into named groups. Still crowded, with all of it on the player's side |
| **C** | ![Revision C, front](images/revisions/rev-c-top.png) | ![Revision C, back](images/revisions/rev-c-bottom.png) | Electronics moved to the back, room for the battery marked. Small parts were still not lined up with their chips |
| **D** | ![Revision D, front](images/pcb-front.png) | ![Revision D, back](images/pcb-back.png) | Each chip has its parts right at its pins, in straight rows. Battery protection removed, because the chosen batteries already have it |

<details><summary>Angle views of the older revisions</summary>

| A | B | C |
| --- | --- | --- |
| ![Revision A at an angle](images/revisions/rev-a-angle.png) | ![Revision B at an angle](images/revisions/rev-b-angle.png) | ![Revision C at an angle](images/revisions/rev-c-angle.png) |

</details>

**Lesson:** a clean rule check does not mean a good layout. What helped was looking at how real products place the same chips.

## Problems found and solved

| Problem | Cause | Fix |
| --- | --- | --- |
| Black screen on the breadboard | A wire in the wrong place | Rewired. [wire_check.py](../firmware/tools/wire_check.py) tests the screen pins from the board |
| Backlight off at every start | The Linux driver switches this screen's backlight the wrong way round | The start script reads the pin and corrects it |
| Movement not smooth | Linux screen driver too slow | Own SPI output, 12-bit colour, only changed rows: about 59.5 pictures per second |
| Common I2S amplifier (MAX98357A) not usable | The Luckfox Pico has no I2S pins | `AUD_DSM` output with an analog-input amplifier |
| Sound worked, then was silent after a restart | One bit in a chip register was missing from the code | The program now sets it. Tested again after a real restart |
| Case parts overlapped in the first model | Battery, speaker and computer board shared space | Every build now checks all parts for collisions |

## Two case versions

![28 mm and 19 mm cases from the side](images/case-thickness.png)

The first case was 28 mm thick because the computer board sat in sockets. Soldering it straight to the board and using a thinner battery gave 19 mm. The price: the computer board cannot be unplugged, and a smaller battery plays for less time.

## From the module to the bare chip

| Step | What came out |
| --- | --- |
| Circuit | Same signals as revision D. Three supplies that start one after the other. The booster is gone |
| Schematic | Drawn in four pages with real wires, after the style of Espressif's ESP-VoCat schematic |
| Placement | Front unchanged. Memory card, screen plug and USB at the top edge, processor in the middle, supplies down one side |
| Tracks | Four layers. Freerouting laid most of the signals; a path finder written for this board closed the last ones |
| Factory check | 14 holes moved out of solder pads, thicker white print, processor pads changed to the size JLCPCB uses |
| Back shell | Card slot with a hollow for a fingertip, pin hole for RECOVERY, one USB opening. The front shell and buttons are used again |

It is not built. The [open questions](../hardware_chip/README.md#not-certain) are listed with the board.

## How AI was used

The design was made in conversation with Claude (Anthropic) in Claude Code.

| The maker | The AI |
| --- | --- |
| Chose the idea, the modules, the size and the look | Read datasheets and proposed the circuit |
| Turned down the first part layouts and set the direction for the last one with photos of real boards | Wrote the scripts that draw the schematic and place the parts |
| Built the breadboard, found the wiring fault, printed the case, judged the picture on the real screen | Wrote the screen, sound and button code, and measured it on the connected board |
| Decided on batteries with built-in protection and on the 19 mm case | Designed the case and wrote its collision checks |

Tracks were routed with [Freerouting](https://github.com/freerouting/freerouting), and KiCad's own checks were run on the result. The problems that were found, and how they were solved, are listed above.

## Still to do

- Build revision D and measure the supply, charging current and battery life
- Listen to the amplifier and speaker
- Check the real fit of the screen and board in the printed case
- Ask the factory the [three questions](../hardware_chip/order.md#ask-jlcpcb-first), then build one chip board without its processor and measure the supplies
- Make the engraved button names on the case easier to read
