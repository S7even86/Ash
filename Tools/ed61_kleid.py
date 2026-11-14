# ed61 Aufgabe 2 (Teil 1): Lager-/Aussehen-Figur zeigt getragene Ash-Kleidung. ApplyArmor in BP_LobbyPod liest nur DT_ItemData "Armor Mesh" (nirgends gefuellt),
# darum blieben Torso/Bottom/Feet leer. Neue Funktion KleidungAnlegen (Armor): Zeile -> MetaHuman-Modell aus derselben Liste wie AC_AshKleidung (nur Koerper, Hose, Fuesse),
# per weichem Pfad geladen (kein Hartverweis). Aufruf am Ende von ApplyArmor, vor UnterhoseSichern. Nur Pod, das Spiel (TPC/AC_AshKleidung) bleibt unberuehrt.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")


def zaehle():
    return {n: len(BT.find_nodes(g, "")) for n, g in bt_dsl.graphs(bp).items()}


vor = zaehle()
print("VOR", vor)
CODE = open("G:/Game/Tools/_ed61_kleid_code.txt", encoding="utf-8").read()
struct = unreal.load_asset("/Game/Ash/Core/Structs/S_PlayerArmor")
dsl = bt_dsl.write_fn(bp, "KleidungAnlegen", [("Armor", struct)], CODE, muss=("SetSkinnedAssetAndUpdate", "MakeSoftObjectPath", "GetKleidPfade"))
print(dsl[:600])
