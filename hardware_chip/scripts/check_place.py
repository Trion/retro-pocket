"""Measures the placement on the board file. Run with KiCad's python: check_place.py <retro_chip.kicad_pcb>. Distances are straight lines between pad centres, not tracks."""
import pcbnew, sys, math, re, os, collections
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM; bad = 0; FP = {f.GetReference(): f for f in b.GetFootprints()}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../case_pocket/scripts'); import params as C
def at(p): return mm(p.GetPosition().x) - 100, mm(p.GetPosition().y) - 50
def pad(r, n): return next(p for p in FP[r].Pads() if p.GetNumber() == str(n))
def gap(p, q): return math.dist(at(p), at(q))
def t(name, ok, info=''):
    global bad; bad += not ok; print('PASS' if ok else 'FAIL', name, info)
place = {r: f.GetFieldText('Place') for r, f in FP.items() if f.HasField('Place')}
near = {r: round(gap(pad(r, 1), pad('U5', m[1])), 2) for r, n in place.items() if (m := re.fullmatch(r'pin (\d+)', n))}
val = {r: FP[r].GetValue() for r in near}
wrong = [r for r, n in place.items() if r in near and pad(r, 1).GetNetname() != pad('U5', n.split()[1]).GetNetname() and r != 'R20']
t('each part is on the net of its chip pin', not wrong, wrong)
sm = {r: d for r, d in near.items() if '100nF' in val[r] or r in ('R21', 'R22')}; big = {r: d for r, d in near.items() if r not in sm and r != 'R20'}   # R20 only feeds C47
C24 = sm.pop('C24'); t('C24 (pin 39) may be in the second row: pins 36 and 39 share the 0.9 V area and C23', C24 <= 4, C24)
t('100nF and reference resistors within 3 mm of their chip pin', max(sm.values()) <= 3, sorted(sm.items(), key=lambda v: -v[1])[:5])
t('larger capacitors within 6 mm', max(big.values()) <= 6, sorted(big.items(), key=lambda v: -v[1])[:4])
t('crystal within 9 mm of its pins', max(gap(pad('Y1', 1), pad('U5', 45)), gap(pad('Y1', 3), pad('U5', 46))) <= 9, [round(gap(pad('Y1', 1), pad('U5', 45)), 1), round(gap(pad('Y1', 3), pad('U5', 46)), 1)])
L = min(gap(p, q) for r in ('L1', 'L2', 'L3') for p in FP[r].Pads() for q in FP['Y1'].Pads()); t('coils 10 mm or more from the crystal', L >= 10, round(L, 1))
sd = {n: gap(pad('J3', a), pad('U5', c)) for n, a, c in (('CLK', 5, 11), ('CMD', 3, 12), ('D0', 7, 10), ('D1', 8, 9), ('D2', 1, 14), ('D3', 2, 13))}; t('card lines short', max(sd.values()) < 40, {k: round(v, 1) for k, v in sd.items()})
for u, vin, sw, l, cin in (('U3', 4, 3, 'L1', 'C5'), ('U4', 4, 3, 'L2', 'C9'), ('U6', 4, 3, 'L3', 'C12')): d = [round(gap(pad(u, vin), pad(cin, 1)), 1), round(gap(pad(u, sw), pad(l, 1)), 1)]; t(f'{u}: input capacitor and coil at the chip', max(d) <= 3, d)
def box(f, l): c = f.GetCourtyard(l).BBox(); return mm(c.GetLeft()) - 100, mm(c.GetTop()) - 50, mm(c.GetRight()) - 100, mm(c.GetBottom()) - 50
# J6 is left empty: only its copper counts
back = {r: box(f, pcbnew.B_CrtYd) for r, f in FP.items() if f.IsFlipped()}; q = [(mm(p.GetBoundingBox().GetTop()) - 50, mm(p.GetBoundingBox().GetBottom()) - 50) for p in FP['J6'].Pads()]; back['J6'] = back['J6'][0], min(v[0] for v in q), back['J6'][2], max(v[1] for v in q); hit = lambda a, c: a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]
for n, q in (('battery', C.BATT), ('speaker', C.SPK)): z = (q[0], q[1], q[0] + q[2], q[1] + q[3]); h = [r for r, k in back.items() if hit(k, z)]; t(f'{n} space free on the back', not h, h)
holes = [(r, p) for r, f in FP.items() for p in f.Pads() if p.HasHole()]
h = [(r, o) for r, p in holes for o, k in back.items() if o != r and hit(k, (at(p)[0] - .9, at(p)[1] - .9, at(p)[0] + .9, at(p)[1] + .9))]; t('no back part on another part\'s pins', not h, h)
fr = {r: box(f, pcbnew.F_CrtYd) for r, f in FP.items() if not f.IsFlipped()}; h = [(r, o) for r, p in holes for o, k in fr.items() if o != r and hit(k, (at(p)[0] - .9, at(p)[1] - .9, at(p)[0] + .9, at(p)[1] + .9))]; t('no front part on another part\'s pins', not h, h)
D = dict(A=(56.5, 60.5), B=(45, 67)); t('buttons, screen plug, USB, switch and screws as rev D', all(math.dist((mm(FP[r].GetPosition().x) - 100, mm(FP[r].GetPosition().y) - 50), q) < .01 for r, q in (('SW5', C.CAPS['A']), ('SW6', C.CAPS['B']), ('SW7', C.CAPS['SELECT']), ('SW8', C.CAPS['START']), ('SW11', C.CAPS['MENU']), ('SW9', C.CAPS['VOLP']), ('SW10', C.CAPS['VOLM']), ('SW1', (14.4, 58)), ('SW4', (22.4, 66)), ('J4', (33, 3.2)), ('J1', (12, 3.5)), ('SW12', C.PWR), *[(f'H{i + 1}', h) for i, h in enumerate(C.HOLES)])))
rat = collections.Counter()
b.BuildConnectivity(); print('open connections', b.GetConnectivity().GetUnconnectedCount(False)); print('failed', bad); sys.exit(bool(bad))
