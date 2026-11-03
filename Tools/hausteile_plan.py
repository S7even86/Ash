# Kapitel Bauen (Plan docs/superpowers/plans/2026-10-27-bauteile-house-forge.md): EINE Quelle für alle 122 House-Forge-Bauteile (Strohbüschel 03.11. gestrichen).
# Wird per exec() geladen (Editor-Python hat Tools nicht im Pfad) und von gen_build_items.py, setup_hausteile.py,
# apply_hausteile.py, check_hausteile.py gelesen. Selbstprüfung: python Tools/hausteile_plan.py --pruefen
# Klasse je FORM, Modell je Stufe in der Tabellenzeile: ESRPG CompleteUpgrade tauscht nur Zeile und Modell, nie die Klasse.
import math

STUFEN = ("Prim", "Holz", "Stein")
V = "/Game/Vendor/HouseForge_01/Meshes/"
ORDNER = {"Prim": "Primitive", "Holz": "Wood", "Stein": "Stone"}
KLASSEN = "/Game/Ash/Systems/Building/"
ESRPG = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/"
ELTERN = {"Foundation": "Modular/BP_Building_Foundation", "FoundationTri": "Modular/BP_Building_Foundation_Triangle",
          "Ramp": "Modular/BP_Building_Ramp", "Wall": "Modular/BP_Building_Wall", "DoorFrame": "Modular/BP_Building_DoorFrame",
          "WindowFrame": "Modular/BP_Building_WindowFrame", "Fence": "Modular/BP_Building_Fence", "Ceiling": "Modular/BP_Building_Ceiling",
          "CeilingTri": "Modular/BP_Building_Ceiling_Triangle", "RoofWallL": "Modular/BP_Building_RoofWall_Left",
          "RoofWallR": "Modular/BP_Building_RoofWall_Right", "Stairs": "Modular/BP_Building_Stairs", "Roof": "Modular/BP_Building_Roof",
          "Door": "Placeable/BP_Building_Door", "Window": "Placeable/BP_Building_Window", "Floor": "Base/BP_Building_FloorObject",
          "Base": "Base/BP_Building_BaseObject"}
PREFIX = {"de": {"Prim": "Stroh", "Holz": "Holz", "Stein": "Stein"}, "en": {"Prim": "Thatch", "Holz": "Wooden", "Stein": "Stone"}}
# Haltbarkeit Holz je ESRPG-Bautyp (DT_BuildingObjects MaxDurability heute), Stein-Faktor; Primitiv = Holz / 2
HALTBAR = {"Foundation": 2500, "FoundationTri": 2500, "Ramp": 2500, "Wall": 2000, "DoorFrame": 2000, "WindowFrame": 2000,
           "RoofWallL": 2000, "RoofWallR": 2000, "Ceiling": 1500, "CeilingTri": 1500, "Stairs": 1500, "Fence": 1200, "Roof": 1000,
           "Door": 1000, "Window": 600, "Floor": 300}
STEIN_HALTBAR = {"Roof": 2500, "Door": 1500}          # sonst Holz × 2
GRUPPE_FAKTOR = {1: "ganz", 0.5: "halb", 0.25: "klein", 2: "doppelt"}

