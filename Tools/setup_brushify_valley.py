"""Brushify-Tal spielbar machen (Spec docs/superpowers/specs/2026-10-04-brushify-tal-design.md, Ablauf 4). Editor offen, kein Play,
mehrfach ausführbar.
1. Archiv L_AshValley_Alt laden, Himmel-Actors (BP_AshDVS, BP_AshSkyDriver_DVS, ExponentialHeightFog, WindDirectionalSource) markieren
   -> Zwischenablage.
2. L_AshValley (Brushify) laden, Demo-DirectionalLight/SkyLight/ExponentialHeightFog löschen, frühere Kopien (Ordner Ash/System/Himmel)
   löschen, einfügen (Ordner Ash/System/Himmel, nicht räumlich geladen). Belichtungs-Sperre der Demo-Nachbearbeitung lösen.
3. Spielmodus BP_AshGameMode, PlayerStart_Ash_1/2 am Demo-PlayerStart (3 m links/rechts, gleicher Blick, nicht räumlich geladen),
   NavMeshBoundsVolume über die Landschaft, BP_MapSelectionVolume, BP_LevelUpdater. Grenzen setzt S7even. Speichern.
Aufruf: ue_remote.py "G:/Game/Tools/setup_brushify_valley.py" --project Ash --timeout 900"""
import math
import unreal

TAG = "ASH-BRUSHSETUP"
NEW, ALT = "/Game/Ash/World/Maps/L_AshValley", "/Game/Ash/Dev/Maps/L_AshValley_Alt"
M = 100.0
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
SKY = ("BP_AshDVS_C", "BP_AshSkyDriver_DVS_C", "ExponentialHeightFog", "WindDirectionalSource")
_open = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
if _open:   # load_map verwirft ungespeicherte Änderungen ohne Frage (Review 05.10.)
    raise RuntimeError(f"{TAG}: ungespeicherte Änderungen in der offenen Karte {[p.get_name() for p in _open][:5]} - erst speichern")


def load_all():
    wpl = unreal.WorldPartitionBlueprintLibrary
    wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()])


# 1. Archiv: Himmel kopieren
unreal.EditorLoadingAndSavingUtils.load_map(ALT)
load_all()
sky = [a for a in eas.get_all_level_actors() if a.get_class().get_name() in SKY]
if sorted(a.get_class().get_name() for a in sky) != sorted(SKY):
    raise RuntimeError(f"{TAG}: im Archiv nicht genau je 1 Himmel-Actor: {[a.get_class().get_name() for a in sky]}")
eas.set_selected_level_actors(sky)
# kein Python-Kopierbefehl in 5.8 -> Editor-Befehl (überschreibt die Windows-Zwischenablage)
unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), "EDIT COPY")
# 2. Neue Karte
unreal.EditorLoadingAndSavingUtils.load_map(NEW)
world = ues.get_editor_world()
if not world.get_path_name().startswith(NEW + "."):
    raise RuntimeError(f"{TAG}: neue Karte nicht geladen: {world.get_path_name()}")
load_all()
removed = []
for a in eas.get_all_level_actors():
    cls = a.get_class().get_name()
    if cls in ("DirectionalLight", "SkyLight", "ExponentialHeightFog") or str(a.get_folder_path()).startswith("Ash/System/Himmel"):
        removed.append(cls)
        eas.destroy_actor(a)
before = set(a.get_path_name() for a in eas.get_all_level_actors())
unreal.SystemLibrary.execute_console_command(world, "EDIT PASTE")
pasted = [a for a in eas.get_all_level_actors() if a.get_path_name() not in before]
for a in pasted:
    a.set_folder_path("Ash/System/Himmel")
    try:
        a.set_editor_property("is_spatially_loaded", False)
    except Exception:
        pass
print(f"{TAG} Demo-Licht entfernt {removed}, Himmel eingefügt {sorted(a.get_class().get_name() for a in pasted)}")
if sorted(a.get_class().get_name() for a in pasted) != sorted(SKY):   # Zwischenablage kann sich während des Ladens ändern (Review 05.10.)
    raise RuntimeError(f"{TAG}: Einfügen unvollständig {[a.get_class().get_name() for a in pasted]} – Karte NICHT gespeichert, neu laden ohne Speichern")
