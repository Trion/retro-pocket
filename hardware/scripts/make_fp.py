"""Footprints for the two modules and the speaker wires. usage: make_fp.py <out dir>"""
import sys
O = sys.argv[1] + '/retro_pocket.pretty/'
def ln(pts, l, w): return ''.join(f'(fp_line (start {a[0]:g} {a[1]:g}) (end {b[0]:g} {b[1]:g}) (stroke (width {w}) (type solid)) (layer "{l}"))\n' for a, b in zip(pts, pts[1:]))
def box(x0, y0, x1, y1, l, w): return ln([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], l, w)
def tx(k, v, x, y, l): return f'(property "{k}" "{v}" (at {x:g} {y:g} 0) (layer "{l}") (effects (font (size 1 1) (thickness 0.15))))\n'
def pad(n, x, y, s, d, sh='circle'): return f'(pad "{n}" thru_hole {sh} (at {x:.4g} {y:.4g}) (size {s} {s}) (drill {d}) (layers "*.Cu" "*.Mask"))\n'
def save(n, b, d): open(O + n + '.kicad_mod', 'w', newline='\n').write(f'(footprint "{n}" (version 20241229) (generator "pcbnew") (generator_version "9.0") (layer "F.Cu") (descr "{d}") (attr through_hole)\n{b})\n')
# Luckfox Pico: 21 x 51 mm, two rows of 20 pins, 2.54 mm pitch, rows 17.78 mm apart (as Raspberry Pi Pico); origin = middle
b = tx('Reference', 'REF**', 0, -27.2, 'F.SilkS') + tx('Value', 'Luckfox_Pico', 0, 27.2, 'F.Fab')
for i in range(20): b += pad(i + 1, -8.89, -24.13 + 2.54 * i, 1.7, 1.0, 'rect' if i == 0 else 'circle') + pad(40 - i, 8.89, -24.13 + 2.54 * i, 1.7, 1.0)
b += box(-10.5, -25.5, 10.5, 25.5, 'F.SilkS', .15) + box(-10.5, -25.5, 10.5, 25.5, 'F.Fab', .1) + box(-10.75, -27.05, 10.75, 25.75, 'F.CrtYd', .05) + box(-4.5, -26.8, 4.5, -19.5, 'F.SilkS', .15)
save('Luckfox_Pico_Socket', b, 'Luckfox Pico in two 1x20 2.54 mm sockets; USB end at the top')
# screen: 8 pins across the top. Size from ToToRo/cad/LCD_1.54_ST7789 (scripts/params.py); only the pins are electrical.
b = tx('Reference', 'REF**', 0, -3, 'F.SilkS') + tx('Value', 'Screen', 0, 44, 'F.Fab')
for i in range(8): b += pad(i + 1, -8.89 + 2.54 * i, 0, 1.7, 1.0, 'rect' if i == 0 else 'circle')
b += box(-15.76, -2.3, 15.76, 41.42, 'F.SilkS', .15) + box(-15.76, -2.3, 15.76, 41.42, 'F.Fab', .1) + box(-10.4, -1.6, 10.4, 1.6, 'F.CrtYd', .05) + box(-13.86, 5.6, 13.86, 33.32, 'F.Fab', .1)
save('Screen_1.54_ST7789', b, '1.54 inch 240x240 ST7789 module, 8 pins GND VCC SCL SDA RST DC CS BL seen from the glass side; outline from cad/LCD_1.54_ST7789')
b = tx('Reference', 'REF**', 1.27, -2.4, 'F.SilkS') + tx('Value', 'Speaker', 1.27, 2.4, 'F.Fab') + pad(1, 0, 0, 1.8, .9, 'rect') + pad(2, 2.54, 0, 1.8, .9) + box(-1.2, -1.2, 3.74, 1.2, 'F.CrtYd', .05)
save('Speaker_Pads', b, 'two wire pads for an 8 ohm speaker')
