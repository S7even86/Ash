import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
b = unreal.load_asset("/Game/Ash/Core/Save/BFL_AshSicher")
prm = [("Slot", "string"), ("Ok", "bool", "out")]
bt_dsl.ensure_fn(b, "SicherLoeschen", prm); BT.compile_blueprint(b, True)
print(bt_dsl.write_fn(b, "SicherLoeschen", prm, """(fn SicherLoeschen (Slot)
  ; echter Slot und Neben-Slot <Slot>_neu zusammen loeschen (sonst bliebe eine Geister-Welt/-Figur zum Rueckfall)
  (bind a (SaveGame|DeleteGameInSlot Slot))
  (bind b2 (SaveGame|DeleteGameInSlot (Utilities|String|Append Slot "_neu")))
  (return a))""", muss=("_neu", "DeleteGameInSlot")))
print("ED55-A4 save", unreal.EditorAssetLibrary.save_asset("/Game/Ash/Core/Save/BFL_AshSicher", only_if_is_dirty=False))
