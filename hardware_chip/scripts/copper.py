"""Copper drawn on purpose, before the router: supply areas, their vias, and the USB pair. Back view coordinates (u, y) as in placement.py.
Layers from the back: B.Cu parts | In2.Cu whole GND | In1.Cu 3.3 V, with 0.9 V under the chip and 1.8 V to its regulator | F.Cu buttons, 1.8 V under the chip."""
from placement import W, CU, CY
POURS, TRACKS, VIAS = [], [], []
def area(net, layer, *pts): POURS.append(dict(net=net, layer=layer, points=[[round(W - u, 3), round(y, 3)] for u, y in pts]))
def rect(net, layer, u0, y0, u1, y1): area(net, layer, (u0, y0), (u1, y0), (u1, y1), (u0, y1))
def track(net, layer, w, *pts): TRACKS.append(dict(net=net, layer=layer, width=w, points=[[round(W - u, 3), round(y, 3)] for u, y in pts]))
def via(net, *pts, **k): VIAS.extend(dict(net=net, x=round(W - u, 3), y=round(y, 3), **k) for u, y in pts)
B, F, I1 = 'B.Cu', 'F.Cu', 'In1.Cu'; big = dict(size=.6, drill=.3)
# USB 5 V: from both sides of the socket over the front to the charger and the USB-or-battery part
rect('VBUS', B, 51.2, 7.2, 51.95, 9.1); rect('VBUS', B, 56.05, 7.2, 56.85, 9.1); via('VBUS', (51.55, 8.8), (56.45, 8.8), **big)
area('VBUS', F, (49.2, 8.2), (61.2, 8.2), (61.2, 24.7), (47.6, 24.7), (47.6, 28.6), (45.5, 28.6), (45.5, 22.9), (57, 22.9), (57, 9.9), (52.2, 9.9), (52.2, 14.2), (49.2, 14.2))
rect('VBUS', B, 49.1, 12, 52.45, 17.75); via('VBUS', (49.8, 12.7), (50.7, 12.7), (49.8, 13.6), (50.7, 13.6), **big)
rect('VBUS', B, 55.4, 21.3, 59.1, 23.2); via('VBUS', (57, 22.6), (57.9, 22.75), (58.8, 22.6), **big)
rect('VBUS', B, 45.3, 26.5, 47.9, 29.3); via('VBUS', (46, 26.1 + .35), (46.9, 26.45), **big)
# battery: plug, switch-over transistor, charger
area('BAT+', B, (29.1, 46.4), (44.7, 46.4), (44.7, 31.2), (43.3, 29.8), (43.3, 21.4), (52.6, 21.4), (52.6, 22.95), (44.95, 22.95), (44.95, 29.6), (45.6, 30.4), (47.9, 30.4), (47.9, 32.7), (46.3, 32.9), (46.3, 48.2), (31, 48.2), (31, 50.8), (29.1, 50.8))
# common point, then the switched supply, which runs down the front to the three regulators
area('VIN', B, (49.1, 26.6), (52, 26.6), (52, 27.8), (54, 27.8), (54, 32.7), (49.7, 32.7), (49.7, 34.7), (47.7, 34.7), (47.7, 33.2), (49.1, 32.2))
rect('VSW', B, 53.3, 33.2, 57.8, 35.5); via('VSW', (55.4, 34.4), (56.3, 34.4), (57.2, 34.4), (55.4, 35.2), (56.3, 35.2), (57.2, 35.2), **big)
area('VSW', F, (54.8, 33.5), (65.4, 33.5), (65.4, 51.2), (59.3, 51.2), (59.3, 36.3), (54.8, 36.3))
for y, sw, out in ((38.7, 'SW1', 'VDD_0V9'), (43.5, 'SW2', 'VCC_1V8'), (48.3, 'SW3', 'VCC_3V3')):
    rect('VSW', B, 59.75, y + 1.02, 63.2, y + 2.35); via('VSW', (61.35, y + 2), (62.2, y + 2.05), (63, y + 1.95))
    area(sw, B, (55.5, y - 1.7), (57, y - 1.7), (57, y + 1), (58.6, y + 1), (58.6, y + 1.95), (55.5, y + 1.95))
    area(out, B, (46.7, y - 1.75), (53.9, y - 1.75), (53.9, y + 1.85), (52.5, y + 1.85), (52.5, y + .15), (48.8, y + .15), (48.8, y + 1), (46.7, y + 1))
    via(out, *[(48.4, y + d) for d in (-1.3, -.65, 0)], *[(50.55, y + d) for d in (-1.35, -.7)])
