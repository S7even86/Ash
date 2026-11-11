# Tier-Kapitel 31.10. (S7even passt den Holzstall selbst an): legt die Teile aus stall_beweglich.json ("holz_teile") einzeln als Teil_*-Komponenten in BP_AshStall_Holz und nimmt das verschmolzene Modell heraus.
# Läuft nur einmal: Sind schon Teil_*-Komponenten da, bricht es ab, damit Handarbeit nicht überschrieben wird.
# Aufruf: ue_remote.py "G:/Game/Tools/stall_holz_teile.py" --project Ash --timeout 120   (kein Play)
import json
import unreal

TAG = "ASH-STALLTEILE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BP = "/Game/Ash/Systems/Farming/BP_AshStall_Holz"
bp = unreal.load_asset(BP)


def comps():
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, d))
    return out


c = comps()
if any(n.startswith("Teil_") for n in c):
    raise RuntimeError(f"{TAG}: Teile sind schon da")
wurzel = c.get("DefaultSceneRoot", next(iter(c.values())))[0]
teile = json.load(open("G:/Game/Tools/stall_beweglich.json", encoding="utf-8"))["holz_teile"]
namen = []
for i, t in enumerate(teile):
    h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel, new_class=unreal.StaticMeshComponent, blueprint_context=bp))
    if not fail.is_empty():
        raise RuntimeError(f"{TAG}: {fail}")
    name = f"Teil_{i:02d}_{t['netz'].split('/')[-1][3:]}"
    sds.rename_subobject(h, unreal.Text(name))
    namen.append((name, t))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
c = comps()
for name, t in namen:
    k = sdl.get_object_for_blueprint(c[name][1], bp)
    k.set_editor_property("static_mesh", unreal.load_asset(t["netz"]))
    k.set_editor_property("relative_location", unreal.Vector(*t["ort"]))
    k.set_editor_property("relative_rotation", unreal.Rotator(roll=t["dreh"][0], pitch=t["dreh"][1], yaw=t["dreh"][2]))
    k.set_editor_property("relative_scale3d", unreal.Vector(*t["gr"]))
    k.set_editor_property("override_materials", [unreal.load_asset(m) for m in t["mats"]])
sdl.get_object_for_blueprint(c["StaticMesh"][1], bp).set_editor_property("static_mesh", None)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(TAG, "Teile", len(namen), [n for n, _ in namen], "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
