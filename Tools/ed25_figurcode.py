# ed25 (12.11.): Aussehen-Code der Mitspieler im Lager. Verbindet die von Hand angelegten Ereignisse SERVERFigurCode / CLIENTFigurCode (Anleitung 65).
# Ablauf: Client (FigurEigene) -> SERVERFigurCode -> FigurVerteilen (merkt den Code am Server, schickt ihn per CLIENTFigurCode an alle anderen
# und schickt dem Absender die Codes der schon Anwesenden = spaeter Beitretende) -> CLIENTFigurCode -> kurz warten (Pod laedt noch) -> FigurPodAnwenden.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/ed25_figurcode.py pruefen|funktionen|verdrahten|speichern" --project Ash --timeout 200
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ED25"
LC = "/Game/Ash/Core/Components/BPC_LobbyComponent"
ABSCHNITT = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset(LC)
eg = bt_dsl.graphs(b)["EventGraph"]

F_EIGENE = """(fn FigurEigene ()
  ; eigener Code aus der Aussehen-Datei auf den eigenen Lager-Platz und (ed25) an den Server fuer alle Mitspieler; ohne Code bleibt FigurStandard (Code [0])
  (bind pod (CallFunction|FindMainPod))
  (bind code (Class|SAVCustomization|GetAshFigurCode :self (Variables|Non-Editable|GetCustomizationSave)))
  (Development|PrintString (Utilities|String|Append "FIGURCODE eigener Code, Laenge " (Utilities|String|ToString(Integer) (Utilities|Array|Length code))) false)
  (if (> (Utilities|Array|Length code) 0)
    (Class|ACAshFigur|FigurAnwenden :self (Class|BPLobbyPod|GetAshFigur :self pod) :Code code)
    (CallFunction|SERVERFigurCode (Class|BFLLobby|GetLobbyComponent (Components|GetOwner)) code)))"""

F_VERTEILEN = """(fn FigurVerteilen (Code)
  ; laeuft am Server in der Komponente des Absenders: Code merken, an alle anderen schicken, dem Absender die Codes der anderen schicken
  (Development|PrintString (Utilities|String|Append "FIGURCODE Server verteilt, Laenge " (Utilities|String|ToString(Integer) (Utilities|Array|Length Code))) false true)
  (Variables|Ash|SetFigurCodeSrv Code)
  (bind me (Components|GetOwner))
  (bind uid (Class|BFLOnlineSystem|GetPlayerUniqueID (Utilities|Casting|CastToPlayerController me)))
  (bind alle (Actor|GetAllActorsOfClass (Variables|Non-Editable|GetLobbyController)))
  (for a alle
    (if (!= a me)
      (CallFunction|CLIENTFigurCode (Class|BFLLobby|GetLobbyComponent a) uid Code)
      (CallFunction|FigurSendenAn (Class|BFLLobby|GetLobbyComponent a) (Class|BFLLobby|GetLobbyComponent me)))))"""

F_SENDEN = """(fn FigurSendenAn (Ziel)
  ; laeuft am Server in der Komponente eines schon anwesenden Spielers: dessen gemerkten Code an die Komponente Ziel (neu Beitretender) schicken
  (if (> (Utilities|Array|Length (Variables|Ash|GetFigurCodeSrv)) 0)
    (CallFunction|CLIENTFigurCode Ziel (Class|BFLOnlineSystem|GetPlayerUniqueID (Utilities|Casting|CastToPlayerController (Components|GetOwner))) (Variables|Ash|GetFigurCodeSrv))))"""


F_ANWENDEN = """(fn FigurPodAnwenden (UID Code)
  ; Pod des Spielers mit dieser UID suchen (wie FindPlayer'sPod; der Apostroph im Namen geht im Schreiber nicht) und den Code anwenden
  (bind alle (Actor|GetAllActorsOfClass "/Game/Ash/Core/BP_LobbyPod.BP_LobbyPod_C"))
  (for p alle
    (if (Utilities|String|EqualExactly(String) (Class|BPLobbyPod|GetPlayerUniqueID :self p) UID)
      (Class|ACAshFigur|FigurAnwenden :self (Class|BPLobbyPod|GetAshFigur :self p) :Code Code)
      (Development|PrintString (Utilities|String|Append "FIGURCODE angewendet pod=" (Utilities|GetObjectName p)) false true))))"""


def ketten(g):
    alle = BT.find_nodes(g, "")
    return alle, BT.get_node_infos(alle)


def ereignis(name):
    alle, infos = ketten(eg)
    t = [(k, i) for k, i in zip(alle, infos) if str(i.type_id) == f"AddEvent|Custom|{name}"]
    if len(t) != 1:
        raise RuntimeError(f"{TAG}: Ereignis {name} {len(t)}x")
    return t[0]


def pin(info, name, seite):
    return next(p for p in (info.output_pins if seite == "out" else info.input_pins) if str(p.name) == name)


def typ(suche, ende):
    t = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(eg, suche)]
    t = [x for x in t if x.endswith(ende)]
    if len(t) != 1:
        raise RuntimeError(f"{TAG}: Knotentyp {suche}/{ende}: {t}")
    return t[0]


