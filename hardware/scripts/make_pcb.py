"""Places every part, draws the outline and artwork, adds ground areas. Run with KiCad's python: make_pcb.py <netlist> <kicad dir> <out.kicad_pcb>"""
import pcbnew, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sx import *; from parts import P
NET, KD, OUT = sys.argv[1:4]
W, H, OX, OY = 66., 100., 100., 50.
MM = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(MM(x + OX), MM(y + OY))
FPD = 'C:/Program Files/KiCad/10.0/share/kicad/footprints/'
# Front: only what the player sees and touches. Back: all electronics, in the order the current flows.
def B(u, y, a=0): return (W - u, y, (180 - a) % 360, 1)  # u, y, angle as you see it when you look at the back
POS = dict(
 # FRONT
 J3=(33, 3.2, 0), SW11=(6.4, 14, 0), SW9=(59.6, 14, 0), SW10=(59.6, 25, 0), D5=(6.5, 25.5, 0), D3=(6.5, 29, 0), D4=(6.5, 32.5, 0),
 SW1=(14.4, 58, 0), SW2=(14.4, 74, 0), SW3=(6.4, 66, 0), SW4=(22.4, 66, 0), SW5=(56.5, 60.5, 0), SW6=(45, 67, 0), SW7=(24.5, 87, 0), SW8=(35.5, 87, 0),
 H1=(3.5, 3.5, 0), H2=(62.5, 3.5, 0), H3=(3.5, 96.5, 0), H4=(58.2, 92, 0),
 # BACK: Luckfox in the middle, screen supply parts at the screen plug
 U5=(33, 31.13, 180, 1), C10=B(44.9, 4, -90), C9=B(46.6, 4, -90), R15=B(45.75, 7, 0),
 # power line, everything centred on u = 54. Charger: capacitors at one end, resistors at the other, LED resistors under their pins
 J1=B(54, 3.5, 180), R2=B(52.73, 10.6, -90), R1=B(55.27, 10.6, -90), U1=B(54, 16.6, -90),
 C1=B(49.9, 15, -90), C2=B(49.9, 18.2, 90), R3=B(58.1, 15, -90), R8=B(58.1, 18.2, 90), R5=B(53.15, 22.2, -90), R4=B(54.85, 22.2, -90),
 # USB or battery -> on/off: two equal transistors in one row, gate parts straight above
 D1=B(48.6, 24.8, 180), Q1=B(47.3, 30, 90), C4=B(50.65, 29.9, -90), Q2=B(54, 30, -90), C5=B(54, 25.4), R9=B(54, 27), R10=B(57.8, 27), SW12=B(64.2, 27, 90),
 # booster: coil and diode in one row, chip and capacitors in the next, feedback under the chip
 D2=B(48, 35.3), L1=B(54, 35.3, 180), C7=B(46.6, 39.6, -90), C8=B(49.1, 39.6, -90), U3=B(54, 39.6), C6=B(57.3, 39.6, -90), R11=B(52, 43.4, 90), R12=B(53.7, 43.4, -90),
 R13=B(60.6, 39.6, -90), R14=B(62.3, 39.6, 90), C11=B(64, 39.6, 90), J2=B(53, 49.8),
 # sound, centred on u = 12: two equal columns down into the amplifier, speaker below
 R18=B(10.5, 22.4, -90), R16=B(12.2, 22.4, -90), C14=B(8.8, 25.5, -90), C15=B(10.5, 25.5, -90), C13=B(12.2, 25.5, -90), C12=B(13.9, 25.5, -90),
 R19=B(10.5, 28.6, -90), R17=B(12.2, 28.6, -90), R20=B(13.9, 28.6, 90), U4=B(12, 33.4, -90), C17=B(12, 37.5), C16=B(12, 39.1), J4=B(10.73, 43.5))
b = pcbnew.NewBoard(OUT) if hasattr(pcbnew, 'NewBoard') else pcbnew.BOARD()
b.SetCopperLayerCount(2)
n = parse(open(NET, encoding='utf8').read()); nets = {}; pinnet = {}
for x in kids(kids(n, 'nets')[0], 'net'):
    nm = kids(x, 'name')[0][1]; ni = pcbnew.NETINFO_ITEM(b, nm); b.Add(ni); nets[nm] = ni
    for k in kids(x, 'node'): pinnet[kids(k, 'ref')[0][1], kids(k, 'pin')[0][1]] = nm
