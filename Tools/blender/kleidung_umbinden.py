# Kleidung 27.10.: Lager-Kleidung auf den MetaHuman-Körper umsetzen und an das MetaHuman-Skelett binden (S7even: Wams 052, Hose 081,
# Helm 003 aus ROG; Hemd/Hose/Schuhe aus Teil 650, CGTrader „Medieval Clothes“, starr).
# 1. Mit Skelett (ROG): jeder Knochen des Pakets bekommt eine Abbildung seines Knochenstücks auf das gleiche Stück am MetaHuman (Drehung +
#    Streckung längs des Knochens, Ketten Wirbelsäule/Hals/Arme/Beine nach Bogenlänge), die Punkte folgen über die Paket-Gewichte.
# 2. Starr (650): Punkte bleiben, wo sie sind (Modell steht schon in MetaHuman-Größe).
# 3. Gewichte von der Haut übernehmen (6 nächste Hautpunkte, nach Abstand gewichtet); Kopfteile ganz an „head“.
# 4. Aus der Haut drücken: Punkte unter der Haut bzw. näher als ABSTAND auf Abstand schieben (Kopfteile gegen das Gesicht).
# Aufruf: blender -b -P Tools/blender/kleidung_umbinden.py -- <quelle.fbx> <aus.fbx> <SK_Name> [teile=a,b] [kopf] [abstand=0.004] [weite=1.0]
import math
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

args = sys.argv[sys.argv.index("--") + 1:]
QUELLE, AUS, NAME = args[:3]
opt = dict(a.split("=", 1) if "=" in a else (a, "1") for a in args[3:])
TEILE = [t.lower() for t in opt["teile"].split(",")] if "teile" in opt else None
KOPF = "kopf" in opt
HALS = "hals" in opt   # 28.10.: hoher Kragen (Wollwams) – auch aus dem Gesichtsnetz drücken und dort dessen Gewichte nehmen
ABSTAND = float(opt.get("abstand", 0.004))   # m
WEITE = float(opt.get("weite", 1.0))          # Weite quer zum Knochen (1 = wie im Paket)
# feld (02.11.): Herausdrücken und Gewichte als stetiges Feld im Raum statt je Punkt. Stücke aus vielen Inseln und Lagen (Hemd 650: 129 Inseln, Kragen doppelt)
# rissen beim Schieben je Punkt auf (Glätten über Kanten erreicht die Nachbarinsel nicht, der harte Rest schiebt Einzelpunkte); ein Feld bewegt alle Lagen gemeinsam.
FELD = "feld" in opt
OUT = "G:/Game/Tools/blender/out/kleidung/"

bpy.ops.wm.read_factory_settings(use_empty=True)


def lade(pfad):
    vor = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=pfad)
    return [o for o in bpy.data.objects if o not in vor]


def welt(o):
    m = o.matrix_world
    return [m @ v.co for v in o.data.vertices]


neu_mh = lade(OUT + "MH_Ash_M_Body_voll.fbx")
mh_arm = next(o for o in neu_mh if o.type == "ARMATURE")
koerper = next(o for o in neu_mh if o.type == "MESH")
gesicht_neu = lade(OUT + "MH_Ash_M_K1_Face.fbx") if KOPF or HALS else []
gesicht = max((o for o in gesicht_neu if o.type == "MESH"), key=lambda o: len(o.data.vertices), default=None)

neu = lade(QUELLE)
q_arm = next((o for o in neu if o.type == "ARMATURE"), None)
# Kleidungs-FBX enthalten nur die benutzten Knochen -> Ruhelage der Ketten aus dem vollen Paket-Skelett (skelett=<fbx>, gleiche Ruhelage)
neu_sk = lade(opt["skelett"]) if "skelett" in opt and q_arm else []
k_arm = next((o for o in neu_sk if o.type == "ARMATURE"), q_arm)
meshes = [o for o in neu if o.type == "MESH"]
lod0 = [o for o in meshes if "_lod" not in o.name.lower() or o.name.lower().endswith("_lod0")]
stuecke = [o for o in lod0 if not TEILE or o.name.lower().split(".")[0] in TEILE]
print("UMB Stücke", [o.name for o in stuecke], "Skelett", q_arm.name if q_arm else "keins")
if KOPF or HALS:   # 28.10.: ROG-Mütze (und Wams-Kragen) besteht aus Teilen, nur deckungsgleich -> beim Anpassen klaffte die Mittelnaht am Hinterkopf auf
    import bmesh
    for o in stuecke:
        bm = bmesh.new(); bm.from_mesh(o.data); vor = len(bm.verts)
        mw_ = o.matrix_world   # Wams: nur der Kragen (alles verbinden verklebte Schulterlappen und harte Kanten)
        nv = bm.verts if KOPF else [v for v in bm.verts if (mw_ @ v.co).z > 1.63]
        bmesh.ops.remove_doubles(bm, verts=nv, dist=max(o.dimensions) / max(o.scale) * 1e-4)
        print("UMB Naht verbunden", o.name, vor - len(bm.verts), "Punkte"); bm.to_mesh(o.data); bm.free()


def kopf_pos(arm, name):
    b = arm.data.bones.get(name)
    return arm.matrix_world @ b.head_local if b else None


def kette_pfad(arm, anfang, ende):
    # Knochennamen von anfang bis ende entlang der Elternkette (ende ist Nachfahre von anfang)
    b = arm.data.bones.get(ende); pfad = []
    while b:
        pfad.append(b.name)
        if b.name == anfang:
            return list(reversed(pfad))
        b = b.parent
    return None


def bogen(punkte):
    s = [0.0]
    for a, b in zip(punkte, punkte[1:]):
        s.append(s[-1] + (b - a).length)
    return [x / s[-1] for x in s] if s[-1] > 0 else s


def an_stelle(punkte, t):
    s = bogen(punkte)
    for i in range(len(punkte) - 1):
        if t <= s[i + 1] or i == len(punkte) - 2:
            u = (t - s[i]) / max(s[i + 1] - s[i], 1e-9)
            return punkte[i].lerp(punkte[i + 1], u)


