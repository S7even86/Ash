# ed38 (13.11.): AC_AshFigur - Kopf der eigenen Figur in der Ich-Sicht unsichtbar (Wimpern sichtbar, Kopfschatten fehlt).
# Beleg (Play L_AshTests): Gesicht, Haar, Bart, Brauen, Wimpern haben von Anfang an owner_no_see=False und cast_hidden_shadow=False, obwohl
# FirstPersonView=True; ein manueller Aufruf AshHeadForOwner(true) setzt alle Flags. AC_AshFigur setzt die Bauteile nach (FigurHaarLod, Gruppen/Bindung).
# Fix: neue Funktion FigurKopfOwner (je Kopfteil owner_no_see + cast_hidden_shadow, nur fuer die lokal gesteuerte Figur) am Ende von FigurAnwenden.
# (Fremde Figuren und Pods: IsLocallyControlled falsch, nichts geaendert. Der DSL-Schreiber kann keine fremden Variablen-Getter, darum Ich-Sicht = lokal gesteuert.)
# Speichert NICHT. Aufruf: hm_ue.sh "G:/Game/Tools/ed38_fix1.py"   (Play darf nicht laufen)
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED38-FIX"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
NL = chr(10)
def teil(v):
    return NL.join([f"    (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Variables|Default|Get{v})) \"None\")",
                    f"      (Rendering|SetOwnerNoSee (Variables|Default|Get{v}) true)",
                    f"      (Rendering|SetCastHiddenShadow (Variables|Default|Get{v}) true))"])
owner = NL.join(["(fn FigurKopfOwner ()",
                 "  (bind _t (Utilities|Casting|CastToThirdPersonCharacter (Components|GetOwner)))",
                 "  (if (Pawn|IsLocallyControlled _t)"] + [teil(v) for v in ("Face", "Hair", "Beard", "Brows", "Lashes")]) + "))"
print(TAG, bt_dsl.write_fn(b, "FigurKopfOwner", (), owner, muss=("GetLashes", "IsLocallyControlled", "SetCastHiddenShadow")))
g = BT.get_graph(b, "FigurAnwenden")
alle = BT.find_nodes(g, "")
inf = list(zip(alle, BT.get_node_infos(alle)))
haar = [(k, i) for k, i in inf if "FigurHaarLod" in str(i.type_id)]
if len(haar) != 1 or any("FigurKopfOwner" in str(i.type_id) for k, i in inf):
    raise RuntimeError(f"{TAG}: FigurHaarLod-Aufrufe {len(haar)} oder FigurKopfOwner schon da")
hi = haar[0][1]
then = next(p for p in hi.output_pins if str(p.name) == "then")
if list(then.connected_pins):
    raise RuntimeError(f"{TAG}: then-Pin von FigurHaarLod ist nicht frei")
neu = BT.get_node_infos([BT.create_node(g, "CallFunction|FigurKopfOwner", unreal.IntPoint(9000, 9000))])[0]
exe = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec"))
BT.connect_pins(then.pin_id, exe.pin_id)
_, n0 = bt_dsl.compile_errors("AC_AshFigur")
BT.compile_blueprint(b)
fehler, _ = bt_dsl.compile_errors("AC_AshFigur", n0)
dsl = str(BT.read_graph_dsl(g))
print(TAG, "Ende FigurAnwenden:", dsl[-200:])
print(TAG, "Kompilierfehler:", fehler)
print(TAG, "FigurKopfOwner Aufrufe:", dsl.count("FigurKopfOwner"))
