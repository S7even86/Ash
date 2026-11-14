# ed61 Aufgabe 3: Worlds-Liste sortiert nach der Zeit, die sie anzeigt. Beim Enter-Klick (HmAktion) wird KZuletzt im Kopf-Slot <Welt>_kopf
# auf die jetzige Unix-Zeit gesetzt (KopfStand liefert das als AshZuletzt, HmSortieren sortiert danach).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshWorlds")


def zaehle():
    return {n: len(BT.find_nodes(g, "")) for n, g in bt_dsl.graphs(bp).items()}


vor = zaehle()
print("VOR", vor)
CODE = '''(fn HmZuletztKopf (Slot)
  (bind _ks (Utilities|String|Append (Utilities|String|ToString(Name) Slot) "_kopf"))
  (bind _k (SaveGame|LoadGameFromSlot _ks))
  (bind _kopf (Utilities|Casting|CastToSAV_AshKopf _k)
    (:then
      (Class|SAVAshKopf|SetKZuletzt (Utilities|String|ToString(Integer64) (Math|DateTime|ToUnixTimestamp (Math|DateTime|UTCNow))) _kopf)
      (SaveGame|SaveGameToSlot _kopf _ks))))'''
print(bt_dsl.write_fn(bp, "HmZuletztKopf", (("Slot", "name", "in"),), CODE, muss=("SetKZuletzt", "SaveGameToSlot", "ToUnixTimestamp")))
g = bt_dsl.graphs(bp)["HmAktion"]
neu, dsl = bt_dsl.hook_after(g, "SetServerSaveName", "CallFunction|HmZuletztKopf", (3000, 300))
alle = BT.find_nodes(g, "")
ziel = [k for k, i in zip(alle, BT.get_node_infos(alle)) if "SetServerSaveName" in str(getattr(i, "type_id", ""))][0]
zi = BT.get_node_infos([ziel])[0]
quelle = None
for p in zi.input_pins:
    if str(p.name) not in ("execute", "exec", "self", "Target") and len(list(p.connected_pins)) == 1:
        quelle = list(p.connected_pins)[0]
        print("Quelle von Pin", p.name)
assert quelle is not None
slot_pin = next(p for p in neu.input_pins if str(p.name) == "Slot")
BT.connect_pins(quelle, slot_pin.pin_id)
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f, _ = bt_dsl.compile_errors(bp.get_name(), n0)
print("FEHLER", f)
print("NACH", zaehle())
d = str(BT.read_graph_dsl(bt_dsl.graphs(bp)["HmAktion"]))
i = d.find("HmZuletztKopf")
print(d[max(0, i - 250):i + 120])
if not f:
    print("save", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