def abbildung(s0, s1, t0, t1):
    ds, dt = s1 - s0, t1 - t0
    r = ds.normalized().rotation_difference(dt.normalized()).to_matrix().to_4x4()
    k = dt.length / max(ds.length, 1e-9)
    a = ds.normalized()
    st = Matrix.Identity(3) * WEITE
    for i in range(3):
        for j in range(3):
            st[i][j] += (k - WEITE) * a[i] * a[j]
    return Matrix.Translation(t0) @ r @ st.to_4x4() @ Matrix.Translation(-s0)


A = {}
if q_arm and "direkt" not in opt:   # direkt (28.10.): Paket steht schon in MetaHuman-Form (Polyphoria „meta“), Punkte bleiben
    KETTEN = [("pelvis", "neck_01"), ("neck_01", "head"), ("clavicle_l", "middle_01_l"), ("clavicle_r", "middle_01_r"),
              ("thigh_l", "ball_l"), ("thigh_r", "ball_r")]
    # 28.10.: Finger als eigene Ketten (Handschuhe: gerade Paket-Finger gegen gekrümmte MetaHuman-Finger)
    KETTEN += [(f"{f}_01_{s_}", f"{f}_03_{s_}") for s_ in "lr" for f in ("index", "middle", "ring", "pinky", "thumb")]
    for anfang, ende in KETTEN:
        qp, mp = kette_pfad(k_arm, anfang, ende), kette_pfad(mh_arm, anfang, ende)
        if not qp or not mp:
            print("UMB Kette fehlt", anfang, ende, bool(qp), bool(mp)); continue
        qs = [kopf_pos(k_arm, n) for n in qp]; ms = [kopf_pos(mh_arm, n) for n in mp]
        ts = [an_stelle(ms, t) for t in bogen(qs)]
        for i in range(len(qp) - 1):
            A[qp[i]] = abbildung(qs[i], qs[i + 1], ts[i], ts[i + 1])
    # Kopf: wie das Halsstück gedreht, ohne Streckung, Gelenk auf Gelenk
    if "neck_01" in A and k_arm.data.bones.get("head"):
        h_q, h_m = kopf_pos(k_arm, "head"), kopf_pos(mh_arm, "head")
        r = A["neck_01"].to_3x3().normalized().to_4x4()
        A["head"] = Matrix.Translation(h_m) @ r @ Matrix.Translation(-h_q)
    for b in q_arm.data.bones:   # übrige Knochen: Abbildung des nächsten Vorfahren
        if b.name not in A:
            p = b.parent
            while p and p.name not in A:
                p = p.parent
            A[b.name] = A[p.name] if p else Matrix.Identity(4)
    print("UMB Abbildungen", len(A), "Knochen")

# Kopfteile mit quellkopf=<fbx>: Schädel des Pakets (über dem head-Gelenk) achsweise auf den MetaHuman-Schädel abbilden – das Hals-Stück
# allein ließ den ROG-Helm zu hoch und zu weit hinten sitzen (Kopfform und Gelenklage verschieden).
KOPF_ABB = None
if KOPF and "quellkopf" in opt and gesicht:
    rk = max((o for o in lade(opt["quellkopf"]) if o.type == "MESH" and ("_lod" not in o.name.lower() or o.name.lower().endswith("_lod0"))),
             key=lambda o: len(o.data.vertices))
    def schaedel(punkte, hz):
        p = [w for w in punkte if w.z >= hz]
        lo = Vector([min(w[i] for w in p) for i in range(3)]); hi = Vector([max(w[i] for w in p) for i in range(3)])
        return lo, hi
    hq, hm = kopf_pos(k_arm, "head").z, kopf_pos(mh_arm, "head").z
    qlo, qhi = schaedel(welt(rk), hq); mlo, mhi = schaedel(welt(gesicht), hm)
    qlo.z, mlo.z = hq, hm
    KOPF_ABB = (qlo, qhi, mlo, mhi)
    print("UMB Schädel Paket", [round(x, 3) for x in qlo], [round(x, 3) for x in qhi], "MetaHuman", [round(x, 3) for x in mlo], [round(x, 3) for x in mhi])


def kopf_abb(p):
    qlo, qhi, mlo, mhi = KOPF_ABB
    return Vector([mlo[i] + (p[i] - qlo[i]) * (mhi[i] - mlo[i]) / max(qhi[i] - qlo[i], 1e-6) for i in range(3)])


# Starre Modelle ohne Skelett (650): gedachtes Skelett aus der Form schätzen (Beine aus Schuhen, Arme aus den Ärmelenden, Rumpf = MetaHuman),
# Punkte nach Nähe zu den Knochenstücken gewichten und wie oben auf den MetaHuman abbilden. drehen=180: Modell schaut nach +Y.
STARR = []   # (Quell-Anfang, Quell-Ende, Abbildung)
if not q_arm and not KOPF:
    if "drehen" in opt:
        dreh = Matrix.Rotation(math.radians(float(opt["drehen"])), 4, "Z")
        for o in meshes:
            o.matrix_world = dreh @ o.matrix_world
    alle = [p for o in lod0 for p in welt(o)]
    xmax = max(abs(q.x) for q in alle)
    mp = {n: kopf_pos(mh_arm, n) for n in ("pelvis", "neck_01", "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r", "hand_l", "hand_r",
                                         "middle_01_l", "middle_01_r", "thigh_l", "thigh_r", "calf_l", "calf_r", "foot_l", "foot_r", "ball_l", "ball_r")}
    STARR.append((mp["pelvis"], mp["neck_01"], abbildung(mp["pelvis"], mp["neck_01"], mp["pelvis"], mp["neck_01"])))   # Rumpf: nur Weite
    for s in ("l", "r"):
        vz = 1 if mp["foot_" + s].x > 0 else -1
        schuh = [p for p in alle if p.z < 0.16 and p.x * vz > 0.05]
        sz = max((q.z for q in schuh), default=0)
        hand = [p for p in alle if p.x * vz > 0.0 and abs(p.x) > xmax - 0.05]
        if schuh:
            oben = [p for p in schuh if p.z > sz - 0.03]
            f = sum(oben, Vector()) / len(oben); f.z = mp["foot_" + s].z
            h = mp["thigh_" + s]
            k = h.lerp(f, (mp["calf_" + s] - h).length / ((mp["calf_" + s] - h).length + (mp["foot_" + s] - mp["calf_" + s]).length))
            ball = f + (mp["ball_" + s] - mp["foot_" + s])
            for a, b, ta, tb in ((h, k, mp["thigh_" + s], mp["calf_" + s]), (k, f, mp["calf_" + s], mp["foot_" + s]),
                                 (f, ball, mp["foot_" + s], mp["ball_" + s])):
                STARR.append((a, b, abbildung(a, b, ta, tb)))
            print("UMB Bein", s, "Knöchel Modell", [round(x, 3) for x in f], "MetaHuman", [round(x, 3) for x in mp["foot_" + s]])
        if hand:
            w = sum(hand, Vector()) / len(hand)
            sh = mp["upperarm_" + s]
            lo, la = (mp["lowerarm_" + s] - sh).length, (mp["hand_" + s] - mp["lowerarm_" + s]).length
            e = sh.lerp(w, lo / (lo + la))
            fi = w + (mp["middle_01_" + s] - mp["hand_" + s])
            for a, b, ta, tb in ((sh, e, sh, mp["lowerarm_" + s]), (e, w, mp["lowerarm_" + s], mp["hand_" + s]),
                                 (w, fi, mp["hand_" + s], mp["middle_01_" + s])):
                STARR.append((a, b, abbildung(a, b, ta, tb)))
            print("UMB Arm", s, "Handgelenk Modell", [round(x, 3) for x in w], "MetaHuman", [round(x, 3) for x in mp["hand_" + s]])


