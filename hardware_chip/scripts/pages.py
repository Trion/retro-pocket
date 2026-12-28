"""Where everything is drawn. Style: ESP-VoCat schematic (overview page, cells with red titles, real wires). Unit 2.54 mm. See pcb_mcp/drawn.py."""
class Page:
    def __init__(s, name, title, paper='A3', link=None): s.d = dict(name=name, title=title, paper=paper, items=[], link=link); s.o = (0, 0)
    def _p(s, a): return [a[0] + s.o[0], a[1] + s.o[1]] if isinstance(a, tuple) else a
    def add(s, *i): s.d['items'].append(list(i))
    def cell(s, x, y, w, h, title, *note): s.o = (x, y); s.add('cell', x, y, w, h, title, *note)
    def part(s, _r, x, y, rot=0, mir=0, **o): s.add("part", _r, x + s.o[0], y + s.o[1], rot, mir, o)
    def h(s, _r, x, y, **o): s.part(_r, x, y, 90, **o)      # lying, pin 1 left
    def wire(s, *p): s.add('wire', *[s._p(a) for a in p])
    def pwr(s, net, x, y, d='up'): s.add('pwr', net, x + s.o[0], y + s.o[1], d)
    def gnd(s, x, y, d='down'): s.add('gnd', x + s.o[0], y + s.o[1], d)
    def flag(s, x, y): s.add('flag', x + s.o[0], y + s.o[1])
    def port(s, net, x, y, d='right', shape='bidirectional'): s.add('port', net, x + s.o[0], y + s.o[1], d, shape)
    def net(s, name, x, y): s.add('net', name, x + s.o[0], y + s.o[1])
    def text(s, x, y, t, size=1.5, col='black'): s.add('text', x + s.o[0], y + s.o[1], size, t, col)
    def bank(s, net, caps, x, y, pitch=5):   # capacitors between a supply line and a ground line
        for i, c in enumerate(caps): s.part(c, x + i * pitch, y + 1.5)
        e = x + (len(caps) - 1) * pitch
        if e > x: s.wire((x, y), (e, y)); s.wire((x, y + 3), (e, y + 3))
        s.pwr(net, x, y); s.gnd(x, y + 3)
def pages(spec):
    P = {p['ref']: p for p in spec['parts']}
    return [overview().d, power().d, chip(P).d, outside().d]
