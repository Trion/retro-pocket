"""Writes retro_pocket.kicad_sym, retro_pocket.kicad_sch and the library tables from parts.py. usage: make_sch.py <kicad share dir> <out dir>"""
import sys, os, re, uuid, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sx import *; from parts import *
KS, OUT = sys.argv[1:3]
U = lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL, 'retro_pocket/' + s))
E1 = '(effects (font (size 1.27 1.27)))'
def prop(k, v, x, y, hide=False, a=0, j=''): return f'(property "{k}" "{v}" (at {x:g} {y:g} {a}) (effects (font (size 1.27 1.27)){j}{" (hide yes)" if hide else ""}))'
def spin(n, name, t, x, y, a, l=5.08): return f'(pin {t} line (at {x:g} {y:g} {a}) (length {l}) (name "{name}" {E1}) (number "{n}" {E1}))'
NAMES = ['UART2_TX','UART2_RX','GND','GPIO1_C7','GPIO1_C6','GPIO1_C5','GPIO1_C4','GND','GPIO1_D2/AUD_DSM_P','GPIO1_D3/AUD_DSM_N','GPIO1_A2','SPI0_CS0','GND','SPI0_CLK','SPI0_MOSI','GPIO1_C3','GPIO0_A4','GND','GPIO1_D0','GPIO1_D1',
         'GPIO4_B1','GPIO4_B0','GND','GPIO4_A6','GPIO4_A2','GPIO4_A3','GPIO4_A4','GND','NC2','RUN','SARADC_IN0','SARADC_IN1','GND','NC1','1V8_REF','3V3_OUT','3V3_EN','GND','VSYS','VBUS']
b = '(rectangle (start -20.32 27.94) (end 20.32 -25.4) (stroke (width 0.254) (type default)) (fill (type background)))'
for i, n in enumerate(NAMES, 1):
    t = 'power_in' if n in ('GND', 'VSYS') else 'power_out' if n == '3V3_OUT' else 'passive' if n in ('NC1', 'NC2', 'RUN', 'VBUS', '1V8_REF', '3V3_EN') else 'bidirectional'
    t = 'passive' if n == 'GND' and i != 38 else t
    b += spin(i, n, t, -25.4, 25.4 - (i - 1) * 2.54, 0) if i <= 20 else spin(i, n, t, 25.4, 25.4 - (40 - i) * 2.54, 180)
def symdef(name, ref, body, y): return f'(symbol "{name}" (exclude_from_sim no) (in_bom yes) (on_board yes) {prop("Reference",ref,0,y)}{prop("Value",name,0,y-2.54)}{prop("Footprint","",0,0,1)}{prop("Datasheet","",0,0,1)}{prop("Description","",0,0,1)}(symbol "{name}_1_1" {body}))'
f = '(rectangle (start -7.62 5.08) (end 7.62 -5.08) (stroke (width 0.254) (type default)) (fill (type background)))'
for n, nm, x, y, a in ((1, 'S1', -10.16, 2.54, 0), (6, 'G1', -10.16, 0, 0), (2, 'D', -10.16, -2.54, 0), (3, 'S2', 10.16, 2.54, 180), (4, 'G2', 10.16, 0, 180), (5, 'D', 10.16, -2.54, 180)): f += spin(n, nm, 'passive', x, y, a, 2.54)
mylib = '(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor") (generator_version "9.0") ' + symdef('Luckfox_Pico', 'U', b, 33.02) + symdef('FS8205A', 'Q', f, 10.16) + ')'
open(OUT + '/retro_pocket.kicad_sym', 'w', encoding='utf8', newline='\n').write(mylib + '\n')
cache = {}
def blk(s, i):
    """the bracketed text that starts at i"""
    d = 0; q = False
    for j in range(i, len(s)):
        c = s[j]
        if c == '"' and s[j-1] != '\\': q = not q
        if not q:
            d += (c == '(') - (c == ')')
            if d == 0: return s[i:j+1]
