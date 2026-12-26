"""Builds all printed parts and the real parts around them, checks them, writes STL. usage: python -I build.py"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from params import *
import numpy as np, trimesh, math
from manifold3d import Manifold as M, CrossSection as C, JoinType, FillRule, set_circular_segments
from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
RJ = JoinType.Round
X = lambda x: x - 33.; Y = lambda y: 50. - y
def ex(cs, z0, z1): return M.extrude(cs, z1 - z0).translate([0, 0, z0])
def ci(x, y, r, n=64): return C.circle(r, n).translate([X(x), Y(y)])
def re(x0, y0, x1, y1, r=0):                            # rectangle in board positions
    c = C.square([x1 - x0 - 2 * r, y1 - y0 - 2 * r], True).translate([X((x0 + x1) / 2), Y((y0 + y1) / 2)])
    return c.offset(r, RJ, 2, 48) if r else c
def off(cs, d): return cs.offset(d, RJ, 2, 64) if abs(d) > 1e-6 else cs
def loft(cs, pts):                                      # round outer edge: pts = (z, inset); the outline is convex, so hulls are exact
    s = [ex(off(cs, -i), z, z + .002) for z, i in pts]
    return M.batch_boolean([M.batch_hull([a, b]) for a, b in zip(s, s[1:])], OPA)
from manifold3d import OpType; OPA = OpType.Add
def taper(cs, z0, d0, z1, d1, st=.1):                   # sloped wall for any shape, in 0.1 steps
    n = max(1, round(abs(z1 - z0) / st)); o = []
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n; o.append(ex(off(cs, d0 + (d1 - d0) * (i + .5) / n), min(a, b) - .013, max(a, b) + .013))
    return M.batch_boolean(o, OPA)
def cap(a, b, r): return C.batch_hull([ci(*a, r), ci(*b, r)])
def text(s, x, y, h, bold=True, sp=0):
    p = TextPath((0, 0), s, size=10, prop=FontProperties(family='DejaVu Sans', weight='bold')); g = [np.array(q)[:-1] for q in p.to_polygons() if len(q) > 3]
    c = C(g, FillRule.EvenOdd); b = c.bounds(); k = h / (TextPath((0, 0), 'H', size=10, prop=FontProperties(family='DejaVu Sans', weight='bold')).get_extents().height)
    return c.translate([-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2]).scale([k, k]).translate([X(x), Y(y)])

def weld(m, dg=3):                                       # one shared point per corner, without zero-size or doubled faces
    g = m.to_mesh(); v = np.asarray(g.vert_properties)[:, :3].astype(float).round(dg); u, ix = np.unique(v, axis=0, return_inverse=True); fc = ix.reshape(-1)[np.asarray(g.tri_verts)]
    fc = fc[(fc[:, 0] != fc[:, 1]) & (fc[:, 1] != fc[:, 2]) & (fc[:, 0] != fc[:, 2])]
    k = {}
    for i, t in enumerate(map(tuple, fc)):
        j = tuple(sorted(t)); par = (t.index(j[1]) - t.index(j[0])) % 3 == 1; o = k.setdefault(j, ([], [])); o[par].append(i)
    keep = [i for p, q in k.values() for i in (p[len(q):] if len(p) > len(q) else q[len(p):])]
    return trimesh.Trimesh(u, fc[sorted(keep)], process=False)
def clean(m):
    for tol in (.005, .01, .015, .02, .03, .04):
        q = m.simplify(tol)
        for dg in (4, 3, 2):
            if weld(q, dg).is_watertight: DG[id(q)] = dg; return q
    return m.simplify(.01)
DG = {}
# ---- outline of the board: three small corners and one big one
board2 = C.batch_hull([ci(R_SMALL, R_SMALL, R_SMALL, 128), ci(BW - R_SMALL, R_SMALL, R_SMALL, 128), ci(R_SMALL, BH - R_SMALL, R_SMALL, 128), ci(BW - R_BIG, BH - R_BIG, R_BIG, 256)])
outer, inner = off(board2, GAP + WALL), off(board2, GAP)

cross = lambda a, w: re(DPAD[0] - a, DPAD[1] - w, DPAD[0] + a, DPAD[1] + w, .8) + re(DPAD[0] - w, DPAD[1] - a, DPAD[0] + w, DPAD[1] + a, .8)
shapes = {}
for n, (x, y) in CAPS.items():
    shapes[n] = ci(x, y, 4.7, 96) if n in 'AB' else cap((x - 2.6, y), (x + 2.6, y), 1.7) if n in ('SELECT', 'START') else ci(x, y, 2.7)
shapes['DPAD'] = cross(11.4, 4.3)

# ---- FRONT SHELL (printed face down)
f = loft(outer, [(0, 0), (FACE - 3., 0), (FACE - 1.8, .25), (FACE - .9, .8), (FACE - .002, 1.7)])
f -= ex(inner, -1, FACE_IN)
f += M.batch_boolean([ex(ci(x, y, 3.2), 0, FACE_IN + .5) for x, y in HOLES], OPA)
f += ex(re(4.3, 23.4, 8.7, 34.6, .8), 1.1, FACE_IN + .5)                         # light guide for the three LEDs
f -= ex(off(inner, LIP_T + LIP_C) - off(inner, -.4), -1, LIP_H + .2)             # groove for the back shell's lip
for x, y in HOLES: f -= ex(ci(x, y, PILOT / 2), -1, FACE - 1.3)
gl = re(SCR_X - SCR_W / 2, GLASS_Y, SCR_X + SCR_W / 2, GLASS_Y + GLASS_H)
f -= ex(off(gl, GLASS_C), 1, GLASS_REC)
win = re(SCR_X - WIN / 2, ACT_Y - WIN / 2, SCR_X + WIN / 2, ACT_Y + WIN / 2, .6)
f -= ex(win, 5, 9) + taper(win, GLASS_REC + .3, 0, FACE + .01, .9)
for n, s in shapes.items():
    c = .5 if n == 'DPAD' else HOLE_C
    f -= ex(off(s, c), 5, 9) + taper(s, FACE_IN - .01, FLANGE + c, FACE_IN + FLANGE, c)
for (x, y) in LEDS: f -= ex(ci(x, y, 1.), 5, 9) + ex(re(x - 1.4, y - 1.25, x + 1.4, y + 1.25), 0, 5)
for a, b in SLOTS: f -= ex(cap(a, b, .9), 5, 9)
ink = text('RETRO POCKET', 33, 47., 3.) + text('A', 63.2, 65.6, 2.6) + text('B', 51.6, 72.2, 2.6) + text('SELECT', 24.5, 91.6, 1.7) + text('START', 35.5, 91.6, 1.7) \
    + text('MENU', 6.9, 19.1, 1.7) + text('+', 59.6, 19.3, 2.2) + text('–', 59.6, 30.2, 2.2)
f -= ex(ink, FACE - .6, 9)

# ---- BACK SHELL (printed on its back)
b = loft(outer, [(BACK, 2.2), (BACK + 1.3, 1.), (BACK + 2.6, .35), (BACK + 4., 0), (-.002, 0)])
b -= ex(inner, BACK_IN + .8, 1) + taper(inner, BACK_IN, -.8, BACK_IN + .8, 0)
b += ex(off(inner, LIP_T) - inner, -1, LIP_H)                                    # lip, sits inside the front shell
for x, y in HOLES:
    p = ex(ci(x, y, 4.25), BACK + .5, SEAT + 1.2) + taper(ci(x, y, 3.2), SEAT + 1.2, 1.05, SEAT + 1.9, 0) + ex(ci(x, y, 3.2), SEAT + 1.5, -BT)
    b += p ^ (ex(outer, SEAT - 30, 5) - ex(off(outer, 0) - off(inner, .3), -2 * BT, 5))
b += ex(re(38.4, 59., 39.9, 97.), BACK_IN - .5, -BT)                              # rib: holds the board's middle, parts battery and speaker
b += ex(re(-.8, 60, 1., 74), BACK_IN - .5, -BT) + ex(re(65., 56, 66.8, 72), BACK_IN - .5, -BT)
b += ex(re(38.4, 88., 53., 89.5), BACK_IN - .5, -BT - SPK[4] - .2 + 3)           # speaker stop
b += ex(re(19., 61.2, 34., 62.4), BACK_IN - .5, BACK_IN + 4)                       # battery stop, below its plug
b ^= loft(outer, [(BACK, 2.2), (BACK + 1.3, 1.), (BACK + 2.6, .35), (BACK + 4., 0), (LIP_H, 0)])
for x, y in HOLES: b -= ex(ci(x, y, SHANK / 2), SEAT + .25, 1) + ex(ci(x, y, HEAD / 2), BACK - 1, SEAT)   # a 0.25 skin stays, so the screw seat prints without support
for i in range(6): b -= ex(cap((26.5, 22 + i * 4.5), (39.5, 22 + i * 4.5), .8), BACK - 1, BACK_IN + .1)   # air for the processor

# ---- openings through the walls
def side_y(x, z, w, h, y0, y1, r=1.5):                   # opening in the top wall, along y
    c = C.square([w - 2 * r, h - 2 * r], True).offset(r, RJ, 2, 48)
    return M.extrude(c, y1 - y0).rotate([90, 0, 0]).translate([X(x), Y(y0), z])   # extrudes towards smaller Y = larger board y
LFZ = -BT - LF_STACK - 1.6
cut = side_y(USB[0], -BT - 1.65, 12.8, 7., -9, .2, 2.) + side_y(LF_X, LFZ + .1, 12.8, 7.0, -9, 3., 2.)
def box(x0, y0, z0, x1, y1, z1): return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([X(x0), Y(y1), z0])
pw = M.hull(box(-.9, PWR[1] - 3.3, -BT - 1.9, .1, PWR[1] + 3.3, -.35) + box(-3., PWR[1] - 5., -BT - 4., -2.6, PWR[1] + 5., 1.6))
cut += pw
f -= cut; b -= cut + box(-1.35, 23.7, -3.2, 0, 30.3, 3)                       # and the switch lever's way down when the board goes in

# ---- BUTTONS (printed top down)
parts = {}
for n, s in shapes.items():
    d = n == 'DPAD'; top = CAP_TOP + (.3 if n in 'AB' else 0)
    lo = 3.9 if d else 4.5; fl = FACE_IN - (.8 if d else .25)                     # the cross rocks, so it gets more room
    c = ex(s, lo, top - .5) + taper(s, top - .5, 0, top, -.5) + ex(off(s, FLANGE), lo - .03, fl - .1) + taper(s, fl - .1, FLANGE, fl - .1 + FLANGE, 0)
    if d:
        for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)): c += ex(ci(DPAD[0] + dx, DPAD[1] + dy, 1.5), SW_H + CAP_AIR, lo + .5)
        c += ex(ci(*DPAD, 1.6), .6, lo + .5) + M.hull(ex(ci(*DPAD, 1.6), .6, .61) + ex(ci(*DPAD, .8), .1, .11))   # rocking point
        c -= ex(ci(*DPAD, 2.2), top - .5, top + 1)
    else: c += ex(ci(*CAPS[n], 1.5), SW_H + CAP_AIR, lo + .5)
    parts['btn_' + n.lower()] = c
parts = dict(shell_front=f, shell_back=b, **parts)

if '--debug' in sys.argv:
    for n, m in parts.items():
        for k in m.decompose():
            if k.volume() < 100: print(n, 'piece', round(k.volume(), 3), [round(v, 2) for v in k.bounding_box()])
        q = clean(m).to_mesh(); t = weld(m)
        e, c = np.unique(t.edges_sorted, axis=0, return_counts=True); w = e[c != 2]
        if len(w): print(n, 'odd edges', len(w), 'counts', set(c.tolist()), t.vertices[w[:4]].round(3).tolist())
    sys.exit()
# ---- the real parts, as simple blocks, for the fit check and the pictures
real = dict(board=ex(board2 - C.batch_boolean([ci(x, y, 1.35) for x, y in HOLES] + [cap(p, q, .9) for p, q in SLOTS], OPA), -BT, 0))
real['screen_board'] = ex(re(SCR_X - SCR_W / 2, SCR_TOP, SCR_X + SCR_W / 2, SCR_TOP + SCR_H), SCR_GAP, SCR_GAP + SCR_T) + ex(re(22.8, 1.9, 43.2, 4.5), 0, SCR_GAP + .01) + ex(re(23, 2, 43, 4.4), SCR_GAP, SCR_GAP + SCR_T + 1.3)
real['glass'] = ex(gl, SCR_GAP + SCR_T, GLASS_Z)
real['picture'] = ex(re(SCR_X - ACT / 2, ACT_Y - ACT / 2, SCR_X + ACT / 2, ACT_Y + ACT / 2), GLASS_Z, GLASS_Z + .03)
sw = [(DPAD[0] + a, DPAD[1] + b_) for a, b_ in ((8, 0), (-8, 0), (0, 8), (0, -8))] + list(CAPS.values())
real['switches'] = M.batch_boolean([ex(re(x - 2.55, y - 2.55, x + 2.55, y + 2.55), 0, 1.2) + ex(ci(x, y, 1.), 1, SW_H) for x, y in sw], OPA)
real['leds'] = M.batch_boolean([ex(re(x - .8, y - .4, x + .8, y + .4), 0, .7) for x, y in LEDS], OPA)
lx0, lx1, ly0, ly1 = LF_X - LF_W / 2, LF_X + LF_W / 2, LF_Y - LF_L / 2, LF_Y + LF_L / 2
real['luckfox'] = box(lx0, ly0, -BT - LF_STACK, lx1, ly1, -BT - LF_STACK + 1) + box(LF_X - 4.5, ly0 - 1.3, -BT - LF_STACK - 3.2, LF_X + 4.5, ly0 + 6, -BT - LF_STACK) \
    + box(LF_X - 7, ly0 + 8, -BT - LF_STACK - 1.5, LF_X + 7, ly1 - 14, -BT - LF_STACK) + box(LF_X - 6, ly1 - 13, -BT - LF_STACK - 1.6, LF_X + 6, ly1 + 1.5, -BT - LF_STACK)
real['sockets'] = M.batch_boolean([box(LF_X + s * 8.89 - 1.25, LF_Y - 25.4, -BT - LF_STACK + 1, LF_X + s * 8.89 + 1.25, LF_Y + 25.4, -BT) for s in (-1, 1)], OPA)
real['usb_c'] = box(7.5, -.35, -BT - 3.3, 16.5, 7.2, -BT)
real['power_switch'] = box(.4, 23, -BT - 1.4, 3.2, 31, -BT) + box(-1.1, 25.2, -BT - 1.2, .5, 26.8, -BT - .3)
real['small_parts'] = box(9.7, 33, -BT - 3, 14.3, 37.6, -BT) + box(14.5, 33.5, -BT - 2.4, 21.6, 37.1, -BT) + box(13.8, 23, -BT - 2.4, 20.9, 26.6, -BT) + box(9.5, 13, -BT - 1.7, 14.5, 20.2, -BT) + box(52.2, 30.5, -BT - 1.1, 55.8, 36.3, -BT)
real['battery_plug'] = box(9, 48, -BT - 5., 17, 57., -BT) + box(9.6, 56., -BT - 4.6, 15.4, 62., -BT - .4)
bx, by, bw, bh, bt = BATT; real['battery'] = box(bx + .3, by + .3, BACK_IN + .4, bx + bw - .3, by + bh - .3, BACK_IN + .4 + bt)
sx, sy, sw_, sh, st = SPK; real['speaker'] = box(sx + .2, sy + .2, -BT - .8 - 4.5, sx + sw_ - .2, sy + sh - .2, -BT - .8)
real['screws'] = M.batch_boolean([ex(ci(x, y, 2.3), SEAT - 1.8, SEAT) + ex(ci(x, y, 1.0), SEAT, SEAT + 12) for x, y in HOLES], OPA)
real['usb_cables'] = M.batch_boolean([side_y(USB[0], -BT - 1.65, 12., 6.4, -20, -.6), side_y(LF_X, LFZ, 12., 6.4, -20, 2.7)], OPA)

# ---- checks
bad = 0
def chk(t, ok, info=''):
    global bad
    bad += not ok; print('ok  ' if ok else 'BAD ', t, info)
def tm(m):
    q = m.to_mesh(); return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=False)
os.makedirs(ROOT + '/stl/real', exist_ok=True); os.makedirs(ROOT + '/print/parts', exist_ok=True)
for n, m in parts.items():
    m = clean(m); parts[n] = m; k = [x for x in m.decompose() if x.volume() > .01]
    t = weld(m, DG.get(id(m), 3)); chk(n + ' one closed body', len(k) == 1 and t.is_watertight, f'{len(k)} bodies, {m.volume() / 1000:.1f} cm3, ' + ' x '.join(f'{v:.1f}' for v in t.extents))
    t.export(f'{ROOT}/stl/{n}.stl')
    p = t.copy()
    if n != 'shell_back': p.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [0, 1, 0]))
    p.apply_translation([*(-p.bounds.mean(0)[:2]), -p.bounds[0][2]]); p.export(f'{ROOT}/print/parts/{n}.stl')
    flat = p.area_faces[(p.face_normals[:, 2] < -.99) & (p.triangles_center[:, 2] < .05)].sum(); dn = p.face_normals[:, 2]; c = p.triangles_center
    chk('   flat on the bed', flat > (3 if n.startswith('btn') else 1500), f'{flat:.0f} mm2')
for n, m in real.items(): tm(m).export(f'{ROOT}/stl/real/{n}.stl')
A = {**parts, **real}; ks = list(A)
allow = {('shell_front', 'screws'), ('board', 'screws'), ('shell_back', 'screws')}                          # threads cut into the plastic
for i, a in enumerate(ks):
    for c in ks[i + 1:]:
        if a in real and c in real and c not in ('battery', 'speaker', 'screws') and a not in ('battery', 'speaker'): continue
        v = (A[a] ^ A[c]).volume()
        if v > .02 and (a, c) not in allow: chk(f'{a} / {c} apart', False, f'overlap {v:.2f} mm3')
v = (parts['shell_back'] ^ real['screws']).volume(); chk('screws only pierce the four thin skins', v < 3.5, f'{v:.2f} mm3')
print('collisions checked:', len(ks), 'parts')
def gap(a, c, lim, t): d = A[a].min_gap(A[c], 5.); chk(t, d >= lim, f'{d:.2f} mm (at least {lim})')
gap('shell_front', 'glass', .25, 'air around the glass'); gap('shell_front', 'screen_board', .3, 'air around the screen board'); gap('shell_back', 'luckfox', .4, 'air behind the Luckfox')
gap('shell_back', 'battery', .2, 'air around the battery'); gap('battery', 'battery_plug', .5, 'battery to its plug'); gap('battery', 'luckfox', .5, 'battery to Luckfox'); gap('shell_back', 'usb_cables', .15, 'cable plugs in the back shell')
gap('shell_back', 'shell_front', 0, 'shells')
up = M.batch_boolean([M.batch_boolean([real[k] for k in ('board', 'usb_c', 'power_switch', 'small_parts', 'luckfox', 'sockets', 'battery_plug')], OPA).translate([0, 0, h]) for h in np.arange(0, 22, .5)], OPA)
chk('board drops straight into the back shell', (up ^ b).volume() < .02, f'overlap {(up ^ b).volume():.2f} mm3')
up = M.batch_boolean([M.batch_boolean([real[k] for k in ('board', 'screen_board', 'glass', 'switches', 'leds')], OPA).translate([0, 0, -h]) for h in np.arange(0, 9, .5)], OPA)
chk('front shell goes on straight', (up ^ f).volume() < .02, f'overlap {(up ^ f).volume():.2f} mm3')
for n in parts:
    if n.startswith('btn'):
        gap(n, 'switches', .1, n + ' rests above its switch'); gap(n, 'shell_front', .15, n + ' moves freely')
        m = A[n].translate([0, 0, -.5]) if n != 'btn_dpad' else None
        if m is not None: chk(n + ' reaches its switch', (m ^ real['switches']).volume() > .3 and (m ^ (f + real['board'] + real['screen_board'] + real['glass'])).volume() < .01, 'pressed 0.5 mm')
        else:
            for ax, s in (([1, 0, 0], 1), ([1, 0, 0], -1), ([0, 1, 0], 1), ([0, 1, 0], -1)):
                q = A[n].translate([-X(DPAD[0]), -Y(DPAD[1]), -.1]).rotate([3. * s * v for v in ax]).translate([X(DPAD[0]), Y(DPAD[1]), 0.02])
                chk('btn_dpad tilted 3 degrees', (q ^ real['switches']).volume() > .02 and (q ^ f).volume() < .02, f'switch {(q ^ real["switches"]).volume():.2f}, shell {(q ^ f).volume():.3f}')
print('outside size', [round(v, 1) for v in (tm(f + b)).extents], '| PROBLEMS:', bad); sys.exit(bad > 0)
