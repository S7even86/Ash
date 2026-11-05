"""M0 Testkarten-Aufgabe t5: Kartenwahl und Lobby öffnen die Tester-Karte L_AshWorld statt der Testkarte L_AshTests (Vorlage ash_karten.py) (Plan docs/superpowers/plans/2026-11-05-tester-build.md).
- W_SaveSelector: der Eintrag „Gameplay World“ (L_Showcase) zeigt auf L_AshTests. Der Eintrag „Testing Hub“ (L_Demo) bleibt.
- W_LobbyMenu: Tutorial (StartHostCountdown) und PlayDemo (servertravel) öffnen L_AshTests statt L_Demo.
- BP_PlayerController: die Prüfung „Karte == L_Showcase“ (Spielwelt) gilt jetzt für L_AshTests.
Nicht angefasst: „IsCurrentLevelSaveable“ (sperrt nur L_Demo, L_AshTests ist speicherbar) und die Vorschaubilder in BFL_Ash.
Aufruf: <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/ash_karten.py --timeout 300"""
import re, unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ASH-M0KARTEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise SystemExit("Play läuft")

# 1) Spielstand-Fenster
p = "/Game/Ash/UI/W_SaveSelector"; bp = unreal.load_asset(p)
o = unreal.find_object(None, f"{p}.W_SaveSelector:WidgetTree.W_LevelChooser")
assert o and str(o.get_editor_property("Level Name")) in ("L_Showcase", "L_AshTests", "L_AshWorld")
o.modify()
o.set_editor_property("Level Name", unreal.Name("L_AshWorld"))
o.set_editor_property("World Name", unreal.Text("Ash World"))
o.set_editor_property("World Description", unreal.Text("The world for playing together"))
unreal.BlueprintEditorLibrary.compile_blueprint(bp); unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
o = unreal.find_object(None, f"{p}.W_SaveSelector:WidgetTree.W_LevelChooser")   # nach dem Kompilieren neu holen
print(TAG, "W_SaveSelector:", o.get_editor_property("Level Name"), o.get_editor_property("World Name"))

def pins_ersetzen(pfad, typen, alt, neu):
    bp = unreal.load_asset(pfad); n = 0
    for g in BT.list_graphs(bp):
        ns = BT.find_nodes(g)
        if not ns: continue
        for node, info in zip(ns, BT.get_node_infos(ns)):
            if not any(t in str(info.type_id) for t in typen): continue
            for pin in info.input_pins:
                if str(getattr(pin, "value", "") or "") == alt:
                    BT.set_pin_value(pin.pin_id, neu); n += 1
    BT.compile_blueprint(bp); unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, pfad.split("/")[-1], alt, "->", neu, n, "Stellen")

# 2) Lobby
pins_ersetzen("/Game/Ash/UI/Lobby/W_LobbyMenu", ["StartHostCountdown", "String|Append"], "L_AshTests", "L_AshWorld")
# 3) Controller: Spielwelt-Prüfung
pins_ersetzen("/Game/Ash/Core/BP_PlayerController", ["EqualExactly(String)"], "L_AshTests", "L_AshWorld")
print(TAG, "FERTIG")
