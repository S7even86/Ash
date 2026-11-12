# ed35 Teil 2: OnRep_AshFigurCode neu (eigene Figur ueberspringen; CallFunction mit Parameter schreibt der Schreiber nicht -> Code-Pin per Hand verbinden), TestX weg, kompilieren. Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED35-FIX2"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
NL = chr(10)
P = lambda i, n: next(p for p in list(i.input_pins) + list(i.output_pins) if str(p.name) == n)
if "TestX" in bt_dsl.graphs(b):
    BT.remove_function_graph(b, "TestX")
rep = NL.join(["(fn OnRep_AshFigurCode ()",
               "  (bind _p (Utilities|Casting|CastToThirdPersonCharacter (Components|GetOwner)))",
               "  (if (and (not (Variables|Ash|Figur|Intern|GetInonRep)) (not (Pawn|IsLocallyControlled _p)))",
               "    (Variables|Ash|Figur|Intern|SetInonRep true)",
               "    (CallFunction|FigurAnwenden)",
               "    (Variables|Ash|Figur|Intern|SetInonRep false)))"])
print(TAG, bt_dsl.write_fn(b, "OnRep_AshFigurCode", (), rep, muss=("IsLocallyControlled", "FigurAnwenden", "SetInonRep")).replace(NL, " | "))
g = BT.get_graph(b, "OnRep_AshFigurCode")
alle = BT.find_nodes(g, "")
inf = list(zip(alle, BT.get_node_infos(alle)))
call = [i for k, i in inf if "FigurAnwenden" in str(i.type_id)]
assert len(call) == 1
ids = [str(i.type_id) for k, i in inf]
print(TAG, "Typen", ids)
# Variable-Get-Knoten fuer AshFigurCode: Typ aus FigurLaden abschreiben
g2 = BT.get_graph(b, "FigurLaden")
a2 = BT.find_nodes(g2, "")
vt = [str(i.type_id) for k, i in zip(a2, BT.get_node_infos(a2)) if "AshFigurCode" in str(i.type_id) or "GetAshFigurCode" in str(i.type_id)]
print(TAG, "Get-Typ in FigurLaden", vt)
