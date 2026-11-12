# ed39 (13.11.): Random im Charakter-Creator tut nichts. Beleg (Play, FensterZufall dreimal): Code vorher [], danach jedes Mal [0] (Laenge 1 statt 18).
# Wurzel: AC_AshFigur.FigurZufall legt das Array als (bind _array (MakeArray 0)) an. MakeArray ist ein reiner Knoten und wird bei JEDEM Gebrauch neu
# ausgewertet: Clear und alle Add arbeiten auf Wegwerf-Kopien, zurueck kommt jedes Mal frisch [0].
# Fix: neue Variable ZufallCode (int-Array) in AC_AshFigur; Clear, 18 Add (gleiche Felder und Reihenfolge wie vorher) und Rueckgabe laufen auf ihr. Speichert NICHT.
# (Der DSL-Schreiber kann kein MakeArray mit mehr als einem Element.)
# Aufruf: hm_ue.sh "G:/Game/Tools/ed39_fix1.py"   (Play darf nicht laufen)
import re, sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED39-FIX"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
alt = open("H:/ASH/Saved/qa/hm/ed34_ac.txt", encoding="utf-8").read().split(";;;; GRAPH FigurZufall")[1].split(";;;; GRAPH")[0]   # Stand vor dem Eingriff (Dump ed34; HEAD hat die Funktion unveraendert)
ARTEN = re.findall(r'AnzahlVon "(\w+)"', alt)
SOLL = ["Kopf", "Hautton", "Haar", "Haarfarbe", "Bart", "Haarfarbe", "Brauen", "Augenfarbe", "Narbe", "Taetowierung", "Taetowierung", "Taetowierung",
        "Tattoofarbe", "Tattoofarbe", "Tattoofarbe", "Sommersprossen", "Alter", "Schmutz"]
if ARTEN != SOLL:
    raise RuntimeError(f"{TAG}: FigurZufall hat andere Felder {ARTEN}")
TAT = (9, 10, 11)
bt_dsl.ensure_vars(b, [("ZufallCode", "int", {"container": "ARRAY", "category": "Ash"})])
V = "(Variables|Ash|GetZufallCode)"
zeilen = ["(fn FigurZufall ()", f"  (Utilities|Array|Clear {V})"]
for i, a in enumerate(SOLL):
    zeilen.append(f'  (bind _n{i} (CallFunction|AnzahlVon :Art "{a}"))')
    r = f"(Math|Random|RandomIntegerInRange 0 (- _n{i} 1))"
    w = f"(select (== (Math|Random|RandomIntegerInRange 0 3) 0) {r} 0)" if i in TAT else r
    zeilen.append(f"  (Utilities|Array|Add {V} {w})")
zeilen.append(f"  (return {V}))")
dsl = bt_dsl.write_fn(b, "FigurZufall", (), chr(10).join(zeilen), muss=("GetZufallCode", "_n17", "Array|Clear"))
print(TAG, dsl[-500:])
print(TAG, "Add", dsl.count("Array|Add"), "Clear", dsl.count("Array|Clear"), "MakeArray", dsl.count("MakeArray"))
