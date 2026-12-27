"""Smallest sizes really used on the board, to compare with a factory's limits. Run with KiCad's python: check_factory.py <board>"""
import pcbnew, sys, math, collections
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM; xy = lambda p: (mm(p.x), mm(p.y)); uv = lambda p: (round(166 - mm(p.x), 1), round(mm(p.y) - 50, 1))
T = [t for t in b.GetTracks() if t.GetClass() != 'PCB_VIA']; V = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']; P = [p for f in b.GetFootprints() for p in f.Pads()]
print('tracks by width', sorted(collections.Counter(round(mm(t.GetWidth()), 3) for t in T).items())); print('vias size/hole', collections.Counter((round(mm(v.GetWidth(pcbnew.F_Cu)), 3), round(mm(v.GetDrillValue()), 3)) for v in V))
H = [(xy(v.GetPosition()), mm(v.GetDrillValue()) / 2, v.GetNetCode(), 'via', v.GetPosition()) for v in V] + [(xy(p.GetPosition()), mm(min(p.GetDrillSize().x, p.GetDrillSize().y)) / 2, p.GetNetCode(), 'PTH' if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH else 'NPTH', p.GetPosition()) for p in P if p.HasHole()]
best = {}
for i, a in enumerate(H):
    for c in H[:i]:
        if abs(a[0][0] - c[0][0]) < 2 and abs(a[0][1] - c[0][1]) < 2:
            d = math.dist(a[0], c[0]) - a[1] - c[1]; k = ('same net' if a[2] == c[2] else 'other net', *sorted((a[3], c[3])))
            if d < best.get(k, (9,))[0]: best[k] = (round(d, 3), uv(a[4]))
print('hole to hole', best)
r = collections.defaultdict(lambda: 9)
for p in P:
    if p.HasHole() and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH: k = (p.GetParentFootprint().GetReference(), mm(p.GetDrillSize().x), mm(p.GetDrillSize().y)); r[k] = min(r[k], round(min(mm(p.GetSizeX() - p.GetDrillSize().x), mm(p.GetSizeY() - p.GetDrillSize().y)) / 2, 3))
print('rings of plated holes', dict(r)); print('unplated holes', {(p.GetParentFootprint().GetReference(), mm(p.GetDrillSize().x)) for p in P if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH})
# hole edge to foreign copper on each layer
names = {l: b.GetLayerName(l) for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)}; out = {}
for l, n in names.items():
    for q, r0, net, kind, pos in H:
        lo = None
        for s in (.12, .15, .18, .2, .22, .25, .3):
            R = pcbnew.FromMM(r0 + s)
            if any(z.IsOnLayer(l) and z.GetNetCode() != net and z.HitTestFilledArea(l, pos, R) for z in b.Zones()) or any(t.GetLayer() == l and t.GetNetCode() != net and t.HitTest(pos, R) for t in T): lo = s; break
        if lo and lo < out.get((n, kind), (9,))[0]: out[n, kind] = (lo, uv(pos))
print('hole edge to foreign copper: at most this far', out)
inpad = collections.Counter(p.GetParentFootprint().GetReference() for v in V for p in P if not p.HasHole() and p.IsOnLayer(pcbnew.B_Cu if p.GetParentFootprint().IsFlipped() else pcbnew.F_Cu) and p.HitTest(v.GetPosition())); half = collections.Counter(p.GetParentFootprint().GetReference() for v in V for p in P if not p.HasHole() and p.GetNumber() and p.HitTest(v.GetPosition(), v.GetDrillValue() // 2) and not p.HitTest(v.GetPosition())); print('via centre in a solder pad', dict(inpad), 'hole touching a pad edge', dict(half))
ds = b.GetDesignSettings(); print('mask expansion', mm(ds.m_SolderMaskExpansion), 'min bridge', mm(ds.m_SolderMaskMinWidth), 'edge clearance', mm(ds.m_CopperEdgeClearance), 'via tenting', V[0].IsTented(pcbnew.B_Mask), 'thickness', mm(ds.GetBoardThickness()))
tx = [d for d in b.GetDrawings() if d.GetClass() == 'PCB_TEXT'] + [x for f in b.GetFootprints() for x in list(f.GraphicalItems()) + list(f.GetFields()) if x.GetClass() in ('PCB_TEXT', 'PCB_FIELD') and x.IsVisible() and x.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)]
print('silk text height, line', sorted({(round(mm(x.GetTextHeight()), 2), round(mm(x.GetTextThickness()), 2)) for x in tx})[:4]); print('silk lines', sorted({round(mm(g.GetWidth()), 2) for f in b.GetFootprints() for g in f.GraphicalItems() if g.GetClass() == 'PCB_SHAPE' and g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)})[:4])
