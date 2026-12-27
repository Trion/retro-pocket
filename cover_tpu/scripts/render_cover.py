import re, os
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(H); CS = os.path.join(os.path.dirname(OUT), 'case', 'scripts')
s = open(CS + '/render.py', encoding='utf8').read()
a = s.index("bpy.ops.import_scene.gltf"); b = s.index("im = bpy.data.images.new"); s = s[:a] + s[b:]      # no circuit board needed: the case is closed
s = s.replace("a = sys.argv[sys.argv.index('--') + 1:]; only = a[1:]", 'only = []').replace('__file__', repr(CS + '/render.py')).replace("mat('cream', 'E9E2D0')", "mat('cream', 'F1F1EF')").replace("mat('dark', '3A3F47')", "mat('dark', '6E747A')").replace("mat('grey', '3A3F47', .45)", "mat('grey', '5A6066', .45)")
s = s.replace("im = bpy.data.images.new", """bpy.ops.wm.stl_import(filepath=%r); o = bpy.context.object; o.name = 'cover'; O['cover'] = o; o.data.materials.clear(); o.data.materials.append(mat('tpu', '2F6F9F', .5)); bpy.ops.object.shade_auto_smooth(angle=math.radians(28))
im = bpy.data.images.new""" % (OUT + '/stl/cover.stl'), 1)
s = s[:s.index("shot('1_front'")].replace("{ROOT}/pictures/", OUT.replace('\\', '/') + '/pictures/')
exec(s)
shot('1_front', (0, 0, 420), (0, 0, 0), 100, (900, 1200))
shot('2_angle', (-215, -190, 330), (0, 0, -4), 92, (900, 1200))
shot('3_back', (170, 250, -300), (0, 0, -4), 92, (900, 1200))
Z = {k: 45 for k in O if k != 'cover'}
shot('4_apart', (-330, -150, 250), (0, 0, 14), 78, (1000, 1200), {**Z, 'cover': -22})
