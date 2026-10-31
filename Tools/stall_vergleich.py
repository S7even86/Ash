# Tier-Kapitel 31.10.: Vergleichsbilder Ställe, Zäune, Tröge aus den Paketen, die schon in Ash liegen. Baut alles in einer unbenannten, ungespeicherten Karte auf.
# Bilder: Ash/Saved/Screenshots/WindowsEditor/stall_<id>_<a|b>.png, Maße: Ash/Saved/stall_vergleich.json. Aufruf: ue_remote.py "G:/Game/Tools/stall_vergleich.py" --project Ash --timeout 60
import builtins
import json
import math
import sys
import unreal

E = "/Game/EasySurvivalRPG/Meshes/Structures/"
V = "/Game/Vendor/"
W = V + "Windmills/Meshes/"
SCHEUNE = ["BarnBackBeams", "BarnBackBoards", "BarnBackRoof", "BarnBackRoofSupport", "BarnBackRoof_Tiles", "BarnBackWindowDoor", "BarnBackWindowFrames", "BarnBase01", "BarnRoofSupport",
           "BarnSideBeams", "BarnSideRoof", "BarnSideRoof_Tiles", "Barn_TopBoards", "Barn_TopBoardsWindowHole", "Barn_Window_Door", "Barn_Window_Frame"]
# id, Gruppe, Name, Paket, Modelle, Tier zum Größenvergleich
LISTE = [("huhn_esrpg", "stall", "Hühnerstall", "ESRPG", [E + "Placeable/SM_ChickenCoop_001"], "Huhn"),
         ("schwein_esrpg", "stall", "Schweinestall", "ESRPG", [E + "Placeable/SM_PigCoop_001"], "Schwein"),
         ("scheune", "stall", "Scheune aus Bauteilen", "Windmills", [W + "SM_" + n for n in SCHEUNE], "Kuh"),
         ("anbau_hinten", "stall", "Scheunen-Anbau hinten", "Windmills", [W + "SM_BarnBackBoards"], "Schaf"),
         ("anbau_seite", "stall", "Scheunen-Anbau seitlich", "Windmills", [W + "SM_BarnSideBeams"], "Schaf"),
         ("unterstand", "stall", "Unterstand", "Medieval Environment", ["/Game/Vendor/Medieval_Environment/" + "PFAD"], "Schaf"),
         ("vordach", "stall", "Vordach", "Brushify", ["PFAD_AWNING"], "Schaf"),
         ("heuschuppen", "stall", "Heuschuppen", "Brushify", [V + "Brushify/DesignPacks/Fantasy/Buildings/Geometry/Extensions/HayShed/S_HayShed"], "Kuh"),
         ("holzkaefig", "stall", "Holzkäfig", "Modular Lost Ruin", [V + "ModularLostRuinKit/Models/Structure/SM_Wood_Cage_2X2"], "Schaf"),
         ("zaun_esrpg1", "zaun", "Zaun 1", "ESRPG", [E + "Fences/SM_Fence_01"], "Schaf"),
         ("zaun_esrpg3", "zaun", "Zaun 3", "ESRPG", [E + "Fences/SM_Fence_03"], "Schaf"),
         ("zaun_esrpg_holz", "zaun", "Holzzaun", "ESRPG", [E + "Wood/SM_Wood_Fence_001"], "Schaf"),
         ("zaun_windmills", "zaun", "Bretterzaun", "Windmills", [W + "SM_FencePrefab01"], "Schaf"),
         ("zaun_farming", "zaun", "Hofzaun", "Ultimate Farming", [V + "UltimateFarming/Meshes/SM_Fence"], "Schaf"),
         ("zaun_brushify", "zaun", "Holzzaun", "Brushify", [V + "Brushify/DesignPacks/Medieval/Buildings/Geometry/Props/Fence/S_Fence_02"], "Schaf"),
         ("zaun_rough", "zaun", "Grober Zaun", "Medieval Game Environment", [V + "MedievalGameEnvironment/Meshes/Fences/Fence_Rough_01/SM_Fence_Rough_01"], "Schaf"),
         ("zaun_ast", "zaun", "Astzaun", "Medieval Game Environment", [V + "MedievalGameEnvironment/Meshes/Fences/Fence_H_Branch_01/SM_Fence_H_Branch_01"], "Schaf"),
         ("zaun_ruin", "zaun", "Holzzaun", "Modular Lost Ruin", [V + "ModularLostRuinKit/Models/Structure/SM_Wood_Fence_2X1"], "Schaf"),
         ("zaun_fantasy", "zaun", "Holzzaun", "Fantasy Bundle", [V + "FantasyBundle/Meshes/SM_WoodFence01"], "Schaf"),
         ("tor_1", "tor", "Tor 1 im Rahmen", "ESRPG", [E + "Fences/SM_Fence_Doorframe_01", E + "Fences/SM_Fence_Door_01"], "Schaf"),
         ("tor_2", "tor", "Tor 2 im Rahmen", "ESRPG", [E + "Fences/SM_Fence_Doorframe_01", E + "Fences/SM_Fence_Door_02"], "Schaf"),
         ("trog_huhn", "trog", "Hühnertrog", "ESRPG", [E + "Placeable/SM_ChickenFeeder_Full"], "Huhn"),
         ("trog_schwein", "trog", "Schweinetrog", "ESRPG", [E + "Placeable/SM_PigFeeder_Full"], "Schwein"),
         ("trog_alt", "trog", "Alter Holztrog", "Medieval Game Environment", [V + "MedievalGameEnvironment/Megascans/3D_Assets/OldWoodenTrough/SM_OldWoodenTrough"], "Schwein")]
