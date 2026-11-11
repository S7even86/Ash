# Kapitel 16 (02.11.): Symbol der Alchemiestation neu, Tisch von vorn, groß und mittig. Ruft render_icons.py mit eigenem Licht auf; auf L_AshTests_V2 braucht die Aufnahme seit dem neuen Himmel Belichtung 12 statt 7, sonst bleibt sie schwarz.
# Spawnt und entfernt nur Hilfsakteure, die Karte wird nicht gespeichert. Aufruf im Editor (kein Play): Tools/ue_remote.py G:/Game/Tools/symbol_alchemytable.py --timeout 120
import os
import sys
import unreal

YAW, LICHT = -145.0, 4.0
os.environ.update(ASH_ICON_NUR_MODELL="1", ASH_ICON_MITTIG="1", ASH_ICON_YAW=str(YAW), ASH_FILL="0.9", ASH_EXPOSURE="12.3")
sys.argv = ["render_icons.py", "Ash_Build_AlchemyTable=/Game/Ash/Items/AlchemyTable/SM_AshAlchemyTable_001"]
akteure = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lichter = []
for dreh, neigung, anteil in ((YAW + 205, -45, 1.0), (YAW + 120, -20, 0.45)):
    a = akteure.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, -400000, 21000), unreal.Rotator(roll=0, pitch=neigung, yaw=dreh))
    c = a.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_editor_property("intensity", LICHT * anteil)
    c.set_editor_property("atmosphere_sun_light", False)
    c.set_editor_property("cast_shadows", anteil == 1.0)
    lichter.append(a)
try:
    exec(open("G:/Game/Tools/render_icons.py", encoding="utf-8").read())
finally:
    for a in lichter:
        akteure.destroy_actor(a)
    for k in ("ASH_ICON_NUR_MODELL", "ASH_ICON_MITTIG", "ASH_ICON_YAW", "ASH_FILL", "ASH_EXPOSURE"):
        os.environ.pop(k, None)
