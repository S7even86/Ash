# Blender: Bogen-FBX vermessen (Teile, Maße, Sehnen-Kandidaten an der -Y-Seite). Aufruf: blender -b -P bogen_vermessen.py -- <fbx>...
import sys
import bpy
dateien = sys.argv[sys.argv.index("--") + 1:]
for f in dateien:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f)
    pts = []
    for ob in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        m = ob.matrix_world
        pts += [m @ v.co for v in ob.data.vertices]
        print("TEIL", ob.name, len(ob.data.vertices), "Materialien", [s.material.name if s.material else None for s in ob.material_slots])
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    print("BOGEN", f.split("/")[-1], "Punkte", len(pts), "x", round(min(xs), 3), round(max(xs), 3), "y", round(min(ys), 3), round(max(ys), 3), "z", round(min(zs), 3), round(max(zs), 3))
    ymin = min(ys)
    # Verteilung in y je x-Abschnitt: wo liegt das Material am weitesten -Y (Sehne) und +Y (Griff)
    L = max(xs) - min(xs)
    for k in range(11):
        x0 = min(xs) + L * k / 10.0
        sl = [p for p in pts if abs(p.x - x0) < L * 0.03]
        if sl:
            print("  SCHNITT x", round(x0, 3), "y", round(min(p.y for p in sl), 3), round(max(p.y for p in sl), 3), "z", round(min(p.z for p in sl), 3), round(max(p.z for p in sl), 3), "n", len(sl))
