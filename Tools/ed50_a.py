# ED50 Punkt 1: Lager ohne Weltname-Titel; der grosse Titel-Stil (Cinzel gold 64) gehoert jetzt dem Start-Zaehler "Countdown" (nur die Zahl, Quelle ist W_LobbyMenu.txtCountdown).
# Speichert NUR WBP_AshLager. Kein Play, Karte nicht anfassen.
import sys
import unreal
sys.argv_hm = []
sys.argv = [sys.argv[0], "-"]
exec(open("G:/Game/Tools/u4b_menue.py", encoding="utf-8").read())
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED50-A"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ED50: Play laeuft")
P = "/Game/Ash/UI/Menus/WBP_AshLager"
bp = unreal.load_asset(P)
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); inf = BT.get_node_infos(alle)
# 1) Aufruf TitelStart aus der Exec-Kette nehmen
kn = [(k, i) for k, i in zip(alle, inf) if "TitelStart" in str(i.type_id)]
if kn:
    k, i = kn[0]
    ein = next(p for p in i.input_pins if str(p.name) in ("execute", "exec"))
    aus = next(p for p in i.output_pins if str(p.name) == "then")
    quelle = list(ein.connected_pins); ziel = list(aus.connected_pins)
    assert len(quelle) == 1 and len(ziel) == 1, (len(quelle), len(ziel))
    BT.break_pins(quelle[0], ein.pin_id); BT.break_pins(aus.pin_id, ziel[0])
    BT.connect_pins(quelle[0], ziel[0])
    BT.delete_node(k)
    print(TAG, "Aufruf TitelStart entfernt, Kette verbunden")
# 2) Text vorn weg: nur die Zahl
for k, i in zip(alle, inf):
    if "Append" in str(i.type_id) and BT.get_pin_value(next(p for p in i.input_pins if str(p.name) == "A").pin_id).strip() == "Setting out in":
        BT.set_pin_value(next(p for p in i.input_pins if str(p.name) == "A").pin_id, "")
        print(TAG, "Vortext geleert", k.get_name())
# 3) Funktionen, Variable, Widget
for fn in ("TitelStart", "TitelSchritt"):
    if fn in bt_dsl.graphs(bp):
        BT.remove_function_graph(bp, fn)
        print(TAG, "Funktion entfernt", fn)
if "TitelT0" in BT.list_variables(bp):
    BT.remove_variable(bp, "TitelT0")
    print(TAG, "Variable TitelT0 entfernt")
if w_(P, "WeltTitel"):
    reg("RemoveWidget", widgetBlueprint=ref(bp_pfad(P)), widget=ref(f"{bp_pfad(P)}:WidgetTree.WeltTitel"))
    print(TAG, "Widget WeltTitel entfernt")
# 4) Countdown im Titel-Stil
cd = w_(P, "Countdown")
text(cd, "", font("F_AshCinzel", "SemiBold", 64, 200), lin("#F0CF7A"), upper=True, shadow=SCHATTEN)
cd.set_editor_property("justification", unreal.TextJustify.CENTER)
slot(cd, pad=(460, 230, 0, 0), h="CENTER", v="TOP")
print(TAG, "Status", kompilieren(P))
meine.append(P)
if "--speichern" in sys.argv_hm or True:
    speichern()
