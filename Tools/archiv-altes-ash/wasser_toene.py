# Wasser-Töne auf L_AshTests_V2 (29.10.): Brandung am Strand und Plätschern am Badeteich als Ambient Sounds mit den Wellen-Tönen
# von Oceanology (dessen eigenes Wellen-Bauteil schaltet das Plugin nie ein). Der Fluss rauscht schon selbst (Riverology führt seinen
# Ton am Ufer mit). Strand: drei Quellen an der gemessenen Uferlinie, leicht verschiedene Tonhöhe (sonst überlagern sich gleiche
# Schleifen zu Kammfiltern). Ersetzt beim erneuten Lauf nur die eigenen Actors (Label AshTon_*). Speichert nur die Karte.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/wasser_toene.py   → Log ASH-TOENE
import unreal
TAG = "ASH-TOENE"
SPIEGEL = -50.0                        # cm, Wasserspiegel von Meer und Teich
WELLE_MEER = "/Oceanology_Plugin/Design/Audio/Cue/Cue_Wave_Ocean"
WELLE_SEE = "/Oceanology_Plugin/Design/Audio/Cue/Cue_Wave_Lake"
STRAND_Y = [(-100.0, 0.96), (0.0, 1.0), (100.0, 1.04)]   # m, Tonhöhe
TEICH = (-28.0, 82.0)                  # m, Mitte des Badeteichs (wie check_water.py V2_ORTE)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = ues.get_editor_world()


def boden(x, y):
    weg = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(("AshWater", "Ash_"))]
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 3000), unreal.Vector(x, y, -3000),
                                                  unreal.TraceTypeQuery.ECC_VISIBILITY, False, weg, unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z if hit else None


def quelle(label, x, y, ton, innen, aussen, pitch=1.0):
    a = eas.spawn_actor_from_class(unreal.AmbientSound, unreal.Vector(x, y, SPIEGEL + 30), unreal.Rotator())
    c = a.get_editor_property("audio_component")
    c.set_editor_property("sound", unreal.load_asset(ton))
    c.set_editor_property("pitch_multiplier", pitch)
    att = unreal.SoundAttenuationSettings()
    att.set_editor_property("attenuate", True)
    att.set_editor_property("spatialize", True)
    att.set_editor_property("attenuation_shape", unreal.AttenuationShape.SPHERE)
    att.set_editor_property("attenuation_shape_extents", unreal.Vector(innen, 0, 0))
    att.set_editor_property("falloff_distance", aussen)
    c.set_editor_property("override_attenuation", True)
    c.set_editor_property("attenuation_overrides", att)
    a.set_actor_label(label)
    a.set_folder_path("Ash/Wasser/Toene")
    return a


if ues.get_game_world() or not w:
    unreal.log(f"{TAG} FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2":
    unreal.log(f"{TAG} FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("AshTon_")]
    for a in alt:
        eas.destroy_actor(a)
    z = []
    for y, pitch in STRAND_Y:
        ufer = next((x for x in range(14400, 22000, 100) if (boden(x, y * 100) or 0) < SPIEGEL), None)   # erste Stelle unter dem Spiegel
        if ufer is None:
            z.append(f"y {y:.0f}: keine Uferlinie")
            continue
        quelle(f"AshTon_Brandung_{int(y)}", ufer + 300, y * 100, WELLE_MEER, 1500.0, 4500.0, pitch)
        z.append(f"Brandung y {y:.0f} m an x {ufer / 100 + 3:.0f} m")
    quelle("AshTon_Badeteich", TEICH[0] * 100, TEICH[1] * 100, WELLE_SEE, 1200.0, 2000.0)
    ok = les.save_current_level()
    unreal.log(f"{TAG} {'PASSED' if ok else 'FAILED'} {', '.join(z)}, Badeteich; {len(alt)} alte ersetzt; gespeichert={ok}")
