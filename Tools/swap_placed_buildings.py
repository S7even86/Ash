"""Vorplatzierte Bauobjekte der ESRPG-Elternklassen gegen die Ash-Kindklassen tauschen (Durchsicht 07.10., Befund 3):
die Bautabelle gibt z. B. der Werkbank der Testkarte das neue Modell, Kollision/Stützpunkte/Skelett-Werkzeuge blieben aber
die der Elternklasse. Je Actor der genauen Elternklasse mit dem Plan-Handle (Tools/building_meshes_plan.py): Kind an gleicher
Stelle, übernommen werden Lage, Größe, BuildingObjectHandle, Built, Tags, Name, Ordner (wie Tools/swap_campfires.py).
Nur die GELADENE Karte, speichert NICHT (Karten gehören S7even, Entscheidungen e4/e9) – danach selbst speichern.
Aufruf: Tools/ue_remote.py G:/Game/Tools/swap_placed_buildings.py --timeout 120   (Editor offen, kein Play)"""
import unreal

TAG = "ASH-SWAPBUILD"
exec(open("G:/Game/Tools/building_meshes_plan.py", encoding="utf-8").read())
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
pairs = {}
for row, p in PLAN.items():
    if p["cls"]:
        pairs[unreal.load_asset(p["parent"]).generated_class()] = (row, unreal.load_asset(p["cls"]).generated_class())
swapped = []
for old in list(eas.get_all_level_actors()):
    hit = pairs.get(old.get_class())
    if not hit:
        continue
    h = old.get_editor_property("BuildingObjectHandle")
    if not h or str(h.row_name) != hit[0]:
        continue
    new = eas.spawn_actor_from_class(hit[1], old.get_actor_location(), old.get_actor_rotation())
    new.set_actor_scale3d(old.get_actor_scale3d())
    for prop in ("BuildingObjectHandle", "Built", "tags"):
        new.set_editor_property(prop, old.get_editor_property(prop))
    label, folder = old.get_actor_label(), old.get_folder_path()
    eas.destroy_actor(old)
    new.set_actor_label(label)
    new.set_folder_path(folder)
    swapped.append(f"{label} -> {hit[1].get_name()}")
print(f"{TAG} getauscht: {swapped if swapped else 'nichts'} (Karte nicht gespeichert)")
