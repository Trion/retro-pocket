# Firmware

`gbfox` is a Game Boy emulator for the Luckfox Pico (RV1103) with an ST7789 screen. It is a single program that needs no libraries. Setup: [docs/wiring.md](../docs/wiring.md).

```text
gbfox [-s] [-a] [-v] [-t seconds] [-p dump] rom.gb [more.gb ...]
  -s   send the picture straight over /dev/spidev0.0 (fast)
  -a   play sound on header pins 9 and 10
  -t   stop after this many seconds
  -p   save the last picture to a file
```

| Buttons | Action |
| --- | --- |
| MENU for 0.7 s, or START + SELECT for 1.5 s | Next game |
| VOL+ and VOL-, or SELECT + Up / Down | Volume 0 to 10, remembered |

Battery saves are written next to the game, as `.sav`. The program uses chip registers directly, so it runs as root and only on this chip.

## Files

| File | Job |
| --- | --- |
| [emulator/gbfox.c](emulator/gbfox.c) | Main program: screen, buttons, saves, timing |
| [emulator/apu.h](emulator/apu.h), [apu_time.h](emulator/apu_time.h) | Game Boy sound unit |
| [emulator/sound.h](emulator/sound.h) | Sends sound to the RV1103's `AUD_DSM` output |
| [emulator/peanut_gb.h](emulator/peanut_gb.h) | Emulator core, by Mahyar Koshkouei (MIT) |
| [emulator/gbfox](emulator/gbfox) | Ready-built program |
| [emulator/make_test_rom.py](emulator/make_test_rom.py) | Makes the test games `button_test`, `scroll_test` and `sound_test` |
| [tools/S99zretro](tools/S99zretro) | Start script for the board |
| [tools](tools) | Tests that run on the board: screen colours, wires, power, buttons |

## Build

With [Zig](https://ziglang.org) as the cross compiler, in `emulator/`:

```sh
zig cc -target arm-linux-musleabihf -mcpu=cortex_a7 -O3 -static -s -o gbfox gbfox.c
```

## Test

The sound unit is checked on a PC (Windows shown, needs Python with numpy):

```sh
zig cc -target x86_64-windows-gnu -O2 -shared -o apu.dll apu_dll.c
python test_apu.py apu.dll .
```

On the board, `dsm_test` plays plain tones and `pin_listen` reads the two sound pins back.
