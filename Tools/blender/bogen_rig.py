# Bogen-Kapitel Task 12: statisches Bogen-Modell (FBX-Export aus Ash) -> Skelett-Bogen zum Biegen.
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/bogen_rig.py -- <ein.fbx> <aus.fbx>
#
# Lage (gemessen 17.10., Draufsicht): Bogen liegt auf X (Mitte im Ursprung), Spitzen bei +Y, Griff bei -Y, die Sehne ist die gerade
# Verbindung auf der +Y-Seite. Knochen: griff (Wurzel) -> arm_o_1 -> arm_o_2 -> spitze_o (obere Hälfte, +X), dasselbe mit _u (-X),
# sehne (Mitte der Sehne). Gewichte: Holz nach Lage längs X (Griff steif, Wurfarme weich überblendet), Sehne zwischen sehne und den
# Holz an ihrem Ende (zieht ABP_AshBogenBiegen den Knochen sehne zur Hand, entsteht ein V). Sehne = dünnes langes Teil, am Holz
# angewachsenes Band (Grundbogen) oder Teil mit Sehnen-Material („Wire“, Langbogen); fehlt sie (legendärer Bogen), wird eine dünne Sehne
# zwischen den Spitzen eingesetzt. Kollisionsboxen (UCX_*) fliegen raus.
import sys
import bmesh
import bpy
from mathutils import Vector

GRIFF, MITTE, ENDE = 0.12, 0.55, 0.96      # Anteile der halben Bogenlänge: Griff steif bis 12 %, Wurfarm-Knick bei 55 %, Spitze ab 96 %
SEHNE_DICKE = 0.0015                       # m (Radius der eingesetzten Sehne)


def bericht(*a):
    print("BOGENRIG", *a)


ein, aus = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=ein)
for ob in list(bpy.context.scene.objects):
    if ob.name.startswith("UCX_") or ob.type != "MESH":
        bpy.data.objects.remove(ob, do_unlink=True)
teile = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in teile:
    o.select_set(True)
bpy.context.view_layer.objects.active = teile[0]
if len(teile) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = ob.data

# --- Inseln (zusammenhängende Teile) -> Sehne erkennen
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
gesehen, inseln = set(), []
for v in bm.verts:
    if v.index in gesehen:
        continue
    stapel, insel = [v], []
    gesehen.add(v.index)
    while stapel:
        a = stapel.pop()
        insel.append(a.index)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b.index not in gesehen:
                gesehen.add(b.index)
                stapel.append(b)
    inseln.append(insel)
co = [me.vertices[i].co.copy() for i in range(len(me.vertices))]
xmax = max(abs(c.x) for c in co)


def ausdehnung(ids):
    xs, ys, zs = [co[i].x for i in ids], [co[i].y for i in ids], [co[i].z for i in ids]
    return max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)


sehne_ids = set()
for ins in inseln:
    dx, dy, dz = ausdehnung(ins)
    if dx > 0.9 * xmax and dy < 0.03 and dz < 0.03:
        sehne_ids |= set(ins)
