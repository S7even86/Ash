# Testgelände: speichert BP_AshTestTisch und stellt einen bestückten Beispieltisch in den Ausrüstungsraum von L_AshTests
# (Ash_Test_Tisch_Beispiel: Fackel, Stein-Beil, Messer, Bogen, Stein-Spitzhacke). Weitere Tische stellt S7even selbst auf
# (BP_AshTestTisch ins Level ziehen, Liste „Items“ füllen: Zeile aus DT_Items + Menge). Wiederholbar.
# Aufruf: ue_remote.py G:/Game/Tools/place_test_tisch.py --timeout 120   (Editor offen, L_AshTests geladen, kein Play)
import unreal

TAG = "ASH-TESTTISCH"
BP = "/Game/Ash/Dev/Testgelaende/BP_AshTestTisch"
ROWS = ["Weapon_Torch", "Tool_StoneHatchet", "Ash_Knife", "Weapon_Bow", "Tool_StonePickaxe"]
DT = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items'"
LABEL = "Ash_Test_Tisch_Beispiel"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
bp = unreal.load_asset(BP)
print(f"{TAG} BP gespeichert {unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)}")
for a in eas.get_all_level_actors():
    if a.get_actor_label() == LABEL:
        eas.destroy_actor(a)
t = eas.spawn_actor_from_class(bp.generated_class(), unreal.Vector(700, 3000, 0), unreal.Rotator(roll=0, pitch=0, yaw=90))
t.set_actor_label(LABEL)
t.set_folder_path("Testgelaende")
items = t.get_editor_property("Items")
items.resize(len(ROWS))                  # Standard-Einträge vom Typ STR_Item, dann per Text füllen
for i, row in enumerate(ROWS):
    e = items[i]
    e.import_text(f'(ItemHandle=(DataTable="{DT}",RowName="{row}"),Amount=1,Charges=-1,Durability=-1.000000,Decay=-1.000000)')
    items[i] = e
t.set_editor_property("Items", items)
print(f"{TAG} Beispieltisch: {[i.export_text()[:80] for i in t.get_editor_property('Items')]}")
print(f"{TAG} Karte gespeichert {les.save_current_level()}")
