"""Baut die Übersichtskarte /Game/Ash/Dev/Maps/L_AshAssetZoo: alle Spiel-Objekte in Reihen
nach Typ, innerhalb der Reihe nach Herkunft, mit Bodenplatte je Verwendungsstand und
Alt/Neu-Paaren für getauschte Teile. Jederzeit neu ausführbar (Karte wird neu aufgebaut).
Aufruf (Editor offen, kein Play):  <Engine-Python> Tools/ue_remote.py G:/Game/Tools/build_asset_zoo.py --timeout 30
"""
import unreal, time, json

t0 = time.time()
LVL = "/Game/Ash/Dev/Maps/L_AshAssetZoo"
MAT_DIR = "/Game/Ash/Dev/Materials/Zoo"
GAP = 250.0
MIN_CELL = 250.0
ROW_GAP = 1200.0
MAX_ROW_W = 30000.0

eal = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary

# ---------------------------------------------------------------- Status / Farben
STATUS = {
    "tal":      ("IM TAL",            unreal.LinearColor(0.10, 0.65, 0.15, 1)),
    "test":     ("NUR TESTKARTE",     unreal.LinearColor(0.90, 0.75, 0.10, 1)),
    "esrpg":    ("ESRPG IM SPIEL",    unreal.LinearColor(0.85, 0.12, 0.10, 1)),
    "vorlage":  ("VORLAGE",           unreal.LinearColor(0.45, 0.45, 0.45, 1)),
    "kandidat": ("KANDIDAT",          unreal.LinearColor(0.15, 0.45, 0.95, 1)),
    "alt":      ("ALT (ersetzt)",     unreal.LinearColor(0.35, 0.05, 0.05, 1)),
    "deko":     ("DEKO IM TAL",       unreal.LinearColor(0.35, 0.70, 0.55, 1)),
    "boden":    ("",                  unreal.LinearColor(0.16, 0.16, 0.17, 1)),
}
ORIGIN_COLOR = {
    "ESRPG": unreal.Color(170, 170, 170, 255), "MGE": unreal.Color(90, 160, 255, 255),
    "MAE": unreal.Color(90, 220, 90, 255), "Brushify": unreal.Color(255, 160, 50, 255),
    "Quixel": unreal.Color(70, 220, 220, 255), "PN": unreal.Color(70, 220, 220, 255),
    "Fantasy_Pack": unreal.Color(200, 110, 255, 255), "Ash": unreal.Color(255, 255, 255, 255),
    "MetaHuman": unreal.Color(255, 255, 255, 255), "Vendor": unreal.Color(255, 220, 120, 255),
}

def origin_of(path):
    p = str(path or "")
    for key, name in [("/Game/EasySurvivalRPG/", "ESRPG"), ("/Game/Vendor/MedievalGameEnvironment/", "MGE"),
                      ("/Game/Vendor/MAEOakForest/", "MAE"), ("/Game/Vendor/Brushify/", "Brushify"),
                      ("/Game/Vendor/EuropeanBeech/", "Quixel"), ("/Game/Vendor/PN_WildBerries/", "PN"),
                      ("/Game/Vendor/Fantasy_Pack/", "Fantasy_Pack"), ("/Game/Vendor/", "Vendor"),
                      ("/Game/Ash/", "Ash"), ("/Game/MetaHumans/", "MetaHuman")]:
        if p.startswith(key):
            return name
    return "?"

def find_asset(name, roots=("/Game/Ash", "/Game/EasySurvivalRPG", "/Game/Vendor")):
    for r in roots:
        for a in ar.get_assets_by_path(r, recursive=True):
            if str(a.asset_name) == name:
                return str(a.package_name)
    return None

# ---------------------------------------------------------------- Plattenmaterialien
base_mat = unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial")
plate_mats = {}
at = unreal.AssetToolsHelpers.get_asset_tools()
for key, (txt, col) in STATUS.items():
    p = f"{MAT_DIR}/MI_Zoo_{key}"
    if not eal.does_asset_exist(p):
        mi = at.create_asset(f"MI_Zoo_{key}", MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, base_mat)
        mel.set_material_instance_vector_parameter_value(mi, "Color", col)
        eal.save_asset(p)
    plate_mats[key] = unreal.load_asset(p)

