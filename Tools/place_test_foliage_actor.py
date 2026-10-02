# Testkarte: leerer InstancedFoliageActor (02.10.2026). ESRPG-Sammelobjekte und Bäume (BP_Collectable_Base, BP_Tree_Base)
# nehmen beim Spielstart die Pflanzen-Instanz an ihrer Stelle weg (BP_FoliageManagerComponent.RemoveInstanceInTransform).
# Ohne InstancedFoliageActor in der Karte gibt das je Objekt "Accessed None … GetInstancedFoliageActor" (L_AshTests hat
# keine gemalten Pflanzen; das Tal schon, dort kein Fehler). Ein leerer Foliage-Actor reicht, ESRPG bleibt unverändert.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/place_test_foliage_actor.py --timeout 120   (Editor offen, kein Play)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-IFA: Play läuft – erst beenden")
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
les.load_level(MAP)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ifas = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.InstancedFoliageActor)]
if not ifas:
    a = eas.spawn_actor_from_class(unreal.InstancedFoliageActor, unreal.Vector(0, 0, 0))
    print("ASH-IFA angelegt", a.get_name() if a else None)
else:
    print("ASH-IFA schon da", [a.get_name() for a in ifas])
les.save_current_level()
ifas = [a.get_name() for a in eas.get_all_level_actors() if isinstance(a, unreal.InstancedFoliageActor)]
print("ASH-IFA nach Speichern", ifas)