if len(sys.argv) > 1:
    LISTE = [e for e in LISTE if e[0] in sys.argv[1:]]
# Anbauten der Scheune: Teile aus der Demokarte (stall_scheune_lesen.py), ohne das Haupthaus
ANBAU = {"anbau_hinten": ("BarnBack",), "anbau_seite": ("BarnSide",)}
AR = unreal.AssetRegistryHelpers.get_asset_registry()
FUND = {str(a.asset_name): str(a.package_name) for a in AR.get_assets_by_path("/Game/Vendor/Medieval_Environment", recursive=True) if str(a.asset_name) == "SM_MH_02_Shelter_01"}
FUND.update({str(a.asset_name): str(a.package_name) for a in AR.get_assets_by_path("/Game/Vendor/Brushify", recursive=True) if str(a.asset_name) == "S_Awning"})
LISTE = [(e[0], e[1], e[2], e[3], [FUND["SM_MH_02_Shelter_01"] if n.endswith("PFAD") else FUND["S_Awning"] if n == "PFAD_AWNING" else n for n in e[4]], e[5]) for e in LISTE]
ABST = 8000.0
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
U = unreal.EditorLoadingAndSavingUtils
offen = [p.get_name() for p in U.get_dirty_map_packages()] + [p.get_name() for p in U.get_dirty_content_packages()]
if les.is_in_play_in_editor() or offen:
    raise RuntimeError(f"ASH-STALL Abbruch: Play oder ungespeichert {offen[:8]}")
VORHER = ues.get_editor_world().get_outermost().get_name()
U.new_blank_map(False)
eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-45, yaw=30))
eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600))
boden = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(ABST * len(LISTE) / 2, 0, 0))
boden.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
boden.set_actor_scale3d(unreal.Vector(ABST * (len(LISTE) + 2) / 100, 400, 1))
TIERE = {}
for art in ("Huhn", "Schwein", "Kuh", "Schaf"):
    cdo = unreal.get_default_object(unreal.load_asset(f"/Game/Ash/Characters/Animals/BP_AshAnimal_{art}").generated_class())
    k = cdo.get_editor_property("mesh")
    TIERE[art] = (k.get_editor_property("skeletal_mesh_asset"), k.get_editor_property("relative_scale3d"))


def ecken(m):
    try:
        return m.get_num_triangles(0)
    except Exception:
        return 0


