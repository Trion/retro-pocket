"""Purple solder mask, white print, gold pads, 1.6 mm board. usage: colour.py <file.kicad_pcb>"""
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf8').read(); L = lambda n, t, x='': f'(layer "{n}" (type "{t}"){x})'
st = '(stackup ' + L('F.SilkS', 'Top Silk Screen', '(color "White")') + L('F.Paste', 'Top Solder Paste') + L('F.Mask', 'Top Solder Mask', '(color "Purple")(thickness 0.01)') + L('F.Cu', 'copper', '(thickness 0.035)') + L('dielectric 1', 'core', '(thickness 1.51)(material "FR4")(epsilon_r 4.5)(loss_tangent 0.02)') + L('B.Cu', 'copper', '(thickness 0.035)') + L('B.Mask', 'Bottom Solder Mask', '(color "Purple")(thickness 0.01)') + L('B.Paste', 'Bottom Solder Paste') + L('B.SilkS', 'Bottom Silk Screen', '(color "White")') + '(copper_finish "ENIG")(dielectric_constraints no))'
if '(stackup' not in s: s = s.replace('(setup', '(setup ' + st, 1)
# KiCad has no 3D body for this exact charger package: use the plain 8-pin one of the same size
s = re.sub(r'(3dshapes/)SOIC-8-1EP_3\.9x4\.9mm_P1\.27mm_EP2\.41x3\.3mm\.\w+', r'\1SOIC-8_3.9x4.9mm_P1.27mm.step', s)
open(p, 'w', encoding='utf8', newline='\n').write(s)
