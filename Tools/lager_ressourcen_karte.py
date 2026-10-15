# AshLager: Sichtungskarten für Rohstoffe (S7even 16.10.): /Game/Sichtung/L_Sichtung_7_Holz und L_Sichtung_8_Stein.
# Je Pack eine Reihe (blaues Schild mit Pack-Namen), die Modelle in Originalgröße nebeneinander, jedes mit Nummer; Leistungs-Werte je Modell
# (Nanite an/aus, LOD-Stufen, Dreiecke LOD0, Höhe) in G:/AshLager/AshLager/Saved/ressourcen_<gruppe>.json für die Sichtungsliste.
# Pack-Liste: Tools/ressourcen_sichtung_packs.json  {"holz": [{"pack": "Anzeige", "ordner": ["/Game/..."], "muster": "regex", "max": 60}], "stein": [...]}
# Aufruf (Lager geschlossen):  UnrealEditor-Cmd.exe <AshLager.uproject> -run=pythonscript
#   -script="G:/Game/Tools/lager_ressourcen_karte.py holz" -unattended -nullrhi
import json
import re
import sys
import unreal

ARGS = [a for a in sys.argv[1:] if not a.endswith(".py")]
GRUPPE = ARGS[0] if ARGS else "holz"
MAP = {"holz": "/Game/Sichtung/L_Sichtung_7_Holz", "stein": "/Game/Sichtung/L_Sichtung_8_Stein"}[GRUPPE]
PACKS = json.load(open("G:/Game/Tools/ressourcen_sichtung_packs.json", encoding="utf-8"))[GRUPPE]
# nie als eigenes Modell zeigen: LOD-/Kollisions-/Billboard-Hilfsnetze, Einzelteile von Blättern
WEG = re.compile(r"(?i)(_LOD\d|UCX_|_Collision|Billboard|Impostor|_Proxy|_Leaf_?Card|_Leaves?$|_Cards?$)")
ABSTAND, REIHE = 300.0, 800.0   # cm zwischen Modellen in einer Reihe / zusätzlich zwischen den Reihen
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V, R = unreal.Vector, unreal.Rotator
BLAU = unreal.Color(r=20, g=90, b=255, a=255)   # kräftiges Blau (S7even: Schilder blau statt weiß)


def leistung(m):
    try:
        nanite = bool(m.get_editor_property("nanite_settings").get_editor_property("enabled"))
    except Exception:
        nanite = None
    try:
        lods = int(m.get_num_lods())   # EditorStaticMeshLibrary.get_lod_count lieferte -1 (ohne Grafik)
    except Exception:
        lods = None
    try:
        tris = int(m.get_num_triangles(0))
    except Exception:
        tris = None
    return nanite, lods, tris


if eal.does_asset_exist(MAP):
    eal.delete_asset(MAP)
if eal.does_asset_exist(MAP):   # 16.10.: Löschen im zweiten Lauf scheiterte -> NewLevel/Speichern liefen ins Leere; dann Datei vorher entfernen
    raise RuntimeError(f"ASH-RES {MAP} lässt sich nicht ersetzen – .umap bei geschlossenem Lager löschen und neu laufen lassen")
if not les.new_level(MAP):
    raise RuntimeError(f"ASH-RES {MAP}: neue Karte nicht angelegt")
sun = eas.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 2000), R(roll=0, pitch=-40, yaw=-60))
sun.light_component.set_editor_property("atmosphere_sun_light", True)
eas.spawn_actor_from_class(unreal.SkyAtmosphere, V(0, 0, 0))
sky = eas.spawn_actor_from_class(unreal.SkyLight, V(0, 0, 300))
sky.light_component.set_editor_property("real_time_capture", True)
eas.spawn_actor_from_class(unreal.ExponentialHeightFog, V(0, 0, 0))

index, nr, y, breite = [], 0, 0.0, 0.0
for p in PACKS:
    pfade = []
    for o in p["ordner"]:
        pfade += [a for a in eal.list_assets(o, True, False) if re.search(p.get("muster", "."), a.split(".")[-1]) and not WEG.search(a.split(".")[-1])
                  and not (p.get("ohne") and re.search(p["ohne"], a.split(".")[-1]))]
    meshes = []
    for a in sorted(set(pfade)):
        d = eal.find_asset_data(a)
        if str(d.asset_class_path.asset_name) == "StaticMesh":
            meshes.append(unreal.load_asset(a))
        if len(meshes) >= p.get("max", 60):
            break
    if not meshes:
        unreal.log_warning(f"ASH-RES {p['pack']}: keine Modelle in {p['ordner']}")
        continue
    x, tiefe = 0.0, 0.0
    for m in meshes:
        b = m.get_bounding_box()
        sx, sy = b.max.x - b.min.x, b.max.y - b.min.y
        nr += 1
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(x - b.min.x, y - (b.min.y + b.max.y) / 2, -b.min.z))
        a.static_mesh_component.set_static_mesh(m)
        a.set_actor_label(f"{nr:03d}_{m.get_name()}")
        a.set_folder_path(p["pack"])
        t = eas.spawn_actor_from_class(unreal.TextRenderActor, V(x + sx / 2, y - max(sy / 2, 60) - 80, 5), R(roll=0, pitch=90, yaw=90))
        t.text_render.set_text(str(nr))
        t.text_render.set_editor_property("world_size", 40)
        t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        t.text_render.set_editor_property("text_render_color", BLAU)
        t.set_folder_path(p["pack"])
        nanite, lods, tris = leistung(m)
        index.append({"nr": nr, "pack": p["pack"], "pfad": m.get_path_name().split(".")[0], "name": m.get_name(), "nanite": nanite,
                      "lods": lods, "dreiecke": tris, "hoehe_cm": round(b.max.z - b.min.z), "breite_cm": round(max(sx, sy))})
        x += sx + ABSTAND
        tiefe = max(tiefe, sy)
    s = eas.spawn_actor_from_class(unreal.TextRenderActor, V(-400, y, 120), R(roll=0, pitch=0, yaw=180))
    s.text_render.set_text(p["pack"])
    s.text_render.set_editor_property("world_size", 90)
    s.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_RIGHT)
    s.text_render.set_editor_property("text_render_color", BLAU)
    s.set_folder_path(p["pack"])
    breite = max(breite, x)
    y += max(tiefe, 300.0) + REIHE

floor = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(breite / 2, y / 2, -2))
floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
floor.set_actor_scale3d(V(breite / 100 + 20, y / 100 + 20, 1))
les.save_current_level()
json.dump(index, open(f"G:/AshLager/AshLager/Saved/ressourcen_{GRUPPE}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
unreal.log_warning(f"ASH-RES {MAP}: {nr} Modelle aus {len(PACKS)} Packs")
