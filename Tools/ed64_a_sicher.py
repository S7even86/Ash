# ed64 Befund 1+25: BFL_AshSicher. SicherLaden prueft _neu unabhaengig von der Hauptdatei; neu SicherEinzel/SicherBeiseite (Welt wie Charakter
# mit Zusatz _DELETED beiseitelegen, samt _kopf und Sicherungen) und SlotFehlt (laufender Slot ohne Hauptdatei).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/Save/BFL_AshSicher")
def zaehle(): return {n: len(BT.find_nodes(g, "")) for n, g in bt_dsl.graphs(bp).items()}
print("VOR", zaehle())
WC = ("Kontext", unreal.Object.static_class(), "in")
for n in ("SicherEinzel", "SicherBeiseite"):
    if n in bt_dsl.graphs(bp):
        BT.remove_function_graph(bp, n)
LADEN = '''(fn SicherLaden (WorldContextObject Slot Erwartet)
  (bind _ex (SaveGame|DoesSaveGameExist Slot))
  (if _ex
    (bind _a (SaveGame|LoadGameFromSlot Slot))
    (if (Utilities|String|Contains (Utilities|GetClassDisplayName (Utilities|GetClass _a)) Erwartet)
      (return _a)))
  (bind _ns (Utilities|String|Append Slot "_neu"))
  (bind _ex2 (SaveGame|DoesSaveGameExist _ns))
  (if _ex2
    (bind _b (SaveGame|LoadGameFromSlot _ns))
    (if (Utilities|String|Contains (Utilities|GetClassDisplayName (Utilities|GetClass _b)) Erwartet)
      (Development|PrintString WorldContextObject (Utilities|String|Append "[AshSave] Fallback " Slot) false)
      (return _b)))
  (if _ex
    (return (SaveGame|LoadGameFromSlot Slot))))'''
WCO = ("WorldContextObject", unreal.Object.static_class(), "in")
gl = bt_dsl.graphs(bp)["SicherLaden"]
try:
    BT.remove_function_param(gl, "Kontext", True)
    print("Kontext aus SicherLaden entfernt")
except Exception as e:
    print("remove fail", str(e)[:200])
print(bt_dsl.write_fn(bp, "SicherLaden", (WCO, ("Slot", "string", "in"), ("Erwartet", "string", "in")), LADEN, muss=("_neu", "Fallback")))
EINZEL = '''(fn SicherEinzel (Kontext Slot)
  (bind _ziel (Utilities|String|Append Slot "_DELETED"))
  (bind _spiel (CallFunction|SicherLaden Kontext Slot "SAV_"))
  (Utilities|IsValid _spiel
    (:"Is Valid"
      (bind _s (CallFunction|SicherSpeichern Kontext _spiel _ziel))
      (if _s
        (bind _ks (Utilities|String|Append Slot "_kopf"))
        (if (SaveGame|DoesSaveGameExist _ks)
          (SaveGame|SaveGameToSlot (SaveGame|LoadGameFromSlot _ks) (Utilities|String|Append _ziel "_kopf")))
        (SaveGame|DeleteGameInSlot Slot)
        (SaveGame|DeleteGameInSlot (Utilities|String|Append Slot "_neu"))
        (SaveGame|DeleteGameInSlot _ks)
        (return true)
        (else
          (return false))))
    (:"Is Not Valid"
      (return false))))'''
print(bt_dsl.write_fn(bp, "SicherEinzel", (WC, ("Slot", "string", "in"), ("Ok", "bool", "out")), EINZEL, muss=("_DELETED", "DeleteGameInSlot")))
BEI = '''(fn SicherBeiseite (Kontext Slot)
  (bind _spiel (CallFunction|SicherLaden Kontext Slot "SAV_ServerData"))
  (bind _sd (Utilities|Casting|CastToSAV_ServerData _spiel)
    (:then
      (for _k (Utilities|Map|Keys (Class|SAVServerData|GetAshSicherungen _sd))
        (CallFunction|SicherEinzel Kontext Kontext (Utilities|String|Append (Utilities|String|Append Slot "_") _k)))
      (bind _ok (CallFunction|SicherEinzel Kontext Kontext Slot))
      (return _ok))
    (:CastFailed
      (bind _ok2 (CallFunction|SicherEinzel Kontext Kontext Slot))
      (return _ok2))))'''
print(bt_dsl.write_fn(bp, "SicherBeiseite", (WC, ("Slot", "string", "in"), ("Ok", "bool", "out")), BEI, muss=("SicherEinzel", "GetAshSicherungen")))
print("NACH", zaehle())
print(unreal.EditorAssetLibrary.save_loaded_asset(bp, False) if False else "nicht gespeichert")
