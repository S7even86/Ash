# AshLager: Sichtungskarten für Rohstoffe (S7even 16.10.): /Game/Sichtung/L_Sichtung_7_Holz und L_Sichtung_8_Stein.
# Je Pack eine Reihe (blaues Schild mit Pack-Namen), die Modelle in Originalgröße nebeneinander, jedes mit Nummer; Leistungs-Werte je Modell
# (Nanite an/aus, LOD-Stufen, Dreiecke LOD0, Höhe) in J:/Lager/AshLager_Environment/Saved/ressourcen_<gruppe>.json für die Sichtungsliste.
# Pack-Liste: Tools/ressourcen_sichtung_packs.json  {"holz": [{"pack": "Anzeige", "ordner": ["/Game/..."], "muster": "regex", "max": 60}], "stein": [...]}
# Aufruf (Lager geschlossen):  UnrealEditor-Cmd.exe <AshLager.uproject> -run=pythonscript
#   -script="G:/Game/Tools/lager_ressourcen_karte.py holz" -unattended -nullrhi
import json
import re
import sys
import unreal

ARGS = [a for a in sys.argv[1:] if not a.endswith(".py")]
GRUPPE = ARGS[0] if ARGS else "holz"
MAP = {"holz": "/Game/Sichtung/L_Sichtung_7_Holz", "stein": "/Game/Sichtung/L_Sichtung_8_Stein", "pflanzen": "/Game/Sichtung/L_Sichtung_9_Pflanzen",
       "bogen": "/Game/Sichtung/L_Sichtung_10_Bogen",   # 19.10.: Bögen/Pfeile/Halter – Einträge mit fester "assets"-Liste statt Ordner+Muster
       "kleidung": "/Game/Sichtung/L_Sichtung_12_Kleidung",   # 25.10.: Rogue männlich, Cultist, ROG-Hemden/Brust (Fab-Käufe 25.10.)
       "essen": "/Game/Sichtung/L_Sichtung_13_Essen",   # 27.10.: Food Pack 01, Food and Feast, Dungeon-Taverne, Ultimate Farming
       "bauteile": "/Game/Sichtung/L_Sichtung_14_Bauteile",   # 27.10.: House Forge Primitiv/Holz/Stein (Kapitel Bauen)
       "waffen": "/Game/Sichtung/L_Sichtung_15_Waffen",   # 28.10.: Waffen-Modelle aus dem Download-Ordner (Magic, Warzone)
       "stationen": "/Game/Sichtung/L_Sichtung_16_Stationen",   # 28.10.: Crafting-Stationen, je Station eine Reihe (Kapitel 16)
       "dorf": "/Game/Sichtung/L_Sichtung_17_Dorf"}[GRUPPE]   # 28.10.: Häuser, Mauern, Zäune, Tore, Türme, Brunnen, Laternen für Dorf und Stadt (Testkarte V2)
PACKS = json.load(open("G:/Game/Tools/ressourcen_sichtung_packs.json", encoding="utf-8"))[GRUPPE]
# nie als eigenes Modell zeigen: LOD-/Kollisions-/Billboard-Hilfsnetze, Einzelteile von Blättern
WEG = re.compile(r"(?i)(_LOD[1-9]|UCX_|_Collision|Billboard|Impostor|_Proxy|_Leaf_?Card|_Leaves?$|_Cards?$)")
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


