# ed36 (12.11.) Punkte 2 und 3: BPC_LobbyComponent. Speichert NICHT (Speichern: ed32_save.py).
# 2: FigurVerteilen - Code-Austausch (FigurSendenAn) unabhaengig von der Rate-Sperre; zu schneller Code wird gemerkt (FigurMerk) und nach 0,55 s von FigurNachsenden gesendet
#    (neuer Code ueberholt: der Zweig "angenommen" leert FigurMerk). Ungueltige Codes (zu lang, Wert unter 0) werden weiter verworfen.
# 3: FigurWartendAnwenden - Eintrag einmal vor der inneren Schleife lesen, erst nach der Schleife loeschen (zwei Plaetze mit gleicher UID).
import sys
sys.path.insert(0, "G:/Game/Tools")
import unreal, bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED36-FIX23"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset("/Game/Ash/Core/Components/BPC_LobbyComponent")
PODC = '"/Game/Ash/Core/BP_LobbyPod.BP_LobbyPod_C"'
bt_dsl.ensure_vars(b, [("FigurMerk", "int", {"container": "ARRAY", "category": "Ash"}), ("FigurTmpFlag", "bool", {"category": "Ash"})])

F_VERTEILEN = """(fn FigurVerteilen (Code)
  ; ed36: ungueltig (zu lang, Wert unter 0) -> verwerfen. Gueltig: erst Codes der anderen an mich (immer), dann Rate-Sperre: zu schnell -> merken + FigurNachsenden nach 0,55 s
  (bind jetzt (Utilities|Time|GetTimeSeconds))
  (bind laenge (Utilities|Array|Length Code))
  (bind (minidx minwert) (Math|Integer|MinOfIntArray Code))
  (if (> laenge 18)
    (Development|PrintString (Utilities|String|Append "FIGURCODE verworfen, zu lang: Laenge " (Utilities|String|ToString(Integer) laenge)) false true)
    (return))
  (if (< minwert 0)
    (Development|PrintString (Utilities|String|Append "FIGURCODE verworfen, Wert unter 0: " (Utilities|String|ToString(Integer) minwert)) false true)
    (return))
  (bind me (Components|GetOwner))
  (bind uid (Class|BFLOnlineSystem|GetPlayerUniqueID (Utilities|Casting|CastToPlayerController me)))
  (bind alle (Actor|GetAllActorsOfClass (Variables|Non-Editable|GetLobbyController)))
  (for a alle
    (if (!= a me)
      (CallFunction|FigurSendenAn (Class|BFLLobby|GetLobbyComponent a) (Class|BFLLobby|GetLobbyComponent me))))
  (if (and (> (Variables|Ash|GetFigurLetzte) 0.0) (< (- jetzt (Variables|Ash|GetFigurLetzte)) 0.5))
    (Development|PrintString "FIGURCODE zu schnell hintereinander (unter 0,5 s), wird nachgesendet" false true)
    (Variables|Ash|SetFigurMerk Code)
    (Utilities|Time|SetTimerbyFunctionName self "FigurNachsenden" 0.55 false)
    (return))
  (Variables|Ash|SetFigurLetzte jetzt)
  (Development|PrintString (Utilities|String|Append "FIGURCODE Server verteilt, Laenge " (Utilities|String|ToString(Integer) laenge)) false true)
  (Variables|Ash|SetFigurCodeSrv Code)
  (for a alle
    (if (!= a me)
      (CallFunction|CLIENTFigurCode (Class|BFLLobby|GetLobbyComponent a) uid Code)))
  (Utilities|Array|Clear (Variables|Ash|GetFigurMerk)))"""

F_NACH = """(fn FigurNachsenden ()
  (if (> (Utilities|Array|Length (Variables|Ash|GetFigurMerk)) 0)
    (Development|PrintString "FIGURCODE Nachsenden" false true)
    (CallFunction|FigurVerteilen (Class|BFLLobby|GetLobbyComponent (Components|GetOwner)) (Variables|Ash|GetFigurMerk))))"""

F_WARTEND = f"""(fn FigurWartendAnwenden ()
  ; ed36: Eintrag je UID einmal lesen (FigurTmpText), auf alle belegten Plaetze mit dieser UID anwenden, erst danach loeschen (nur wenn mindestens einer angewendet wurde)
  (bind alle (Actor|GetAllActorsOfClass {PODC}))
  (for uid (Utilities|Map|Keys (Variables|Ash|GetFigurWartend))
    (Variables|Ash|SetFigurTmpText (Utilities|Map|Find (Variables|Ash|GetFigurWartend) uid))
    (Variables|Ash|SetFigurTmpFlag false)
    (for p alle
      (if (and (Class|BPLobbyPod|GetIsOccupied :self p) (Utilities|String|EqualExactly(String) (Class|BPLobbyPod|GetPlayerUniqueID :self p) uid))
        (bind teile (Utilities|String|ParseIntoArray (Variables|Ash|GetFigurTmpText) "," true))
        (Utilities|Array|Clear (Variables|Ash|GetFigurTmpCode))
        (for t teile
          (Utilities|Array|Add (Variables|Ash|GetFigurTmpCode) (Utilities|String|StringToInteger t)))
        (Class|ACAshFigur|FigurAnwenden :self (Class|BPLobbyPod|GetAshFigur :self p) :Code (Variables|Ash|GetFigurTmpCode))
        (Variables|Ash|SetFigurTmpFlag true)
        (Development|PrintString (Utilities|String|Append "FIGURCODE angewendet pod=" (Utilities|GetObjectName p)) false true)))
    (if (Variables|Ash|GetFigurTmpFlag)
      (Utilities|Map|Remove (Variables|Ash|GetFigurWartend) uid))))"""

bt_dsl.ensure_fn(b, "FigurNachsenden", [])
BT.compile_blueprint(b, True)
print(TAG, bt_dsl.write_fn(b, "FigurNachsenden", [], F_NACH, muss=("FigurVerteilen", "GetFigurMerk")).replace(chr(10), " | "))
print(TAG, bt_dsl.write_fn(b, "FigurVerteilen", [("Code", "int", "in", "ARRAY")], F_VERTEILEN, muss=("SetFigurMerk", "SetTimerbyFunctionName", "FigurNachsenden", "FigurSendenAn", "CLIENTFigurCode", "SetFigurLetzte", "Clear")).replace(chr(10), " | "))
print(TAG, bt_dsl.write_fn(b, "FigurWartendAnwenden", [], F_WARTEND, muss=("FigurAnwenden", "Remove", "SetFigurTmpFlag", "GetFigurTmpText")).replace(chr(10), " | "))
print(TAG, "status", b.get_editor_property("status"), "ungespeichert")
