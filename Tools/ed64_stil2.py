# ed64 Befund 1: Rueckfrage im Laden-Fenster: Abbrechen bekommt Hauptknopf-Stil von KnopfLaden, Loeschen bleibt schlicht.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
def bpp(p): return f"{p}.{p.rsplit('/', 1)[1]}"
S = "/Game/Ash/UI/Menus/WBP_AshSaveWindow"
g = lambda n: unreal.find_object(None, f"{bpp(S)}:WidgetTree.{n}")
nein, laden = g("FrageNein"), g("KnopfLaden")
nein.set_editor_property("widget_style", laden.get_editor_property("widget_style"))
nein.set_editor_property("background_color", laden.get_editor_property("background_color"))
nt, lt = g("FrageNeinText"), g("KnopfLadenText")
for pr in ("font", "color_and_opacity", "shadow_offset", "shadow_color_and_opacity"):
    try: nt.set_editor_property(pr, lt.get_editor_property(pr))
    except Exception as e: print("pr", pr, e)
bp = unreal.load_asset(S); BT.compile_blueprint(bp)
print("fertig", nein.get_editor_property("widget_style").get_editor_property("normal").get_editor_property("tint_color"))
open(OUT, "w").write("ok")