# Form: teil (Zeilen-/Klassenname), de, en, gruppe (Fenster), faktor, eltern (ELTERN), dock (SocketName des andockenden Teils)
# Ash*-Docks sind neu; ihre Andockpunkte trägt ANDOCK an den Zielklassen. dock None = frei setzen (Schmuck).
FORMEN = {
    "foundation": dict(teil="Foundation", de="Fundament", en="Foundation", gruppe="boden", faktor=1, eltern="Foundation", dock="FoundationSocket"),
    "foundationtri": dict(teil="TriangleFoundation", de="Dreieck-Fundament", en="Triangle Foundation", gruppe="boden", faktor=0.5, eltern="FoundationTri", dock="TriangleFoundationSocket"),
    "ceiling": dict(teil="Ceiling", de="Decke", en="Ceiling", gruppe="dach", faktor=1, eltern="Ceiling", dock="CeilingSocket"),
    "ceilingtri": dict(teil="TriangleCeiling", de="Dreieck-Decke", en="Triangle Ceiling", gruppe="dach", faktor=0.5, eltern="CeilingTri", dock="TriangleCeilingSocket"),
    "ramp": dict(teil="Ramp", de="Rampe", en="Ramp", gruppe="treppen", faktor=1, eltern="Ramp", ignoriert=['Foundation'], dock="RampSocket"),
    "ramphalf": dict(teil="RampHalf", de="Rampe halb", en="Half Ramp", gruppe="treppen", faktor=0.5, eltern="Ramp", ignoriert=['Foundation'], dock="AshRampHalfSocket"),   # 03.11.: eigene Punkte, halb so hoch
    "rampdouble": dict(teil="RampDouble", de="Rampe doppelt", en="Double Ramp", gruppe="treppen", faktor=2, eltern="Ramp", ignoriert=['Foundation'], dock="RampSocket"),
    "stairs": dict(teil="Stairs", de="Treppe", en="Stairs", gruppe="treppen", faktor=1, eltern="Stairs", dock="AshStairsSocket"),
    "stairshalf": dict(teil="StairsHalf", de="Treppe halb", en="Half Stairs", gruppe="treppen", faktor=0.5, eltern="Stairs", dock="AshStairsHalfSocket"),
    "stairsdouble": dict(teil="StairsDouble", de="Treppe doppelt", en="Double Stairs", gruppe="treppen", faktor=2, eltern="Stairs", dock="StairsSocket"),
    "stairslong": dict(teil="StairsLong", de="Treppe lang", en="Long Stairs", gruppe="treppen", faktor=2, eltern="Stairs", dock="StairsSocket"),
    "stairsrailings": dict(teil="StairsRailing", de="Treppengeländer", en="Stair Railing", gruppe="klein", faktor=0.25, eltern="Fence", dock="AshStairsRailingSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop', 'Ceiling', 'CeilingTri'], drehen=0),
    "stairsrailingshalf": dict(teil="StairsRailingHalf", de="Treppengeländer halb", en="Half Stair Railing", gruppe="klein", faktor=0.25, eltern="Fence", dock="AshStairsRailingSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop', 'Ceiling', 'CeilingTri'], drehen=0),
    "stairsrailingshalfv2": dict(teil="StairsRailingHalf2", de="Treppengeländer halb Variante 2", en="Half Stair Railing Variant 2", gruppe="klein", faktor=0.25, eltern="Fence", dock="AshStairsRailingSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop', 'Ceiling', 'CeilingTri'], drehen=0),
    "stairsrailingsdouble": dict(teil="StairsRailingDouble", de="Treppengeländer doppelt", en="Double Stair Railing", gruppe="klein", faktor=0.5, eltern="Fence", dock="AshStairsRailingSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop', 'Ceiling', 'CeilingTri'], drehen=0),
    "stairsrailingsdoublev2": dict(teil="StairsRailingDouble2", de="Treppengeländer doppelt Variante 2", en="Double Stair Railing Variant 2", gruppe="klein", faktor=0.5, eltern="Fence", dock="AshStairsRailingSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop', 'Ceiling', 'CeilingTri'], drehen=0),
    "stairsrailingslong": dict(teil="StairsRailingLong", de="Treppengeländer lang", en="Long Stair Railing", gruppe="klein", faktor=0.5, eltern="Fence", dock="AshStairsRailingSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop', 'Ceiling', 'CeilingTri'], drehen=0),
    "wall": dict(teil="Wall", de="Wand", en="Wall", gruppe="waende", faktor=1, eltern="Wall", dock="WallSocket", ignoriert=['Stairs', 'Fence']),
    "wallv2": dict(teil="Wall2", de="Wand Variante 2", en="Wall Variant 2", gruppe="waende", faktor=1, eltern="Wall", dock="WallSocket", ignoriert=['Stairs', 'Fence']),
    "wallwindow": dict(teil="WindowFrame", de="Fensterwand", en="Window Wall", gruppe="waende", faktor=1, eltern="WindowFrame", dock="WallSocket", ignoriert=['Stairs', 'Fence']),
    "wallwindowv2": dict(teil="WindowFrame2", de="Fensterwand Variante 2", en="Window Wall Variant 2", gruppe="waende", faktor=1, eltern="WindowFrame", dock="WallSocket", ignoriert=['Stairs', 'Fence']),
    "wallwindowlarge": dict(teil="WindowFrameLarge", de="Fensterwand groß", en="Large Window Wall", gruppe="waende", faktor=1, eltern="WindowFrame", dock="WallSocket", ignoriert=['Stairs', 'Fence']),
    "wallwindowarc": dict(teil="WindowFrameArc", de="Bogen-Fensterwand", en="Arched Window Wall", gruppe="waende", faktor=1, eltern="WindowFrame", dock="WallSocket", ignoriert=['Stairs', 'Fence']),
    "doorway": dict(teil="DoorFrame", de="Türrahmen", en="Door Frame", gruppe="waende", faktor=1, eltern="DoorFrame", dock="WallSocket", ignoriert=['Stairs', 'Fence']),
    "doorwayarc": dict(teil="DoorFrameArc", de="Bogen-Türrahmen", en="Arched Door Frame", gruppe="waende", faktor=1, eltern="DoorFrame", dock="WallSocket", ignoriert=['Stairs', 'Fence']),
    "walltril": dict(teil="TriangleWall_Left", de="Schrägwand links", en="Sloped Wall Left", gruppe="waende", faktor=0.5, eltern="RoofWallL", dock="WallSocket", ignoriert=['Stairs', 'Fence']),
    "walltrir": dict(teil="TriangleWall_Right", de="Schrägwand rechts", en="Sloped Wall Right", gruppe="waende", faktor=0.5, eltern="RoofWallR", dock="WallSocket", ignoriert=['Stairs', 'Fence']),
    "fencefoundation": dict(teil="TimberFrame", de="Balkenrahmen", en="Timber Frame", gruppe="klein", faktor=0.25, eltern="Wall", dock="WallSocket", ignoriert=['Stairs', 'Fence']),
    "railings": dict(teil="Fence", de="Geländer", en="Railing", gruppe="klein", faktor=0.25, eltern="Fence", dock="WallSocket"),
    "railingsv2": dict(teil="Fence2", de="Geländer Variante 2", en="Railing Variant 2", gruppe="klein", faktor=0.25, eltern="Fence", dock="WallSocket"),
    "roof": dict(teil="Roof", de="Dach", en="Roof", gruppe="dach", faktor=1, eltern="Roof", dock="RoofSocket"),
    "roofv2": dict(teil="Roof2", de="Dach Variante 2", en="Roof Variant 2", gruppe="dach", faktor=1, eltern="Roof", dock="RoofSocket"),
    "rooftri": dict(teil="RoofTriangle", de="Dach Dreieck", en="Triangle Roof", gruppe="dach", faktor=0.5, eltern="Roof", dock="RoofSocket"),
    "rooftriv2": dict(teil="RoofTriangle2", de="Dach Dreieck Variante 2", en="Triangle Roof Variant 2", gruppe="dach", faktor=0.5, eltern="Roof", dock="RoofSocket"),
    "rooftriinv": dict(teil="RoofTriangleInv", de="Dach Dreieck umgekehrt", en="Inverted Triangle Roof", gruppe="dach", faktor=0.5, eltern="Roof", dock="RoofSocket"),
    "rooftriinvv2": dict(teil="RoofTriangleInv2", de="Dach Dreieck umgekehrt Variante 2", en="Inverted Triangle Roof Variant 2", gruppe="dach", faktor=0.5, eltern="Roof", dock="RoofSocket"),
    "roofcornerin": dict(teil="RoofCornerIn", de="Dachecke innen", en="Roof Corner Inner", gruppe="dach", faktor=0.5, eltern="Base", dock="AshRoofCornerSocket", halt='Roof', bautyp='Roof', ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop']),
    "roofcornerinv2": dict(teil="RoofCornerIn2", de="Dachecke innen Variante 2", en="Roof Corner Inner Variant 2", gruppe="dach", faktor=0.5, eltern="Base", dock="AshRoofCornerSocket", halt='Roof', bautyp='Roof', ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop']),
    "roofcornerout": dict(teil="RoofCornerOut", de="Dachecke außen", en="Roof Corner Outer", gruppe="dach", faktor=0.5, eltern="Base", dock="AshRoofCornerSocket", halt='Roof', bautyp='Roof', ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop']),
    "roofcorneroutv2": dict(teil="RoofCornerOut2", de="Dachecke außen Variante 2", en="Roof Corner Outer Variant 2", gruppe="dach", faktor=0.5, eltern="Base", dock="AshRoofCornerSocket", halt='Roof', bautyp='Roof', ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop']),
    "roofendl": dict(teil="RoofEnd_L", de="Dachende links", en="Roof End Left", gruppe="dach", faktor=0.5, eltern="Fence", dock="AshRoofEndLSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop'], drehen=0),
    "roofendr": dict(teil="RoofEnd_R", de="Dachende rechts", en="Roof End Right", gruppe="dach", faktor=0.5, eltern="Fence", dock="AshRoofEndRSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop'], drehen=0),
    "roofoverhang": dict(teil="RoofOverhang", de="Dachüberstand", en="Roof Overhang", gruppe="dach", faktor=0.5, eltern="Roof", dock="AshRoofOverhangSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop', 'Roof', 'Ceiling', 'CeilingTri', 'Fence'], snap_ohne=['RoofSocket', 'TopRoofSocket']),
    "roofoverhangv2": dict(teil="RoofOverhang2", de="Dachüberstand Variante 2", en="Roof Overhang Variant 2", gruppe="dach", faktor=0.5, eltern="Roof", dock="AshRoofOverhangSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop', 'Roof', 'Ceiling', 'CeilingTri', 'Fence'], snap_ohne=['RoofSocket', 'TopRoofSocket']),
    "pillar01": dict(teil="Pillar", de="Pfeiler", en="Pillar", gruppe="klein", faktor=0.25, eltern="Fence", dock="AshPillarSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop', 'Foundation']),
    # 03.11. Nachtest Punkt 7 (S7even mit dem Koordinator): Balken 1/2/3 m aus dem Pfosten-Modell, senkrecht oder waagrecht (Andockpunkt bzw. Mausrad).
    # Teilname mit „Pillar“: das Herstellen-Fenster sortiert ihn so zu den Kleinteilen (add_windows.mjs GroupOf). Fundament im Prüffeld egal (unter einen Pfosten an der Fundament-Ecke).
    "beam1": dict(teil="PillarBeam1", de="Balken 1 m", en="Beam 1 m", gruppe="klein", faktor=0.1, eltern="Fence", dock="AshBalken1Socket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop', 'Foundation']),
    "beam2": dict(teil="PillarBeam2", de="Balken 2 m", en="Beam 2 m", gruppe="klein", faktor=0.2, eltern="Fence", dock="AshBalken2Socket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop', 'Foundation']),
    "border": dict(teil="Border", de="Randleiste", en="Edge Trim", gruppe="klein", faktor=0.25, eltern="Fence", dock="AshBorderSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop'], drehen=0),
    "border01": dict(teil="Border1", de="Randleiste 1", en="Edge Trim 1", gruppe="klein", faktor=0.25, eltern="Fence", dock="AshBorderSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop'], drehen=0),
    "border02": dict(teil="Border2", de="Randleiste 2", en="Edge Trim 2", gruppe="klein", faktor=0.25, eltern="Fence", dock="AshBorderSocket", ignoriert=['Wall', 'DoorFrame', 'WindowFrame', 'RoofWall', 'RoofWallTop'], drehen=0),
    "door": dict(teil="Door", de="Tür", en="Door", gruppe="tueren", faktor=1, eltern="Door", dock="DoorSocket", drehen=180),   # 02.11. Handtest: Mausrad und Hammer drehen die Tür samt Rahmen (Tools/setup_tuer_drehen.py)
    "doorarc": dict(teil="DoorArc", de="Bogen-Tür", en="Arched Door", gruppe="tueren", faktor=1, eltern="Door", dock="DoorSocket", drehen=180),
    "window": dict(teil="Window", de="Fenster", en="Window", gruppe="tueren", faktor=0.25, eltern="Window", dock="WindowSocket"),
    "windowl": dict(teil="WindowShutter_L", de="Fensterladen links", en="Window Shutter Left", gruppe="tueren", faktor=0.25, eltern="Base", dock="AshShutterLSocket", halt='Window', bautyp='Window'),
    "windowr": dict(teil="WindowShutter_R", de="Fensterladen rechts", en="Window Shutter Right", gruppe="tueren", faktor=0.25, eltern="Base", dock="AshShutterRSocket", halt='Window', bautyp='Window'),
    "windowlarc": dict(teil="WindowShutterArc_L", de="Bogen-Fensterladen links", en="Arched Window Shutter Left", gruppe="tueren", faktor=0.25, eltern="Base", dock="AshShutterLSocket", halt='Window', bautyp='Window'),
    "windowrarc": dict(teil="WindowShutterArc_R", de="Bogen-Fensterladen rechts", en="Arched Window Shutter Right", gruppe="tueren", faktor=0.25, eltern="Base", dock="AshShutterRSocket", halt='Window', bautyp='Window'),
}
# Heutige ESRPG-Teile, deren Zeilen weiterleben (Teilname = alter Name): Holz Building_Modular_<teil>, Stein Building_Modular_Stone_<teil>
ALT = {"Foundation", "TriangleFoundation", "Ramp", "Wall", "DoorFrame", "WindowFrame", "Fence", "Ceiling", "TriangleCeiling",
       "TriangleWall_Left", "TriangleWall_Right", "Stairs", "Roof"}
# Aufwertkosten Holz -> Stein der alten Teile (DT_Blueprints, unregelmäßige ESRPG-Namen)
ALT_AUFWERT = {"Foundation": "Modular_Stone_Foundation", "TriangleFoundation": "Modular_Stone_Triangle_Foundation", "Ramp": "Modular_Stone_Ramp",
               "Wall": "Modular_Stone_Wall", "DoorFrame": "Modular_Stone_Doorframe", "WindowFrame": "Modular_Stone_Windowframe",
               "Fence": "Modular_Stone_Fence", "Ceiling": "Modular_Stone_Ceiling", "TriangleCeiling": "Modular_Stone_Triangle_Ceiling",
               "Stairs": "Modular_Stone_Stairs", "Roof": "Modular_Stone_Roof", "TriangleWall_Left": "Modular_Stone_Sloped_Wall_Left",
               "TriangleWall_Right": "Modular_Stone_Sloped_Wall_Right"}
GESPERRT = ["Ash_Build_RoofWall", "Ash_Build_TopRoof", "Ash_Build_Stone_RoofWall", "Ash_Build_Stone_TopRoof",
            "Building_Door", "Building_Reinforced_Door", "Building_Window"]
KG = {"Ash_Stick": 0.2, "Ash_Straw": 0.05, "Component_Fiber": 0.01, "Component_Wood": 0.5, "Component_Stone": 0.5,
      "Component_Plank": 0.25, "Component_IronIngot": 1.0}
TUER = {"Holz": {"Component_Wood": 10}, "Stein": {"Component_Plank": 5, "Component_IronIngot": 4}}   # ESRPG Character_Door / Workbench_Reinforced_Door
WAND = {"Prim": {"Ash_Stick": 4, "Ash_Straw": 6, "Component_Fiber": 2},   # Entwurf §1
        "Holz": {"Component_Wood": 4, "Ash_Straw": 1, "Component_Fiber": 1},  # heutige Holzwand (wood_cost)
        "Stein": {"Component_Stone": 4, "Component_Wood": 2, "Ash_Straw": 1}}  # heutige Steinwand (stone_cost)
WAND_KG = 3.0
MAX_STACK = 20
MESH = {
    "border": {"Prim": "SM_Primitive_Border"},
    "border01": {"Stein": "SM_Stone_Border_01"},
    "border02": {"Stein": "SM_Stone_Border_02"},
    "ceiling": {"Prim": "SM_Primitive_Ceiling", "Holz": "SM_Wood_Ceiling", "Stein": "SM_Stone_Ceiling"},
    "ceilingtri": {"Prim": "SM_Primitive_Ceiling_Tri", "Holz": "SM_Wood_Ceiling_Tri", "Stein": "SM_Stone_Ceiling_Tri"},
    "door": {"Prim": "SM_Primitive_Door", "Holz": "SM_Wood_Door", "Stein": "SM_Reinforced_Door"},
    "doorarc": {"Holz": "SM_Wood_Door_Arc", "Stein": "SM_Reinforced_Door_Arc"},
    "doorway": {"Prim": "SM_Primitive_Doorway", "Holz": "SM_Wood_Doorway", "Stein": "SM_Stone_Doorway"},
    "doorwayarc": {"Holz": "SM_Wood_Doorway_Arc", "Stein": "SM_Stone_Doorway_Arc"},
    "fencefoundation": {"Prim": "SM_Primitive_FenceFoundation", "Holz": "SM_Wood_FenceFoundations", "Stein": "SM_Stone_FenceFoundation"},
    "foundation": {"Prim": "SM_Primitive_Foundation", "Holz": "SM_Wood_Foundation", "Stein": "SM_Stone_Foundation"},
    "foundationtri": {"Prim": "SM_Primitive_Foundation_Tri", "Holz": "SM_Wood_Foundation_Tri", "Stein": "SM_Stone_Foundation_Tri"},
    "pillar01": {"Prim": "SM_Primitive_Pillar_01", "Holz": "SM_Wood_Pillar_01", "Stein": "SM_Stone_Pillar_01"},
    "beam1": {"Prim": "SM_Primitive_Pillar_01", "Holz": "SM_Wood_Pillar_01", "Stein": "SM_Stone_Pillar_01"},
    "beam2": {"Prim": "SM_Primitive_Pillar_01", "Holz": "SM_Wood_Pillar_01", "Stein": "SM_Stone_Pillar_01"},
    "railings": {"Prim": "SM_Primitive_Railings", "Holz": "SM_Wood_Railings", "Stein": "SM_Stone_Railings"},
    "railingsv2": {"Prim": "SM_Primitive_Railings_V2"},
    "ramp": {"Prim": "SM_Primitive_Ramp", "Holz": "SM_Wood_Ramp", "Stein": "SM_Stone_Ramp"},
    "rampdouble": {"Prim": "SM_Primitive_Ramp_Double", "Holz": "SM_Wood_Ramp_Double", "Stein": "SM_StoneRamp_Double"},
    "ramphalf": {"Prim": "SM_Primitive_Ramp_Half", "Holz": "SM_Wood_Ramp_Half", "Stein": "SM_StoneRamp_Half"},
    "roof": {"Prim": "SM_Primitive_Roof", "Holz": "SM_Wood_Roof", "Stein": "SM_Stone_Roof"},
    "roofcornerin": {"Prim": "SM_Primitive_RoofCorner_In", "Holz": "SM_Wood_RoofCorner_In", "Stein": "SM_Stone_RoofCorner_In"},
    "roofcornerinv2": {"Prim": "SM_Primitive_RoofCorner_In_V2"},
    "roofcornerout": {"Prim": "SM_Primitive_RoofCorner_Out", "Holz": "SM_Wood_RoofCorner_Out", "Stein": "SM_Stone_RoofCorner_Out"},
    "roofcorneroutv2": {"Prim": "SM_Primitive_RoofCorner_Out_V2"},
    "roofendl": {"Prim": "SM_Primitive_RoofEnd_L", "Holz": "SM_Wood_RoofEnd_L", "Stein": "SM_Stone_Roof_End_L"},
    "roofendr": {"Prim": "SM_Primitive_RoofEnd_R", "Holz": "SM_Wood_RoofEnd_R", "Stein": "SM_Stone_Roof_End_R"},
    "roofoverhang": {"Prim": "SM_Primitive_RoofOverhang", "Holz": "SM_Wood_RoofOverhang", "Stein": "SM_Stone_RoofOverhang"},
    "roofoverhangv2": {"Prim": "SM_Primitive_RoofOverhang_V2"},
    "rooftri": {"Prim": "SM_Primitive_Roof_Tri", "Holz": "SM_Wood_Roof_Tri", "Stein": "SM_Stone_Roof_Tri"},
    "rooftriinv": {"Prim": "SM_Primitive_Roof_Tri_Inv", "Holz": "SM_Wood_Roof_Tri_Inv", "Stein": "SM_Stone_Roof_Tri_Inv"},
    "rooftriinvv2": {"Prim": "SM_Primitive_Roof_Tri_Inv_V2"},
    "rooftriv2": {"Prim": "SM_Primitive_Roof_Tri_V2"},
    "roofv2": {"Prim": "SM_Primitive_Roof_v2"},
    "stairs": {"Prim": "SM_Primitive_Stairs", "Holz": "SM_Wood_Stairs", "Stein": "SM_Stone_Stairs"},
    "stairsdouble": {"Prim": "SM_Primitive_Stairs_Double", "Holz": "SM_Wood_Stairs_Double"},
    "stairshalf": {"Prim": "SM_Primitive_Stairs_Half", "Holz": "SM_Wood_Stairs_Half", "Stein": "SM_Stone_Stairs_Half"},
    "stairslong": {"Stein": "SM_Stone_Stairs_Long"},
    "stairsrailings": {"Prim": "SM_Primitive_StairsRailings", "Holz": "SM_Wood_StairsRailings", "Stein": "SM_Stone_StairsRailings"},
    "stairsrailingsdouble": {"Prim": "SM_Primitive_Stairs_Railings_Double", "Holz": "SM_Wood_StairsRailings_Double"},
    "stairsrailingsdoublev2": {"Prim": "SM_Primitive_Stairs_Railings_Double_V2"},
    "stairsrailingshalf": {"Prim": "SM_Primitive_Stairs_Railings_Half", "Holz": "SM_Wood_StairsRailings_Half", "Stein": "SM_Stone_StairsRailings_Half"},
    "stairsrailingshalfv2": {"Prim": "SM_Primitive_Stairs_Railings_Half_V2"},
    "stairsrailingslong": {"Stein": "SM_Stone_StairsRailings_Long"},
    "wall": {"Prim": "SM_Primitive_Wall", "Holz": "SM_Wood_Wall", "Stein": "SM_Stone_Wall"},
    "walltril": {"Prim": "SM_Primitive_Wall_Tri_L", "Holz": "SM_Wood_Wall_Tri_L", "Stein": "SM_Wall_Tri_L"},
    "walltrir": {"Prim": "SM_Primitive_Wall_Tri_R", "Holz": "SM_Wood_Wall_Tri_R", "Stein": "SM_Wall_Tri_R"},
    "wallv2": {"Prim": "SM_Primitive_Wall_V2"},
    "wallwindow": {"Prim": "SM_Primitive_WallWindow", "Holz": "SM_Wood_WallWindow", "Stein": "SM_Stone_WallWindow"},
    "wallwindowarc": {"Holz": "SM_Wood_WallWindow_Arc", "Stein": "SM_Stone_WallWindow_Arc"},
    "wallwindowlarge": {"Holz": "SM_Wood_WallWindowLarge"},
    "wallwindowv2": {"Prim": "SM_Primitive_WallWindow_V2"},
    "window": {"Prim": "SM_Primitive_Window", "Stein": "SM_Reinforced_Window"},
    "windowl": {"Holz": "SM_Wood_Window_L"},
    "windowlarc": {"Stein": "SM_Reinforced_Window_L_Arc"},
    "windowr": {"Holz": "SM_Wood_Window_R"},
    "windowrarc": {"Stein": "SM_Reinforced_Window_R_Arc"},
}
# Vorab-Prüfung 28.10. (docs/analysis/2026-10-28-bauteile-vorabpruefung.md (b)): Ziel-Form -> {Dockname: [(x, y, z, gier), …]}
ANDOCK = {
    'foundation': {'AshPillarSocket': [(150, 150, 85, 0), (150, -150, 85, 0), (-150, 150, 85, 0), (-150, -150, 85, 0)], 'AshBorderSocket': [(-150, 200, 35, 90), (200, 150, 35, 0), (150, -200, 35, -90), (-200, -150, 35, 180)],
                   # 28.10. Handtest „Treppe außen ans Fundament“: Mitte wie ESRPG-StairsSocket, dazu je Seite ein Feld davor, Treppe steigt zum Fundament
                   # (oberes Ende bei −x); oben bündig mit der Fundament-Oberkante: ganze Treppe 300 tiefer, halbe 150 tiefer als die Mitte
                   'AshStairsSocket': [(0, 0, 245, 0), (300, 0, -55, 0), (-300, 0, -55, 180), (0, 300, -55, 90), (0, -300, -55, -90)],
                   'AshStairsHalfSocket': [(0, 0, 245, 0), (300, 0, 95, 0), (-300, 0, 95, 180), (0, 300, 95, 90), (0, -300, 95, -90)]},
    'foundationtri': {'AshPillarSocket': [(0, -173.2, 85, 0), (150, 86.6, 85, 0), (-150, 86.6, 85, 0)], 'AshBorderSocket': [(-150, 136.6, 35, 90), (193.3, 61.6, 35, -30), (-43.3, -198.2, 35, 210)],
                      # 28.10. Handtest „Treppe snappt nicht an den Dreiecksfundamenten“: je Seite ein Feld davor (Kante 86,6 + 150 von der Mitte),
                      # Gier = Richtung nach außen, Höhen wie am Fundament; innen keine Treppe (300er-Treppe passt nicht ins Dreieck)
                      'AshStairsSocket': [(0, 236.6, -55, 90), (204.9, -118.3, -55, -30), (-204.9, -118.3, -55, 210)],
                      'AshStairsHalfSocket': [(0, 236.6, 95, 90), (204.9, -118.3, 95, -30), (-204.9, -118.3, 95, 210)]},
    'ceiling': {'AshPillarSocket': [(150, 150, 0, 0), (150, -150, 0, 0), (-150, 150, 0, 0), (-150, -150, 0, 0)],
                # Punkt 1 wie ESRPG-StairsSocket der Decke. 02.11. Handtest „Treppe von der Decke nach unten“: je Seite ein Feld davor, oberes Ende zeigt zur Decke und liegt bündig mit ihr
                # (Decke 140 über der Mitte der ganzen, langen und doppelten Treppe, 10 unter der Mitte der halben). Wahl des Punkts beim Zielen: Tools/setup_treppe_decke.py
                # −143 statt −140: Ohne die 3 cm läge jede Treppe, auf der eine Decke an ihrem CeilingSocket ruht, zugleich im Hängepunkt dieser Decke, und allein die Lage entscheidet über die Stütze (Spiel 1 und 2 cm):
                # Beide hielten sich nach dem Abriss von Fundament oder Wand gegenseitig in der Luft. Die halbe Treppe hat keinen CeilingSocket.
                'AshStairsSocket': [(0, 0, 160, 0), (300, 0, -143, 0), (-300, 0, -143, 180), (0, 300, -143, 90), (0, -300, -143, -90)],
                'AshStairsHalfSocket': [(0, 0, 160, 0), (300, 0, 10, 0), (-300, 0, 10, 180), (0, 300, 10, 90), (0, -300, 10, -90)],
                'StairsSocket': [(300, 0, -143, 0), (-300, 0, -143, 180), (0, 300, -143, 90), (0, -300, -143, -90)]},
    'ceilingtri': {'AshPillarSocket': [(0, -173.2, 0, 0), (150, 86.6, 0, 0), (-150, 86.6, 0, 0)],
                   'AshStairsSocket': [(0, 236.6, -143, 90), (204.9, -118.3, -143, -30), (-204.9, -118.3, -143, 210)],
                   'AshStairsHalfSocket': [(0, 236.6, 10, 90), (204.9, -118.3, 10, -30), (-204.9, -118.3, 10, 210)],
                   'StairsSocket': [(0, 236.6, -143, 90), (204.9, -118.3, -143, -30), (-204.9, -118.3, -143, 210)]},
    'pillar01': {'AshPillarSocket': [(0, 0, 300, 0)],   # 03.11. zweiter Nachtest: Kopfbänder gestrichen (S7even)
                 'CeilingSocket': [(150, 150, 300, 0), (150, -150, 300, 0), (-150, 150, 300, 0), (-150, -150, 300, 0)]},
    'wall': {'AshRoofOverhangSocket': [(150, 0, 150, -90), (-150, 0, 150, 90)]},
    'wallv2': {'AshRoofOverhangSocket': [(150, 0, 150, -90), (-150, 0, 150, 90)]},
    'wallwindow': {'AshRoofOverhangSocket': [(150, 0, 150, -90), (-150, 0, 150, 90)], 'AshShutterLSocket': [(24, 6, 2, -90)], 'AshShutterRSocket': [(-24, 6, 2, -90)]},
    'wallwindowv2': {'AshRoofOverhangSocket': [(150, 0, 150, -90), (-150, 0, 150, 90)], 'AshShutterLSocket': [(24, 6, 2, -90)], 'AshShutterRSocket': [(-24, 6, 2, -90)]},
    'wallwindowlarge': {'AshRoofOverhangSocket': [(150, 0, 150, -90), (-150, 0, 150, 90)], 'AshShutterLSocket': [(50, 8, -2, -90)], 'AshShutterRSocket': [(-50, 8, -2, -90)]},
    'wallwindowarc': {'AshRoofOverhangSocket': [(150, 0, 150, -90), (-150, 0, 150, 90)], 'AshShutterLSocket': [(42, 4.5, 24, -90)], 'AshShutterRSocket': [(-42, 4.5, 24, -90)]},
    'doorway': {'AshRoofOverhangSocket': [(150, 0, 150, -90), (-150, 0, 150, 90)]},
    'doorwayarc': {'AshRoofOverhangSocket': [(150, 0, 150, -90), (-150, 0, 150, 90)]},
    'fencefoundation': {'AshRoofOverhangSocket': [(150, 0, 150, -90), (-150, 0, 150, 90)]},
    # 01.11. Handtest „Dach die Schräge hinauf“: ESRPG kennt nur die Nachbarn seitlich (RoofSocket1/2); 3/4 = nächstes Feld hinauf (−x, +z) und hinunter
    'roof': {'AshRoofEndLSocket': [(150, 150, -150, 0)], 'AshRoofEndRSocket': [(150, -150, -150, 0)], 'AshRoofCornerSocket': [(0, 300, 0, -90), (0, -300, 0, 0)],
             'RoofSocket': [(0, 300, 0, 0), (0, -300, 0, 0), (-300, 0, 300, 0), (300, 0, -300, 0)]},
    'roofv2': {'AshRoofEndLSocket': [(150, 150, -150, 0)], 'AshRoofEndRSocket': [(150, -150, -150, 0)], 'AshRoofCornerSocket': [(0, 300, 0, -90), (0, -300, 0, 0)],
               'RoofSocket': [(0, 300, 0, 0), (0, -300, 0, 0), (-300, 0, 300, 0), (300, 0, -300, 0)]},
    # 02.11. Handtest „Treppe von einer Treppe nach unten“: Andockpunkte am unteren Ende (Treppe läuft zu +x nach unten, Fuß 160 unter der Mitte, 150 oder 450 davor). 3 cm höher als bündig (−297, −147):
    # Sonst läge die Treppe auf dem Nachbarfundament zugleich im Fuß der Treppe auf der Decke darüber und hielte sich nach dem Abriss selbst. Höher statt tiefer, damit die Stufe zur nächsten Lauframpe unter den 40 cm am Boden bleibt.
    'stairs': {'AshStairsRailingSocket': [(-150, 150, 140, 0), (-150, -150, 140, 0)],
               'CeilingSocket': [(-300, 0, 140, 0), (0, 300, 140, 0), (0, -300, 140, 0), (300, 0, 140, 0)],
               'AshStairsSocket': [(300, 0, -297, 0)], 'AshStairsHalfSocket': [(300, 0, -147, 0)], 'StairsSocket': [(300, 0, -297, 0)]},
    'stairsdouble': {'AshStairsRailingSocket': [(-150, 150, 140, 0), (-150, -150, 140, 0)],
                     'CeilingSocket': [(-300, 0, 140, 0), (0, 300, 140, 0), (0, -300, 140, 0), (300, 300, 140, 0), (300, -300, 140, 0), (600, 0, 140, 0)],
                     'AshStairsSocket': [(600, 0, -297, 0)], 'AshStairsHalfSocket': [(600, 0, -147, 0)], 'StairsSocket': [(600, 0, -297, 0)]},
    'stairslong': {'AshStairsRailingSocket': [(-150, 150, 140, 0), (-150, -150, 140, 0)],
                     'CeilingSocket': [(-300, 0, 140, 0), (0, 300, 140, 0), (0, -300, 140, 0), (300, 300, 140, 0), (300, -300, 140, 0), (600, 0, 140, 0)],
                     'AshStairsSocket': [(600, 0, -297, 0)], 'AshStairsHalfSocket': [(600, 0, -147, 0)], 'StairsSocket': [(600, 0, -297, 0)]},
    'stairshalf': {'AshStairsRailingSocket': [(-150, 150, -10, 0), (-150, -150, -10, 0)],
                   'AshStairsSocket': [(300, 0, -297, 0)], 'AshStairsHalfSocket': [(300, 0, -147, 0)], 'StairsSocket': [(300, 0, -297, 0)]},
}
# 03.11. Handtest Punkt 2 („snappt nicht übereinander“): Andockpunkte am oberen Ende jeder Treppe, die nächste Treppe steigt weiter (oberes Ende 140, halb −10, Fuß 160 unter der Mitte).
# 3 cm höher als bündig, Gegenstück zu den Fußpunkten (−297): sonst hielten sich zwei Treppen gegenseitig. Lange Treppe als Kind 450 statt 150 vom Fuß zur Mitte.
for _f, _oben in (('stairs', 140), ('stairsdouble', 140), ('stairslong', 140), ('stairshalf', -10)):
    ANDOCK[_f]['AshStairsSocket'].append((-300, 0, _oben + 163, 0))
    ANDOCK[_f]['AshStairsHalfSocket'].append((-300, 0, _oben + 163, 0))
    ANDOCK[_f]['StairsSocket'].append((-600, 0, _oben + 163, 0))
# 03.11. Handtest Punkt 4: Dachüberstand auch unter der Dachecke außen, an ihren zwei Traufen (+x wie am Dach, −y). Halt über AshUeberstandHalter (Tools/setup_dach_andock.py)
for _f in ('roofcornerout', 'roofcorneroutv2'):
    ANDOCK[_f] = {'AshRoofOverhangSocket': [(150, 150, -150, 0), (150, -150, -150, -90)]}
# 03.11. Handtest Punkt 15: Wand auch unter einer Wand, 3 cm tiefer als das Raster (sonst hielten sich zwei Wände gegenseitig).
# Punkt 16: Rampe an allen vier Seiten der Wandoberkante, an allen Seiten von Decke und Dreieck-Decke (oberes Ende bündig, Rampen-Mitte 85 unter dem oberen Ende)
# und oben an jeder Rampe (die nächste ganze Rampe steigt weiter; Wood-Rampe fällt 311 auf 300)
for _f in ('wall', 'wallv2', 'wallwindow', 'wallwindowv2', 'wallwindowlarge', 'wallwindowarc', 'doorway', 'doorwayarc', 'fencefoundation'):
    ANDOCK.setdefault(_f, {})['WallSocket'] = [(0, 0, -303, 0)]
    ANDOCK[_f]['RampSocket'] = [(0, 150, 65, 0), (0, -150, 65, 180)]   # beide Seiten der Wand; an den Wandenden läge die Rampe in der Wand
ANDOCK['ceiling']['RampSocket'] = [(0, 300, -85, 0), (0, -300, -85, 180), (300, 0, -85, -90), (-300, 0, -85, 90)]
ANDOCK['ceilingtri']['RampSocket'] = [(0, 236.6, -85, 0), (204.9, -118.3, -85, -120), (-204.9, -118.3, -85, 120)]
for _f in ('ramp', 'ramphalf', 'rampdouble'):
    ANDOCK[_f] = {'RampSocket': [(0, -300, 311, 0)]}
# 03.11. Nachtest Punkt 7: Pfosten, Kopfband, Balken. Ein Balken liegt wie ein Pfosten (Fuß im Ursprung, Länge nach +z); waagrecht = Neigung −90 (5. Wert).
# Je Kind-Andockart (Pfosten und die drei Balken) ein Punkt am oberen Ende (geht in gleicher Lage weiter, senkrecht wie waagrecht) und einer darunter (3 cm Luft gegen Kreise).
# Waagrecht am Pfostenkopf in vier Richtungen (5 cm zur Seite, sonst gewinnt bei Gleichstand der erste), Oberkante bündig mit dem Pfostenkopf.
BALKEN_LAENGE = {'AshPillarSocket': 300, 'AshBalken1Socket': 100, 'AshBalken2Socket': 200}   # 03.11.: 3-m-Balken gestrichen, das ist der Pfeiler
_SEITEN = ((5, 0, 0), (0, 5, 90), (-5, 0, 180), (0, -5, -90))
for _f, _l in (('pillar01', 300), ('beam1', 100), ('beam2', 200)):   # 03.11.: Kopfbänder, Pfeiler Variante 2 und 3-m-Balken gestrichen (S7even)
    _a = ANDOCK.setdefault(_f, {})
    for _d, _k in BALKEN_LAENGE.items():
        _a.setdefault(_d, [])
        if (0, 0, _l, 0) not in _a[_d]:
            _a[_d].append((0, 0, _l, 0))
        _a[_d].append((0, 0, -_k - 3, 0))
        if _f == 'pillar01':   # Kopf nur am Pfeiler; Fuß-Punkte gestrichen (03.11. abends, S7even: zu viele Punkte, nicht nach außen auf den Boden)
            _a[_d] += [(x, y, _l - 24, g, -90) for x, y, g in _SEITEN]
# 03.11. Nachtest Pfosten Punkt 3: Balken rasten, wo der Pfeiler rastet (Ecken von Fundament und Decke); an der Fundamentkante waagrecht seit Karte s7 nicht mehr,
# von jeder Ecke die beiden Kanten entlang (Mitte 24 über der Unterkante, 5 cm von der Ecke, sonst gewinnt bei Gleichstand der erste). An Wänden senkrecht auf beiden Enden der Oberkante
# und waagrecht auf der Oberkante liegend, senkrecht als Stütze an der Wandfläche (Enden und Mitte, beide Seiten). Gilt für Pfeiler und Balken; Fundament stört den Balken nicht (Bautyp ignoriert), Gelände erlaubt (AshPlatzGelaende).
for _f in ('foundation', 'foundationtri', 'ceiling', 'ceilingtri'):
    for _d in BALKEN_LAENGE:
        if _d != 'AshPillarSocket':
            ANDOCK[_f][_d] = list(ANDOCK[_f]['AshPillarSocket'])
# 03.11. Karte s7 (S7even: zu viele): waagrechte Punkte an den Fundamentkanten wieder gestrichen, die senkrechten an den Ecken bleiben
for _f in ('wall', 'wallv2', 'wallwindow', 'wallwindowv2', 'wallwindowlarge', 'wallwindowarc', 'doorway', 'doorwayarc', 'fencefoundation'):
    for _d in BALKEN_LAENGE:
        # 03.11. nachts (S7even): Stütze nur an den Rändern in der Wandebene (wie an der Fundament-Ecke), Oberkante nur ein Startpunkt am Ende (zwei Startpunkte von beiden Enden trafen sich nicht im Raster)
        ANDOCK[_f][_d] = [(150, 0, 150, 0), (-150, 0, 150, 0), (-150, 0, 174, 0, -90), (150, 0, -150, 0), (-150, 0, -150, 0)]
# 03.11. Nachtest: Wand an Wand seitlich (Wand liegt längs x), 3 cm höher als bündig gegen Kreise; Dachecke an der Wand wie ein Dach (RoofSocket der Wand),
# an der Decke wie ein Dach auf der Decke; das Mausrad dreht sie dort (AshEckeDrehen, Tools/setup_dach_andock.py).
for _f in ('wall', 'wallv2', 'wallwindow', 'wallwindowv2', 'wallwindowlarge', 'wallwindowarc', 'doorway', 'doorwayarc', 'fencefoundation'):
    ANDOCK[_f]['WallSocket'] += [(300, 0, 3, 0), (-300, 0, 3, 0)]
    ANDOCK[_f]['AshRoofCornerSocket'] = [(0, -150, 300, 90), (0, 150, 300, -90)]
ANDOCK['ceiling']['AshRoofCornerSocket'] = [(0, 0, 150, 0)]
# Rampe auf Fundament und Decke (steigt zum nächsten Geschoss, Fuß auf der Fläche; Mausrad dreht, AshRampeDrehen). Oberkante Fundament 85, Decke 3.
# Laufflächen gemessen: ganze Rampe oben 92, Fuß 219 unter der Mitte; halbe oben 96, Fuß 70 darunter. Halbe Rampe eigene Andockart (oben bündig wie die ganze, auf der Fläche niedriger).
ANDOCK.setdefault('foundation', {})['RampSocket'] = [(0, 300, 0, 0), (-300, 0, 0, 90), (0, -300, 0, 180), (300, 0, 0, -90), (0, 0, 85 + 219, 0)]   # die ersten vier sind die geerbten ESRPG-Bauteile RampSocket1–4 (gleiche Namen)
ANDOCK['ceiling']['RampSocket'].append((0, 0, 3 + 219, 0))
ANDOCK['foundation']['AshRampHalfSocket'] = [(0, 300, -4, 0), (-300, 0, -4, 90), (0, -300, -4, 180), (300, 0, -4, -90), (0, 0, 85 + 70, 0)]   # Kanten wie ESRPG-RampSocket
ANDOCK['ceiling']['AshRampHalfSocket'] = [(x, y, -89, g) for x, y, _, g in ANDOCK['ceiling']['RampSocket'][:4]] + [(0, 0, 3 + 70, 0)]
ANDOCK['ceilingtri']['AshRampHalfSocket'] = [(x, y, -89, g) for x, y, _, g in ANDOCK['ceilingtri']['RampSocket']]
for _f in ('wall', 'wallv2', 'wallwindow', 'wallwindowv2', 'wallwindowlarge', 'wallwindowarc', 'doorway', 'doorwayarc', 'fencefoundation'):
    ANDOCK[_f]['AshRampHalfSocket'] = [(0, 150, 61, 0), (0, -150, 61, 180)]
ANDOCK['ramp']['AshRampHalfSocket'] = [(0, -300, 92 + 70, 0)]
for _f in ('ramphalf', 'rampdouble'):
    ANDOCK[_f] = {'RampSocket': [(0, -300, 96 + 219, 0)], 'AshRampHalfSocket': [(0, -300, 96 + 70, 0)]}
# 28.10. Handtest (S7even: Decke an Pfeiler und Treppe): Pfeiler tragen oben vier Deckenfelder (Spitze = Deckenhöhe 300), Treppen tragen die
# Deckenfelder rund um ihr oberes Geschoss (Decke 140 über der Treppenmitte, oberes Ende bei −x). Beides sind Halter, die keine Decke sind.
# Stützbereich der Ash-Decke (S7even: „geradeaus 2 Felder, schräg 1“): Mitte zu Mitte höchstens so weit von einer Decke mit eigenem
# Halter (Wand, Pfeiler, Treppe); (2,0) = 600 ja, (1,1) = 424 ja, (2,1) = 671 nein. Logik: Tools/setup_decke_stuetze.py
DECKE_STUETZBEREICH = 610.0
# Baukollision (Mitte, Ausdehnung) der neuen Kleinteile, aus den Modellmaßen gerechnet (Kern 80 %); übrige Formen erben ESRPG
KOLLISION = {
    'stairsrailings': ((158.3, 0.2, -83.4), (127.4, 10.9, 170.5)),
    'stairsrailingshalf': ((148.2, 0.2, -13.9), (125.6, 10.9, 106.6)),
    'stairsrailingshalfv2': ((148.2, 0.2, -13.9), (125.6, 10.9, 106.6)),
    'stairsrailingsdouble': ((298.2, 0.2, -88.9), (245.6, 10.9, 166.6)),
    'stairsrailingsdoublev2': ((298.2, 0.2, -88.9), (245.6, 10.9, 166.6)),
    'stairsrailingslong': ((296.4, 0.9, -87.0), (245.6, 15.0, 164.3)),
    # 03.11. nachts (S7even: zweite Dachecke neben einer ersten rot): Prüffeld mittig, halbe Breite 100: das Modell ragt bis 196 cm aus der Mitte in die Nachbarzelle, das Feld der nächsten Ecke darf es nicht treffen
    'roofcornerin': ((0, 0, 7.9), (100, 100, 128.4)),
    'roofcornerinv2': ((0, 0, 7.9), (100, 100, 128.4)),
    'roofcornerout': ((0, 0, -7.4), (100, 100, 137.3)),
    'roofcorneroutv2': ((0, 0, -7.4), (100, 100, 137.3)),
    # 01.11. Handtest „Dachende am oberen Dach“: Prüffeld über das ganze Stück traf die Dächer und Dachenden in der Schräge -> nur noch die Mitte des Stücks
    'roofendl': ((-122.6, 45.1, 136.1), (60.0, 20.0, 60.0)),
    'roofendr': ((-127.2, -42.0, 135.4), (60.0, 20.0, 60.0)),
    # 01.11. Handtest: ESRPG-Prüffeld (130 zur Seite) traf den Pfeiler auf der Fundament-Ecke (Modell ragt 28 ins Feld)
    'railings': ((0, 0, -100), (120, 5, 30)),
    'railingsv2': ((0, 0, -100), (120, 5, 30)),
    'roofoverhang': ((39.0, -154.2, -15.3), (38.2, 135.4, 26.6)),
    'roofoverhangv2': ((39.0, -154.2, -15.3), (38.2, 135.4, 26.6)),
    # 01.11. Handtest „Pfeiler neben Geländer“: Geländer reichen bis an die Fundament-Ecke und 127 hoch -> Prüffeld erst darüber (150–272, oben wie ESRPG,
    # höher träfe es die Traufe eines Dachs); so sperrt ein zweiter Pfeiler auf derselben Ecke weiterhin. Grenze: Truhe, Bett, Lagerfeuer und Treppenfuß sperren nicht mehr
    # 01.11. Handtest „Dach die Schräge hinunter“: ESRPG-Prüffeld (180 entlang der Schräge) traf die dicke Wand unter dem oberen Dach
    'roof': ((0, 0, 0), (130, 135, 10)),
    'roofv2': ((0, 0, 0), (130, 135, 10)),
    'pillar01': ((1.2, -0.2, 202.5), (19.9, 19.4, 52.5)),   # 03.11. Karte s7: endet bei 255 statt 272, waagrecht von Kopf zu Kopf traf es sonst den Gegenpfosten (Stein ab 268)
    # 03.11. Nachtest Punkt 7 („nur ein Brace je Pfosten“): Prüffeld beginnt erst außerhalb des Pfostens (25 cm), sonst trafen sich die Felder zweier Kopfbänder im Pfosten
    # Balken: schmal längs der Achse, frei bis 30 cm von beiden Enden (Halter am Fuß, Gegenpfosten am Ende)
    # 03.11. Nachtest Punkt 16: halbe Rampe (Lauffläche −70 bis 96): Prüffeld über dem Fuß, sonst traf es das Fundament, auf dem sie steht
    'ramphalf': ((0, 0, 15), (130, 130, 60)),
    'beam1': ((0, 0, 42.5), (8, 8, 12.5)),   # 03.11. Karte s7: endet 45 cm vor dem Ende (Stein-Gegenpfosten ist 32 cm dick)
    'beam2': ((0, 0, 92.5), (8, 8, 62.5)),
    'border': ((-24.5, -149.6, 23.1), (19.0, 122.6, 22.2)),
    'border01': ((-25.2, -149.2, 25.6), (28.0, 120.7, 26.4)),
    'border02': ((-25.1, -183.1, 25.1), (28.0, 147.4, 26.0)),
    'windowl': ((-6.1, -23.6, -0.2), (8.2, 20.9, 49.2)),
    'windowr': ((-6.2, 23.6, 0.0), (8.3, 20.9, 49.1)),
    'windowlarc': ((-6.7, -19.7, 8.8), (7.7, 17.2, 26.5)),
    'windowrarc': ((-6.7, 19.7, 8.8), (7.7, 17.2, 26.5)),
}
# 28.10. Handtest (Wand an Wand nicht setzbar): House-Forge-Wände sind bis 47 cm dick und ragen unten bis 62 cm über ihr Feld –
# das geerbte ESRPG-Prüffeld (130, 5, 130) traf an jeder Ecke und beim Stapeln die Nachbarwand. Halbe Länge < 150 − 47, halbe Höhe < 150 − 62.
for _f in ('wall', 'wallv2', 'wallwindow', 'wallwindowv2', 'wallwindowlarge', 'wallwindowarc', 'doorway', 'doorwayarc', 'walltril', 'walltrir', 'fencefoundation'):
    KOLLISION[_f] = ((0, 0, 0), (95, 5, 80))
# 28.10. Handtest (Treppe im Haus gesperrt): geerbtes Prüffeld 135 × 135 traf die Wände am Feldrand; zur Seite < 150 − 47.
# Höhe bleibt wie ESRPG (reicht in eine Decke darüber: Treppe nur unter einem freien Deckenfeld).
for _f in ('stairs', 'stairshalf', 'stairsdouble', 'stairslong'):
    KOLLISION[_f] = ((0, 0, 0), (95, 95, 145))
STUETZE = {}    # Form -> [(x, y, z), …] der SupportChecker; alle Formen erben die ESRPG-Stützen (Vorab 28.10.)


def _rampe(x0, z0, x1, z1, breite=145.0, dicke=10.0):
    # unsichtbare Lauf-Kiste, deren Oberseite von (x0, z0) nach (x1, z1) läuft: (Mitte, halbe Maße, Neigung)
    p = math.atan2(z1 - z0, x1 - x0)
    mx, mz = (x0 + x1) / 2 - dicke * -math.sin(p), (z0 + z1) / 2 - dicke * math.cos(p)
    return ((round(mx, 1), 0.0, round(mz, 1)), (round(math.hypot(x1 - x0, z1 - z0) / 2, 1), breite, dicke), round(math.degrees(p), 2))


# 28.10. Handtest „kann nicht ins Haus laufen“: Kollision der House-Forge-Treppe ist eine 45°-Schräge, die Figur läuft nur bis 44,8°.
# Modell lässt die Figur durch (Pawn ignoriert), die Lauf-Kiste trägt sie: oben bündig an der Treppenkante (Holz 144 über der Mitte),
# unten 40 cm über dem Boden (Treppe innen steht 156 über dem Boden) → knapp 41°. Gilt nur für die ganze Treppe (die anderen sind flacher).
# 03.11. Handtest Punkt 2 („treppenübergänge nicht hoch laufen“): unten 151 statt 116 unter der Mitte, knapp 44,5 Grad. Am Fuß einer Treppe schließt die nächste Rampe fast ohne Absatz an (2 cm statt 37), am Boden bleiben 5 cm.
LAUFRAMPE = {'stairs': [_rampe(-150, 144, 150, -151)]}
# 03.11. Nachtest Punkt 16 („normale Rampe lässt sich nicht hochlaufen“): ganze Rampe 311 auf 300 = 46°; Kiste 44,5° längs y (Rampe steigt nach −y), 23 cm über den Fuß hinaus.
_c, _e, _n = _rampe(-150, 92, 173, -219)
LAUFRAMPE['ramp'] = [((0.0, _c[0], _c[2]), _e, _n, 90.0)]
# 01.11. S7even: Läden mit E (Entwurf docs/superpowers/specs/2026-11-01-fensterlaeden-mit-e-design.md). griff = unsichtbare Kiste für den E-Strahl (Mitte, halbe Maße):
# y, z wie der Laden, x quer zur Wand über die Wandhüllen hinaus (bis 44 cm, Wandmitte liegt bei x = 6). weg = Schwenkwinkel nach außen (Wand +y).
# spiegeln: Winkel kehrt sich um, wenn das Modell um 180 Grad korrigiert ist (Stroh-Fenster, Angel auf der anderen Seite als Stein).
LADEN = {'window': dict(griff=((6, -23.7, -5.8), (50, 35, 67.6)), weg=-100, spiegeln=True),   # y, z umfassen Stroh und Stein
         'windowl': dict(griff=((6, -23.7, -0.2), (50, 26.2, 61.5)), weg=-100),
         'windowr': dict(griff=((6, 23.6, 0.0), (50, 26.2, 61.4)), weg=100),
         'windowlarc': dict(griff=((6, -19.7, 8.8), (50, 21.5, 33.2)), weg=-100),
         'windowrarc': dict(griff=((6, 19.7, 8.8), (50, 21.5, 33.2)), weg=100)}
# geerbte Komponenten verschieben: Form -> {Bauteil: (x, y, z, gier oder None)}
# 02.11. Handtest „Tür falsch herum“: alle Wandsockel (Fundament, Decke) setzen die Wandfamilie mit +y nach außen, in den Fertighäusern zeigt die Türseite des Rahmens nach innen. Rahmen-Modell und Tür-Angel darum um 180 Grad um die Mitte gedreht (Tür öffnet nach innen);
# die Zeitleiste setzt DoorAxis fest auf 180 bis 80, also dreht DoorSocket die Tür zurück.
VERSCHIEBEN = {'doorway': {'DoorAxis': (-53, -8, -34, None), 'DoorSocket': (0, 0, 0, 180)}, 'doorwayarc': {'DoorAxis': (-53, -8, -34, None), 'DoorSocket': (0, 0, 0, 180)}, 'wallwindow': {'WindowSocket': (24, 7, 3, -90)}, 'wallwindowv2': {'WindowSocket': (24, 7, 3, -90)}, 'ceiling': {'FloorSocket': (0, 0, 3, None)}}
# Bautyp-Quellen: Name -> ESRPG-Klasse, deren BuildingType gemeint ist (Python sieht E_BuildingType nicht unter Namen)
# 02.11. Prüfung formen: ESRPG findet beim Abriss die Nachbarn nur über eine Box um die Grenzen des Halters (GetSnappedObjects). Hat das Modell darin keine Fläche, wird das Teil nicht neu geprüft und bleibt schwebend stehen.
# Darum eine unsichtbare Box, Lage und halbe Maße im Teil: Überstand an der Wandoberkante (nur das Stroh-Modell liegt daneben), lange Treppen über der Oberkante des Halters (Fundament 156 unter dem Andockpunkt, Decke 150).
NACHBARBOX = {"roofoverhang": ((0, -150, -20), (20, 120, 15)), "stairsdouble": ((0, 0, -170), (20, 20, 40)), "stairslong": ((0, 0, -170), (20, 20, 40))}
# 03.11. Nachtest Pfosten: Stein-Pfeiler auf einem Ende der Stein-Wand fand die Wand nicht als Nachbarn (Modell-Oberkante dort niedriger) -> Streifen entlang der Oberkante bis über beide Enden
for _f in ('wall', 'wallv2', 'wallwindow', 'wallwindowv2', 'wallwindowlarge', 'wallwindowarc', 'doorway', 'doorwayarc', 'fencefoundation'):
    NACHBARBOX[_f] = ((0, 0, 0), (155, 32, 155))   # 03.11. abends: ganze Wand und so breit, dass auch die Stützen an der Wandfläche (50 cm neben der Mitte) die Wand finden
TYP_QUELLE = {"Wall": "Modular/BP_Building_Wall", "DoorFrame": "Modular/BP_Building_DoorFrame", "WindowFrame": "Modular/BP_Building_WindowFrame",
              "RoofWall": "Modular/BP_Building_RoofWall_Left", "RoofWallTop": "Modular/BP_Building_RoofWall_Top", "Ceiling": "Modular/BP_Building_Ceiling",
              "CeilingTri": "Modular/BP_Building_Ceiling_Triangle", "Roof": "Modular/BP_Building_Roof", "Window": "Placeable/BP_Building_Window",
              "Stairs": "Modular/BP_Building_Stairs", "Fence": "Modular/BP_Building_Fence",
              "Foundation": "Modular/BP_Building_Foundation"}


def teile():
    return [(f, s) for f in FORMEN for s in STUFEN if s in MESH[f]]


def _teil(form):
    return FORMEN[form]["teil"]


def gegenstand(form, stufe):
    return {"Prim": "Ash_Build_Prim_", "Holz": "Ash_Build_", "Stein": "Ash_Build_Stone_"}[stufe] + _teil(form)


def bauzeile(form, stufe):
    t = _teil(form)
    if t in ALT and stufe != "Prim":
        return ("Building_Modular_" if stufe == "Holz" else "Building_Modular_Stone_") + t
    return f"Building_Ash_{stufe}_{t}"


def rezept(form, stufe):
    return "Ash_Recipe_" + gegenstand(form, stufe)[len("Ash_"):]


def klasse(form):
    return f"{KLASSEN}BP_AshBuild_{_teil(form)}"


def modell(form, stufe):
    return f"{V}{ORDNER[stufe]}/{MESH[form][stufe]}"


def _basis(form):
    return form[:-2] if form.endswith("v2") else form


def naechste(form, stufe):
    for s in STUFEN[STUFEN.index(stufe) + 1:]:
        for f in (form, _basis(form)):
            if s in MESH.get(f, {}):
                return (f, s)
    return None


def aufwertzeile(form, stufe):
    z = naechste(form, stufe)
    if not z:
        return None
    if stufe == "Holz" and _teil(form) in ALT and z == (form, "Stein"):
        return ALT_AUFWERT[_teil(form)]
    return f"Ash_Upgrade_{stufe}_{_teil(form)}"


def _rund(x):
    return max(1, math.ceil(x - 1e-9))


def kosten(form, stufe):
    fo = FORMEN[form]
    if fo["eltern"] == "Door" and stufe != "Prim":
        return dict(TUER[stufe])
    k = {i: _rund(n * fo["faktor"]) for i, n in WAND[stufe].items()}   # Entwurf §2: Wand der Stufe x Faktor, je Zutat mindestens 1
    if fo["eltern"] == "Door":
        k["Component_Fiber"] += 2
    return k


def aufwertkosten(form, stufe):
    z = naechste(form, stufe)
    if not z:
        return {}
    alt, neu = kosten(form, stufe), kosten(*z)
    return {i: n - alt.get(i, 0) for i, n in neu.items() if n - alt.get(i, 0) > 0}


def _roh(k):
    return sum(KG[i] * n for i, n in k.items())


def gewicht(form, stufe):
    return round(_roh(kosten(form, stufe)) * WAND_KG / _roh(kosten("wall", "Holz")), 1)


def haltbarkeit(form, stufe):
    e = FORMEN[form].get("halt", FORMEN[form]["eltern"])   # halt: Bautyp für die Haltbarkeit, falls die Elternklasse wechseln muss
    h = HALTBAR[e]
    return {"Prim": h // 2, "Holz": h, "Stein": STEIN_HALTBAR.get(e, 2 * h)}[stufe]


def name(form, stufe, sprache="de"):
    n, p = FORMEN[form][sprache], PREFIX[sprache][stufe]
    if n.startswith(p):   # „Strohbüschel“ trägt die Stufe schon (vorher „Stroh-Strohbüschel“, Prüfung Texte 28.10.)
        return n
    return f"{p}-{n}" if sprache == "de" else f"{p} {n}"


def liste(stufe):
    return {"Prim": "Character", "Stein": "MasonBench"}.get(stufe, "Workbench")   # Steinbau an der Steinmetzbank (S7even 29.10.)


def gruppe_rezept(stufe):
    return "g06" if stufe == "Stein" else "g04"


# Vorab-Prüfung 28.10. (b): HF-Drehpunkt an der Rasterecke -> ESRPG-Drehpunkt; nur Verschiebung und Gier, keine Skalierung
KORREKTUR = {
    ('foundation', 'Prim'): ((1, 1, 1), (150, 150, 85), (0, 0, 0)),
    ('foundation', 'Holz'): ((1, 1, 1), (150, 150, 85), (0, 0, 0)),
    ('foundation', 'Stein'): ((1, 1, 1), (150, 150, 85), (0, 0, 0)),
    ('foundationtri', 'Prim'): ((1, 1, 1), (-150, 86.6, 85), (0, 0, 90)),
    ('foundationtri', 'Holz'): ((1, 1, 1), (-150, 86.6, 85), (0, 0, 90)),
    ('foundationtri', 'Stein'): ((1, 1, 1), (-150, 86.6, 85), (0, 0, 90)),
    ('ceiling', 'Prim'): ((1, 1, 1), (150, 150, 0), (0, 0, 0)),
    ('ceiling', 'Holz'): ((1, 1, 1), (150, 150, 0), (0, 0, 0)),
    ('ceiling', 'Stein'): ((1, 1, 1), (150, 150, 0), (0, 0, 0)),
    ('ceilingtri', 'Prim'): ((1, 1, 1), (-150, 86.6, 0), (0, 0, 90)),
    ('ceilingtri', 'Holz'): ((1, 1, 1), (-150, 86.6, 0), (0, 0, 90)),
    ('ceilingtri', 'Stein'): ((1, 1, 1), (-150, 86.6, 0), (0, 0, 90)),
    ('ramp', 'Prim'): ((1, 1, 1), (-150, -150, 85), (0, 0, 90)),
    ('ramp', 'Holz'): ((1, 1, 1), (-150, -150, 85), (0, 0, 90)),
    ('ramp', 'Stein'): ((1, 1, 1), (-150, -150, 85), (0, 0, 90)),
    ('ramphalf', 'Prim'): ((1, 1, 1), (-150, -150, 85), (0, 0, 90)),
    ('ramphalf', 'Holz'): ((1, 1, 1), (-150, -150, 85), (0, 0, 90)),
    ('ramphalf', 'Stein'): ((1, 1, 1), (-150, -150, 85), (0, 0, 90)),
    ('rampdouble', 'Prim'): ((1, 1, 1), (-150, -150, 85), (0, 0, 90)),
    ('rampdouble', 'Holz'): ((1, 1, 1), (-150, -150, 85), (0, 0, 90)),
    ('rampdouble', 'Stein'): ((1, 1, 1), (-150, -150, 85), (0, 0, 90)),
    ('stairs', 'Prim'): ((1, 1, 1), (-150, 150, 140), (0, 0, 0)),
    ('stairs', 'Holz'): ((1, 1, 1), (-150, 150, 140), (0, 0, 0)),
    ('stairs', 'Stein'): ((1, 1, 1), (-150, 150, 140), (0, 0, 0)),
    ('stairshalf', 'Prim'): ((1, 1, 1), (-150, 150, -10), (0, 0, 0)),
    ('stairshalf', 'Holz'): ((1, 1, 1), (-150, 150, -10), (0, 0, 0)),
    ('stairshalf', 'Stein'): ((1, 1, 1), (-150, 150, -10), (0, 0, 0)),
    ('stairsdouble', 'Prim'): ((1, 1, 1), (-150, 150, 140), (0, 0, 0)),
    ('stairsdouble', 'Holz'): ((1, 1, 1), (-150, 150, 140), (0, 0, 0)),
    ('stairslong', 'Stein'): ((1, 1, 1), (-150, 150, 140), (0, 0, 0)),
    ('stairsrailings', 'Prim'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('stairsrailings', 'Holz'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('stairsrailings', 'Stein'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('stairsrailingshalf', 'Prim'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('stairsrailingshalf', 'Holz'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('stairsrailingshalf', 'Stein'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('stairsrailingshalfv2', 'Prim'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('stairsrailingsdouble', 'Prim'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('stairsrailingsdouble', 'Holz'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('stairsrailingsdoublev2', 'Prim'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('stairsrailingslong', 'Stein'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('wall', 'Prim'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('wall', 'Holz'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('wall', 'Stein'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('wallv2', 'Prim'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('wallwindow', 'Prim'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('wallwindow', 'Holz'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('wallwindow', 'Stein'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('wallwindowv2', 'Prim'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('wallwindowlarge', 'Holz'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('wallwindowarc', 'Holz'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('wallwindowarc', 'Stein'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('doorway', 'Prim'): ((1, 1, 1), (150, 0, -150), (0, 0, -90)),
    ('doorway', 'Holz'): ((1, 1, 1), (150, 0, -150), (0, 0, -90)),
    ('doorway', 'Stein'): ((1, 1, 1), (150, 0, -150), (0, 0, -90)),
    ('doorwayarc', 'Holz'): ((1, 1, 1), (150, 0, -150), (0, 0, -90)),
    ('doorwayarc', 'Stein'): ((1, 1, 1), (150, 0, -150), (0, 0, -90)),
    ('walltril', 'Prim'): ((1, 1, 1), (150, 0, -150), (0, 0, 90)),
    ('walltril', 'Holz'): ((1, 1, 1), (150, 0, -150), (0, 0, 90)),
    ('walltril', 'Stein'): ((1, 1, 1), (150, 0, -150), (0, 0, 90)),
    ('walltrir', 'Prim'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('walltrir', 'Holz'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('walltrir', 'Stein'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('fencefoundation', 'Prim'): ((1, 1, 1), (-150, 0, 150), (0, 0, 90)),
    ('fencefoundation', 'Holz'): ((1, 1, 1), (-150, 0, 150), (0, 0, 90)),
    ('fencefoundation', 'Stein'): ((1, 1, 1), (-150, 0, 150), (0, 0, 90)),
    ('railings', 'Prim'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('railings', 'Holz'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('railings', 'Stein'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('railingsv2', 'Prim'): ((1, 1, 1), (-150, 0, -150), (0, 0, 90)),
    ('roof', 'Prim'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('roof', 'Holz'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('roof', 'Stein'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('roofv2', 'Prim'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('rooftri', 'Prim'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('rooftri', 'Holz'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('rooftri', 'Stein'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('rooftriv2', 'Prim'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('rooftriinv', 'Prim'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('rooftriinv', 'Holz'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('rooftriinv', 'Stein'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('rooftriinvv2', 'Prim'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('roofcornerin', 'Prim'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('roofcornerin', 'Holz'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('roofcornerin', 'Stein'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('roofcornerinv2', 'Prim'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('roofcornerout', 'Prim'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('roofcornerout', 'Holz'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('roofcornerout', 'Stein'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('roofcorneroutv2', 'Prim'): ((1, 1, 1), (150, 150, -150), (0, 0, 0)),
    ('roofendl', 'Prim'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('roofendl', 'Holz'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('roofendl', 'Stein'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('roofendr', 'Prim'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('roofendr', 'Holz'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('roofendr', 'Stein'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('roofoverhang', 'Prim'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('roofoverhang', 'Holz'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('roofoverhang', 'Stein'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('roofoverhangv2', 'Prim'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('pillar01', 'Prim'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('pillar01', 'Holz'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('pillar01', 'Stein'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    # Balken: Pfosten-Modell (306 hoch, Fuß bei −3) auf 100/200/300 cm, Ursprung am Fuß, liegt senkrecht wie der Pfosten
    # 03.11. Nachtest Pfosten (S7even: Fuge zwischen aneinandergesetzten Balken): Modell reicht 5 cm über beide Enden (−5 bis Länge + 5), Andockpunkte bleiben bei 0 und Länge
    ('beam1', 'Prim'): ((1, 1, 0.3587), (0, 0, -4.07), (0, 0, 0)),
    ('beam2', 'Prim'): ((1, 1, 0.6847), (0, 0, -3.22), (0, 0, 0)),
    ('beam1', 'Holz'): ((1, 1, 0.3602), (0, 0, -4.10), (0, 0, 0)),
    ('beam2', 'Holz'): ((1, 1, 0.6876), (0, 0, -3.28), (0, 0, 0)),
    ('beam1', 'Stein'): ((1, 1, 0.3581), (0, 0, -3.89), (0, 0, 0)),
    ('beam2', 'Stein'): ((1, 1, 0.6836), (0, 0, -2.88), (0, 0, 0)),
    ('border', 'Prim'): ((1, 1, 1), (-25, 0, 0), (0, 0, 0)),
    ('border01', 'Stein'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('border02', 'Stein'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('door', 'Prim'): ((1, 1, 1), (-5, 5, 3), (0, 0, 90)),
    ('door', 'Holz'): ((1, 1, 1), (0, 0, 0), (0, 0, 90)),
    ('door', 'Stein'): ((1, 1, 1), (1, -5, 0), (0, 0, 90)),
    ('doorarc', 'Holz'): ((1, 1, 1), (0, 0, 0), (0, 0, 90)),
    ('doorarc', 'Stein'): ((1, 1, 1), (1, -5, 0), (0, 0, 90)),
    ('window', 'Prim'): ((1, 1, 1), (-1, -48, 1), (0, 0, 180)),
    ('window', 'Stein'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('windowl', 'Holz'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('windowr', 'Holz'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('windowlarc', 'Stein'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
    ('windowrarc', 'Stein'): ((1, 1, 1), (0, 0, 0), (0, 0, 0)),
}


def korrektur(form, stufe):
    # ESRPG UpdateBuildingVariables setzt CorrectMeshTransform nur, wenn er nicht neutral ist – darum nie neutral,
    # sonst bliebe nach dem Aufwerten die Korrektur der Vorstufe stehen (Plan, Abweichung 2).
    s, o, r = KORREKTUR.get((form, stufe), ((1, 1, 1), (0, 0, 0), (0, 0, 0)))
    if (s, o, r) == ((1, 1, 1), (0, 0, 0), (0, 0, 0)):
        o = (0, 0, 0.01)
    return (s, tuple(o), r)


def _pruefen():
    paare = teile()
    assert len(paare) == 123, len(paare)
    assert sum(s == "Prim" for _, s in paare) == 45 and sum(s == "Holz" for _, s in paare) == 38 and sum(s == "Stein" for _, s in paare) == 40
    assert len(FORMEN) == 57 and set(FORMEN) == set(MESH)
    namen = [gegenstand(f, s) for f, s in paare]
    assert len(set(namen)) == 123, "doppelte Gegenstandsnamen"
    assert len({FORMEN[f]["teil"] for f in FORMEN}) == 57, "doppelter Teilname (Klassen)"
    # Kosten nach Entwurf §1/§2
    assert kosten("wall", "Prim") == {"Ash_Stick": 4, "Ash_Straw": 6, "Component_Fiber": 2}
    assert kosten("wall", "Holz") == {"Component_Wood": 4, "Ash_Straw": 1, "Component_Fiber": 1}
    assert kosten("wall", "Stein") == {"Component_Stone": 4, "Component_Wood": 2, "Ash_Straw": 1}
    assert kosten("foundation", "Holz") == kosten("wall", "Holz")              # ganz = Wand
    assert kosten("roofcornerin", "Prim") == {"Ash_Stick": 2, "Ash_Straw": 3, "Component_Fiber": 1}   # halb
    assert kosten("pillar01", "Prim") == {"Ash_Stick": 1, "Ash_Straw": 2, "Component_Fiber": 1}       # klein, aufgerundet
    assert kosten("stairsdouble", "Holz")["Component_Wood"] == 8                # doppelt
    assert kosten("stairsrailingsdouble", "Holz")["Component_Wood"] == 2        # doppeltes Geländer = 1/2
    assert kosten("door", "Holz") == {"Component_Wood": 10} and kosten("door", "Stein") == {"Component_Plank": 5, "Component_IronIngot": 4}
    assert kosten("door", "Prim") == {"Ash_Stick": 4, "Ash_Straw": 6, "Component_Fiber": 4}
    assert all(v >= 1 for f, s in paare for v in kosten(f, s).values())
    assert kosten("roofcornerin", "Holz") == {"Component_Wood": 2, "Ash_Straw": 1, "Component_Fiber": 1}
    assert kosten("pillar01", "Stein") == {"Component_Stone": 1, "Component_Wood": 1, "Ash_Straw": 1}
    assert haltbarkeit("pillar01", "Holz") == 1200 and haltbarkeit("roofcornerin", "Holz") == 1000
    assert name("wallv2", "Prim") == "Stroh-Wand Variante 2" and name("wall", "Holz", "en") == "Wooden Wall"
    # V2 -> Grundform: ESRPG tauscht die Klasse nicht, also müssen Andockpunkte/Kollision/Stützen gleich sein (Gegenlese 28.10.)
    for f, s in paare:
        z = naechste(f, s)
        if z and z[0] != f:
            assert ANDOCK.get(f) == ANDOCK.get(z[0]) and KOLLISION.get(f) == KOLLISION.get(z[0]) and STUETZE.get(f) == STUETZE.get(z[0]), f
    # Gewicht: Holzwand 3,0 kg
    assert gewicht("wall", "Holz") == 3.0 and gewicht("foundation", "Holz") == 3.0
    assert set(k for f, s in paare for k in kosten(f, s)) <= set(KG)
    # Aufwerten
    assert naechste("wall", "Prim") == ("wall", "Holz") and naechste("wall", "Holz") == ("wall", "Stein") and naechste("wall", "Stein") is None
    assert naechste("wallv2", "Prim") == ("wall", "Holz")                        # V2 -> Grundform der nächsten Stufe
    assert naechste("window", "Prim") == ("window", "Stein")                     # Holz hat kein einfaches Fenster
    assert naechste("windowl", "Holz") is None
    assert aufwertkosten("wall", "Prim") == {"Component_Wood": 4}
    assert aufwertkosten("wall", "Holz") == {"Component_Stone": 4}              # wie heute Modular_Stone_Wall
    assert aufwertzeile("wall", "Holz") == "Modular_Stone_Wall" and aufwertzeile("wall", "Prim") == "Ash_Upgrade_Prim_Wall"
    # heutige Zeilen bleiben
    assert gegenstand("wall", "Holz") == "Ash_Build_Wall" and gegenstand("wall", "Stein") == "Ash_Build_Stone_Wall"
    assert bauzeile("wall", "Holz") == "Building_Modular_Wall" and bauzeile("wall", "Prim") == "Building_Ash_Prim_Wall"
    assert gegenstand("railings", "Holz") == "Ash_Build_Fence" and gegenstand("doorway", "Holz") == "Ash_Build_DoorFrame"
    assert rezept("wall", "Prim") == "Ash_Recipe_Build_Prim_Wall"
    assert klasse("wall") == "/Game/Ash/Systems/Building/BP_AshBuild_Wall"
    assert haltbarkeit("wall", "Holz") == 2000 and haltbarkeit("wall", "Stein") == 4000 and haltbarkeit("wall", "Prim") == 1000
    assert haltbarkeit("roof", "Stein") == 2500
    assert liste("Prim") == "Character" and liste("Holz") == "Workbench" and liste("Stein") == "MasonBench"
    # Korrektur nie neutral (Abweichung 2)
    assert all(korrektur(f, s) != ((1, 1, 1), (0, 0, 0), (0, 0, 0)) for f, s in paare)
    assert set(GESPERRT) == {"Ash_Build_RoofWall", "Ash_Build_TopRoof", "Ash_Build_Stone_RoofWall", "Ash_Build_Stone_TopRoof",
                             "Building_Door", "Building_Reinforced_Door", "Building_Window"}
    print("ASH-HAUSPLAN PASSED")


if __name__ == "__main__" and "--pruefen" in __import__("sys").argv:
    _pruefen()
