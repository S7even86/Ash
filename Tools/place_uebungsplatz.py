"""Übungsplatz auf L_AshTests (Handtest 04.10.: „wie soll ich das alleine testen?“ – Block, Parieren, Treffer-Reaktion nach
Richtung ohne zweiten Spieler). Eigene Plattform 12 × 12 m nördlich am Weg zur Kampfecke (60 m östlich des Testbodens), eigene
Navigation, ein Übungs-Angreifer (Nahkampf-Bandit mit KI, Attribut-Zeile Ash_BanditTraining: ca. 4 Schaden je Treffer,
5000 Leben, verteilt sich nicht, kein Lager-Alarm). Weit weg von den Übungspuppen (Menschen = Feinde der Banditen) und von
der Kampfecke. Schild am Weg. Ordner „Uebungsplatz“. Mehrfach ausführbar (ersetzt den Ordner).
Aufruf: ue_remote.py "G:/Game/Tools/place_uebungsplatz.py"   (Editor offen, kein Play)"""
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
FOLDER = "Uebungsplatz"
TAG = "ASH-UEBUNG"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen")
    les.load_level(MAP)
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == FOLDER:
        eas.destroy_actor(a)
floor = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "Ash_Test_Boden")
fmesh = floor.static_mesh_component.static_mesh
fb = fmesh.get_bounds()
fz = floor.get_actor_location().z
top = floor.get_actor_bounds(False)[0].z + floor.get_actor_bounds(False)[1].z
PX, PY, PS = 66.0, 8.0, 12.0    # Mitte (m) und Kantenlänge; Weg zur Kampfecke liegt bei y -2..2 m


def slab(label, cx, cy, sx, sy):
    a = eas.spawn_actor_from_object(fmesh, unreal.Vector(cx * 100, cy * 100, fz), unreal.Rotator(0, 0, 0))
    a.set_actor_scale3d(unreal.Vector(sx * 100 / (fb.box_extent.x * 2), sy * 100 / (fb.box_extent.y * 2), floor.get_actor_scale3d().z))
    o, e = a.get_actor_bounds(False)
    a.set_actor_location(unreal.Vector(cx * 100 - (o.x - a.get_actor_location().x), cy * 100 - (o.y - a.get_actor_location().y), fz), False, False)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


slab("Uebungsplatz_Boden", PX, PY, PS, PS)
nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(PX * 100, PY * 100, top))
nav.set_actor_scale3d(unreal.Vector((PS + 2) * 100 / 200, (PS + 2) * 100 / 200, 1000 / 200))
nav.set_actor_label("Uebungsplatz_Navigation")
nav.set_folder_path(FOLDER)

# eigene Rolle (Kind des Nahkämpfers): die Werte sind an platzierten Figuren nicht änderbar (nicht „Instance Editable“)
dt = unreal.load_asset("/Game/Ash/Characters/Enemies/DT_AshEnemyAttributes")
EN = "/Game/Ash/Characters/Enemies"
tbp = unreal.load_asset(f"{EN}/BP_AshEnemy_Bandit_Training")
if not tbp:
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(f"{EN}/BP_AshEnemy_Bandit_Melee").generated_class())
    tbp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshEnemy_Bandit_Training", EN, None, f)
unreal.BlueprintEditorLibrary.compile_blueprint(tbp)
tc = unreal.get_default_object(tbp.generated_class())
tc.set_editor_property("AshAttributesRow", unreal.DataTableRowHandle(data_table=dt, row_name="Ash_BanditTraining"))
tc.set_editor_property("AshSpread", False)
tc.set_editor_property("AshCanCharge", False)
tc.set_editor_property("AlarmRadius", 0.0)
unreal.BlueprintEditorLibrary.compile_blueprint(tbp)
tbp.modify()
print(f"{TAG} Rolle gespeichert {unreal.EditorAssetLibrary.save_loaded_asset(tbp, only_if_is_dirty=False)}")
cls = tbp.generated_class()
b = eas.spawn_actor_from_class(cls, unreal.Vector(PX * 100, (PY + 3) * 100, top + 100), unreal.Rotator(0, 0, -90))
b.set_actor_label("Uebungsplatz_Angreifer")
b.set_folder_path(FOLDER)
b.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
b.set_editor_property("tags", ["AshUebung"])

BP = "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/"
sign = eas.spawn_actor_from_object(unreal.load_asset(BP + "SignPost/S_SignPost_01"), unreal.Vector((PX - PS / 2 - 1) * 100, 250, top), unreal.Rotator(0, 0, 0))
sign.set_actor_label("Uebungsplatz_Schild")
sign.set_folder_path(FOLDER)
n = len([a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == FOLDER])
print(f"{TAG} {n} Actors im Ordner {FOLDER}, Angreifer {b.get_editor_property('AshAttributesRow').row_name}, "
      f"Karte gespeichert {unreal.EditorLoadingAndSavingUtils.save_current_level()}")
