"""Assembly drawing with readable names. KiCad python: assembly.py board.kicad_pcb out.json; then normal python (pymupdf): assembly.py out.json out.pdf"""
import sys, json
a, o = sys.argv[1:3]
if a.endswith('.kicad_pcb'):
    import pcbnew
    b = pcbnew.LoadBoard(a); mm = pcbnew.ToMM; R = []
    for f in b.GetFootprints():
        fl = f.IsFlipped(); X = lambda x: 166 - mm(x) if fl else mm(x) - 100
        c = f.GetCourtyard(pcbnew.B_CrtYd if fl else pcbnew.F_CrtYd).BBox(); xs = sorted((X(c.GetLeft()), X(c.GetRight())))
        P = []
        for p in f.Pads():
            q = p.GetBoundingBox(); u = sorted((X(q.GetLeft()), X(q.GetRight()))); P.append((p.GetNumber(), u[0], mm(q.GetTop()) - 50, u[1], mm(q.GetBottom()) - 50))
        R.append(dict(ref=f.GetReference(), val=f.GetValue(), back=fl, box=(xs[0], mm(c.GetTop()) - 50, xs[1], mm(c.GetBottom()) - 50), pads=P))
    json.dump(R, open(o, 'w')); sys.exit()
import pymupdf as fitz
R = json.load(open(a)); D = fitz.open()
def page(title, back, x0, y0, x1, y1, note=''):
    g = D.new_page(width=595, height=842); k = min(535 / (x1 - x0), 720 / (y1 - y0)); T = lambda x, y: fitz.Point(30 + (x - x0) * k, 80 + (y - y0) * k)
    g.insert_text((30, 40), title, fontsize=16, fontname='hebo'); g.insert_text((30, 58), note, fontsize=9)
    for r in R:
        b = r['box']; c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
        if r['back'] != back or r['ref'][0] == 'H' or not (x0 <= c[0] <= x1 and y0 <= c[1] <= y1): continue
        g.draw_rect(fitz.Rect(T(b[0] + .1, b[1] + .1), T(b[2] - .1, b[3] - .1)), color=(.45, .45, .45), width=.6)
        for n, *q in r['pads']:
            one = n in ('1', 'A1') and r['ref'][0] in 'UQDJ'
            g.draw_rect(fitz.Rect(T(*q[:2]), T(*q[2:])), color=None, fill=(.95, .45, .3) if one else (.82, .82, .82))
        w, h = (b[2] - b[0]) * k, (b[3] - b[1]) * k; val = r['val'] if r['ref'][:2] != 'SW' or r['ref'] == 'SW12' else r['val'].replace('_', ' '); rot = 90 if h > w * 1.3 and w < 45 else 0
        L = max(w, h); s = min(11, L / 5.2, min(w, h) / 2.3); p = T(*c)
        for i, t in enumerate((r['ref'], val)):
            z = s if i == 0 else s * .8; f = 'hebo' if i == 0 else 'helv'; tw = fitz.get_text_length(t, f, z)
            if tw > L: z *= L / tw; tw = L
            off = (-.12 if i == 0 else .95) * s
            q = (p.x - tw / 2, p.y + off) if not rot else (p.x + off, p.y + tw / 2)
            g.insert_text(q, t, fontsize=z, fontname=f, rotate=rot, color=(0, 0, 0) if i == 0 else (.1, .2, .6))
N = 'Names in black, values in blue. Orange pad = pin 1 (diodes and LEDs: the side with the line).'
page('Back 1: charger, power switch, 5 V booster', True, 43.8, 0, 66, 31.5, N + ' Seen from the back.')
page('Back 2: booster and battery plug', True, 43.8, 31.5, 66, 57.5, N + ' Seen from the back.')
page('Back 3: sound', True, 3, 18, 21, 47, N + ' Seen from the back.')
page('Front: buttons and lights', False, 0, 0, 66, 100, N + ' Seen from the front.')
page('Front: the three lights', False, 0, 22, 16, 36, N + ' Seen from the front.')
D.save(o)
