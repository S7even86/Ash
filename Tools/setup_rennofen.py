# Kapitel 16 (29.10.): Schmelzofen bekommt das Rennofen-Modell (S7even „Passt so“), nach dem Muster von Tools/setup_charcoalkiln.py.
#  BP_AshFurnace (Kind von ESRPG BP_Building_Furnace, Tools/setup_station_level.py): Modell SM_AshFurnace_001 (Tools/build_rennofen.py,
#  Schlackenbogen −Y), ESRPG-Ofenklappe (SK_Furnace_001) aus, Baukollision/Stützpunkte auf das Modell, ESRPG-Feuer (PS_Fire) und Licht
#  in den Bogen (beide schaltet ESRPG weiter über den Brennstoff), Rauch aus der Gicht (Niagara, Tag „AshAktiv“, schaltet AC_AshCraftLook
#  auf dem Server, solange der Ofen arbeitet). Bauzeile Building_Furnace: Vorschau-Modell; Gegenstand Building_Furnace: Symbol
#  T_AshIcon_Building_Furnace (vorher mit dem Symbol-Wrapper aus SM_AshFurnace_001 rendern).
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_rennofen.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-RENNOFEN-BP"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BP = "/Game/Ash/Items/BP_AshFurnace"
MESH = "/Game/Ash/Items/Furnace/SM_AshFurnace_001"
FX = "/Game/Vendor/MedievalGameEnvironment/Effects/"
BOGEN = unreal.Vector(0, -40, 14)                                             # Schlackenbogen (build_rennofen.py: Bogen −Y, Scheitel 40)

bp = unreal.load_asset(BP)
mesh = unreal.load_asset(MESH)
b = mesh.get_bounding_box()
ext = unreal.Vector((b.max.x - b.min.x) / 2, (b.max.y - b.min.y) / 2, (b.max.z - max(b.min.z, 0)) / 2)


def gather():
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), h)
    return out


comps = gather()


def tpl(name):
    o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(comps[name]), bp)
    if o.get_outer().get_name() != bp.generated_class().get_name():
        raise RuntimeError(f"{TAG}: {name} gehört nicht dem Kind")
    return o


sm = tpl("StaticMesh")
sm.set_editor_property("static_mesh", mesh)
sm.set_editor_property("relative_location", unreal.Vector(0, 0, 0))
sk = tpl("SkeletalMesh")                                                      # ESRPG-Ofenklappe gehört zum alten Modell
sk.set_editor_property("skeletal_mesh_asset", None)
sk.set_editor_property("visible", False)
col = tpl("BuildCollision")
col.set_editor_property("box_extent", unreal.Vector(ext.x, ext.y, ext.z - 5))
col.set_editor_property("relative_location", unreal.Vector((b.max.x + b.min.x) / 2, (b.max.y + b.min.y) / 2, ext.z + 5))
for name, (sx, sy) in (("SupportChecker", (1, 1)), ("SupportChecker2", (1, -1)), ("SupportChecker3", (-1, -1)), ("SupportChecker4", (-1, 1))):
    if name in comps:
        tpl(name).set_editor_property("relative_location", unreal.Vector(sx * 40, sy * 40, 5))
fe = tpl("FireParticles")
fe.set_editor_property("relative_location", BOGEN)
fe.set_editor_property("relative_scale3d", unreal.Vector(0.35, 0.35, 0.35))
li = tpl("Light")
li.set_editor_property("relative_location", BOGEN + unreal.Vector(0, -15, 12))
li.set_editor_property("attenuation_radius", 300.0)
li.set_editor_property("intensity", 60.0)

if not any(n.startswith("AC_AshCraftLook") for n in comps):
    look = unreal.load_asset("/Game/Ash/Items/AC_AshCraftLook").generated_class()
    hh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=comps.get("ICH-DefaultSceneRoot", comps.get("DefaultSceneRoot")), new_class=look, blueprint_context=bp))
    if not fail.is_empty():
        raise RuntimeError(f"{TAG}: AC_AshCraftLook nicht angehängt ({fail})")
    comps = gather()
lk = tpl(next(n for n in comps if n.startswith("AC_AshCraftLook")))
lk.set_editor_property("MeshLeer", mesh)
lk.set_editor_property("MeshAktiv", mesh)
if "AshRauch" not in comps:
    hh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=comps.get("ICH-DefaultSceneRoot", comps.get("DefaultSceneRoot")), new_class=unreal.NiagaraComponent, blueprint_context=bp))
    if not fail.is_empty():
        raise RuntimeError(f"{TAG}: AshRauch nicht angehängt ({fail})")
    sds.rename_subobject(hh, unreal.Text("AshRauch"))
    comps = gather()
nc = tpl("AshRauch")
nc.set_editor_property("asset", unreal.load_asset(FX + "NS_Smoke"))
nc.set_editor_property("auto_activate", False)
nc.set_editor_property("replicates", True)                                    # bIsActive repliziert: der Server schaltet, Gäste sehen es
nc.set_editor_property("component_tags", ["AshAktiv"])
nc.set_editor_property("relative_location", unreal.Vector(0, 0, 178))
nc.set_editor_property("relative_scale3d", unreal.Vector(0.7, 0.7, 0.7))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(f"{TAG} BP gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, Modell {[round(2 * v) for v in (ext.x, ext.y, ext.z)]} cm")

build = Table("DT_BuildingObjects")                                           # Vorschau beim Setzen
row = dict(build.before["Building_Furnace"])
row["StaticMesh"] = f"/Script/Engine.StaticMesh'{MESH}.SM_AshFurnace_001'"
build.upsert("Building_Furnace", row)
build.commit()
items = Table("DT_Items")                                                     # Symbol: neu gerendert aus dem Rennofen (Ash-Symbol statt ESRPG T_Icon_Furnace)
row = dict(items.before["Building_Furnace"])
row["Icon"] = icon("/Game/Ash/UI/Icons/T_AshIcon_Building_Furnace")
items.upsert("Building_Furnace", row)
items.commit()
print(f"{TAG} fertig")