# Verweis des Himmels auf den Nebel geht beim Einfügen verloren (05.10. abends gefunden): ohne ihn schreibt der Himmel-Treiber
# Boden-/Morgennebel nicht mehr in den Nebel der Karte -> der Morgennebel vom Spielstart blieb den ganzen Tag stehen (milchig)
dvs_ = next(a for a in pasted if a.get_class().get_name() == "BP_AshDVS_C")
dvs_.set_editor_property("CustomHeightFog", next(a for a in pasted if a.get_class().get_name() == "ExponentialHeightFog"))
# Demo-Nachbearbeitung behalten (Farben, Kontrast, Bloom), aber ihre Belichtung abschalten: die Demo erzwingt eine feste manuelle
# Belichtung für ihr schwaches Licht und überstimmt damit die automatische Belichtung des DVS-Himmels -> weißes Bild (05.10.)
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.PostProcessVolume) and not str(a.get_folder_path()).startswith("Ash"):
        st_ = a.settings
        for k in ("auto_exposure_method", "auto_exposure_apply_physical_camera_exposure", "auto_exposure_speed_up",
                  "auto_exposure_speed_down", "auto_exposure_min_brightness", "auto_exposure_max_brightness", "auto_exposure_bias"):
            setattr(st_, "override_" + k, False)     # Belichtung macht der DVS-Himmel (Demo: feste manuelle Belichtung)
        a.settings = st_
        a.modify()
        print(f"{TAG} Belichtungs-Sperre gelöst: {a.get_actor_label()}")
# 3. Spielmodus, Start, Navigation, Karte, Quests
ws = world.get_world_settings()
ws.modify()
ws.set_editor_property("default_game_mode", unreal.load_asset("/Game/Ash/Core/BP_AshGameMode").generated_class())


def replace(label, cls, loc, rot=unreal.Rotator(), folder="Ash/System"):
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == label:
            eas.destroy_actor(a)
    a = eas.spawn_actor_from_class(cls, loc, rot)
    a.set_actor_label(label)
    a.set_folder_path(folder)
    try:
        a.set_editor_property("is_spatially_loaded", False)
    except Exception:
        pass
    return a


demo = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.PlayerStart) and not a.get_actor_label().startswith("PlayerStart_Ash")][0]
dl, dr = demo.get_actor_location(), demo.get_actor_rotation()
for i, side in enumerate((-300, 300), 1):
    x = dl.x + side * math.sin(math.radians(dr.yaw))
    y = dl.y - side * math.cos(math.radians(dr.yaw))
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, dl.z + 5000), unreal.Vector(x, y, dl.z - 5000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    z = hit.to_tuple()[4].z + 100 if hit else dl.z
    replace(f"PlayerStart_Ash_{i}", unreal.PlayerStart, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=dr.yaw), "Ash/Start")
# World Partition: der Landscape-Actor selbst hat keine Ausdehnung, die Geometrie liegt in den LandscapeStreamingProxy-Teilen -> vereinen
lo, hi = None, None
for p in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.LandscapeProxy):
    c, x = p.get_actor_bounds(False)
    if x.x <= 0:
        continue
    a_, b_ = c - x, c + x
    lo = a_ if lo is None else unreal.Vector(min(lo.x, a_.x), min(lo.y, a_.y), min(lo.z, a_.z))
    hi = b_ if hi is None else unreal.Vector(max(hi.x, b_.x), max(hi.y, b_.y), max(hi.z, b_.z))
if lo is None:
    raise RuntimeError(f"{TAG}: keine Landschafts-Teile mit Ausdehnung gefunden")
o, e = (lo + hi) * 0.5, (hi - lo) * 0.5
nav = replace("Ash_Navigation_Tal", unreal.NavMeshBoundsVolume, o)
nav.set_actor_scale3d(unreal.Vector(e.x * 2 / 200, e.y * 2 / 200, (e.z * 2 + 2000) / 200))
mv = replace("Ash_Karte_Tal", unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/MapRenderSystem/BP_MapSelectionVolume").generated_class(), o)
box = next((c for c in mv.get_components_by_class(unreal.BoxComponent)), None)
if box:
    box.set_editor_property("box_extent", unreal.Vector(e.x, e.y, e.z + 1000))
replace("Ash_LevelUpdater", unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/QuestSystem/BP_LevelUpdater").generated_class(),
        dl + unreal.Vector(0, 0, 300))
# Atmosphäre wie Demo neu anwenden (frisch eingefügter Himmel trägt sonst wieder die Archiv-Werte, Review 05.10.)
import runpy, sys as _sys
_sys.argv = ["setup", "1.0", "-2.2"]
runpy.run_path("G:/Game/Tools/tune_brushify_atmosphere.py", run_name="__main__")
print(f"{TAG} Spielmodus {ws.get_editor_property('default_game_mode').get_name()}, Start bei {dl.x / M:.0f}/{dl.y / M:.0f} m, "
      f"Navigation {e.x * 2 / M:.0f} x {e.y * 2 / M:.0f} m; gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