def overview():
    p = Page('overview', 'Overview', 'A4'); box = lambda x, y, w, h, *t: p.add('box', x, y, w, h, *t); red = lambda *q: p.add('line', [list(a) for a in q], 'red', .6, 1); blk = lambda *q: p.add('line', [list(a) for a in q], 'black', .25, 1); t = lambda x, y, s: p.text(x, y, s, 1.5)
    box(6, 11, 12, 6, 'USB-C', 'power and data'); box(6, 26, 12, 6, 'Charger', 'TP4056, 500 mA'); box(6, 41, 12, 6, 'Battery', '3.7 V, protected'); box(24, 11, 12, 6, 'USB or battery', 'Q1, D3'); box(42, 11, 12, 6, 'On/off', 'Q2, slide switch')
    box(42, 23, 14, 5.5, 'Step 1: 0.9 V', 'TLV62569P'); box(42, 34, 14, 5.5, 'Step 2: 1.8 V', 'TLV62569'); box(42, 45, 14, 5.5, 'Step 3: 3.3 V', 'TLV62569'); box(66, 9, 14, 48, 'RV1103G1', 'Cortex-A7', '64 MB inside')
    for y, a, b, n, w in ((9, 'Screen', '1.54 inch ST7789', 'SPI', 16), (17.5, 'microSD card', 'system, games', 'SDMMC', 16), (26, 'Buttons', '11 keys', 'GPIO', 16), (34.5, 'Amplifier', 'PAM8302A', 'DSM', 9), (43, 'Clock', '24 MHz', 'XIN/XOUT', 16), (51.5, 'Service', 'recovery, extra pins', 'ADC, GPIO', 16)):
        box(94, y, w, 5.5, a, b); blk((80, y + 2.75), (94, y + 2.75)); t(81, y + 2, n)
    box(105.5, 34.5, 6, 5.5, 'Speaker'); blk((103, 37.25), (105.5, 37.25))
    red((18, 14), (24, 14)); red((36, 14), (42, 14)); red((12, 17), (12, 26)); red((12, 32), (12, 41)); red((18, 44), (30, 44), (30, 17)); t(18.5, 13.2, 'VBUS'); t(37.5, 13.2, 'VIN'); t(20, 43.2, 'BAT+')
    red((48, 17), (48, 19.5), (38, 19.5), (38, 47.75), (42, 47.75)); red((38, 25.75), (42, 25.75)); red((38, 36.75), (42, 36.75)); t(39, 18.8, 'VSW')
    blk((49, 28.5), (49, 34)); blk((49, 39.5), (49, 45)); t(49.6, 31.3, 'power good'); t(49.6, 42.3, 'delay')
    for y, n in ((25.75, 'VDD_0V9'), (36.75, 'VCC_1V8'), (47.75, 'VCC_3V3')): red((56, y), (66, y)); t(57, y - .8, n)
    blk((12, 11), (12, 6.5), (73, 6.5), (73, 9)); t(38, 5.8, 'USB data'); p.text(6, 53, 'Red = supply. Black = signal.', 1.5); p.text(6, 55, 'The amplifier runs from VSW.', 1.5); return p
