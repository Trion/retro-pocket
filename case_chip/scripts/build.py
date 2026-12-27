"""New back shell (and TPU cover) for the board with the bare RV1103 chip. The front shell and all buttons are the ones of the 19 mm case and stay as they are.
board_parts.json: space of every part on the back, from the board's 3D model: x0, y0, x1, y1, deepest z. usage: python build.py"""
import os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(H); P = os.path.dirname(OUT)
CS = next(d for d in (P + '/case_pocket/scripts', P + '/case/scripts') if os.path.exists(P + '/case_pocket') or d.endswith('/case/scripts'))
src = open(CS + '/build.py', encoding='utf8').read().replace('__file__', repr(CS + '/build.py')); part = lambda a, b: src.split(a)[1].split(b)[0]
exec(src.split('# ---- BACK SHELL')[0])                                          # helpers, outline, front shell
exec(part('# ---- openings through the walls\n', 'LFZ =')); exec('def box' + part('def box', '\npw ='))
# ---- sizes of this board
CARD = (45.3, 56.6)                                                              # card slot from the 3D model of the DM3AT socket, not from a real one
CX, SOCK_Z = sum(CARD) / 2, -BT - 1.8                                            # back of the card socket
REC = (57., 50.5)                                                                # RECOVERY switch
PLUG = (32., 55., 38., 62.)                                                      # battery plug, below its socket
# ---- back shell (printed on its back)
edge = [(BACK, 2.2), (BACK + 1.3, 1.), (BACK + 2.6, .35), (BACK + 4., 0)]
b = loft(outer, edge + [(-.002, 0)])
b -= ex(inner, BACK_IN + .8, 1) + taper(inner, BACK_IN, -.8, BACK_IN + .8, 0)
b += ex(off(inner, LIP_T) - inner, -1, LIP_H)
for x, y in HOLES:
    p = ex(ci(x, y, 4.25), BACK + .5, SEAT + 1.2) + taper(ci(x, y, 3.2), SEAT + 1.2, 1.05, SEAT + 1.9, 0) + ex(ci(x, y, 3.2), SEAT + 1.5, -BT)
    b += p ^ (ex(outer, SEAT - 30, 5) - ex(off(outer, 0) - off(inner, .3), -2 * BT, 5))
