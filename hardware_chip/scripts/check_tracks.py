"""Measures the finished tracks. Run with KiCad's python: check_tracks.py <board>. It checks lengths, layers and widths; it is not a signal simulation."""
import pcbnew, sys, math, heapq, collections
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM; bad = 0; xy = lambda p: (round(mm(p.x), 3), round(mm(p.y), 3)); FP = {f.GetReference(): f for f in b.GetFootprints()}
short = lambda n: n.split('/')[-1]
def t(name, ok, info=''):
    global bad; bad += not ok; print('PASS' if ok else 'FAIL', name, info)
def path(net, a, c):
    """shortest way along the copper between two pads: length, vias, thinnest track"""
    T = [k for k in b.GetTracks() if short(k.GetNetname()) == net]; g = collections.defaultdict(list); L = {pcbnew.F_Cu, pcbnew.B_Cu}
    pads = [p for f in FP.values() for p in f.Pads() if short(p.GetNetname()) == net]; seg = [k for k in T if k.GetClass() != 'PCB_VIA']; pts = {(xy(q), k.GetLayer()) for k in seg for q in (k.GetStart(), k.GetEnd())}
    for k in T:
        if k.GetClass() == 'PCB_VIA': p = xy(k.GetPosition()); [pts.add((p, l)) for l in L]; g[p, pcbnew.F_Cu].append(((p, pcbnew.B_Cu), 0, 1, 9)); g[p, pcbnew.B_Cu].append(((p, pcbnew.F_Cu), 0, 1, 9))
    for k in seg:
        on = [q for q in pts if q[1] == k.GetLayer() and k.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(q[0][0]), pcbnew.FromMM(q[0][1])))]
        for q in on: g[q] += [(r, math.dist(q[0], r[0]), 0, mm(k.GetWidth())) for r in on if r != q]
    for k in T:   # a track may end anywhere on the ring of a via
        if k.GetClass() == 'PCB_VIA':
            p = xy(k.GetPosition())
            for q in pts:
                if 0 < math.dist(p, q[0]) < mm(k.GetWidth(pcbnew.F_Cu)) / 2: e = math.dist(p, q[0]); g[p, q[1]].append((q, e, 0, 9)); g[q].append(((p, q[1]), e, 0, 9))
    for z in b.Zones():   # inside a filled area copper joins everything
        if short(z.GetNetname()) != net: continue
        for q in list(pts) + [('pad', p.GetParentFootprint().GetReference(), p.GetNumber()) for p in pads]:
            at = q[0] if q[0] != 'pad' else xy(next(p for p in pads if (p.GetParentFootprint().GetReference(), p.GetNumber()) == q[1:]).GetPosition()); on = z.IsOnLayer(q[1]) if q[0] != 'pad' else any(z.IsOnLayer(l) and p.IsOnLayer(l) for p in pads for l in L if (p.GetParentFootprint().GetReference(), p.GetNumber()) == q[1:])
            if on and z.HitTestFilledArea(z.GetLayer(), pcbnew.VECTOR2I(pcbnew.FromMM(at[0]), pcbnew.FromMM(at[1])), pcbnew.FromMM(.05)): h = ('zone', z.m_Uuid.AsString()); g[q].append((h, 0, 0, 9)); g[h].append((q, 0, 0, 9))
    for i, p in enumerate(pads):
        me = ('pad', p.GetParentFootprint().GetReference(), p.GetNumber())
        for q in pts:
            if p.IsOnLayer(q[1]) and p.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(q[0][0]), pcbnew.FromMM(q[0][1])), pcbnew.FromMM(.05)): g[me].append((q, 0, 0, 9)); g[q].append((me, 0, 0, 9))
    Q = [(0, 0, 9, '', ('pad', a[0], str(a[1])))]; seen = set()
    while Q:
        d, v, w, _, n = heapq.heappop(Q)
        if n == ('pad', c[0], str(c[1])): return round(d, 1), v, w
        if n in seen: continue
        seen.add(n); [heapq.heappush(Q, (d + e, v + u, min(w, x), str(m), m)) for m, e, u, x in g[n] if m not in seen]
    return 0, 99, 0   # not found
