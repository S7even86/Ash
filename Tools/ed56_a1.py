# ED56 Schritt 1: SaveGame-Klasse SAV_AshKopf (Kopf-Slot, nur Felder der Menue-Listen) anlegen. Play darf nicht laufen. Speichert nur SAV_AshKopf.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("ED56-A1: Play laeuft")
P = "/Game/Ash/Core/Save/SAV_AshKopf"
b = unreal.EditorAssetLibrary.load_asset(P) if unreal.EditorAssetLibrary.does_asset_exist(P) else None
if b is None:
    f = unreal.BlueprintFactory(); f.set_editor_property("parent_class", unreal.SaveGame)
    b = unreal.AssetToolsHelpers.get_asset_tools().create_asset("SAV_AshKopf", "/Game/Ash/Core/Save", unreal.Blueprint, f)
    print("ED56-A1 angelegt", b)
V = [("KVersion", "int"), ("KArt", "int"), ("KTag", "int"), ("KUhr", "float"), ("KSpielzeit", "float"), ("KHerkunft", "string"),
     ("KStufe", "int"), ("KWerDarf", "int"), ("KZuletzt", "string"), ("KSicherungen", "string", {"container": "ARRAY"}),
     ("KLevel", "int"), ("KSkillS", "int"), ("KSkillA", "int"), ("KSkillP", "int"), ("KGetragen", "string"), ("KWelt", "string")]
bt_dsl.ensure_vars(b, V)
BT.compile_blueprint(b, True)
print("ED56-A1 Variablen", [str(v) for v in BT.list_variables(b)])
print("ED56-A1 Fehler", bt_dsl.compile_errors("SAV_AshKopf")[0][-3:])
print("ED56-A1 gespeichert", unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