b += ex(re(38.4, 64., 39.9, 97.), BACK_IN - .5, -BT)                             # rib: holds the board's middle, parts battery and speaker
b += ex(re(-.8, 60, 1., 74), BACK_IN - .5, -BT) + ex(re(65., 56, 66.8, 72), BACK_IN - .5, -BT)
b += ex(re(38.4, 88., 53., 89.5), BACK_IN - .5, -BT - SPK[4] - .2 + 3)          # speaker stop
b += ex(re(9., 61.2, 28., 62.4), BACK_IN - .5, BACK_IN + 4)                      # battery stop, beside its plug
scoop = ci(CX, -7., 9.2, 192)                                                    # room for a fingertip behind the memory card
b += ex(off(scoop, 1.5) ^ off(inner, .3), BACK + .5, SOCK_Z - .4)                # wall around it, ends just above the socket
b += ex(ci(*REC, 2.7), BACK_IN - .5, -BT - 1.5 - .9)                              # guide for a pin down to the RECOVERY switch
b ^= loft(outer, edge + [(LIP_H, 0)])
for x, y in HOLES: b -= ex(ci(x, y, SHANK / 2), SEAT + .25, 1) + ex(ci(x, y, HEAD / 2), BACK - 1, SEAT)
for i in range(6): b -= ex(cap((28.5, 20 + i * 4.5), (41.5, 20 + i * 4.5), .8), BACK - 1, BACK_IN + .1)   # air for the processor, now at (35, 29)
W2 = 6.9; slot = re(CX - W2, -9, CX + W2, .2)
card = ex(scoop, BACK - 1, SOCK_Z - .6) + M.batch_hull([ex(scoop ^ re(CX - 9, -9, CX + 9, .2), SOCK_Z - .62, SOCK_Z - .6), ex(slot, SOCK_Z + 1, SOCK_Z + 1.02)]) + ex(slot, SOCK_Z + 1, -BT - .1)
pin = ex(ci(*REC, 1.1), BACK - 1, 0) + taper(ci(*REC, 1.1), BACK - .01, .7, BACK + .7, 0)
cut = side_y(USB[0], -BT - 1.65, 12.8, 7., -9, .2, 2.)
cut += M.hull(box(-.9, PWR[1] - 3.3, -BT - 1.9, .1, PWR[1] + 3.3, -.35) + box(-3., PWR[1] - 5., -BT - 4., -2.6, PWR[1] + 5., 1.6))
mir = lambda s, x, y, h: text(s, 0, 0, h).translate([-X(0), -Y(0)]).mirror([1, 0]).translate([X(x), Y(y)])
ink = mir('SD', CX, 7.4, 3.2) + mir('RECOVERY', REC[0] - 1.5, 55.6, 2.2)
f0 = f; f = f - cut; b -= cut + card + pin + ex(ink, BACK - 1, BACK + .6) + box(-1.35, 23.7, -3.2, 0, 30.3, 3)
exec(part('# ---- BUTTONS', "if '--debug'").split('\n', 1)[1].replace('shell_back=b', 'shell_back=b'))
# ---- real parts
exec(part('# ---- the real parts, as simple blocks, for the fit check and the pictures\n', 'lx0, lx1'))
R = json.load(open(H + '/board_parts.json')); real['small_parts'] = M.batch_boolean([box(q[0], q[1], q[4], q[2], q[3], -BT) for k, q in R.items() if k not in ('J3', 'J2')], OPA)
q = R['J3']; real['card_socket'] = box(q[0], q[1], q[4], q[2], q[3], -BT); q = R['J2']; real['battery_plug'] = box(q[0], q[1], q[4], q[2], q[3], -BT) + box(PLUG[0], PLUG[1], -BT - 4.6, PLUG[2], PLUG[3], -BT - .4)
real['recovery'] = box(REC[0] - 2.55, REC[1] - 2.55, -BT - 1.2, REC[0] + 2.55, REC[1] + 2.55, -BT) + ex(ci(*REC, 1.), -BT - SW_H, -BT)
exec("real['usb_c']" + part("real['usb_c']", "real['small_parts']")); exec('bx, by, bw' + part('bx, by, bw', "real['usb_cables']"))
real['usb_cable'] = side_y(USB[0], -BT - 1.65, 12., 6.4, -20, -.6)
real['card'] = box(CARD[0] + .15, -1.2, SOCK_Z + .5, CARD[1] - .15, 14, SOCK_Z + 1.2)     # memory card, 1.2 out of the board edge: assumed
real['screen_pins'] = M.batch_boolean([box(33 + 2.54 * (i - 3.5) - .35, 2.85, -BT - 2.2, 33 + 2.54 * (i - 3.5) + .35, 3.55, -BT) for i in range(8)], OPA)
# ---- cover from the old one, with other openings
cs = open(P + '/cover_tpu/scripts/build_cover.py', encoding='utf8').read(); LF_ON = 'for x, z in ((USB[0], -BT - 1.65), (LF_X, LFZ + .1)):'; assert LF_ON in cs
code = 'CL, T' + cs.split('# ---- cover sizes\nCL, T')[1].split('c = clean(c)')[0].replace(LF_ON, 'for x, z in ((USB[0], -BT - 1.65),):').replace('PLUG', 'CPLUG').replace('(26.5, 22 +', '(28.5, 20 +').replace('(39.5, 22 +', '(41.5, 20 +')
exec(code); far = off(outer, 12)
c -= ex(off(scoop, .8) ^ far, BACK - 9, SOCK_Z - .6) + ex(re(CX - 9.6, -12, CX + 9.6, 0, 1.5), SOCK_Z - 2, -BT + .6) + ex(ci(*REC, 2.2), BACK - 9, BACK + 1)
# ---- checks
exec("bad = 0\ndef chk" + part('bad = 0\ndef chk', "os.makedirs("))
def save(m, name, path):
    m = clean(m); t = weld(m, DG.get(id(m), 3)); k = [v for v in m.decompose() if v.volume() > .01]; chk(name + ' one closed body', len(k) == 1 and t.is_watertight, f'{len(k)} bodies, {m.volume() / 1000:.1f} cm3, ' + ' x '.join(f'{v:.1f}' for v in t.extents))
    t.export(f'{OUT}/stl/{name}.stl'); p = t.copy(); p.apply_translation([*(-p.bounds.mean(0)[:2]), -p.bounds[0][2]]); p.export(path); z = p.face_normals[:, 2]; h = p.triangles_center[:, 2]
    chk('   flat on the bed', p.area_faces[(z < -.99) & (h < .05)].sum() > 3000); s = (z < -.77) & (h > .1); hs = {}
    for a, q in zip(p.area_faces[s], h[s].round(1)): hs[float(q)] = hs.get(float(q), 0) + a
    print('   undersides over 50 degrees, mm2 by height:', {k: round(v, 1) for k, v in sorted(hs.items()) if v > 1}); return m
