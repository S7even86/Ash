# ed29 (12.11.): Lager-Fixes A1 (Mitspieler-Codes gehen verloren), A2 (Server prueft), A4 (leerer Code -> [0]), A3 (Absender-Vergleich), A10 (alle ungueltigen Pods),
# A15 (Funktion FigurAktualisieren). BPC_LobbyComponent im Speicher umbauen, kompilieren, NICHT speichern (Speichern: ed29_speichern.py).
# Abschnitte: pruefen | funktionen | ereignisse | alles      Aufruf: Tools/hm_ue.sh "G:/Game/Tools/ed29_bau_lc.py alles" 300 3
import sys, importlib
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib; importlib.reload(ed29_lib)
from ed29_lib import *

TAG = "ED29"
AB = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset(LC)
PODC = '"/Game/Ash/Core/BP_LobbyPod.BP_LobbyPod_C"'

F_ANWENDEN = f"""(fn FigurPodAnwenden (UID Code)
  ; A1 (ed29): Code unter der UID vormerken (Text "a,b,c,"), dann alle vorgemerkten auf belegte Pods anwenden. Pod noch nicht geladen: bleibt vorgemerkt, CLIENTLoadPod/CLIENTSetupMainPod wenden spaeter an.
  (Variables|Ash|SetFigurTmpText "")
  (for c Code
    (Variables|Ash|SetFigurTmpText (Utilities|String|Append (Variables|Ash|GetFigurTmpText) (Utilities|String|Append (Utilities|String|ToString(Integer) c) ","))))
  (Utilities|Map|Add (Variables|Ash|GetFigurWartend) UID (Variables|Ash|GetFigurTmpText))
  (CallFunction|FigurWartendAnwenden))"""

F_WARTEND = f"""(fn FigurWartendAnwenden ()
  ; A1 (ed29): jeden vorgemerkten Code auf den belegten Pod mit derselben UID anwenden und danach aus der Vormerkung nehmen
  (bind alle (Actor|GetAllActorsOfClass {PODC}))
  (for uid (Utilities|Map|Keys (Variables|Ash|GetFigurWartend))
    (for p alle
      (if (and (Class|BPLobbyPod|GetIsOccupied :self p) (Utilities|String|EqualExactly(String) (Class|BPLobbyPod|GetPlayerUniqueID :self p) uid))
        (bind teile (Utilities|String|ParseIntoArray (Utilities|Map|Find (Variables|Ash|GetFigurWartend) uid) "," true))
        (Utilities|Array|Clear (Variables|Ash|GetFigurTmpCode))
        (for t teile
          (Utilities|Array|Add (Variables|Ash|GetFigurTmpCode) (Utilities|String|StringToInteger t)))
        (Class|ACAshFigur|FigurAnwenden :self (Class|BPLobbyPod|GetAshFigur :self p) :Code (Variables|Ash|GetFigurTmpCode))
        (Utilities|Map|Remove (Variables|Ash|GetFigurWartend) uid)
        (Development|PrintString (Utilities|String|Append "FIGURCODE angewendet pod=" (Utilities|GetObjectName p)) false true)))))"""

F_VERTEILEN = f"""(fn FigurVerteilen (Code)
  ; A2 (ed29): am Server pruefen – Laenge hoechstens 18, kein Wert unter 0, hoechstens ein Aufruf je 0,5 s je Komponente; Verstoesse ins Log
  (bind jetzt (Utilities|Time|GetTimeSeconds))
  (bind laenge (Utilities|Array|Length Code))
  (bind (minidx minwert) (Math|Integer|MinOfIntArray Code))
  (if (> laenge 18)
    (Development|PrintString (Utilities|String|Append "FIGURCODE verworfen, zu lang: Laenge " (Utilities|String|ToString(Integer) laenge)) false true)
    (return))
  (if (< minwert 0)
    (Development|PrintString (Utilities|String|Append "FIGURCODE verworfen, Wert unter 0: " (Utilities|String|ToString(Integer) minwert)) false true)
    (return))
  (if (and (> (Variables|Ash|GetFigurLetzte) 0.0) (< (- jetzt (Variables|Ash|GetFigurLetzte)) 0.5))
    (Development|PrintString "FIGURCODE verworfen, zu schnell hintereinander (unter 0,5 s)" false true)
    (return))
  (Variables|Ash|SetFigurLetzte jetzt)
  (Development|PrintString (Utilities|String|Append "FIGURCODE Server verteilt, Laenge " (Utilities|String|ToString(Integer) laenge)) false true)
  (Variables|Ash|SetFigurCodeSrv Code)
  (bind me (Components|GetOwner))
  (bind uid (Class|BFLOnlineSystem|GetPlayerUniqueID (Utilities|Casting|CastToPlayerController me)))
  (bind alle (Actor|GetAllActorsOfClass (Variables|Non-Editable|GetLobbyController)))
  (for a alle
    (if (!= a me)
      (CallFunction|CLIENTFigurCode (Class|BFLLobby|GetLobbyComponent a) uid Code)
      (CallFunction|FigurSendenAn (Class|BFLLobby|GetLobbyComponent a) (Class|BFLLobby|GetLobbyComponent me)))))"""

