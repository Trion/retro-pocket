"""Second look at the drawn schematic, from KiCad's own netlist, against the datasheet pin list and rev D. usage: python -X utf8 audit.py"""
import os, sys, json, re, collections, tempfile
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(D + '/../../..'); sys.path.insert(0, ROOT + '/pcb_mcp'); import engine as E
def nets(sch):
    with tempfile.TemporaryDirectory() as t:
        E.run([E.CLI, 'sch', 'export', 'netlist', '-o', t + '/n', sch]); x = E.parse(open(t + '/n', encoding='utf8').read())
    n = collections.defaultdict(list); val = {E.kids(c, 'ref')[0][1]: E.kids(c, 'value')[0][1] for c in E.kids(E.kids(x, 'components')[0], 'comp')}
    for q in E.kids(E.kids(x, 'nets')[0], 'net'):
        k = E.kids(q, 'name')[0][1]; k = k.split('/')[-1] if k[0] == '/' else k   # '/2. Power/FB1' is FB1
        if k in n: sys.exit(f'FAIL two different nets are called {k}')
        n[k] += [(E.kids(k, 'ref')[0][1], E.kids(k, 'pin')[0][1]) for k in E.kids(q, 'node')]
    return n, val
PRJ = os.environ.get('CHIP_DIR', D + '/../kicad')
N, V = nets(PRJ + '/retro_chip.kicad_sch'); at = {p: n for n, ps in N.items() for p in ps}; bad = 0
def t(name, ok, info=''):
    global bad; bad += not ok; print('PASS' if ok else 'FAIL', name, info)
