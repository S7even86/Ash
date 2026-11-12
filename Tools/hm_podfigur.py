# Lager-Haare (S7even 12.11.): Lager-Pods bekommen Haar, Bart und Brauen aus dem Paket (Hair_S_BuzzCut usw.) ungefaerbt; AC_AshFigur (Farbe, Kopf, Augen)
# lief bisher nur im Aussehen-Fenster. Neue Pod-Funktion FigurAnzeigen verbindet AshFigur mit den Pod-Bauteilen und wendet den Code der Komponente an;
# sie wird am Ende des Metahuman-Zweigs von ApplyCustomization (hinter dem Faerben von Haar/Bart/Brauen) gerufen.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/hm_podfigur.py pruefen|bauen|speichern" --project Ash --timeout 200
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "HM-PODFIGUR"
POD = "/Game/Ash/Core/BP_LobbyPod"
ABSCHNITT = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset(POD)
gs = bt_dsl.graphs(b)
g = gs["EventGraph"]

FN = """(fn FigurAnzeigen ()
  (bind ac (Variables|Default|GetAshFigur))
  (Class|ACAshFigur|FigurVerbinden :self ac :Body (Utilities|Casting|CastToSkeletalMeshComponent :Object (Variables|Default|GetRetargetBody)) :Face (Utilities|Casting|CastToSkeletalMeshComponent :Object (Variables|Default|GetFaceComponent)) :Hair (Utilities|Casting|CastToGroomComponent :Object (Variables|Default|GetHairComponent)) :Beard (Utilities|Casting|CastToGroomComponent :Object (Variables|Default|GetBeardComponent)) :Brows (Utilities|Casting|CastToGroomComponent :Object (Variables|Default|GetEyebrowsComponent)))
  (Class|ACAshFigur|FigurAnwenden :self ac :Code (Class|ACAshFigur|GetAshFigurCode :self ac)))"""


def knoten():
    alle = BT.find_nodes(g, "")
    infos = BT.get_node_infos(alle)
    return {k.get_name(): (k, i) for k, i in zip(alle, infos)}


def nn(c):
    return str(c.node).split(".")[-1].split(":")[-1].split("'")[0]


if ABSCHNITT == "pruefen":
    by = knoten()
    for n, (k, i) in by.items():
        if str(i.type_id).endswith("SetDynamicMaterial"):
            ziele = [(p.name, [(nn(c), str(by[nn(c)][1].type_id).split("|")[-1]) for c in p.connected_pins]) for p in i.output_pins if str(p.name) == "then"]
            ein = [(p.name, [nn(c) for c in p.connected_pins]) for p in i.input_pins if str(p.name) == "execute"]
            print(TAG, n, "then->", ziele, "execute<-", ein)

if ABSCHNITT == "bauen":
    dsl = bt_dsl.write_fn(b, "FigurAnzeigen", [], FN, muss=("FigurVerbinden", "FigurAnwenden"))
    print(TAG, "Funktion ok")
    ziel = sys.argv[2]   # Knotenname des SetDynamicMaterial (Haare/Bart/Brauen faerben), hinter dem gerufen wird
    by = knoten()
    k, i = by[ziel]
    then = next(p for p in i.output_pins if str(p.name) == "then")
    folge = list(then.connected_pins)
    typ = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, "FigurAnzeigen")]
    typ = [t for t in typ if t.endswith("FigurAnzeigen")]
    if len(typ) != 1:
        raise RuntimeError(f"{TAG}: Call-Typ nicht eindeutig {typ}")
    neu = BT.get_node_infos([BT.create_node(g, typ[0], unreal.IntPoint(2400, 3200))])[0]
    ein = next(p for p in neu.input_pins if str(p.name) == "execute")
    aus = next(p for p in neu.output_pins if str(p.name) == "then")
    for c in folge:
        BT.break_pins(then.pin_id, c)
        BT.connect_pins(aus.pin_id, c)
    BT.connect_pins(then.pin_id, ein.pin_id)
    _, n0 = bt_dsl.compile_errors(b.get_name())
    BT.compile_blueprint(b, True)
    fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
    print(TAG, "Fehler", fehler, "umgehaengt", len(folge))
    if fehler:
        raise RuntimeError(f"{TAG}: Fehler {fehler} - NICHT speichern")
    print(TAG, "PASSED gebaut (nicht gespeichert)")

if ABSCHNITT == "speichern":
    unreal.EditorAssetLibrary.save_loaded_asset(b, only_if_is_dirty=False)
    print(TAG, "PASSED BP_LobbyPod gespeichert")
