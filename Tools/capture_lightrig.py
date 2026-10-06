"""Hilfslicht für capture_candidates.py auf Karten mit gebackenem Licht (z. B. Lager): blank|spawn|remove.
blank = zuerst eine leere, ungespeicherte Karte öffnen (ohne Speichern der offenen), dann Licht setzen.
Aufruf: ue_remote.py "G:/Game/Tools/capture_lightrig.py spawn" --project AshLager  (dann ein paar Sekunden warten, dann aufnehmen)
        ue_remote.py "G:/Game/Tools/capture_lightrig.py remove" --project AshLager
Bühne = Umgebungsvariable ASH_STAGE wie beim Aufnahme-Skript (Standard 0,-400000,20000)."""
import os, sys, unreal
mode = sys.argv[1] if len(sys.argv) > 1 else "spawn"
if mode == "blank":
    # leere, ungespeicherte Karte ohne Nachfrage (die offene Karte wird nicht gespeichert, nicht verändert)
    unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    mode = "spawn"
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
stage = unreal.Vector(*[float(v) for v in os.environ.get("ASH_STAGE", "0,-400000,20000").split(",")])
LABEL = "_Kandidaten_Licht"
if mode == "remove":
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(LABEL):
            eas.destroy_actor(a); n += 1
    unreal.SystemLibrary.execute_console_command(world, "r.Streaming.FullyLoadUsedTextures 0")
    print(f"ASH-RIG removed {n}")
else:
    sun = eas.spawn_actor_from_class(unreal.DirectionalLight, stage + unreal.Vector(0, 0, 5000), unreal.Rotator(roll=0.0, pitch=-50.0, yaw=40.0))
    sun.light_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sun.light_component.set_editor_property("intensity", float(os.environ.get("ASH_SUN", "8.0")))
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    atm = eas.spawn_actor_from_class(unreal.SkyAtmosphere, stage)
    sky = eas.spawn_actor_from_class(unreal.SkyLight, stage + unreal.Vector(0, 0, 1000))
    sky.light_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sky.light_component.set_editor_property("real_time_capture", True)
    sky.light_component.set_editor_property("intensity", float(os.environ.get("ASH_SKY", "1.0")))
    for i, a in enumerate((sun, atm, sky)):
        a.set_actor_label(f"{LABEL}_{i}")
    unreal.SystemLibrary.execute_console_command(world, "r.Streaming.FullyLoadUsedTextures 1")
    print("ASH-RIG spawned 3")
