# Prüfläufe auf Deutsch. Im Editor-Play lädt die Engine beim Start immer die Grundsprache Englisch (BeginPIE -> EnableGameLocalizationPreview), ein Wechsel
# vor dem Play wirkt darum nicht, und ein Wechsel aus Python lädt Spieltexte nur mit Localization.ForceLoadGameLocalizationInEditor. Dieses Skript wartet auf
# den nächsten Play-Lauf, stellt darin die Sprache auf Deutsch und danach alles zurück (die Editor-Oberfläche muss Englisch bleiben). Speichert nichts.
# Aufruf direkt vor der Prüfung: ue_remote.py "G:/Game/Tools/pruefung_deutsch.py" --project Ash   (Editor offen, kein Play)
import unreal

TAG = "ASH-DEUTSCH"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
il = unreal.InternationalizationLibrary
LADEN = "Localization.ForceLoadGameLocalizationInEditor"
st = {"play": False, "warte": 0.0}


def takt(dt):
    if les.is_in_play_in_editor():
        if not st["play"] and unreal.EditorLevelLibrary.get_pie_worlds(False):
            st["play"] = True
            unreal.SystemLibrary.execute_console_command(None, f"{LADEN} 1")
            il.set_current_culture("de", False)
            print(f"{TAG} Play läuft auf {il.get_current_culture()}")
    elif st["play"] or st["warte"] > 120.0:
        unreal.SystemLibrary.execute_console_command(None, f"{LADEN} 0")
        il.set_current_culture("en", False)
        unreal.unregister_slate_post_tick_callback(h)
        print(f"{TAG} zurück auf {il.get_current_culture()}")
    else:
        st["warte"] += dt


h = unreal.register_slate_post_tick_callback(takt)
print(f"{TAG} wartet auf Play")
