# Blender (Hintergrund): kleine Truhe für den Anfang (Kapitel 16, S7even 31.10.: im Stil der Warzone-Truhen, aber aus Stöcken und Stroh).
# Gleiche Form wie die mittlere Truhe (Eckpfosten, Wände, überstehender Deckel), nur kleiner: Rumpf aus liegenden Stöcken zwischen vier dicken Pfosten,
# Deckel aus Querstöcken mit Strohbündeln darauf, Bindungen aus Strohseil. Innen ein Kasten, damit man durch die Fugen nicht ins Leere sieht.
# Pivot unten Mitte, Vorderseite -Y. Materialslots: M_Holz (UV: u entlang des Stocks, 1 Kachel = 100 cm), M_Stroh (u entlang, 1 Kachel = 20 cm).
# Material setzt Tools/archiv-altes-ash/setup_truhen.py in Ash. Export: Tools/blender/out/SM_AshChest_Small.fbx (Meter, +Z oben).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_truhe_klein.py
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector, noise

random.seed(11)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "SM_AshChest_Small.fbx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
CM = 0.01
HOLZ, STROH = 0, 1
MATS = [bpy.data.materials.new(n) for n in ("M_Holz", "M_Stroh")]
B, T, H = 110.0, 64.0, 54.0             # Breite, Tiefe, Rumpfhöhe (cm)
PX, PY = B / 2 - 5, T / 2 - 5           # Pfostenmitten

bm = bmesh.new()
uvl = bm.loops.layers.uv.new("UVMap")


def stock(p0, p1, r, mat=HOLZ, teile=None, tub=8, biegen=0.8, flach=1.0, spitz=0.0):
    """Unregelmäßiges Rohr von p0 nach p1 mit Endkappen. flach staucht den Querschnitt in Z, spitz verjüngt die Enden."""
    p0, p1 = Vector(p0), Vector(p1)
    ach = p1 - p0
    lang = ach.length
    teile = teile or max(4, int(lang / 6))
    a = ach.normalized()
    q1 = a.cross(Vector((0, 0, 1)))
    q1 = q1.normalized() if q1.length > 0.01 else Vector((1, 0, 0))
    q2 = q1.cross(a).normalized()
    u_kachel = 20.0 if mat == STROH else 100.0
    sa, sb = random.uniform(0, 50), random.uniform(0, 50)
    ringe = []
    for i in range(teile + 1):
        t = i / teile
        bog = math.sin(t * math.pi)
        m = p0 + ach * t + q1 * noise.noise(Vector((t * 2.2, sa, 0))) * biegen * 2 * bog + q2 * noise.noise(Vector((t * 2.2, sb, 0))) * biegen * 2 * bog
        rr = r * (1 + noise.noise(Vector((t * 6, sa, 3))) * 0.14)
        if spitz:
            rr *= 1 - spitz * abs(2 * t - 1) ** 3
        ringe.append([bm.verts.new((m + q1 * math.cos(w) * rr + q2 * math.sin(w) * rr * flach) * CM)
                      for w in (2 * math.pi * j / tub for j in range(tub))])
    for i in range(teile):
        for j in range(tub):
            f = bm.faces.new((ringe[i][j], ringe[i + 1][j], ringe[i + 1][(j + 1) % tub], ringe[i][(j + 1) % tub]))
            f.material_index = mat
            for loop, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uvl].uv = (sa + ii * lang / teile / u_kachel, sb + jj / tub * (2 * math.pi * r / u_kachel))
    for ring, um in ((ringe[0], True), (ringe[-1], False)):
        f = bm.faces.new(list(reversed(ring)) if um else ring)
        f.material_index = mat
        for loop in f.loops:
            loop[uvl].uv = (loop.vert.co.x * 3 + sa, loop.vert.co.y * 3 + sb)


def bindung(mitte, r, windungen=3, achse="Z"):
    """Strohseil: übereinanderliegende Ringe um einen Stock."""
    m = Vector(mitte)
    for k in range(windungen):
        n = 14
        punkte = []
        for i in range(n):
            w = 2 * math.pi * i / n
            ver = (k - (windungen - 1) / 2) * 1.25
            p = {"Z": Vector((math.cos(w) * r, math.sin(w) * r, ver)),
                 "X": Vector((ver, math.cos(w) * r, math.sin(w) * r)),
                 "Y": Vector((math.cos(w) * r, ver, math.sin(w) * r))}[achse]
            punkte.append(m + p)
        ringe = []
        for p in punkte:
            ringe.append([bm.verts.new((p + Vector((math.cos(b), math.sin(b), 0)) * 0.7 * (1 if achse == "Z" else 0) + Vector((0, 0, math.sin(b) * 0.7)) * (1 if achse == "Z" else 1) + (Vector((math.cos(b) * 0.7, 0, 0)) if achse == "Y" else Vector((0, math.cos(b) * 0.7, 0)) if achse == "X" else Vector())) * CM)
                          for b in (2 * math.pi * j / 6 for j in range(6))])
        for i in range(n):
            for j in range(6):
                f = bm.faces.new((ringe[i][j], ringe[(i + 1) % n][j], ringe[(i + 1) % n][(j + 1) % 6], ringe[i][(j + 1) % 6]))
                f.material_index = STROH
                for loop, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    loop[uvl].uv = (ii * 0.2, jj / 6)


