"""Makes the tracks straight: every piece of track between two fixed points (pad, via, branch) is laid again with the fewest corners.
Only 45 and 90 degree directions, no change of layer, vias, pads or locked tracks; clearances are kept. Three calls:
  KiCad python  straighten.py out <board> <data.json>
  python        straighten.py run <data.json> <result.json>      (needs shapely)
  KiCad python  straighten.py in  <board> <result.json> <new board>"""
import time, sys, json, math, collections
SKIP = ('USB_DP', 'USB_DM', 'USB_C_P', 'USB_C_N', 'XIN', 'XOUT', 'XTAL2')   # drawn by hand on purpose
KEEP = ('Net-(D1-K)',)   # no room to go to the middle of the via
QUIET = 'B.Cu', 'Y1'   # no foreign track around the crystal
def out(board, data):
    import pcbnew; b = pcbnew.LoadBoard(board); f = lambda v: v / 1e6; xy = lambda p: (f(p.x), f(p.y)); L = {pcbnew.F_Cu: 'F.Cu', pcbnew.B_Cu: 'B.Cu'}; d = dict(tracks=[], vias=[], pads=[], zones=[], edge=[])
    ps = lambda s: [[xy(s.Outline(i).CPoint(k)) for k in range(s.Outline(i).PointCount())] for i in range(s.OutlineCount())]
    for t in b.GetTracks():
        n = t.GetNetname()
        if t.GetClass() == 'PCB_VIA': d['vias'].append(dict(net=n, at=xy(t.GetPosition()), d=f(t.GetWidth(pcbnew.F_Cu))))
        elif t.GetLayer() in L: d['tracks'].append(dict(id=t.m_Uuid.AsString(), net=n, layer=L[t.GetLayer()], a=xy(t.GetStart()), b=xy(t.GetEnd()), w=f(t.GetWidth()), locked=t.IsLocked(), arc=t.GetClass() == 'PCB_ARC'))
    for q in b.GetFootprints():
        for p in q.Pads():
            for l, n in L.items():
                if p.IsOnLayer(l): s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, l, 0, 2000, pcbnew.ERROR_OUTSIDE); d['pads'].append(dict(ref=q.GetReference(), num=p.GetNumber(), net=p.GetNetname(), layer=n, at=xy(p.GetPosition()), poly=ps(s), hole=f(max(p.GetDrillSize().x, p.GetDrillSize().y))))
    for z in b.Zones():
        for l, n in L.items():
            if z.IsOnLayer(l) and not z.GetIsRuleArea(): s = z.GetFilledPolysList(l); d['zones'].append(dict(net=z.GetNetname(), layer=n, poly=ps(s)))
    s = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(s, False); d['edge'] = ps(s); c = b.FindFootprintByReference(QUIET[1]).GetCourtyard(pcbnew.B_CrtYd).BBox(); d['quiet'] = [f(c.GetLeft()), f(c.GetTop()), f(c.GetRight()), f(c.GetBottom())]
    d['clear'] = {str(n): f(b.GetDesignSettings().m_NetSettings.GetEffectiveNetClass(str(n)).GetClearance()) for n in b.GetNetsByName()}; json.dump(d, open(data, 'w'))
def into(board, res, new):
    import pcbnew; b = pcbnew.LoadBoard(board); r = json.load(open(res)); gone = set(r['gone']); M = lambda p: pcbnew.VECTOR2I(round(p[0] * 1e6), round(p[1] * 1e6)); nets = {str(k): n for k, n in b.GetNetsByName().items()}
    for t in list(b.GetTracks()):
        if t.m_Uuid.AsString() in gone: b.Delete(t)
    for n, l, w, p in r['lines']:
        for a, c in zip(p, p[1:]): t = pcbnew.PCB_TRACK(b); t.SetStart(M(a)); t.SetEnd(M(c)); t.SetWidth(round(w * 1e6)); t.SetLayer(b.GetLayerID(l)); t.SetNet(nets[n]); b.Add(t)
    b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(new)
