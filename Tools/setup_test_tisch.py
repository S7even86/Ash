# Testgelände (Roadmap Schritt B): BP_AshTestTisch – Tisch, auf dem Gegenstände liegen und nach dem Aufheben wiederkommen.
# Legt den BP an (Kind von Actor): Bauteil TableMesh (Brushify-Holztisch), Platte (unsichtbare Kollision der Tischplatte), Variablen Items (Array STR_Item, im Level
# einstellbar), RespawnSeconds (5), Spacing (cm), TableHeight (cm), Tmp (intern). Die Logik schreibt
# Tools/add_test_tisch.mjs (Blueprint-DSL). Wiederholbar.
# Aufruf: ue_remote.py G:/Game/Tools/setup_test_tisch.py --timeout 120   (Editor offen, kein Play)
import unreal

TAG = "ASH-TESTTISCH"
PATH = "/Game/Ash/Dev/Testgelaende/BP_AshTestTisch"
TABLE = "/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Geometry/Props/Furniture/Tables/S_TableWooden"
ITEMDATA = "/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_Item"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
if not eal.does_asset_exist(PATH):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.Actor)
    unreal.AssetToolsHelpers.get_asset_tools().create_asset(PATH.split("/")[-1], PATH.rsplit("/", 1)[0], None, f)
    print(f"{TAG} angelegt")
bp = unreal.load_asset(PATH)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
names = {}
for h in handles:
    o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
    if o is not None:
        names[o.get_name().replace("_GEN_VARIABLE", "")] = h
if "TableMesh" not in names:
    h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=unreal.StaticMeshComponent, blueprint_context=bp))
    if not fail.is_empty():
        raise RuntimeError(f"{TAG}: Bauteil nicht angelegt {fail}")
    sds.rename_subobject(h, unreal.Text("TableMesh"))
    names["TableMesh"] = h
mesh = unreal.load_asset(TABLE)
tm = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(names["TableMesh"]), bp)
tm.set_editor_property("static_mesh", mesh)
b = mesh.get_bounding_box()
height = b.max.z
# Das Brushify-Modell fängt Gegenstände nicht auf (fielen im Test durch): unsichtbare Kollisionsplatte in Größe der Tischplatte
if "Platte" not in names:
    h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=unreal.BoxComponent, blueprint_context=bp))
    if not fail.is_empty():
        raise RuntimeError(f"{TAG}: Platte nicht angelegt {fail}")
    sds.rename_subobject(h, unreal.Text("Platte"))
    names["Platte"] = h
pl = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(names["Platte"]), bp)
pl.set_editor_property("box_extent", unreal.Vector((b.max.x - b.min.x) / 2, (b.max.y - b.min.y) / 2, 3.0))
pl.set_editor_property("relative_location", unreal.Vector((b.max.x + b.min.x) / 2, (b.max.y + b.min.y) / 2, height - 3.0))
pl.set_collision_profile_name("BlockAll")
pl.set_editor_property("hidden_in_game", True)
print(f"{TAG} Tisch {b.min} .. {b.max}")

struct = unreal.load_asset(ITEMDATA)
want = {
    "Items": bel.get_array_type(bel.get_struct_type(struct)),
    "RespawnSeconds": bel.get_basic_type_by_name("real"),
    "Spacing": bel.get_basic_type_by_name("real"),
    "TableHeight": bel.get_basic_type_by_name("real"),
    "Tmp": bel.get_array_type(bel.get_struct_type(struct)),   # ein Eintrag für ESRPG SpawnItems
}
for n, t in want.items():
    if n in bel.list_member_variable_names(bp):
        bel.change_member_variable_type(bp, n, t)
    else:
        bel.add_member_variable(bp, n, t)
for n in ("Items", "RespawnSeconds", "Spacing", "TableHeight"):
    bel.set_blueprint_variable_instance_editable(bp, n, True)
bel.compile_blueprint(bp)
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("RespawnSeconds", 5.0)
cdo.set_editor_property("Spacing", 45.0)
cdo.set_editor_property("TableHeight", float(height) + 2.0)
cdo.set_editor_property("replicates", True)
bel.compile_blueprint(bp)
print(f"{TAG} gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, Tischhöhe {height:.1f}")