def power():
    p = Page('power', 'Power', link=[6, 66, 18, 6]); w = p.wire
    p.cell(4, 4, 54, 46, 'USB-C', 'One socket for charging and data')
    p.part('J1', 8, 22); w('J1.A4', (33, 16)); p.pwr('VBUS', 30, 15); w((30, 15), (30, 16)); p.part('C1', 33, 18.5); w((33, 16), 'C1.1'); p.gnd(33, 20)
    p.part('R2', 21, 20.5); w('J1.B5', 'R2.1'); p.gnd(21, 22); p.part('R1', 26, 20.5); w('J1.A5', 'hv', 'R1.1'); p.gnd(26, 22); p.net('CC1', 15, 18); p.net('CC2', 15, 19)
    p.gnd(8, 31); p.gnd(5, 31); w('J1.A7', (17, 21), (17, 35), (24, 35)); w('J1.B7', (17, 22)); w('J1.A6', (16, 23), (16, 36), (24, 36)); w('J1.B6', (16, 24)); p.net('USB_C_N', 18, 35); p.net('USB_C_P', 18, 36); p.net('USB_C_N', 28.5, 35); p.net('USB_C_P', 28.5, 36)
    p.part('U1', 26, 35, ref=[1.4, -2.8], val=[1.4, -2]); p.pwr('VBUS', 26, 33); p.gnd(26, 38); p.h('R4', 35.5, 35); p.h('R3', 35.5, 38); w('U1.6', 'R4.1'); w('U1.4', (31, 36), (31, 38), 'R3.1'); w('R4.2', (40, 35)); w('R3.2', (40, 38)); p.port('USB_DM', 40, 35); p.port('USB_DP', 40, 38)
    p.cell(58, 4, 54, 46, 'CHARGER', '500 mA. Red = charging, green = full', 'The battery must have its own protection circuit')
    p.part('U2', 24, 21, ref=[-3, 4.7], val=[.6, 4.7]); w('U2.4', (24, 14), (18, 14), (18, 19), 'U2.8'); p.pwr('VBUS', 21, 13); w((21, 13), (21, 14)); w('U2.9', (23, 27), (24, 27), 'U2.3'); p.gnd(24, 27)
    w('U2.5', (41, 19)); p.pwr('BAT+', 33, 18); w((33, 18), (33, 19)); p.part('C2', 37, 21.5); w((37, 19), 'C2.1'); p.gnd(37, 23); p.part('J2', 44, 19, val=[-.5, 2.1]); w((41, 19), 'J2.1'); w('J2.2', (41, 20), (41, 23)); p.gnd(41, 23)
    p.part('R5', 29, 24.5); w('U2.2', (29, 22), 'R5.1'); p.gnd(29, 26); w('U2.1', (33, 21), (33, 26)); p.gnd(33, 26); w('U2.7', (13, 21)); p.net('CHRG', 14, 21); w('U2.6', (13, 22)); p.net('FULL', 14, 22)
    for y, r, d, n in ((35, 'R6', 'D1', 'CHRG'), (40, 'R7', 'D2', 'FULL')): p.h(r, 17.5, y); p.part(d, 24.5, y); w((11, y), f'{r}.1'); p.net(n, 12, y); w(f'{r}.2', f'{d}.1'); w(f'{d}.2', (30, y))
    w((30, 34), (30, 40)); p.pwr('VBUS', 30, 34)
    p.cell(112, 4, 49, 46, 'USB OR BATTERY, ON/OFF', 'With USB in, Q1 is off and the console runs from USB')
    p.part('Q1', 17, 16, 90, ref=[-1.6, -3.1], val=[-1.6, -2.25]); p.pwr('BAT+', 9, 14); w((9, 14), (9, 15), 'Q1.3'); w('Q1.2', (41, 15)); w('Q1.1', (17, 22)); p.pwr('VBUS', 9, 21); w((9, 21), (9, 22), (20, 22))
    p.part('D3', 21.5, 22, 180); w((20, 22), 'D3.2'); w('D3.1', (25, 22), (25, 15)); p.pwr('VIN', 25, 14); w((25, 14), (25, 15)); p.part('R8', 13, 24.5); w((13, 22), 'R8.1'); p.gnd(13, 26)
    p.part('C3', 29, 17.5); w((29, 15), 'C3.1'); p.gnd(29, 19); p.part('R9', 33, 17.5); w((33, 15), 'R9.1'); p.part('C4', 37, 17.5); w((37, 15), 'C4.1'); w('R9.2', (33, 21), (43, 21)); w('C4.2', (37, 21)); p.net('PGATE', 38.5, 21)
    p.part('Q2', 43, 16, 90, 1, ref=[-2.4, -3.1], val=[-2.4, -2.25]); w((41, 15), 'Q2.2'); w('Q2.1', (43, 21)); w('Q2.3', (46.5, 15)); p.pwr('VSW', 46.5, 14); w((46.5, 14), (46.5, 15))
    p.part('R10', 41, 24.5); w((41, 21), 'R10.1'); p.part('SW12', 37, 30, ref=[-1.25, -3], val=[-1.25, -2.2]); w('R10.2', (41, 31), 'SW12.3'); w('SW12.2', (33, 30), (33, 32)); p.gnd(33, 32); p.text(20, 36, 'Switch closed to 3 = on. It carries only the gate current')
    def buck(x, u, l, cin, rt, rb, couts, sw, out, title, *note):
        p.cell(x, 50, *((53, 49) if x == 4 else (52, 49)), title, *note); p.part(u, 18, 18); w(f'{u}.4', (6, 17)); p.pwr('VSW', 6, 16); w((6, 16), (6, 17)); p.part(cin, 6, 19.5); w((6, 17), f'{cin}.1'); p.gnd(6, 21); p.gnd(18, 21)
        p.h(l, 27, 17); w(f'{u}.3', f'{l}.1'); p.net(sw, 22, 17); w(f'{l}.2', (45, 17)); p.pwr(out, 45, 16); w((45, 16), (45, 17)); p.part(rt, 32, 19.5); w((32, 17), f'{rt}.1'); p.part(rb, 32, 25.5); w(f'{rt}.2', f'{rb}.1'); p.gnd(32, 27)
        fb = '6' if u == 'U3' else '5'; w(f'{u}.{fb}', (24, 18), (24, 22.5), (32, 22.5)); p.net('FB' + sw[-1], 27, 22.5)
        for i, c in enumerate(couts): p.part(c, 37 + 4.5 * i, 19.5); w((37 + 4.5 * i, 17), f'{c}.1'); p.gnd(37 + 4.5 * i, 21)
    buck(4, 'U3', 'L1', 'C5', 'R11', 'R12', ('C6', 'C7'), 'SW1', 'VDD_0V9', 'STEP 1: 0.9 V', 'Vout = 0.6 x (1 + R11/R12) = 0.900 V, 2 A', 'For the processor and logic'); w('U3.1', (13, 18), (13, 17)); w('U3.5', (22, 19), (22, 33), (30, 33))
    p.part('R13', 14, 30.5); p.pwr('VSW', 14, 29); w('R13.2', (14, 33), (22, 33)); p.part('C8', 19, 35.5); w((19, 33), 'C8.1'); p.gnd(19, 37); p.net('PG_0V9', 25, 33); p.text(8, 41, 'PG rises when 0.9 V is good. R13 and C8 then start step 2 after 2 to 10 ms')
    buck(57, 'U4', 'L2', 'C9', 'R14', 'R15', ('C10',), 'SW2', 'VCC_1V8', 'STEP 2: 1.8 V', 'Vout = 0.6 x (1 + R14/R15) = 1.800 V', 'For the memory in the chip and all 1.8 V pins'); w('U4.1', (10, 18)); p.net('PG_0V9', 10.5, 18)
    buck(109, 'U6', 'L3', 'C12', 'R17', 'R18', ('C13',), 'SW3', 'VCC_3V3', 'STEP 3: 3.3 V', 'Vout = 0.6 x (1 + R17/R18) = 3.327 V', 'For the pins, SD card and screen'); w('U6.1', (10, 18)); p.net('EN_3V3', 10.5, 18)
    p.part('R16', 10, 31.5); p.pwr('VCC_1V8', 10, 30); w('R16.2', (10, 34), (22, 34)); p.part('C11', 14, 36.5); w((14, 34), 'C11.1'); p.gnd(14, 38); p.net('EN_3V3', 17, 34); p.text(4, 42, '1.8 V starts step 3 after 2.5 to 11 ms')
    p.part('R19', 38, 31.5); p.pwr('VCC_3V3', 38, 30); p.part('D4', 38, 36.5, 90); w('R19.2', 'D4.2'); p.gnd(38, 38); p.text(30, 42, 'Below 3.4 V battery this supply falls:'); p.text(30, 43.2, 'the software must switch off before')
    p.cell(4, 99, 50, 14, 'SUPPLY MARKS')
    for i, n in enumerate(('VBUS', 'VIN', 'VSW', 'GND', 'VDD_0V9', 'VCC_1V8', 'VCC_3V3')):
        x = 4 + i * 6.5; p.flag(x, 9); w((x, 9), (x + 2.5, 9)); p.gnd(x + 2.5, 9) if n == 'GND' else p.pwr(n, x + 2.5, 9, 'down')
    p.cell(54, 99, 32, 14, 'TEST PADS')
    for i, (r, n) in enumerate((('TP4', 'VDD_0V9'), ('TP5', 'VCC_1V8'), ('TP6', 'VCC_3V3'))): p.part(r, 5 + i * 8, 8, ref=[.8, -1.3], val=[.8, -.4]); w(f'{r}.1', (5 + i * 8, 9)); p.pwr(n, 5 + i * 8, 9, 'down')
    p.cell(86, 99, 31, 14, 'SCREW HOLES')
    for i in range(4): p.part(f'H{i + 1}', 4 + i * 7, 8, ref=[.9, -.4], val=[.9, .5]); p.gnd(4 + i * 7, 9)
    return p
