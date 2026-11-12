# Hals (S7even 12.11.): Im Lager-Pod haengt das Gesicht (Kopf mit Schulterkappe) am Manny-Leader CharacterMesh statt am Koerper RetargetBody
# (Spielfigur ThirdPersonCharacter: Face -> BodyMesh). Das Gesicht uebernimmt dadurch die Manny-Haltung; der Rand der Schulterkappe sitzt tiefer als der Halsausschnitt des Koerpers (rundes Halsloch).
# Pin-Chirurgie: in ApplyCustomization den Ziel-Pin "Parent" der Attach-Knoten fuer das Gesicht von GetCharacterMesh auf GetRetargetBody umhaengen.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/hm_podhals.py pruefen|bauen|speichern" --project Ash --timeout 200
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "HM-PODHALS"
POD = "/Game/Ash/Core/BP_LobbyPod"
ABSCHNITT = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset(POD)
g = bt_dsl.graphs(b)["EventGraph"]


def attach_knoten():
    alle = BT.find_nodes(g, "")
    infos = BT.get_node_infos(alle)
    by = {k.get_name(): (k, i) for k, i in zip(alle, infos)}
    out = []
    for n, (k, i) in by.items():
        if not str(i.type_id).endswith("AttachComponentToComponent"):
            continue
        pins = {str(p.name): p for p in i.input_pins}
        def quelle(pn, pins=pins):
            p = pins.get(pn)
            if p is None:
                return None
            cp = list(p.connected_pins)
            res = []
            for c in cp:
                nn = str(c.node).split(".")[-1].split(":")[-1].split("'")[0]
                res.append(f"{nn}={str(by[nn][1].type_id).split('|')[-1] if nn in by else '?'}")
            return res
        out.append((n, k, i, pins, quelle))
    return out, by


if ABSCHNITT == "pruefen":
    out, by = attach_knoten()
    print(TAG, "Attach-Knoten", len(out))
    for n, k, i, pins, quelle in out:
        print(TAG, n, "pins", list(pins), "target<-", quelle("self"), "parent<-", quelle("Parent") if "Parent" in pins else "?")

if ABSCHNITT == "bauen":
    out, by = attach_knoten()
    ziel = None
    # eindeutig: der Knoten, dessen Parent GetCharacterMesh ist UND dessen Ausgang "then" direkt vor dem Haar-Attach (Get...GetFaceComponent) steht, ist K2Node_CallFunction_38
    n38 = [t for t in out if t[0] == "K2Node_CallFunction_38"]
    if len(n38) != 1:
        raise RuntimeError(f"{TAG}: Knoten 38 fehlt")
    n, k, i, pins, quelle = n38[0]
    if not any(q.endswith("=GetCharacterMesh") for q in quelle("Parent")):
        print(TAG, "schon umgehaengt:", quelle("Parent"))
    else:
        typ = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, "GetRetargetBody")]
        typ = [t for t in typ if t.endswith("GetRetargetBody")]
        if len(typ) != 1:
            raise RuntimeError(f"{TAG}: Get-Typ nicht eindeutig {typ}")
        neu = BT.get_node_infos([BT.create_node(g, typ[0], unreal.IntPoint(-400, 3200))])[0]
        aus = next(p for p in neu.output_pins if str(p.name) != "self")
        pp = pins["Parent"]
        for c in list(pp.connected_pins):
            BT.break_pins(c, pp.pin_id)
        BT.connect_pins(aus.pin_id, pp.pin_id)
        _, n0 = bt_dsl.compile_errors(b.get_name())
        BT.compile_blueprint(b, True)
        fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
        print(TAG, "Fehler", fehler)
        if fehler:
            raise RuntimeError(f"{TAG}: Fehler {fehler} - NICHT speichern")
    out2, _ = attach_knoten()
    print(TAG, "Parent jetzt:", [t[4]("Parent") for t in out2 if t[0] == "K2Node_CallFunction_38"])
    print(TAG, "PASSED gebaut (nicht gespeichert)")

if ABSCHNITT == "speichern":
    unreal.EditorAssetLibrary.save_loaded_asset(b, only_if_is_dirty=False)
    print(TAG, "PASSED BP_LobbyPod gespeichert")