art = "eigenes Teil"
if not sehne_ids:
    # Sehne am Holz angewachsen (Holzbogen): dünnes gerades Band oben in der Mitte, deutlich über dem Holz
    mitte = sorted(co[i].y for i in range(len(co)) if abs(co[i].x) < 0.1 * xmax)
    luecke = max(((mitte[k + 1] - mitte[k], k) for k in range(len(mitte) - 1)), default=(0, 0))
    if luecke[0] > 0.05:
        y_band = sum(mitte[luecke[1] + 1:]) / len(mitte[luecke[1] + 1:])
        # Sehne = dünnes Röhrchen um (y_band, z_band) über die ganze Länge, bis sie ins Holz übergeht. S7even 18.10.: „der Wood hat noch
        # immer zwei Knicke“ – vorher endete das Band schon dort, wo das Holz der Sehne auf 4 cm nahe kommt (0,60 m); das Stück bis zum
        # Holz (bis ~0,70 m) zählte als Holz und bog sich mit den Wurfarmen -> zwei Knicke
        # Linie der Sehne (sie liegt im Modell leicht schräg) aus dem Mittelstück: y und z als Gerade über x
        mittig_b = [i for i in range(len(co)) if abs(co[i].y - y_band) < 0.008 and abs(co[i].x) < 0.5 * xmax]

        def gerade(werte):
            n = len(mittig_b)
            mx = sum(co[i].x for i in mittig_b) / n
            mw = sum(werte(i) for i in mittig_b) / n
            sxx = sum((co[i].x - mx) ** 2 for i in mittig_b) or 1e-9
            b_ = sum((co[i].x - mx) * (werte(i) - mw) for i in mittig_b) / sxx
            return lambda x: mw + b_ * (x - mx)
        gy, gz = gerade(lambda i: co[i].y), gerade(lambda i: co[i].z)
        # vom Mittelstück aus den Kanten des Röhrchens folgen, solange sie nahe der Sehnen-Linie bleiben (feste Breite verlor Ringpunkte)
        nah = lambda i: abs(co[i].y - gy(co[i].x)) < 0.008 and abs(co[i].z - gz(co[i].x)) < 0.008
        band, stapel = set(mittig_b), list(mittig_b)
        while stapel:
            a_ = stapel.pop()
            for e in bm.verts[a_].link_edges:
                b_ = e.other_vert(bm.verts[a_]).index
                if b_ not in band and nah(b_):
                    band.add(b_)
                    stapel.append(b_)
        # nur ein Band über >= 80 % der Bogenlänge ist eine Sehne (Langbogen: kleines Teil oben in der Mitte war keine)
        if band and max(co[i].x for i in band) - min(co[i].x for i in band) > 0.8 * xmax:
            sehne_ids = band
            art = f"Röhrchen ({min(co[i].x for i in band):.2f} bis {max(co[i].x for i in band):.2f} m)"
if not sehne_ids:
    # Sehne als eigenes Teil mit Sehnen-Material, aber breiter als 3 cm (Langbogen: flache „Wire“-Leiste, 6 cm in z) – S7even 18.10.:
    # „beim Langbogen sind zwei Sehnen“ (die alte blieb als Holz stehen, daneben wurde eine neue eingesetzt)
    draht = [mi for mi, m in enumerate(me.materials) if m and any(k in m.name.lower() for k in ("wire", "string", "sehne"))]
    sehne_ids = {v for p in me.polygons if p.material_index in draht for v in p.vertices}
    if sehne_ids:
        art = "Material " + "/".join(me.materials[mi].name for mi in draht)
holz_ids = [i for i in range(len(co)) if i not in sehne_ids]


def holz_y(x, fenster=0.03):
    # mittlere Lage (y) des Holzes bei x
    ys = [co[i].y for i in holz_ids if abs(co[i].x - x) < fenster]
    return sum(ys) / len(ys) if ys else 0.0


