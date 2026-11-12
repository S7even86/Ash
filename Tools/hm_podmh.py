# Pod zeigt immer die Ash-Figur (S7even 12.11.: "Tausch Manny gegen die Ash-Figur").
# Befund: BP_LobbyPod.ApplyCustomization richtet sich nach GenderType der uebergebenen Daten. Male (Dateivorgabe SAV_Customization) = UE5-Paketfigur,
# Metahuman = MH_Ash_M-Koerper + K1-Kopf, gefuehrt von derselben Manny-Leader-Pose + ABP_Retarget_Metahuman wie die Spielfigur (ThirdPersonCharacter).
# Kleinster Weg: neue Variable AshStandardData (Standard-MetaHuman-Satz = Vorgabe von BPC_LobbyComponent.PlayerCustomizationData); im Ereignis ApplyCustomization
# haengen alle Verbraucher des Parameters "Customization Data" stattdessen an dieser Variable. Alle Aufrufer (Lager, Haupt-Platz, Aussehen-Fenster) greifen dadurch.
# Das Aussehen (Kopf, Haut, Augen, Haar) kommt danach wie bei der Spielfigur aus dem Figur-Code (AshFigurCode), nicht aus dem Paket-Datensatz.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/hm_podmh.py pruefen|bauen|speichern" --project Ash --timeout 200
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "HM-PODMH"
POD = "/Game/Ash/Core/BP_LobbyPod"
LC = "/Game/Ash/Core/Components/BPC_LobbyComponent.BPC_LobbyComponent_C"
VAR = "AshStandardData"
ABSCHNITT = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")

b = unreal.load_asset(POD)
g = bt_dsl.graphs(b)["EventGraph"]


def ereignis():
    alle = BT.find_nodes(g, "")
    infos = BT.get_node_infos(alle)
    tr = [(k, i) for k, i in zip(alle, infos) if "CustomEvent" in k.get_name() and "ApplyCustomization" in str(i.type_id) + k.get_name()]
    if len(tr) != 1:
        tr = [(k, i) for k, i in zip(alle, infos) if any(str(p.name) == "Customization Data" for p in i.output_pins) and not any(str(p.name) == "Customization Data" for p in i.input_pins)]
    if len(tr) != 1:
        raise RuntimeError(f"{TAG}: Ereignis ApplyCustomization nicht eindeutig ({len(tr)})")
    return tr[0]


if ABSCHNITT == "pruefen":
    k, i = ereignis()
    pin = next(p for p in i.output_pins if str(p.name) == "Customization Data")
    ziele = list(pin.connected_pins)
    print(TAG, "Ereignis", k.get_name(), "Verbraucher", len(ziele))
    for z in ziele[:40]:
        print(TAG, "  ->", str(getattr(z, "node", z))[:120])
    try:
        print(TAG, "Variable da:", unreal.get_default_object(b.generated_class()).get_editor_property(VAR) is not None)
    except Exception as e:  # noqa: BLE001
        print(TAG, "Variable fehlt", str(e)[:60])

if ABSCHNITT == "bauen":
    st = unreal.load_object(None, "/Game/Ash/Core/Structs/S_PlayerCustomization.S_PlayerCustomization")
    bt_dsl.ensure_vars(b, [(VAR, st, {"category": "Ash"})])
    cdo = unreal.get_default_object(b.generated_class())
    lc = unreal.get_default_object(unreal.load_class(None, LC))
    cdo.set_editor_property(VAR, lc.get_editor_property("Player Customization Data"))
    print(TAG, "Vorgabe", str(cdo.get_editor_property(VAR).export_text())[-120:])
    k, i = ereignis()
    pin = next(p for p in i.output_pins if str(p.name) == "Customization Data")
    ziele = list(pin.connected_pins)
    if not ziele:
        raise RuntimeError(f"{TAG}: Parameter hat keine Verbraucher (schon umgebaut?)")
    typ = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, "Get" + VAR)]
    typ = [t for t in typ if t.endswith("Get" + VAR)]
    if len(typ) != 1:
        raise RuntimeError(f"{TAG}: Get-Knoten-Typ nicht eindeutig {typ}")
    neu = BT.get_node_infos([BT.create_node(g, typ[0], unreal.IntPoint(-400, 3000))])[0]
    aus = next(p for p in neu.output_pins if str(p.name) != "self")
    for z in ziele:
        BT.break_pins(pin.pin_id, z)
        BT.connect_pins(aus.pin_id, z)
    _, n0 = bt_dsl.compile_errors(b.get_name())
    BT.compile_blueprint(b, True)
    fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
    k2, i2 = ereignis()
    rest = len(list(next(p for p in i2.output_pins if str(p.name) == "Customization Data").connected_pins))
    print(TAG, "Fehler", fehler, "Rest am Parameter", rest, "umgehaengt", len(ziele))
    if fehler or rest:
        raise RuntimeError(f"{TAG}: Fehler {fehler} Rest {rest} - NICHT speichern")
    print(TAG, "PASSED gebaut (nicht gespeichert)")

if ABSCHNITT == "speichern":
    unreal.EditorAssetLibrary.save_loaded_asset(b, only_if_is_dirty=False)
    print(TAG, "PASSED BP_LobbyPod gespeichert")
