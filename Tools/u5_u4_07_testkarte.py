# U5 u4.7 (10.11., H:\ASH): Testkarte L_AshTests, Hof „14 Character“ – Prüfpunkt Ich-Sicht AshT_14_IchSicht_P mit kleinem Schild
#   „Press V – first person: look at your feet, hold axe and sword from yard 3“ rechts neben der Spiegel-Ecke (Ordner AshTests/14_Character).
#   Wiederholbar: nur die eigenen Teile (Label AshT_14_IchSicht_*) werden ersetzt, die Spiegel-Ecke bleibt.
#   Speichert die Karte nur, wenn vorher keine fremden ungespeicherten Kartenänderungen offen waren.
# Aufruf (L_AshTests offen, kein Play): python Tools/ue_remote.py "G:/Game/Tools/u5_u4_07_testkarte.py" --project Ash --timeout 120   → Log ASH-U4-07
import unreal

TAG = "ASH-U4-07"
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
alt = [a for a in alle if a.get_actor_label().startswith("AshT_14_IchSicht_")]
for a in alt:
    eas.destroy_actor(a)
px, py = mitte.x + 450.0, mitte.y          # rechts neben der Spiegel-Ecke, gleiche Reihe
p = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(px, py, mitte.z))
p.set_actor_label("AshT_14_IchSicht_P")
p.set_folder_path(ORDNER)
s = eas.duplicate_actor(spiegel_schild)                                   # kleines Schild wie an der Spiegel-Ecke (halbe Größe, blau)
s.set_actor_location(unreal.Vector(px, py + 260, spiegel_schild.get_actor_location().z), False, False)
s.text_render.set_text(unreal.Text("Press V – first person: look at your feet, hold axe and sword from yard 3"))
s.set_actor_label("AshT_14_IchSicht_Schild")
s.set_folder_path(ORDNER)
ok = None if schon_offen else les.save_current_level()
print(f"{TAG} {'PASSED' if ok or schon_offen == [] else 'HINWEIS'} Prüfpunkt AshT_14_IchSicht_P bei ({px:.0f}, {py:.0f}) mit Schild; {len(alt)} alte Teile ersetzt; "
      f"gespeichert={ok}; fremde Kartenänderungen vorher offen={schon_offen}")
