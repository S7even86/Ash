"""Testraum „Töne · Schritte · Blut“ auf L_AshTests (S7even 15.10.: „bau mir einen Testraum für Töne, Decals, Footsteps“;
dann „etwas größer, mit einem Weg, wo nichts liegt, zum Hineinlaufen, den Rest sauber sortiert“).
Lage: nördlich an den Raum Ausrüstung, x -1400..2000, y 3200..6000 (34 × 28 m); Tür in der Ausrüstung-Nordwand bei x 850.
Die Landschaft endet bei y ~4700 – dahinter eine ebene Bodenplatte (Oberkante z 0).
Aufteilung:
  Gang (frei):     x 650..1050 von der Tür bis y 4700 – darauf steht nichts.
  Links „SCHRITTE“: sieben Bodenbahnen (je 260 × 1300) quer zum Gang – Gras, Sand, Erde, Fels, Kopfstein, Holz, Metall – mit
                   physikalischem Material (bestimmt Schritt- und Treffer-Ton); vom Gang aus quer drüberlaufen.
  Rechts „BLUT“:    Blut-Decals (BloodDecals-Pack) – Spritzer, Spur, Lache – in einer Reihe.
  Hinten „TREFFER“: Ziele in einer Reihe bei y 5400: Bandit und Wolf ohne KI (stehen still wie Kampf_Bandit_A), Eiche,
                   Kupfer-Erz, Holzwand, Steinwand (Bauteile).
Alle Teile: Ordner Testgelaende/Materialraum, Tag AshMaterialraum (Neulauf ersetzt nur diese; die Rohbau-Wand mit der Tür wird
nur beim ersten Lauf geteilt). Bricht ab, wenn L_AshTests ungespeicherte Änderungen hat.
Aufruf: ue_remote.py "G:/Game/Tools/place_materialraum.py" --project Ash  (L_AshTests offen, kein Play)"""
import re
import unreal

TAG, MARK, MAP = "ASH-MATRAUM", "AshMaterialraum", "/Game/Ash/Dev/Maps/L_AshTests"
X0, X1, Y0, Y1 = -1400.0, 2000.0, 3200.0, 6000.0
LAND_ENDE = 4600.0                      # bis hier trägt die Landschaft, dahinter Bodenplatte
GANG_X0, GANG_X1, GANG_Y1 = 650.0, 1050.0, 4700.0
WALL_H, WALL_T, DOOR, TUER_X = 400.0, 40.0, 400.0, 850.0
CUBE = "/Engine/BasicShapes/Cube"
WALL_MI = "/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Materials/Stone/MI_Stone_Wall_UVless"
BODEN_MI = "/Game/Vendor/UltimateFarming/Materials/MI_Ground"
PM = "/Game/EasySurvivalRPG/Blueprints/PhysicalMaterials/"
MGE = "/Game/Vendor/MedievalGameEnvironment/"
STREIFEN = [  # Name, Boden-Material, physikalisches Material (None = Standard)
    ("Gras", "/Game/Vendor/Brushify/DesignPacks/MasterMaterial/Presets/Landscape/MI_Grass", PM + "PM_Grass"),
    ("Sand", "/Game/Vendor/Brushify/Materials/Landscape/ProceduralMeshes/Rocks/Pebbles_01/MI_Pebbles_01_beach", PM + "PM_Sand"),
    ("Erde", BODEN_MI, MGE + "PhysMat/PM_Dirt"),
    ("Fels", WALL_MI, PM + "PM_Rock"),
    ("Kopfstein", MGE + "Megascans/Surfaces/Cobblestone/MI_Cobblestone", MGE + "PhysMat/PM_Cobblestone"),
    ("Holz", "/Game/Vendor/FantasyInterior01/Materials/MaterialInstances/MI_WoodenFloor_01", PM + "PM_Wood"),
    ("Metall", "/Game/Vendor/Brushify/DesignPacks/MasterMaterial/Presets/Metal/MI_RustedMetal", "/Game/Ash/Systems/Physik/PM_AshMetall"),
]
BLAU = unreal.Color(r=40, g=110, b=255, a=255)   # Überschriften blau (S7even 15.10.: weiß schlecht lesbar)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: bitte {MAP} öffnen")
import sys
# „trotzdem“: Karte frisch geöffnet, Unreal markiert sie beim Laden selbst als geändert (keine Änderungen von S7even)
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() and "trotzdem" not in sys.argv:
    raise RuntimeError(f"{TAG}: L_AshTests hat ungespeicherte Änderungen – erst selbst speichern (sonst würden sie mitgespeichert)")
