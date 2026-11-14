import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
try:
    for v in BT.list_variables(bp): print("VAR", v)
except Exception as e: print("ERR", e)
bp2=unreal.load_asset("/Game/Ash/Characters/Player/Figur/BP_AshEditorFigur")
for g in BT.list_graphs(bp2): print("G2", g.get_name())