def z_reihe(z0, z1, r):
    z, aus = z0, []
    while z < z1:
        rr = r * random.uniform(0.85, 1.15)
        aus.append((z, rr))
        z += rr * 1.85
    return aus


# Innenkasten
g = bmesh.ops.create_cube(bm, size=1.0)
for v in g["verts"]:
    v.co = Vector((v.co.x * (2 * PX - 3), v.co.y * (2 * PY - 3), (v.co.z + 0.5) * (H - 5) + 4)) * CM
for f in {f for v in g["verts"] for f in v.link_faces}:
    f.material_index = HOLZ
    for loop in f.loops:
        loop[uvl].uv = (loop.vert.co.x * 1.0 + loop.vert.co.z, loop.vert.co.y * 1.0 + loop.vert.co.z)

# Pfosten
for sx in (-1, 1):
    for sy in (-1, 1):
        stock((sx * PX, sy * PY, 0), (sx * PX + random.uniform(-.8, .8), sy * PY + random.uniform(-.8, .8), H + 1), 4.4, biegen=0.5, tub=10)
# Vorder- und Rückwand: liegende Stöcke, außen an den Pfosten vorbei
for sy in (-1, 1):
    for z, r in z_reihe(5.0, H - 2, 2.5):
        ue = random.uniform(1.5, 6)
        stock((-PX - ue, sy * (PY + 1.5), z), (PX + random.uniform(1.5, 6), sy * (PY + 1.5), z + random.uniform(-.4, .4)), r)
# Seitenwände: zwischen den Pfosten, halb versetzt
for sx in (-1, 1):
    for z, r in z_reihe(6.2, H - 3, 2.3):
        stock((sx * (PX + 1), -PY + 2, z), (sx * (PX + 1), PY - 2, z + random.uniform(-.4, .4)), r, biegen=0.5)
# Bindungen an den Pfosten
for sx in (-1, 1):
    for sy in (-1, 1):
        for z in (11.0, H - 6.0):
            bindung((sx * PX, sy * PY, z), 4.9)

# Deckel: Rahmen, Querstöcke, darauf Strohbündel
ZD = H + 4.0
for sy in (-1, 1):
    stock((-B / 2 - 4, sy * (T / 2 - 1), ZD), (B / 2 + 4, sy * (T / 2 - 1), ZD), 3.2)
x = -B / 2 + 1
while x < B / 2:
    stock((x, -T / 2 - 5, ZD + 3.6), (x + random.uniform(-1, 1), T / 2 + 5, ZD + 3.6), random.uniform(2.0, 2.5), biegen=0.5)
    x += random.uniform(4.6, 5.4)
REIHEN = 7
for i in range(REIHEN):
    t = (i + 0.5) / REIHEN * 2 - 1
    y = t * (T / 2 + 2.5)
    z = ZD + 7.0 + (1 - t * t) * 4.2
    stock((-B / 2 - 7, y, z), (B / 2 + 7, y + random.uniform(-.8, .8), z), 6.2, STROH, teile=26, tub=12, biegen=0.6, flach=0.72, spitz=0.3)
# lose Halme obendrauf und an den Enden, damit es nicht nach Wülsten aussieht
for i in range(170):
    t = random.uniform(-1, 1)
    y = t * (T / 2 + 5)
    x0 = random.uniform(-B / 2 - 9, B / 2 - 8)
    lang = random.uniform(14, 34)
    z = ZD + 10.8 + (1 - t * t) * 4.2 + random.uniform(-0.4, 1.0)
    stock((x0, y, z), (x0 + lang, y + random.uniform(-3, 3), z + random.uniform(-.5, .5)), random.uniform(0.28, 0.42), STROH, teile=4, tub=5, biegen=0.5)
# Dachlatten quer über das Stroh, festgebunden
for xl in (-B / 2 + 18, B / 2 - 18):
    n = 12
    punkte = []
    for i in range(n + 1):
        t = i / n * 2 - 1
        punkte.append(Vector((xl + t * 0.7, t * (T / 2 + 6), ZD + 12.5 + (1 - t * t) * 4.4)))
    for p, q in zip(punkte, punkte[1:]):
        stock(p, q, 1.9, teile=2, biegen=0.0)
    for sy in (-1, 1):
        bindung((xl, sy * (T / 2 + 2), ZD + 8.0), 6.0, windungen=3, achse="X")
# Riegel vorn: kurzer Knebel mit Schlaufe
stock((-1, -T / 2 - 3.5, H + 2), (1, -T / 2 - 3.5, H - 14), 1.5, biegen=0.2)
bindung((0, -T / 2 - 3.4, H - 1), 2.3, windungen=3)

me = bpy.data.meshes.new("Truhe")
bm.to_mesh(me)
ob = bpy.data.objects.new("SM_AshChest_Small", me)
bpy.context.collection.objects.link(ob)
for m in MATS:
    ob.data.materials.append(m)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(55))
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                         mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
d = ob.dimensions
print(f"ASH-TRUHE exportiert {OUT}: {d.x / CM:.1f} x {d.y / CM:.1f} x {d.z / CM:.1f} cm, {len(me.polygons)} Flächen")
