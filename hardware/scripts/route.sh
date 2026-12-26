#!/bin/bash
# route.sh <work dir> again: skips the router and only redoes the ground and the checks
# place -> automatic routing (offline, no statistics sent) -> ground areas -> rule check. usage: route.sh <work dir>
H="$(cd "$(dirname "$0")/.." && pwd -W)"; T="$1"; KP="/c/Program Files/KiCad/10.0/bin"; FR="${FREEROUTING:?set FREEROUTING to the folder with freerouting-2.4.1.jar and jre/}"; N=retro_pocket
if [ "$2" != again ]; then
rm -rf "$T/w"; mkdir -p "$T/w"; cp -r "$H/kicad/." "$T/w/"; python -I "$H/scripts/pro.py" "$T/w/$N.kicad_pro"
"$KP/python.exe" -X utf8 "$H/scripts/make_pcb.py" "$T/board.net" "$T/w" "$T/w/$N.kicad_pcb" 2>&1 | grep -E "overlap|footprints|Error|line|names"
python -I "$H/scripts/pro.py" "$T/w/$N.kicad_pro"
"$KP/python.exe" "$H/scripts/route.py" dsn "$T/w/$N.kicad_pcb" "$T/b.dsn" 2>&1 | tail -1; rm -f "$T/b.ses"
V(){ timeout 100 "$FR/jre/bin/java.exe" -Djava.awt.headless=true -Xmx900m -jar "$FR/freerouting-2.4.1.jar" --gui.enabled=false --usage_and_diagnostic_data.disable_analytics=true -de "$T/b.dsn" -do "$T/$1.ses" --router.optimizer.enabled=false $2 > "$T/$1.log" 2>&1; echo "router $1 $? $(grep -oE '\([0-9]+ unrouted[^)]*\)' "$T/$1.log" | tail -1)"; }
rm -f "$T"/[abc].ses
V b "-mt 4 -mp 40"; [ -f "$T/b.ses" ] || { echo "NO COMPLETE ROUTING"; exit 1; }
fi
F(){ d="$T/w$1"; rm -rf "$d"; cp -r "$T/w" "$d"
"$KP/python.exe" "$H/scripts/route.py" ses "$d/$N.kicad_pcb" "$T/$1.ses" "$d/$N.kicad_pcb" 2>&1 | tail -8
python -I -X utf8 "$H/scripts/colour.py" "$d/$N.kicad_pcb"
"$KP/kicad-cli.exe" pcb drc --severity-all --schematic-parity --format json -o "$T/drc$1.json" "$d/$N.kicad_pcb" >/dev/null 2>&1; }
F b
for k in b; do echo "== $k"; python -I "$H/scripts/drcsum.py" "$T/drc$k.json"; done