def chip(P):
    p = Page('processor', 'RV1103G1 processor', link=[28, 66, 18, 6]); w = p.wire; mark = {}
    for r, q in P.items():
        if r[0] == 'C' and q.get('note') and q['nets']['2'] == 'GND': mark.setdefault(q['nets']['1'], []).append(r)
    p.cell(4, 4, 48, 38, '0.9 V CAPACITORS', 'Placed at the chip pin written below each one'); c = mark['VDD_0V9']; p.bank('VDD_0V9', c[:8], 5, 11); p.bank('VDD_0V9', c[8:], 5, 25)
    p.cell(4, 42, 48, 38, '1.8 V CAPACITORS'); c = mark['VCC_1V8']; p.bank('VCC_1V8', c[:6], 5, 10, 6); p.bank('VCC_1V8', c[6:], 5, 24, 6)
    p.cell(4, 80, 48, 33, '3.3 V CAPACITORS'); p.bank('VCC_3V3', mark['VCC_3V3'], 5, 12, 6)
    p.cell(52, 4, 58, 109, 'RV1103G1', 'Same chip pins as on the Luckfox Pico, so the emulator stays the same'); X, Y = 25, 56; L, R = X - 14, X + 14; p.part('U5', X, Y)
    for net, a, b in (('VDD_0V9', -27, -20), ('VCC_1V8', -18, -16), ('VCC_1V8', -13, -10), ('VCC_3V3', -6, 0)):
        for y in range(a, b + 1): w((L, Y + y), (L - 2, Y + y))
        w((L - 2, Y + a), (L - 2, Y + b)); m = Y + (a + b) // 2; w((L - 2, m), (L - 3, m)); p.pwr(net, L - 3, m, 'left')
    w((L, Y - 8), (L - 3, Y - 8)); p.pwr('VCC_1V8', L - 3, Y - 8, 'left'); w((L, Y + 2), (L - 2, Y + 2), (L - 2, Y + 3)); w((L, Y + 3), (L - 3, Y + 3)); p.gnd(L - 3, Y + 3, 'left')
    for n, y in (('ZQ', -15), ('USB_1V8', -9), ('XOUT', 5), ('XIN', 6), ('LINEOUT', 11), ('VCM', 12)): w((L, Y + y), (L - 5, Y + y)); p.net(n, L - 4.5, Y + y)
    for n, y in (('USB_DP', 8), ('USB_DM', 9)): w((L, Y + y), (L - 2, Y + y)); p.port(n, L - 2, Y + y, 'left')
    for n, y in (('SD_CMD', -26), ('SD_D0', -25), ('SD_D1', -24), ('SD_D2', -23), ('SD_D3', -22), ('LCD_SCL', -19), ('LCD_SDA', -18), ('LCD_RST', -17), ('LCD_CS', -16), ('VOL_UP', -14), ('VOL_DN', -13), ('AMP_EN', -12), ('UP', -11), ('DSM_N', -10), ('DSM_P', -9), ('A', -8), ('MENU', -7), ('LCD_BL', -5), ('LCD_DC', -4), ('BAT_ADC', 7)):
        w((R, Y + y), (R + 7, Y + y)); p.port(n, R + 7, Y + y, 'right', 'input' if n in ('VOL_UP', 'VOL_DN', 'UP', 'A', 'MENU', 'BAT_ADC') else 'bidirectional' if n[:4] in ('SD_C', 'SD_D') else 'output')
    for i, n in enumerate(('GPIO3_C5', 'GPIO3_C6', 'GPIO3_C7', 'GPIO3_D0')): w((R, Y + 11 + i), (R + 7, Y + 11 + i)); p.port(n, R + 7, Y + 11 + i, 'right')
    w((L, Y + 21), (L - 2, Y + 21), (L - 2, Y + 22.5), (L - 5, Y + 22.5)); p.net('EXTR', L - 4.5, Y + 22.5)
    for n, y in (('ETH_RX-', 17), ('ETH_RX+', 18), ('ETH_TX-', 19), ('ETH_TX+', 20)): w((L, Y + y), (L - 2, Y + y)); p.port(n, L - 2, Y + y, 'left')
    p.h('R25', R + 3.5, Y - 27, line='above'); w((R, Y - 27), 'R25.1'); w('R25.2', (R + 7, Y - 27)); p.port('SD_CLK', R + 7, Y - 27, 'right', 'output'); p.h('R26', R + 3.5, Y - 21, line='below'); w((R, Y - 21), 'R26.1'); w('R26.2', (R + 6, Y - 21)); p.gnd(R + 6, Y - 21, 'right')
    for n, y in (('TX_R', -3), ('RX_R', -2), ('F_B', 0), ('F_LEFT', 1), ('F_START', 2), ('F_RIGHT', 3), ('F_SELECT', 4), ('F_DOWN', 5), ('RECOVERY', 8)): w((R, Y + y), (R + 6, Y + y)); p.net(n, R + 1, Y + y)
    p.text(2, 90, 'SD_DET (pin 8) is always low = card in. High at power-on would turn the card off'); p.text(2, 91.5, 'Not used: microphones, camera pins 1 and 76 to 87 (1.8 V only)')
    p.cell(110, 4, 51, 26, 'CLOCK')
    p.part('Y1', 24.5, 14, ref=[-2.2, -2.4], val=[-.4, -2.4]); w((8, 14), 'Y1.1'); p.net('XIN', 9, 14); w('Y1.3', (34, 14)); p.gnd(24.5, 16); p.part('R23', 35.5, 14, 270); w('R23.1', (45, 14)); p.net('XOUT', 41.5, 14); p.h('R24', 24.5, 8, line='below'); w((17, 14), (17, 8), 'R24.1'); w('R24.2', (40, 8), (40, 14))
    p.part('C49', 17, 16.5); w((17, 14), 'C49.1'); p.gnd(17, 18); p.part('C50', 31, 16.5); w((31, 14), 'C50.1'); p.gnd(31, 18); p.net('XTAL2', 27, 14); p.text(4, 23.5, '27 pF fits the 18 pF crystal')
    p.cell(110, 30, 51, 24, 'REFERENCES')
    for r, n, x in (('R21', 'ZQ', 6), ('R22', 'EXTR', 15), ('C48', 'VCM', 24)): p.part(r, x, 12.5); w((x - 2.5, 10), (x, 10), f'{r}.1'); p.net(n, x - 2.5, 10); p.gnd(x, 14)
    p.h('R20', 35, 10); p.pwr('VCC_1V8', 32, 9); w((32, 9), (32, 10), 'R20.1'); w('R20.2', (47, 10)); p.net('USB_1V8', 41.5, 10); p.part('C47', 40, 12.5); w((40, 10), 'C47.1'); p.gnd(40, 14); p.flag(47, 10)
    p.cell(110, 54, 51, 23, 'BUTTONS ON FLASH PINS', '1k: the chip may drive these pins while it starts')
    for i, (r, n) in enumerate((('R38', 'LEFT'), ('R39', 'B'), ('R40', 'DOWN'), ('R41', 'SELECT'), ('R42', 'RIGHT'), ('R43', 'START'))): x, y = 3 + 24 * (i // 3), 9 + 4.5 * (i % 3); p.part(r, x + 7.5, y, 270); w((x, y), f'{r}.2'); p.net('F_' + n, x + .5, y); w(f'{r}.1', (x + 12, y)); p.port(n, x + 12, y, 'right', 'input')
    p.cell(110, 77, 51, 22, 'RECOVERY AND DEBUG')
    p.part('R27', 5, 8.5); p.pwr('VCC_1V8', 5, 7); w('R27.2', (5, 11), (12, 11)); p.part('C53', 5, 13.5); w((5, 11), 'C53.1'); p.gnd(5, 15); p.net('RECOVERY', 6, 11); p.h('R28', 13.5, 11); p.part('SW13', 18.5, 11, ref=[-1.5, 1.2], val=[-1.5, 2.1]); w('R28.2', 'SW13.1'); w('SW13.2', (22, 11), (22, 13)); p.gnd(22, 13); p.text(2, 19.5, 'Hold and switch on: programming over USB')
    for y, r, n, tp in ((7, 'R29', 'TX_R', 'TP1'), (12, 'R30', 'RX_R', 'TP2')): p.h(r, 32.5, y); w((27, y), f'{r}.1'); p.net(n, 27.5, y); w(f'{r}.2', (37, y)); p.part(tp, 37, y, ref=[.8, -1.3], val=[.8, -.4])
    w((27, 17), (33, 17)); p.net('LINEOUT', 27.5, 17); p.part('TP7', 33, 17, ref=[.8, -1.3], val=[.8, -.4]); p.part('TP3', 45, 12, ref=[.8, -1.3], val=[.8, -.4]); p.gnd(45, 12); p.text(36, 19.5, '115200 baud, 3.3 V'); return p
def outside():
    p = Page('outside', 'Screen, card, sound, buttons', link=[50, 66, 18, 6]); w = p.wire
    p.cell(4, 4, 58, 38, 'SD CARD', 'Holds the system and the games')
    p.part('J3', 36, 21); p.bank('VCC_3V3', ('C51', 'C52'), 9, 10, 6); w((15, 10), (25, 10), (25, 20), 'J3.4')
    for n, q in (('SD_D2', 1), ('SD_D3', 2), ('SD_CMD', 3), ('SD_CLK', 5), ('SD_D0', 7), ('SD_D1', 8)): y = 17 + q - 1; w((20, y), f'J3.{q}'); p.port(n, 20, y, 'left', 'input' if n == 'SD_CLK' else 'bidirectional')
    w('J3.6', (26, 22), (26, 29)); p.gnd(26, 29); w('J3.SH', (45, 26), (45, 28)); p.gnd(45, 28)
    p.cell(62, 4, 54, 38, 'SCREEN', '1.54 inch ST7789 module')
    p.part('J4', 38, 17, val=[-.5, 5.1]); p.bank('VCC_3V3', ('C54', 'C55'), 6, 11, 6); w('J4.1', (33, 14)); p.gnd(33, 14, 'left'); w('J4.2', (33, 15)); p.pwr('VCC_3V3', 33, 15, 'left')
    for i, n in enumerate(('LCD_SCL', 'LCD_SDA', 'LCD_RST', 'LCD_DC', 'LCD_CS', 'LCD_BL'), 3): y = 13 + i; w((33, y), f'J4.{i}'); p.port(n, 33, y, 'left', 'input')
    p.cell(116, 4, 45, 38, 'BATTERY LEVEL', 'BAT_ADC = VSW x 10 / 32, at most 1.5 V')
    p.part('R31', 14, 13.5); p.pwr('VSW', 14, 12); w('R31.2', (14, 16), (26, 16)); p.part('R32', 14, 18.5); w((14, 16), 'R32.1'); p.gnd(14, 20); p.part('C56', 20, 18.5); w((20, 16), 'C56.1'); p.gnd(20, 20); p.port('BAT_ADC', 26, 16, 'right', 'output')
    p.cell(4, 42, 84, 57, 'SOUND', 'Two chip outputs in opposite phase, a filter, then the amplifier')
    for y, d, r, c, k, q, a, b in ((14, 'DSM_P', 'R33', 'C57', 'C58', 'R34', 'AP', 'BP'), (25, 'DSM_N', 'R35', 'C59', 'C60', 'R36', 'AN', 'BN')):
        p.port(d, 9, y, 'left', 'input'); p.h(r, 12.5, y); w((9, y), f'{r}.1'); w(f'{r}.2', (21, y)); p.h(k, 22.5, y); p.part(c, 17, y + 2.5); w((17, y), f'{c}.1'); p.gnd(17, y + 4); p.h(q, 30.5, y); w(f'{k}.2', f'{q}.1'); p.net(a, 18.5, y); p.net(b, 25.5, y)
    p.part('U7', 48, 25, ref=[-3, -3.5], val=[.8, 3.7]); w('R34.2', (38, 14), (38, 23), 'U7.3'); w('R36.2', 'U7.4'); p.port('AMP_EN', 32, 33, 'left', 'input'); w((32, 33), (42, 33), (42, 27), 'U7.1'); p.part('R37', 37, 35.5); w((37, 33), 'R37.1'); p.gnd(37, 37); p.text(41, 36.5, 'R37 keeps the amplifier off until the software starts')
    p.pwr('VSW', 48, 11); w((48, 11), (48, 12), 'U7.6'); w((48, 12), (62, 12)); p.gnd(48, 29)
    for c, x in (('C61', 55), ('C62', 62)): p.part(c, x, 14.5); w((x, 12), f'{c}.1'); p.gnd(x, 16)
    p.part('J5', 68, 23, val=[-.5, 2.2]); w('U7.5', 'J5.1'); w('U7.8', (62, 25), (62, 24), 'J5.2'); p.net('SPK+', 54, 23); p.net('SPK-', 54, 25)
    p.cell(88, 42, 73, 57, 'BUTTONS', 'Pull-ups are inside the chip')
    for i, n in enumerate(('UP', 'DOWN', 'LEFT', 'RIGHT', 'A', 'B', 'SELECT', 'START', 'VOL_UP', 'VOL_DN', 'MENU')):
        x, y = 9 + 24 * (i // 4), 13 + 11 * (i % 4); r = f'SW{i + 1}'; p.part(r, x + 4, y, ref=[-1, 1], val=[-1, 1.9]); p.port(n, x, y, 'left', 'output'); w((x, y), f'{r}.1'); w(f'{r}.2', (x + 8, y), (x + 8, y + 1)); p.gnd(x + 8, y + 1)
    p.cell(4, 99, 84, 14, 'EXTRA PINS', 'Left column 3.3 V, shared with the volume buttons.  Right column 1.8 V only: 3.3 V can destroy these chip pins')
    p.part('J6', 40, 9, ref=[-1, -3.4], val=[.6, -3.4])
    for i, c in enumerate(('GPIO3_D0', 'GPIO3_C7', 'GPIO3_C6', 'GPIO3_C5'), 1): w(f'J6.{2 * i + 2}', (48, 7 + i)); p.port(c, 48, 7 + i, 'right')
    for i, a in enumerate(('VOL_DN', 'VOL_UP'), 3): w((32, 7 + i), f'J6.{2 * i + 1}'); p.port(a, 32, 7 + i, 'left')
    w((34, 7), 'J6.1'); p.pwr('VSW', 34, 7, 'left'); w((36, 8), 'J6.3'); p.gnd(36, 8, 'left'); w((34, 9), 'J6.5'); p.pwr('VCC_3V3', 34, 9, 'left'); w('J6.2', (46, 7)); p.pwr('VCC_1V8', 46, 7, 'right')
    p.cell(88, 99, 30, 14, 'ETHERNET', 'Pads only. Needs a LAN transformer'); p.part('J7', 21, 10, ref=[1.2, -.8], val=[1.2, .1])
    for i, n in enumerate(('ETH_RX-', 'ETH_RX+', None, 'ETH_TX-', 'ETH_TX+'), 1):
        w((14 if n else 17, 7 + i), f'J7.{i}'); p.port(n, 14, 7 + i, 'left') if n else p.gnd(17, 7 + i, 'left')
    return p
