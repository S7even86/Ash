"""Zeigt die Einstellungen der Interchange-Standard-Pipeline (für Skript-Importe). Nur lesend.
Aufruf: ue_remote.py "G:/Game/Tools/lager_probe_interchange.py" --project AshLager"""
import unreal

pipe = unreal.InterchangeGenericAssetsPipeline()
for sub in ["common_skeletal_meshes_and_animations_properties", "animation_pipeline", "mesh_pipeline", "common_meshes_properties"]:
    try:
        obj = pipe.get_editor_property(sub)
    except Exception as e:
        print("ASH-PROBE fehlt", sub, e)
        continue
    names = [n for n in dir(obj) if not n.startswith("_")]
    vals = []
    for n in names:
        try:
            v = obj.get_editor_property(n)
            vals.append(f"{n}={v}")
        except Exception:
            pass
    print("ASH-PROBE", sub, type(obj).__name__, " | ".join(vals))
