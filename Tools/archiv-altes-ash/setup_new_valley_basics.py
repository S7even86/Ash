"""Grundausstattung des neuen Tals (Spec docs/superpowers/specs/2026-10-04-neues-tal-design.md §2/§3):
Startpunkte am Start (11) mit Blick zum Dorf, Navigation über den Spielbereich, Grenze aus Blocking Volumes, Ash-Spielmodus.
Mehrfach ausführbar (vorhandene Actors mit gleichem Namen werden ersetzt). Editor offen, neue Karte geladen, kein Play.
Aufruf: ue_remote.py "G:/Game/Tools/setup_new_valley_basics.py [/Game/Ash/Dev/Maps/L_AshValley_Alt]" --project Ash"""
import math
import sys
import unreal

TAG = "ASH-NEWVALLEY"
MAP = sys.argv[1] if len(sys.argv) > 1 else "/Game/Ash/Dev/Maps/L_AshValley_Alt"
M = 100.0                                   # Meter -> cm
START, DORF = (186, 607), (571, 321)        # (X, Y) in m, +X = Norden, +Y = Osten
PLAY = (-950, 836, -821, 829)               # Spielbereich X min/max, Y min/max in m
WALL_Z = (-50, 250)                         # Grenze von/bis Höhe in m
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")


def ground(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x * M, y * M, 60000), unreal.Vector(x * M, y * M, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    if not hit:
        raise RuntimeError(f"{TAG}: kein Boden bei ({x}, {y}) m")
    return hit.to_tuple()[4].z


def replace(label, cls, loc, rot=unreal.Rotator(), folder="Ash"):
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == label:
            eas.destroy_actor(a)
    a = eas.spawn_actor_from_class(cls, loc, rot)
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


def box(label, cls, x0, x1, y0, y1, z0, z1, folder):
    """Volumen als Quader in Metern (Standard-Pinsel 200 x 200 x 200 cm)."""
    a = replace(label, cls, unreal.Vector((x0 + x1) / 2 * M, (y0 + y1) / 2 * M, (z0 + z1) / 2 * M), folder=folder)
    a.set_actor_scale3d(unreal.Vector(max(x1 - x0, 0.1) * M / 200, max(y1 - y0, 0.1) * M / 200, (z1 - z0) * M / 200))
    try:
        a.set_editor_property("is_spatially_loaded", False)
    except Exception:
        pass
    return a


# Startpunkte: 3 m links/rechts der Straße, Blick zum Dorf
yaw = math.degrees(math.atan2(DORF[1] - START[1], DORF[0] - START[0]))
for i, side in enumerate((-3, 3), 1):
    x = START[0] + side * math.sin(math.radians(yaw))
    y = START[1] - side * math.cos(math.radians(yaw))
    ps = replace(f"PlayerStart_Ash_{i}", unreal.PlayerStart, unreal.Vector(x * M, y * M, ground(x, y) + 100), unreal.Rotator(0, 0, yaw), "Ash/Start")
    ps.set_editor_property("is_spatially_loaded", False)    # beim Spielstart sicher geladen, egal welche Zelle
print(f"{TAG} Startpunkte gesetzt, Blick {yaw:.0f} Grad zum Dorf")

# Navigation über den Spielbereich (Höhe -30 .. +100 m deckt Talboden, Banditen-Anhöhe und Ruine)
x0, x1, y0, y1 = PLAY
box("Ash_Navigation_Tal", unreal.NavMeshBoundsVolume, x0, x1, y0, y1, -30, 100, "Ash/System")
print(f"{TAG} Navigation {x1 - x0} x {y1 - y0} m")

# Grenze: vier 2 m dicke Wände an den Rändern des Spielbereichs
for label, (a0, a1, b0, b1) in {"Ash_Grenze_Nord": (x1, x1 + 2, y0, y1), "Ash_Grenze_Sued": (x0 - 2, x0, y0, y1),
                                "Ash_Grenze_West": (x0, x1, y0 - 2, y0), "Ash_Grenze_Ost": (x0, x1, y1, y1 + 2)}.items():
    box(label, unreal.BlockingVolume, a0, a1, b0, b1, *WALL_Z, "Ash/Grenze")
print(f"{TAG} Grenze aus 4 Blocking Volumes")

# Spielmodus wie in der alten Karte
ws = world.get_world_settings()
ws.modify()
ws.set_editor_property("default_game_mode", unreal.load_asset("/Game/Ash/Core/BP_AshGameMode").generated_class())
print(f"{TAG} Spielmodus {ws.get_editor_property('default_game_mode').get_name()}")

# Kontrolle: Volumen haben Ausdehnung (Pinsel vorhanden)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith(("Ash_Grenze", "Ash_Navigation")):
        o, e = a.get_actor_bounds(False)
        print(f"{TAG} {a.get_actor_label()}: Ausdehnung {e.x * 2 / M:.0f} x {e.y * 2 / M:.0f} x {e.z * 2 / M:.0f} m")
print(f"{TAG} gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
