"""Hängt die geplante Verlängerung (Ash/Saved/Valley/river_extension.json, Tools/plan_river_extension.py) an Ash_Fluss an.
Höhen sind vorläufig (Boden); danach river_sample -> river_terrain_profile -> finish_valley_river setzen Gefälle/Breite.
Mehrfach ausführbar: Punkte hinter dem bisherigen Ende (Index >= ALT_PUNKTE) werden vorher entfernt.
Aufruf: ue_remote.py "G:/Game/Tools/extend_valley_river.py [alte Punktzahl 18]" --project Ash"""
import json
import sys
import unreal

TAG = "ASH-FLUSS-VERL"
OLD = int(sys.argv[1]) if len(sys.argv) > 1 else 18
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
river = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == "Ash_Fluss"), None)
if river is None:
    raise RuntimeError(f"{TAG}: kein Ash_Fluss")
sp = river.get_water_spline()
ext = json.load(open("G:/Game/Ash/Saved/Valley/river_extension.json"))
river.modify()
while sp.get_number_of_spline_points() > OLD:
    sp.remove_spline_point(sp.get_number_of_spline_points() - 1, False)
last_z = sp.get_location_at_spline_point(OLD - 1, unreal.SplineCoordinateSpace.WORLD).z
for x, y, z in ext["punkte"]:
    sp.add_spline_point(unreal.Vector(x * 100, y * 100, min(last_z, z * 100)), unreal.SplineCoordinateSpace.WORLD, False)
sp.update_spline()
sp.k2_synchronize_and_broadcast_data_change()
print(f"{TAG} {sp.get_number_of_spline_points()} Punkte, Länge {sp.get_spline_length() / 100:.0f} m, Rand {ext['rand']}")
