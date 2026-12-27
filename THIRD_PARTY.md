# Parts by other people

| Part | Where | Author | License |
| --- | --- | --- | --- |
| [Peanut-GB](https://github.com/deltabeard/Peanut-GB) | `firmware/emulator/peanut_gb.h`, and inside the program `gbfox` | Mahyar Koshkouei. Two parts from SameBoy by Lior Halphon | MIT, text at the top of the file |
| Max Pirate: Extra Boom! | `firmware/games/maxpirateeb.gb` | Marcel Wehrstedt | MIT, [text](firmware/games/maxpirateeb_LICENSE.txt) |
| Waternet | `firmware/games/waternet.gbc` | Willems Davy | MIT, [text](firmware/games/waternet_LICENSE.txt) |
| [musl](https://musl.libc.org) C library | inside the ready-built programs | musl contributors | MIT |
| 3D models of LCSC parts | `hardware_chip/models/`, and inside the STEP files in `hardware_chip/3d/` and `hardware/3d/` | [EasyEDA / LCSC](https://easyeda.com) library | Not covered by this project's MIT license. The rights stay with their owners |
| [KiCad libraries](https://www.kicad.org/libraries/license/) | symbols, footprints and 3D models in the board files | KiCad library team | CC BY-SA 4.0 with an exception for designs that use them |

The solder pads of the RV1103 in `hardware_chip` were drawn for this project, with the pad sizes of the EasyEDA/JLCPCB library part.

Used as information, nothing copied: [TI's booster layout example, page 17](https://www.ti.com/lit/ds/symlink/tps61046.pdf), the [Luckfox wiki](https://wiki.luckfox.com/Luckfox-Pico-Plus-Mini/), and photos of finished boards as a guide for placing the parts (the NES Classic mainboard, a TP4056 charger module and a PAM8302A amplifier module).
