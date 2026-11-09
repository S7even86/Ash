"""U4a in A3 (Leitung 09.11., Prüfer-Bedingung Testkarte): Schilder und Prüfpunkte für Sprache, Kiste 20, Werte im Ordner AshTests/A3_Pruefung.
Kopf aus u4a_testkarte.py:
U4a Schritt 9: Fenster-Plätze 7–11 auf L_AshTests (H:/ASH) hinter Platz 6, gleiche Reihe, blaue Schilder (Kopie von Platz 1),
Prüfpunkte AshT_<n>_<Name>_P, Gegenstände als Welt-Gegenstände (Kisten leeren sich beim Spielstart, siehe u3_testkarte.py).
7 Inventory, 8 Crafting (Werkbank + Schneiderbank), 9 Chest (volle und leere Truhe), 10 HUD (Temperatur-Zone, Kante, Fackel),
11 Fire (Lagerfeuer, Ofen, Brennstoff, Rohfleisch). Wiederholbar (eigene Ordner AshTests/7_ … 11_ werden vorher entfernt), speichert die Karte.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u4a_a3_testkarte.py" --timeout 300"""
import re
import unreal
TAG = "ASH-A3KARTE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshTests"), world.get_path_name()
alle = eas.get_all_level_actors()
schild1 = next(a for a in alle if a.get_actor_label() == "AshT_1_TimberWall_Schild")
p1 = next(a for a in alle if a.get_actor_label() == "AshT_1_TimberWall_Werkbank").get_actor_location()
ORDNER = "AshTests/A3_Pruefung"
for a in alle:
    if str(a.get_folder_path()) == ORDNER:
        eas.destroy_actor(a)


def boden(x, y):
    ign = []
    for _ in range(8):
        hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, p1.z + 5000), unreal.Vector(x, y, p1.z - 8000),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ign, unreal.DrawDebugTrace.NONE, True)
        if not hits:
            return p1.z
        weiter = False
        for h in hits:
            t = h.to_tuple()
            akt = t[9]
            if isinstance(akt, unreal.Actor) and "Landscape" in akt.get_class().get_name():
                return t[4].z
            if t[0] and isinstance(akt, unreal.Actor):
                ign.append(akt)
                weiter = True
        if not weiter:
            break
    return p1.z


def schild(text, x, y, ordner, label, hoehe=320, gross=True):
    s = eas.duplicate_actor(schild1)
    s.set_actor_location(unreal.Vector(x, y, boden(x, y) + hoehe), False, False)
    s.text_render.set_text(unreal.Text(text))
    if not gross:
        s.text_render.set_editor_property("world_size", s.text_render.get_editor_property("world_size") * 0.5)
    s.set_actor_label(label)
    s.set_folder_path(ordner)


def pruefpunkt(x, y, ordner, label):
    t = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x, y, boden(x, y) + 10))
    t.set_actor_label(label)
    t.set_folder_path(ordner)



def bei(label):
    return next(a for a in alle if a.get_actor_label() == label).get_actor_location()


k = bei("AshT_9_Truhe_Voll")
schild("Chest 20 slots / (Kiste 20 Plaetze)", k.x, k.y + 260, ORDNER, "AshT_A3_Kiste20_Schild", 220, False)
pruefpunkt(k.x, k.y + 160, ORDNER, "AshT_A3_Kiste20_P")
inv = [a for a in alle if a.get_actor_label().startswith("AshT_7_")]
b = inv[0].get_actor_location() if inv else unreal.Vector(k.x - 1200, k.y, k.z)
schild("Stats: Poison 0 % / Cold protection / (Werte: Gift, Kaelteschutz)", b.x, b.y + 420, ORDNER, "AshT_A3_Werte_Schild", 220, False)
pruefpunkt(b.x, b.y + 320, ORDNER, "AshT_A3_Werte_P")
schild("Settings > Language EN / DE / (Sprache umstellen)", b.x + 400, b.y + 420, ORDNER, "AshT_A3_Sprache_Schild", 220, False)
pruefpunkt(b.x + 400, b.y + 320, ORDNER, "AshT_A3_Sprache_P")
print(TAG, "gesetzt", [a.get_actor_label() for a in eas.get_all_level_actors() if str(a.get_folder_path()) == ORDNER])
print(TAG, "gespeichert", unreal.EditorLevelLibrary.save_current_level())