alle = eas.get_all_level_actors()
for a in [a for a in alle if MARK in [str(t) for t in a.tags]]:
    eas.destroy_actor(a)
cube, wall_mi = unreal.load_asset(CUBE), unreal.load_asset(WALL_MI)


def mark(a, label, folder="Testgelaende/Materialraum"):
    a.set_actor_label(label)
    a.set_folder_path(folder)
    a.tags = [unreal.Name(MARK)]
    return a


def box(label, cx, cy, cz, sx, sy, sz, mat=wall_mi, pm=None):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(cx, cy, cz))
    c = a.static_mesh_component
    c.set_static_mesh(cube)
    c.set_material(0, mat)
    if pm:
        c.set_phys_material_override(unreal.load_asset(pm))
    a.set_actor_scale3d(unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))
    return mark(a, label)


def schild(text, x, y, z, size=40.0, farbe=None, yaw=-90.0):   # yaw -90: lesbar von Süden (Tür)
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    t.text_render.set_editor_property("text", text)
    t.text_render.set_editor_property("world_size", size)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    if farbe:
        t.text_render.set_editor_property("text_render_color", farbe)
    return mark(t, f"Ash_Mat_Schild_{text.splitlines()[0][:24]}")


# --- Bodenplatte hinter dem Landschaftsende ---
box("Ash_Mat_Bodenplatte", (X0 + X1) / 2, (LAND_ENDE + Y1) / 2, -10, X1 - X0, Y1 - LAND_ENDE, 20, unreal.load_asset(BODEN_MI))
# --- Wände: Nord, West, Süd-West-Stück (westlich von Ausrüstung), Ost-Stück nördlich vom Bauen-Raum (y 3900..6000) ---
box("Ash_Mat_Wand_Nord", (X0 + X1) / 2, Y1, WALL_H / 2, X1 - X0 + WALL_T, WALL_T, WALL_H)
box("Ash_Mat_Wand_West", X0, (Y0 + Y1) / 2, WALL_H / 2, WALL_T, Y1 - Y0 + WALL_T, WALL_H)
box("Ash_Mat_Wand_SuedWest", (X0 - 300) / 2, Y0, WALL_H / 2, -300 - X0 + WALL_T, WALL_T, WALL_H)
box("Ash_Mat_Wand_Ost", X1, (3900 + Y1) / 2, WALL_H / 2, WALL_T, Y1 - 3900 + WALL_T, WALL_H)
# --- Tür in der Nordwand von Ausrüstung (Rohbau-Wand bei y 3200 über x -300..2000) teilen – nur einmal ---
for a in alle:
    if not a.get_actor_label().startswith("Ash_Test_Wand_") or "AshTestgelaende" not in [str(t) for t in a.tags]:
        continue
    o, s = a.get_actor_location(), a.get_actor_scale3d()
    lx, ly = s.x * 100.0, s.y * 100.0
    if abs(o.y - Y0) < 5 and ly < 100 and o.x - lx / 2 < TUER_X - DOOR / 2 and o.x + lx / 2 > TUER_X + DOOR / 2:
        links, rechts = (o.x - lx / 2, TUER_X - DOOR / 2), (TUER_X + DOOR / 2, o.x + lx / 2)
        a.set_actor_scale3d(unreal.Vector((links[1] - links[0]) / 100.0, s.y, s.z))
        a.set_actor_location(unreal.Vector((links[0] + links[1]) / 2, o.y, o.z), False, False)
        b = eas.duplicate_actor(a)
        b.set_actor_scale3d(unreal.Vector((rechts[1] - rechts[0]) / 100.0, s.y, s.z))
        b.set_actor_location(unreal.Vector((rechts[0] + rechts[1]) / 2, o.y, o.z), False, False)
        b.set_actor_label(a.get_actor_label() + "_Tuer")
        print(TAG, "Tür geschnitten in", a.get_actor_label())

# --- Gang: nur als Markierung am Boden (Schild), sonst frei ---
schild("↑ GANG – frei", (GANG_X0 + GANG_X1) / 2, Y0 + 150, 15, 36, BLAU)

