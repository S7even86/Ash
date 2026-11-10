# U5 u5.2/5.5 Teil 1 (10.11. nachts): Bauteil AC_AshKleidung neu in H:\ASH (/Game/Ash/Characters/Player/Kleidung), Listen wie
# apply_kleidung.py sie erwartet (Zeilen, Plaetze, Modelle, Masken, Materialien; feste Verweise Weiss, Unsichtbar, Bruche, BrucheMaske),
# fest an ThirdPersonCharacter als „AshKleidung“ (SubobjectDataSubsystem, Muster u5_u6_05d). Danach apply_kleidung.py (Listen einspielen) und --check.
# Die Masken-Logik (KleidungMasken) kommt in u5_u5_03_masken.py. Wiederholbar.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u5_02_ac_kleidung.py" --project Ash --timeout 180
import sys
import unreal

sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)

TAG = "ASH-U5-02"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
FOLDER = "/Game/Ash/Characters/Player/Kleidung"
PFAD = f"{FOLDER}/AC_AshKleidung"
if eal.does_asset_exist(PFAD):
    bp = unreal.load_asset(PFAD)
    print(f"{TAG} {PFAD} vorhanden")
else:
    fac = unreal.BlueprintFactory()
    fac.set_editor_property("parent_class", unreal.ActorComponent)
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("AC_AshKleidung", FOLDER, unreal.Blueprint, fac)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {PFAD} angelegt")
OBJ = unreal.Object.static_class()
L = {"container": "ARRAY", "category": "Ash|Kleidung|Listen"}
F = {"category": "Ash|Kleidung"}
bt_dsl.ensure_vars(bp, [
    ("Zeilen", "name", L), ("Plaetze", "name", L), ("Modelle", OBJ, L), ("Masken", OBJ, L), ("Materialien", OBJ, L),
    ("Weiss", OBJ, F), ("Unsichtbar", OBJ, F), ("Bruche", OBJ, F), ("BrucheMaske", OBJ, F),
    ("Body", unreal.SkeletalMeshComponent.static_class(), {"category": "Default"}),
])
eal.save_loaded_asset(bp, only_if_is_dirty=False)

# fest an ThirdPersonCharacter
tpc = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sds.k2_gather_subobject_data_for_blueprint(tpc)
namen = [str(lib.get_variable_name(sds.k2_find_subobject_data_from_handle(h))) for h in handles]
if "AshKleidung" not in namen:
    params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=bp.generated_class(), blueprint_context=tpc)
    neu, grund = sds.add_new_subobject(params)
    sds.rename_subobject(neu, "AshKleidung")
    unreal.BlueprintEditorLibrary.compile_blueprint(tpc)
    handles = sds.k2_gather_subobject_data_for_blueprint(tpc)
    namen = [str(lib.get_variable_name(sds.k2_find_subobject_data_from_handle(h))) for h in handles]
    if "AshKleidung" not in namen:
        raise RuntimeError(f"{TAG}: AshKleidung fehlt nach dem Anhängen")
    eal.save_loaded_asset(tpc, only_if_is_dirty=False)
    print(f"{TAG} Bauteil AshKleidung an ThirdPersonCharacter gehängt und gespeichert")
else:
    print(f"{TAG} Bauteil AshKleidung schon an ThirdPersonCharacter")
print(f"{TAG} PASSED – weiter: apply_kleidung.py, dann --check, dann u5_u5_03_masken.py")
