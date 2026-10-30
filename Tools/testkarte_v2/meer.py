# Testkarte V2 (30.10., Regel „Testkarte mitziehen“): Schild und Prüfpunkt am Strand für das Meer – auf den Wellen treiben
# (AC_AshWater.WaveBob), Spritzer und Tauchblasen, nasse Haut, treibende Gegenstände (AC_AshFloat); Prüfungen check_water.py
# v2_welle, v2_fx, v2_nass, v2_treiben. Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Wasser/Meer).
# Speichert nur die Karte. Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/meer.py   → Log ASH-NEU
import unreal
TAG = "ASH-NEU"
log = lambda t: unreal.log(f"{TAG} {t}")
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ORDNER = "V2/Neu/Wasser/Meer"
X, Y = 158.0, -30.0                                       # m, am Strand oberhalb der Wasserlinie (Wasser ab x ≈ 166 m)


def boden(x, y):
    """Landschaftshöhe in cm (Wasserflächen und Plugin-Wasser zählen nicht)."""
    weg = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(("AshWater", "Ash_"))]
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 3000), unreal.Vector(x, y, -3000),
                                                  unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, weg, unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z if hit else 0.0


w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == ORDNER]
    for a in alt: eas.destroy_actor(a)
    x, y = X * 100, Y * 100
    z = boden(x, y)
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z + 220), unreal.Rotator(0, 0, 180))   # Schrift schaut zum Dorf (Westen)
    t = a.text_render
    t.set_text(unreal.Text("Meer: auf Wellen treiben, Spritzer, Tauchblasen,\nnasse Haut; Gegenstand fallen lassen: er treibt"))
    t.set_editor_property("world_size", 40)
    t.set_editor_property("text_render_color", unreal.Color(r=40, g=90, b=230, a=255))
    t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    a.set_actor_label("V2_Schild_Meer_Wellen"); a.set_folder_path(ORDNER)
    p = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x - 300, y, z + 60), unreal.Rotator(0, 0, 0))
    p.set_actor_label("V2_wasser_Meer_Wellen_P"); p.set_folder_path(ORDNER)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Meer-Schild und Prüfpunkt bei ({x / 100:.0f}, {y / 100:.0f}, {z / 100:.1f}) m; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