F_EIGENE = """(fn FigurEigene ()
  ; eigener Code aus der Aussehen-Datei auf den eigenen Lager-Platz und an den Server fuer alle Mitspieler; A4 (ed29): ohne Code geht [0] (Standard) hinaus, damit kein Pod das alte Aussehen behaelt
  (bind pod (CallFunction|FindMainPod))
  (bind code (Class|SAVCustomization|GetAshFigurCode :self (Variables|Non-Editable|GetCustomizationSave)))
  (bind laenge (Utilities|Array|Length code))
  (Development|PrintString (Utilities|String|Append "FIGURCODE eigener Code, Laenge " (Utilities|String|ToString(Integer) laenge)) false)
  (if (> laenge 0)
    (Class|ACAshFigur|FigurAnwenden :self (Class|BPLobbyPod|GetAshFigur :self pod) :Code code)
    (CallFunction|SERVERFigurCode (Class|BFLLobby|GetLobbyComponent (Components|GetOwner)) code))
  (if (<= laenge 0)
    (CallFunction|SERVERFigurCode (Class|BFLLobby|GetLobbyComponent (Components|GetOwner)) (Utilities|Array|MakeArray 0))))"""

F_AKTUALISIEREN = """(fn FigurAktualisieren ()
  ; A15 (ed29): nach dem Speichern im Lager-Aussehen-Fenster: Datei neu lesen, eigenen Pod aktualisieren und neuen Code an alle schicken
  (CallFunction|LoadCustomization)
  (CallFunction|FigurEigene))"""

if AB in ("pruefen",):
    print(TAG, "Variablen", [str(getattr(v, "name", v)) for v in BT.list_variables(b)][-6:])
    print(TAG, "Graphen", [n for n in bt_dsl.graphs(b) if "Figur" in n])

if AB in ("funktionen", "alles", "eigene"):
    bt_dsl.ensure_vars(b, [
        ("FigurWartend", "string", {"container": "MAP", "category": "Ash"}),
        ("FigurTmpText", "string", {"category": "Ash"}),
        ("FigurTmpCode", "int", {"container": "ARRAY", "category": "Ash"}),
        ("FigurLetzte", "float", {"category": "Ash"}),
    ])
    print(TAG, "Variablen ok")
    if AB == "eigene":
        bt_dsl.write_fn(b, "FigurEigene", [], F_EIGENE, muss=("FigurAnwenden", "SERVERFigurCode", "MakeArray"))
        bt_dsl.write_fn(b, "FigurAktualisieren", [], F_AKTUALISIEREN, muss=("LoadCustomization", "FigurEigene"))
        for n in ("FigurEigene", "FigurAktualisieren"):
            print(TAG, "DSL", n, str(BT.read_graph_dsl(bt_dsl.graphs(b)[n])).replace(chr(10), " | ")[:3000])
        raise SystemExit
    bt_dsl.ensure_fn(b, "FigurWartendAnwenden", [])
    bt_dsl.ensure_fn(b, "FigurAktualisieren", [])
    BT.compile_blueprint(b, True)
    bt_dsl.write_fn(b, "FigurWartendAnwenden", [], F_WARTEND, muss=("FigurAnwenden", "Remove", "ParseIntoArray", "GetIsOccupied"))
    bt_dsl.write_fn(b, "FigurPodAnwenden", [("UID", "string"), ("Code", "int", "in", "ARRAY")], F_ANWENDEN, muss=("FigurWartendAnwenden", "Add", "SetFigurTmpText"))
    bt_dsl.write_fn(b, "FigurVerteilen", [("Code", "int", "in", "ARRAY")], F_VERTEILEN, muss=("SetFigurLetzte", "SetFigurCodeSrv", "CLIENTFigurCode", "MinOfIntArray", "GetTimeSeconds"))
    bt_dsl.write_fn(b, "FigurEigene", [], F_EIGENE, muss=("FigurAnwenden", "SERVERFigurCode", "MakeArray"))
    bt_dsl.write_fn(b, "FigurAktualisieren", [], F_AKTUALISIEREN, muss=("LoadCustomization", "FigurEigene"))
    for n in ("FigurWartendAnwenden", "FigurPodAnwenden", "FigurVerteilen", "FigurEigene", "FigurAktualisieren"):
        print(TAG, "DSL", n, str(BT.read_graph_dsl(bt_dsl.graphs(b)[n])).replace(chr(10), " | ")[:3000])

