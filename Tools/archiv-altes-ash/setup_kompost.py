# Kapitel 16 (30.10.): Komposter mit eigenem Modell (S7even „Passt, bau das alles so“), nach dem Muster von Tools/setup_wasserspeicher.py.
#  1. BP_AshCompostBin (Farming, Tools/farming_klassen.py; Kompost-Logik AC_AshCompost bleibt unberührt): Standmodell SM_AshCompost_Leer
#     (Tools/build_kompost.py), repliziert; ESRPG-Komposter-Animation (SkeletalMesh) aus; Baukollision/Stützpunkte auf das Modell;
#     Bauteil AC_AshCompostLook (Tools/setup_compostlook.py) tauscht auf SM_AshCompost_001, solange Zutaten oder Dünger im Fach liegen
#     (S7even 30.10.: „voll soll er gefüllt sein und leer nix drin“).
#  2. DT_BuildingObjects Building_CompostBin: Vorschau-Modell; DT_Items Building_CompostBin: Symbol T_AshIcon_Building_CompostBin
#     (vorher mit dem Symbol-Wrapper aus SM_AshCompost_001 rendern).
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_kompost.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-KOMPOST-BP"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BP = "/Game/Ash/Systems/Farming/BP_AshCompostBin"
MESH = "/Game/Ash/Items/Compost/SM_AshCompost_Leer"
VOLL = "/Game/Ash/Items/Compost/SM_AshCompost_001"

if not eal.does_asset_exist(BP):
    raise RuntimeError(f"{TAG}: {BP} fehlt (erst Tools/farming_klassen.py)")
bp = unreal.load_asset(BP)
mesh = unreal.load_asset(MESH)
b = mesh.get_bounding_box()
ext = unreal.Vector((b.max.x - b.min.x) / 2, (b.max.y - b.min.y) / 2, (b.max.z - b.min.z) / 2)


def gather():
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), h)
    return out


def tpl(name):
    o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(comps[name]), bp)
    if o.get_outer().get_name() != bp.generated_class().get_name():
        raise RuntimeError(f"{TAG}: {name} gehört nicht dem Kind")
    return o


comps = gather()
sm = tpl("StaticMesh")
sm.set_editor_property("static_mesh", mesh)
sm.set_editor_property("relative_location", unreal.Vector(0, 0, 0))
sm.set_editor_property("replicates", True)                                    # der Server tauscht voll/leer, Gäste bekommen es über die Replikation
if "SkeletalMesh" in comps:                                                   # ESRPG-Komposter-Animation gehört zum alten Modell
    sk = tpl("SkeletalMesh")
    sk.set_editor_property("skeletal_mesh_asset", None)
    sk.set_editor_property("visible", False)
col = tpl("BuildCollision")
col.set_editor_property("box_extent", unreal.Vector(ext.x, ext.y, ext.z - 5))
col.set_editor_property("relative_location", unreal.Vector((b.max.x + b.min.x) / 2, (b.max.y + b.min.y) / 2, ext.z + 5))
for name, (sx, sy) in (("SupportChecker", (1, 1)), ("SupportChecker2", (1, -1)), ("SupportChecker3", (-1, -1)), ("SupportChecker4", (-1, 1))):
    if name in comps:
        tpl(name).set_editor_property("relative_location", unreal.Vector(sx * 50, sy * 40, 0))
if not any(n.startswith("AC_AshCompostLook") for n in comps):
    look = unreal.load_asset("/Game/Ash/Items/AC_AshCompostLook").generated_class()
    hh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=comps.get("ICH-DefaultSceneRoot", comps.get("DefaultSceneRoot", next(iter(comps.values())))), new_class=look, blueprint_context=bp))
    if not fail.is_empty():
        raise RuntimeError(f"{TAG}: AC_AshCompostLook nicht angehängt ({fail})")
    comps = gather()
lk = tpl(next(n for n in comps if n.startswith("AC_AshCompostLook")))
lk.set_editor_property("MeshLeer", mesh)
lk.set_editor_property("MeshVoll", unreal.load_asset(VOLL))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(f"{TAG} BP gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, Modell {[round(2 * v) for v in (ext.x, ext.y, ext.z)]} cm")

build = Table("DT_BuildingObjects")
row = dict(build.before["Building_CompostBin"])
row["StaticMesh"] = f"/Script/Engine.StaticMesh'{MESH}.SM_AshCompost_001'"
build.upsert("Building_CompostBin", row)
build.commit()
items = Table("DT_Items")
row = dict(items.before["Building_CompostBin"])
row["Icon"] = icon("/Game/Ash/UI/Icons/T_AshIcon_Building_CompostBin")
items.upsert("Building_CompostBin", row)
items.commit()
print(f"{TAG} fertig")