def stueck_abstand(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length


# 1. umsetzen
for o in stuecke:
    ws = welt(o)
    if STARR:
        neu_ws = []
        for p in ws:
            d = [stueck_abstand(p, a, b) for a, b, m in STARR]
            dmin = min(d)
            gew = [math.exp(-((x - dmin) / 0.04) ** 2) for x in d]
            s = sum(gew)
            neu_ws.append(sum(((m @ p) * (g / s) for (a, b, m), g in zip(STARR, gew)), Vector()))
        ws = neu_ws
    elif KOPF_ABB:
        ws = [kopf_abb(p) for p in ws]
    elif q_arm:
        gi = {g.index: g.name for g in o.vertex_groups}
        for i, v in enumerate(o.data.vertices):
            summe, neu_p = 0.0, Vector()
            for g in v.groups:
                m = A.get(gi[g.group])
                if m is not None and g.weight > 0:
                    neu_p += (m @ ws[i]) * g.weight; summe += g.weight
            if summe > 0:
                ws[i] = neu_p / summe
    for m in list(o.modifiers):
        o.modifiers.remove(m)
    o.parent = None
    o.matrix_world = Matrix.Identity(4)
    for i, v in enumerate(o.data.vertices):
        v.co = ws[i]
    o.data.update()

# zehen: Schuhspitze bis vor die MetaHuman-Zehen strecken (28.10.: Fuß des Pakets kürzer, Zehen stachen vorn heraus); vorn = -y
if "zehen" in opt:
    kw_ = welt(koerper)
    for s_ in "lr":
        bl = kopf_pos(mh_arm, "ball_" + s_); seite = 1 if bl.x > 0 else -1
        fuss = [p for p in kw_ if p.z < 0.12 and p.x * seite > 0.02]
        spitze = min(p.y for p in fuss) - 0.008
        for o in stuecke:
            vs = [v for v in o.data.vertices if v.co.x * seite > 0.02 and v.co.y < bl.y and v.co.z < 0.15]
            if not vs:
                continue
            alt = min(v.co.y for v in vs)
            if alt > spitze:
                f = (spitze - bl.y) / min(alt - bl.y, -1e-4)
                for v in vs:
                    v.co.y = bl.y + (v.co.y - bl.y) * f
                o.data.update()
                print("UMB Zehen", s_, o.name, "Spitze", round(alt, 3), "->", round(spitze, 3))
# 2. aus der Haut drücken (ueber=<fbx,...>: zusätzlich über diese schon umgebundenen Stücke legen, z. B. Hemd über Hose)
ziele = [gesicht, koerper] if KOPF or HALS else [koerper]   # 28.10.: Kopfteile auch aus dem Körper-Hals (Nackenlappen steckte darin)
for d in (opt["ueber"].split(",") if "ueber" in opt else []):
    ziele += [o for o in lade(d) if o.type == "MESH"]
# Kopfteile: Ohren sind dünne Lappen, find_nearest landet auf der Rückseite und schiebt nicht -> je Ohr eine konvexe Hülle als Ziel
if KOPF and gesicht:
    import bmesh
    gw = welt(gesicht)
    for s in ("L", "R"):
        ids = {g.index for g in gesicht.vertex_groups if g.name.startswith(f"FACIAL_{s}_Ear")}
        pts = [gw[v.index] for v in gesicht.data.vertices if any(g.group in ids and g.weight > 0.05 for g in v.groups)]   # 28.10.: mit Ohrläppchen
        if len(pts) < 4:
            continue
        bm = bmesh.new()
        for p in pts:
            bm.verts.new(p)
        h = bmesh.ops.convex_hull(bm, input=bm.verts)
        bmesh.ops.delete(bm, geom=list({v for v in h["geom_interior"] + h["geom_unused"] if isinstance(v, bmesh.types.BMVert)}), context="VERTS")
        mitte = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
        bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if (f.calc_center_median() - mitte).dot(f.normal) < 0])   # Normalen nach außen
        aussen = Vector((mitte.x, 0, 0)).normalized()   # nur die vom Schädel abgewandte Seite behalten, sonst drückt die Innenseite die Haube in den Kopf
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(aussen) < 0.2], context="FACES_ONLY")
        me = bpy.data.meshes.new(f"Ohr_{s}"); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(f"Ohr_{s}", me); bpy.context.collection.objects.link(ob)
        ziele.append(ob); print("UMB Ohrhülle", s, len(pts), "Punkte")
geschoben = 0
import numpy as np


def nachbarn(o):
    e = np.zeros(len(o.data.edges) * 2, dtype=np.int64); o.data.edges.foreach_get("vertices", e)
    return e.reshape(-1, 2)


