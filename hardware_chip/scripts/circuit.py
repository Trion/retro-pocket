"""The whole circuit of the RV1103 chip board as one description for pcb_mcp. usage: python -X utf8 circuit.py [--board] [--replace]"""
import json, os, sys, collections
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(D + '/../../..'); G = 'GND'
parts, groups, cnt = [], [], collections.Counter()
def group(title, *note, height=110): groups.append(dict(title=title, note=list(note), height=height))
def add(ref, id, nets, **k): parts.append(dict(ref=ref, **(dict(id=id) if id else {}), nets={str(a): b for a, b in nets.items()}, group=groups[-1]['title'], **k)); return ref
def two(id, a, b, **k): L = id[0].upper(); cnt[L] += 1; return add(f'{L}{cnt[L]}', id, {1: a, 2: b}, **k)
def tp(ref, net): add(ref, None, {1: net}, symbol='Connector:TestPoint', footprint='TestPoint:TestPoint_Pad_D1.0mm', value=net)
cap = lambda net, *ids: [two(i, net, G) for i in ids]
u22, u10b, u10, u4, u1, n100 = 'c0603-22uF', 'c-10uF', 'c0402-10uF', 'c0402-4.7uF', 'c0402-1uF', 'c0402-100nF'

group('1. USB-C: charging and data', 'One socket for both. ESD part next to the socket.')
add('J1', 'usb-c-16p-hro', {**{k: 'VBUS' for k in ('A4', 'A9', 'B4', 'B9')}, **{k: G for k in ('A1', 'A12', 'B1', 'B12', 'SH')}, 'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_C_P', 'B6': 'USB_C_P', 'A7': 'USB_C_N', 'B7': 'USB_C_N', 'A8': None, 'B8': None})
add('U1', 'usblc6', {1: 'USB_C_N', 6: 'USB_C_N', 3: 'USB_C_P', 4: 'USB_C_P', 2: G, 5: 'VBUS'})
two('r0402-5.1k', 'CC1', G); two('r0402-5.1k', 'CC2', G); two('r0402-2.2', 'USB_C_P', 'USB_DP'); two('r0402-2.2', 'USB_C_N', 'USB_DM'); cap('VBUS', u10b)
group('2. Charger 500 mA', 'Red = charging, green = full.', 'Battery MUST have its own protection circuit.')
add('U2', 'tp4056', {1: G, 2: 'PROG', 3: G, 4: 'VBUS', 5: 'BAT+', 6: 'FULL', 7: 'CHRG', 8: 'VBUS', 9: G})
add('J2', 'jst-ph-2', {1: 'BAT+', 2: G}, value='BATTERY 3.7 V'); two('r0603-2.4k', 'PROG', G); cap('BAT+', u10b); two('r0402-1k', 'CHRG', 'LEDR'); two('r0402-1k', 'FULL', 'LEDG')
add('D1', 'led-red', {1: 'LEDR', 2: 'VBUS'}, value='RED'); add('D2', 'led-green', {1: 'LEDG', 2: 'VBUS'}, value='GREEN')
group('3. USB or battery, on/off', 'Same circuit as rev D.')
add('Q1', 'ao3401a', {1: 'VBUS', 2: 'VIN', 3: 'BAT+'}); add('Q2', 'ao3401a', {1: 'PGATE', 2: 'VIN', 3: 'VSW'})
add('SW12', 'slide-msk12c02', {1: None, 2: G, 3: 'SWON'}, value='POWER'); add('D3', 'ss34', {1: 'VIN', 2: 'VBUS'}, value='SS34')
two('r0402-10k', 'VBUS', G); cap('VIN', u10b); two('r0402-100k', 'VIN', 'PGATE'); two(n100, 'VIN', 'PGATE'); two('r0402-10k', 'PGATE', 'SWON')
group('4. Supply step 1: 0.9 V (0.6 x (1 + 100k/200k))', 'Chip logic and processor, 2 A. PG goes high when 0.9 V is good and starts step 2.')
add('U3', 'tlv62569p', {1: 'VSW', 2: G, 3: 'SW1', 4: 'VSW', 5: 'PG_0V9', 6: 'FB1'}); add('L1', 'ind-2u2-4020', {1: 'SW1', 2: 'VDD_0V9'}, value='2.2uH')
cap('VSW', u10b); two('r0402-100k', 'VDD_0V9', 'FB1'); two('r0402-200k', 'FB1', G); cap('VDD_0V9', u22, u22); two('r0402-22k', 'VSW', 'PG_0V9'); cap('PG_0V9', u1)
group('5. Supply step 2: 1.8 V (0.6 x (1 + 200k/100k))', 'Memory inside the chip and all 1.8 V pins. Starts 2 to 10 ms after step 1.')
add('U4', 'tlv62569', {1: 'PG_0V9', 2: G, 3: 'SW2', 4: 'VSW', 5: 'FB2'}); add('L2', 'ind-2u2-4020', {1: 'SW2', 2: 'VCC_1V8'}, value='2.2uH')
cap('VSW', u10b); two('r0402-200k', 'VCC_1V8', 'FB2'); two('r0402-100k', 'FB2', G); cap('VCC_1V8', u22); two('r0402-10k', 'VCC_1V8', 'EN_3V3'); cap('EN_3V3', u1)
group('6. Supply step 3: 3.3 V (0.6 x (1 + 100k/22k))', 'Pins, SD card, screen. Starts 2.5 to 11 ms after 1.8 V.', 'Falls with the battery below about 3.4 V: software must switch off before.')
add('U6', 'tlv62569', {1: 'EN_3V3', 2: G, 3: 'SW3', 4: 'VSW', 5: 'FB3'}); add('L3', 'ind-2u2-4020', {1: 'SW3', 2: 'VCC_3V3'}, value='2.2uH')
cap('VSW', u10b); two('r0402-100k', 'VCC_3V3', 'FB3'); two('r0402-22k', 'FB3', G); cap('VCC_3V3', u22); two('r0402-1k', 'VCC_3V3', 'LEDP'); add('D4', 'led-green', {1: G, 2: 'LEDP'}, value='ON')

