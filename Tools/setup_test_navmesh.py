# Paket 7b Task 1: Navigations-Bereich (NavMeshBoundsVolume) über den Testboden von L_AshTests – ohne ihn bewegt sich keine
# ESRPG-KI und kein Spawnpunkt spawnt (esrpg-intern §8). Das Projekt erzeugt das Netz zur Laufzeit nur um Figuren mit
# NavigationInvoker (DefaultEngine.ini), aber nur innerhalb eines solchen Bereichs. Mehrfach ausführbar (ersetzt den eigenen).
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_test_navmesh.py --timeout 120   (Editor offen, kein Play)
import unreal

TAG = "ASH-NAVSETUP"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
LABEL = "Ash_Test_Navigation"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world.get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")

for a in eas.get_all_level_actors():
    if a.get_actor_label() == LABEL:
        eas.destroy_actor(a)

# Grenzen aller Boden-/Gelände-Teile (statische Meshes mit Kollision), großzügig
lo = unreal.Vector(1e9, 1e9, 1e9)
hi = unreal.Vector(-1e9, -1e9, -1e9)
for a in eas.get_all_level_actors():
    if not isinstance(a, unreal.StaticMeshActor):
        continue
    o, e = a.get_actor_bounds(False)
    if e.x < 300 or e.y < 300 or e.x > 100000:   # nur große Flächen (Boden), keine Requisiten, keine Himmelskugel
        continue
    lo = unreal.Vector(min(lo.x, o.x - e.x), min(lo.y, o.y - e.y), min(lo.z, o.z - e.z))
    hi = unreal.Vector(max(hi.x, o.x + e.x), max(hi.y, o.y + e.y), max(hi.z, o.z + e.z))
center = (lo + hi) * 0.5
size = hi - lo
v = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, center, unreal.Rotator())
v.set_actor_label(LABEL)
# Pinsel des Volumens ist 200 × 200 × 200 cm -> Skalierung = Größe / 200; Höhe mindestens 10 m
v.set_actor_scale3d(unreal.Vector(size.x / 200.0 + 2.0, size.y / 200.0 + 2.0, max(size.z, 1000.0) / 200.0))
print(f"{TAG} Bereich Mitte {center}, Größe {size}")
unreal.NavigationSystemV1.get_navigation_system(world)   # Netz-Daten legt die Engine selbst an (bAutoCreateNavigationData)
print(f"{TAG} gespeichert {unreal.EditorLoadingAndSavingUtils.save_current_level()}")
