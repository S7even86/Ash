# Gemeinsame Karten-Sperre (S7even 11.11.): geladene Karte nie neu laden, ungespeicherte Karte = Abbruch. Aufruf: lade(les, "/Game/Ash/World/Maps/L_AshTests")
import unreal


def lade(les, pfad):
    cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
    dirty = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError("Karte ungespeichert %s, kein Kartenwechsel" % dirty)
    if cur != pfad:
        les.load_level(pfad)
