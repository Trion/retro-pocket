"""KiCad python. Short fixed exits for the spare chip pins 2 to 5 (J6): two vias under the chip edge, two outside. python spare_exits.py <board in> <board out>"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); P = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(100 + x), pcbnew.FromMM(50 + y)); SC = 'SD_CMD'
for t in list(b.GetTracks()):
    if t.GetNetname() == SC and not t.IsLocked(): b.Delete(t)   # its via stands where pin 2 must come out
for net, pts in (('GPIO3_C5', [(39.4, 25.675), (39.985, 25.675), (40.11, 25.55)]), ('GPIO3_C6', [(39.4, 26.025), (38.725, 26.025), (38.64, 25.94)]), ('GPIO3_C7', [(39.4, 26.375), (38.765, 26.375), (38.64, 26.5)]), ('GPIO3_D0', [(39.4, 26.725), (39.85, 26.725), (40.11, 26.465), (40.11, 26.32)])):
    n = b.FindNet(net); v = pcbnew.PCB_VIA(b); v.SetPosition(P(*pts[-1])); v.SetWidth(pcbnew.FromMM(.45)); v.SetDrill(pcbnew.FromMM(.2)); v.SetNet(n); v.SetLocked(True); b.Add(v)
    for a, c in zip(pts, pts[1:]): t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(pcbnew.FromMM(.12)); t.SetLayer(pcbnew.B_Cu); t.SetNet(n); t.SetLocked(True); b.Add(t)
for t in list(b.GetTracks()):   # the 1.8 V track on the inner layer makes room for the new via beside it
    if t.GetNetname() == 'VCC_1V8' and t.GetLayer() == pcbnew.In1_Cu and t.GetClass() != 'PCB_VIA' and {(round(q.x / 1e6 - 100, 2), round(q.y / 1e6 - 50, 2)) for q in (t.GetStart(), t.GetEnd())} == {(38.68, 25.38), (38.1, 25.9)}:
        w, n, k = t.GetWidth(), t.GetNet(), t.IsLocked(); b.Delete(t)
        for a, c in (((38.675, 25.38), (38.1, 25.38)), ((38.1, 25.38), (38.1, 25.9))): q = pcbnew.PCB_TRACK(b); q.SetStart(P(*a)); q.SetEnd(P(*c)); q.SetWidth(w); q.SetLayer(pcbnew.In1_Cu); q.SetNet(n); q.SetLocked(k); b.Add(q)
b.Save(sys.argv[2])
