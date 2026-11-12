# Lager-Ruestung (S7even 12.11.): BPC_LobbyComponent ruft im Paket LoadPlayerData VOR ApplyCustomization (CLIENTLoadPod und CLIENTSetupMainPod) ->
# ApplyArmor sucht das Kleidungs-Mesh mit dem alten GenderType, Hemd fehlt im Lager. Wie in FensterPod (Commit 76e624e7f): erst Aussehen, dann Spielerdaten.
# Pin-Chirurgie: Vorgaenger -> Apply -> LoadPlayerData -> (was nach Apply kam). Wiederholbar (schon richtige Reihenfolge wird erkannt).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/hm_lagerreihe.py pruefen|bauen|speichern" --project Ash --timeout 200
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "HM-LAGERREIHE"
LC = "/Game/Ash/Core/Components/BPC_LobbyComponent"
ABSCHNITT = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")

b = unreal.load_asset(LC)
g = bt_dsl.graphs(b)["EventGraph"]


def paare():
    alle = BT.find_nodes(g, "")
    infos = BT.get_node_infos(alle)
    by = {k.get_name(): (k, i) for k, i in zip(alle, infos)}
    lpd = [n for n, (k, i) in by.items() if str(i.type_id).endswith("|LoadPlayerData")]
    app = [n for n, (k, i) in by.items() if str(i.type_id).endswith("|ApplyCustomization")]
    return by, lpd, app


def pin(i, name, ausg):
    return next(p for p in (i.output_pins if ausg else i.input_pins) if str(p.name) == name)


def knoten(p):
    return p.node.get_name()


if ABSCHNITT in ("pruefen", "bauen"):
    by, lpd, app = paare()
    print(TAG, "LoadPlayerData", lpd, "ApplyCustomization", app)
    todo, fertig = [], []
    for n in lpd:
        k, i = by[n]
        then = pin(i, "then", True)
        ziele = list(then.connected_pins)
        if len(ziele) == 1 and knoten(ziele[0]) in app:
            todo.append((n, knoten(ziele[0])))
        else:
            fertig.append((n, [knoten(z) for z in ziele]))
    print(TAG, "falsche Reihenfolge (LoadPlayerData -> Apply):", todo, "| sonst:", fertig)
    if ABSCHNITT == "bauen":
        _, n0 = bt_dsl.compile_errors(b.get_name())
        for ln, an in todo:
            lk, li = by[ln]
            ak, ai = by[an]
            l_exe, l_then = pin(li, "execute", False), pin(li, "then", True)
            a_exe, a_then = pin(ai, "execute", False), pin(ai, "then", True)
            vorg = list(l_exe.connected_pins)
            nach = list(a_then.connected_pins)
            if len(vorg) != 1:
                raise RuntimeError(f"{TAG}: {ln} hat {len(vorg)} Vorgaenger")
            BT.break_pins(vorg[0], l_exe.pin_id)
            BT.break_pins(l_then.pin_id, a_exe.pin_id)
            for z in nach:
                BT.break_pins(a_then.pin_id, z)
            BT.connect_pins(vorg[0], a_exe.pin_id)
            BT.connect_pins(a_then.pin_id, l_exe.pin_id)
            for z in nach:
                BT.connect_pins(l_then.pin_id, z)
            print(TAG, f"getauscht {ln}/{an}, Nachfolger {len(nach)}")
        BT.compile_blueprint(b, True)
        fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
        by2, lpd2, app2 = paare()
        for n in lpd2:
            k, i = by2[n]
            print(TAG, "danach", n, "-> then", [knoten(z) for z in pin(i, "then", True).connected_pins], "| Vorgaenger", [knoten(z) for z in pin(i, "execute", False).connected_pins])
        print(TAG, "Fehler", fehler)
        if fehler:
            raise RuntimeError(f"{TAG}: Kompilierfehler {fehler} - NICHT speichern")
        print(TAG, "PASSED gebaut (nicht gespeichert)")

if ABSCHNITT == "speichern":
    unreal.EditorAssetLibrary.save_loaded_asset(b, only_if_is_dirty=False)
    print(TAG, "PASSED BPC_LobbyComponent gespeichert")
