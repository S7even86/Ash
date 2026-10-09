# Messsonde (nur lesen): welche Bedienelemente liegen im Spiel-Bild und wer hat die Tastatur? Für „Tastatur tot nach Laden“.
# Aufruf: ue_remote.py G:/Game/Tools/probe_focus.py --timeout 30   (während Play läuft)
import unreal

TAG = "ASH-FOCUS"
for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    if not pc:
        continue
    hud = pc.get_hud()
    print(f"{TAG} Welt {w.get_name()}, HUD {hud.get_name() if hud else None}, Mauszeiger {pc.get_editor_property('show_mouse_cursor')}")
    for wd in unreal.ObjectIterator(unreal.UserWidget):
        try:
            if wd.get_world() != w or not wd.is_in_viewport():
                continue
        except Exception:
            continue
        vis = wd.get_visibility()
        print(f"{TAG}   {wd.get_class().get_name()}: im Bild {wd.is_in_viewport()}, sichtbar {vis}, "
              f"Tastatur {wd.has_keyboard_focus()}, Fokus innen {wd.has_focused_descendants()}, fokussierbar {wd.is_focusable}")
