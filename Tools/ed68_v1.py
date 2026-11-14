# ed68 Punkt 3: Fuelllicht nur fuer die Hose der Inventar-Vorschau (Lichtkanal 1), Haut bleibt unberuehrt.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
FILL = 30000.0
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
L = unreal.SubobjectDataBlueprintFunctionLibrary
def obj(h): return L.get_object(sub.k2_find_subobject_data_from_handle(h), True)
by = {}
for h in sub.k2_gather_subobject_data_for_blueprint(bp):
    c = obj(h)
    if c is not None and c.get_name() not in by: by[c.get_name()] = (h, c)
pl = by["PointLight_GEN_VARIABLE"][1]
if "HoseFuelllicht_GEN_VARIABLE" in by:
    h = by["HoseFuelllicht_GEN_VARIABLE"][0]
else:
    h, why = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=by["DefaultSceneRoot_GEN_VARIABLE"][0], new_class=unreal.PointLightComponent, blueprint_context=bp))
    sub.rename_subobject(h, "HoseFuelllicht")
c = obj(h)
ch = unreal.LightingChannels(); ch.set_editor_property("channel0", False); ch.set_editor_property("channel1", True)
c.set_editor_property("lighting_channels", ch)
c.set_editor_property("intensity", FILL)
c.set_editor_property("light_color", pl.get_editor_property("light_color"))
c.set_editor_property("relative_location", pl.get_editor_property("relative_location"))
c.set_editor_property("cast_shadows", False)
bot = by["Bottom_GEN_VARIABLE"][1]
chb = unreal.LightingChannels(); chb.set_editor_property("channel0", True); chb.set_editor_property("channel1", True)
bot.set_editor_property("lighting_channels", chb)
BT.compile_blueprint(bp)
print("ok", c.get_editor_property("intensity"), bot.get_editor_property("lighting_channels"))