stamp = {kids(c, 'ref')[0][1]: kids(c, 'tstamps')[0][1] for c in kids(kids(n, 'components')[0], 'comp')}
for r, p in P.items():
    lib, name = p['fp'].split(':')
    f = pcbnew.FootprintLoad((KD + '/' if lib == 'retro_pocket' else FPD) + lib + '.pretty', name)
    f.SetFPID(pcbnew.LIB_ID(lib, name)); f.SetReference(r); f.SetValue(p['val']); f.SetPath(pcbnew.KIID_PATH('/' + stamp[r]))
    b.Add(f); q = POS[r]; f.SetPosition(V(q[0], q[1]))
    if len(q) > 3: f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(q[2])
    if p['lcsc']: f.SetField('LCSC', p['lcsc']); [x.SetVisible(False) for x in f.GetFields() if x.GetName() == 'LCSC']
    for d in f.Pads():
        k = (r, d.GetNumber())
        if k in pinnet: d.SetNet(nets[pinnet[k]])
        if r[0] == 'H' or r == 'J1' and d.GetNumber() == 'SH': d.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    f.Value().SetVisible(False)
def seg(x0, y0, x1, y1, l=pcbnew.Edge_Cuts, w=.1):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); s.SetLayer(l); s.SetWidth(MM(w)); b.Add(s)
def arc(cx, cy, r, a0, a1, l=pcbnew.Edge_Cuts, w=.1):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC); pt = lambda a: V(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    s.SetArcGeometry(pt(a0), pt((a0 + a1) / 2), pt(a1)); s.SetLayer(l); s.SetWidth(MM(w)); b.Add(s)
def circ(x, y, r, l=pcbnew.F_SilkS, w=.2):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_CIRCLE); s.SetCenter(V(x, y)); s.SetEnd(V(x + r, y)); s.SetLayer(l); s.SetWidth(MM(w)); b.Add(s)
def text(t, x, y, h=1., l=pcbnew.F_SilkS, a=0, bold=False, th=None):
    T = pcbnew.PCB_TEXT(b); T.SetText(t); T.SetPosition(V(x, y)); T.SetLayer(l); T.SetTextSize(pcbnew.VECTOR2I(MM(h), MM(h))); T.SetTextThickness(MM(th or h * (.2 if bold else .15))); T.SetTextAngleDegrees(a)
    if l == pcbnew.B_SilkS: T.SetMirrored(True)
    b.Add(T)
# outline: small corners, one big corner bottom right
R, B = 5., 16.
seg(R, 0, W - R, 0); arc(W - R, R, R, -90, 0); seg(W, R, W, H - B); arc(W - B, H - B, B, 0, 90); seg(W - B, H, R, H); arc(R, H - R, R, 90, 180); seg(0, H - R, 0, R); arc(R, R, R, 180, 270)
# speaker slots
D = math.radians(60); ux, uy = math.cos(D), -math.sin(D); SL = 7.5; r = .9
for i in range(4):
    cx, cy = 45.4 + i * 3.6, 84.
    px, py = -uy * r, ux * r
    a, c = (cx + ux * SL, cy + uy * SL), (cx - ux * SL, cy - uy * SL)
    seg(a[0] + px, a[1] + py, c[0] + px, c[1] + py); seg(a[0] - px, a[1] - py, c[0] - px, c[1] - py)
    arc(*a, r, -60 - 90, -60 + 90); arc(*c, r, 120 - 90, 120 + 90)
