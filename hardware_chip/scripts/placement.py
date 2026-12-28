"""Where every part of the RV1103 chip board sits. usage: python -X utf8 placement.py  (prints distances and fit; circuit.py --board builds the board)
Front: x, y from the top left corner. Back: u, y as you see it when you look at the back, u = 66 - x, angle counter-clockwise in that view."""
W, H = 66., 100.
F = lambda x, y, a=0: [x, y, a, 'front']
B = lambda u, y, a=0: [round(W - u, 3), round(y, 3), (180 - a) % 360, 'back']
AT = dict(   # FRONT: as rev D, so screen, buttons, lights and screws stay where they are
 J4=F(33, 3.2), SW11=F(6.4, 14), SW9=F(59.6, 14), SW10=F(59.6, 25), D4=F(6.5, 25.5), D1=F(6.5, 29), D2=F(6.5, 32.5),
 SW1=F(14.4, 58), SW2=F(14.4, 74), SW3=F(6.4, 66), SW4=F(22.4, 66), SW5=F(56.5, 60.5), SW6=F(45, 67), SW7=F(24.5, 87), SW8=F(35.5, 87),
 H1=F(3.5, 3.5), H2=F(62.5, 3.5), H3=F(3.5, 96.5), H4=F(58.2, 92),
 # BACK. Power flows down the right side: USB, protection, charger, USB-or-battery, switch
 J1=B(54, 3.5, 180), U1=B(54, 11.15, -90), R2=B(51.4, 10.1, -90), R1=B(56.6, 10.1, -90), R3=B(53.05, 14.3, -90), R4=B(54.95, 14.3, -90),
 U2=B(54, 19.6, -90), C1=B(49.9, 18, -90), C2=B(49.9, 21.2, 90), R5=B(58.1, 18, -90), R8=B(58.1, 21.2, 90), R7=B(53.36, 24.4, -90), R6=B(54.64, 24.4, -90),
 D3=B(48.6, 27.9, 180), Q1=B(47.3, 33, 90), C3=B(50.65, 33, -90), Q2=B(54, 33, -90), C4=B(54, 28.6), R9=B(54, 30), R10=B(57.8, 30), R19=B(58.4, 26.6), SW12=B(64.2, 27, 90),
 C55=B(44.9, 4, -90), C54=B(46.6, 4, -90),
 # card at the top edge, its capacitors under its supply pin
 J3=B(14.5, 8.9, 180), C52=B(15.03, 18.85, -90), C51=B(15.03, 21.4, -90),
 # sound: two equal columns down into the amplifier, speaker below (as rev D)
 R35=B(10.5, 24.2, -90), R33=B(12.2, 24.2, -90), C59=B(8.8, 26.9, -90), C60=B(10.5, 26.9, -90), C58=B(12.2, 26.9, -90), C57=B(13.9, 26.9, -90),
 R36=B(10.5, 30, -90), R34=B(12.2, 30, -90), R37=B(13.9, 30, 90), U7=B(12, 34.9, -90), C62=B(12, 38.8), C61=B(12, 40.2), J5=B(10.73, 43.5),
 # battery plug, recovery button, service pads
 J2=B(30, 49.8), SW13=B(9, 50.5), R28=B(14.2, 50.5, 90), TP1=B(17.4, 50.5), TP2=B(19.94, 50.5), TP3=B(22.48, 50.5), TP7=B(25.02, 50.5),
 J7=B(24.2, 11.42),   # Ethernet solder pads beside the card
 J6=B(25.18, 53.4, -90))   # spare pins, two rows, between the service pads and the speaker
# three equal supply rows: switch side right, coil left, output towards the chip
def row(y, ic, cin, l, top, bot, outs, tp, extra):
    AT.update({cin: B(62.2, y + .5, 90), ic: B(59.2, y + .52), l: B(54.7, y, 180), top: B(58.2, y - 1.77), bot: B(60.2, y - 1.77), tp: B(47.4, y)})
    for i, c in enumerate(outs): AT[c] = B(51.4 - 1.7 * i, y, -90)
    for i, r in enumerate(extra): AT[r] = B(64.2, y - 1 + 2.1 * i, -90)
row(38.7, 'U3', 'C5', 'L1', 'R11', 'R12', ['C6', 'C7'], 'TP4', ['R13', 'C8']); row(43.5, 'U4', 'C9', 'L2', 'R14', 'R15', ['C10'], 'TP5', []); row(48.3, 'U6', 'C12', 'L3', 'R17', 'R18', ['C13'], 'TP6', ['R16', 'C11'])
# the chip and its rings. Each part stands straight out from the chip, supply end inside. Numbers: millimetres along that side from its middle
CU, CY, R1_, R2_, R3_ = 31., 29., 6.6, 8.75, 10.9; AT['U5'] = B(CU, CY)
def ring(d, a, side, **parts):
    for r, p in parts.items(): AT[r] = B(CU + (-d if side == 'l' else d if side == 'r' else p), CY + (-d if side == 't' else d if side == 'b' else p), a)