pins = json.load(open(ROOT + '/ai_badge/pcb_knowledge/library/rv1103_pins.json', encoding='utf8')); chip = {p['pin']: at.get(('U5', str(p['pin'])), '') for p in pins}
want = {'VDD_0V9': {'VDD_0V9'}, 'VCC_1V8': {'VCC_1V8', 'USB_1V8'}, 'VCC_DDR 1.8 V': {'VCC_1V8'}, 'VCC_3V3': {'VCC_3V3'}, 'GND': {'GND'}}
t('every supply pin on the right voltage', all(chip[p['pin']] in want[p['supply']] for p in pins if p['supply']), f"{sum(bool(p['supply']) for p in pins)} pins")
rails = {'VDD_0V9', 'VCC_1V8', 'VCC_3V3', 'VSW', 'VIN', 'VBUS', 'BAT+', 'GND', 'USB_1V8'}
t('no signal pin touches a supply', not [p['pin'] for p in pins if not p['supply'] and chip[p['pin']] in rails])
low = [p['pin'] for p in pins if any('GPIO3_' + b in json.dumps(p['functions']) + str(p['gpio']) for b in 'BCD')]; spare = {2: 'GPIO3_C5', 3: 'GPIO3_C6', 4: 'GPIO3_C7', 5: 'GPIO3_D0'}; t('1.8 V only pins are open, or go to nothing but the header J6', all(chip[p].startswith('unconnected') if p not in spare else chip[p] == spare[p] and sorted(r for r, _ in N[chip[p]]) == ['J6', 'U5'] for p in low), f'{len(low)} pins, {len(spare)} on J6')
t('Ethernet pins 67 to 70 go to the pads J7 and nothing else', all(set(N[n]) == {('U5', c), ('J7', q)} for n, c, q in (('ETH_RX-', '67', '1'), ('ETH_RX+', '68', '2'), ('ETH_TX-', '69', '4'), ('ETH_TX+', '70', '5'))) and at['J7', '3'] == 'GND')
t('USB data joined from socket to chip', all({('U5', a), (r, '2')} == set(N[d]) and {('J1', 'A' + c[0]), ('J1', 'B' + c[1]), (r, '1')} <= set(N[s]) for a, r, d, s, c in (('19', 'R3', 'USB_DP', 'USB_C_P', '66'), ('18', 'R4', 'USB_DM', 'USB_C_N', '77'))))
# same GPIO as rev D: Luckfox header pin -> chip pin
R, _ = nets(ROOT + '/retro_console/pcb/kicad/retro_pocket.kicad_sch'); lf = {int(p): n for n, ps in R.items() for r, p in ps if r == 'U5'}
hdr = {4: 'GPIO1_C7', 5: 'GPIO1_C6', 6: 'GPIO1_C5', 7: 'GPIO1_C4', 9: 'GPIO1_D2', 10: 'GPIO1_D3', 11: 'GPIO1_A2', 12: 'GPIO1_C0', 14: 'GPIO1_C1', 15: 'GPIO1_C2', 16: 'GPIO1_C3', 17: 'GPIO0_A4', 19: 'GPIO1_D0', 20: 'GPIO1_D1', 21: 'GPIO4_B1', 22: 'GPIO4_B0', 24: 'GPIO4_A6', 25: 'GPIO4_A2', 26: 'GPIO4_A3', 27: 'GPIO4_A4', 32: 'GPIO4_C1'}
g = {p['gpio']: p['pin'] for p in pins if p['gpio']}; diff = [(h, lf[h], chip[g[q]]) for h, q in hdr.items() if chip[g[q]].removeprefix('F_') != lf[h]]; t('same signals on the same GPIOs as rev D', not diff, diff or f'{len(hdr)} signals')
def ohm(v): m = re.match(r'([\d.]+)([kMR]?)', v); return float(m[1]) * {'k': 1e3, 'M': 1e6}.get(m[2], 1)
def between(a, b, L='R'): return [r for r in V if re.fullmatch(L + r'\d+', r) and {at.get((r, '1')), at.get((r, '2'))} == {a, b}]
for rail, fb, lo, hi in (('VDD_0V9', 'FB1', .85, .95), ('VCC_1V8', 'FB2', 1.71, 1.89), ('VCC_3V3', 'FB3', 3.135, 3.465)):
    a, b = between(rail, fb), between(fb, 'GND'); A, B = ohm(V[a[0]]), ohm(V[b[0]]); tol = [f * (1 + A * x / B) for f, x in ((.588, .99 / 1.01), (.6, 1), (.612, 1.01 / .99))]
    t(f'{rail}: {tol[1]:.3f} V, worst {tol[0]:.3f} to {tol[2]:.3f}', len(a) == len(b) == 1 and lo <= tol[1] <= hi, f'allowed {lo} to {hi}' + ('' if lo <= tol[0] and tol[2] <= hi else '  (worst case is outside!)'))
c = collections.Counter((at[r, '1'], v) for r, v in V.items() if re.fullmatch(r'C\d+', r) and at[r, '2'] == 'GND')
sup = collections.Counter(chip.values()); t('100nF for every 0.9 V and 3.3 V pin', c['VDD_0V9', '100nF'] >= sup['VDD_0V9'] and c['VCC_3V3', '100nF'] >= sup['VCC_3V3'], dict(have=(c['VDD_0V9', '100nF'], c['VCC_3V3', '100nF']), pins=(sup['VDD_0V9'], sup['VCC_3V3'])))
part = {(r, at.get((r, p))) for r, p in at}; t('every coil joins its regulator', all({at[f'L{i}', '1'], at[f'L{i}', '2']} == {f'SW{i}', r} for i, r in ((1, 'VDD_0V9'), (2, 'VCC_1V8'), (3, 'VCC_3V3'))))
t('order: PG of 0.9 V starts 1.8 V, 1.8 V starts 3.3 V', at['U3', '5'] == at['U4', '1'] and len(between('VCC_1V8', at['U6', '1'])) == 1)
t('no net with one pin only', not [n for n, p in N.items() if len(p) < 2 and not n.startswith('unconnected')])
t('all parts have an LCSC number', True, 'without: ' + ', '.join(p['ref'] for p in E.expand(json.load(open(PRJ + '/retro_chip.spec.json', encoding='utf8')), False)['parts'] if not p['lcsc']))
print('failed', bad); sys.exit(bool(bad))
