# ed64 Befund 25: BPC_ServerSaveSystem.LoadSave prueft DoesSaveGameExist(Hauptdatei) VOR SicherLaden -> der _neu-Fallback wurde nie erreicht.
# Neu BFL_AshSicher.SlotDa(Slot)->Da (Hauptdatei ODER _neu); der Knoten in LoadSave wird dagegen getauscht.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/Save/BFL_AshSicher")
CODE = '''(fn SlotDa (Slot)
  (bind _a (SaveGame|DoesSaveGameExist Slot))
  (if _a
    (return true))
  (bind _b (SaveGame|DoesSaveGameExist (Utilities|String|Append Slot "_neu")))
  (return _b))'''
print(bt_dsl.write_fn(bp, "SlotDa", (("Slot", "string", "in"), ("Da", "bool", "out")), CODE, muss=("_neu",)))
_, n0 = bt_dsl.compile_errors(bp.get_name()); BT.compile_blueprint(bp); f, _ = bt_dsl.compile_errors(bp.get_name(), n0); print("BFL KOMPILIERFEHLER", f)
open(OUT, "w").write("ok")
