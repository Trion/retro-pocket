"""Soft TPU cover for the 19 mm Retro Pocket case. Sizes of the case come from case_pocket/scripts. usage: python build_cover.py"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(H); CS = os.path.join(os.path.dirname(OUT), 'case', 'scripts')
src = open(CS + '/build.py', encoding='utf8').read().split('# ---- the real parts')[0].replace('__file__', repr(CS + '/build.py'))
os.makedirs(OUT + '/stl', exist_ok=True); exec(src)                                               # gives the case's shapes: f, b, parts, outer, and the helpers
# ---- cover sizes
CL, T, TB = .15, 1.8, 1.6                               # room around the case per side; side wall; back
TOP, LIP = 9.6, 2.2                                     # front rim: height (buttons end at 9.0 to 9.3), how far it reaches in from the case edge
VENT, PLUG = 1.3, (14., 8.4)                            # vent half width; opening for a cable plug
fit = off(outer, CL); skin = off(outer, CL + T)
body = loft(skin, [(BACK - CL - TB, 2.5), (BACK - .4, 1.15), (BACK + .9, .4), (BACK + 2.3, 0), (6.9, 0), (8.1, .4), (9., 1.05), (TOP, 1.8)])
room = loft(fit, [(BACK - CL, 2.2), (BACK + 1.3 - CL, 1.), (BACK + 2.6 - CL, .35), (BACK + 4. - CL, 0), (FACE - 3. + CL, 0), (FACE - 1.8 + CL, .25), (FACE - .9 + CL, .8), (FACE + CL, 1.7), (FACE + CL + LIP - 1.7, LIP), (TOP + 1, LIP)])
c = body - room
for x, z in ((USB[0], -BT - 1.65), (LF_X, LFZ + .1)): c -= side_y(x, z, *PLUG, -9, .2, 2.6)
y0, y1 = PWR[1] - 6, PWR[1] + 6                         # power switch: wide funnel, a fingertip must reach 3 mm deep
c -= M.hull(box(-2.4, y0, -5.2, -2.2, y1, 2.2) + box(-5., y0 - 2.5, -7.6, -4.6, y1 + 2.5, 4.6))
for i in range(6): c -= ex(cap((26.5, 22 + i * 4.5), (39.5, 22 + i * 4.5), VENT), BACK - 5, BACK + 1)
e = GAP + WALL + CL + T
for i in range(9):                                      # finger grooves on both sides
    y = 47 + i * 4.
    for x in (-e, BW + e): c -= ex(ci(x + (-.45 if x < 0 else .45), y, 1.05, 24), -7, 6)
c = clean(c)
# ---- checks
bad = 0
def chk(t, ok, i=''):
    global bad; bad += not ok; print('ok  ' if ok else 'BAD ', t, i)
t = weld(c, DG.get(id(c), 3)); k = [q for q in c.decompose() if q.volume() > .01]
chk('one closed body', len(k) == 1 and t.is_watertight, f'{c.volume() / 1000:.1f} cm3, ' + ' x '.join(f'{v:.1f}' for v in t.extents))
al = M.batch_boolean(list(parts.values()), OPA)
chk('does not cut into case or buttons', (c ^ al).volume() < .02, f'{(c ^ al).volume():.3f} mm3')
for n in parts:
    if n.startswith('btn'): d = c.min_gap(parts[n], 9.); chk('free space beside ' + n, d > 1.5, f'{d:.2f} mm')
cab = M.batch_boolean([side_y(USB[0], -BT - 1.65, 12., 6.4, -20, -.6), side_y(LF_X, LFZ, 12., 6.4, -20, 2.7)], OPA)
chk('cable plugs pass', c.min_gap(cab, 5.) > .5, f'{c.min_gap(cab, 5.):.2f} mm')
v = M.batch_boolean([ex(cap((26.5, 22 + i * 4.5), (39.5, 22 + i * 4.5), .8), BACK - 9, BACK_IN) for i in range(6)], OPA); chk('air slots open', (c ^ v).volume() < .001)
for n, q in (('power switch', box(-9, 23.7, -2.8, -2.5, 30.3, .3)), ('screen', ex(win, 8, 20)), ('sound slots', M.batch_boolean([ex(cap(a, d, .9), 8, 20) for a, d in SLOTS], OPA))): chk(n + ' open', (c ^ q).volume() < .001)
o, w = outer.bounds(), off(fit, -LIP).bounds(); print('stretch needed over the case: ', round((o[3] - o[1]) - (w[3] - w[1]), 1), 'mm of', round(o[3] - o[1], 1))
p = t.copy(); p.apply_translation([*(-p.bounds.mean(0)[:2]), -p.bounds[0][2]]); z = p.face_normals[:, 2]; m = p.triangles_center[:, 2]
chk('flat on the bed', p.area_faces[(z < -.99) & (m < .05)].sum() > 3000)
s = (z < -.77) & (m > .1); print('steep undersides (over 50 deg):', round(p.area_faces[s].sum(), 1), 'mm2 at heights', sorted(set(m[s].round(0).tolist())))
t.export(OUT + '/stl/cover.stl'); p.export(OUT + '/print/parts/cover_tpu.stl')
print('PROBLEMS:', bad); sys.exit(bad > 0)