def raw(lib, name):
    """text of one symbol, with 'extends' flattened"""
    if lib not in cache: cache[lib] = mylib if lib == 'retro_pocket' else open(f'{KS}/symbols/{lib}.kicad_sym', encoding='utf8').read()
    s = cache[lib]; i = s.index(f'(symbol "{name}"'); d = 0; q = False
    for j in range(i, len(s)):
        c = s[j]
        if c == '"' and s[j-1] != '\\': q = not q
        if not q:
            d += (c == '(') - (c == ')')
            if d == 0: break
    t = s[i:j+1]; e = re.search(r'\(extends "([^"]+)"\)', t)
    if e:
        own = {m[1]: blk(t, m.start()) for m in re.finditer(r'\(property "([^"]+)"', t)}
        p = raw(lib, e[1]).replace(f'(symbol "{e[1]}"', f'(symbol "{name}"').replace(f'(symbol "{e[1]}_', f'(symbol "{name}_')
        for k, v in own.items():
            i = p.find(f'(property "{k}"'); p = p.replace(blk(p, i), v) if i >= 0 else p
        t = p
    return t
used, body, npw = {}, [], [0]
ROOT = U('sheet')
def inst(lid, ref, val, x, y, rot, pinnums, fp='', lcsc='', hideref=False, npos=None):
    lib, name = lid.split(':')
    if lid not in used: used[lid] = raw(lib, name).replace(f'(symbol "{name}"', f'(symbol "{lid}"', 1)
    ps = pins(parse('(l ' + used[lid] + ')'), lid) if False else pins(parse('(l ' + raw(lib, name) + ')'), name)
    ys = [p['y'] for p in ps] or [0]; h = max(ys) if rot == 0 else 0
    rx, ry, rj, vx, vy = npos or (x, y - h - 5.08, '', x, y - h - 2.54)
    a = (360 - rot) % 180 if rot in (90, 270) else 0
    s = f'(symbol (lib_id "{lid}") (at {x:g} {y:g} {rot}) (unit 1) (exclude_from_sim no) (in_bom {"no" if ref[0] in "#H" else "yes"}) (on_board yes) (dnp no) (uuid "{U(ref)}")'
    s += prop('Reference', ref, rx, ry, hideref, a, rj) + prop('Value', val, vx, vy, ref.startswith('#FLG'), a, rj) + prop('Footprint', fp, x, y, 1) + prop('Datasheet', '', x, y, 1) + prop('Description', '', x, y, 1)
    if lcsc: s += prop('LCSC', lcsc, x, y, 1)
    s += ''.join(f'(pin "{p["num"]}" (uuid "{U(ref+"/"+p["num"]+str(k))}"))' for k, p in enumerate(ps))
    s += f'(instances (project "retro_pocket" (path "/{ROOT}" (reference "{ref}") (unit 1)))))'
    body.append(s); out = {}
    for p in ps:
        px, py, pa = p['x'], p['y'], p['a']
        for _ in range(rot // 90): px, py = -py, px; pa = (pa + 90) % 360
        out[p['num']] = (round(x + px, 2), round(y - py, 2), pa)
    return out
DIR = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}   # way out of the symbol
def wire(a, b): body.append(f'(wire (pts (xy {a[0]:g} {a[1]:g}) (xy {b[0]:g} {b[1]:g})) (stroke (width 0) (type default)) (uuid "{U("w%s%s" % (a, b))}"))')
def end(net, x, y, d, key):
    if net in ('GND', '+5V', '+3V3'):
        npw[0] += 1; up = net != 'GND'
        rot = {(0, 1): 0, (-1, 0): 270, (1, 0): 90, (0, -1): 180}[d]; rot = (rot + 180) % 360 if up else rot
        o = 5.6 if up else 5.4; tx, ty = x + d[0] * o, y + d[1] * (o - 1)
        inst('power:' + net, f'#PWR{npw[0]:03d}', net, x, y, rot, None, hideref=True, npos=(x, y, '', tx, ty))
        if d[0]: body[-1] = re.sub(r'(\(property "Value" "[^"]*" \(at \S+ \S+) \d+\)', r'\1 90)', body[-1])
    else:
        a = {(-1, 0): 180, (1, 0): 0, (0, 1): 270, (0, -1): 90}[d]
        body.append(f'(global_label "{net}" (shape passive) (at {x:g} {y:g} {a}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {"right" if a in (180, 270) else "left"})) (uuid "{U("g"+key)}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x:g} {y:g} 0) (effects (font (size 1.27 1.27)) (hide yes))))')
