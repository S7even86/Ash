# Ed14 (12.11., H:\ASH): Testkarte L_AshTests, Hof „14 Character“ – Prüfpunkt Speichern AshT_14_Save_P mit Schild
#   „Save: switch character, change look, save and load“ links neben dem Aussehen-Punkt (Abstand 1350, Schildtexte sind breit) (Ordner AshTests/14_Character).
#   Wiederholbar: nur AshT_14_Save_* wird ersetzt. Speichert die Karte nur, wenn vorher keine fremden ungespeicherten Kartenänderungen offen waren.
# Aufruf (L_AshTests offen, kein Play): python Tools/ue_remote.py "G:/Game/Tools/u5_save_testkarte.py" --project Ash --timeout 120   → Log ASH-ED14-SAVE
import unreal

TAG = "ASH-ED14-SAVE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshTests"):
    raise RuntimeError(f"{TAG}: offen ist {world.get_path_name()}, erwartet L_AshTests")
ORDNER = "AshTests/14_Character"
schon_offen = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
alle = eas.get_all_level_actors()
spiegel_schild = next(a for a in alle if a.get_actor_label() == "AshT_14_Spiegel_Schild")
mitte = next(a for a in alle if a.get_actor_label() == "AshT_14_Figur_P").get_actor_location()
alt = [a for a in alle if a.get_actor_label().startswith("AshT_14_Save_")]
for a in alt:
    eas.destroy_actor(a)
px, py = mitte.x - 1350.0, mitte.y          # links neben dem Aussehen-Punkt (Abstand 1350, Schildtexte sind breit), gleiche Reihe
p = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(px, py, mitte.z))
p.set_actor_label("AshT_14_Save_P")
p.set_folder_path(ORDNER)
s = eas.duplicate_actor(spiegel_schild)
s.set_actor_location(unreal.Vector(px, py + 260, spiegel_schild.get_actor_location().z), False, False)
s.text_render.set_text(unreal.Text("Save: switch character, change look, save and load"))
s.set_actor_label("AshT_14_Save_Schild")
s.set_folder_path(ORDNER)
ok = None if schon_offen else les.save_current_level()
print(f"{TAG} {'PASSED' if ok or schon_offen == [] else 'HINWEIS'} Prüfpunkt AshT_14_Save_P bei ({px:.0f}, {py:.0f}) mit Schild; {len(alt)} alte Teile ersetzt; "
      f"gespeichert={ok}; fremde Kartenänderungen vorher offen={schon_offen}")
