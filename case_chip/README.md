# Back shell for the RV1103 chip board

For the board in [hardware_chip](../hardware_chip/README.md), which has the processor soldered on instead of a Luckfox module. **Only the back shell is new.** The front shell, buttons, screws, battery and speaker are the ones of the [19 mm case](../case/README.md); the outside stays 71 x 105 x 19 mm.

| File in `print/` | Material | Time | Weight |
| --- | --- | --- | --- |
| [back_shell_chip](print/back_shell_chip.gcode.3mf) | PLA | 47 min | 24 g |
| [cover_tpu_chip](print/cover_tpu_chip.gcode.3mf) (optional soft cover) | TPU | 2 h 29 min | 31 g |

Bambu Lab A1, 0.4 nozzle, 0.20 mm, no supports. Times are from Bambu Studio. STL files are in `print/parts/`, already the right way up.

**Not printed and not assembled yet. Wait until the board is in your hands:** the fit was checked on the computer only ([check.txt](check.txt)).

| Back | Card slot |
| :---: | :---: |
| ![New back shell (render)](../docs/images/chip/case-back.jpg) | ![Memory card slot (render)](../docs/images/chip/case-card-slot.jpg) |

| Inside | With the soft cover |
| :---: | :---: |
| ![Inside of the back shell (render)](../docs/images/chip/case-inside.jpg) | ![Soft cover on the case (render)](../docs/images/chip/case-cover.jpg) |

## What changed

- The memory card can be changed from outside: slot at the top with a hollow for a fingertip.
- One USB-C opening instead of two.
- A small hole for the RECOVERY button. Use a pin or paper clip of 1 mm, push gently.
- Air slots moved to the processor. The battery plug has a new place.

## Not certain

- How far the memory card stands out of its socket. The maker's drawing could not be opened; the slot position comes from the socket's 3D model.
- USB socket, card socket, power switch, buttons and battery socket were also measured with the 3D models of the LCSC parts ([check_real.txt](check_real.txt)): nothing touches. These are models, not measured parts.
- Battery at most 30 x 35 x 6 mm **with protection circuit**, speaker at most 20 x 30 x 5 mm, as before.

Change sizes in `scripts/build.py`, then run `python scripts/build.py`. The last line must say `PROBLEMS: 0`. It writes new STL files to `print/parts/`; slice them with 0.20 mm layers.
