# U5 u6.10 (10.11., H:\ASH): Testkarte L_AshTests, Hof „14 Character“ – Prüfpunkt Aussehen AshT_14_Aussehen_P mit Schild
#   „Choose your look in the lobby, check it here from the front“ links neben der Spiegel-Ecke (Entwurf u6 §4; der Creator liegt in der Lobby).
#   Lädt L_AshTests selbst (nach der Lobby-Prüfung ist L_AshLobby offen). Wiederholbar: nur AshT_14_Aussehen_* wird ersetzt.
#   Speichert nur, wenn vorher keine fremden ungespeicherten Kartenänderungen offen waren.
# Aufruf (kein Play): python Tools/ue_remote.py "G:/Game/Tools/u5_u6_10_testkarte.py" --project Ash --timeout 180   → Log ASH-U6-10
import unreal

TAG = "ASH-U6-10"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshTests"):
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError(f"{TAG}: offene Kartenänderungen in {world.get_path_name()} – nicht gewechselt")
    unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshTests")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ORDNER = "AshTests/14_Character"
schon_offen = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
alle = eas.get_all_level_actors()
spiegel_schild = next(a for a in alle if a.get_actor_label() == "AshT_14_Spiegel_Schild")
mitte = next(a for a in alle if a.get_actor_label() == "AshT_14_Figur_P").get_actor_location()
alt = [a for a in alle if a.get_actor_label().startswith("AshT_14_Aussehen_")]
for a in alt:
    eas.destroy_actor(a)
px, py = mitte.x - 450.0, mitte.y          # links neben der Spiegel-Ecke (rechts steht der Ich-Sicht-Punkt)
p = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(px, py, mitte.z))
p.set_actor_label("AshT_14_Aussehen_P")
p.set_folder_path(ORDNER)
s = eas.duplicate_actor(spiegel_schild)
s.set_actor_location(unreal.Vector(px, py + 260, spiegel_schild.get_actor_location().z), False, False)
s.text_render.set_text(unreal.Text("Choose your look in the lobby – check it here from the front"))
s.set_actor_label("AshT_14_Aussehen_Schild")
s.set_folder_path(ORDNER)
ok = None if schon_offen else les.save_current_level()
print(f"{TAG} {'PASSED' if ok or schon_offen == [] else 'HINWEIS'} Prüfpunkt AshT_14_Aussehen_P bei ({px:.0f}, {py:.0f}) mit Schild; {len(alt)} alte Teile ersetzt; "
      f"gespeichert={ok}; fremde Kartenänderungen vorher offen={schon_offen}")