ring(R1_, 180, 'l', C17=-5.35, C20=-4.2, C22=-3.05, C40=-1.9, C47=1.74, C41=3.3, C48=4.4)
ring(R2_, 180, 'l', R26=-1.9, R25=-.18, C56=3.5, C53=4.65); ring(R2_, 0, 'l', R20=1.1); ring(R3_, 0, 'l', R31=2.35, R27=4.65); ring(R3_, 180, 'l', R32=3.5)
ring(R1_, 90, 't', C46=3.9, R22=2.8, C27=1.7, C16=.6, C28=-.5, C15=-1.6, C14=-2.7, C19=-3.8, C39=-4.9)
ring(R1_, 0, 'r', C38=-4.6, C45=-1.8, C26=-.75, C44=1.75, C37=3.19); ring(R2_, 90, 't', C21=.6); ring(R2_, 0, 'r', C18=-.6, R30=2.2, R29=3.3)
ring(R1_, -90, 'b', C36=-4.3, C42=-3.2, C32=-.6, C23=.45, R21=1.5, C34=2.55, C43=3.75, C25=4.8); ring(R2_, -90, 'b', C35=-4.3, C31=-.6, C29=.45, C24=1.5, C33=2.55, C30=3.75)
ring(11.2, 90, 'b', R40=-4.4, R43=-3.3, R42=-2.2, R41=-1.1, R39=0, R38=1.1)
# 24 MHz crystal at pins 45 and 46, away from the coils
AT.update(R24=B(CU + 6.45, CY + 6.7, 90), R23=B(CU + 7.95, CY + 5.4), Y1=B(CU + 9.4, CY + 7.85), C49=B(CU + 8.3, CY + 10.75, -90), C50=B(CU + 12.65, CY + 7, 0))
k, m, DX, DY = 4.5, 12.6, 14.4, 66
c = [(-k, -m), (k, -m), (k, -k), (m, -k), (m, k), (k, k), (k, m), (-k, m), (-k, k), (-m, k), (-m, -k), (-k, -k)]
DRAW = [dict(line=[DX + c[i][0], DY + c[i][1], DX + c[(i + 1) % 12][0], DY + c[(i + 1) % 12][1]], width=.25) for i in range(12)] + [dict(circle=[DX, DY, 2.2], width=.2), dict(circle=[56.5, 60.5, 5.2], width=.3), dict(circle=[45, 67, 5.2], width=.3)]
box = (28, 58.4, 59, 98.4); DRAW += [dict(line=[W - a, b, W - c_, d], side='back') for a, b, c_, d in ((box[0], box[1], box[2], box[1]), (box[2], box[1], box[2], box[3]), (box[2], box[3], box[0], box[3]), (box[0], box[3], box[0], box[1]))]
T = lambda t, x, y, h: dict(text=t, x=x, y=y, size=h)
K = lambda t, u, y, h: dict(text=t, x=W - u, y=y, size=h, side='back')
TEXTS = [T('A', 62, 65.6, 2), T('B', 50.5, 72.1, 2), T('SELECT', 24.5, 91.2, 1.2), T('START', 35.5, 91.2, 1.2), T('RETRO', 33, 53.4, 2.2), T('POCKET', 33, 56.4, 1.5), T('MENU', 6.4, 18.2, 1.1), T('VOL +', 59.6, 18.2, 1.1), T('VOL -', 59.6, 29.2, 1.1), T('POWER', 11.3, 25.5, .9), T('CHARGE', 11.7, 29, .9), T('FULL', 10.6, 32.5, .9), T('ON', 1.8, 21.3, .8), T('OFF', 1.9, 32.7, .8),
 K('ON', 64, 21.7, .8), K('OFF', 63.8, 32.3, .8), K('0.9 V', 47.4, 36.9, .8), K('1.8 V', 47.4, 41.7, .8), K('3.3 V', 47.4, 46.5, .8), K('TX', 17.4, 48.7, .8), K('RX', 19.94, 48.7, .8), K('G', 22.48, 48.7, .8), K('OUT', 25.02, 48.7, .8), K('RECOVERY', 7.3, 54.6, .9), *[K(t, 15.02 + 2.54 * i + .4 * (i == 4), 57.5, 1) for i, t in enumerate(('C5', 'C6', 'C7', 'D0', '1V8'))], *[K(t, 15.02 + 2.54 * i, 51.95, 1) for i, t in enumerate(('UP', 'DN', '3V', 'G', 'VSW'))], K('1.8 V ONLY', 20.1, 59.2, 1), K('SPK', 12, 45.7, .9), K('+', 30, 47.2, 1.2), K('-', 32, 47.2, 1.2),
 K('BATTERY', 43.5, 70, 2), K('3.7 V LiPo, up to 30 x 40 mm', 43.5, 73, 1), K('WITH PROTECTION CIRCUIT ONLY', 43.5, 78, 1.1), K('CHECK + AND - FIRST', 43.5, 80, 1.1), *[K(t, 27.1, 6.34 + 2.54 * i, .9) for i, t in enumerate(('RX-', 'RX+', 'G', 'TX-', 'TX+'))], K('LAN', 24.2, 18.6, 1), K('RETRO POCKET CHIP 3', 43.5, 86.5, 1.4), K('RV1103 game console 2026-12', 43.5, 89, .9)]
BOARD = dict(w=W, h=H, corner=[5, 5, 16, 5], layers=4, ground_near='back', power_plane='VCC_3V3', slots=[[47.47 + 1.68 + 3.6 * i, 77.5, 41.65 + 3.6 * i, 90.5, 1.8] for i in range(4)])