def mehr_leistung(m, d):
    # 16.10.: echtes Nanite-Netz (Asset-Tag), Kollision, Material-Plätze, größte Textur. Ohne Grafik (Commandlet) liefern
    # StaticMeshEditorSubsystem/MaterialEditingLibrary nichts -> Kollision direkt aus BodySetup, Texturgröße aus dem Asset-Tag „Dimensions“.
    try:
        nt = int(d.get_tag_value("NaniteTriangles") or 0) or None
    except Exception:
        nt = None
    einfach = konvex = komplex = None
    try:
        bs = m.get_editor_property("body_setup")
        g = bs.get_editor_property("agg_geom")
        konvex = len(g.get_editor_property("convex_elems"))
        einfach = sum(len(g.get_editor_property(k)) for k in ("box_elems", "sphere_elems", "sphyl_elems"))
        komplex = "AS_SIMPLE" in str(bs.get_editor_property("collision_trace_flag"))   # Kollision aus dem Netz selbst
    except Exception:
        pass
    mats = [s.material_interface for s in m.static_materials if s.material_interface]
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    opt = unreal.AssetRegistryDependencyOptions(include_soft_package_references=False, include_hard_package_references=True)
    tex, gesehen, offen = 0, set(), [str(mi.get_outer().get_name()) for mi in mats]
    while offen:   # Material -> Elternmaterial -> Texturen (nur über Paket-Abhängigkeiten, nichts laden)
        pk = offen.pop()
        if pk in gesehen or not pk.startswith("/Game"):
            continue
        gesehen.add(pk)
        for dep in ar.get_dependencies(pk, opt) or []:
            dep = str(dep)
            for ad in ar.get_assets_by_package_name(dep):
                cls = str(ad.asset_class_path.asset_name)
                if cls == "Texture2D":
                    dim = str(ad.get_tag_value("Dimensions") or "")
                    try:
                        tex = max(tex, *[int(v) for v in dim.lower().split("x")[:2]])
                    except Exception:
                        pass
                elif cls in ("Material", "MaterialInstanceConstant", "MaterialFunction"):
                    offen.append(dep)
    return {"nanite_dreiecke": nt, "kollision_einfach": einfach, "kollision_konvex": konvex, "komplex_als_einfach": komplex,
            "materialien": len(mats), "max_textur": tex or None}


if eal.does_asset_exist(MAP):
    eal.delete_asset(MAP)
if eal.does_asset_exist(MAP):   # 16.10.: Löschen im zweiten Lauf scheiterte; 27.10.: im offenen Lager dann Karte laden und leeren statt abbrechen
    if not les.load_level(MAP):
        raise RuntimeError(f"ASH-RES {MAP} lässt sich nicht ersetzen – .umap bei geschlossenem Lager löschen und neu laufen lassen")
    eas.destroy_actors(eas.get_all_level_actors())