# ---------------------------------------------------------------- Karte
if eal.does_asset_exist(LVL):
    les.load_level(LVL)
    for a in eas.get_all_level_actors():
        eas.destroy_actor(a)
else:
    les.new_level(LVL)

def spawn_cls(cls, loc, rot=unreal.Rotator(0, 0, 0)):
    return eas.spawn_actor_from_class(cls, loc, rot)

sun = spawn_cls(unreal.DirectionalLight, unreal.Vector(0, 0, 5000))
sun.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=-50.0, yaw=40.0), False)
sun.light_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
sun.light_component.set_editor_property("intensity", 8.0)
sun.light_component.set_editor_property("atmosphere_sun_light", True)
spawn_cls(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
sky = spawn_cls(unreal.SkyLight, unreal.Vector(0, 0, 1000))
sky.light_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
sky.light_component.set_editor_property("real_time_capture", True)
spawn_cls(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0)).set_actor_label("_Fog")
ppv = spawn_cls(unreal.PostProcessVolume, unreal.Vector(0, 0, 0)); ppv.set_editor_property("unbound", True)
ps = spawn_cls(unreal.PlayerStart, unreal.Vector(-1500, -800, 120))

plane = unreal.load_asset("/Engine/BasicShapes/Plane")
cube = unreal.load_asset("/Engine/BasicShapes/Cube")

def text(loc, txt, size=60.0, color=unreal.Color(255, 255, 255, 255), yaw=0.0, folder="_Schilder", label=None, align_center=True):
    tr = spawn_cls(unreal.TextRenderActor, loc, unreal.Rotator(0, yaw, 0))
    tc = tr.text_render
    tc.set_editor_property("text", txt)
    tc.set_editor_property("world_size", size)
    tc.set_editor_property("text_render_color", color)
    if align_center:
        tc.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    tr.set_folder_path(folder)
    if label:
        tr.set_actor_label(label)
    return tr

# ---------------------------------------------------------------- Objektliste
# Eintrag: label, kind (bp|sm|sk), asset (Pfad oder Name), status, note, old (optional: ESRPG-Gegenstück), old_kind
E = []
def add(cat, label, kind, asset, status, note="", old=None, old_kind="bp", old_label=None):
    E.append(dict(cat=cat, label=label, kind=kind, asset=asset, status=status, note=note, old=old, old_kind=old_kind, old_label=old_label))

ASH = "/Game/Ash/Items/Resources/"
# 1 Bäume
for n in ["BP_AshTree_Oak", "BP_AshTree_Oak_b", "BP_AshTree_Oak_c", "BP_AshTree_Oak_d", "BP_AshTree_Oak_e", "BP_AshTree_Oak_f"]:
    add("01 Baeume", n.replace("BP_AshTree_", "Eiche "), "bp", ASH + n, "tal")
for n in ["BP_AshTree_Beech_01", "BP_AshTree_Beech_02", "BP_AshTree_Beech_03", "BP_AshTree_Beech_04"]:
    add("01 Baeume", n.replace("BP_AshTree_", "Buche "), "bp", ASH + n, "tal")
for n in ["BP_AshTree_Spruce", "BP_AshTree_Spruce_02", "BP_AshTree_Spruce_03"]:
    add("01 Baeume", n.replace("BP_AshTree_", "Fichte gruen "), "bp", ASH + n, "tal", "eigene MGE-Kopie")
for n in ["BP_AshTree_Fir_01", "BP_AshTree_Fir_02", "BP_AshTree_Fir_03"]:
    add("01 Baeume", n.replace("BP_AshTree_", "Fichte Brushify "), "bp", ASH + n, "tal")
for n in ["BP_AshTree_Pine_01", "BP_AshTree_Pine_02", "BP_AshTree_Pine_03"]:
    add("01 Baeume", n.replace("BP_AshTree_", "Kiefer "), "bp", ASH + n, "tal")
add("01 Baeume", "ESRPG Palme (nie benutzt)", "bp", "BP_Tree_Palm1", "vorlage")

