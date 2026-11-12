# ed18 (12.11.): AC_AshFigur – Haar-, Bart- und Brauen-Material folgen dem gewählten Groom.
# Ursache: Die Grooms der Bauteile (Spielfigur, Lager-Pod, Aussehen-Figur) tragen aus der Vorlage Überschreib-Materialien der Standard-Frisur (Buzz Cut / Stoppelbart).
# FigurAnwenden tauscht nur Groom + Bindung; Platz 0 (Strähnen-Material) blieb Buzz Cut / Stoppeln, dazu hält SetScalarParameterValueOnMaterials das alte Material als Instanz fest.
# Fix: neue Funktion GroomMaterialFrei räumt die Überschreibungen von Haar, Bart, Brauen (Variablen Hair/Beard/Brows) leer; FigurAnwenden ruft sie direkt nach dem Setzen des Codes.
# Aufruf: Tools/hm_ue.sh "G:/Game/Tools/ed18_haar_material.py bauen|speichern|reset"   (speichern = nur AC_AshFigur; Play darf nicht laufen)
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ED18-HAAR"
MODUS = sys.argv[1] if len(sys.argv) > 1 else "bauen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
PFAD = "/Game/Ash/Characters/Player/Figur/AC_AshFigur"
bp = unreal.load_asset(PFAD)


def block(v):
    return (f"  (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Variables|Default|Get{v})) \"None\")\n"
            f"    (for _i (range (Utilities|Array|Length (Rendering|Material|GetMaterials (Variables|Default|Get{v}))))\n"
            f"      (Rendering|Material|SetMaterial (Variables|Default|Get{v}) _i)))\n")


if MODUS == "bauen":
    code = "(fn GroomMaterialFrei ()\n" + "".join(block(v) for v in ("Hair", "Beard", "Brows")) + ")"
    print(TAG, bt_dsl.write_fn(bp, "GroomMaterialFrei", (), code, muss=("SetMaterial",)))
    g = BT.get_graph(bp, "FigurAnwenden")
    if "GroomMaterialFrei" not in str(BT.read_graph_dsl(g)):
        neu, dsl = bt_dsl.hook_after(g, "SetwithNotify", "CallFunction|GroomMaterialFrei", (1800, 400))
        print(TAG, "eingehängt", "GroomMaterialFrei" in dsl)
    _, n0 = bt_dsl.compile_errors("AC_AshFigur")
    BT.compile_blueprint(bp)
    print(TAG, "Fehler", bt_dsl.compile_errors("AC_AshFigur", n0 - 0)[0][-3:])
    d = str(BT.read_graph_dsl(g))
    i = d.find("GroomMaterialFrei")
    print(TAG, d[max(0, i - 120):i + 200])
if MODUS == "speichern":
    print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_asset(PFAD, only_if_is_dirty=False))

# Teil 2 (12.11.): ohne gespeicherten Code (neues Spiel, leerer Spielstand) blieb die Spielfigur bei der Vorlage Buzz Cut / Stoppelbart, hell (hairMelanin 0.495) = fast kahl.
# FigurStandard wendet den Code (0) an (= Bürstenschnitt, Lockenbart, Schwarz wie die Standardfigur); FigurLaden ruft es direkt nach FigurVerbinden,
# ein gespeicherter Code überschreibt es danach wie bisher.
if MODUS == "standard":
    code = "(fn FigurStandard ()\n  (bind _n 0)\n  (bind _a (Utilities|Array|MakeArray _n))\n  (CallFunction|FigurAnwenden _a))"
    print(TAG, bt_dsl.write_fn(bp, "FigurStandard", (), code, muss=("FigurAnwenden",)))
    g = BT.get_graph(bp, "FigurLaden")
    if "FigurStandard" not in str(BT.read_graph_dsl(g)):
        neu, dsl = bt_dsl.hook_after(g, "FigurVerbinden", "CallFunction|FigurStandard", (2200, 400))
        print(TAG, "eingehängt", "FigurStandard" in dsl)
    _, n0 = bt_dsl.compile_errors("AC_AshFigur")
    BT.compile_blueprint(bp)
    print(TAG, "Fehler", bt_dsl.compile_errors("AC_AshFigur", n0)[0][-3:])
    print(TAG, str(BT.read_graph_dsl(g))[:1800])

# Teil 2b: der DSL-Schreiber verwirft den Aufruf FigurAnwenden (Array-Parameter) -> Knoten per Pin-Chirurgie (wie ed16)
if MODUS == "standard2":
    g = bt_dsl.ensure_fn(bp, "FigurStandard")
    alle = BT.find_nodes(g, "")
    print(TAG, [k.get_name() for k in alle])
    entry = next(k for k in alle if "FunctionEntry" in k.get_name())
    if len(alle) == 1:
        ca = BT.create_node(g, "CallFunction|FigurAnwenden", unreal.IntPoint(500, 0))
        ma = BT.create_node(g, "Utilities|Array|MakeArray", unreal.IntPoint(200, 150))
        ci, mi = BT.get_node_infos([ca])[0], BT.get_node_infos([ma])[0]
        print(TAG, "call-pins", [(str(p.name), str(p.value)) for p in ci.input_pins], "make-pins", [(str(p.name), str(p.value)) for p in list(mi.input_pins) + list(mi.output_pins)])
        ei = BT.get_node_infos([entry])[0]
        then = next(p for p in ei.output_pins if str(p.name) == "then")
        BT.connect_pins(then.pin_id, next(p for p in ci.input_pins if str(p.name) in ("execute", "exec")).pin_id)
        arr_out = next(p for p in mi.output_pins if str(p.name) == "Array")
        BT.connect_pins(arr_out.pin_id, next(p for p in ci.input_pins if str(p.name) == "Code").pin_id)
        el = next(p for p in BT.get_node_infos([ma])[0].input_pins if str(p.name).startswith("[0]"))
        BT.set_pin_value(el.pin_id, "0")
    print(TAG, str(BT.read_graph_dsl(g)))
    BT.compile_blueprint(bp)
    g2 = BT.get_graph(bp, "FigurLaden")
    if "FigurStandard" not in str(BT.read_graph_dsl(g2)):
        neu, dsl = bt_dsl.hook_after(g2, "FigurVerbinden", "CallFunction|FigurStandard", (2200, 400))
        print(TAG, "eingehängt", "FigurStandard" in dsl)
    _, n0 = bt_dsl.compile_errors("AC_AshFigur")
    BT.compile_blueprint(bp)
    print(TAG, "Fehler", bt_dsl.compile_errors("AC_AshFigur", n0)[0][-3:])
    print(TAG, str(BT.read_graph_dsl(g2))[:1500])
