# Testkarte V2 (S7even 02.11. Punkt 9: Hof 3 ohne Weg; Materialraum und Arena je ein Weg zum Marktplatz): Das Tor des Materialraums endete an den Innenmauern, die Musterhalle war nur von hinten erreichbar.
# Kürzt Ash_Mat_Wand_West2 (y −60) auf x bis 50 m, Ash_Mat_Wand_West (x 57) auf y bis −79 m und teilt Ash_Mat_Wand_Nord (y −79) für eine Tür bei x 78–82,5 m. Die Wege selbst stehen in umzug.json (strassen), gemalt von landschaft.py.
# Mehrfach aufrufbar: arbeitet auf festen Endmaßen. Speichert nur die Karte. Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/hof3_wege.py   → Log ASH-HOF3
import unreal

TAG = "ASH-HOF3"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if ues.get_game_world() or ues.get_editor_world().get_name() != "L_AshTests_V2":
    raise RuntimeError(f"{TAG} Play läuft oder falsche Karte")
alle = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Ash_Mat_Wand_")}


def spanne(a, achse):
    o, e = a.get_actor_bounds(False)
    m, h = (o.x, e.x) if achse == "x" else (o.y, e.y)
    return m - h, m + h


def setze_spanne(a, achse, von, bis):
    """Wand längs der Weltachse auf von..bis (cm) bringen: längste Maßstabsachse anpassen, dann Mitte verschieben."""
    alt_von, alt_bis = spanne(a, achse)
    s = a.get_actor_scale3d()
    w = {"x": s.x, "y": s.y, "z": s.z}
    k = max(("x", "y"), key=lambda n: abs(w[n]))
    w[k] *= (bis - von) / (alt_bis - alt_von)
    a.set_actor_scale3d(unreal.Vector(w["x"], w["y"], w["z"]))
    v, b = spanne(a, achse)
    p = a.get_actor_location()
    d = (von + bis) / 2 - (v + b) / 2
    a.set_actor_location(unreal.Vector(p.x + d, p.y, p.z) if achse == "x" else unreal.Vector(p.x, p.y + d, p.z), False, False)
    v, b = spanne(a, achse)
    if abs(v - von) > 5 or abs(b - bis) > 5:
        raise RuntimeError(f"{TAG} {a.get_actor_label()} {v:.0f}..{b:.0f} statt {von}..{bis}")


w2 = alle["Ash_Mat_Wand_West2"]
setze_spanne(w2, "x", spanne(w2, "x")[0], 5000)
ww = alle["Ash_Mat_Wand_West"]
setze_spanne(ww, "y", spanne(ww, "y")[0], -7923)
n1 = alle["Ash_Mat_Wand_Nord"]
n2 = alle.get("Ash_Mat_Wand_Nord2")
if not n2:
    n2 = eas.duplicate_actor(n1)
    n2.set_actor_label("Ash_Mat_Wand_Nord2")
    n2.set_folder_path(str(n1.get_folder_path()))
ende = 9158
setze_spanne(n1, "x", spanne(n1, "x")[0], 7800)
setze_spanne(n2, "x", 8250, ende)
print(TAG, "PASSED", {a.get_actor_label(): [round(v) for v in spanne(a, "x") + spanne(a, "y")] for a in (w2, ww, n1, n2)}, "gespeichert", les.save_current_level())
