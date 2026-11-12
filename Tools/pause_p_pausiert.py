"""P-Taste (BP_PlayerController, Input Graph) laeuft auch bei pausiertem Spiel (Execute When Paused), wie schon Escape.
Wurzel: Speicher-Umbau 9 pausiert das Spiel allein bei offenem Pausenmenue; P-Event ohne Haken kam dann nicht mehr an. Im Editor: ue_remote.py."""
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play laeuft")
P = "/Game/Ash/Core/BP_PlayerController"
bp = unreal.load_asset(P)
g = [x for x in BT.list_graphs(bp) if x.get_name() == "Input Graph"][0]
for n in BT.find_nodes(g, ""):
    if "InputKey" in n.get_class().get_name() and str(n.get_editor_property("input_key").get_editor_property("key_name")) == "P":
        n.set_editor_property("execute_when_paused", True)
        print("P gesetzt", n.get_editor_property("execute_when_paused"))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print("gespeichert", unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
