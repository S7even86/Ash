"""Ladebereich für das ganze Brushify-Tal (05.10., S7even: "die map ist im Editor nicht geladen").
World Partition lädt im Editor beim Öffnen nur die Fernansicht (HLOD); Bäume, Häuser, Felsen erst nach Laden eines Bereichs.
Setzt einen LocationVolume "Ash_Ladebereich_Tal" über alle Landschafts-Teile und lädt ihn. Der Editor merkt sich geladene
Ladebereiche pro Benutzer und lädt ihn beim nächsten Öffnen wieder (bIsAutoLoad).
Von Hand: Fenster World Partition -> Ash_Ladebereich_Tal doppelklicken, oder Volumen wählen -> Details -> Load.
Aufruf: ue_remote.py "G:/Game/Tools/add_valley_load_volume.py" --project Ash"""
import unreal

TAG = "ASH-LADEN"
LABEL = "Ash_Ladebereich_Tal"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshValley."):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")
# Ausdehnung aus den Actor-Beschreibungen (geht auch, wenn noch nichts geladen ist)
lo, hi = None, None
for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs():
    if "LandscapeStreamingProxy" not in str(d.get_editor_property("native_class")):
        continue
    b = d.get_editor_property("bounds")
    a_, b_ = b.min, b.max
    lo = a_ if lo is None else unreal.Vector(min(lo.x, a_.x), min(lo.y, a_.y), min(lo.z, a_.z))
    hi = b_ if hi is None else unreal.Vector(max(hi.x, b_.x), max(hi.y, b_.y), max(hi.z, b_.z))
if lo is None:
    raise RuntimeError(f"{TAG}: keine Landschafts-Teile gefunden")
o, size = (lo + hi) * 0.5, hi - lo
# ungespeicherte Änderungen von S7even nicht ungefragt mitspeichern
dirty_before = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
for a in eas.get_all_level_actors():
    if a.get_actor_label() == LABEL:
        eas.destroy_actor(a)
v = eas.spawn_actor_from_class(unreal.LocationVolume, o)
v.set_actor_label(LABEL)
v.set_folder_path("Ash/System")
# Standard-Brush ist ein 200er Würfel -> auf Landschaft + 200 m Rand nach oben/unten skalieren
v.set_actor_scale3d(unreal.Vector(size.x / 200 + 1, size.y / 200 + 1, (size.z + 40000) / 200))
v.load()
saved = "nein, Karte hatte schon ungespeicherte Änderungen " + str(dirty_before) if dirty_before else \
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
print(f"{TAG} {LABEL}: {size.x / 100:.0f} x {size.y / 100:.0f} m, geladen {v.is_loaded()}, "
      f"Actors jetzt {len(eas.get_all_level_actors())}; gespeichert {saved}")
