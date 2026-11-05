"""Nachtrag 2, zweiter Teil: UMPS-Texte und -Links, die als Wert an Knoten im Graph stehen (z. B. Open URL, Text-Literal), leeren.
Nur Eingänge mit festem Wert; Knoten bleiben. Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/ash_widget_pins.py [--trocken]" --timeout 300"""
import re, sys, unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ASH-WPIN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise SystemExit("Play läuft")
TROCKEN = "--trocken" in sys.argv
MUSTER = re.compile(r"(?i)umse|umsp|dreamrise|ultimate multiplayer|fab\.com/sellers|dreamrise\.ai")
for p in ["/Game/Ash/UI/Lobby/W_LobbyMenu", "/Game/Ash/UI/W_Promo", "/Game/Ash/UI/W_Watermark", "/Game/Ash/UI/Mission/W_PauseMenu"]:
    bp = unreal.load_asset(p)
    treffer = []
    for g in BT.list_graphs(bp):
        ns = BT.find_nodes(g)
        if not ns: continue
        for n, info in zip(ns, BT.get_node_infos(ns)):
            for pin in info.input_pins:
                v = str(getattr(pin, "value", "") or "")
                if v and MUSTER.search(v) and "/Game/" not in v and "/Script/" not in v:
                    treffer.append(f"{g.get_name()}/{info.type_id}/{pin.name}: {v[:70]}")
                    if not TROCKEN: BT.set_pin_value(pin.pin_id, "")
    if treffer and not TROCKEN:
        BT.compile_blueprint(bp); unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, p.split("/")[-1], "(trocken)" if TROCKEN else "", treffer or "nichts gefunden")
print(TAG, "FERTIG")
