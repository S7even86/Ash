"""Kampfecke auf L_AshTests (04.10., S7even: "Testkarte Kampfecke"): Handkampf gegen Banditen MIT KI, getrennt von den
Prüf-Banditen (Ordner "Kampftest", Tag AshKampfBandit, KI aus). Eigene Plattform 120 m östlich des Testbodens, Weg dorthin,
eigene Navigation, 2 Nahkämpfer + Bogenschütze + Anführer (Auto Possess AI = Placed in World or Spawned), Tag AshKampfecke,
Kisten/Fässer als Deckung, Testpunkt "Kampfecke_Start" am Weg-Ende. Ordner "Kampfecke". Mehrfach ausführbar (ersetzt den Ordner).
Die Bandit-Prüfung (check_bandits calm_all) nimmt allen KI-Figuren vor jedem Teil den Controller – die Ecke stört sie nicht.
Aufruf: ue_remote.py "G:/Game/Tools/place_kampfecke.py" --project Ash   (Editor offen, kein Play)"""
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
FOLDER = "Kampfecke"
TAG = "ASH-KAMPFECKE"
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
FX0, FX1 = 36.0, 150.0          # Weg von der Ostkante des Testbodens (x 36 m) bis zur Plattform
PX, PY, PS = 165.0, 0.0, 30.0   # Plattform-Mitte und Kantenlänge in m


def slab(label, cx, cy, sx, sy):
    a = eas.spawn_actor_from_object(fmesh, unreal.Vector(cx * 100, cy * 100, fz), unreal.Rotator(0, 0, 0))
    a.set_actor_scale3d(unreal.Vector(sx * 100 / (fb.box_extent.x * 2), sy * 100 / (fb.box_extent.y * 2), floor.get_actor_scale3d().z))
    o, e = a.get_actor_bounds(False)
    a.set_actor_location(unreal.Vector(cx * 100 - (o.x - a.get_actor_location().x), cy * 100 - (o.y - a.get_actor_location().y), fz), False, False)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


slab("Kampfecke_Weg", (FX0 + FX1) / 2, 0.0, FX1 - FX0, 4.0)
slab("Kampfecke_Plattform", PX, PY, PS, PS)
top = floor.get_actor_bounds(False)[0].z + floor.get_actor_bounds(False)[1].z     # Oberkante Testboden (cm)

nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(PX * 100, PY * 100, top))
nav.set_actor_scale3d(unreal.Vector((PS + 4) * 100 / 200, (PS + 4) * 100 / 200, 1000 / 200))
nav.set_actor_label("Kampfecke_Navigation")
nav.set_folder_path(FOLDER)

tp = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector((PX - PS / 2 - 3) * 100, 0, top + 100))
tp.set_actor_label("Kampfecke_Start")
tp.set_folder_path(FOLDER)


def role(r):
    return unreal.load_asset(f"/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_{r}").generated_class()


for label, r, x, y, yaw in (("Kampfecke_Bandit_Nah_1", "Melee", PX + 4, -5, 180), ("Kampfecke_Bandit_Nah_2", "Melee", PX + 4, 5, 180),
                            ("Kampfecke_Bandit_Bogen", "Archer", PX + 11, 0, 180), ("Kampfecke_Bandit_Chef", "Leader", PX + 8, 0, 180)):
    b = eas.spawn_actor_from_class(role(r), unreal.Vector(x * 100, y * 100, top + 100), unreal.Rotator(0, 0, yaw))
    b.set_actor_label(label)
    b.set_folder_path(FOLDER)
    b.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
    b.set_editor_property("tags", ["AshKampfecke"])

BP = "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/"
for i, (path, x, y, yaw) in enumerate(((BP + "Crate/S_Crate_01", PX - 4, -6, 15), (BP + "Crate/S_Crate_01", PX - 4, 6, -20),
                                       (BP + "Barrels/S_Barrel", PX + 1, -10, 0), (BP + "Barrels/S_Barrel", PX + 1, 10, 0),
                                       (BP + "WoodenLogs/S_WoodLogsPile_01", PX + 6, -11, 90))):
    m = unreal.load_asset(path)
    a = eas.spawn_actor_from_object(m, unreal.Vector(x * 100, y * 100, top), unreal.Rotator(0, 0, yaw))
    a.set_actor_label(f"Kampfecke_Deckung_{i + 1}")
    a.set_folder_path(FOLDER)

sign = eas.spawn_actor_from_object(unreal.load_asset(BP + "SignPost/S_SignPost_01"), unreal.Vector((FX0 + 3) * 100, 300, top), unreal.Rotator(0, 0, 0))
sign.set_actor_label("Kampfecke_Schild_120m_Osten")
sign.set_folder_path(FOLDER)
n = len([a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == FOLDER])
print(f"{TAG} {n} Actors im Ordner {FOLDER}, gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
