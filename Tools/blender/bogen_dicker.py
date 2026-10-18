# Bogen dicker machen (S7even 19.10.: „der legendäre Bogen könnte ein wenig dicker sein“): statisches Bogen-Modell (FBX-Export aus Ash)
# -> Querschnitt des Holzes um seine eigene Mitte vergrößern, Form/Länge bleiben. Aufruf:
#   "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/bogen_dicker.py -- <ein.fbx> <aus.fbx> [faktor=1.25]
# Lage wie bogen_rig.py: Bogen auf X, Mitte im Ursprung. Mitte des Querschnitts je Stelle x aus dem Teil über die ganze Länge (Körper), auch
# angehängte Teile (Zierranken) werden um diese Mitte gestreckt und bleiben so anliegend. Dünne lange Teile (Sehne) bleiben unverändert,
# die Spitzen (ab 85 % der halben Länge) werden weich auf 1,0 zurückgeführt (Haken behalten ihre Form). Kollision (UCX_*) bleibt unverändert.
import sys

import bmesh
import bpy

arg = sys.argv[sys.argv.index("--") + 1:]
ein, aus = arg[:2]
FAKTOR = float(arg[2]) if len(arg) > 2 else 1.25
SPITZE_AB, SPITZE_BIS = 0.85, 0.90   # Anteil der halben Länge: ab hier auf 1,0 zurück
FENSTER = 0.015                      # m, halbe Breite des Abschnitts für die Mitte

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=ein)
sichtbar = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith("UCX_")]
for ob in sichtbar:
    bpy.context.view_layer.objects.active = ob
    me = ob.data
    mw = ob.matrix_world
    co = [mw @ v.co for v in me.vertices]
    xmax = max(abs(c.x) for c in co)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    insel, k = [-1] * len(co), 0
    for v in bm.verts:
        if insel[v.index] >= 0:
            continue
        st = [v]
        insel[v.index] = k
        while st:
            a = st.pop()
            for e in a.link_edges:
                b = e.other_vert(a)
                if insel[b.index] < 0:
                    insel[b.index] = k
                    st.append(b)
        k += 1
    groesse = [insel.count(i) for i in range(k)]
    # Körper = Teil, das über die ganze Länge reicht (nicht das mit den meisten Punkten – beim legendären Bogen hat die Zierranke mehr)
    weite = [max(co[j].x for j in range(len(co)) if insel[j] == i) - min(co[j].x for j in range(len(co)) if insel[j] == i) for i in range(k)]
    koerper = max(range(k), key=lambda i: (weite[i] > 0.9 * 2 * xmax, -abs(weite[i] - 2 * xmax), groesse[i]))
    sehne = set()
    for i in range(k):
        ids = [j for j in range(len(co)) if insel[j] == i]
        dx = max(co[j].x for j in ids) - min(co[j].x for j in ids)
        dy = max(co[j].y for j in ids) - min(co[j].y for j in ids)
        dz = max(co[j].z for j in ids) - min(co[j].z for j in ids)
        if i != koerper and dx > 0.8 * xmax and dy < 0.03 and dz < 0.03:
            sehne.add(i)
    k_ids = [j for j in range(len(co)) if insel[j] == koerper]
    k_ids.sort(key=lambda j: co[j].x)
    xs = [co[j].x for j in k_ids]
    import bisect

    def mitte(x):
        a, b = bisect.bisect_left(xs, x - FENSTER), bisect.bisect_right(xs, x + FENSTER)
        sel = k_ids[a:b] or [k_ids[min(len(k_ids) - 1, bisect.bisect_left(xs, x))]]
        return sum(co[j].y for j in sel) / len(sel), sum(co[j].z for j in sel) / len(sel)

    inv = mw.inverted()
    neu = 0
    for j, v in enumerate(me.vertices):
        if insel[j] in sehne:
            continue
        t = abs(co[j].x) / xmax
        w = 1.0 if t <= SPITZE_AB else max(0.0, (SPITZE_BIS - t) / (SPITZE_BIS - SPITZE_AB))
        f = 1.0 + (FAKTOR - 1.0) * w
        if f == 1.0:
            continue
        my, mz = mitte(co[j].x)
        c = co[j].copy()
        c.y = my + (c.y - my) * f
        c.z = mz + (c.z - mz) * f
        v.co = inv @ c
        neu += 1
    me.update()
    print("BOGENDICK", ob.name, "Punkte", len(co), "Teile", k, "Körper", groesse[koerper], "Sehne", [groesse[i] for i in sehne], "verschoben", neu, "Faktor", FAKTOR)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=aus, use_selection=True, object_types={"MESH"}, apply_unit_scale=True, mesh_smooth_type="FACE", bake_anim=False)
print("BOGENDICK geschrieben", aus)
