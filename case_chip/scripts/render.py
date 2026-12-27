"""Pictures of the new back shell on the RV1103 board. usage: blender -b --factory-startup -P render.py -- <board.glb> [view]"""
import bpy, sys, os, math; from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(os.path.dirname(H)); sys.path.insert(0, next(d for d in (P + '/case_pocket/scripts', P + '/case/scripts') if os.path.exists(d))); from params import *; ROOT = os.path.dirname(H)
a = sys.argv[sys.argv.index('--') + 1:]; only = a[1:]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def mat(n, c, r=.55, m=0, em=0):
    k = bpy.data.materials.new(n); k.use_nodes = True; b = k.node_tree.nodes['Principled BSDF']; lin = [(v / 12.92 if v < .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))]
    b.inputs['Base Color'].default_value = (*lin, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
    if em: b.inputs['Emission Color'].default_value = (*lin, 1); b.inputs['Emission Strength'].default_value = em
    return k
cream, dark, red, grey = mat('cream', 'E9E2D0'), mat('dark', '3A3F47'), mat('red', 'C8413B', .4), mat('grey', '3A3F47', .45)
MT = dict(shell_front=cream, shell_back=dark, btn_a=red, btn_b=red, btn_dpad=grey, screen_board=mat('pcbblue', '153A6B'), glass=mat('glass', '08080A', .08), switches=mat('sw', 'B9BCC0', .3, .7), leds=mat('led', 'F4F4E8'),
          luckfox=mat('lf', '1B1E22', .4), sockets=mat('soc', '0E0E10'), battery=mat('bat', 'B8BDC4', .3, .5), speaker=mat('spk', '222326', .35), screws=mat('scr', '8A8D92', .25, 1), battery_plug=mat('jst', 'EDEBE2'), power_switch=mat('psw', 'AEB2B6', .3, .8), usb_c=mat('usb', 'B9BCC0', .25, 1))
D = ROOT + '/stl/'; O = {}
for p in [f for f in os.listdir(D) if f.endswith('.stl')] + ['real/' + f for f in os.listdir(D + 'real') if f[:-4] in MT]:
    bpy.ops.wm.stl_import(filepath=D + p); o = bpy.context.object; n = os.path.basename(p)[:-4]; o.name = n; O[n] = o; o.data.materials.clear(); o.data.materials.append(MT.get(n, grey))
    if '/' not in p:
        w = o.modifiers.new('w', 'WELD'); w.merge_threshold = .002
    bpy.ops.object.shade_auto_smooth(angle=math.radians(28))
bpy.ops.import_scene.gltf(filepath=a[0]); g = [o for o in bpy.context.selected_objects]; root = bpy.data.objects.new('pcb', None); S.collection.objects.link(root)
bpy.context.view_layer.update(); pts = [o.matrix_world @ Vector(c) for o in g if o.type == 'MESH' for c in o.bound_box]
print('glb', [round(min(p[i] for p in pts), 4) for i in range(3)], [round(max(p[i] for p in pts), 4) for i in range(3)])
E = None
for o in g:                                               # find the bare board to line it up
    if o.type == 'MESH':
        q = [o.matrix_world @ Vector(c) for c in o.bound_box]; d = [max(p[i] for p in q) - min(p[i] for p in q) for i in range(3)]
        if abs(d[0] - .066) < .0004 and abs(d[1] - .1) < .0006: E = q if E is None or d[2] > E[1] else E; E = (q, d[2]) if isinstance(E, list) else E
q = E[0]; lo = [min(p[i] for p in q) for i in range(3)]; hi = [max(p[i] for p in q) for i in range(3)]; print('board', lo, hi)
for o in g:
    if o.parent is None: o.parent = root
root.scale = (1000,) * 3; root.location = (-(lo[0] + hi[0]) * 500, -(lo[1] + hi[1]) * 500, -hi[2] * 1000)
O['pcb'] = root
for m in {q.data.materials[i] for q in root.children_recursive if q.type == 'MESH' for i in range(len(q.data.materials))}:
    b = m.node_tree.nodes.get('Principled BSDF'); c = b.inputs['Base Color'].default_value; print('board colour', m.name, [round(v, 2) for v in c], round(b.inputs['Alpha'].default_value, 2))
    if b.inputs['Alpha'].default_value < .99 or 'mask' in m.name.lower(): b.inputs['Alpha'].default_value = 1; b.inputs['Base Color'].default_value = (.075, .02, .07, 1); b.inputs['Roughness'].default_value = .35
im = bpy.data.images.new('p', 240, 240); H = '..............|..WWWW..WWWW..|'                  # the picture on the screen: the game's own title is not used, just a simple landscape
px = []
pal = [(.89, .97, .82), (.53, .75, .44), (.20, .41, .33), (.03, .09, .13)]
for y in range(240):
    for x in range(240):
        gx, gy = x // 5, y // 5; k = 0
        if gy < 9: k = 2 if gy < 7 or gx % 4 else 3
        elif gy < 9 + 7 * abs(math.sin(gx * .16)): k = 1
        if (gx - 36) ** 2 + (gy - 36) ** 2 < 22: k = 1
        if 12 <= gx <= 17 and 9 <= gy <= 16: k = 3 if (gx, gy) not in ((15, 14), (13, 9), (16, 9)) else 0
        if gy in (22, 23) and 24 <= gx <= 33: k = 3
        px += [*pal[k], 1]
im.pixels = px; m = bpy.data.materials.new('picture'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Closest'
nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .9; b.inputs['Base Color'].default_value = (0, 0, 0, 1)
z = GLASS_Z + .08; cx, cy, h = SCR_X - 33, 50 - ACT_Y, ACT / 2
me = bpy.data.meshes.new('picture'); me.from_pydata([(cx - h, cy - h, z), (cx + h, cy - h, z), (cx + h, cy + h, z), (cx - h, cy + h, z)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
me.materials.append(m); O['picture'] = bpy.data.objects.new('picture', me); S.collection.objects.link(O['picture'])
wd = bpy.data.worlds.new('w'); S.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.80, .84, .88, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .55
def light(p, s, e):
    l = bpy.data.lights.new('l', 'AREA'); l.size = s; l.energy = e; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
light((-330, 230, 170), 90, 1000000); light((230, -80, 220), 200, 170000); light((0, 60, -300), 200, 600000)
S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 48; S.eevee.use_raytracing = True; S.view_settings.view_transform = 'Standard'; S.render.film_transparent = False
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_end = 5000
for n in ('cover',):
    if n in O: O[n].data.materials.clear(); O[n].data.materials.append(mat('tpu', '2F6F8F', .7))
P0 = {n: o.location.copy() for n, o in O.items()}
real = [n for n in O if n in ('screen_board', 'glass', 'picture', 'switches', 'leds', 'luckfox', 'sockets', 'pcb', 'usb_c', 'power_switch', 'battery_plug')]
def shot(n, p, t, lens, res, z={}, hide=(), up='Y'):
    if only and n not in only: return
    for k, o in O.items():
        o.location = P0[k] + Vector((0, 0, z.get(k, 0)))
        for q in [o, *o.children_recursive]: q.hide_render = k in hide
    cam.location = p; fw = (Vector(t) - Vector(p)).normalized(); rt = fw.cross(Vector((0, 1, 0))).normalized(); cam.matrix_world = Matrix.Translation(p) @ Matrix((rt, rt.cross(fw), -fw)).transposed().to_4x4(); cam.data.lens = lens
    S.render.resolution_x, S.render.resolution_y = res; S.render.filepath = f'{ROOT}/pictures/{n}.png'; bpy.ops.render.render(write_still=True)
T = [k for k in O if k.startswith('btn')]
shot('1_back', (150, 260, -300), (0, 0, -8), 95, (1100, 1300), {}, ('cover',))
shot('2_card_slot', (-95, 230, -190), (-14, 34, -6), 95, (1200, 900), {}, ('cover',))
shot('3_parts', (-330, 230, -330), (0, 0, -6), 70, (1500, 1200), {'shell_front': 40, 'shell_back': -48, **{k: 22 for k in T}, 'screen_board': 10, 'glass': 10, 'picture': 10}, ('cover', 'battery', 'speaker', 'screws'))
shot('4_inside', (-40, -90, 390), (0, 0, -8), 95, (1000, 1300), {}, ('cover', 'shell_front', 'pcb', 'screen_board', 'glass', 'picture', 'switches', 'leds', 'battery', 'speaker', 'screws', *T))
shot('5_cover', (150, 260, -300), (0, 0, -8), 95, (1100, 1300))
shot('6_angle', (-215, -190, 330), (0, 0, -8), 95, (1100, 1300), {}, ('cover',))