def glaetten(d, kanten, n, runden):
    # Verschiebungen über die Nachbarn mitteln (weiches Aufweiten statt Einzelpunkte, die den Stoff aufreißen)
    for _ in range(runden):
        summe = np.zeros_like(d); anz = np.zeros(n)
        np.add.at(summe, kanten[:, 0], d[kanten[:, 1]]); np.add.at(summe, kanten[:, 1], d[kanten[:, 0]])
        np.add.at(anz, kanten[:, 0], 1); np.add.at(anz, kanten[:, 1], 1)
        d = 0.5 * d + 0.5 * summe / np.maximum(anz, 1)[:, None]
    return d


def abtasten(g, lo, h, co):
    # Gitter g (nx, ny, nz, k) trilinear an den Punkten co
    u = (co - lo) / h
    i = np.clip(np.floor(u).astype(int), 0, np.array(g.shape[:3]) - 2)
    f = u - i
    aus = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                aus = aus + g[i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz] * w[:, None]
    return aus


def verwischen(g, runden):
    # Binomialfilter 1-2-1 je Achse (Streuung² = Runden/2 Zellen²)
    for _ in range(runden):
        for ax in range(3):
            g = (np.roll(g, 1, ax) + 2 * g + np.roll(g, -1, ax)) * 0.25
    return g


def feld_gitter(co, werte, h, runden):
    # Mittelwert der Werte je Zelle, normiert verwischt (Zellen ohne Wert verdünnen nicht); zweites Ergebnis: Anteil belegter Nachbarschaft (0..1)
    lo = co.min(0) - 3 * h - h * runden ** 0.5 * 2
    form = tuple(((co.max(0) + 3 * h + h * runden ** 0.5 * 2 - lo) / h).astype(int) + 2)
    z = np.round((co - lo) / h).astype(int)
    summe = np.zeros(form + (werte.shape[1],), dtype=np.float32); anz = np.zeros(form, dtype=np.float32)
    np.add.at(summe, (z[:, 0], z[:, 1], z[:, 2]), werte); np.add.at(anz, (z[:, 0], z[:, 1], z[:, 2]), 1.0)
    mittel = summe / np.maximum(anz, 1.0)[..., None]
    belegt = verwischen((anz > 0).astype(np.float32), runden)
    g = verwischen(mittel, runden) / np.maximum(belegt, 1e-4)[..., None]
    return g, belegt, lo


def stueck_punkte():
    return np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in stuecke])


def stuecke_verschieben(g):
    i = 0
    for o in stuecke:
        n = len(o.data.vertices); c = np.zeros(n * 3); o.data.vertices.foreach_get("co", c)
        o.data.vertices.foreach_set("co", (c.reshape(-1, 3) + g[i:i + n]).ravel()); o.data.update(); i += n


def feld_schieben(ziel_luft, runden=14):
    # Bedarf je Punkt (Punkte unter der Fläche bzw. näher als Luft) -> stetiges Verschiebungsfeld 1 cm Raster, Streuung gut 2 cm -> alle Punkte danach bewegen.
    # Kein harter Rest: kleine Reste bleiben (die Körpermaske blendet die Haut dort aus), dafür keine Risse.
    for runde in range(runden):
        co = stueck_punkte(); d = np.zeros_like(co)
        for bvh, luft, bis in ziel_luft:
            for i, p in enumerate(co):
                if p[2] > bis:
                    continue
                ort, nrm, idx, dist = bvh.find_nearest(Vector(p))
                if ort is None or dist > 0.06:
                    continue
                sd = (Vector(p) - ort).dot(nrm)
                if -0.05 < sd < luft and luft - sd > (d[i] ** 2).sum() ** 0.5:
                    d[i] = tuple(nrm * (luft - sd))
        laenge = np.linalg.norm(d, axis=1); bedarf = laenge > 0.0003
        print("UMB Feld Runde", runde, "Bedarf", int(bedarf.sum()), "größter mm", round(float(laenge.max()) * 1000, 1))
        if not bedarf.any():
            break
        g, belegt, lo = feld_gitter(co[bedarf], d[bedarf].astype(np.float32), 0.01, 10)
        g *= np.clip(belegt / 0.08, 0, 1)[..., None]   # sanft auslaufen, wo kein Punkt Bedarf hat
        stuecke_verschieben(abtasten(g, lo, 0.01, co))


def gewichte_feld(o):
    # Gewichte je Punkt -> stetiges Feld (1,5 cm Raster, Streuung gut 2 cm): alle Lagen und Inseln an einer Stelle folgen denselben Knochen, Kragen und Achsel klaffen nicht auf
    namen = [g.name for g in o.vertex_groups]; n = len(o.data.vertices)
    co = np.array([v.co[:] for v in o.data.vertices]); w = np.zeros((n, len(namen)), dtype=np.float32)
    for v in o.data.vertices:
        for ge in v.groups:
            w[v.index, ge.group] = ge.weight
    if "aermel_eng" in opt:   # Ärmelende folgt dem Unterarm, nicht der Hand (sonst zieht das Handgelenk es zum Schlauch)
        for s_ in "lr":
            if f"lowerarm_twist_02_{s_}" in namen:
                ziel_ = namen.index(f"lowerarm_twist_02_{s_}")
                for j, x in enumerate(namen):
                    if x.endswith("_" + s_) and x.split("_")[0] in ("hand", "thumb", "index", "middle", "ring", "pinky", "wrist"):
                        w[:, ziel_] += w[:, j]; w[:, j] = 0
    g, belegt, lo = feld_gitter(co, w, 0.015, 8)
    w = abtasten(g, lo, 0.015, co)
    for gr in list(o.vertex_groups):
        o.vertex_groups.remove(gr)
    gr = [o.vertex_groups.new(name=x) for x in namen]
    for i in range(n):
        top = np.argsort(w[i])[-8:]; s = float(w[i, top].sum()) or 1.0
        for t in top:
            if w[i, t] > 0.002:
                gr[t].add([i], float(w[i, t]) / s, "REPLACE")
    print("UMB Gewichtsfeld", o.name, len(namen), "Knochen")