for ref, p in P.items():
    small = p['sym'].startswith('Device:') or p['sym'].endswith('SW_Push')
    npos = (p['x'] - 1.5, p['y'] - 2.6, ' (justify left)' if p['rot'] == 90 else ' (justify right)', p['x'] + 1.5, p['y'] - 2.6) if small else None
    if p['sym'].startswith('Transistor'): npos = (p['x'] + 5.5, p['y'] - 1.3, ' (justify left)', p['x'] + 5.5, p['y'] + 1.3)
    if ref in ('U1', 'U3', 'U4'): npos = (p['x'] + 2, p['y'] - (13.6 if ref == 'U1' else 11), ' (justify left)', p['x'] + 11, p['y'] - (13.6 if ref == 'U1' else 11))
    if p['val'] == 'M2.5': npos = (p['x'], p['y'] - 4.5, '', p['x'], p['y'] + 4.5)
    pp = inst(p['sym'], ref, p['val'], p['x'], p['y'], p['rot'], None, p['fp'], p['lcsc'], npos=npos)
    if small and p['rot'] == 0: body[-1] = re.sub(r'(\(property "Value" "[^"]*" \(at \S+ \S+ \d+\) \(effects \(font \(size 1.27 1.27\)\)) \(justify right\)', r'\1 (justify left)', body[-1])
    if p['rot'] == 90:   # text of a turned part must be turned back
        body[-1] = re.sub(r'(\(property "(?:Reference|Value)" "[^"]*" \(at \S+ \S+) \d+\)', r'\1 90)', body[-1])
        body[-1] = re.sub(r'(\(property "Value" "[^"]*" \(at \S+ \S+ 90\) \(effects \(font \(size 1.27 1.27\)\)) \(justify left\)', r'\1 (justify right)', body[-1])
    done = set(); assert set(p['nets']) == set(pp), (ref, set(p['nets']) ^ set(pp))
    for n, (x, y, a) in pp.items():
        net = p['nets'][n]
        if (x, y) in done: continue
        done.add((x, y)); d = DIR[a]
        if net is None: body.append(f'(no_connect (at {x:g} {y:g}) (uuid "{U("nc"+ref+n)}"))'); continue
        L = 5.08 if ref not in ('U5',) else 2.54
        q = (round(x + d[0] * L, 2), round(y + d[1] * L, 2)); wire((x, y), q); end(net, *q, d, ref + n)
for k, (net, (x, y)) in enumerate(FLAGS.items(), 1):
    pp = inst('power:PWR_FLAG', f'#FLG{k:02d}', 'PWR_FLAG', x, y, 0, None, hideref=True); wire((x, y), (x + 5.08, y)); end(net, x + 5.08, y, (1, 0), 'flag' + net)
for t, x0, y0, x1, y1 in BLOCKS:
    body.append(f'(rectangle (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.2) (type dash)) (fill (type none)) (uuid "{U("r"+t)}"))')
    body.append(f'(text "{t}" (exclude_from_sim no) (at {x0+1.5} {y0+3.2} 0) (effects (font (size 1.9 1.9) (bold yes)) (justify left)) (uuid "{U("t"+t)}"))')
head = f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{ROOT}") (paper "A3") (title_block (title "Retro Pocket: handheld game console for Luckfox Pico") (date "2026-12-26") (rev "D") (comment 1 "All parts from LCSC; Luckfox Pico and screen are the owner\'s modules"))'
open(OUT + '/retro_pocket.kicad_sch', 'w', encoding='utf8', newline='\n').write(head + '(lib_symbols ' + '\n'.join(used.values()) + ')\n' + '\n'.join(body) + '\n(sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n')
open(OUT + '/sym-lib-table', 'w', newline='\n').write('(sym_lib_table (version 7) (lib (name "retro_pocket") (type "KiCad") (uri "${KIPRJMOD}/retro_pocket.kicad_sym") (options "") (descr "")))\n')
open(OUT + '/fp-lib-table', 'w', newline='\n').write('(fp_lib_table (version 7) (lib (name "retro_pocket") (type "KiCad") (uri "${KIPRJMOD}/retro_pocket.pretty") (options "") (descr "")))\n')
if not os.path.exists(OUT + '/retro_pocket.kicad_pro'): json.dump({'meta': {'filename': 'retro_pocket.kicad_pro', 'version': 3}, 'erc': {}}, open(OUT + '/retro_pocket.kicad_pro', 'w'))
print(len(P), 'parts')
