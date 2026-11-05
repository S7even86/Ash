# Leere Testkarte H:\ASH: lädt L_Lobby, damit n1_leere_karte.py die offene Demo-Kopie L_AshTests löschen darf.
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-NEU: Play läuft, erst beenden")
dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() + unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
if dirty:
    raise RuntimeError(f"ASH-NEU: Ungespeichertes offen, nichts geladen: {dirty}")
print("ASH-NEU Lobby geladen", les.load_level("/Game/Ash/World/Maps/L_Lobby"))