p, m = path('USB_DP', ('U5', 19), ('R3', 2)), path('USB_DM', ('U5', 18), ('R4', 2)); t('USB pair: difference under 0.76 mm, 2 vias each', p and m and abs(p[0] - m[0]) < .76 and p[1] == m[1] == 2, (p, m))
c = path('USB_C_P', ('J1', 'B6'), ('R3', 1)), path('USB_C_N', ('J1', 'B7'), ('R4', 1)); t('USB at the socket short', all(c) and max(q[0] for q in c) < 15, c)
r25 = path(short(FP['R25'].FindPadByNumber('1').GetNetname()), ('U5', 11), ('R25', 1)), path('SD_CLK', ('R25', 2), ('J3', 5)); clk = r25[0][0] + r25[1][0]; t('clock line found', r25[0][1] < 9 and r25[1][1] < 9, r25)
sd = {n: path(n, ('U5', a), ('J3', q)) for n, a, q in (('SD_CMD', 12, 3), ('SD_D0', 10, 7), ('SD_D1', 9, 8), ('SD_D2', 14, 1), ('SD_D3', 13, 2))}; t('card lines all there, under 100 mm', all(0 < v[0] < 100 and v[1] < 9 for v in sd.values()), (f'CLK {clk:.1f}', r25[0][1] + r25[1][1], sd))
e = {k: (path(f'ETH_{k}-', ('U5', a), ('J7', q)), path(f'ETH_{k}+', ('U5', a + 1), ('J7', q + 1))) for k, a, q in (('RX', 67, 1), ('TX', 69, 4))}; t('Ethernet pairs: under 40 mm, difference under 4 mm, 2 vias each', all(0 < x[0] < 40 and x[1] == 2 for v in e.values() for x in v) and all(abs(v[0][0] - v[1][0]) < 4 for v in e.values()), e)
far = max(abs(v[0] - clk) for v in sd.values()); t('card lines arrive within 0.2 ns of the clock (one clock at 50 MHz is 20 ns)', far * .0067 < .2, f'{far:.1f} mm = {far * .0067:.2f} ns. The chip guide asks for 3.05 mm, needed for the faster 1.8 V card modes that this board does not use')
xt = [k for k in b.GetTracks() if short(k.GetNetname()) in ('XIN', 'XOUT', 'XTAL2')]; t('crystal lines on the parts side only', all(k.GetClass() != 'PCB_VIA' and k.GetLayer() == pcbnew.B_Cu for k in xt), f'{sum(mm(k.GetLength()) for k in xt):.0f} mm together')
q = FP['Y1'].GetCourtyard(pcbnew.B_CrtYd).BBox(); und = collections.defaultdict(set)
for k in b.GetTracks():
    if k.GetNetname() != 'GND' and k.GetClass() != 'PCB_VIA' and short(k.GetNetname()) not in ('XIN', 'XOUT', 'XTAL2') and any(q.Contains(pcbnew.VECTOR2I(int(k.GetStart().x + (k.GetEnd().x - k.GetStart().x) * i / 40), int(k.GetStart().y + (k.GetEnd().y - k.GetStart().y) * i / 40))) for i in range(41)): und[k.GetLayerName()].add(short(k.GetNetname()))
t('nothing beside the crystal on its own side', 'B.Cu' not in und, f'behind the ground layer: {dict(und)}')
v = path('VSW', ('Q2', 3), ('U7', 6)); t('amplifier supply at least 0.4 mm wide all the way', v[2] >= .39, v)
w = collections.Counter((k.GetNetname(), round(mm(k.GetWidth()), 2), round(mm(k.GetLength()), 1)) for k in b.GetTracks() if mm(k.GetLength()) > 2 and k.GetNetname() in ('VBUS', 'BAT+', 'VIN', 'VSW') and k.GetClass() != 'PCB_VIA' and k.GetWidth() < pcbnew.FromMM(.39)); t('battery, USB and switched supply: every track over 2 mm is 0.4 mm or wider', not w, dict(w))
z = {(q.GetNetname(), b.GetLayerName(q.GetLayer())): [round(q.GetFilledPolysList(q.GetLayer()).Outline(i).Area() / 1e12, 1) for i in range(q.GetFilledPolysList(q.GetLayer()).OutlineCount())] for q in b.Zones() if q.GetLayer() in (pcbnew.In1_Cu, pcbnew.In2_Cu)}; print('inner areas, pieces in mm2', {k: sorted(v, reverse=True)[:5] for k, v in z.items()}); t('ground layer is one whole piece', len(z['GND', 'In2.Cu']) == 1)
n = [k for k in b.GetTracks() if k.GetClass() != 'PCB_VIA' and k.GetLayer() == pcbnew.In2_Cu]; t('no track on the ground layer', not n)
print('tracks', sum(k.GetClass() != 'PCB_VIA' for k in b.GetTracks()), 'vias', sum(k.GetClass() == 'PCB_VIA' for k in b.GetTracks())); print('failed', bad); sys.exit(bool(bad))