# (28.10.: vor dem Herausdrücken, damit der Lappen danach auch aus dem Körper-Hals geschoben wird)
# Kopfteile: Nackenlappen hinten unten an den Hals legen (S7even 28.10.: „hinten am Nacken steht die Mütze total ab“), Ziel 8 mm über der Haut,
# fließend ab Kopfgelenk + 6 cm abwärts
if KOPF:
    hz = kopf_pos(mh_arm, "head").z
    hw_, hp_ = welt(gesicht), [list(p.vertices) for p in gesicht.data.polygons]   # Gesicht trägt Hals und Nacken bis zum Kragen
    hals = BVHTree.FromPolygons(hw_, hp_)
    for o in stuecke:
        kanten, n = nachbarn(o), len(o.data.vertices)
        d = np.zeros((n, 3)); zahl = 0
        for v in o.data.vertices:
            f = min(1.0, max(0.0, (hz + 0.08 - v.co.z) / 0.06))   # ab 8 cm über dem Kopfgelenk einblenden, unten voll
            if f <= 0 or v.co.y < 0.0:   # nur hinten (+y)
                continue
            ort, nrm, idx, dist = hals.find_nearest(v.co)
            if ort is not None and 0.010 < dist < 0.08:   # abstehende Teile (28.10.: auch weit abstehende Ränder), Ziel nur Kopf/Hals-Netz
                d[v.index] = tuple((ort + (v.co - ort).normalized() * 0.008 - v.co) * f); zahl += 1
        g = glaetten(d, kanten, n, 6)
        co = np.zeros(n * 3); o.data.vertices.foreach_get("co", co)
        o.data.vertices.foreach_set("co", (co.reshape(-1, 3) + g).ravel()); o.data.update()
        print("UMB Nackenlappen angelegt", zahl, "Punkte, Kopfgelenk z", round(hz, 3))
# aermel_spiegeln (02.11.): Hemd 650 hat im linken Ärmel am Ellbogen eine tiefe, überlappende Falte (dunkles Band im Spiel, im Bogenzug ein Spalt; Glätten oder Anlegen
# reißt sie auf) -> linke Ärmel-Insel durch den gespiegelten rechten Ärmel ersetzen. Der Stoff ist gleichmäßig, die Spiegelung sieht man nicht.
if "aermel_spiegeln" in opt:
    import bmesh
    hm = max(stuecke, key=lambda x: len(x.data.vertices))
    bm = bmesh.new(); bm.from_mesh(hm.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    insel_ = {}
    for v in bm.verts:
        if v.index in insel_:
            continue
        st_ = [v]; insel_[v.index] = v.index
        while st_:
            x_ = st_.pop()
            for e_ in x_.link_edges:
                y_ = e_.other_vert(x_)
                if y_.index not in insel_:
                    insel_[y_.index] = v.index; st_.append(y_)
    def insel_bei(knochen):
        p_ = kopf_pos(mh_arm, knochen); z_ = {}
        for v in bm.verts:
            if (v.co - p_).length < 0.14:
                z_[insel_[v.index]] = z_.get(insel_[v.index], 0) + 1
        return max(z_, key=z_.get)
    il, ir = insel_bei("lowerarm_l"), insel_bei("lowerarm_r")
    assert il != ir, "Ärmel hängen zusammen"
    lf = [f for f in bm.faces if insel_[f.verts[0].index] == il]
    lb = BVHTree.FromPolygons([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in lf])
    xarm = abs(kopf_pos(mh_arm, "lowerarm_l").x) - 0.05
    def spiegel_passt(v):
        q_ = Vector((-v.co.x, v.co.y, v.co.z))
        return q_.x > xarm or lb.find_nearest(q_, 0.06)[0] is not None
    ok_ = {v.index: spiegel_passt(v) for v in bm.verts if insel_[v.index] == ir and v.co.x < 0}
    wahl = [f for f in bm.faces if insel_[f.verts[0].index] == ir and all(ok_.get(v.index, False) for v in f.verts)]
    uvl = bm.loops.layers.uv.active
    neu_v = {}
    for f in wahl:
        for v in f.verts:
            if v.index not in neu_v:
                neu_v[v.index] = (-v.co.x, v.co.y, v.co.z)
    roh_f = [([l.vert.index for l in reversed(f.loops)], [l[uvl].uv.copy() for l in reversed(f.loops)], f.material_index) for f in wahl]
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if insel_[v.index] == il], context="VERTS")
    gemacht = {i: bm.verts.new(c) for i, c in neu_v.items()}
    for idx, uvs_, mi_ in roh_f:
        nf = bm.faces.new([gemacht[i] for i in idx]); nf.material_index = mi_; nf.smooth = True
        for l, u in zip(nf.loops, uvs_):
            l[uvl].uv = u
    print("UMB Ärmel gespiegelt:", len(wahl), "Flächen, links weg", len(lf))
    bm.to_mesh(hm.data); bm.free(); hm.data.update()
# aermel_eng=<k> (02.11., S7even: Ärmel bläht sich im Bogenzug): Ärmelstoff um den Faktor k näher an die Haut (0,5 = halber Abstand), als stetiges Feld.
# Weit vom Knochen liegender Stoff schwingt beim Beugen weit aus; dazu hängt das Ärmelende in gewichte_feld nicht mehr an der Hand.
if "aermel_eng" in opt:
    kb_ = BVHTree.FromPolygons(welt(koerper), [list(p.vertices) for p in koerper.data.polygons])
    co_ = stueck_punkte(); d_ = np.zeros_like(co_); k_e = float(opt["aermel_eng"])
    for i, p in enumerate(co_):
        f = min(1.0, max(0.0, (abs(p[0]) - 0.26) / 0.06))
        if f > 0:
            ort = kb_.find_nearest(Vector(p))[0]
            if ort is not None:
                d_[i] = (np.array(ort[:]) - p) * (1 - k_e) * f
    m_ = np.linalg.norm(d_, axis=1) > 0
    g_, b_, lo_ = feld_gitter(co_[m_], d_[m_].astype(np.float32), 0.01, 10)
    g_ *= np.clip(b_ / 0.08, 0, 1)[..., None]
    stuecke_verschieben(abtasten(g_, lo_, 0.01, co_))
    print("UMB Ärmel enger:", int(m_.sum()), "Punkte, größter Weg mm", round(float(np.linalg.norm(d_, axis=1).max()) * 1000, 1))
