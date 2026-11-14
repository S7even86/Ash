"""ed59: DSL-Versuche fuer KamerasFrei (nur Probe, speichert nichts)."""
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
g = {x.get_name(): x for x in BT.list_graphs(bp)}["KamerasFrei"]
HEAD = '(fn KamerasFrei ()\n  (bind outactors (Actor|GetAllActorsOfClass "/Script/Engine.CameraActor"))'
C = '(Actor|GetComponentByClass cam "/Script/Engine.CameraComponent")'
VAR = [
    HEAD + ")",
    HEAD + "\n  (for cam outactors\n    (Camera|SetFieldOfView " + C + " 57.0)))",
    HEAD + "\n  (for cam outactors\n    (Class|CameraComponent|SetConstrainAspectRatio false " + C + ")))",
    HEAD + "\n  (for cam outactors\n    (Class|CameraComponent|SetConstrainAspectRatio true " + C + ")))",
]
for code in VAR:
    BT.write_graph_dsl(g, code)
    print(len(str(BT.read_graph_dsl(g))))