SIG = {53: 'UP', 52: 'AMP_EN', 60: 'VOL_UP', 61: 'VOL_DN', 55: 'DSM_P', 54: 'DSM_N', 48: 'LCD_DC', 65: 'LCD_CS', 64: 'LCD_SCL', 63: 'LCD_SDA', 62: 'LCD_RST', 42: 'LCD_BL', 57: 'MENU', 56: 'A',
       33: 'F_LEFT', 32: 'F_B', 28: 'F_DOWN', 31: 'F_SELECT', 30: 'F_RIGHT', 29: 'F_START', 15: 'BAT_ADC', 16: 'RECOVERY', 11: 'SD_CLK_R', 12: 'SD_CMD', 10: 'SD_D0', 9: 'SD_D1', 14: 'SD_D2', 13: 'SD_D3', 8: 'SD_DET',
       18: 'USB_DM', 19: 'USB_DP', 49: 'TX_R', 50: 'RX_R', 45: 'XIN', 46: 'XOUT', 21: 'LINEOUT', 22: 'VCM', 37: 'ZQ', 72: 'EXTR', 17: 'USB_1V8',
       2: 'GPIO3_C5', 3: 'GPIO3_C6', 4: 'GPIO3_C7', 5: 'GPIO3_D0',   # spare pins on the header J6, 1.8 V only
       67: 'ETH_RX-', 68: 'ETH_RX+', 69: 'ETH_TX-', 70: 'ETH_TX+'}   # Ethernet, on the pads J7
