# Paket 7b Task 3 (Plan docs/superpowers/plans/2026-10-03-paket7b-banditen.md): Banditen-Grundfigur.
#   /Game/Ash/Systems/Combat/AC_AshBandit           Bauteil (Logik: Tools/add_bandit.mjs) – blendet beim Start das Jess-Modell aus
#   /Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base  Kind von ESRPG BP_Character_Human_Melee:
#     BanditMesh (SkeletalMesh am Jess-Hauptmesh, Fantasy-Modell + ABP_AshBandit_Retarget), Bauteil AshBandit,
#     Fraktion Bandit + Beziehungszeile Bandit (Task 2).
#   BP_AshEnemy_Bandit_Melee/_Archer/_Leader  Rollen (Kinder der Grundfigur, Werte: Tools/setup_bandits.py)
# Mehrfach ausführbar. Aufruf: Tools/ue_remote.py G:/Game/Tools/create_bandits.py --timeout 300   (kein Play)
import unreal

TAG = "ASH-BANDITS"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
EN = "/Game/Ash/Characters/Enemies"
COMP = "/Game/Ash/Systems/Combat/AC_AshBandit"
BASE = f"{EN}/BP_AshEnemy_Bandit_Base"
MESH = "/Game/Vendor/Fantasy_Pack/Characters/Warrior/Mesh/SK_Warrior"
ABP = f"{EN}/ABP_AshBandit_Retarget"


def bp_asset(path, parent_cls):
    a = unreal.load_asset(path)
    if not a:
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", parent_cls)
        folder, name = path.rsplit("/", 1)
        a = tools.create_asset(name, folder, None, f)
        print(TAG, "angelegt", path)
    return a


def components(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_object(sdl.get_data(h))
        if o and isinstance(o, unreal.ActorComponent):
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, o))
    return out


def add(bp, parent_handle, cls, name):
    have = components(bp)
    if name in have:
        return have[name][1]
    handle, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=parent_handle, new_class=cls, blueprint_context=bp))
    if not sdl.is_handle_valid(handle):
        raise RuntimeError(f"{TAG}: {name} nicht angelegt: {fail}")
    sds.rename_subobject(handle, unreal.Text(name))
    return sdl.get_object(sdl.get_data(handle))


comp = bp_asset(COMP, unreal.ActorComponent)
unreal.BlueprintEditorLibrary.compile_blueprint(comp)
comp.modify()
eal.save_loaded_asset(comp, only_if_is_dirty=False)

base = bp_asset(BASE, unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Characters/Presets/BP_Character_Human_Melee").generated_class())
own = components(base)
mesh = add(base, own["CharacterMesh0"][0], unreal.SkeletalMeshComponent, "BanditMesh")
mesh.set_skeletal_mesh_asset(unreal.load_asset(MESH))
mesh.set_editor_property("anim_class", unreal.load_asset(ABP).generated_class())
mesh.component_tags = ["AshBanditMesh"]
add(base, sds.k2_gather_subobject_data_for_blueprint(base)[0], comp.generated_class(), "AshBandit")
unreal.BlueprintEditorLibrary.compile_blueprint(base)

cdo = unreal.get_default_object(base.generated_class())
fcls = type(cdo.get_editor_property("Faction"))   # E_Faction ist nicht unter unreal.* erreichbar, nur über einen Wert
members = {m.name: m for m in fcls} if hasattr(fcls, "__iter__") else {}
print(TAG, "E_Faction-Werte", list(members))
faction = members.get("BANDIT") or fcls.cast(6)   # Bandit = 7. Wert (Index 6, angehängt 03.10.)
cdo.set_editor_property("Faction", faction)
cdo.set_editor_property("RelationshipsHandle", unreal.DataTableRowHandle(
    data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Relationships"), row_name="Bandit"))
base.modify()
print(TAG, "Grundfigur gespeichert", eal.save_loaded_asset(base, only_if_is_dirty=False))
cdo = unreal.get_default_object(base.generated_class())
print(TAG, "Fraktion", cdo.get_editor_property("Faction"), "Beziehungen", cdo.get_editor_property("RelationshipsHandle").row_name,
      "Bauteile", sorted(components(base)))

# Rollen (Task 4b): Kinder der Grundfigur, Werte setzt Tools/setup_bandits.py
for role in ("Melee", "Archer", "Leader"):
    child = bp_asset(f"{EN}/BP_AshEnemy_Bandit_{role}", base.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(child)
    child.modify()
    print(TAG, "Rolle gespeichert", role, eal.save_loaded_asset(child, only_if_is_dirty=False))