if FELD:
    zl = []
    for ziel in ziele:
        fremd = ziel not in (gesicht, koerper)
        luft_ = ABSTAND * 1.5 if fremd else (float(opt["hals"]) if ziel is gesicht and opt.get("hals", "1") != "1" else ABSTAND)
        zl.append((BVHTree.FromPolygons(welt(ziel), [list(p.vertices) for p in ziel.data.polygons]), luft_,
                   float(opt["ueber_bis"]) if fremd and "ueber_bis" in opt else 99.0))
    feld_schieben(zl)
for ziel in ([] if FELD else ziele):
    zw = welt(ziel)
    bvh = BVHTree.FromPolygons(zw, [list(p.vertices) for p in ziel.data.polygons])
    luft = ABSTAND if ziel in (gesicht, koerper) else ABSTAND * 1.5
    if HALS and ziel is gesicht:   # 28.10.: Kragen weiter vom Gesicht weg (S7even)
        luft = float(opt.get("hals", "1")) if opt.get("hals", "1") != "1" else 0.014
    if ziel.name.startswith("Ohr_"):   # 28.10.: Ohr clippte im Spiel noch etwas durch -> mehr Luft über der Ohrhülle
        luft = 0.014
    # ueber_bis=<z>: über andere Stücke nur unterhalb z schieben (28.10.: Hemd über die Bruche nur unter dem Seil, der hohe Bund riss es sonst darüber auf)
    bis = float(opt["ueber_bis"]) if "ueber_bis" in opt and ziel not in (gesicht, koerper) else 99.0
    for o in stuecke:
        kanten, n = nachbarn(o), len(o.data.vertices)
        for runde in range(6):   # weich: Bedarf je Punkt, geglättet, mit Verstärkung, damit auch die Spitzen herauskommen
            d = np.zeros((n, 3)); bedarf = 0
            for v in o.data.vertices:
                ort, nrm, idx, dist = bvh.find_nearest(v.co)
                if ort is None or dist > 0.06 or v.co.z > bis:
                    continue
                sd = (v.co - ort).dot(nrm)
                if -0.05 < sd < luft:
                    d[v.index] = tuple(nrm * (luft - sd)); bedarf += 1
            if not bedarf:
                break
            g = glaetten(d, kanten, n, 8)
            laenge = np.linalg.norm(d, axis=1); gl = np.linalg.norm(g, axis=1)
            g *= (np.maximum(laenge, gl) / np.maximum(gl, 1e-9))[:, None]   # nie weniger schieben als nötig
            co = np.zeros(n * 3); o.data.vertices.foreach_get("co", co)
            o.data.vertices.foreach_set("co", (co.reshape(-1, 3) + g).ravel())
            o.data.update()
            print("UMB Runde", runde, ziel.name, "unter der Fläche:", bedarf)
            geschoben += bedarf
        for v in o.data.vertices:   # Rest hart
            ort, nrm, idx, dist = bvh.find_nearest(v.co)
            if ort is not None and dist < 0.06 and v.co.z <= bis and (v.co - ort).dot(nrm) < luft:
                v.co = ort + nrm * luft
        o.data.update()
# unter=<fbx,...>: dieses Stück unter jene legen (Hose unter das Hemd): wo das obere Stück nah ist, Punkt höchstens bis 6 mm unter
# dessen Höhe über der Haut, notfalls bis 1 cm in die Haut (dort blendet die Körpermaske die Haut aus)
UNTER_SEITE = float(opt.get("unter_seite", 0.012))   # 28.10.: Leinenhemd unter den Lederschurz brauchte 3 cm / 8 mm
UNTER_LUFT = float(opt.get("unter_luft", 0.005))
if "unter" in opt:
    kb = BVHTree.FromPolygons(welt(koerper), [list(p.vertices) for p in koerper.data.polygons])
    for d in opt["unter"].split(","):
        for oben in [o for o in lade(d) if o.type == "MESH"]:
            ob = BVHTree.FromPolygons(welt(oben), [list(p.vertices) for p in oben.data.polygons])
            for o in stuecke:
                kanten, n = nachbarn(o), len(o.data.vertices)
                d3 = np.zeros((n, 3)); zahl = 0
                for v in o.data.vertices:
                    q, qn, qi, qd = ob.find_nearest(v.co)
                    if q is None or qd > 0.04:
                        continue
                    ort, nrm, idx, dist = kb.find_nearest(v.co)
                    if ort is None or dist > 0.08:
                        continue
                    sd_v, sd_q = (v.co - ort).dot(nrm), (q - ort).dot(nrm)
                    if ((q - ort) - nrm * sd_q).length > UNTER_SEITE:   # Hemd liegt nicht über diesem Punkt (z. B. am Saum) -> lassen
                        continue
                    soll = max(0.002, sd_q - UNTER_LUFT)
                    if sd_v > soll:
                        d3[v.index] = tuple(nrm * (soll - sd_v)); zahl += 1
                g = glaetten(d3, kanten, n, 3)
                laenge = np.linalg.norm(d3, axis=1); gl = np.linalg.norm(g, axis=1)
                g *= (np.maximum(laenge, gl) / np.maximum(gl, 1e-9))[:, None]
                co = np.zeros(n * 3); o.data.vertices.foreach_get("co", co)
                o.data.vertices.foreach_set("co", (co.reshape(-1, 3) + g).ravel()); o.data.update()
                print("UMB unter", oben.name, "gezogen:", zahl)
print("UMB aus der Haut geschoben:", geschoben, "Punkte, Abstand", ABSTAND)