RAIL = {'VDD_0V9': 'VDD_0V9', 'VCC_1V8': 'VCC_1V8', 'VCC_DDR 1.8 V': 'VCC_1V8', 'VCC_3V3': 'VCC_3V3', 'GND': G}
rows = json.load(open(ROOT + '/ai_badge/pcb_knowledge/library/rv1103_pins.json', encoding='utf8'))
group('7. RV1103G1: processor with 64 MB memory', 'Signals sit on the same chip pins as in rev D, so the emulator stays the same.', 'Not used: camera (1.8 V only pins 1, 76-87), microphones.', height=280)
add('U5', 'rv1103g1', {r['pin']: SIG.get(r['pin']) or RAIL.get(r['supply']) for r in rows})
group('8. Capacitors at the chip', 'Placed at the pin named in each line, not in one corner.', '0.9 V: 74 | 6 36 39 44 58 73 75    1.8 V: 34 35 40 | 38 | 23 | 17 47 66 88    3.3 V: 7 20 27 43 51 59 71', height=130)
def dec(net, *pairs): [two(i, net, G, note=n) for i, n in pairs]
dec('VDD_0V9', (u10, 'pin 74'), (u1, 'pin 74'), (n100, 'pin 74'), (u10, 'left'), (u10, 'right'), (u10, 'top'), (u1, 'left'), (u1, 'top'), *[(n100, f'pin {p}') for p in (6, 36, 39, 44, 58, 73, 75)])
dec('VCC_1V8', (u10, 'pin 34'), (u10, 'pin 40'), (u1, 'pin 35'), (n100, 'pin 35'), (u1, 'pin 38'), (n100, 'pin 38'), (u10, 'pin 23'), (n100, 'pin 23'), (n100, 'pin 47'), (n100, 'pin 66'), (n100, 'pin 88'))
dec('VCC_3V3', *[(n100, f'pin {p}') for p in (7, 20, 27, 43, 51, 59, 71)])
two('r0402-1', 'VCC_1V8', 'USB_1V8', note='pin 17'); dec('USB_1V8', (n100, 'pin 17')); dec('VCM', (u4, 'pin 22')); two('r0402-240', 'ZQ', G, note='pin 37'); two('r0402-6.04k', 'EXTR', G, note='pin 72')
group('9. 24 MHz clock', '27 pF fits the 18 pF crystal.')
add('Y1', 'xtal-24m-3225', {1: 'XIN', 2: G, 3: 'XTAL2', 4: G}, value='24 MHz'); two('r0402-22', 'XOUT', 'XTAL2'); two('r0402-1m', 'XIN', 'XOUT'); cap('XIN', 'c0402-27pF'); cap('XTAL2', 'c0402-27pF')
group('10. microSD card (system and games)', 'SD_DET is always low = card in. High at power-on would turn the card off.')
add('J3', 'microsd-dm3at', {1: 'SD_D2', 2: 'SD_D3', 3: 'SD_CMD', 4: 'VCC_3V3', 5: 'SD_CLK', 6: G, 7: 'SD_D0', 8: 'SD_D1', 9: None, 10: None, 'SH': G}, value='microSD')
two('r0402-22', 'SD_CLK_R', 'SD_CLK'); two('r0402-100', 'SD_DET', G); cap('VCC_3V3', u10b, n100)
group('11. Recovery, debug and test pads', 'Hold RECOVERY and switch on: programming over USB. Pads: 115200 baud, 3.3 V.')
add('SW13', 'tactile-ts1187', {1: 'REC_SW', 2: G}, value='RECOVERY'); two('r0402-10k', 'VCC_1V8', 'RECOVERY'); two('c0402-1nF', 'RECOVERY', G); two('r0402-100', 'RECOVERY', 'REC_SW')
two('r0402-100', 'TX_R', 'DBG_TX'); two('r0402-100', 'RX_R', 'DBG_RX')
for i, n in enumerate(('DBG_TX', 'DBG_RX', G, 'VDD_0V9', 'VCC_1V8', 'VCC_3V3', 'LINEOUT'), 1): tp(f'TP{i}', n)
group('12. Screen and battery level', '1.54 inch ST7789 module. Battery level: VSW x 10/32, at most 1.5 V.')
add('J4', None, {1: G, 2: 'VCC_3V3', 3: 'LCD_SCL', 4: 'LCD_SDA', 5: 'LCD_RST', 6: 'LCD_DC', 7: 'LCD_CS', 8: 'LCD_BL'}, symbol='Connector_Generic:Conn_01x08', footprint='retro_pocket:Screen_1.54_ST7789', value='SCREEN', lcsc='C42431840')
cap('VCC_3V3', u10b, n100); two('r0402-22k', 'VSW', 'BAT_ADC'); two('r0402-10k', 'BAT_ADC', G); cap('BAT_ADC', n100)
group('13. Sound', 'Filter as in rev D. Amplifier now runs from the battery side, no 5 V. LINEOUT is only a test pad.')
add('U7', 'pam8302a', {1: 'AMP_EN', 2: None, 3: 'IN+', 4: 'IN-', 5: 'SPK+', 6: 'VSW', 7: G, 8: 'SPK-'})
add('J5', None, {1: 'SPK+', 2: 'SPK-'}, symbol='Connector_Generic:Conn_01x02', footprint='retro_pocket:Speaker_Pads', value='SPEAKER 8 ohm')
for s, a, b, o in (('DSM_P', 'AP', 'BP', 'IN+'), ('DSM_N', 'AN', 'BN', 'IN-')): two('r0402-1k', s, a); two('c-10nF', a, G); two('c-100nF', a, b); two('r0603-82k', b, o)
two('r0402-100k', 'AMP_EN', G); cap('VSW', u10b, n100)
group('14. Buttons', 'Pull-ups are inside the chip. 1k: these six pins are also the', 'flash port, which the chip may drive while it starts.')
for i, n in enumerate(('UP', 'DOWN', 'LEFT', 'RIGHT', 'A', 'B', 'SELECT', 'START', 'VOL_UP', 'VOL_DN', 'MENU'), 1): add(f'SW{i}', 'tactile-ts1187', {1: n, 2: G}, value=n)
for n in ('LEFT', 'B', 'DOWN', 'SELECT', 'RIGHT', 'START'): two('r0402-1k', n, 'F_' + n)
group('15. Extra pins', 'Top row 3.3 V, shared with the volume buttons. Bottom row 1.8 V only.')
add('J6', None, {1: 'VSW', 3: G, 5: 'VCC_3V3', 7: 'VOL_DN', 9: 'VOL_UP', 2: 'VCC_1V8', 4: 'GPIO3_D0', 6: 'GPIO3_C7', 8: 'GPIO3_C6', 10: 'GPIO3_C5'}, symbol='Connector_Generic:Conn_02x05_Odd_Even', footprint='Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical', value='EXTRA PINS')
group('16. Ethernet pads', 'Straight from the chip. The transformer and the socket are on a separate board.')
add('J7', None, {1: 'ETH_RX-', 2: 'ETH_RX+', 3: G, 4: 'ETH_TX-', 5: 'ETH_TX+'}, symbol='Connector_Generic:Conn_01x05', footprint='retro_pocket:Ethernet_Pads', value='ETHERNET')
group('17. Screw holes')
for i in range(1, 5): add(f'H{i}', None, {1: G}, symbol='Mechanical:MountingHole_Pad', footprint='MountingHole:MountingHole_2.7mm_M2.5_Pad_TopBottom', value='M2.5')
spec = dict(name='retro_chip', title='Retro Pocket chip board', groups=groups, parts=parts, power_nets=['VBUS', 'VIN', 'VSW', G, 'VDD_0V9', 'VCC_1V8', 'VCC_3V3', 'USB_1V8'], rev='3', date='2026-12-28')
if __name__ == '__main__':
    sys.path.insert(0, ROOT + '/pcb_mcp'); import engine as E, pages; spec['pages'] = pages.pages(spec); del spec['groups']
    go = E.build_sch
    if '--board' in sys.argv:
        import placement as L, copper as K; go = E.build; [p.update(at=L.AT[p['ref']]) for p in parts]
        spec.update(board=L.BOARD, texts=L.TEXTS, drawings=L.DRAW, rules=dict(clearance=.1, track=.12, via=.45, drill=.2), pours=K.POURS, tracks=K.TRACKS, vias=K.VIAS, classes=K.CLASSES, quiet=K.QUIET, no_vias=['U5'])
    try: print(json.dumps(go(spec, os.environ.get('CHIP_OUT', 'retro_console/chip_board/kicad'), '--replace' in sys.argv), indent=1)[:9000])
    except E.Bad as e: sys.exit(str(e))
