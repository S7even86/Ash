"""BP_AIBase: losen Knoten „SetGlobalTimeDilationForTime“ ohne Ziel und ohne Verbindungen löschen (Fehler aus dem Original,
wegen dem Play jedes Mal nachfragt). Laufzeit ändert sich nicht, der Knoten war an nichts angeschlossen.
Aufruf: <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/m0_aibase.py --timeout 120"""
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise SystemExit("Play läuft")
bp = unreal.load_asset("/Game/Ash/Characters/Enemies/AI/Characters/BP_AIBase")
weg = 0
for g in BT.list_graphs(bp):
    ns = BT.find_nodes(g) or []
    for node, info in zip(ns, BT.get_node_infos(ns) if ns else []):
        if "SetGlobalTimeDilationForTime" in str(info.type_id):
            pins = list(info.input_pins) + list(info.output_pins)
            assert not any(getattr(p, "linked_to", None) for p in pins), "Knoten ist verbunden, nicht löschen"
            BT.delete_node(node); weg += 1
print("ASH-AIBASE gelöscht", weg)
BT.compile_blueprint(bp)
print("ASH-AIBASE gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