plan, masse = [], {}
for i, (sid, gruppe, name, paket, netze, tier) in enumerate(LISTE):
    x = i * ABST
    mesh = [unreal.load_asset(p) for p in netze]
    if not all(mesh):
        masse[sid] = {"fehlt": [p for p, m in zip(netze, mesh) if not m]}
        continue
    # Bauteile teilen den Ursprung, die Unterkante der ganzen Gruppe kommt auf den Boden
    a = [min(getattr(m.get_bounds().origin, c) - getattr(m.get_bounds().box_extent, c) for m in mesh) for c in "xyz"]
    b = [max(getattr(m.get_bounds().origin, c) + getattr(m.get_bounds().box_extent, c) for m in mesh) for c in "xyz"]
    if sid == "scheune":
        # fertige Anordnung aus der Windmills-Demokarte, ausgelesen mit stall_scheune_lesen.py
        teile = [t for t in json.load(open("G:/AshLager/AshLager/Saved/scheune_teile.json")) if not t["netz"].endswith(("SkySphere", "Latern"))]
        o = next(t["ort"] for t in teile if t["netz"].endswith("SM_BarnBase01"))
        for t in teile:
            f = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x + t["ort"][0] - o[0], t["ort"][1] - o[1], t["ort"][2] - o[2]), unreal.Rotator(roll=t["dreh"][0], pitch=t["dreh"][1], yaw=t["dreh"][2]))
            f.static_mesh_component.set_static_mesh(unreal.load_asset(t["netz"]))
            f.set_actor_scale3d(unreal.Vector(*t["gr"]))
        mesh = [unreal.load_asset(n) for n in sorted({t["netz"] for t in teile})]
        a, b = [-1000.0, -1000.0, 0.0], [1000.0, 1000.0, 900.0]
    if sid in ANBAU:
        teile = [t for t in json.load(open("G:/AshLager/AshLager/Saved/scheune_teile.json")) if ANBAU[sid][0] in t["netz"] and "RoofSupport" not in t["netz"] or (ANBAU[sid][0] in t["netz"])]
        ox = sum(t["ort"][0] for t in teile) / len(teile)
        oy = sum(t["ort"][1] for t in teile) / len(teile)
        oz = min(t["ort"][2] for t in teile)
        ak = []
        for t in teile:
            f = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x + t["ort"][0] - ox, t["ort"][1] - oy, t["ort"][2] - oz + 5), unreal.Rotator(roll=t["dreh"][0], pitch=t["dreh"][1], yaw=t["dreh"][2]))
            f.static_mesh_component.set_static_mesh(unreal.load_asset(t["netz"]))
            ak.append(f)
        grenzen = [f.get_actor_bounds(False) for f in ak]
        a = [min(getattr(g[0], c) - getattr(g[1], c) for g in grenzen) - (x if c == "x" else 0) for c in "xyz"]
        b = [max(getattr(g[0], c) + getattr(g[1], c) for g in grenzen) - (x if c == "x" else 0) for c in "xyz"]
        mesh = [unreal.load_asset(n) for n in sorted({t["netz"] for t in teile})]
    for m in mesh if sid != "scheune" and sid not in ANBAU else []:
        f = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, 0, -a[2]))
        f.static_mesh_component.set_static_mesh(m)
    grob = [b[0] - a[0], b[1] - a[1], b[2] - a[2]]
    tm, ts = TIERE[tier]
    t = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(x + (a[0] + b[0]) / 2, b[1] + 120, 0), unreal.Rotator(roll=0, pitch=0, yaw=0))
    t.skeletal_mesh_component.set_editor_property("skeletal_mesh_asset", tm)
    t.set_actor_scale3d(ts)
    masse[sid] = {"gruppe": gruppe, "name": name, "paket": paket, "tier": tier, "masse_m": [round(g / 100, 2) for g in grob], "dreiecke": sum(ecken(m) for m in mesh), "pfade": netze}
    if len(sys.argv) > 1:
        vorher = json.load(open(unreal.Paths.project_saved_dir() + "stall_vergleich.json", encoding="utf-8"))
        masse = {**vorher, **masse, sid: {**masse[sid], "masse_m": vorher.get(sid, masse[sid])["masse_m"] if sid == "scheune" else masse[sid]["masse_m"]}}
    z = unreal.Vector(x + (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 60, grob[2] * 0.45)
    d = max(max(grob) * (1.1 if gruppe == "stall" else 1.5), 280.0)
    for seite, yaw in (("a", -35.0), ("b", 145.0)):
        r = math.radians(yaw)
        pk = unreal.Vector(z.x + d * math.cos(r), z.y + d * math.sin(r), z.z + d * 0.4)
        v = z - pk
        plan.append((f"stall_{sid}_{seite}", pk, unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))))
json.dump(masse, open(unreal.Paths.project_saved_dir() + "stall_vergleich.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
st = {"t": 0.0, "i": -1, "p": "n"}


def takt(dt):
    st["t"] += dt
    if st["p"] == "n":
        st["i"] += 1
        if st["i"] >= len(plan):
            unreal.unregister_slate_post_tick_callback(builtins._ash_stall)
            les.load_level(VORHER)
            unreal.log_warning("ASH-STALL Bilder fertig")
            return
        ues.set_level_viewport_camera_info(plan[st["i"]][1], plan[st["i"]][2])
        st["p"], st["t"] = "b", 0.0
    elif st["p"] == "b" and st["t"] > 2.0:
        unreal.AutomationLibrary.take_high_res_screenshot(1600, 1056, plan[st["i"]][0] + ".png")
        st["p"], st["t"] = "w", 0.0
    elif st["p"] == "w" and st["t"] > 0.6:
        st["p"] = "n"


builtins._ash_stall = unreal.register_slate_post_tick_callback(takt)
print("ASH-STALL gestartet", len(plan), [k for k, v in masse.items() if "fehlt" in v])