q = lambda dx, dy: (CU + dx, CY + dy)   # from the middle of the chip
# 0.9 V: a square under the chip with cut-outs where 3.3 V comes through, and a wide path to its regulator
def cut(*boxes): return [q(*p) for p in boxes]
area('VDD_0V9', I1, *cut((-5.75, -5.75), (-.4, -5.75), (-.4, -9.1), (1.6, -9.1), (1.6, -5.75), (3.4, -5.75), (3.4, -4.8), (4.4, -4.8), (4.4, -5.75), (5.75, -5.75), (5.75, -2.3), (4.8, -2.3), (4.8, -1.3), (5.75, -1.25), (7.2, -1.25), (7.2, -1.7), (9.6, -1.7), (9.6, .5), (5.75, .5), (5.75, 1.25), (4.8, 1.25), (4.8, 2.25), (5.75, 2.25), (9.5, 4)),
     (46, 37), (51, 37), (51, 40.4), (45, 40.4), *cut((7.5, 6.6), (5.75, 5.75), (4.25, 5.75), (4.25, 4.8), (3.25, 4.8), (3.25, 5.75), (2.4, 5.75), (2.4, 9.1), (.6, 9.1), (.6, 5.75), (-2.7, 5.75), (-2.7, 4.8), (-3.7, 4.8), (-3.7, 5.75), (-5.75, 5.75), (-5.75, 3.8), (-4.8, 3.8), (-4.8, 2.8), (-5.75, 2.8), (-5.75, -1.4), (-4.8, -1.4), (-4.8, -2.4), (-5.75, -2.4)))
