"""Writes the design rules and net classes into the KiCad project. usage: pro.py <file.kicad_pro>"""
import json, sys
f = sys.argv[1]; j = json.load(open(f, encoding='utf8')) if len(open(f).read()) > 5 else {}
base = dict(bus_width=12, line_style=0, microvia_diameter=.3, microvia_drill=.1, pcb_color='rgba(0, 0, 0, 0.000)', schematic_color='rgba(0, 0, 0, 0.000)', wire_width=6, diff_pair_gap=.25, diff_pair_via_gap=.25, diff_pair_width=.2)
cl = lambda n, w, c, p, vd=.6, vh=.3: dict(base, name=n, track_width=w, clearance=c, via_diameter=vd, via_drill=vh, priority=p)
j['net_settings'] = dict(meta=dict(version=4), classes=[cl('Default', .25, .15, 2147483647), cl('Power', .5, .15, 0, .7, .3), cl('Medium', .35, .15, 1)], net_colors=None, netclass_assignments=None,
  netclass_patterns=[dict(netclass='Power', pattern=n) for n in ('VBUS', '/VBUS', 'BAT+', '/BAT+', 'BAT-', '/BAT-', 'VIN', '/VIN', 'VSW', '/VSW', 'LX', '/LX', '+5V', 'DD', '/DD')] + [dict(netclass='Medium', pattern=n) for n in ('+3V3', 'SPK+', '/SPK+', 'SPK-', '/SPK-')])
j.setdefault('board', {}).setdefault('design_settings', {})['rules'] = dict(min_clearance=.13, min_track_width=.15, min_copper_edge_clearance=.3, min_via_diameter=.5, min_through_hole_diameter=.3, min_hole_to_hole=.25, min_hole_clearance=.2, min_via_annular_width=.1, min_text_height=.6, min_text_thickness=.08, solder_mask_to_copper_clearance=0., min_resolved_spokes=1)
json.dump(j, open(f, 'w', encoding='utf8'), indent=1)