# --- Links: SCHRITTE – sieben Bahnen (Nord-Süd) zwischen Westwand und Gang ---
L0, L1, B0, B1 = X0 + 100, GANG_X0 - 100, 3400.0, 4700.0
bw = (L1 - L0) / len(STREIFEN)
schild("SCHRITTE – quer drüberlaufen", (L0 + L1) / 2, B0 - 120, 220, 46, BLAU)
for i, (name, mat, pm) in enumerate(STREIFEN):
    cx = L0 + bw * (i + 0.5)
    box(f"Ash_Mat_Boden_{name}", cx, (B0 + B1) / 2, 2, bw - 16, B1 - B0, 4, unreal.load_asset(mat), pm)
    schild(f"{name}\n{'(Standard)' if not pm else pm.split('/')[-1]}", cx, B0 - 40, 70, 30)

# --- Rechts: BLUT – Decals in einer Reihe (Nord-Süd) zwischen Gang und Ostwand ---
R0, R1 = GANG_X1 + 150, X1 - 150
schild("BLUT-DECALS", (R0 + R1) / 2, B0 - 120, 220, 46, BLAU)
for j, (mi, gr, name) in enumerate([("MI_Blood_Splatter", 100, "Spritzer"), ("MI_Blood_Trail", 130, "Spur"), ("MI_Blood_PoolFootprints", 120, "Lache")]):
    y = B0 + 250 + j * 420
    d = eas.spawn_actor_from_class(unreal.DecalActor, unreal.Vector((R0 + R1) / 2, y, 5), unreal.Rotator(roll=0, pitch=-90, yaw=0))
    d.decal.set_decal_material(unreal.load_asset(f"/Game/Vendor/BloodDecals/Materials/{mi}"))
    d.decal.set_editor_property("decal_size", unreal.Vector(40, gr, gr))
    mark(d, f"Ash_Mat_Blut_{name}")
    schild(name, R0 + 60, y, 40, 28)

# --- Hinten: TREFFER – Ziele in einer Reihe bei y 5400 ---
ar = unreal.AssetRegistryHelpers.get_asset_registry()


def bauteil(rx):
    flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Blueprint")], package_paths=["/Game/Ash", "/Game/EasySurvivalRPG/Blueprints"], recursive_paths=True)
    return next((str(ad.package_name) for ad in ar.get_assets(flt) if re.search(rx, str(ad.asset_name))), None)


ZIELE = [("Bandit (ohne KI)", "/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Melee", True),
         ("Wolf (ohne KI)", "/Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf", True),
         ("Eiche", None, False), ("Kupfer-Erz", None, False),
         ("Holzwand", bauteil(r"^BP_Building_Chaos_Wood_Wall$"), False),
         ("Steinwand", bauteil(r"^BP_Building_Chaos_Stone_Wall$"), False)]
vorlagen = {"Eiche": "BP_AshTree_Oak_C", "Kupfer-Erz": "BP_AshMine_Copper_C"}
ZY = 5400.0
schild("TREFFER – schlagen (Faust, Schwert, Werkzeug)", (X0 + X1) / 2, 4850, 260, 46, BLAU)
for i, (name, pfad, figur) in enumerate(ZIELE):
    cx = X0 + 400 + i * (X1 - X0 - 800) / (len(ZIELE) - 1)
    loc = unreal.Vector(cx, ZY, 100 if figur else 0)
    if name in vorlagen:
        v = next((a for a in alle if a.get_class().get_name() == vorlagen[name]), None)
        if not v:
            print(TAG, "keine Vorlage für", name)
            continue
        z = eas.duplicate_actor(v)
        z.set_actor_location(loc, False, True)
    elif pfad:
        z = eas.spawn_actor_from_class(unreal.load_asset(pfad).generated_class(), loc, unreal.Rotator(roll=0, pitch=0, yaw=-90))
    else:
        print(TAG, "kein Bauteil gefunden für", name)
        continue
    if figur:
        z.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.DISABLED)
    mark(z, f"Ash_Mat_Ziel_{name.split()[0]}")
    schild(name, cx, ZY - 300, 40, 32)

# --- Raum-Schild über der Tür (Kopie des Werkbank-Schilds, wie die anderen Räume) ---
proto = next((a for a in alle if a.get_actor_label() == "Ash_Test_Schild_Werkbank"), None)
if proto:
    s = eas.duplicate_actor(proto)
    s.text_render.set_editor_property("text", "TÖNE · SCHRITTE · BLUT")
    s.set_actor_location(unreal.Vector(TUER_X, Y0 - 60, 330), False, False)
    s.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=-90), False)
    mark(s, "Ash_Mat_Raumschild")
unreal.EditorLoadingAndSavingUtils.save_current_level()
print(TAG, "fertig", len([a for a in eas.get_all_level_actors() if MARK in [str(t) for t in a.tags]]), "Teile")
