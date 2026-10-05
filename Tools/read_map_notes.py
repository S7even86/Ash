"""Liest S7evens Markierungen (Note-Actors) im Tal aus (05.10.: Markierungen fuer Camps, Orte usw.).
Schreibt Ash/Saved/Valley/notes.json und gibt je Note Name, Ordner, Position (m, +X Nord, +Y Ost), Bodenhoehe und Text aus.
Aufruf: ue_remote.py "G:/Game/Tools/read_map_notes.py" --project Ash"""
import json
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
IGNORE = [a for a in eas.get_all_level_actors() if not isinstance(a, unreal.LandscapeProxy)]
out = []
for a in eas.get_all_level_actors():
    if not isinstance(a, unreal.Note):
        continue
    l = a.get_actor_location()
    h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(l.x, l.y, 60000), unreal.Vector(l.x, l.y, -60000),
                                               unreal.TraceTypeQuery.ECC_VISIBILITY, True, IGNORE, unreal.DrawDebugTrace.NONE, True)
    out.append({"name": a.get_actor_label(), "ordner": str(a.get_folder_path()), "x": round(l.x / 100), "y": round(l.y / 100),
                "z": round(l.z / 100, 1), "boden": round(h.to_tuple()[4].z / 100, 1) if h else None,
                "text": a.get_editor_property("text")})
out.sort(key=lambda n: n["name"])
json.dump(out, open("G:/Game/Ash/Saved/Valley/notes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n in out:
    print(f"ASH-NOTE {n['name']} | {n['ordner']} | X {n['x']} Y {n['y']} Boden {n['boden']} | {n['text']!r}")
print(f"ASH-NOTE {len(out)} Markierungen")
