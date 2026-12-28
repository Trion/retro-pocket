# Wiring and setup

This is the breadboard version. Parts: Luckfox Pico (RV1103, no flash), screen "1.54TFT-SPI-ST7789 Ver 1.1", 4 GB microSD card.
Tested on 26 December 2026: Linux starts from the card and games run at full speed.

![Screen and Luckfox Pico](images/photo-parts.jpg)

Unplug USB before you connect or move a wire.

Hold the Luckfox with the USB connector at the top and the chips facing you.
Pin 1 is top left, pin 20 bottom left, pin 21 bottom right, pin 40 top right.

## Screen: 8 wires

| Screen pin | Luckfox pin | Side, count from the top | Chip pin |
| --- | --- | --- | --- |
| GND | 38 | right, 3rd | GND |
| VCC | 36 | right, 5th | 3V3 OUT |
| SCL | 14 | left, 14th | GPIO1_C1, SPI0 CLK |
| SDA | 15 | left, 15th | GPIO1_C2, SPI0 MOSI |
| RST | 16 | left, 16th | GPIO1_C3 |
| DC | 11 | left, 11th | GPIO1_A2 |
| CS | 12 | left, 12th | GPIO1_C0, SPI0 CS0 |
| BL | 17 | left, 17th | GPIO0_A4 |

- Left pin 13 is GND. Skip it when you count from 12 to 14.
- Use 3V3 for VCC, not the 5 V pins 39 or 40. No datasheet was found for this exact screen board.
- Keep the wires short, about 10 cm or less, because the screen signal is fast.
- These are the same signals as the Waveshare Pico-LCD-1.3 (also ST7789, 240 x 240), so Luckfox's own FBTFT setting fits. Switch it on with `FBTFT_ENABLE=1` in `/etc/luckfox.cfg`.
- The driver switches the backlight the wrong way round with this screen. The start script [S99zretro](../firmware/tools/S99zretro) corrects it at every start.

<img src="images/photo-breadboard.jpg" width="450" alt="Luckfox Pico and screen wired on a breadboard">

*First wiring, before the screen worked: one wire is in the wrong place. Follow the table, not the photo.*

## Buttons: 8 push buttons

Connect one leg to the Luckfox pin and the other leg to any GND (3, 8, 13, 18, 23, 28, 33, 38).

| Button | Luckfox pin | Side, count from the top |
| --- | --- | --- |
| Up | 4 | left, 4th |
| A | 20 | left, bottom |
| Left | 21 | right, bottom |
| B | 22 | right, 2nd from bottom |
| Down | 24 | right, 4th from bottom |
| Select | 25 | right, 5th from bottom |
| Right | 26 | right, 6th from bottom |
| Start | 27 | right, 7th from bottom |

## Software setup

1. **Write the system.** Use Luckfox's official **Buildroot microSD image for the plain Luckfox Pico** (tested: `Luckfox_Pico_MicroSD_250607`). Follow their [flash guide](https://wiki.luckfox.com/Luckfox-Pico-Plus-Mini/Flash-image). Do not use the Mini, Plus or Pro Max files. Writing erases the card.
2. **Connect** the Luckfox to the computer by USB and check that `adb devices` lists it.
3. **Add this line** to `/etc/luckfox.cfg` on the board: `FBTFT_ENABLE=1`
4. **Copy the files**, from the `firmware` folder:

   ```sh
   adb shell mkdir -p /root/retro /root/roms
   adb push emulator/gbfox /root/retro/
   adb push tools/lcd_test.py /root/retro/
   adb push games/maxpirateeb.gb /root/roms/
   adb push games/waternet.gbc /root/roms/
   adb push tools/S99zretro /etc/init.d/
   adb shell chmod +x /root/retro/gbfox /etc/init.d/S99zretro
   adb shell reboot
   ```

The games start by themselves at power-on. Add your own `.gb` files to `/root/roms`, but only games you have the right to use; [Homebrew Hub](https://hh.gbdev.io) has many free ones. Games that need a Game Boy Color do not run.

Luckfox's image has a well-known default password. Change it if you ever connect the board to a network.

## If something does not work

| What you see | Try |
| --- | --- |
| Dark screen | Check BL, VCC and GND, then run [wire_check.py](../firmware/tools/wire_check.py) on the board |
| Lit but no picture | Check SCL, SDA, DC, CS and RST. Shorten the wires |
| A button does nothing | Copy `emulator/button_test.gb` to `/root/roms` and start it |

## Sound on the breadboard

The game sound comes out of header pins 9 and 10. The notes were measured there, but **not yet heard through a speaker**.

- These pins cannot drive a speaker. Use an amplifier with an analog input, such as a PAM8302A module.
- A MAX98357A does not work here: it needs I2S, and the Luckfox Pico has no I2S pins.

| From | Through | To |
| --- | --- | --- |
| Pin 9 | 1k, then 100 nF | A+ |
| Pin 10 | 1k, then 100 nF | A- |
| After each 1k | 10 nF | GND |
| Pin 40 (5 V) | | VIN |
| Pin 5 | | SD |
| Amplifier output | | 8 ohm speaker. Neither wire may touch GND |

Start at a low volume. `emulator/sound_test.gb` plays do re mi.

## Extra pins on the circuit board

| Signal | Luckfox pin |
| --- | --- |
| Amplifier on | 5 |
| VOL+ | 6 |
| VOL- | 7 |
| Sound + and - | 9 and 10 |
| MENU | 19 |
| Battery level | 32, through 22k and 10k |
| 5 V in | 39 |
