"""U3a auf die neue L_AshTests (Auftrag Koordinator 05.11.): Platz 1 (Werkbank, blaues Schild, Prüfpunkt) nahe PlayerStart
und eine Welt-Ecke für p3/p4/p12/p13 (Bäume, Fels, Steine, Beerenstrauch, Baumstamm, Lagerfeuer, Wildschwein, Huhn).
Danach baut u3_testkarte.py unverändert die Plätze 2–6 (richtet sich nach Platz 1), dann u3_steine.py die Steine an Platz 2.
--trocken: nur Boden um den Bauplatz messen, nichts setzen. Öffnet L_AshTests, wenn nichts Ungespeichertes offen ist. Speichert die Karte.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_tests_platz1.py [--trocken]" --timeout 300"""
import math, sys, unreal
TAG = "ASH-U3TESTS"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
KARTE = "/Game/Ash/World/Maps/L_AshTests"
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world.get_path_name().startswith(KARTE):
    schmutzig = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    if schmutzig: raise SystemExit(f"{TAG}: offene Karte hat Ungespeichertes {[p.get_name() for p in schmutzig]}")
    assert les.load_level(KARTE)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
alle = eas.get_all_level_actors()
ps = next(a for a in alle if isinstance(a, unreal.PlayerStart)).get_actor_location()

def boden(x, y):   # nur Landschaft (Brushify-Landschaft ist ein Landscape-Actor); Treffer auf anderem ignorieren, wie u3_testkarte.py
    ignorieren = []
    for _ in range(8):
        weiter = False
        for h in unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, ps.z + 20000), unreal.Vector(x, y, ps.z - 20000),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ignorieren, unreal.DrawDebugTrace.NONE, True):
            t = h.to_tuple()
            if isinstance(t[9], unreal.Actor) and "Landscape" in t[9].get_class().get_name(): return t[4].z
            if t[0] and isinstance(t[9], unreal.Actor): ignorieren.append(t[9]); weiter = True
        if not weiter: break
    return None

# Bauplatz: Plätze 1–6 laufen nach +X (je 9 m, Platz 6 mit Stationen bis +6,9 km... nein: bis x0+5400+1600), Gegenstände nach -Y.
# PlayerStart steht 8 m vor der Reihe (+Y), Schilder schauen zu ihm (Text zeigt nach +X des Actors -> Gierwinkel 90).
x0, y0 = ps.x - 300, ps.y - 800
if "--trocken" in sys.argv:
    hs = [(x, y, boden(x, y)) for x in range(int(x0) - 2600, int(x0) + 7200, 400) for y in range(int(y0) - 1900, int(y0) + 900, 400)]
    fehlt = [h for h in hs if h[2] is None]; z = [h[2] for h in hs if h[2] is not None]
    print(TAG, "PlayerStart", ps, "| Boden min/max", round(min(z)), round(max(z)), "| ohne Landschaft:", len(fehlt), "von", len(hs))
    raise SystemExit(f"{TAG} TROCKEN")

for a in alle:   # alte Läufe dieses Skripts
    f = str(a.get_folder_path())
    if f in ("AshTests/1_TimberWall", "AshTests/U3a_Welt"): eas.destroy_actor(a)
def setze(cls_pfad, x, y, label, ordner, gier=0.0, hoch=0.0):
    cls = unreal.load_asset(cls_pfad).generated_class()
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, boden(x, y) + hoch), unreal.Rotator(0, 0, gier))
    a.set_actor_label(label); a.set_folder_path(ordner); return a
def schild(text, x, y, label, ordner):
    s = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, boden(x, y) + 320), unreal.Rotator(0, 0, 90))
    tr = s.text_render
    tr.set_text(unreal.Text(text)); tr.set_editor_property("world_size", 60.0)
    tr.set_editor_property("text_render_color", unreal.Color(r=40, g=90, b=230, a=255))
    tr.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    s.set_actor_label(label); s.set_folder_path(ordner); return s
def pruefpunkt(x, y, label, ordner):
    t = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x, y, boden(x, y) + 10))
    t.set_actor_label(label); t.set_folder_path(ordner)

o1 = "AshTests/1_TimberWall"
setze("/Game/Ash/Buildings/Blueprints/Final/BP_Workbench", x0, y0, "AshT_1_TimberWall_Werkbank", o1, gier=90)
schild("1  Timber Wall", x0, y0, "AshT_1_TimberWall_Schild", o1)
pruefpunkt(x0 + 234, y0 - 324, "AshT_1_TimberWall_P", o1)

# Welt-Ecke links von Platz 1 (Richtung -X), damit die Reihe nach +X frei bleibt
ow, wx = "AshTests/U3a_Welt", x0 - 1500
schild("Gather, Fire, Animals", wx, y0, "AshT_Welt_Schild", ow)
pruefpunkt(wx + 234, y0 - 324, "AshT_Welt_P", ow)
E, H = "/Game/Ash/World/Environment/", "/Game/Ash/Buildings/Blueprints/Harvestable/BP_Harvestable_Environment_"
for i, (pfad, dx, dy, name) in enumerate([
        (E + "BP_Environmental_Tree_Green_01", -700, -900, "Baum_1"), (E + "BP_Environmental_Tree_Green_02", 0, -1300, "Baum_2"),
        (E + "BP_Environmental_Rock", 700, -900, "Fels"),
        (H + "Stones", -400, -350, "Stein_1"), (H + "Stones", -250, -350, "Stein_2"),
        (H + "PurpleBerryBush", 0, -350, "Beerenstrauch"), (H + "Log", 350, -350, "Baumstamm"),
        ("/Game/Ash/Buildings/Blueprints/Final/BP_Campfire", 600, -350, "Lagerfeuer")]):
    setze(pfad, wx + dx, y0 + dy, f"AshT_Welt_{name}", ow)
A = "/Game/Ash/Characters/Enemies/AI/Characters/Animals/"
setze(A + "BP_Animal_Boar", wx - 500, y0 - 1700, "AshT_Welt_Wildschwein", ow, hoch=60)
setze(A + "BP_Animal_Chicken", wx + 500, y0 - 1700, "AshT_Welt_Huhn", ow, hoch=30)
les.save_current_level()
print(TAG, "FERTIG Platz 1 bei", round(x0), round(y0), "und Welt-Ecke gesetzt, Karte gespeichert")