# ground areas both sides
for l in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b); z.SetLayer(l); z.SetNet(nets['GND']); o = z.Outline(); o.NewOutline()
    for q in ((.4, .4), (W - .4, .4), (W - .4, H - .4), (.4, H - .4)): o.Append(V(*q))
    z.SetLocalClearance(MM(.2)); z.SetMinThickness(MM(.2)); z.SetThermalReliefGap(MM(.25)); z.SetThermalReliefSpokeWidth(MM(.4)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
# heat vias under the charger
for i in (-1.2, 0, 1.2):
    for j in (-.7, .7):
        v = pcbnew.PCB_VIA(b); v.SetPosition(V(POS['U1'][0] + i, POS['U1'][1] + j)); v.SetWidth(MM(.6)); v.SetDrill(MM(.3)); v.SetNet(nets['GND']); b.Add(v)
# short, sure connections made by hand before the router starts (all on the back)
def pad(r, n): return next(d.GetPosition() for d in b.FindFootprintByReference(r).Pads() if n in (d.GetNumber(), d.GetNetname().strip('/')))
def U(u, y): return V(W - u, y)
def link(net, *pts, w=.6, l=pcbnew.B_Cu):
    n = next(v for k, v in nets.items() if k.strip('/') == net)
    for p, q in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(p); t.SetEnd(q); t.SetWidth(MM(w)); t.SetNet(n); t.SetLayer(l); b.Add(t)
def via(p, w=.6, d=.3, net='GND'):
    v = pcbnew.PCB_VIA(b); v.SetPosition(p); v.SetWidth(MM(w)); v.SetDrill(MM(d)); v.SetNet(next(v for k, v in nets.items() if k.strip('/') == net)); b.Add(v)
# pairs of parts that share one ground hole between them
for p, ends in ((U(54, 11.42), ('R1', 'R2')), (U(49.9, 16.6), ('C1', 'C2')), (U(58.1, 16.6), ('R3', 'R8'))):
    via(p); [link('GND', pad(e, 'GND'), p, w=.5) for e in ends]
for r, n, p in (('U3', '2', U(54, 39.6)), ('U4', '7', U(12.33, 34))): via(p); link('GND', pad(r, n), p, w=.35)
# battery: wide track on the front, from the plug to the charger and the power switch
via(U(46.8, 27.5), .7, .3, 'BAT+'); via(U(47.8, 27.5), .7, .3, 'BAT+'); via(U(49.4, 20.4), .7, .3, 'BAT+'); via(U(50.4, 20.4), .7, .3, 'BAT+')
link('BAT+', pad('Q1', 'BAT+'), U(47.3, 27.5), w=1); link('BAT+', U(46.8, 27.5), U(47.8, 27.5), w=.7); link('BAT+', pad('C2', 'BAT+'), U(49.9, 20.4), w=.8); link('BAT+', U(49.4, 20.4), U(50.4, 20.4), w=.7)
link('BAT+', U(49.4, 20.4), U(50.4, 20.4), w=.7, l=pcbnew.F_Cu); link('BAT+', U(49.9, 20.4), U(47.3, 23), U(47.3, 44.1), pad('J2', 'BAT+'), w=1.6, l=pcbnew.F_Cu); link('BAT+', U(46.8, 27.5), U(47.8, 27.5), w=.7, l=pcbnew.F_Cu)
# USB power from both sides of the plug down to both power pins of the charger
q = sorted((d.GetPosition() for d in b.FindFootprintByReference('J1').Pads() if d.GetNetname().strip('/') == 'VBUS'), key=lambda v: -v.x)
link('VBUS', q[0], U(51.55, 9), U(51.55, 12.9), pad('U1', '4'), w=.5); link('VBUS', q[-1], U(56.6, 9), U(56.6, 10.8), U(59.5, 13.3), U(59.5, 18), pad('R8', 'VBUS'), pad('U1', '8'), w=.5)
via(U(51.3, 9.2), .7, .3, 'VBUS'); via(U(56.75, 9.2), .7, .3, 'VBUS'); link('VBUS', U(51.3, 9.2), U(56.75, 9.2), w=.8, l=pcbnew.F_Cu)
# booster: switching node, output and its ground return
u, l, d = pad('U3', 'LX'), pad('L1', 'LX'), pad('D2', 'LX'); link('LX', d, l, pcbnew.VECTOR2I(u.x, l.y), u, w=.8)
link('+5V', pad('D2', '+5V'), U(46.6, 36), pad('C7', '+5V'), pad('C8', '+5V'), w=1)
link('GND', pad('C7', 'GND'), pad('C8', 'GND'), U(50.6, 40.5), U(51.5, 39.6), pad('U3', '2'), w=.6)
# artwork
F, K = pcbnew.F_SilkS, pcbnew.B_SilkS
def back(t, u, y, h=1., bold=False): text(t, W - u, y, h, K, bold=bold)
def box(u0, y0, u1, y1, w=.15):
    for q in ((u0, y0, u1, y0), (u1, y0, u1, y1), (u1, y1, u0, y1), (u0, y1, u0, y0)): seg(W - q[0], q[1], W - q[2], q[3], K, w)
# front
k, m = 4.5, 12.6; DX, DY = 14.4, 66
c = [(-k, -m), (k, -m), (k, -k), (m, -k), (m, k), (k, k), (k, m), (-k, m), (-k, k), (-m, k), (-m, -k), (-k, -k)]
for i in range(12): seg(DX + c[i][0], DY + c[i][1], DX + c[(i + 1) % 12][0], DY + c[(i + 1) % 12][1], F, .25)
circ(DX, DY, 2.2); circ(56.5, 60.5, 5.2, w=.3); circ(45, 67, 5.2, w=.3)
text('A', 62, 65.6, 2, bold=True); text('B', 50.5, 72.1, 2, bold=True)
text('SELECT', 24.5, 91.2, 1.2, bold=True); text('START', 35.5, 91.2, 1.2, bold=True)
text('RETRO', 33, 49.6, 2.2, bold=True); text('POCKET', 33, 52.8, 1.5, bold=True)
text('MENU', 6.4, 18.2, 1.1, bold=True); text('VOL +', 59.6, 18.2, 1.1, bold=True); text('VOL -', 59.6, 29.2, 1.1, bold=True)
text('POWER', 11.3, 25.5, .9); text('CHARGE', 11.7, 29, .9); text('FULL', 10.6, 32.5, .9)
text('ON', 1.8, 21.3, .8, bold=True); text('OFF', 1.9, 32.7, .8, bold=True)
# back
back('ON', 64, 21.7, .8, True); back('OFF', 63.8, 32.3, .8, True)
back('LUCKFOX PICO', 33, 16, 1.4, True); back('USB THIS END', 33, 13.6, 1.); back('CHIPS FACE YOU', 33, 18.3, 1.)
back('CHARGER', 62.1, 16.6, .8, True); back('5V BOOST', 61.5, 35.3, .8, True); back('SOUND', 11.35, 19.7, .8, True)
back('BAT+', 50.3, 47.3, 1, True); back('GND', 57.4, 47.3, 1, True); back('SPK+', 9.5, 46, .9, True); back('SPK-', 14.5, 46, .9, True)
box(28, 58.4, 59, 98.4); back('BATTERY', 43.5, 70, 2, True); back('3.7 V LiPo, up to 30 x 40 mm', 43.5, 73, 1.); back('800 mAh or more', 43.5, 75, 1.); back('WITH PROTECTION CIRCUIT ONLY', 43.5, 78, 1.1, True); back('CHECK + AND - FIRST', 43.5, 80, 1.1, True)
back('RETRO POCKET rev D', 43.5, 86.5, 1.4, True); back('Luckfox Pico game console 2026-12', 43.5, 89, .9)
b.GetTitleBlock().SetTitle('Retro Pocket'); b.GetTitleBlock().SetRevision('D')
ds = b.GetDesignSettings(); ds.m_CopperEdgeClearance = MM(.3); ds.m_MinClearance = MM(.13); ds.m_TrackMinWidth = MM(.15); ds.m_ViasMinSize = MM(.5); ds.m_HoleToHoleMin = MM(.25)
# part names are only in the assembly drawing (Fab layer), not on the board
for f in b.GetFootprints(): f.Reference().SetVisible(False)
b.Save(OUT)
# overlap check on the same side
import itertools
def bb(f):
    c = f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd).BBox(); return [pcbnew.ToMM(v) for v in (c.GetLeft(), c.GetTop(), c.GetRight(), c.GetBottom())]
L = [(f.GetReference(), f.IsFlipped(), bb(f)) for f in b.GetFootprints()]
for (r1, s1, a), (r2, s2, c) in itertools.combinations(L, 2):
    if s1 == s2 and a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]: print('overlap', r1, r2)
print('footprints', len(L), 'nets', len(nets))
