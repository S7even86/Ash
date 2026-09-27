"""Zählt die Actors der aktuell im Editor geladenen Karte, gruppiert nach Klasse (für den WP-Spike)."""
import unreal
world = unreal.EditorLevelLibrary.get_editor_world()
actors = unreal.EditorLevelLibrary.get_all_level_actors()
by_class = {}
for a in actors:
    name = a.get_class().get_name()
    by_class[name] = by_class.get(name, 0) + 1
print("ASH-ACTORS world=", world.get_name(), "total=", len(actors))
for name, n in sorted(by_class.items(), key=lambda kv: -kv[1])[:15]:
    print("ASH-ACTORS", name, n)