rect('VDD_0V9', B, CU - 4.15, CY - 6.5, CU + 2.15, CY - 4.1)   # processor pins 73 to 75 and their capacitors
# 1.8 V: square under the chip on the front, then the inner layer to its regulator
area('VCC_1V8', F, q(-5.75, -5.75), q(5.75, -5.75), q(5.75, 9.4), q(-5.75, 9.4)); area('VCC_1V8', I1, q(1.9, 9.6), q(5.75, 9.6), (41.5, 41.9), (51, 41.9), (51, 45), (39.5, 45), q(1.9, 11.4))
via('VCC_1V8', q(2.5, 10.1), q(3.3, 10.1), q(4.1, 10.1), q(4.9, 10.1)); POURS[-2]['points'][2:3] = [[round(W - u, 3), y] for u, y in (q(5.75, 10.6), q(1.95, 10.6), q(1.95, 9.4))]
# USB pair: 0.2 mm wide, 0.15 mm apart, straight out of pins 18 and 19, then around the chip on the front
track('USB_DM', B, .2, (26.62, 31.275), (23.3, 31.275), (23, 31.1)); via('USB_DM', (23, 31.1)); track('USB_DP', B, .2, (26.62, 31.625), (22.35, 31.625)); via('USB_DP', (22.35, 31.625))
track('USB_DP', F, .2, (22.35, 31.625), (22.35, 30.7), (22.65, 30.4), (22.65, 19.15), (23.35, 18.45), (50.25, 18.45), (50.95, 17.75), (50.95, 15.8), (51.65, 15.1), (53.36, 15.1), (53.65, 14.81)); via('USB_DP', (53.65, 14.81)); track('USB_DP', B, .2, (53.65, 14.81), (53.05, 14.81))
track('USB_DM', F, .2, (23, 31.1), (23, 19.3), (23.5, 18.8), (40, 18.8), (40.4, 19.2), (41.4, 19.2), (41.8, 18.8), (43, 18.8), (43.4, 19.2), (44.4, 19.2), (44.8, 18.8), (50.4, 18.8), (51.3, 17.9), (51.3, 15.95), (51.8, 15.45), (53.9, 15.45), (54.35, 15), (54.35, 14.81)); via('USB_DM', (54.35, 14.81)); track('USB_DM', B, .2, (54.35, 14.81), (54.95, 14.81))
# ground: pin 41 to the pad under the chip, heat vias under the charger
track('GND', B, .15, (CU + 2.625, CY + 4.38), (CU + 2.625, CY + 3)); via('GND', *[(54 + i, 19.6 + j) for i in (-1, 0, 1) for j in (-.6, .6)], **big)
# Ways out of the chip that the router does not find by itself: every supply pin straight to its capacitor. p, t = millimetres along the side, d = distance from the middle
def pin(n): k = (n - 1) % 22; return 'lbrt'[(n - 1) // 22], round((-3.675 + .35 * k) * (1 if n < 45 else -1), 3)
def spot(side, d, p): return q(*{'l': (-d, p), 'r': (d, p), 't': (p, -d), 'b': (p, d)}[side])
def out(n, net, t, d=4.9, *more):
    s, p = pin(n); k = min(abs(t - p), 1.05); track(net, B, .12, spot(s, 4.38, p), spot(s, d, p), spot(s, d + k, p + (k if t > p else -k)), spot(s, 6.1, t))
for n, net, t in ((6, 'VDD_0V9', -3.05), (7, 'VCC_3V3', -1.9), (17, 'USB_1V8', 1.74), (20, 'VCC_3V3', 3.3), (22, 'VCM', 4.4), (23, 'VCC_1V8', -4.3), (27, 'VCC_3V3', -3.2), (34, 'VCC_1V8', -.6), (35, 'VCC_1V8', -.6), (36, 'VDD_0V9', .45), (37, 'ZQ', 1.5), (38, 'VCC_1V8', 2.55), (40, 'VCC_1V8', 2.55),
    (43, 'VCC_3V3', 3.75), (44, 'VDD_0V9', 4.8), (47, 'VCC_1V8', 3.19), (51, 'VCC_3V3', 1.75), (58, 'VDD_0V9', -.75), (59, 'VCC_3V3', -1.8), (66, 'VCC_1V8', -4.6), (72, 'EXTR', 2.8), (88, 'VCC_1V8', -4.9)): out(n, net, t)
track('VCC_3V3', B, .12, q(2.275, -4.38), q(2.275, -4.9), q(2.675, -5.3), q(3.5, -5.3), q(3.9, -5.7), q(3.9, -6.1))   # pin 71 goes around the EXTR resistor
for n in (6, 36, 39, 44, 58): s, p = pin(n); via('VDD_0V9', spot(s, 3.62, p)); track('VDD_0V9', B, .12, spot(s, 4.38, p), spot(s, 3.62, p))   # second way in, between the pins and the ground pad
# 1.8 V: its own area on the inner layer under the middle of the chip, inside the ring of 0.9 V. Signals cannot cut it there
area('VCC_1V8', I1, *cut((-3.95, -3.95), (-3.35, -3.95), (-3.35, -3.32), (3.3, -3.32), (3.3, -3.98), (3.95, -3.98), (3.95, -3.35), (3.32, -3.35), (3.32, 2.65), (3.95, 2.65), (3.95, 3.29), (3.33, 3.29), (3.33, 3.95), (2.8, 3.95), (2.8, 3.32), (.49, 3.32), (.49, 3.95), (-.15, 3.95), (-.15, 3.32), (-3.35, 3.32), (-3.35, 3.95), (-4, 3.95), (-4, 3.3), (-3.32, 3.3), (-3.32, -3.35), (-3.95, -3.35)))
for n in (23, 34, 47, 66, 88): s, p = pin(n); via('VCC_1V8', spot(s, 3.62, p)); track('VCC_1V8', B, .12, spot(s, 4.38, p), spot(s, 3.62, p))
for a, b_ in (((-3.675, -3.62), (-3.1, -3.1)), ((3.62, -3.675), (3.1, -3.1)), ((3.62, 2.975), (3.1, 2.6)), ((3.07, 3.62), (3.07, 3.1)), ((.175, 3.62), (.175, 3.1)), ((-3.675, 3.62), (-3.1, 3.1)), ((-3.1, -3.1), (3.1, -3.1)), ((3.1, -3.1), (3.1, 3.1)), ((3.1, 3.1), (-3.1, 3.1)), ((-3.1, 3.1), (-3.1, -3.1))): track('VCC_1V8', I1, .25, q(*a), q(*b_))   # ring that keeps other vias out
via('VCC_1V8', q(3.07, 3.62)); track('VCC_1V8', F, .4, q(3.07, 3.62), q(3.07, 9.87), q(3.3, 10.1)); track('VCC_1V8', F, .4, q(2.5, 10.1), q(4.9, 10.1))
track('VCC_1V8', F, .25, q(-3.675, 3.62), q(-5.25, 5.2), q(-11.45, 5.2), q(-12, 4.65), q(-12, 2), q(-11.1, 1.1), q(-9.95, 1.1)); via('VCC_1V8', q(-12, 4.65), q(-9.95, 1.1)); track('VCC_1V8', B, .25, q(-12, 4.65), q(-11.4, 4.65)); track('VCC_1V8', B, .25, q(-9.95, 1.1), q(-9.27, 1.1))
# crystal: short, on the parts side only
track('XOUT', B, .12, q(4.38, 3.325), q(4.9, 3.325), q(5.25, 3.68), q(7.1, 3.68), q(7.44, 4.02), q(7.44, 5.4)); track('XOUT', B, .12, q(7.44, 5.4), q(6.95, 5.4), q(6.45, 5.9), q(6.45, 6.19))
track('XIN', B, .12, q(4.38, 3.675), q(4.75, 3.675), q(5.08, 4), q(5.45, 4), q(5.7, 4.25), q(5.7, 6.95), q(5.96, 7.21), q(6.45, 7.21), q(6.95, 7.21), q(8.3, 8.56), q(8.3, 8.7), q(8.3, 10.27))
track('XTAL2', B, .12, q(8.46, 5.4), q(8.9, 5.4), q(10.5, 7), q(12.17, 7))
# battery and switched supply: wide tracks inside their areas, so that no other track can cut them
track('BAT+', B, 1, (30, 49.8), (30, 47.6), (30.3, 47.3), (44.85, 47.3), (45.35, 46.8), (45.35, 31.65), (44.1, 30.4), (44.1, 22.5), (44.5, 22.1), (49.7, 22.1), (52.09, 22.1)); track('BAT+', B, .8, (45.35, 31.6), (47.3, 31.6), (47.3, 32.06))
track('VSW', F, 1, (55.4, 34.8), (60.6, 34.8), (61.6, 35.8), (61.6, 49.5)); track('VBUS', F, 1, (51.55, 9.05), (56.45, 9.05)); track('VBUS', F, 1, (58, 9), (58, 22.8), (57, 23.8), (46.5, 23.8), (46.5, 26.4)); track('VBUS', F, .8, (56.45, 9.05), (58, 9.05)); track('VBUS', F, .8, (50.7, 9.05), (51.55, 9.05)); track('VBUS', F, .8, (50.4, 9.3), (50.4, 13.6)); track('VBUS', B, .8, (50.3, 12.8), (50.3, 16.8), (49.9, 17.2)); track('VBUS', B, .8, (50.3, 16.8), (52.09, 16.8))
QUIET = [[round(W - CU - 11.7, 2), CY + 5.9, round(W - CU - 7.1, 2), CY + 9.8, 'back']]   # crystal
CLASSES = dict(Power=dict(width=.4, nets=['VBUS', 'BAT+', 'VIN', 'VSW']), Speaker=dict(width=.4, nets=['*SPK+', '*SPK-']))
