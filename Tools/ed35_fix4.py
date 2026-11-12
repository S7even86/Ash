# ed35 Teil 4: FigurHaarLod - Make-Knoten: Override-Haken je Pin (bIsOverrideEnabled) aus. Sonst setzt der Knoten fuer jeden gezeigten Pin den Override des Struct-Felds
# (Breite 0.1 cm, Wurzel/Spitze 1.0, Schattendichte, Raytracing, Laenge 1.0 statt der Asset-Werte, z.B. Breite 0.003-0.024 cm). Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED35-FIX4"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = BT.get_graph(b, "FigurHaarLod")
mk = [k for k in BT.find_nodes(g, "") if "MakeStruct" in k.get_name()]
assert len(mk) == 4
sp0 = list(mk[0].get_editor_property("show_pin_for_properties"))
print(TAG, "Felder", [m for m in dir(sp0[0]) if not m.startswith("_") and not callable(getattr(sp0[0], m))])
for k in mk:
    sp = list(k.get_editor_property("show_pin_for_properties"))
    for x in sp:
        x.set_editor_property("show_pin", True)
        x.set_editor_property("is_override_enabled", False)
    k.set_editor_property("show_pin_for_properties", sp)
_, n0 = bt_dsl.compile_errors(b.get_name())
BT.compile_blueprint(b)
print(TAG, "Fehler", bt_dsl.compile_errors(b.get_name(), n0)[0])
for k in mk:
    print(TAG, k.get_name(), [(str(x.get_editor_property('property_name')), x.get_editor_property('show_pin'), x.get_editor_property('is_override_enabled')) for x in k.get_editor_property("show_pin_for_properties")][:9])