# 2 Sammelpflanzen
add("02 Sammelpflanzen", "Beere", "bp", ASH + "BP_AshCollectable_Berry", "tal", "PN Brombeere", old="BP_Building_Plant_Pepper", old_label="ESRPG Paprika (alter Beeren-Platzhalter)")
add("02 Sammelpflanzen", "Moos", "bp", ASH + "BP_AshCollectable_Herb_Moss", "tal")
add("02 Sammelpflanzen", "Brennnessel", "bp", ASH + "BP_AshCollectable_Herb_Nettle", "tal", "MGE KidneyWeed")
add("02 Sammelpflanzen", "Schafgarbe", "bp", ASH + "BP_AshCollectable_Herb_Yarrow", "tal")
for s in ["S", "M", "L"]:
    add("02 Sammelpflanzen", f"Busch {s} (Stoecke/Fasern)", "bp", ASH + f"BP_AshCollectable_Bush_{s}", "tal")
for s in ["A", "B"]:
    add("02 Sammelpflanzen", f"Grasbueschel {s} (Fasern)", "bp", ASH + f"BP_AshCollectable_Grass_{s}", "tal", "nicht committet")
add("02 Sammelpflanzen", "Lehm", "bp", ASH + "BP_AshCollectable_Clay", "tal", old="BP_Collectable_Clay", old_label="ESRPG Lehm")
add("02 Sammelpflanzen", "Sand (ESRPG)", "bp", "BP_Collectable_Sand", "vorlage", "kein Ersatz")

# 3 Stein & Erz
add("03 Stein und Erz", "Stein 01", "bp", ASH + "BP_AshMine_Stone_01", "tal", "MAE-Fels")
add("03 Stein und Erz", "Stein 02", "bp", ASH + "BP_AshMine_Stone_02", "tal", "Brushify-Fels")
add("03 Stein und Erz", "Kupfer", "bp", ASH + "BP_AshMine_Copper", "tal", "MAE-Fels getoent", old="BP_Mine_Iron", old_label="ESRPG Erzfels")
add("03 Stein und Erz", "Eisen", "bp", ASH + "BP_AshMine_Iron", "tal", "Brushify-Fels getoent")

# 4 Kadaver & Loot
add("04 Kadaver und Loot", "Kadaver", "bp", "/Game/Ash/Items/BP_AshCarcass", "test", "erbt ESRPG-Sack")
add("04 Kadaver und Loot", "Loot-Beutel (Tod)", "bp", "BP_LootContainer", "esrpg", "entsteht zur Laufzeit")
add("04 Kadaver und Loot", "Kandidat Beutel", "sm", "/Game/Vendor/FantasyInterior01/Meshes/SM_Bag_01", "kandidat")
add("04 Kadaver und Loot", "Kandidat Sack", "sm", "/Game/Vendor/Modular_MedievalTown_WI/Meshes/Props/SM_BurlapBag_Dirty", "kandidat")
add("04 Kadaver und Loot", "Kandidat Kadaver: Wolf", "sk", "/Game/Vendor/AnimalVarietyPack/Wolf/Meshes/SK_Wolf", "kandidat")

# 5 Stationen
add("05 Stationen", "Lagerfeuer", "bp", "/Game/Ash/Items/BP_AshCampfire", "esrpg", "Start + Banditenlager")
add("05 Stationen", "Kandidat Lagerfeuer", "sm", "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Campfire_01/S_Campfire_01", "kandidat")
add("05 Stationen", "Werkbank", "bp", "BP_Building_Workbench", "esrpg", "am Start")
add("05 Stationen", "Kandidat Werkbank: Tisch", "sm", "/Game/Vendor/Weapon_Pack/Mesh/Props/Interior/SM_Table", "kandidat")
add("05 Stationen", "Kandidat Amboss", "sm", "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/BlacksmithAnvilA/SM_BlacksmithAnvilA", "kandidat")
add("05 Stationen", "Moerser", "bp", "BP_Building_Mortar", "test", "Pflichtstation Spec")
add("05 Stationen", "Kandidat Moerser", "sm", "/Game/Vendor/FantasyInterior01/Meshes/SM_PestleAndMortar_01", "kandidat")
add("05 Stationen", "Brunnen nutzbar", "bp", "BP_Well", "test")
add("05 Stationen", "Dorfbrunnen (ohne Funktion)", "sm", "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Well/S_StoneWell_01", "deko")
add("05 Stationen", "Schmelzofen", "bp", "BP_Building_Furnace", "vorlage")
add("05 Stationen", "Kandidat Kessel", "sm", "/Game/Vendor/FantasyInterior01/Meshes/SM_Cauldron_01", "kandidat")
add("05 Stationen", "Wasserspeicher/Regenfass", "bp", "BP_Building_WaterStorage", "vorlage")

