# ED55 Punkt 3 (Teil 1): BP_AshGameInstance - Merker AshSpeichertGerade, Wartefunktionen (Timer-Takt) fuer Quit/Reise/Rueckkehr. Play darf nicht laufen.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("ED55-A1: Play laeuft")
P = "/Game/Ash/Core/BP_AshGameInstance"
b = unreal.load_asset(P)
bt_dsl.ensure_vars(b, [("AshSpeichertGerade", "bool"), ("AshWarteN", "int"), ("AshAktArt", "int"), ("AshAktName", "name"), ("AshAktOpt", "string"),
                       ("AshAktBefehl", "string"), ("AshAktPC", unreal.PlayerController.static_class())])
PC = unreal.PlayerController.static_class()
F1 = """(fn AshSpeichertSetzen (Wert)
  (Variables|Default|SetAshSpeichertGerade Wert))"""
F2 = """(fn AshAktionAusfuehren ()
  ; Art 0 = Spiel beenden, 1 = Level oeffnen (Hauptmenue/Lobby), 2 = Konsolenbefehl (servertravel), 3 = nur Log (Test)
  (switch int (Variables|Default|GetAshAktArt)
    (:0
      (Game|QuitGame (Variables|Default|GetAshAktPC)))
    (:1
      (Game|OpenLevel(byName) (Variables|Default|GetAshAktName) true (Variables|Default|GetAshAktOpt)))
    (:2
      (Development|ExecuteConsoleCommand (Variables|Default|GetAshAktBefehl) (Variables|Default|GetAshAktPC)))
    (:3
      (Development|PrintString "[AshSave] Aktion (Test)" false))))"""
F3 = """(fn AshWarteTakt ()
  (Variables|Default|SetAshWarteN (+ (Variables|Default|GetAshWarteN) 1))
  (if (and (Variables|Default|GetAshSpeichertGerade) (< (Variables|Default|GetAshWarteN) 50))
    (Development|PrintString "[AshSave] warte" false)
    (else
      (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "AshWarteTakt")
      (CallFunction|AshAktionAusfuehren))))"""
F4 = """(fn AshAktionStart (Art LevelName Optionen Befehl PC)
  (Variables|Default|SetAshAktArt Art)
  (Variables|Default|SetAshAktName LevelName)
  (Variables|Default|SetAshAktOpt Optionen)
  (Variables|Default|SetAshAktBefehl Befehl)
  (Variables|Default|SetAshAktPC PC)
  (Variables|Default|SetAshWarteN 0)
  (if (Variables|Default|GetAshSpeichertGerade)
    (Development|PrintString "[AshSave] warte" false)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshWarteTakt" :Time 0.1 :bLooping true)
    (else
      (CallFunction|AshAktionAusfuehren))))"""
for n, prm, code, must in (("AshSpeichertSetzen", [("Wert", "bool")], F1, ("SetAshSpeichertGerade",)),
                           ("AshAktionAusfuehren", [], F2, ("QuitGame", "OpenLevel", "ExecuteConsoleCommand")),
                           ("AshWarteTakt", [], F3, ("ClearTimerbyFunctionName", "AshAktionAusfuehren")),
                           ("AshAktionStart", [("Art", "int"), ("LevelName", "name"), ("Optionen", "string"), ("Befehl", "string"), ("PC", PC)], F4, ("SetTimerbyFunctionName", "SetAshAktPC"))):
    bt_dsl.ensure_fn(b, n, prm)
BT.compile_blueprint(b, True)
for n, prm, code, must in (("AshSpeichertSetzen", [("Wert", "bool")], F1, ("SetAshSpeichertGerade",)),
                           ("AshAktionAusfuehren", [], F2, ("QuitGame", "OpenLevel", "ExecuteConsoleCommand")),
                           ("AshWarteTakt", [], F3, ("ClearTimerbyFunctionName", "AshAktionAusfuehren")),
                           ("AshAktionStart", [("Art", "int"), ("LevelName", "name"), ("Optionen", "string"), ("Befehl", "string"), ("PC", PC)], F4, ("SetTimerbyFunctionName", "SetAshAktPC"))):
    d = bt_dsl.write_fn(b, n, prm, code, muss=must)
    print("ED55-A1", n, "ok", len(d))
print("ED55-A1 fertig, nicht gespeichert")
