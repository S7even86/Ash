# Alle Akteure von L_AshLobby mit Lage als JSON. Aufruf: hm_ue.sh "G:/Game/Tools/hm_akteure.py <ausgabe.json>"
import json
import sys
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("Play läuft")
out = sys.argv[1]
res = []
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    t = a.get_actor_transform()
    p, r = t.translation, t.rotation.rotator()
    o, e = a.get_actor_bounds(False)
    res.append({"klasse": a.get_class().get_name(), "label": a.get_actor_label(), "pos": [round(p.x, 1), round(p.y, 1), round(p.z, 1)],
                "rot": [round(r.roll, 1), round(r.pitch, 1), round(r.yaw, 1)], "skala": [round(v, 2) for v in a.get_actor_scale3d().to_tuple()],
                "mitte": [round(o.x), round(o.y), round(o.z)], "ausd": [round(e.x), round(e.y), round(e.z)],
                "versteckt": bool(a.is_temporarily_hidden_in_editor()) if hasattr(a, "is_temporarily_hidden_in_editor") else None,
                "ordner": str(a.get_folder_path())})
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("HM-AKTEURE", len(res), out)
