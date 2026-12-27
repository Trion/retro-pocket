"""KiCad python. Adds new parts from a freshly built board (no tracks) to the finished one and keeps its tracks. python add_to_board.py <finished> <fresh> <result>"""
import pcbnew, sys
a, n = pcbnew.LoadBoard(sys.argv[1]), pcbnew.LoadBoard(sys.argv[2]); A = {f.GetReference(): f for f in a.GetFootprints()}
def net(name):
    q = a.FindNet(name)
    if not q: q = pcbnew.NETINFO_ITEM(a, name); a.Add(q)
    return q
moved = []
for f in n.GetFootprints():
    r = f.GetReference()
    if r not in A:
        g = pcbnew.Cast_to_FOOTPRINT(f.Duplicate(False)); names = {p.GetNumber(): p.GetNetname() for p in f.Pads()}
        for p in g.Pads(): p.SetNetCode(0)
        a.Add(g); g.SetPath(f.GetPath()); [p.SetNet(net(names[p.GetNumber()])) for p in g.Pads()]; print('new part', r, [(p.GetNumber(), round(166 - p.GetPosition().x / 1e6, 2), round(p.GetPosition().y / 1e6 - 50, 2), p.GetNetname()) for p in g.Pads()]); continue
    g = A[r]; g.SetPath(f.GetPath()); q = {}
    if (g.GetPosition() - f.GetPosition()).EuclideanNorm() > 250000: moved.append(r)
    for p in f.Pads(): q.setdefault(p.GetNumber(), p.GetNetname())
    for p in g.Pads():
        if p.GetNumber() in q and p.GetNetname() != q[p.GetNumber()]: print('net', r, p.GetNumber(), p.GetNetname(), '->', q[p.GetNumber()]); p.SetNet(net(q[p.GetNumber()]))
print('moved in the plan but not here:', moved)
for t in list(a.GetDrawings()):
    if t.GetClass() == 'PCB_TEXT' and t.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS): a.Delete(t)
for t in n.GetDrawings():
    if t.GetClass() == 'PCB_TEXT' and t.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
        q = pcbnew.PCB_TEXT(a); q.SetText(t.GetText()); q.SetPosition(t.GetPosition()); q.SetLayer(t.GetLayer()); q.SetTextSize(t.GetTextSize()); q.SetTextThickness(t.GetTextThickness()); q.SetMirrored(t.IsMirrored()); a.Add(q)
a.Save(sys.argv[3])
