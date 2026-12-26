#!/bin/bash
# copies the checked board into the project and writes the factory files. usage: export.sh <work dir>
H="$(cd "$(dirname "$0")/.." && pwd -W)"; T="$1"; K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"; N=retro_pocket; B="$H/kicad/$N.kicad_pcb"; M="$H/factory"
python -I -c "import json,sys;d=json.load(open(sys.argv[1],encoding='utf8'));sys.exit(bool(d['unconnected_items'] or d['schematic_parity'] or any(v['severity']=='error' for v in d['violations'])))" "$T/drcb.json" || { echo "BOARD NOT CLEAN, nothing exported"; exit 1; }
cp "$T/wb/$N.kicad_pcb" "$T/wb/$N.kicad_pro" "$H/kicad/"; cp "$T/b.ses" "$H/scripts/routing.ses"; mkdir -p "$M" "$T/g" "$H/pictures"; rm -f "$T/g/"*
"$K" pcb export gerbers -l F.Cu,B.Cu,F.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask -o "$T/g/" "$B" 2>&1 | grep -i error &
"$K" pcb export drill --format excellon --excellon-separate-th -o "$T/g/" "$B" 2>&1 | grep -i error &
"$K" pcb export pos --format csv --units mm --side both -o "$T/pos.csv" "$B" 2>&1 | grep -i error &
"$K" pcb export step --subst-models --force -o "$M/$N.step" "$B" >/dev/null 2>&1 &
"$K" pcb drc --severity-all --schematic-parity --format json -o "$T/final.json" "$B" >/dev/null 2>&1 &
for s in top bottom; do "$K" pcb render --side $s -w 1000 --height 1400 --zoom 0.95 --background opaque -o "$H/pictures/$s.png" "$B" >/dev/null 2>&1 & done
"$K" pcb render -w 1500 --height 1300 --zoom 0.9 --rotate "-40,0,25" --perspective --quality high --background opaque -o "$H/pictures/angle.png" "$B" >/dev/null 2>&1 & wait
"$(dirname "$K")/python.exe" "$H/scripts/assembly.py" "$B" "$T/asm.json" >/dev/null 2>&1; python -I -X utf8 "$H/scripts/assembly.py" "$T/asm.json" "$H/assembly.pdf"
cp "$T/schematic.pdf" "$H/schematic.pdf"
python -I -X utf8 - "$H/scripts" "$T" "$M" <<'P'
import sys,csv,zipfile,glob,os,json,collections
sys.path.insert(0,sys.argv[1]);from parts import P
T,M=sys.argv[2:]
g=collections.OrderedDict()
for r,p in P.items():
    if p['lcsc'] and r!='U5':g.setdefault(p['lcsc'],[]).append(r)
nat=lambda r:(r.rstrip('0123456789'),int(r.lstrip('ABCDEFGHIJKLMNOPQRSTUVWXYZ')))
with open(M+'/BOM.csv','w',newline='',encoding='utf8') as f:
    w=csv.writer(f);w.writerow(['Comment','Designator','Footprint','LCSC Part #','Quantity'])
    for c,rs in g.items():
        v=P[rs[0]]['val'] if rs[0][:2]!='SW' or rs[0]=='SW12' else 'TS-1187A-B-A-B push button';w.writerow([v,','.join(sorted(rs,key=nat)),P[rs[0]]['fp'].split(':')[1],c,len(rs)])
hand={'U5','J2','J3','J4'}
with open(T+'/pos.csv',encoding='utf8') as f,open(M+'/CPL.csv','w',newline='') as o:
    w=csv.writer(o);w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation']);n=0
    for q in csv.DictReader(f):
        if q['Ref'] in hand or q['Ref'][0]=='H':continue
        w.writerow([q['Ref'],q['PosX'],q['PosY'],q['Side'].capitalize(),q['Rot']]);n+=1
z=zipfile.ZipFile(M+'/gerbers.zip','w',zipfile.ZIP_DEFLATED);fs=sorted(glob.glob(T+'/g/*'));[z.write(f,os.path.basename(f)) for f in fs];z.close()
j=json.load(open(T+'/final.json',encoding='utf8'));print(len(fs),'factory files; machine-placed',n,'; BOM lines',len(g),'; DRC',dict(collections.Counter((v['severity'],v['type']) for v in j['violations'])),'open',len(j['unconnected_items']),'schematic differences',len(j['schematic_parity']))
P
ls -l "$M"