# 6 Container
add("06 Container", "Truhe Anfuehrerzelt", "bp", "BP_Container_Crate1", "esrpg")
add("06 Container", "Kandidat Truhe MGE", "sm", "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/OldWoodenChest/SM_OldWoodenChest", "kandidat")
add("06 Container", "Kandidat Kiste Brushify", "sm", "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Crate/S_Crate_01", "kandidat")
add("06 Container", "Kandidat Truhe Interior", "sm", "/Game/Vendor/FantasyInterior01/Meshes/SM_Chest_01", "kandidat")
add("06 Container", "Kandidat Kiste MGE", "sm", "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/WoodenAmmoCrate/SM_WoodenAmmoCrate", "kandidat")

# 7 Schlafen
add("07 Schlafen", "Bett", "bp", "/Game/Ash/Items/BP_AshBed", "test", "kein Kandidat in Ash")
add("07 Schlafen", "Schlafrolle", "bp", "/Game/Ash/Items/BP_AshBedroll", "test", "kein Kandidat in Ash")

# 8 Licht
add("08 Licht", "Stehfackel", "bp", "BP_Building_StandingTorch", "test")
add("08 Licht", "Kandidat Fackel LostRuins", "bp", "/Game/Vendor/ModularLostRuinKit/Blueprint/Props/BP_Torch", "kandidat")
add("08 Licht", "Kandidat Fackel Dungeon", "sm", "/Game/Vendor/Dungeon/Meshes/Props/SM_Torch", "kandidat")
add("08 Licht", "Laterne Dorf", "bp", "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/LampPost/BP_LampPost", "deko")

# 9 Lager & Verteidigung
add("09 Lager und Verteidigung", "Palisade Brushify", "sm", "S_Wall_01", "tal", old="BP_Building_Chaos_SpikedWall", old_label="ESRPG Spike-Wall")
add("09 Lager und Verteidigung", "Fort", "sm", "S_Fort", "tal")
add("09 Lager und Verteidigung", "Turm", "sm", "S_Tower_01", "tal")
add("09 Lager und Verteidigung", "Zelt 1", "sm", "S_Tent_01", "tal")
add("09 Lager und Verteidigung", "Zelt 2", "sm", "S_Tent_02", "tal")

# 10 Waffen & Werkzeuge
for n in ["SM_Axe_001", "SM_Hatchet_001", "SM_Pickaxe_001", "SM_Sword_001", "SM_Sword_002", "SM_Sword_003", "SM_Spear_001",
          "SM_Bow_001", "SM_Torch_001", "SM_FishingRod_001", "SM_Club_001", "SM_Hammer_001", "SM_TH_Sword_001"]:
    add("10 Waffen und Werkzeuge", n.replace("SM_", "ESRPG "), "sm", n, "esrpg")
for n in ["SM_Axe", "SM_GreatAxe", "SM_Sword", "SM_Spear", "SM_Dagger_1", "SM_Mace", "SM_GreatHammer", "SM_Shield", "SM_Sickle"]:
    add("10 Waffen und Werkzeuge", "Kandidat " + n.replace("SM_", ""), "sm", "/Game/Vendor/Weapon_Pack/Mesh/Weapons/Weapons_Kit/" + n, "kandidat")

# 11 Figuren
add("11 Figuren", "Spieler MetaHuman", "bp", "/Game/Ash/Characters/Player/BP_AshPlayerCharacter", "tal", old="SK_Jess", old_kind="sk", old_label="ESRPG Jess")
add("11 Figuren", "Bandit Nahkampf", "bp", "BP_AshEnemy_Bandit_Melee", "tal")
add("11 Figuren", "Bandit Bogen", "bp", "BP_AshEnemy_Bandit_Archer", "tal")
add("11 Figuren", "Bandit Anfuehrer", "bp", "BP_AshEnemy_Bandit_Leader", "tal")
add("11 Figuren", "Wolf (ohne KI)", "sk", "/Game/Vendor/AnimalVarietyPack/Wolf/Meshes/SK_Wolf", "vorlage")

