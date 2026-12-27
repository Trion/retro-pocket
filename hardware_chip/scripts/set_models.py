"""KiCad python. Puts LCSC's own 3D models (../models, see pcb_mcp/lcsc_models.py) on the board. Changes nothing but the 3D links.
python set_models.py <fit.json> <board>   Resistors, capacitors, lights and coils keep KiCad's models: same sizes, and LCSC's coil model is a taller one of the family."""
import pcbnew, json, sys
F = json.load(open(sys.argv[1])); keep = ('R', 'C', 'D1', 'D2', 'D4', 'L'); b = pcbnew.LoadBoard(sys.argv[2]); by = {v['fp']: (c, v) for c, v in F.items()}; n = 0
for f in b.GetFootprints():
    q = by.get(str(f.GetFPID().GetLibItemName())); r = f.GetReference()
    if not q or r.startswith(keep): continue
    c, v = q; M = f.Models(); M.clear(); m = pcbnew.FP_3DMODEL(); m.m_Filename = '${KIPRJMOD}/../models/' + c + '.step'
    m.m_Offset = pcbnew.VECTOR3D(*v['off']); m.m_Rotation = pcbnew.VECTOR3D(0, 0, (360 - v['turn']) % 360); m.m_Scale = pcbnew.VECTOR3D(1, 1, 1); m.m_Show = True; M.push_back(m); n += 1
b.Save(sys.argv[2]); print(n, 'parts got LCSC models')