eingesetzt = False
if not sehne_ids:
    # Spitzen = höchster Holzpunkt (+Y) in den äußersten 6 % je Seite; Sehne als dünnes Sechseck-Rohr mit vielen Ringen (sonst kein V)
    spitzen = {}
    for sd in (1, -1):
        kand = [co[i] for i in holz_ids if sd * co[i].x > 0.94 * xmax]
        spitzen[sd] = max(kand, key=lambda c: c.y)
    a_, b_ = spitzen[-1], spitzen[1]
    bmn = bmesh.new()
    ringe, n_um = 40, 6
    achse = (b_ - a_).normalized()
    q1 = Vector((0, 0, 1))
    q2 = achse.cross(q1).normalized()
    import math
    ring_verts = []
    for r in range(ringe + 1):
        mp = a_.lerp(b_, r / ringe)
        ring_verts.append([bmn.verts.new(mp + (q1 * math.cos(2 * math.pi * k / n_um) + q2 * math.sin(2 * math.pi * k / n_um)) * SEHNE_DICKE) for k in range(n_um)])
    for r in range(ringe):
        for k in range(n_um):
            bmn.faces.new((ring_verts[r][k], ring_verts[r][(k + 1) % n_um], ring_verts[r + 1][(k + 1) % n_um], ring_verts[r + 1][k]))
    sehne_me = bpy.data.meshes.new("Sehne")
    bmn.to_mesh(sehne_me)
    zyl = bpy.data.objects.new("Sehne", sehne_me)
    bpy.context.scene.collection.objects.link(zyl)
    mat = next((m for m in me.materials if m and "wire" in m.name.lower()), me.materials[0] if me.materials else None)
    if mat:
        sehne_me.materials.append(mat)
    n0 = len(me.vertices)
    bpy.ops.object.select_all(action="DESELECT")
    zyl.select_set(True)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()
    me = ob.data
    co = [me.vertices[i].co.copy() for i in range(len(me.vertices))]
    sehne_ids = set(range(n0, len(co)))
    holz_ids = [i for i in range(len(co)) if i not in sehne_ids]
    eingesetzt = True
    art = "eingesetzt"
elif not any(abs(co[i].x) < 0.03 * xmax for i in sehne_ids):
    # kein Sehnen-Punkt in der Mitte -> lange Sehnen-Kanten unterteilen (sonst kein V). Über den Bearbeitungsmodus: nur die langen
    # Kanten auswählen, unterteilen, die Auswahl (alte + neue Sehnen-Punkte) wieder lesen (bmesh-Verweise wurden beim Teilen ungültig)
    bpy.ops.object.mode_set(mode="EDIT")
    bme = bmesh.from_edit_mesh(me)
    bme.verts.ensure_lookup_table()
    for v in bme.verts:
        v.select = False
    for e in bme.edges:
        e.select = False
    lang = [e for e in bme.edges if e.verts[0].index in sehne_ids and e.verts[1].index in sehne_ids and e.calc_length() > 0.04]
    cuts = int(max((e.calc_length() for e in lang), default=0.0) / 0.03)
    for e in lang:
        e.select = True
    bmesh.update_edit_mesh(me)
    if lang:
        bpy.ops.mesh.subdivide(number_cuts=cuts)
    bpy.ops.object.mode_set(mode="OBJECT")
    alt_pos = {(round(co[i].x, 5), round(co[i].y, 5), round(co[i].z, 5)) for i in sehne_ids}
    co = [me.vertices[i].co.copy() for i in range(len(me.vertices))]
    sehne_ids = {v.index for v in me.vertices if v.select or (round(v.co.x, 5), round(v.co.y, 5), round(v.co.z, 5)) in alt_pos}
    holz_ids = [i for i in range(len(co)) if i not in sehne_ids]
    art += f", unterteilt ({len(lang)} Kanten, {cuts} Schnitte)"
mittig = [i for i in sehne_ids if abs(co[i].x) < 0.25 * xmax]
y_sehne = sum(co[i].y for i in mittig) / max(1, len(mittig))
sehne_ende = {sd: max((sd * co[i].x for i in sehne_ids if sd * co[i].x > 0), default=ENDE * xmax) for sd in (1, -1)}
bericht("Punkte", len(co), "Sehne", len(sehne_ids), art, "mittig", len(mittig), "y_sehne", round(y_sehne, 3), "xmax", round(xmax, 3))

# --- Skelett
bpy.ops.object.armature_add(location=(0, 0, 0))
arm = bpy.context.view_layer.objects.active
arm.name = "Armature"            # UE übernimmt den Objektnamen „Armature“ nicht als zusätzlichen Wurzelknochen
arm.data.name = "Armature"
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.data.edit_bones
for b in list(eb):
    eb.remove(b)


