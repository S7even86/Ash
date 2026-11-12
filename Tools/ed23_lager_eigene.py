# ed23 (12.11.): Lager-Pod zeigt das gespeicherte Aussehen des eigenen Spielers.
# Ursache: BP_LobbyPod.FigurAnzeigen wendet nur den Code der Pod-Komponente AC_AshFigur an (immer leer -> Standardfigur Code [0]);
# der Code des Spielers (SAV_Customization.AshFigurCode) erreichte den Pod nie.
# Neue Funktion BPC_LobbyComponent.FigurEigene (eigener Code auf den Haupt-Pod), gerufen am Ende von CLIENTSetupMainPod (hinter LoadPlayerData).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/ed23_lager_eigene.py pruefen|bauen" --project Ash --timeout 200
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ED23"
LC = "/Game/Ash/Core/Components/BPC_LobbyComponent"
ABSCHNITT = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset(LC)
eg = bt_dsl.graphs(b)["EventGraph"]

FN = """(fn FigurEigene ()
  ; eigener Code aus der Aussehen-Datei auf den eigenen Lager-Platz; ohne Code bleibt FigurStandard (Code [0])
  (bind pod (CallFunction|FindMainPod))
  (bind code (Class|SAVCustomization|GetAshFigurCode :self (Variables|Non-Editable|GetCustomizationSave)))
  (if (> (Utilities|Array|Length code) 0)
    (Class|ACAshFigur|FigurAnwenden :self (Class|BPLobbyPod|GetAshFigur :self pod) :Code code)))"""


def kette_ende():
    """Letzter Knoten der Exec-Kette von CLIENTSetupMainPod."""
    alle = BT.find_nodes(eg, "")
    infos = BT.get_node_infos(alle)
    by = {k.get_name(): (k, i) for k, i in zip(alle, infos)}
    start = [n for n, (k, i) in by.items() if k.get_class().get_name() == "K2Node_CustomEvent" and "CLIENT Setup Main Pod" in str(k.get_node_title())]
    if len(start) != 1:
        raise RuntimeError(f"{TAG}: Event CLIENTSetupMainPod {len(start)}x")
    n = start[0]
    kette = [n]
    while True:
        then = next((p for p in by[n][1].output_pins if str(p.name) == "then"), None)
        ziele = list(then.connected_pins) if then else []
        if not ziele:
            break
        n = str(ziele[0].node).split(".")[-1].split(":")[-1].split("'")[0]
        kette.append(n)
    return kette, by


if ABSCHNITT == "pruefen":
    kette, by = kette_ende()
    print(TAG, "Kette", [str(by[n][1].type_id).split("|")[-1] for n in kette])
    print(TAG, "FigurEigene vorhanden", "FigurEigene" in bt_dsl.graphs(b))

if ABSCHNITT == "bauen":
    dsl = bt_dsl.write_fn(b, "FigurEigene", [], FN, muss=("FigurAnwenden", "GetAshFigurCode", "FindMainPod"))
    print(TAG, "Funktion ok")
    kette, by = kette_ende()
    if any("FigurEigene" in str(by[n][1].type_id) for n in kette):
        print(TAG, "Aufruf haengt schon")
    else:
        letzter = kette[-1]
        if "LoadPlayerData" not in str(by[letzter][1].type_id):
            raise RuntimeError(f"{TAG}: letzter Knoten ist {by[letzter][1].type_id}, erwartet LoadPlayerData")
        typ = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(eg, "FigurEigene")]
        typ = [t for t in typ if t.endswith("FigurEigene")]
        if len(typ) != 1:
            raise RuntimeError(f"{TAG}: Call-Typ {typ}")
        neu = BT.get_node_infos([BT.create_node(eg, typ[0], unreal.IntPoint(3000, 1200))])[0]
        ein = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec"))
        then = next(p for p in by[letzter][1].output_pins if str(p.name) == "then")
        BT.connect_pins(then.pin_id, ein.pin_id)
    _, n0 = bt_dsl.compile_errors(b.get_name())
    BT.compile_blueprint(b, True)
    fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
    kette, by = kette_ende()
    print(TAG, "Kette neu", [str(by[n][1].type_id).split("|")[-1] for n in kette], "Fehler", fehler)
    if fehler or "FigurEigene" not in str(by[kette[-1]][1].type_id):
        raise RuntimeError(f"{TAG}: Fehler {fehler} - NICHT speichern")
    print(TAG, "PASSED gebaut (nicht gespeichert)")

if ABSCHNITT == "speichern":
    unreal.EditorAssetLibrary.save_loaded_asset(b, only_if_is_dirty=False)
    print(TAG, "PASSED BPC_LobbyComponent gespeichert")
