# Werkbank und Truhe (Asset-Leiter Block B, S7even 07.10. morgens: „Werkbank sieht man im Spiel nicht“): ESRPG blendet nach dem
# Bauen das Standmodell aus und zeigt das Skelett-Modell (UpdateBuildedMeshes im Eltern-BeginPlay); die Ash-Kinder haben kein
# Skelett mehr. Der DSL kann keinen „Parent: BeginPlay“-Knoten schreiben, darum ein kleines Bauteil AC_AshShowStaticMesh
# (Logik: Tools/add_show_static_mesh.mjs – 0,1 s nach dem Start Standmodell einblenden, Skelett-Bauteil aus), angehängt an
# BP_AshWorkbench und BP_AshChest. Mehrfach ausführbar. Editor offen, kein Play.
# Ablauf: dieses Skript (legt an, hängt an) → MSYS_NO_PATHCONV=1 node Tools/add_show_static_mesh.mjs → dieses Skript (speichern)
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_show_static_mesh.py --timeout 120
import unreal

TAG = "ASH-SHOWMESH"
COMP = "/Game/Ash/Items/AC_AshShowStaticMesh"
HOSTS = ["/Game/Ash/Items/BP_AshWorkbench", "/Game/Ash/Items/BP_AshChest", "/Game/Ash/Items/Grindstone/BP_AshGrindstone", "/Game/Ash/Items/BP_AshFurnace", "/Game/Ash/Systems/Farming/BP_AshCompostBin"]
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
if not eal.does_asset_exist(COMP):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.ActorComponent)
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("AC_AshShowStaticMesh", "/Game/Ash/Items", None, f)
    print(f"{TAG} AC_AshShowStaticMesh angelegt")
comp_bp = unreal.load_asset(COMP)
unreal.BlueprintEditorLibrary.compile_blueprint(comp_bp)
comp_bp.modify()
saved = [("AC_AshShowStaticMesh", eal.save_loaded_asset(comp_bp, only_if_is_dirty=False))]
for host in HOSTS:
    bp = unreal.load_asset(host)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    names = []
    for h in handles:
        obj = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if obj:
            names.append(obj.get_name().replace("_GEN_VARIABLE", ""))
    if "AshShowStaticMesh" not in names:
        params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=comp_bp.generated_class(), blueprint_context=bp)
        handle, fail = sds.add_new_subobject(params)
        if not sdl.is_handle_valid(handle):
            raise RuntimeError(f"{TAG}: Bauteil an {bp.get_name()} nicht angelegt: {fail}")
        sds.rename_subobject(handle, unreal.Text("AshShowStaticMesh"))
        print(f"{TAG} {bp.get_name()}: Bauteil AshShowStaticMesh angehängt")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    saved.append((bp.get_name(), eal.save_loaded_asset(bp, only_if_is_dirty=False)))
print(f"{TAG} gespeichert: {saved}")