def knochen(name, kopf, schwanz, eltern=None):
    b = eb.new(name)
    b.head, b.tail = kopf, schwanz
    if eltern:
        b.parent = eb[eltern]
    b.use_connect = False
    return b


yg = holz_y(0.0, 0.05)
knochen("griff", Vector((0, yg, 0)), Vector((0, yg - 0.05, 0)))
for s, k in ((1, "o"), (-1, "u")):
    x1, x2, x3 = s * GRIFF * xmax, s * MITTE * xmax, s * ENDE * xmax
    p1, p2, p3 = Vector((x1, holz_y(x1), 0)), Vector((x2, holz_y(x2), 0)), Vector((x3, holz_y(x3, 0.02), 0))
    knochen(f"arm_{k}_1", p1, p2, "griff")
    knochen(f"arm_{k}_2", p2, p3, f"arm_{k}_1")
    knochen(f"spitze_{k}", p3, p3 + Vector((s * 0.02, 0, 0)), f"arm_{k}_2")
knochen("sehne", Vector((0, y_sehne, 0)), Vector((0, y_sehne + 0.03, 0)), "griff")
bpy.ops.object.mode_set(mode="OBJECT")

# --- Gewichte
for n in ("griff", "arm_o_1", "arm_o_2", "spitze_o", "arm_u_1", "arm_u_2", "spitze_u", "sehne"):
    ob.vertex_groups.new(name=n)
G = {g.name: g for g in ob.vertex_groups}


def glatt(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def holz_gewichte(t, k):
    # Holz nach Lage längs X: Griff steif, Wurfarme weich überblendet, Spitze starr
    if t < GRIFF:
        return {"griff": 1.0}
    if t < MITTE:
        w = glatt((t - GRIFF) / (MITTE - GRIFF))
        return {"griff": 1.0 - w, f"arm_{k}_1": w}
    if t < ENDE:
        w = glatt((t - MITTE) / (ENDE - MITTE))
        return {f"arm_{k}_1": 1.0 - w, f"arm_{k}_2": w}
    return {f"spitze_{k}": 1.0}


for i, c in enumerate(co):
    s = 1 if c.x >= 0 else -1
    k = "o" if s > 0 else "u"
    if i in sehne_ids:
        # Sehne: Mitte am Knochen sehne, Ende bewegt sich genau wie das Holz an der Stelle, wo die Sehne endet (S7even 18.10.: Grundbogen-
        # Sehne knickte – ihr Ende hing starr an der Spitze, das Holz dort bog sich anders, die Sehne riss vom Holz ab). Endet die Sehne an
        # der Spitze, ist das wie bisher die Spitze.
        u = min(1.0, abs(c.x) / max(sehne_ende[s], 1e-6))
        gw = {"sehne": 1.0 - u}
        for b, w in holz_gewichte(sehne_ende[s] / xmax, k).items():
            gw[b] = gw.get(b, 0.0) + u * w
        for b, w in gw.items():
            G[b].add([i], w, "REPLACE")
        continue
    for b, w in holz_gewichte(abs(c.x) / xmax, k).items():
        G[b].add([i], w, "REPLACE")
mod = ob.modifiers.new("Armature", "ARMATURE")
mod.object = arm
ob.parent = arm

# --- weiße Vertexfarbe: die glTF-Materialien (M_Default) multiplizieren die Grundfarbe damit; ohne Farbschicht setzt der
# Skelett-Import Schwarz ein (S7even 17.10.: „Farbe stimmt nicht“ – Bogen war schwarz), statische Modelle nehmen Weiß an
if "Col" not in ob.data.color_attributes:
    farbe = ob.data.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    for d in farbe.data:
        d.color = (1.0, 1.0, 1.0, 1.0)

# --- Export
bpy.ops.object.select_all(action="DESELECT")
arm.select_set(True)
ob.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=aus, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False,
                         apply_unit_scale=True, mesh_smooth_type="FACE", use_armature_deform_only=True)
bericht("geschrieben", aus, "Knochen", [b.name for b in arm.data.bones])