# 12 Deko im Tal (Auswahl)
for n, lab in [("S_Furnace", "Schmiede-Ofen"), ("S_GrindWheel", "Schleifstein"), ("S_SignPost_01", "Wegweiser"),
               ("SM_Wheat_E", "Weizen"), ("SM_Potato_C", "Kartoffel"), ("SM_Cabbage_C", "Kohl")]:
    add("12 Deko im Tal", lab, "sm", n, "deko")

# 13+ ESRPG-Vorlagen nach Ordner (alle Bauteile, Farming, Fallen, Container, Misc, Switcher, Collectable, Mine)
SKIP_TEMPLATE_NAMES = {"BP_Building_Workbench", "BP_Building_Mortar", "BP_Well", "BP_Container_Crate1", "BP_Building_StandingTorch",
                       "BP_Building_Furnace", "BP_Building_Cauldron", "BP_Building_WaterStorage", "BP_Building_Chaos_SpikedWall", "BP_Building_Plant_Pepper", "BP_Tree_Palm1",
                       "BP_LootContainer", "BP_Collectable_Sand", "BP_Collectable_Clay", "BP_Tree_001", "BP_Mine_Iron", "BP_Mine_Stone"}
for a in ar.get_assets_by_path("/Game/EasySurvivalRPG/Blueprints/InteractionObjects", recursive=True):
    if str(a.asset_class_path.asset_name) != "Blueprint":
        continue
    p = str(a.package_name); n = str(a.asset_name)
    if "/Chaos" in p or "/Projectiles" in p or "/Zones" in p or "/UsableItems" in p or "/Items" in p:
        continue
    if n.endswith("_Base") or n.endswith("Base") or n in SKIP_TEMPLATE_NAMES:
        continue
    sub = p.replace("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/", "").split("/")
    cat = "20 ESRPG-Vorlage " + "/".join(sub[:2 if sub[0] == "BuildingObjects" else 1])
    add(cat, n.replace("BP_Building_", "").replace("BP_", ""), "bp", p, "vorlage")

# ---------------------------------------------------------------- Aufstellen
def resolve(kind, asset):
    if asset.startswith("/Game/"):
        return asset if eal.does_asset_exist(asset) else None
    return find_asset(asset)

def spawn_entry(kind, path):
    obj = unreal.load_asset(path)
    if obj is None:
        return None
    try:
        return eas.spawn_actor_from_object(obj, unreal.Vector(0, -300000, 0), unreal.Rotator(0, 0, 0))
    except Exception:
        return None

def mesh_info(actor):
    for c in actor.get_components_by_class(unreal.MeshComponent):
        m = None
        if isinstance(c, unreal.StaticMeshComponent):
            m = c.static_mesh
        elif isinstance(c, unreal.SkeletalMeshComponent):
            m = c.get_skeletal_mesh_asset()
        if m:
            return m.get_path_name()
    return ""

_fb = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Base/BP_InteractionFoliage_Base") or \
      unreal.load_asset(find_asset("BP_InteractionFoliage_Base") or "")
foliage_base = _fb.generated_class() if _fb else None
print("ZOO Foliage-Basis:", foliage_base)

