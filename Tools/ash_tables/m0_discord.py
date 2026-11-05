"""Discord-Eintrag auf unseren Server (S7even 05.11. „Discord durch unseren ersetzen, der rest weg“). Im Editor H:/ASH, kein Play.
- W_LobbyMenu: ButtonCredits heißt jetzt DISCORD, ist sichtbar, OpenCredits öffnet die Ash-Einladung.
- W_PauseMenu: W_Menu_Button_Featureslist heißt jetzt Discord, ist sichtbar, FeaturesList öffnet die Ash-Einladung.
- Paket-Bilder T_Dreamriselogo, T_Dreamrise_Info_01, T_Fablogo_UI gelöscht (ohne Verweis). T_Discord_UI bleibt.
Aufruf: <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/m0_discord.py --timeout 300"""
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG, URL = "ASH-DISCORD", "https://discord.gg/da2UfGsZff"  # wie altes Ash (8b0c2c2d5)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise SystemExit("Play läuft")

def graph(bp): return next(g for g in BT.list_graphs(bp) if g.get_name() == "EventGraph")
def pin(i, name, aus=False): return next(p for p in (i.output_pins if aus else i.input_pins) if str(p.name) == name)

def knopf(p, name, text):
    w = unreal.load_object(None, f"{p}.{p.rsplit('/', 1)[-1]}:WidgetTree.{name}")
    w.set_editor_property("text", unreal.Text(text))
    w.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)

def speichern(bp):
    bp.modify(); BT.compile_blueprint(bp)
    print(TAG, bp.get_name(), "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))

# Lobby
P = "/Game/Ash/UI/Lobby/W_LobbyMenu"
bp = unreal.load_asset(P); g = graph(bp)
ns = BT.find_nodes(g); infos = BT.get_node_infos(ns)
ev = [i for i in infos if "Custom|OpenCredits" in str(i.type_id)]
assert len(ev) == 1 and not pin(ev[0], "then", aus=True).connected_pins, "OpenCredits nicht leer"
lu = BT.get_node_infos([BT.create_node(g, "Utilities|Platform|LaunchURL", unreal.IntPoint(ev[0].position.x + 300, ev[0].position.y))])[0]
BT.connect_pins(pin(ev[0], "then", aus=True).pin_id, pin(lu, "execute").pin_id)
BT.set_pin_value(pin(lu, "URL").pin_id, URL)
knopf(P, "ButtonCredits", "DISCORD")
speichern(bp)

# Pause
P = "/Game/Ash/UI/Mission/W_PauseMenu"
bp = unreal.load_asset(P); g = graph(bp)
ns = BT.find_nodes(g)
lu = [i for i in BT.get_node_infos(ns) if "LaunchURL" in str(i.type_id)]
assert len(lu) == 1, len(lu)
BT.set_pin_value(pin(lu[0], "URL").pin_id, URL)
knopf(P, "W_Menu_Button_Featureslist", "Discord")
speichern(bp)

# Prüfen
for P, k in (("/Game/Ash/UI/Lobby/W_LobbyMenu", "ButtonCredits"), ("/Game/Ash/UI/Mission/W_PauseMenu", "W_Menu_Button_Featureslist")):
    g = graph(unreal.load_asset(P)); ns = BT.find_nodes(g)
    urls = [BT.get_pin_value(pin(i, "URL").pin_id) for i in BT.get_node_infos(ns) if "LaunchURL" in str(i.type_id)]
    w = unreal.load_object(None, f"{P}.{P.rsplit('/', 1)[-1]}:WidgetTree.{k}")
    print(TAG, P.rsplit("/", 1)[-1], urls, w.get_editor_property("text"), w.get_editor_property("visibility"))

# Paket-Bilder
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for t in ("T_Dreamriselogo", "T_Dreamrise_Info_01", "T_Fablogo_UI"):
    a = "/Game/Ash/Shared/BaseAssets/Assets/Art/UI/" + t
    r = [str(x) for x in reg.get_referencers(a, unreal.AssetRegistryDependencyOptions())]
    assert not r, (t, r)
    print(TAG, t, "gelöscht", unreal.EditorAssetLibrary.delete_asset(a))
print(TAG, "FERTIG")
