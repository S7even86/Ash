"""Testbecken nachstellen, ohne es neu aufzubauen (05.10.: S7even hat es von Hand umgebaut – versenkt, Flachzone/Rampe versetzt):
- Schwimm-Volume AshWater_Test_PV endet SWIM_SINK cm unter dem Spiegel (Schwimmlage)
- Marker AshWater_Test_Flach sitzt über der Flachzone (die Prüfungen stellen die Figur dort zum Waten hin)
- Kiste "Krüge" (Beute Ash_Debug_Wasser) neben der Kiste "Kleidung", falls sie fehlt
Speichert NICHT (die Karte ist oft gerade in Arbeit) – danach selbst speichern.
Aufruf: ue_remote.py G:/Game/Tools/adjust_water_test.py --project Ash   (Editor offen, kein Play, L_AshTests geladen)"""
import unreal

TAG = "ASH-WATERADJ"
SWIM_SINK = 12.0
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if "L_AshTests" not in world.get_path_name():
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
water, pv = acts["AshWater_Test"], acts["AshWater_Test_PV"]
surface = water.get_actor_location().z
o, e = pv.get_actor_bounds(False)
loc = pv.get_actor_location()
want = surface - SWIM_SINK
pv.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z + (want - (o.z + e.z))), False, False)
o, e = pv.get_actor_bounds(False)
print(f"{TAG} Schwimm-Volume: Oberkante {o.z + e.z:.0f} cm, Spiegel {surface:.0f} cm (endet {surface - (o.z + e.z):.0f} cm darunter)")

zone, mark = acts.get("AshWater_Test_Flachzone"), acts.get("AshWater_Test_Flach")
if zone and mark:
    zo, ze = zone.get_actor_bounds(False)
    mark.set_actor_location(unreal.Vector(zo.x, zo.y, surface), False, False)
    print(f"{TAG} Marker Flachzone: ({zo.x:.0f}, {zo.y:.0f}), Wasser dort {surface - (zo.z + ze.z):.0f} cm tief")

if "AshWater_Test_Kiste" not in acts and "Ash_Test_Kiste_Wasser" not in acts:   # 15.10.: S7evens Kiste heißt jetzt Ash_Test_Kiste_Wasser
    ref = acts["Ash_Test_Kiste_Kleidung"].get_actor_location()
    x, y = ref.x, ref.y + 450.0
    blocking = [l for l, a in acts.items() if (a.get_actor_location() - unreal.Vector(x, y, ref.z)).length() < 200.0]
    if blocking:
        raise RuntimeError(f"{TAG}: Platz für die Krug-Kiste belegt von {blocking}")
    cls = unreal.EditorAssetLibrary.load_blueprint_class("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1")
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, ref.z), unreal.Rotator(roll=0, pitch=0, yaw=180.0))
    a.set_actor_label("AshWater_Test_Kiste")
    a.set_folder_path("Ash/Test")
    a.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists"), row_name="Ash_Debug_Wasser"))
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x - 120.0, y, ref.z + 180.0), unreal.Rotator(roll=0, pitch=0, yaw=180.0))
    t.text_render.set_text(unreal.Text("Kiste: Krüge"))
    t.text_render.set_editor_property("world_size", 42.0)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    t.text_render.set_editor_property("text_render_color", unreal.Color(255, 230, 150, 255))
    t.set_actor_label("AshWater_Test_Schild_Kiste")
    t.set_folder_path("Ash/Test/Schilder")
    print(f"{TAG} Kiste 'Krüge' gesetzt bei ({x:.0f}, {y:.0f}) neben der Kiste 'Kleidung'")
else:
    print(f"{TAG} Kiste 'Krüge' schon da")
print(f"{TAG} fertig – Karte NICHT gespeichert")
