"""Kontrollbilder des Figur-Fensters ohne Bildschirm (26.10.): Play in L_AshMainMenu, „Neues Spiel“ öffnen, Shot showui (ganze Figur), Gesicht, Shot showui.
Bilder: Ash/Saved/Screenshots/WindowsEditor/ScreenShot*.png (die zwei neuesten). Aufruf: bash Tools/run_check.sh Tools/figur_kontrollbild.py ASH-FIGURBILD"""
import unreal
TAG = "ASH-FIGURBILD"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ED = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
KARTE = "/Game/Ash/World/Maps/L_AshMainMenu"; before = ED.get_editor_world().get_path_name().split(".")[0]
MAIN = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshMainMenu").generated_class()
st = {"t": 0.0, "i": 0}
def world(): return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]
def main():
    return [w for w in unreal.WidgetLibrary.get_all_widgets_of_class(world(), MAIN, False) if w.is_in_viewport()][0]
def s_culture(): unreal.SystemLibrary.execute_console_command(world(), "culture=de")   # Bilder auf Deutsch, auch wenn ein Sprachtest vorher auf en stand
def s_open(): main().call_method("MenuChosen", (unreal.Name("New"),)); print(TAG, "offen")
def s_shot(): unreal.SystemLibrary.execute_console_command(world(), "Shot showui"); print(TAG, "Bild ganz")
def s_face(): main().get_editor_property("Pick").call_method("FigurGesicht", (True,))
def s_shot2(): unreal.SystemLibrary.execute_console_command(world(), "Shot showui"); print(TAG, "Bild Gesicht")
def s_end(): les.editor_request_end_play()
STEPS = [(7.0, s_culture), (8.5, s_open), (12.0, s_shot), (12.5, s_face), (14.5, s_shot2), (15.0, s_end)]
def tick(dt):
    if not les.is_in_play_in_editor() and st["i"] == 0: return
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            if ED.get_editor_world().get_path_name().split(".")[0] != before: les.load_level(before)
            print(TAG, "PASSED (Bilder in Ash/Saved/Screenshots/WindowsEditor)")
        return
    tt, fn = STEPS[st["i"]]
    if st["t"] < tt: return
    st["i"] += 1
    try: fn()
    except Exception as e: print(TAG, "fehler", e)
if ED.get_editor_world().get_path_name().split(".")[0] != KARTE: les.load_level(KARTE)
les.editor_request_begin_play(); h = unreal.register_slate_post_tick_callback(tick); print(TAG, "gestartet")
