# Testkarte V2 (02.11., Platz 26): schiebt die Landschaft auf der Karte aus Git (6 × 7 Bauteile) um 126 m nach Westen und Norden. Danach baut S7even von Hand je 4 Reihen nach Osten und Süden an (10 × 11).
# So bleiben alle Bauteile ab Index 0, nur dann spielt die Engine Höhen richtig ein (Fehler siehe landschaft.py). Mehrfach aufrufbar. Speichert nicht.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/landschaft_verschieben.py   → Log ASH-VERSCHIEBEN PASSED / FAILED
import unreal

TAG = "ASH-VERSCHIEBEN"
ALT_X, ALT_Y, WEG = -16252.758, -27587.186, 12600.0
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
if ues.get_game_world() or w.get_name() != "L_AshTests_V2":
    raise RuntimeError(f"{TAG} Play läuft oder falsche Karte")
ls = next(a for a in eas.get_all_level_actors() if isinstance(a, unreal.Landscape))
k = ls.get_components_by_class(unreal.LandscapeComponent)
xs, ys = [c.get_editor_property("section_base_x") for c in k], [c.get_editor_property("section_base_y") for c in k]
print(TAG, "Bauteile", len(k), "x", sorted(set(xs)), "y", sorted(set(ys)))
if min(xs) != 0 or min(ys) != 0 or len(k) != 42:
    raise RuntimeError(f"{TAG} FAILED nichts verschoben: erwartet 42 Bauteile ab Index 0")
p = ls.get_actor_location()
if abs(p.x - ALT_X) < 1 and abs(p.y - ALT_Y) < 1:
    ls.set_actor_location(unreal.Vector(ALT_X - WEG, ALT_Y - WEG, p.z), False, False)
elif abs(p.x - (ALT_X - WEG)) > 1 or abs(p.y - (ALT_Y - WEG)) > 1:
    raise RuntimeError(f"{TAG} FAILED unerwarteter Ort {p}")
p = ls.get_actor_location()
o, e = ls.get_actor_bounds(False)
gut = abs(p.x - (ALT_X - WEG)) < 1 and abs(o.x - e.x - p.x) < 2 and abs(o.y - e.y - p.y) < 2
print(TAG, "PASSED" if gut else "FAILED", "Ort", round(p.x), round(p.y), "x", round(o.x - e.x), round(o.x + e.x), "y", round(o.y - e.y), round(o.y + e.y), "NICHT gespeichert")
