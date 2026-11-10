# U5 u6.2c (10.11.): Funktionsnamen in AC_AshFigur eindeutig machen. Der DSL-Schreiber bindet Aufrufe nur über den Funktionsnamen und
# nimmt bei gleichen Namen eine fremde Klasse (Anwenden → WBP_AshMenuItem, Anzeigen → WBP_AshSettingRow; Lehre 6c und 10.11.).
# Anwenden → FigurAnwenden, Zufall → FigurZufall, Verbinden → FigurVerbinden (rename_graph zieht die Aufruf-Knoten nach). Wiederholbar.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u6_02c_umbenennen.py" --project Ash --timeout 120
import sys
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)
TAG = "ASH-U6-02c"
bp = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
NEU = {"Anwenden": "FigurAnwenden", "Zufall": "FigurZufall", "Verbinden": "FigurVerbinden"}
gs = bt_dsl.graphs(bp)
for alt, neu in NEU.items():
    if alt in gs and neu not in gs:
        unreal.BlueprintEditorLibrary.rename_graph(gs[alt], neu)
        print(f"{TAG} {alt} -> {neu}")
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
if fehler:
    raise RuntimeError(f"{TAG}: Kompilierfehler {fehler} – NICHT gespeichert")
d = str(BT.read_graph_dsl(bt_dsl.graphs(bp)["FigurAnwenden"]))
print(f"{TAG} Graphen: {list(bt_dsl.graphs(bp))} | FigurAnwenden ruft CodeFeld: {'CodeFeld' in d}, TeilZeileVon: {'TeilZeileVon' in d}")
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} gespeichert")