placed = []
missing = []
y = 0.0
cats = sorted({e["cat"] for e in E})
for cat in cats:
    entries = [e for e in E if e["cat"] == cat]
    text(unreal.Vector(-400, y + 300, 150), cat, size=220, color=unreal.Color(255, 220, 120, 255), yaw=90, label=f"_Kat_{cat}")
    x = 0.0
    row_depth = 0.0
    y_start = y
    for e in entries:
        pairs = []
        if e["old"]:
            pairs.append((e["old_kind"], e["old"], "alt", e["old_label"] or e["old"], ""))
        pairs.append((e["kind"], e["asset"], e["status"], e["label"], e["note"]))
        for kind, asset, status, label, note in pairs:
            path = resolve(kind, asset)
            act = spawn_entry(kind, path) if path else None
            if not act:
                missing.append((cat, label, asset))
                continue
            # ESRPG-Foliage-Blueprints (Baeume, Sammelpflanzen) erwarten im Spiel eine Foliage-Instanz
            # und werfen als Einzel-Actor in Play "Accessed None ... InstancedComponent".
            # Darum steht hier nur ihr Mesh als StaticMeshActor; Mesh/Herkunft bleiben die echten.
            if foliage_base and unreal.MathLibrary.class_is_child_of(act.get_class(), foliage_base):
                mp = mesh_info(act)
                eas.destroy_actor(act)
                act = spawn_entry("sm", mp.split(".")[0]) if mp else None
                if not act:
                    missing.append((cat, label, asset + " (Foliage-BP ohne Mesh)"))
                    continue
                note = (note + "; " if note else "") + "nur Mesh (Foliage-BP)"
            o, ext = act.get_actor_bounds(False)
            if ext.x > 15000 or ext.y > 15000:
                ext = unreal.Vector(400, 400, 400); o = act.get_actor_location()
            w = max(ext.x * 2, MIN_CELL); d = max(ext.y * 2, MIN_CELL)
            if x > 0 and x + w > MAX_ROW_W:
                x = 0.0; y += row_depth + GAP * 3; row_depth = 0.0
            loc = act.get_actor_location()
            new_loc = unreal.Vector(x + w / 2 - (o.x - loc.x), y + d / 2 - (o.y - loc.y), loc.z - (o.z - ext.z))
            act.set_actor_location(new_loc, False, False)
            act.set_folder_path(cat)
            act.set_actor_label(f"{label} [{status}]")
            mp = mesh_info(act)
            org = origin_of(mp or path)
            mname = mp.split("/")[-1].split(".")[0] if mp else ""
            # Platte
            pl = eas.spawn_actor_from_object(plane, unreal.Vector(x + w / 2, y + d / 2, -1), unreal.Rotator(0, 0, 0))
            pl.set_actor_scale3d(unreal.Vector(w / 100, d / 100, 1))
            pl.static_mesh_component.set_material(0, plate_mats[status])
            pl.set_folder_path("_Platten"); pl.set_actor_label(f"Platte {label}")
            # Schild
            lines = [label, f"{org}: {mname}" if mname else org, STATUS[status][0]]
            if note: lines.append(note)
            text(unreal.Vector(x + w / 2, y - 60, max(ext.z * 2, 150) + 60), "\n".join(lines), size=28,
                 color=ORIGIN_COLOR.get(org, unreal.Color(255, 255, 255, 255)), yaw=-90, folder="_Schilder")
            placed.append(dict(cat=cat, label=label, status=status, origin=org, mesh=mname, asset=path, x=round(x + w / 2), y=round(y + d / 2)))
            x += w + GAP
            row_depth = max(row_depth, d)
    y += row_depth + ROW_GAP
    print(f"ZOO {cat}: {len(entries)} Eintraege, {time.time()-t0:.0f}s")

# Boden unter allem
floor = eas.spawn_actor_from_object(plane, unreal.Vector(MAX_ROW_W / 2, y / 2 - 1000, -4), unreal.Rotator(0, 0, 0))
floor.set_actor_scale3d(unreal.Vector(MAX_ROW_W / 100 + 80, y / 100 + 60, 1))
floor.static_mesh_component.set_material(0, plate_mats["boden"])
floor.set_folder_path("_Platten"); floor.set_actor_label("_Boden")

# Legende
legend = ["ASH ASSET-ZOO  (Tools/build_asset_zoo.py)", "",
          "Bodenplatte = Verwendung:",
          "  gruen  IM TAL (neues Tal)", "  gelb   NUR TESTKARTE", "  rot    ESRPG LOW-POLY NOCH IM SPIEL",
          "  grau   VORLAGE (ESRPG, nicht benutzt)", "  blau   KANDIDAT (Ersatz aus Vendor-Pack)",
          "  dunkelrot ALT (ersetzt, steht links vom Nachfolger)", "  mint   DEKO IM TAL (ohne Funktion)", "",
          "Schildfarbe = Herkunft: grau ESRPG, blau MGE, gruen MAE, orange Brushify,",
          "  tuerkis Quixel/PN, violett Fantasy_Pack, weiss Ash/MetaHuman"]
text(unreal.Vector(-1500, -1200, 50), "\n".join(legend), size=70, yaw=-90, label="_Legende", align_center=False)

les.save_current_level()
json.dump({"placed": placed, "missing": missing}, open("G:/Game/Ash/Saved/asset_zoo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"ZOO DONE {len(placed)} Objekte, fehlend {len(missing)}: {missing[:12]}, {time.time()-t0:.0f}s")
