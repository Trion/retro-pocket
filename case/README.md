# Printed case

**71 x 105 x 19 mm**, buttons stand about 1 mm higher. For board revision D. Four plates for the Bambu Lab A1, 0.4 nozzle, 0.20 mm, PLA, **no supports, no multi-colour unit**.

![Case at an angle (render)](../docs/images/case-angle.png)

![All parts pulled apart](../docs/images/case-exploded.png)

| File in `print/` | Colour | Time | PLA |
| --- | --- | --- | --- |
| [1_front_shell](print/1_front_shell.gcode.3mf) | cream | 43 min | 17 g |
| [2_back_shell](print/2_back_shell.gcode.3mf) | dark grey | 45 min | 24 g |
| [3_red_buttons](print/3_red_buttons.gcode.3mf): A, B | red | 11 min | 1 g |
| [4_dark_buttons](print/4_dark_buttons.gcode.3mf): cross, SELECT, START, MENU, + and - | dark grey | 17 min | 3 g |

Times and grams are from Bambu Studio. Single STL files are in `print/parts/`, already turned the right way for printing.

| Front | Back | Side |
| :---: | :---: | :---: |
| ![Printed case, front](../docs/images/printed-front.jpg) | ![Printed case, back](../docs/images/printed-back.jpg) | ![Printed case, side](../docs/images/printed-side.jpg) |

**All four plates have been printed, and the shells and buttons go together.** The case has not been tried with the board, screen, speaker or battery inside. Those fits were checked on the computer only ([check.txt](check.txt)), later also with the 3D models of the LCSC parts ([check_real.txt](../case_chip/check_real.txt)).

![Printed case turned in a hand](../docs/images/printed-case.gif)

*[Sharper video, MP4](../docs/images/printed-case.mp4)*

<img src="../docs/images/printed-front-shell.jpg" width="400" alt="Printed front shell with all buttons in place">

Known fault: the engraved button names (MENU, SELECT, START, A, B) are faint and hard to read on the first print.

The renders show cream; the photos show a white front shell.

| Front (render) | Back (render) | Inside the back shell (render) |
| :---: | :---: | :---: |
| ![Front of the case](../docs/images/case-front.png) | ![Back view](../docs/images/case-back.png) | ![Inside the back shell](../docs/images/case-inside.png) |

## What to buy

- 4 screws M2.5 x 12, self-tapping (for plastic), head not wider than 5 mm
- Battery: at most **30 x 35 x 6 mm** including its small circuit board, 3.7 V LiPo **with protection circuit**, PH 2.0 plug (for example size 603030 or 503035)
- Speaker: at most 20 x 30 x 5 mm, 8 ohm
- Thin foam tape for the screen, battery and speaker

## Print this first

Print `1_front_shell` first and lay your screen module and the bare board in it. Print the rest when they fit.

## Assembly

1. Solder the screen's pins straight into the board, with the black plastic strip between the two boards (2.5 mm). A socket there makes it too high. Do step 3 (Luckfox) before this one, because its pins end under the screen: cut them short and cover them with insulating tape.
2. Fix the speaker with foam tape to the back of the board, over the sound slots. Fix the battery flat in the back shell, below its plug.
3. Check battery + and - against the marks on the board. Solder the Luckfox straight onto the back of the board with its own pin strips (2.5 mm black plastic between the boards), chips facing outwards. **Test board power without it first, and test everything on the breadboard: it cannot be unplugged afterwards.** The memory card can only be changed with the case open.
4. Lay the front shell face down and put in the buttons, then the board on top, then the back shell. Switch lever in its notch.
5. Four screws from the back. The holes are closed by a very thin skin; push the screw through. Tighten gently, by hand.

Openings: top left = USB-C for charging, top middle = the Luckfox's own USB-C (computer), left side = power switch (use a fingernail), up is ON.

## Sizes that are not certain

- Glass thickness 2.1 mm (assumed). There is 0.6 mm of room above the glass for foam tape.
- Screen board height and pin position (from a photo).
- Luckfox: 21 x 51 mm board, 3.3 mm for its highest part (assumed), on 2.5 mm pin strips.
- Battery and speaker: the sizes above are the free space, no real part was measured.

If something differs, change it in [scripts/params.py](scripts/params.py) and run `python scripts/build.py` (needs numpy, trimesh, manifold3d and matplotlib). It writes new STL files to `print/parts/`. The last line must say `PROBLEMS: 0`. Then slice them with 0.20 mm layers, without supports.

Pictures: export the board from KiCad as `board.glb`, then run `blender -b --factory-startup -P scripts/render.py -- board.glb`.