if ABSCHNITT == "pruefen":
    for n in ("SERVERFigurCode", "CLIENTFigurCode"):
        k, i = ereignis(n)
        print(TAG, n, "aus:", [(str(p.name), str(p.type_id), len(list(p.connected_pins))) for p in i.output_pins])
    print(TAG, "Delay-Typen", [str(getattr(x, "type_id", x)) for x in BT.find_node_types(eg, "Delay")][:8])
    print(TAG, "Funktionen", [n for n in bt_dsl.graphs(b) if "Figur" in n])

if ABSCHNITT == "funktionen":
    bt_dsl.ensure_vars(b, [("FigurCodeSrv", "int", {"container": "ARRAY", "category": "Ash"})])
    print(TAG, "Variable FigurCodeSrv ok")
    bt_dsl.ensure_fn(b, "FigurPodAnwenden", [("UID", "string"), ("Code", "int", "in", "ARRAY")])   # erst anlegen und kompilieren, sonst schreibt write_graph_dsl nichts (hm_coop3)
    bt_dsl.ensure_fn(b, "FigurVerteilen", [("Code", "int", "in", "ARRAY")])
    bt_dsl.ensure_fn(b, "FigurSendenAn", [("Ziel", b.generated_class())])
    BT.compile_blueprint(b, True)
    bt_dsl.write_fn(b, "FigurSendenAn", [("Ziel", b.generated_class())], F_SENDEN, muss=("GetFigurCodeSrv", "CLIENTFigurCode"))
    if "FigurSenden" in bt_dsl.graphs(b):   # Probe-Funktion aus einem Versuch (DSL kann Funktionen mit Array-Parameter nicht aufrufen)
        BT.remove_function_graph(b, "FigurSenden")
    # Reihenfolge: Verteilen/Anwenden zuerst (FigurEigene ruft nur das Ereignis)
    bt_dsl.write_fn(b, "FigurPodAnwenden", [("UID", "string"), ("Code", "int", "in", "ARRAY")], F_ANWENDEN, muss=("FigurAnwenden", "GetPlayerUniqueID", "PrintString"))
    bt_dsl.write_fn(b, "FigurVerteilen", [("Code", "int", "in", "ARRAY")], F_VERTEILEN, muss=("SetFigurCodeSrv", "CLIENTFigurCode"))
    dsl = bt_dsl.write_fn(b, "FigurEigene", [], F_EIGENE, muss=("FigurAnwenden", "SERVERFigurCode"))
    print(TAG, "Funktionen geschrieben")
    for n in ("FigurPodAnwenden", "FigurSendenAn", "FigurVerteilen", "FigurEigene"):
        print(str(BT.read_graph_dsl(bt_dsl.graphs(b)[n])))

if ABSCHNITT == "verdrahten":
    for n, fn, wait in (("SERVERFigurCode", "FigurVerteilen", False), ("CLIENTFigurCode", "FigurPodAnwenden", True)):
        k, i = ereignis(n)
        then = pin(i, "then", "out")
        if list(then.connected_pins):
            print(TAG, n, "ist schon verbunden")
            continue
        call = BT.get_node_infos([BT.create_node(eg, typ(fn, fn), unreal.IntPoint(4200, int(i.position.y)))])[0]
        ex = next(p for p in call.input_pins if str(p.name) in ("execute", "exec"))
        if wait:
            d = BT.get_node_infos([BT.create_node(eg, typ("Delay", "FlowControl|Delay"), unreal.IntPoint(3800, int(i.position.y)))])[0]
            print(TAG, "Delay-Pins", [(str(p.name), str(p.type_id)) for p in list(d.input_pins) + list(d.output_pins)])
            BT.connect_pins(then.pin_id, next(p for p in d.input_pins if str(p.name) in ("execute", "exec")).pin_id)
            dur = next(p for p in d.input_pins if "uration" in str(p.name))
            BT.set_pin_value(dur.pin_id, "1.5")
            BT.connect_pins(next(p for p in d.output_pins if str(p.name) in ("Completed", "then")).pin_id, ex.pin_id)
        else:
            BT.connect_pins(then.pin_id, ex.pin_id)
        for p in i.output_pins:
            if str(p.name) in ("Code", "Player Unique ID"):
                ziel = {"Code": "Code", "Player Unique ID": "UID"}[str(p.name)]
                BT.connect_pins(p.pin_id, next(q for q in call.input_pins if str(q.name) == ziel).pin_id)
    _, n0 = bt_dsl.compile_errors(b.get_name())
    BT.compile_blueprint(b, True)
    fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
    d = str(BT.read_graph_dsl(eg))
    print(TAG, "Fehler", fehler)
    print(d[d.index("(event Custom|SERVERFigurCode"):])
    if fehler:
        raise RuntimeError(f"{TAG}: Kompilierfehler - NICHT speichern")

if ABSCHNITT == "speichern":
    unreal.EditorAssetLibrary.save_loaded_asset(b, only_if_is_dirty=False)
    print(TAG, "PASSED BPC_LobbyComponent gespeichert")
