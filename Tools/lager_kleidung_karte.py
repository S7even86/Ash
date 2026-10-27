# Kleidung 27.10.: Lager-Sichtungskarte 12 neu – ALLE Kleidungs- und Rüstungsteile aus kleidung_erfassung.json (Tools/kleidung_erfassung.py),
# sauber sortiert: je Paket ein Block (großes blaues Schild), darin je Stück eine Reihe (Kopf … Füße, Komplett), in der Reihe nach Material
# (Stoff, Wolle, Leder, Fell, Knochen, Kette, Platte, Gemischt) und Stufe; über jeder Materialgruppe ein Material-Schild, vor jedem Teil ein
# Nummern-Schild (blau). Am Ende ein Block „Vorschläge“: je Kombination (Tools/ash_tables/kleidung_kombis.json) Körper + Teile übereinander.
# Ausgabe: Karte /Game/Sichtung/L_Sichtung_12_Kleidung (ersetzt), Index G:/AshLager/AshLager/Saved/kleidung_karte.json (Nummer, Ort, Kombis).
# Aufruf (Lager geschlossen): UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript
#   -script="G:/Game/Tools/lager_kleidung_karte.py" -unattended -nullrhi
import json

import unreal

MAP = "/Game/Sichtung/L_Sichtung_12_Kleidung"
ERF = "G:/AshLager/AshLager/Saved/kleidung_erfassung.json"
KOMBI = "G:/Game/Tools/ash_tables/kleidung_kombis.json"
INDEX = "G:/AshLager/AshLager/Saved/kleidung_karte.json"
STUECKE = ["Kopf", "Umhang", "Schultern", "Brust", "Robe", "Arme", "Hände", "Gürtel & Zubehör", "Hose", "Beinschutz", "Füße", "Komplett", "Sonstiges"]
MATS = ["Stoff", "Wolle", "Leder", "Fell", "Knochen", "Kette", "Platte", "Gemischt"]
LUECKE, REIHE, BLOCK, KOMBI_ABST = 70.0, 420.0, 900.0, 320.0
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V, R = unreal.Vector, unreal.Rotator
BLAU = unreal.Color(r=20, g=90, b=255, a=255)


def schild(text, ort, groesse, ordner, liegend=True, links=False):
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, ort, R(roll=0, pitch=90, yaw=90) if liegend else R(roll=0, pitch=0, yaw=90))
    t.text_render.set_text(text)
    t.text_render.set_editor_property("world_size", groesse)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_LEFT if links else unreal.HorizTextAligment.EHTA_CENTER)
    t.text_render.set_editor_property("text_render_color", BLAU)
    t.set_folder_path(ordner)
    return t


def setzen(e, ort, ordner, label):
    # ein Teil (Skelett-Modell oder starre Mehrteil-Gruppe) so setzen, dass seine Kiste bei ort.x beginnt, mittig in y, auf dem Boden steht
    lo, hi = V(*e["lo"]), V(*e["hi"])
    basis = V(ort.x - lo.x, ort.y - (lo.y + hi.y) / 2, -lo.z)
    for pfad in (e.get("teile") or [e["pfad"]]):
        m = unreal.load_asset(pfad)
        if not m:
            continue
        skel = isinstance(m, unreal.SkeletalMesh)
        a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor if skel else unreal.StaticMeshActor, basis)
        (a.skeletal_mesh_component.set_skeletal_mesh_asset if skel else a.static_mesh_component.set_static_mesh)(m)
        a.set_actor_label(label)
        a.set_folder_path(ordner)
    return hi.x - lo.x, hi.y - lo.y


# alte Karte weg: ohne Fenster scheitert delete_asset oft (16.10.) -> Datei direkt entfernen, sie ist nur Erzeugnis dieses Skripts
import os
UMAP = "G:/AshLager/AshLager/Content/Sichtung/L_Sichtung_12_Kleidung.umap"
if eal.does_asset_exist(MAP):
    eal.delete_asset(MAP)
for f in (UMAP, UMAP.replace(".umap", "_BuiltData.uasset")):
    if os.path.exists(f):
        os.remove(f)
if not les.new_level(MAP):
    raise RuntimeError(f"ASH-KARTE {MAP}: neue Karte nicht angelegt")
sun = eas.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 2000), R(roll=0, pitch=-40, yaw=-60))
sun.light_component.set_editor_property("atmosphere_sun_light", True)
eas.spawn_actor_from_class(unreal.SkyAtmosphere, V(0, 0, 0))
sky = eas.spawn_actor_from_class(unreal.SkyLight, V(0, 0, 300))
sky.light_component.set_editor_property("real_time_capture", True)
eas.spawn_actor_from_class(unreal.ExponentialHeightFog, V(0, 0, 0))