elif not les.new_level(MAP):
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
    for o in p.get("ordner", []):
        pfade += [a for a in eal.list_assets(o, True, False) if re.search(p.get("muster", "."), a.split(".")[-1]) and not WEG.search(a.split(".")[-1])
                  and not (p.get("ohne") and re.search(p["ohne"], a.split(".")[-1]))]
    meshes = []   # Paare (Modell, Paket-Text fürs Schild; None = nur Nummer)
    for a in [x["pfad"] for x in p.get("assets", [])] + sorted(set(pfade)):
        d = eal.find_asset_data(a)
        if str(d.asset_class_path.asset_name) in ("StaticMesh", "SkeletalMesh"):   # SkeletalMesh: Megaplants (16.10.)
            m = unreal.load_asset(a)
            if m:
                meshes.append((m, next((x["paket"] for x in p.get("assets", []) if x["pfad"] == a), None)))
        elif str(d.asset_class_path.asset_name) == "Blueprint":   # 28.10.: fertige Häuser, Tore, Türme liegen oft nur als Blueprint vor
            c = eal.load_blueprint_class(a)
            if c and isinstance(unreal.get_default_object(c), unreal.Actor):
                meshes.append((c, next((x["paket"] for x in p.get("assets", []) if x["pfad"] == a), None)))
        else:
            unreal.log_warning(f"ASH-RES {p['pack']}: {a} fehlt oder ist kein Modell")
        if len(meshes) >= p.get("max", 60):
            break
    if not meshes:
        unreal.log_warning(f"ASH-RES {p['pack']}: keine Modelle in {p['ordner']}")
        continue
    x, tiefe = 0.0, 0.0
    for m, paket in meshes:
        if isinstance(m, unreal.Class):   # Blueprint: erst setzen, dann an der Platzmarke ausrichten
            nr += 1
            a = eas.spawn_actor_from_class(m, V(x, y, 0))
            o, e = a.get_actor_bounds(False)
            a.set_actor_location(V(x + (x - (o.x - e.x)), y + (y - o.y), -(o.z - e.z)), False, False)
            name = m.get_name()[:-2] if m.get_name().endswith("_C") else m.get_name()
            sx, sy = 2 * e.x, 2 * e.y
            a.set_actor_label(f"{nr:03d}_{name}"); a.set_folder_path(p["pack"])
            t = eas.spawn_actor_from_class(unreal.TextRenderActor, V(x + sx / 2, y - max(sy / 2, 60) - 80, 5), R(roll=0, pitch=90, yaw=90))
            t.text_render.set_text(f"{nr} {name}\n{paket}" if paket else str(nr))
            t.text_render.set_editor_property("world_size", 22 if paket else 40)
            t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            t.text_render.set_editor_property("text_render_color", BLAU)
            t.set_folder_path(p["pack"])
            index.append({"nr": nr, "pack": p["pack"], "paket": paket, "pfad": m.get_path_name().split(".")[0], "name": name, "blueprint": True,
                          "hoehe_cm": round(2 * e.z), "breite_cm": round(max(sx, sy))})
            x += (max(sx, 420.0) if paket else sx) + ABSTAND
            tiefe = max(tiefe, sy)
            continue
        skel = isinstance(m, unreal.SkeletalMesh)
        if skel:
            o = m.get_bounds()
            b = unreal.Box(min=o.origin - o.box_extent, max=o.origin + o.box_extent)
        else:
            b = m.get_bounding_box()
        sx, sy = b.max.x - b.min.x, b.max.y - b.min.y
        nr += 1
        a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor if skel else unreal.StaticMeshActor, V(x - b.min.x, y - (b.min.y + b.max.y) / 2, -b.min.z))
        if skel:
            a.skeletal_mesh_component.set_skeletal_mesh_asset(m)
        else:
            a.static_mesh_component.set_static_mesh(m)
        a.set_actor_label(f"{nr:03d}_{m.get_name()}")
        a.set_folder_path(p["pack"])
        t = eas.spawn_actor_from_class(unreal.TextRenderActor, V(x + sx / 2, y - max(sy / 2, 60) - 80, 5), R(roll=0, pitch=90, yaw=90))
        t.text_render.set_text(f"{nr} {m.get_name()}\n{paket}" if paket else str(nr))   # Schild mit Name + Paket (Bogen-Karte)
        t.text_render.set_editor_property("world_size", 22 if paket else 40)
        t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        t.text_render.set_editor_property("text_render_color", BLAU)
        t.set_folder_path(p["pack"])
        nanite, lods, tris = (None, None, None) if skel else leistung(m)   # Skelett-Modelle: Leistung nur im Waldtest
        index.append({"nr": nr, "pack": p["pack"], "paket": paket, "pfad": m.get_path_name().split(".")[0], "name": m.get_name(), "nanite": nanite,
                      "lods": lods, "dreiecke": tris, "hoehe_cm": round(b.max.z - b.min.z), "breite_cm": round(max(sx, sy)),
                      **({"skelett": True} if skel else mehr_leistung(m, eal.find_asset_data(m.get_path_name())))})
        x += (max(sx, 420.0) if paket else sx) + ABSTAND   # mit Textschild braucht jeder Platz mindestens 4,2 m
        tiefe = max(tiefe, sy)
    # 27.10. (S7even: Reihennamen liefen ineinander): flach vor der Reihe, Leserichtung entlang der Reihe wie die Nummern
    s = eas.spawn_actor_from_class(unreal.TextRenderActor, V(0, y - max(tiefe / 2, 60) - 260, 5), R(roll=0, pitch=90, yaw=-90))
    s.text_render.set_text(p["pack"])
    s.text_render.set_editor_property("world_size", 90)
    s.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_LEFT)
    s.text_render.set_editor_property("text_render_color", BLAU)
    s.set_folder_path(p["pack"])
    breite = max(breite, x)
    y += max(tiefe, 300.0) + REIHE

floor = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(breite / 2, y / 2, -2))
floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
floor.set_actor_scale3d(V(breite / 100 + 20, y / 100 + 20, 1))
les.save_current_level()
json.dump(index, open(f"J:/Lager/AshLager_Environment/Saved/ressourcen_{GRUPPE}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
unreal.log_warning(f"ASH-RES {MAP}: {nr} Modelle aus {len(PACKS)} Packs")