os.makedirs(OUT + '/stl/real', exist_ok=True); os.makedirs(OUT + '/print/parts', exist_ok=True)
parts['shell_back'] = b = save(b, 'shell_back', OUT + '/print/parts/shell_back.stl'); c = save(c, 'cover', OUT + '/print/parts/cover_tpu.stl')
exec(part('# ---- openings through the walls\n', '\nf -= cut').replace('cut =', 'old_cut =').replace('cut +=', 'old_cut +=')); chk('front shell is the old one', ((f0 - old_cut) - f).volume() + (f - (f0 - old_cut)).volume() < .01)
for n, m in real.items(): tm(m).export(f'{OUT}/stl/real/{n}.stl')
for n, m in parts.items():
    if n != 'shell_back': tm(clean(m)).export(f'{OUT}/stl/real/{n}.stl')
for n, m in real.items():
    if n != 'screws': v = (b ^ m).volume(); chk(f'back shell / {n} apart', v < .02, f'{v:.2f} mm3, air {b.min_gap(m, 6.):.2f} mm')
v = (b ^ real['screws']).volume(); chk('screws only pierce the four thin skins', v < 3.5, f'{v:.2f} mm3')
for n, m in parts.items():
    if n != 'shell_back': v = (b ^ m).volume(); chk(f'back shell / {n} apart', v < .02, f'{v:.2f}')
for a in ('battery', 'speaker'):
    for k, m in real.items():
        if k not in (a, 'screws'): v = (real[a] ^ m).volume(); (v > .02) and chk(f'{a} / {k} apart', False, f'{v:.2f}')
print('battery to its plug', round(real['battery'].min_gap(real['battery_plug'], 5), 2), 'mm; battery to parts', round(real['battery'].min_gap(real['small_parts'], 9), 2), 'mm')
up = M.batch_boolean([M.batch_boolean([real[k] for k in ('board', 'usb_c', 'power_switch', 'small_parts', 'card_socket', 'recovery', 'battery_plug', 'screen_pins')], OPA).translate([0, 0, h]) for h in np.arange(0, 22, .5)], OPA); chk('board drops straight into the back shell', (up ^ b).volume() < .02, f'{(up ^ b).volume():.2f} mm3')
tip = M.cylinder(12, 5.5, 5.5, 48).translate([X(CX), Y(-6.8), SOCK_Z - 11.5]); chk('an 11 mm fingertip fits behind the card', (tip ^ b).volume() < .02 and (tip ^ c).volume() < .02, f'{(tip ^ b).volume():.2f} mm3')
needle = ex(ci(*REC, .5), BACK - 15, -BT - SW_H); chk('a 1 mm pin reaches RECOVERY', (needle ^ b).volume() + (needle ^ c).volume() < .001)
al = M.batch_boolean(list(parts.values()), OPA); chk('cover does not cut into case or buttons', (c ^ al).volume() < .02, f'{(c ^ al).volume():.3f}')
chk('cable plug passes the cover', (c ^ real['usb_cable']).volume() < .001); chk('card free of the cover', (c ^ box(CARD[0], -12, SOCK_Z, CARD[1], 0, SOCK_Z + 1.4)).volume() < .001)
print('outside size', [round(float(v), 1) for v in tm(f + b).extents], '| PROBLEMS:', bad); sys.exit(bad > 0)
