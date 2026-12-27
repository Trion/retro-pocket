"""KiCad python. New texts from the fresh board, no box print around J6, no unused supply vias. python tidy_board.py <board> <fresh board> <result>"""
import pcbnew, sys
b, n = pcbnew.LoadBoard(sys.argv[1]), pcbnew.LoadBoard(sys.argv[2]); S = (pcbnew.F_SilkS, pcbnew.B_SilkS); txt = lambda q: [t for t in q.GetDrawings() if t.GetClass() == 'PCB_TEXT' and t.GetLayer() in S]
for t in txt(b): b.Delete(t)
for t in txt(n):
    q = pcbnew.PCB_TEXT(b); q.SetText(t.GetText()); q.SetPosition(t.GetPosition()); q.SetLayer(t.GetLayer()); h = max(t.GetTextHeight(), pcbnew.FromMM(1)); q.SetTextSize(pcbnew.VECTOR2I(h, h)); q.SetTextThickness(max(t.GetTextThickness(), pcbnew.FromMM(.15))); q.SetMirrored(t.IsMirrored()); b.Add(q)
f = b.FindFootprintByReference('J6'); f.Models().clear()   # holes only, no pins fitted
[f.Delete(g) for g in list(f.GraphicalItems()) if g.GetLayer() in S]
for v in [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname().startswith('GPIO3')]:   # a fixed exit whose line found another way
    if not any(t.GetNetCode() == v.GetNetCode() and t.GetClass() != 'PCB_VIA' and t.GetLayer() != pcbnew.B_Cu and (v.HitTest(t.GetStart()) or v.HitTest(t.GetEnd())) for t in b.GetTracks()): print('unused via', v.GetNetname()); b.Delete(v)
P = lambda t: [t.GetStart(), t.GetEnd()]; T = [t for t in b.GetTracks() if t.GetClass() != 'PCB_VIA' and t.GetNetname() == 'VCC_3V3']; pads = [p for q in b.GetFootprints() for p in q.Pads() if p.GetNetname() == 'VCC_3V3']
for v in [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'VCC_3V3']:   # vias to the supply layer that nothing uses any more
    if any(z.GetNetname() == 'VCC_3V3' and z.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu) and z.Outline().Contains(v.GetPosition()) for z in b.Zones()): continue
    if not any(v.HitTest(q) for t in T for q in P(t)) and not any(p.HitTest(v.GetPosition()) for p in pads): b.Delete(v)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[3])
