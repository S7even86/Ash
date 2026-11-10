# U5 u3 Schritt 8 (10.11., H:\ASH): Testkarte L_AshTests – Hof „14 Character“ rechts neben Hof 13 (Reihe y = −800, Abstand 900).
#   Blaues Schild „14 Character“ (Kopie des Schilds von Platz 1 wie u3_testkarte.py), Spiegel-Ecke: Prüfpunkt AshT_14_Figur_P in der Mitte,
#   drei Kameras (AshT_14_Kamera_vorn/seitlich/hinten, 2,8 m, 1,65 m hoch, Blick auf 1,55 m, Blickwinkel 22°) und ein Flächenlicht – die Prüfung
#   u5_u3_check_spiegel.py schaltet die Sicht auf die Kameras (UMPS blendet eigene Kopfteile nur bei der eigenen Kamera aus, Messlauf 09.11.).
#   Kleines Schild „Stand on the mark – the mirror cameras show your face“. Wiederholbar: eigene Teile (Ordner AshTests/14_Character) werden ersetzt.
#   Speichert die Karte nur, wenn vorher keine fremden ungespeicherten Kartenänderungen offen waren.
# Aufruf (L_AshTests offen, kein Play): python Tools/ue_remote.py "G:/Game/Tools/u5_u3_08_testkarte.py" --project Ash --timeout 120   → Log ASH-U3-08
import math
import unreal

TAG = "ASH-U3-08"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshTests"):
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError(f"{TAG}: offene Kartenänderungen in {world.get_path_name()} – nicht gewechselt")
    unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshTests")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ORDNER = "AshTests/14_Character"
X, Y0 = 12300.0, -800.0            # Schild 13 steht bei x 11400 → nächster Platz im Raster 900
schon_offen = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
alle = eas.get_all_level_actors()
schild1 = next(a for a in alle if a.get_actor_label() == "AshT_1_TimberWall_Schild")
p1 = next(a for a in alle if a.get_actor_label() == "AshT_1_TimberWall_Werkbank").get_actor_location()
alt = [a for a in alle if str(a.get_folder_path()) == ORDNER and not a.get_actor_label().startswith(("AshT_14_IchSicht_", "AshT_14_Aussehen_"))]   # u4.7/u6.10 bleiben
for a in alt:
    eas.destroy_actor(a)


def boden(x, y):
    ignorieren = []
    for _ in range(8):
        hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, p1.z + 5000), unreal.Vector(x, y, p1.z - 8000),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ignorieren, unreal.DrawDebugTrace.NONE, True)
        if not hits:
            return p1.z
        weiter = False
        for h in hits:
            t = h.to_tuple()
            akt = t[9]
            if isinstance(akt, unreal.Actor) and "Landscape" in akt.get_class().get_name():
                return t[4].z
            if t[0] and isinstance(akt, unreal.Actor):
                ignorieren.append(akt)
                weiter = True
        if not weiter:
            break
    return p1.z


def schild(text, x, y, label, hoehe=320, gross=True):
    s = eas.duplicate_actor(schild1)
    s.set_actor_location(unreal.Vector(x, y, boden(x, y) + hoehe), False, False)
    s.text_render.set_text(unreal.Text(text))
    if not gross:
        s.text_render.set_editor_property("world_size", s.text_render.get_editor_property("world_size") * 0.5)
    s.set_actor_label(label)
    s.set_folder_path(ORDNER)
    return s


def setzen(a, label):
    a.set_actor_label(label)
    a.set_folder_path(ORDNER)
    return a


schild("14 Character", X, Y0, "AshT_14_Character_Schild")
mx, my = X, Y0 - 700.0                                  # Spiegel-Ecke vor dem Schild (Richtung −y wie die Stationen der anderen Höfe)
mz = boden(mx, my)
setzen(eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(mx, my, mz + 10)), "AshT_14_Figur_P")
schild("Stand on the mark – the mirror cameras show your face", mx, my - 470, "AshT_14_Spiegel_Schild", hoehe=200, gross=False)   # 10.11. 07:15 (Mangel az): hinter der Kamera „vorn“ (3,2 m), nicht mehr spiegelverkehrt im Bild; die Figur auf der Marke liest es
for name, winkel in (("vorn", -90), ("seitlich", 0), ("hinten", 90)):    # vorn = von −y her, die Figur schaut vom Schild weg (−y)
    w = math.radians(winkel)
    p = unreal.Vector(mx + 320 * math.cos(w), my + 320 * math.sin(w), mz + 165)          # 10.11. Überwacher: Kopf war oben angeschnitten → Kopfhöhe, Blick waagerecht, 3,2 m
    blick = unreal.MathLibrary.find_look_at_rotation(p, unreal.Vector(mx, my, mz + 165))  # Scheitel der Figur liegt bei ≈ 1,85 m (Bild 03:56: Kamera 1,50 → Kopf oben raus)
    kam = eas.spawn_actor_from_class(unreal.CameraActor, p, blick)
    kam.camera_component.set_editor_property("field_of_view", 30.0)                  # ganzer Kopf mit Luft darüber, Kopf etwa ein Drittel der Bildhöhe
    setzen(kam, f"AshT_14_Kamera_{name}")
w = math.radians(-45)
p = unreal.Vector(mx + 220 * math.cos(w), my + 220 * math.sin(w), mz + 260)
licht = eas.spawn_actor_from_class(unreal.RectLight, p, unreal.MathLibrary.find_look_at_rotation(p, unreal.Vector(mx, my, mz + 120)))
licht.rect_light_component.set_editor_property("intensity", 8.0)
setzen(licht, "AshT_14_Licht")
ok = None if schon_offen else les.save_current_level()
print(f"{TAG} {'PASSED' if ok or schon_offen == [] else 'HINWEIS'} Hof 14 Character bei x={X:.0f}: Schild, Prüfpunkt, 3 Kameras, Licht; {len(alt)} alte Teile ersetzt; "
      f"gespeichert={ok}; fremde Kartenänderungen vorher offen={schon_offen}")
