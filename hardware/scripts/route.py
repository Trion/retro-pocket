"""KiCad python. route.py dsn board.kicad_pcb out.dsn | route.py ses board.kicad_pcb in.ses out.kicad_pcb (imports tracks, adds ground vias, fills)"""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[2]); mm = pcbnew.ToMM; FM = pcbnew.FromMM
if sys.argv[1] == 'dsn': print('dsn', pcbnew.ExportSpecctraDSN(b, sys.argv[3])); sys.exit()
print('ses', pcbnew.ImportSpecctraSES(b, sys.argv[3])); b.BuildConnectivity()
for t in [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK' and mm(t.GetLength()) < .3 and (b.GetConnectivity().TestTrackEndpointDangling(t, False))]: b.Delete(t)
gnd = b.FindNet('GND'); O = []
# wide copper areas for the power nets on the back (u = distance from the left edge as seen from the back, y)
POURS = {
 'VBUS': [(45, 12.7), (51, 12.7), (51, 8.6), (51.95, 8.6), (51.95, 12.3), (52.75, 12.3), (52.75, 15.05), (48.9, 15.05), (48.9, 22.8), (48.5, 23.2), (48.5, 26.5), (45, 26.5)],
 'VIN': [(49.3, 23.2), (51.9, 23.2), (52.3, 24.6), (53.7, 24.6), (53.7, 30.1), (52.2, 30.1), (51.6, 29.75), (49.8, 29.75), (49.8, 31.7), (47.6, 31.7), (47.6, 30.3), (49.3, 30.3)],
 'VSW': [(53.2, 30.4), (57.2, 30.4), (58.5, 33), (58.5, 39.4), (56.4, 39.4), (56.4, 41), (54.5, 41), (54.5, 39.2), (54.8, 38), (54.8, 33.2), (53.2, 32.6)],
 'LX': [(48.9, 34.2), (51.6, 33.3), (53.2, 33.3), (53.2, 38.95), (52.2, 38.95), (51.9, 37.3), (48.9, 36.4)],
 '+5V': [(44.8, 34.2), (47.3, 34.2), (47.3, 37.8), (49.9, 37.8), (49.9, 39.4), (45.8, 39.4), (45.8, 43.2), (52.7, 43.7), (52.7, 44.8), (44.8, 44.8)]}
pours = []
for name, pts in POURS.items():
    z = pcbnew.ZONE(b); z.SetLayer(pcbnew.B_Cu); z.SetNet(b.FindNet(name) or b.FindNet('/' + name)); o = z.Outline(); o.NewOutline()
    for u, y in pts: o.Append(pcbnew.VECTOR2I(FM(166 - u), FM(50 + y)))
    z.SetAssignedPriority(5); z.SetLocalClearance(FM(.2)); z.SetMinThickness(FM(.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z); pours.append(o)
def segs():
    for f in b.GetFootprints():
        for p in f.Pads(): yield p, p.GetNetCode() == gnd.GetNetCode()
    for t in b.GetTracks(): yield t, t.GetNetCode() == gnd.GetNetCode()
items = list(segs()); edge = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]; poly = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(poly, True)
R = .3; vias = []
def ok(x, y):
    P = pcbnew.VECTOR2I(FM(x), FM(y))
    if not poly.Contains(P) or any(e.HitTest(P, FM(R + .45)) for e in edge): return False
    for i, g in items:
        if i.HitTest(P, FM(R + (.05 if g else .2))): return False
        if i.GetClass() == 'PAD' and i.HasHole() and math.dist((mm(i.GetPosition().x), mm(i.GetPosition().y)), (x, y)) < mm(i.GetDrillSize().x) / 2 + .15 + .3: return False
    return all(math.dist(v, (x, y)) > 1.2 for v in vias)
def via(x, y):
    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(FM(x), FM(y))); v.SetWidth(FM(.6)); v.SetDrill(FM(.3)); v.SetNet(gnd); b.Add(v); vias.append((x, y))
n = 0
# next to every ground pad of a surface part, then a grid
for p, g in list(items):
    if g and p.GetClass() == 'PAD' and not p.HasHole():
        c = p.GetBoundingBox(); cx, cy = mm(c.GetCenter().x), mm(c.GetCenter().y); w, h = mm(c.GetWidth()) / 2, mm(c.GetHeight()) / 2
        for d in (.45, .7, 1.):
            q = [(cx + w + d, cy), (cx - w - d, cy), (cx, cy + h + d), (cx, cy - h - d)]; q = [k for k in q if ok(*k)]
            if q: via(*q[0]); n += 1; break
m = 0
for i in range(13):
    for j in range(20):
        x, y = 102.5 + i * 5.1, 52.5 + j * 5
        for dx, dy in ((0, 0), (.8, 0), (0, .8), (-.8, 0), (0, -.8)):
            if ok(x + dx, y + dy) and not any(o.Contains(pcbnew.VECTOR2I(FM(x + dx), FM(y + dy))) for o in pours): via(x + dx, y + dy); m += 1; break
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
# ground areas that no hole reaches get their own via
R = .25; k = 0
holes = [t.GetPosition() for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetCode() == gnd.GetNetCode()] + [p.GetPosition() for f in b.GetFootprints() for p in f.Pads() if p.HasHole() and p.GetNetCode() == gnd.GetNetCode()]
for z in b.Zones():
    if z.GetNetCode() != gnd.GetNetCode(): continue
    q = z.GetFilledPolysList(z.GetLayer())
    for i in range(q.OutlineCount()):
        o = pcbnew.SHAPE_POLY_SET(); o.AddOutline(q.Outline(i))
        if any(o.Contains(h) for h in holes): continue
        c = o.BBox(); x0, y0, x1, y1 = (mm(v) for v in (c.GetLeft(), c.GetTop(), c.GetRight(), c.GetBottom())); vias, keep = [], vias
        best = [(x0 + u * .1, y0 + w * .1) for u in range(int((x1 - x0) / .1) + 1) for w in range(int((y1 - y0) / .1) + 1)]
        best = next((v for v in best if o.Contains(pcbnew.VECTOR2I(FM(v[0]), FM(v[1]))) and ok(*v)), None); vias = keep
        print('area without ground at %.1f,%.1f size %.1fx%.1f' % (x0 - 100, y0 - 50, x1 - x0, y1 - y0), 'via' if best else 'NO ROOM')
        if best: via(*best); b.GetTracks()[-1].SetWidth(FM(.5)) if b.GetTracks()[-1].GetClass() == 'PCB_VIA' else None; k += 1
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.BuildConnectivity(); pcbnew.SaveBoard(sys.argv[4], b)
print('ground vias at pads', n, 'grid', m, 'open', b.GetConnectivity().GetUnconnectedCount(True), 'tracks', len(b.GetTracks()))
