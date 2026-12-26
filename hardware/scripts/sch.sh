#!/bin/bash
# schematic + library, then electrical check, netlist and picture
H="$(cd "$(dirname "$0")/.." && pwd -W)"; K="/c/Program Files/KiCad/10.0"; T="${1:-$H/out}"; mkdir -p "$T"
python -I -X utf8 "$H/scripts/make_fp.py" "$H/kicad" && python -I -X utf8 "$H/scripts/make_sch.py" "C:/Program Files/KiCad/10.0/share/kicad" "$H/kicad" || exit 1
"$K/bin/kicad-cli.exe" sch erc --severity-all --format json -o "$T/erc.json" "$H/kicad/retro_pocket.kicad_sch" 2>&1 | tail -1 &
"$K/bin/kicad-cli.exe" sch export netlist -o "$T/board.net" "$H/kicad/retro_pocket.kicad_sch" 2>&1 | tail -1 &
"$K/bin/kicad-cli.exe" sch export pdf -o "$T/schematic.pdf" "$H/kicad/retro_pocket.kicad_sch" 2>&1 | tail -1 & wait
python -I -X utf8 - "$T" "$H/scripts" <<'P'
import json,sys,collections,pymupdf
sys.path.insert(0,sys.argv[2]);from sx import *;from parts import P
t=sys.argv[1];j=json.load(open(t+'/erc.json',encoding='utf8'))
v=[q for s in j['sheets'] for q in s['violations']];print('ERC',dict(collections.Counter((q['severity'],q['type']) for q in v)))
for q in v[:14]:print('  ',q['type'],q['description'][:70],[i['description'][:60] for i in q['items']][:2])
n=parse(open(t+'/board.net',encoding='utf8').read());got={}
for x in kids(kids(n,'nets')[0],'net'):
    for k in kids(x,'node'):got[kids(k,'ref')[0][1],kids(k,'pin')[0][1]]=kids(x,'name')[0][1].lstrip('/')
bad=[(r,k,w,got.get((r,k))) for r,p in P.items() for k,w in p['nets'].items() if w and got.get((r,k))!=w];print('pins compared',sum(1 for p in P.values() for w in p['nets'].values() if w),'different',bad[:9])
pymupdf.open(t+'/schematic.pdf')[0].get_pixmap(dpi=140).save(t+'/schematic.png')
P
