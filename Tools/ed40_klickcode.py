# ed40: läuft im Play-Abbild (hm_play Schritt py): Mitte des Widgets FELD der Seite SEITE in Pixeln der Ansicht (BFL_AshMenuDaten.ScreenRect), dann echter Mausklick (ed40_klick.ps1)
import subprocess
ws = [x for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.load_asset(SEITE).generated_class(), False) if x.is_in_viewport() or x.get_parent() is not None]
wd = ws[0].get_editor_property(FELD)
cdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/UI/Menus/BFL_AshMenuDaten").generated_class())
r = cdo.call_method("ScreenRect", (wd, w))   # Reihenfolge laut Signatur: widget, world_context
print("rect", FELD, r, "vis", wd.get_visibility(), "enabled", wd.get_is_enabled())
p, g = r[0], r[1]
x, y = int(p.x + g.x / 2), int(p.y + g.y / 2) + 36   # +36: Titelleiste des Play-Fensters liegt in der Slate-Fläche (Bild: Delete 36 px tiefer als ScreenRect)
subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/ed40_klick.ps1", str(x), str(y)], creationflags=0x08000000)
print("klick", x, y)
