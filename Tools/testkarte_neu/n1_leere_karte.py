# Leere Testkarte H:\ASH (05.11., S7even: „ja, leere testkarte anlegen“). Ersetzt die Demo-Kopie /Game/Ash/World/Maps/L_AshTests
# (119980a/9b963d6) durch eine leere Karte gleichen Namens. L_Demo bleibt unberührt.
# Vorher n1_lobby.py (eigener Aufruf: Karte laden und im selben Skript löschen/anlegen ließ den Editor schon einmal abstürzen).
# Aufruf: ue_remote.py G:/Game/Tools/testkarte_neu/n1_leere_karte.py --timeout 120
import unreal
KARTE = "/Game/Ash/World/Maps/L_AshTests"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-NEU: Play läuft, erst beenden")
if ues.get_editor_world().get_path_name().startswith(KARTE + "."):
    raise RuntimeError("ASH-NEU: L_AshTests ist noch offen, erst n1_lobby.py")
dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() + unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
if dirty:
    raise RuntimeError(f"ASH-NEU: Ungespeichertes offen, nichts getan: {dirty}")
if unreal.EditorAssetLibrary.does_asset_exist(KARTE):
    print("ASH-NEU Demo-Kopie gelöscht", unreal.EditorAssetLibrary.delete_asset(KARTE))
if unreal.EditorAssetLibrary.does_asset_exist(KARTE):
    raise RuntimeError("ASH-NEU: Demo-Kopie ließ sich nicht löschen, nichts angelegt")
print("ASH-NEU angelegt", les.new_level(KARTE), ues.get_editor_world().get_path_name())
ws = ues.get_editor_world().get_world_settings()
ws.set_editor_property("default_game_mode", unreal.load_class(None, "/Game/Ash/Core/SurvivalGamemode.SurvivalGamemode_C"))
print("ASH-NEU gespeichert", les.save_current_level())