def run(data, res, rounds=2):
    T0 = time.time(); import shapely, numpy as np; from shapely import Point, LineString, Polygon, box, STRtree
    d = json.load(open(data)); poly = lambda ps: shapely.union_all([Polygon(p).buffer(0) for p in ps if len(p) > 2]); R = lambda p: (round(p[0], 4), round(p[1], 4)); short = lambda n: n.split('/')[-1]; ref = lambda n: d['clear'].get(n, .1)
    pads = [dict(p, g=poly(p['poly'])) for p in d['pads']]; board = poly(d['edge']); rim = board.boundary
    chains, still = [], []   # chain: net, layer, width, points
    groups = collections.defaultdict(list)
    for t in d['tracks']: (still if t['locked'] or t['arc'] or short(t['net']) in SKIP else groups[t['net'], t['layer']]).append(t)
    gone = []; left = 0
    for (net, layer), T in groups.items():
        stop = [Point(v['at']).buffer(.02) for v in d['vias'] if v['net'] == net] + [LineString([t['a'], t['b']]).buffer(.02) for t in still if t['net'] == net and t['layer'] == layer and t['a'] != t['b']]; own = [p for p in pads if p['net'] == net and p['layer'] == layer]
        mids = [R(v['at']) for v in d['vias'] if v['net'] == net and net not in KEEP]; snap = lambda q: next((m for m in mids if math.dist(m, q) < .16), R(q))   # an end on the ring of a via goes to its middle
        ends = {snap(q) for t in T for q in (t['a'], t['b'])}; segs = set()
        for t in T:
            gone.append(t['id']); a, c = snap(t['a']), snap(t['b'])
            if a == c: continue
            line = LineString([a, c]); cut = sorted({q for q in ends if line.distance(Point(q)) < .003} | {a, c}, key=lambda q: math.dist(a, q)); segs |= {(min(x, y), max(x, y), t['w']) for x, y in zip(cut, cut[1:])}
        g = collections.defaultdict(list)
        for x, y, w in segs: g[x].append((y, w)); g[y].append((x, w))
        def held(q): return any(s.contains(Point(q)) for s in stop)
        def alone(q, n, w): return not any(LineString([x, y]).distance(Point(q)) < w for x, y, _ in segs if n not in (x, y) and q not in (x, y)) and not any(math.dist(t['a'], t['b']) and LineString([t['a'], t['b']]).distance(Point(q)) < w for t in still if t['net'] == net and t['layer'] == layer)
        def pad(q): return next((k for k, p in enumerate(own) if p['g'].contains(Point(q))), None)
        while True:   # scraps: a short loose end in the open, or inside the pad where its line already ends
            z = next(((q, n, w) for q in g if len(g[q]) == 1 for n, w in g[q] if math.dist(q, n) < .3 and not held(q) and alone(q, n, w) and (pad(q) is None or pad(q) == pad(n))), None)
            if not z: break
            q, n, w = z; del g[q]; g[n].remove((q, w)); left += 1
            if not g[n]: del g[n]
        def fixed(q): return len(g[q]) != 2 or g[q][0][1] != g[q][1][1] or any(s.contains(Point(q)) for s in stop) or any(p['g'].contains(Point(q)) for p in own)
        fx = {q: fixed(q) for q in g}; seen = set()
        for s in [q for q in g if fx[q]] + list(g):
            for n, w in g[s]:
                if (s, n) in seen: continue
                P = [s, n]; seen |= {(s, n), (n, s)}
                while not fx[P[-1]] and P[-1] != P[0]:
                    m = next((y for y, _ in g[P[-1]] if (P[-1], y) not in seen), None)
                    if m is None: break
                    seen |= {(P[-1], m), (m, P[-1])}; P.append(m)
                chains.append(dict(net=net, layer=layer, w=w, p=P))
        for q in g:   # a line that ends in a pad ends in its middle
            if len(g[q]) == 1 and not any(s.contains(Point(q)) for s in stop):
                p = next((p for p in own if p['g'].contains(Point(q))), None)
                if p:
                    for c in chains[-len(segs) - 1:]:
                        if c['net'] == net and c['layer'] == layer and q in (c['p'][0], c['p'][-1]): c.setdefault('pad', []).append((q, R(p['at']), p['g'].bounds))
    solid = {l: [(p['net'], p['g'], 0) for p in pads if p['layer'] == l] + [(None, Point(p['at']).buffer(p['hole'] / 2 + .1), 0) for p in pads if p['hole'] and p['layer'] == l and not p['net']] + [(v['net'], Point(v['at']).buffer(v['d'] / 2), 0) for v in d['vias']] + [(t['net'], LineString([t['a'], t['b']]).buffer(t['w'] / 2), 0) for t in still if t['layer'] == l] + [(z['net'], poly(z['poly']), 1) for z in d['zones'] if z['layer'] == l and z['net'] != 'GND'] for l in ('F.Cu', 'B.Cu')}
    solid[QUIET[0]].append(('quiet', box(*d['quiet']), 1)); tree = {l: STRtree([g for _, g, _ in s]) for l, s in solid.items()}
    def around(i, c, m):
        """what this chain must stay away from: hard (rule) and soft (a little more air)"""
        area = LineString(c['p']).buffer(m, 4); bb = area.bounds; near = [(n, shapely.clip_by_rect(g, *bb) if z else g, z) for n, g, z in (solid[c['layer']][k] for k in tree[c['layer']].query(area, 'intersects'))]; items = [(g, 0 if z else max(ref(n or c['net']), ref(c['net']))) for n, g, z in near if n != c['net']]
        items += [(LineString(o['p']).buffer(o['w'] / 2), max(ref(o['net']), ref(c['net']))) for j, o in enumerate(chains) if j != i and o['layer'] == c['layer'] and o['net'] != c['net'] and boxes[j].intersects(area)]
        h = shapely.union_all([g.buffer(r + c['w'] / 2 + .003 if r else c['w'] / 2 + .09) for g, r in items] + [area.envelope.difference(area), rim.buffer(.32 + c['w'] / 2)]); s = shapely.union_all([g.buffer(r + c['w'] / 2 + .05) for g, r in items if r] or [Point(0, 0)]); shapely.prepare(h); shapely.prepare(s); return h, s
    def size(P): return shapely.length(LineString(P))
    def dirn(a, c): return round(math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])) / 45, 3) % 8
    def better(i, c):
        P = c['p']
        if len(P) < 2 or P[0] == P[-1]: return P
        h, s = around(i, c, 1.5); s0 = [P[0]]
        for a, e in zip(P, P[1:]): n = max(1, math.ceil(math.dist(a, e) / step(c))); s0 += [(a[0] + (e[0] - a[0]) * k / n, a[1] + (e[1] - a[1]) * k / n) for k in range(1, n + 1)]
        for q, at, bx in c.get('pad', []):   # last piece: along the middle line of the pad
            if q == s0[0]: s0[0] = at
            if q == s0[-1]: s0[-1] = at
        N = len(s0); A = np.array(s0); I, J = np.triu_indices(N, 1); dx, dy = (A[J] - A[I]).T; m = np.minimum(abs(dx), abs(dy)); E = np.stack([np.sign(dx) * m, np.sign(dy) * m], 1)
        lines, info = [], []
        for mid in (A[I] + E, A[J] - E): lines.append(np.stack([A[I], mid, A[J]], 1)); info.append(mid)
        LL = np.concatenate(lines); II, JJ = np.tile(I, 2), np.tile(J, 2); G = shapely.linestrings(LL); ok = ~shapely.intersects(h, G); LL, II, JJ, G = LL[ok], II[ok], JJ[ok], G[ok]
        if not len(LL): return P
        cost = shapely.length(G).copy(); hit = np.flatnonzero(shapely.intersects(s, G)); cost[hit] += .05 + .15 * cost[hit]
        d1 = np.hypot(*(LL[:, 1] - LL[:, 0]).T) > 1e-5; d2 = np.hypot(*(LL[:, 2] - LL[:, 1]).T) > 1e-5; ang = lambda v: np.round(np.degrees(np.arctan2(v[:, 1], v[:, 0])) / 45).astype(int) % 8
        u, v = ang(LL[:, 1] - LL[:, 0]), ang(LL[:, 2] - LL[:, 1]); u = np.where(d1, u, v); v = np.where(d2, v, u); cost = cost + np.where(u != v, .5, 0)
        best = {(0, None): (0, None, None)}; by = collections.defaultdict(list); [by[a].append(k) for k, a in enumerate(II)]; at = collections.defaultdict(dict); at[0][None] = (0, None, None, None)
        axis = {}
        for q, a, bx in c.get('pad', []): axis[a] = 0 if bx[2] - bx[0] > 1.3 * (bx[3] - bx[1]) else 2 if bx[3] - bx[1] > 1.3 * (bx[2] - bx[0]) else None
        for n in range(N):
            for dr, (q, *_r) in list(at[n].items()):
                for k in by[n]:
                    if dr is None: e = .6 if n == 0 and axis.get(s0[0]) is not None and u[k] % 4 != axis[s0[0]] else 0
                    else:
                        t = abs(int(u[k]) - dr) % 8; t = min(t, 8 - t)
                        if t > 2: continue
                        e = (0, .5, 1.7)[t]
                    z = q + cost[k] + e; j = JJ[k]
                    if j == N - 1 and axis.get(s0[-1]) is not None and v[k] % 4 != axis[s0[-1]]: z += .6
                    o = at[j].get(int(v[k]))
                    if o is None or z < o[0] - 1e-9: at[j][int(v[k])] = (z, n, dr, k)
        if not at[N - 1]: return P
        n, dr = N - 1, min(at[N - 1], key=lambda x: at[N - 1][x][0]); Q = [s0[-1]]
        while n: _, pn, pd, k = at[n][dr]; Q += [tuple(LL[k, 1]), tuple(LL[k, 0])]; n, dr = pn, pd
        Q = Q[::-1]; K = [Q[0]]
        for q in Q[1:]:
            if math.dist(q, K[-1]) < 2e-4: continue
            if len(K) > 1 and abs(dirn(K[-2], K[-1]) - dirn(K[-1], q)) in (0, 8): K[-1] = q
            else: K.append(q)
        c['pad'] = [(at_, at_, bx) for _, at_, bx in c.get('pad', [])]; return [tuple(round(x, 6) for x in q) for q in K]
    def step(c): return min(1.0, max(.1, size(c['p']) / 130))
    count = lambda: (sum(len(c['p']) - 1 for c in chains), sum(math.dist(a, e) < .15 for c in chains for a, e in zip(c['p'], c['p'][1:])), round(sum(size(c['p']) for c in chains)))
    print('scraps', left, 'chains', time.time() - T0, len(chains), 'pieces, shorter than 0.15 mm, total mm:', count())
    for r in range(rounds):
        boxes = [LineString(c['p']).envelope.buffer(.3) for c in chains]
        for i in sorted(range(len(chains)), key=lambda i: size(chains[i]['p']), reverse=bool(r % 2)): chains[i]['p'] = better(i, chains[i]); boxes[i] = LineString(chains[i]['p']).envelope.buffer(.3)
        print('round', r + 1, count(), flush=True)
    json.dump(dict(gone=gone, lines=[(c['net'], c['layer'], c['w'], c['p']) for c in chains]), open(res, 'w'))
{'out': out, 'run': run, 'in': into}[sys.argv[1]](*sys.argv[2:])
