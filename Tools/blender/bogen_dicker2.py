# Bogen behutsam dicker machen, 2. Fassung (S7even 21.10.: „zu dick, vor allem an den Wurfarmen, wirkt wuchtig; die Schlange kann man kaum erkennen“ –
# bogen_dicker.py streckte auch die Zierteile (Schlange, Haken) mit und machte die Wurfarme zu Keulen).
# Jetzt: nur das Holz (Teil über die ganze Länge) wird im Querschnitt um die eigene Mitte gestreckt, gleichmäßig über die Länge, nur die
# Spitzen (ab SPITZE_AB) laufen auf 1,0 aus; Schlange und Haken werden nicht gestreckt, sondern nur um den Radius-Zuwachs des Holzes
# nach außen verschoben (bleiben auf der Oberfläche, behalten ihre Form). Sehne und Kollision (UCX_*) unverändert.
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/bogen_dicker2.py -- <ein.fbx> <aus.fbx> [faktor=1.3]
import bisect
import sys

import bmesh
import bpy

arg = sys.argv[sys.argv.index("--") + 1:]
ein, aus = arg[:2]
FAKTOR = next((float(a) for a in arg[2:] if a.replace('.', '').isdigit()), 1.3)
# Zielmaße statt Faktor (S7even 21.10.: Wurfarme viel dünner als der Griff – Original Radius Griff 1,1 / Wurfarm 0,5 / Spitze 0,4 cm, Cool Bow ~1,9):
# "ziel=<griff>/<arm>/<spitze>" in cm, der Faktor wird je Stelle so gewählt, dass der Holz-Radius dort das Zielmaß erreicht (dazwischen linear)
ZIEL = next((tuple(float(v) for v in a.split("=")[1].split("/")) for a in arg[2:] if a.startswith("ziel=")), None)
SPITZE_AB, SPITZE_BIS = 0.9, 0.97   # Anteil der halben Länge: ab hier auf 1,0 zurück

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
    weite = [max(co[j].x for j in range(len(co)) if insel[j] == i) - min(co[j].x for j in range(len(co)) if insel[j] == i) for i in range(k)]
    koerper = max(range(k), key=lambda i: (weite[i] > 0.9 * 2 * xmax, -abs(weite[i] - 2 * xmax), groesse[i]))
    sehne = set()
    for i in range(k):
        ids = [j for j in range(len(co)) if insel[j] == i]
        dy = max(co[j].y for j in ids) - min(co[j].y for j in ids)
        dz = max(co[j].z for j in ids) - min(co[j].z for j in ids)
        if i != koerper and weite[i] > 0.8 * xmax and dy < 0.03 and dz < 0.03:
            sehne.add(i)
    k_ids = sorted([j for j in range(len(co)) if insel[j] == koerper], key=lambda j: co[j].x)
    # Das Holz ist grob gebaut (Ringe nur alle paar cm): Mitte und Radius je Ring (Punkte mit gleichem x, 2 mm Toleranz) und dazwischen
    # linear – ein festes Fenster traf sonst oft nur einen Punkt (Mitte = der Punkt selbst, Radius 0 -> Keulen, Schlange ohne Versatz)
    ringe = []
    for j in k_ids:
        if ringe and abs(co[j].x - ringe[-1][0]) < 0.002:
            ringe[-1][1].append(j)
        else:
            ringe.append([co[j].x, [j]])
    ring_daten = []
    for x, ids in ringe:
        my, mz = sum(co[j].y for j in ids) / len(ids), sum(co[j].z for j in ids) / len(ids)
        r = sum(((co[j].y - my) ** 2 + (co[j].z - mz) ** 2) ** 0.5 for j in ids) / len(ids)
        ring_daten.append((x, my, mz, r))
    ring_x = [d[0] for d in ring_daten]
    # geglättetes Radius-Profil (±6 cm, nach Punktzahl gewichtet): der Zielmaß-Faktor bezieht sich darauf, nicht auf den einzelnen Ring –
    # sonst blähen dünne Hälse neben dem Griff zu Rauten auf (21.10. gesehen)
    GLATT = 0.06
    ring_glatt = []
    for x, _, _, _ in ring_daten:
        g = [(d[3], len(ids)) for d, (xx, ids) in zip(ring_daten, ringe) if abs(d[0] - x) <= GLATT]
        ring_glatt.append(sum(r * n for r, n in g) / max(1, sum(n for _, n in g)))

    def radius_glatt(x):
        i = bisect.bisect_left(ring_x, x)
        if i <= 0:
            return ring_glatt[0]
        if i >= len(ring_glatt):
            return ring_glatt[-1]
        x0, x1 = ring_x[i - 1], ring_x[i]
        t = (x - x0) / (x1 - x0) if x1 > x0 else 0.0
        return ring_glatt[i - 1] + (ring_glatt[i] - ring_glatt[i - 1]) * t

    def mitte_radius(x):
        i = bisect.bisect_left(ring_x, x)
        if i <= 0:
            return ring_daten[0][1:]
        if i >= len(ring_daten):
            return ring_daten[-1][1:]
        x0, y0, z0, r0 = ring_daten[i - 1]
        x1, y1, z1, r1 = ring_daten[i]
        t = (x - x0) / (x1 - x0) if x1 > x0 else 0.0
        return y0 + (y1 - y0) * t, z0 + (z1 - z0) * t, r0 + (r1 - r0) * t

    def faktor(x):
        t = abs(x) / xmax
        if ZIEL:
            g, a_, sp = [v / 100.0 for v in ZIEL]
            # Griff bis 12 % der halben Länge, Wurfarm ab 25 % bis 85 %, Spitze ab 97 %; dazwischen linear
            if t <= 0.12:
                soll = g
            elif t <= 0.25:
                soll = g + (a_ - g) * (t - 0.12) / 0.13
            elif t <= 0.85:
                soll = a_
            elif t <= 0.97:
                soll = a_ + (sp - a_) * (t - 0.85) / 0.12
            else:
                soll = sp
            r = radius_glatt(x)
            return min(4.0, max(1.0, soll / r)) if r > 1e-4 else 1.0   # nie dünner als das Original, höchstens vierfach
        w = 1.0 if t <= SPITZE_AB else max(0.0, (SPITZE_BIS - t) / (SPITZE_BIS - SPITZE_AB))
        return 1.0 + (FAKTOR - 1.0) * w

    inv = mw.inverted()
    n_holz = n_zier = 0
    for j, v in enumerate(me.vertices):
        if insel[j] in sehne:
            continue
        f = faktor(co[j].x)
        if f == 1.0:
            continue
        my, mz, r = mitte_radius(co[j].x)
        c = co[j].copy()
        if insel[j] == koerper:
            c.y = my + (c.y - my) * f
            c.z = mz + (c.z - mz) * f
            n_holz += 1
        else:
            dy, dz = c.y - my, c.z - mz
            d = (dy * dy + dz * dz) ** 0.5
            if d > 1e-6:
                zuwachs = r * (f - 1.0)   # Radius-Zuwachs des Holzes an dieser Stelle
                c.y += dy / d * zuwachs
                c.z += dz / d * zuwachs
            n_zier += 1
        v.co = inv @ c
    me.update()
    print("BOGENDICK2", ob.name, "Punkte", len(co), "Teile", k, "Körper", groesse[koerper], "Sehne", [groesse[i] for i in sehne],
          "Holz gestreckt", n_holz, "Zierteile verschoben", n_zier, "Faktor", FAKTOR, "Ziel", ZIEL,
          "Ringe", len(ringe), "Holz-Radius Mitte/Wurfarm/Spitze cm", round(mitte_radius(0.0)[2] * 100, 2), round(mitte_radius(xmax * 0.5)[2] * 100, 2), round(mitte_radius(xmax * 0.85)[2] * 100, 2))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=aus, use_selection=True, object_types={"MESH"}, apply_unit_scale=True, mesh_smooth_type="FACE", bake_anim=False)
print("BOGENDICK2 geschrieben", aus)