# seil=<z>: Leinenseil statt Gürtel (S7even 28.10.: „man sieht den Gürtel nicht richtig … gerne durch ein Leinenseil ersetzen“).
# Gedrehte Doppelschnur außen um die Stücke in Höhe z, Knoten vorn links, zwei hängende Enden; UV in einen Fleck der Hose aus demselben
# Atlas (dunkler Stoff, hebt sich vom hellen Hemd ab), daher kein eigenes Material.
if "seil" in opt:
    import bmesh
    z0, R, r = float(opt["seil"]), 0.0055, 0.0075   # Höhe, Abstand der Stränge zur Mitte, Strangradius (28.10.: zweimal dicker, S7even)
    hose = next(o for o in meshes if "pants" in o.name.lower())
    uvs = [l.uv for l in hose.data.uv_layers.active.data]
    us, vs = sorted(u.x for u in uvs), sorted(u.y for u in uvs)
    ua, ub = us[len(us) // 2] - 0.01, us[len(us) // 2] + 0.01   # kleiner Fleck mitten im Hosenstoff
    va, vb = vs[len(vs) // 2] - 0.01, vs[len(vs) // 2] + 0.01
    # S7even 28.10.: Seil in die Falte, die der Gürtel ins Hemd drückt -> mitgegebener Gürtel („bend“) führt Höhe und Innenkante, wird nicht exportiert
    fuehrung = next((o for o in stuecke if o.name.lower().split(".")[0] == "bend"), None)
    if fuehrung:
        stuecke.remove(fuehrung)
    sw, sp = [], []
    for o in stuecke:
        off = len(sw); sw += welt(o); sp += [[i + off for i in p.vertices] for p in o.data.polygons]
    hb = BVHTree.FromPolygons(sw, sp)
    if fuehrung:
        g = np.array([tuple(p) for p in welt(fuehrung)])
        c = Vector((g[:, 0].mean(), g[:, 1].mean(), g[:, 2].mean()))
        ga = np.arctan2(g[:, 1] - c.y, g[:, 0] - c.x); gr = np.hypot(g[:, 0] - c.x, g[:, 1] - c.y)
    else:
        nahe = [p for p in sw if abs(p.z - z0) < 0.02 and abs(p.x) < 0.22]   # nur Rumpf (Ärmel hängen in Ruhelage auf Gürtelhöhe)
        c = Vector((sum(p.x for p in nahe) / len(nahe), sum(p.y for p in nahe) / len(nahe), z0))
    pfad = []
    for k in range(120):
        t = 2 * math.pi * k / 120
        d = Vector((math.cos(t), math.sin(t), 0))
        if fuehrung:
            im = np.abs((ga - t + math.pi) % (2 * math.pi) - math.pi) < math.radians(4)
            if im.any():   # Innenkante des Gürtels = Stoff in der Falte; Seil liegt darauf, leicht eingesunken
                innen = float(np.percentile(gr[im], 15)); kante = im & (gr < innen + 0.004)   # Schnalle und Zunge liegen außen -> nur Innenkante für die Höhe
                pfad.append(Vector((c.x, c.y, float(np.median(g[kante, 2])))) + d * (innen + R + r + 0.003 + 0.005 * math.cos(t) ** 2 - 0.005 * max(0.0, math.sin(t)) ** 2))
                # Luft über der Falte: vorn 3 mm, Seiten (x) 8 mm (Stoff wölbt sich dort in Bewegung), hinten (+y) -2 mm (S7even: hinten zu groß; enger gefiel nicht)
                continue
        hit = hb.ray_cast(c + d * 0.24, -d, 0.24)[0]   # Start innerhalb der Arme
        pfad.append(hit + d * (R + r + 0.002) if hit else c + d * 0.15)
    if fuehrung:
        bpy.data.objects.remove(fuehrung, do_unlink=True)
        # Höhe rund um glatt ziehen (Fourier bis 2. Ordnung): Schnalle und Zunge machen sonst Dellen
        ts = np.array([2 * math.pi * k / len(pfad) for k in range(len(pfad))])
        A = np.stack([np.ones_like(ts), np.cos(ts), np.sin(ts), np.cos(2 * ts), np.sin(2 * ts)], 1)
        kz = np.linalg.lstsq(A, np.array([p.z for p in pfad]), rcond=None)[0]
        pfad = [Vector((p.x, p.y, float(A[k] @ kz))) for k, p in enumerate(pfad)]
    for _ in range(4):
        pfad = [(pfad[i - 1] + pfad[i] * 2 + pfad[(i + 1) % len(pfad)]) / 4 for i in range(len(pfad))]
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()

    def rohr(punkte, radius, geschlossen, bezug=Vector((0, 0, 1))):
        n, ringe = len(punkte), []
        for i, p in enumerate(punkte):
            vor, nach = punkte[i - 1] if (geschlossen or i) else p, punkte[(i + 1) % n] if (geschlossen or i < n - 1) else p
            tan = (nach - vor).normalized(); quer = tan.cross(bezug)   # hängende Enden: Bezug = nach außen, sonst kippt der Ring
            if quer.length < 1e-4:
                quer = tan.cross(Vector((1, 0, 0)))
            quer.normalize(); hoch = quer.cross(tan)
            rad = radius(i / max(n - 1, 1)) if callable(radius) else radius
            ringe.append([bm.verts.new(p + (quer * math.cos(a) + hoch * math.sin(a)) * rad) for a in (2 * math.pi * j / 8 for j in range(8))])
        for i in range(n if geschlossen else n - 1):
            a, b = ringe[i], ringe[(i + 1) % n]
            for j in range(8):
                f = bm.faces.new((a[j], a[(j + 1) % 8], b[(j + 1) % 8], b[j]))
                for l, (du, dv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                    l[uvl].uv = (ua + (ub - ua) * ((j + du) / 8), va + (vb - va) * (((i + dv) % 6) / 6))

    # zwei Stränge, 1,5 Drehungen je 10 cm
    dichte = 8
    fein = [pfad[i] + (pfad[(i + 1) % len(pfad)] - pfad[i]) * (s / dichte) for i in range(len(pfad)) for s in range(dichte)]
    laenge = sum((fein[i] - fein[i - 1]).length for i in range(len(fein)))
    for s in (0, math.pi):
        strang = []
        for i, p in enumerate(fein):
            phi = s + 2 * math.pi * 15 * laenge * i / len(fein)
            aus = Vector((p.x - c.x, p.y - c.y, 0)).normalized()
            strang.append(p + (aus * math.cos(phi) + Vector((0, 0, 1)) * math.sin(phi)) * R)
        rohr(strang, r, True)
    # Knoten vorn links (Figur schaut nach -y, links = +x) und zwei hängende Enden über dem Hemd
    tk = math.radians(-65)
    kn = min(pfad, key=lambda p: (Vector((p.x - c.x, p.y - c.y, 0)).normalized() - Vector((math.cos(tk), math.sin(tk), 0))).length)
    aus = Vector((kn.x - c.x, kn.y - c.y, 0)).normalized()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.013, matrix=Matrix.Translation(kn + aus * 0.006))
    for lang, quer in ((0.17, -0.012), (0.13, 0.012)):
        # von außen auf den Stoff legen (Strahl von vorn, erster Treffer = Außenseite; find_nearest erwischte die Innenseite des Schlitzes)
        def aussen(q):
            hit = hb.ray_cast(q + aus * 0.15, -aus, 0.3)[0]
            return hit + aus * (r * 1.3 + 0.003) if hit else q
        ende = [aussen(kn + Vector((0, 0, -lang * k / 13)) + aus.cross(Vector((0, 0, 1))) * quer * k / 13) for k in range(14)]
        for _ in range(4):   # glätten, aber nie unter die Außenseite
            ende = [ende[0]] + [aussen((ende[i - 1] + ende[i] * 2 + ende[min(i + 1, len(ende) - 1)]) / 4) for i in range(1, len(ende))]
        rohr(ende, lambda t: r * 1.3 * (1 - 0.35 * t), False, aus)
    me = bpy.data.meshes.new("Seil"); bm.to_mesh(me); bm.free()
    seil = bpy.data.objects.new("Seil", me); bpy.context.collection.objects.link(seil)
    seil.data.materials.append(stuecke[0].data.materials[0] if stuecke[0].data.materials else None)
    stuecke.append(seil)
    print("UMB Seil", len(me.vertices), "Punkte, Länge", round(laenge, 3), "m, Knoten", [round(x, 3) for x in kn])

# 3. Gewichte von der Haut (Kopfteile: alles an head)
kw = welt(koerper)
kd = KDTree(len(kw))
for i, p in enumerate(kw):
    kd.insert(p, i)
kd.balance()
vg = {g.index: g.name for g in koerper.vertex_groups}
if KOPF or HALS:
    gwelt = welt(gesicht); gk = KDTree(len(gwelt))
    for i, p in enumerate(gwelt):
        gk.insert(p, i)
    gk.balance(); gn = {g.index: g.name for g in gesicht.vertex_groups}; mh_knochen = {b.name for b in mh_arm.data.bones}
for o in stuecke:
    for g in list(o.vertex_groups):
        o.vertex_groups.remove(g)
    gruppen = {}
    def gruppe(n):
        if n not in gruppen:
            gruppen[n] = o.vertex_groups.new(name=n)
        return gruppen[n]
    if o.name == "Seil":   # 28.10.: Seil bekommt die Gewichte des Hemdstoffs darunter, sonst sinkt es an den Seiten in Bewegung ein
        hemd = stuecke[0]; hw = welt(hemd); hk = KDTree(len(hw))
        for i, p in enumerate(hw):
            hk.insert(p, i)
        hk.balance(); hg = {g.index: g.name for g in hemd.vertex_groups}
        for v in o.data.vertices:
            gw = {}
            for co, idx, dist in hk.find_n(v.co, 4):
                for ge in hemd.data.vertices[idx].groups:
                    gw[hg[ge.group]] = gw.get(hg[ge.group], 0.0) + ge.weight / max(dist, 0.002)
            s = sum(gw.values()) or 1.0
            for n, w in sorted(gw.items(), key=lambda x: -x[1])[:8]:
                gruppe(n).add([v.index], w / s, "REPLACE")
        mod = o.modifiers.new("Armature", "ARMATURE"); mod.object = mh_arm
        o.parent = mh_arm; o.matrix_parent_inverse = mh_arm.matrix_world.inverted()
        continue
    for v in o.data.vertices:
        if KOPF or (HALS and gk.find(v.co)[2] < kd.find(v.co)[2]):
            # 28.10.: Gewichte von der Haut des Gesichtsnetzes darunter (Nacken kippte sonst durch den Lappen); FACIAL_* fehlen im
            # Körper-Skelett und hängen am Kopf -> zu head
            gw = {}
            for co, idx, dist in gk.find_n(v.co, 6):
                for ge in gesicht.data.vertices[idx].groups:
                    n_ = gn[ge.group]; n_ = n_ if n_ in mh_knochen else "head"
                    gw[n_] = gw.get(n_, 0.0) + ge.weight / max(dist, 0.002)
            s_ = sum(gw.values()) or 1.0
            for n_, w in sorted(gw.items(), key=lambda x: -x[1])[:8]:
                gruppe(n_).add([v.index], w / s_, "REPLACE")
            continue
        nahe = kd.find_n(v.co, 6)
        gw = {}
        for co, idx, dist in nahe:
            f = 1.0 / max(dist, 0.002)
            for ge in koerper.data.vertices[idx].groups:
                gw[vg[ge.group]] = gw.get(vg[ge.group], 0.0) + ge.weight * f
        s = sum(gw.values()) or 1.0
        for n, w in sorted(gw.items(), key=lambda x: -x[1])[:8]:
            gruppe(n).add([v.index], w / s, "REPLACE")
    if FELD:
        gewichte_feld(o)
    mod = o.modifiers.new("Armature", "ARMATURE"); mod.object = mh_arm
    o.parent = mh_arm; o.matrix_parent_inverse = mh_arm.matrix_world.inverted()

# 4. aufräumen und schreiben
# Das MetaHuman-Skelett hängt unter einem Leer-Objekt (Skalierung): Vorfahren behalten, sonst springt es um Faktor 100
behalten = set(stuecke) | {mh_arm}
p = mh_arm.parent
while p:
    behalten.add(p); p = p.parent
for o in list(bpy.data.objects):
    if o not in behalten:
        bpy.data.objects.remove(o, do_unlink=True)
mh_arm.name = mh_arm.data.name = "root"
for i, o in enumerate(stuecke):
    o.name = o.data.name = NAME if i == 0 else f"{NAME}_{i}"
for o in bpy.data.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = mh_arm
bpy.ops.export_scene.fbx(filepath=AUS, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False,
                         apply_unit_scale=True, mesh_smooth_type="FACE", use_armature_deform_only=False)
for o in stuecke:
    ws = welt(o)
    print("UMB", o.name, len(ws), "lo", [round(min(w[i] for w in ws), 3) for i in range(3)], "hi", [round(max(w[i] for w in ws), 3) for i in range(3)])
print("UMB geschrieben", AUS)
