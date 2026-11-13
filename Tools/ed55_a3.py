# ED55 Punkt 2/3: BFL_AshSicher - SicherSchreiben/SicherSpeichern/SicherLaden/AshAktion. Play darf nicht laufen.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("ED55-A3: Play laeuft")
b = unreal.load_asset("/Game/Ash/Core/Save/BFL_AshSicher")
SG = unreal.SaveGame.static_class(); OBJ = unreal.Object.static_class(); PC = unreal.PlayerController.static_class()
GI = "(bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance WorldContextObject))"
FN = [
 ("SicherSchreiben", [("WorldContextObject", OBJ), ("Spiel", SG), ("Slot", "string"), ("Ok", "bool", "out")], """(fn SicherSchreiben (WorldContextObject Spiel Slot)
  ; atomar ohne C++: erst in den Neben-Slot <Slot>_neu, bei Erfolg in den echten Slot (UE kuerzt beim Schreiben die .sav direkt)
  (bind a (SaveGame|SaveGameToSlot Spiel (Utilities|String|Append Slot "_neu")))
  (if a
    (bind b2 (SaveGame|SaveGameToSlot Spiel Slot))
    (return b2)
    (else
      (Development|PrintString WorldContextObject (Utilities|String|Append "[AshSave] Neben-Slot FEHLER " Slot) false)
      (return false))))""", ("_neu", "SaveGameToSlot")),
 ("SicherSpeichern", [("WorldContextObject", OBJ), ("Spiel", SG), ("Slot", "string"), ("Ok", "bool", "out")], f"""(fn SicherSpeichern (WorldContextObject Spiel Slot)
  {GI}
    (:then
      (Class|BPAshGameInstance|AshSpeichertSetzen gi true)
      (bind ok (CallFunction|SicherSchreiben WorldContextObject Spiel Slot))
      (Class|BPAshGameInstance|AshSpeichertSetzen gi false)
      (return ok))
    (:CastFailed
      (return (CallFunction|SicherSchreiben WorldContextObject Spiel Slot)))))""", ("AshSpeichertSetzen", "SicherSchreiben")),
 ("SicherLaden", [("WorldContextObject", OBJ), ("Slot", "string"), ("Erwartet", "string"), ("Ergebnis", SG, "out")], """(fn SicherLaden (WorldContextObject Slot Erwartet)
  ; echter Slot; ist er nicht lesbar (None oder falsche Klasse), der Neben-Slot <Slot>_neu mit Log-Zeile
  (bind o (SaveGame|LoadGameFromSlot Slot))
  (if (Utilities|String|Contains (Utilities|GetClassDisplayName (Utilities|GetClass o)) Erwartet)
    (return o))
  (if (SaveGame|DoesSaveGameExist Slot)
    (bind n (SaveGame|LoadGameFromSlot (Utilities|String|Append Slot "_neu")))
    (if (Utilities|String|Contains (Utilities|GetClassDisplayName (Utilities|GetClass n)) Erwartet)
      (Development|PrintString WorldContextObject (Utilities|String|Append "[AshSave] Fallback " Slot) false)
      (return n)))
  (return o))""", ("_neu", "Fallback")),
 ("AshAktion", [("WorldContextObject", OBJ), ("Art", "int"), ("LevelName", "name"), ("Optionen", "string"), ("Befehl", "string"), ("PC", PC)], f"""(fn AshAktion (WorldContextObject Art LevelName Optionen Befehl PC)
  ; Quit/Rueckkehr/Reise warten, solange ein Speichern laeuft (Merker AshSpeichertGerade, Timer-Takt in der GameInstance)
  {GI}
    (:then
      (Class|BPAshGameInstance|AshAktionStart gi Art LevelName Optionen Befehl PC))
    (:CastFailed
      (switch int Art
        (:0
          (Game|QuitGame WorldContextObject PC))
        (:1
          (Game|OpenLevel(byName) WorldContextObject LevelName true Optionen))
        (:2
          (Development|ExecuteConsoleCommand WorldContextObject Befehl PC))))))""", ("AshAktionStart", "QuitGame")),
]
for n, prm, code, must in FN: bt_dsl.ensure_fn(b, n, prm)
BT.compile_blueprint(b, True)
for n, prm, code, must in FN:
    d = bt_dsl.write_fn(b, n, prm, code, muss=must); print("ED55-A3", n, "ok")
    open("H:/ASH/Saved/qa/hm/ed55_bfl_%s.txt" % n, "w", encoding="utf-8").write(d)
print("ED55-A3 fertig, nicht gespeichert")