liste = json.load(open(ERF, encoding="utf-8"))
packs = list(dict.fromkeys(e["pack"] for e in liste))
index, nr, y, breite = [], 0, 0.0, 0.0
for pack in packs:
    teile = [e for e in liste if e["pack"] == pack]
    schild(pack, V(-200, y - 150, 5), 120, pack, links=False)
    y += 200
    for st in STUECKE:
        reihe = sorted([e for e in teile if e["stueck"] == st], key=lambda e: (MATS.index(e["material"]) if e["material"] in MATS else 99, e["stufe"], e["name"]))
        if not reihe:
            continue
        ordner = f"{pack}/{st}"
        schild(st, V(-150, y, 5), 60, ordner)
        x, tiefe, mat_alt = 0.0, 0.0, None
        for e in reihe:
            nr += 1
            if e["material"] != mat_alt:   # Material-Gruppe: Schild und etwas Abstand
                if mat_alt is not None:
                    x += 120
                schild(e["material"], V(x + 40, y - 170, 5), 36, ordner)
                mat_alt = e["material"]
            label = f"{nr:03d}_{e['name']}"
            sx, sy = setzen(e, V(x, y, 0), ordner, label)
            platz = max(sx, 110.0)
            kurz = e["name"].replace("SKM_", "").replace("SK_", "")
            schild(f"{nr}", V(x + platz / 2, y + max(sy / 2, 40) + 45, 3), 34, ordner)
            schild(kurz[:26], V(x + platz / 2, y + max(sy / 2, 40) + 85, 3), 11, ordner)
            index.append({**e, "nr": nr, "x": x + sx / 2, "y": y, "breite": sx, "hoehe": e["hi"][2] - e["lo"][2]})
            x += platz + LUECKE
            tiefe = max(tiefe, sy)
        breite = max(breite, x)
        y += max(tiefe, 120.0) + REIHE
    y += BLOCK

# Vorschläge: je Kombination Körper + Teile am selben Ort (Ruheposen einer Skelett-Familie liegen übereinander)
kd = json.load(open(KOMBI, encoding="utf-8"))
nach_name = {e["name"]: e for e in index}
schild("Vorschläge: Kombinationen", V(-200, y - 150, 5), 120, "Vorschläge")
y += 250
kombis, x = [], 0.0
for k in kd["kombis"]:
    ort = V(x, y, 0)
    koerper = kd["familien"].get(k["familie"]) or ""
    if koerper:
        m = unreal.load_asset(koerper)
        if isinstance(m, unreal.SkeletalMesh):
            a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, ort)
            a.skeletal_mesh_component.set_skeletal_mesh_asset(m)
            a.set_actor_label(f"K_{k['name']}_Koerper")
            a.set_folder_path(f"Vorschläge/{k['name']}")
    nrs = []
    for t in k["teile"]:
        e = nach_name.get(t)
        if not e:
            unreal.log_warning(f"ASH-KARTE Kombi {k['name']}: {t} fehlt")
            continue
        m = unreal.load_asset(e["pfad"])
        a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, ort)
        a.skeletal_mesh_component.set_skeletal_mesh_asset(m)
        a.set_actor_label(f"K_{k['name']}_{e['nr']:03d}")
        a.set_folder_path(f"Vorschläge/{k['name']}")
        nrs.append(e["nr"])
    schild(k["name"], V(x, y + 110, 3), 22, "Vorschläge")
    schild(" ".join(str(n) for n in nrs), V(x, y + 150, 3), 14, "Vorschläge")
    kombis.append({**k, "nrs": nrs, "x": x, "y": y, "koerper": koerper})
    x += KOMBI_ABST
breite = max(breite, x)
y += 600

floor = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(breite / 2, y / 2, -2))
floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
floor.set_actor_scale3d(V(breite / 100 + 20, y / 100 + 20, 1))
floor.static_mesh_component.set_material(0, unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial"))   # ruhiger Boden für die Fotos
les.save_current_level()
json.dump({"teile": index, "kombis": kombis}, open(INDEX, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
unreal.log_warning(f"ASH-KARTE {MAP}: {nr} Teile aus {len(packs)} Paketen, {len(kombis)} Vorschläge, Fläche {breite / 100:.0f} x {y / 100:.0f} m")