if AB in ("ereignisse", "alles"):
    eg = bt_dsl.graphs(b)["EventGraph"]
    by = refresh(eg)
    _, n0 = bt_dsl.compile_errors(b.get_name())
    K = lambda n: by[n][0]
    T = lambda n: str(by[n][1].type_id)
    ein = lambda n, pn: [nm(c) for p in by[n][1].input_pins if str(p.name) == pn for c in p.connected_pins]
    # (a) A1: CLIENTFigurCode ohne Delay
    ev = ereignis(by, "CLIENTFigurCode")
    delay = ziel(ev)[0]
    assert "Delay" in T(delay), T(delay)
    anw = ziel(K(delay))[0]
    assert T(anw).endswith("FigurPodAnwenden"), T(anw)
    trenne_alle(ev, "then", True); trenne_alle(K(delay), "then", True)
    BT.connect_pins(pin(ev, "then", True), pin(K(anw), "execute"))
    BT.delete_node(K(delay))
    print(TAG, "a) Delay entfernt, CLIENTFigurCode ->", anw)
    by = refresh(eg); K = lambda n: by[n][0]; T = lambda n: str(by[n][1].type_id)
    # (b) A1: Ende von CLIENTLoadPod = Completed der ForEachLoopwithBreak
    ev = ereignis(by, "CLIENTLoadPod")
    ga = ziel(ev)[0]; loop = ziel(K(ga))[0]
    assert "ForEachLoopwithBreak" in T(loop), T(loop)
    assert not [c for p in by[loop][1].output_pins if str(p.name) == "Completed" for c in p.connected_pins]
    n1 = neu(eg, "CallFunction|FigurWartendAnwenden", 6400, 2500)
    BT.connect_pins(pin(K(loop), "Completed", True), pin(n1, "execute"))
    print(TAG, "b) CLIENTLoadPod.Completed ->", n1.get_name())
    # (c) A1: Ende von CLIENTSetupMainPod
    ev = ereignis(by, "CLIENTSetupMainPod")
    cur = None; nxt = ziel(ev)
    while nxt:
        assert len(nxt) == 1, nxt
        cur = nxt[0]; nxt = ziel(K(cur))
    assert T(cur).endswith("FigurEigene"), T(cur)
    n2 = neu(eg, "CallFunction|FigurWartendAnwenden", 3300, 1200)
    BT.connect_pins(pin(K(cur), "then", True), pin(n2, "execute"))
    print(TAG, "c) CLIENTSetupMainPod: nach", cur, "->", n2.get_name())
    # (d) A3: NotEqual(Controller, Komponente) -> (Controller, GetOwner)
    ne = [n for n in by if T(n) == "Utilities|NotEqual(Object)" and any(T(x).startswith("Variables|Self") for x in ein(n, "B"))]
    assert len(ne) == 1, ne
    ne = ne[0]
    br = ziel(K(ne), "ReturnValue")[0]
    cl = ziel(K(br), "then")[0]
    assert T(cl).endswith("CLIENTUpdateCustomization"), T(cl)
    selfn = ein(ne, "B")[0]
    go = neu(eg, "Components|GetOwner", 10960, -1300)
    BT.break_pins(pin(K(selfn), "self", True), pin(K(ne), "B"))
    BT.connect_pins(pin(go, "ReturnValue", True), pin(K(ne), "B"))
    print(TAG, "d) NotEqual", ne, "B: self ->GetOwner, Verbraucher", br, cl)
    # (e) A10: CheckInvalidPod so oft wiederholen, bis kein ungueltiger Pod mehr kommt (ForLoop 0..15 um den ersten Aufruf)
    ev = ereignis(by, "CLIENTCheckInvalidPods")
    chk = ziel(ev)[0]
    assert T(chk).endswith("CheckInvalidPod"), T(chk)
    fl = neu(eg, "Utilities|FlowControl|ForLoop", 7200, 2112)
    BT.set_pin_value(pin(fl, "FirstIndex"), "0"); BT.set_pin_value(pin(fl, "LastIndex"), "15")
    trenne_alle(ev, "then", True)
    BT.connect_pins(pin(ev, "then", True), pin(fl, "execute"))
    BT.connect_pins(pin(fl, "LoopBody", True), pin(K(chk), "execute"))
    print(TAG, "e) ForLoop 0..15 um", chk)
    BT.compile_blueprint(b, True)
    fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
    print(TAG, "Kompilierfehler:", fehler, "Status", b.get_editor_property("status"))
    d = str(BT.read_graph_dsl(eg))
    for e in ("CLIENTFigurCode", "CLIENTLoadPod", "CLIENTSetupMainPod", "SERVERUpdateCustomization", "CLIENTCheckInvalidPods"):
        i = d.index(f"(event Custom|{e}")
        j = d.find("\n(event", i + 5)
        print(TAG, "DSL", e, d[i:j if j > 0 else None].replace(chr(10), " | ")[:1800])
    if fehler:
        raise RuntimeError(f"{TAG}: Kompilierfehler – NICHT speichern")
