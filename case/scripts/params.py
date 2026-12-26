"""Retro Pocket slim pocket case (Luckfox soldered without sockets, thin battery): every size in mm. x, y = board position as in KiCad seen from the front (y down). z = 0 is the board's front face, + towards the player."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ---- board, from pcb/kicad (rev D)
BW, BH, BT, R_SMALL, R_BIG = 66., 100., 1.6, 5., 16.
HOLES = [(3.5, 3.5), (62.5, 3.5), (3.5, 96.5), (58.2, 92.)]
DPAD = (14.4, 66.); DPAD_ARM = 8.                      # switches 8 mm from the middle
CAPS = dict(A=(56.5, 60.5), B=(45., 67.), SELECT=(24.5, 87.), START=(35.5, 87.), MENU=(6.4, 14.), VOLP=(59.6, 14.), VOLM=(59.6, 25.))
LEDS = [(6.5, 25.5), (6.5, 29.), (6.5, 32.5)]
SLOTS = [((47.47 + 3.6 * i + 1.68, 77.5), (41.65 + 3.6 * i, 90.5)) for i in range(4)]   # sound slots in the board
USB = (12., -.7); PWR = (1.8, 27.)
SW_H = 1.5                                              # published, TS-1187A
# ---- screen module, from ToToRo/scripts/params.py (glass published; thickness 2.1 and board height assumed / from photo)
SCR_X, SCR_TOP, SCR_W, SCR_H = 33., .9, 31.52, 43.72
SCR_GAP, SCR_T, GLASS_T = 2.5, 1.6, 2.1                 # header plastic between the boards
GLASS_Y, GLASS_H = SCR_TOP + 6., 33.72
ACT_Y, ACT = 8.8 + 13.86, 27.72                         # middle of the picture
GLASS_Z = SCR_GAP + SCR_T + GLASS_T                     # 6.2
# ---- Luckfox Pico soldered with its own pin strips, no sockets, on the back
LF_X, LF_Y, LF_W, LF_L = 33., 31.13, 21., 51.
LF_STACK = 2.5 + 1.0                                    # header plastic, its board
LF_PARTS = 3.3                                          # USB-C is the highest part
# ---- battery and speaker spaces (buy parts that are not larger)
BATT = (7.7, 62.6, 30.5, 36.0, 6.)                      # x, y, width, height, thickness
SPK = (40.2, 57.1, 20.4, 30.4, 6.)
# ---- case
GAP, WALL = .5, 2.0                                     # around the board; wall
FACE_IN, FACE = 6., 8.                                  # inside and outside of the front plate
BACK_IN = -9.2; BACK = BACK_IN - 1.8
LIP_H, LIP_T, LIP_C = 1.6, .9, .15                      # the shells' overlap
GLASS_C, GLASS_REC = .35, 6.8                           # pocket around the glass; its depth leaves 0.6 for foam tape
WIN = 28.6
HOLE_C, FLANGE = .3, 1.                                 # button gap, button rim
CAP_TOP, CAP_AIR = 9.0, .15                             # button height; air above the switch
PILOT, SHANK, HEAD, SEAT = 2.1, 2.9, 5.4, -6.5          # M2.5 x 12 self-tapping screws from the back
