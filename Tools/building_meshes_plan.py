# Asset-Leiter Stufe 1, Block B (docs/analysis/2026-10-06-asset-leiter-stufe1.md §16, Entscheidung S7even 06.10. 23:58):
# 10.10. Gegenstands-BPs: für die Gegenstände in Tools/item_bps_plan.py (HAND, STATIONS) sind usable/rot/offset/scale bzw. mesh/Versatz
# hier und in ash_meshes.csv nur Startwerte von damals – Quelle ist der BP (setup_item_bps.py, check_item_bps.py).
# Planwerte für Bauobjekte – eine Quelle für Tools/setup_building_meshes.py (Kindklassen), Tools/ash_tables/apply_building_meshes.py
# (Bautabelle) und Tools/check_building_meshes.py (Prüfung). Wird per exec() geladen (Editor-Python hat Tools nicht im Pfad).
# Maße aus Ash/Saved/probe_rungs.json / probe_classes.json und der Sonde 07.10. (Bounds: origin/extent je Modell).
#   rel/extent in cm im Actor-Raum (Baukollision und Stützpunkte skalieren NICHT mit CorrectMeshTransform, daher hier schon
#   in Zielgröße), scale/offset/rot = CorrectMeshTransform der Tabelle (wirkt nur auf das Modell).
#   Baukollision beginnt wie bei ESRPG 10 cm über dem Boden (07.10., S7even: „Bauteile kann ich nicht setzen“ – Box bei z 0
#   berührte den Boden und zählte als Kollision).
ESRPG_BO = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/"
V = "/Game/Vendor/"
WOOD_MI = "/Game/Ash/Items/Shared/Materials/MI_Ash_Holz_Dunkel"            # dunkles Holz für ESRPG-Formen (Bett, Fenster, Stehfackel)
WOOD_PARENT = V + "Brushify/DesignPacks/MasterMaterial/Presets/Wood/MI_Wood_Brown"
PM_WOOD = "/Game/EasySurvivalRPG/Blueprints/PhysicalMaterials/PM_Wood"
PLAN = {
    # Medieval Campfire 146×148×47, Pivot unten (origin z 22): Feuer und Licht auf die Glut (z 40/45), Kollision 70×70×20, Stützen ±50
    # 29.10. (Kapitel 16, S7even Paar A): Modell jetzt Warzone SM_CampFire 146×139×30 (Tools/setup_cookingpot.py setzt es im BP, mittig, unten)
    "Building_Campfire": dict(
        cls="/Game/Ash/Items/BP_AshCampfire", parent=ESRPG_BO + "Placeable/BP_Building_Campfire", new=False,
        mesh=V + "Medieval_Warzone/Meshes/SM_CampFire", scale=(1.0, 1.0, 1.0), offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
        comps={"BuildCollision": dict(rel=(0.0, 0.0, 25.0), extent=(70.0, 70.0, 15.0)),
               "FireParticles": dict(rel=(0.0, 0.0, 40.0)), "Light": dict(rel=(0.0, 0.0, 45.0)),
               "SupportChecker": dict(rel=(50.0, 50.0, 0.0)), "SupportChecker2": dict(rel=(50.0, -50.0, 0.0)),
               "SupportChecker3": dict(rel=(-50.0, -50.0, 0.0)), "SupportChecker4": dict(rel=(-50.0, 50.0, 0.0))}),
    # Eigene Werkbank SM_AshWorkbench_001 (Blender, Tools/blender/make_workbench.py, S7even 20.10. Variante K) 181×78×186, Pivot unten Mitte,
    # Vorderseite -Y (bis 19.10.: Garden Potting Bench × 1,8): Kollision ab 10 cm um das ganze Modell samt Rückwand, Stützen an den Beinen ±78/±26
    "Building_Workbench": dict(
        cls="/Game/Ash/Items/BP_AshWorkbench", parent=ESRPG_BO + "Placeable/BP_Building_Workbench", new=True,
        mesh="/Game/Ash/Items/Workbench/SM_AshWorkbench_001", scale=(1.0, 1.0, 1.0), offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
        comps={"BuildCollision": dict(rel=(0.0, 0.0, 98.0), extent=(91.0, 40.0, 88.0)),
               "SkeletalMesh": dict(skeletal=None),
               "SupportChecker": dict(rel=(78.0, 26.0, 0.0)), "SupportChecker2": dict(rel=(78.0, -26.0, 0.0)),
               "SupportChecker3": dict(rel=(-78.0, -26.0, 0.0)), "SupportChecker4": dict(rel=(-78.0, 26.0, 0.0))}),
    # MGE OldWoodenChest 112×52×37, Pivot unten Mitte: Kollision 56×26×19, Deckel-Skelett weg (ein Stück), Stützen ±45/±20
    "Building_Chest": dict(
        cls="/Game/Ash/Items/BP_AshChest", parent=ESRPG_BO + "Placeable/BP_Building_Chest", new=True,
        mesh=V + "MedievalGameEnvironment/Megascans/3D_Assets/OldWoodenChest/SM_OldWoodenChest", scale=(1.0, 1.0, 1.0), offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
        comps={"BuildCollision": dict(rel=(0.0, 0.0, 24.0), extent=(56.0, 26.0, 14.0)),
               "SkeletalMesh": dict(skeletal=None),
               "SupportChecker": dict(rel=(45.0, 20.0, 0.0)), "SupportChecker2": dict(rel=(45.0, -20.0, 0.0)),
               "SupportChecker3": dict(rel=(-45.0, -20.0, 0.0)), "SupportChecker4": dict(rel=(-45.0, 20.0, 0.0))}),
    # Fantasy Bundle Flag02 234×123×793 × 0,35 = 82×43×278, Stange am Pivot, Stoff nach +X: Kollision 25×25×140 (50×50×280), Stützen ±20
    "Building_Totem": dict(
        cls="/Game/Ash/Items/BP_AshFlag", parent=ESRPG_BO + "Placeable/BP_Building_Totem", new=True,
        mesh=V + "FantasyBundle/Meshes/SM_Flag02", scale=(0.35, 0.35, 0.35), offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
        name="Flagge", description="Deine Flagge. In ihrem Umkreis gehört das Land dir, und nur dort kannst du bauen. Schlafrolle und Lagerfeuer gehen überall.",
        comps={"BuildCollision": dict(rel=(0.0, 0.0, 145.0), extent=(25.0, 25.0, 135.0)),
               "SupportChecker": dict(rel=(20.0, 20.0, 0.0)), "SupportChecker2": dict(rel=(20.0, -20.0, 0.0)),
               "SupportChecker3": dict(rel=(-20.0, -20.0, 0.0)), "SupportChecker4": dict(rel=(-20.0, 20.0, 0.0))}),
    # Medieval Houses Door 02 132×17×225 (Pivot Angel-Ecke unten, origin 64/0/112) auf das ESRPG-Türmaß 121×25×215 (origin 0/-1/-42):
    # Scale 0,92/1/0,96, Versatz = ESRPG-Mitte minus skalierte MH-Mitte -> die Tür füllt denselben Raum wie vorher; Drehachse = Handtest
    "Building_Door": dict(
        cls=None, parent=None, new=False,
        mesh=V + "Medieval_Environment/Medieval_Houses_Vol2/Meshes/SM_MH_02_Wood_Door_02", scale=(0.92, 1.0, 0.96), offset=(-59.0, -1.0, -149.5), rot=(0.0, 0.0, 0.0),
        comps={}),
    # ESRPG-Formen behalten, neues Holz: Mesh-Kopien in /Game/Ash/Items/<Gegenstand>/ (Holz in Items/Shared/Materials) mit MI_Ash_Holz_Dunkel (Kind von Brushify
    # MI_Wood_Brown, Physik PM_Wood). Hinweis: Brushify-Master hat keine Schnee-/Nässe-Funktion (wie Kisten/Fässer, offene-punkte g2).
    # S7even 07.10.: erstes Standard-Bett = Sketchfab „Bed Low“ (filthycent, CC-BY; Lager-Sichtung), kam 79 m groß an -> 0,025-fach
    # = 197×104×62 cm (ESRPG-Bett 244×119×50), Pivot unten Mitte; Klasse BP_AshBed bleibt (Tabelle). Vorher: SM_AshBed_001 (ESRPG-Form, dunkles Holz).
    "Building_Bed": dict(
        cls=None, parent=None, new=False,
        mesh="/Game/Vendor/Sketchfab/bed_low/bed_low/StaticMeshes/bed_low", scale=(0.025, 0.025, 0.025), offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), comps={}),
    "Building_Window": dict(
        cls=None, parent=None, new=False, copy_from="/Game/EasySurvivalRPG/Meshes/Structures/Wood/SM_Wood_Window_001",
        mesh="/Game/Ash/Items/Window/SM_AshWindow_001", material=WOOD_MI, scale=(1.0, 1.0, 1.0), offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), comps={}),
    "Building_Decoration_Standing_Torch": dict(
        cls=None, parent=None, new=False, copy_from="/Game/EasySurvivalRPG/Meshes/Structures/Placeable/SM_Standing_Torch_001",
        mesh="/Game/Ash/Items/StandingTorch/SM_AshStandingTorch_001", material=WOOD_MI, scale=(1.0, 1.0, 1.0), offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), comps={}),
    # Fantasy Bundle Torch02 43×65×104 (ragt 65 cm aus der Wand, origin 1/33/7): Flamme und Licht an den Kopf (y 50, z 50/55), Handtest justiert
    "Building_Decoration_Wall_Torch": dict(
        cls="/Game/Ash/Items/BP_AshWallTorch", parent=ESRPG_BO + "Decorations/Torches/BP_Building_WallTorch", new=True,
        mesh=V + "FantasyBundle/Meshes/SM_Torch02", scale=(1.0, 1.0, 1.0), offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
        comps={"ParticleSystem": dict(rel=(0.0, 50.0, 50.0)), "PointLight": dict(rel=(0.0, 50.0, 55.0))}),
    # S7evens eigener Schlafsack (07.10.) 112×190×24, Pivot in der Mitte (z −11,5…12,2), lang in Y: um 90° gedreht, damit die
    # Länge zur geerbten Bett-Baukollision/Stützen (lang in X) passt, 11 cm hoch -> liegt auf dem Boden (vorher SM_Carpet_003)
    "Ash_Bedroll": dict(
        cls=None, parent=None, new=False,
        mesh="/Game/Ash/Items/Bedroll/SM_AshBedroll_001", scale=(1.0, 1.0, 1.0), offset=(0.0, 0.0, 11.0), rot=(0.0, 0.0, 90.0),
        comps={}),
    # Essen-Umzug A3 (28.10., Vorschlag): Beete aus dem Ultimate-Farming-Pflanzkasten D_02 (Tools/blender_beete.py, Tools/essen_beete.py), Rahmen auf die
    # ESRPG-Grundfläche (94×94, 94×178, 182×182), Erde in der Mitte bei 19 cm zu den Pflanzsockeln; Dünger-Schicht im BP (FertilizedMesh)
    **{f"Building_Farming_CropPlot_{g}": dict(
        cls=None, parent=None, new=False,
        mesh=f"/Game/Ash/Items/Farming/CropPlot/SM_AshCropPlot_{g}", scale=(1.0, 1.0, 1.0), offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
        comps={}) for g in ("Small", "Medium", "Large")},
    # Essen-Umzug A4 (28.10., Vorschlag): Futterstellen aus dem Megascans-Holztrog (Tools/blender_futter.py), leer als Bau-Modell; voll tauscht der BP (FoodMesh)
    **{f"Building_Farming_{g}": dict(
        cls=None, parent=None, new=False,
        mesh=f"/Game/Ash/Items/Farming/Feeder/SM_Ash{g}_Empty", scale=(1.0, 1.0, 1.0), offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
        comps={}) for g in ("PigFeeder", "ChickenFeeder")},
    # Essen-Umzug A5 (28.10.): Feldpflanzen nur wegen der Bau-Symbole hier (render_icons/apply_icons); Modell = reife Stufe wie in Tools/essen_pflanzen.py
    **{f"Building_Farming_Plant_{g}": dict(
        cls=None, parent=None, new=False,
        mesh=f"/Game/Vendor/UltimateFarming/Meshes/{m}", scale=(1.0, 1.0, 1.0), offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
        comps={}) for g, m in (("Corn", "SM_Corn_B"), ("Beet", "SM_Turnip_A"), ("Pumpkin", "SM_Pumpkin_A"), ("Pepper", "SM_Pepper_A"), ("Cabbage", "SM_Cabbage_A"))},
}


def mesh_ref(path):
    return "/Script/Engine.StaticMesh'" + path + "." + path.split("/")[-1] + "'"


def class_ref(path):
    return "/Script/Engine.BlueprintGeneratedClass'" + path + "." + path.split("/")[-1] + "_C'"


def transform_text(scale, offset, rot, unreal_mod):
    q = unreal_mod.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]).quaternion()
    return (f"(Rotation=(X={q.x:.6f},Y={q.y:.6f},Z={q.z:.6f},W={q.w:.6f}),"
            f"Translation=(X={offset[0]:.6f},Y={offset[1]:.6f},Z={offset[2]:.6f}),"
            f"Scale3D=(X={scale[0]:.6f},Y={scale[1]:.6f},Z={scale[2]:.6f}))")
