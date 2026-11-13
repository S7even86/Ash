# ED50 Punkt 1 Nachtrag: der alte Lobby-Zaehler (txtCountdown, grosse Umrissziffer in der Bildmitte) doppelte den neuen Zaehler. Umriss unsichtbar (Text, Animation und Tick-Ton bleiben, WBP_AshLager liest den Text); Lager-Zaehler auf Groesse 96.
import sys
import unreal
sys.argv_hm = []
sys.argv = [sys.argv[0], "-"]
exec(open("G:/Game/Tools/u4b_menue.py", encoding="utf-8").read())
TAG = "ED50-C"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ED50: Play laeuft")
PL = "/Game/Ash/UI/Lobby/W_LobbyMenu"
unreal.load_asset(PL)
w = unreal.find_object(None, f"{bp_pfad(PL)}:WidgetTree.txtCountdown")
f = w.get_editor_property("font")
o = f.get_editor_property("outline_settings")
c = o.get_editor_property("outline_color")
c.set_editor_property("a", 0.0)
o.set_editor_property("outline_color", c)
f.set_editor_property("outline_settings", o)
w.set_editor_property("font", f)
print(TAG, "Umriss", w.get_editor_property("font").get_editor_property("outline_settings").get_editor_property("outline_color").export_text())
PA = "/Game/Ash/UI/Menus/WBP_AshLager"
unreal.load_asset(PA)
cd = w_(PA, "Countdown")
text(cd, "", font("F_AshCinzel", "SemiBold", 96, 200), lin("#F0CF7A"), upper=True, shadow=SCHATTEN)
print(TAG, kompilieren(PL), kompilieren(PA))
meine.extend([PL, PA])
speichern()
