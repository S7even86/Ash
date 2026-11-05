"""Test Kit am PlayerStart von L_AshTests (Wunsch S7even 05.11.: „lege mir alle sachen welche ich zum testen benötige in eine kiste“).
Weg: BPC_ChestInventoryComponent füllt beim BeginPlay als Server aus „Random Loot Data Table“, wenn „Random Loot Spawn Count“ > 0
(Zeilen gemischt, jede Zeile mit Chance >= Zufall). Mit Chance 1 und fester Menge legt sie jede Zeile ein. Keine fremde Funktion geändert.
Legt /Game/Ash/Dev/TestKit/DT_AshTestKit an (Zeilenstruktur wie DT_ItemSpawner_Common), setzt eine BP_BigChest mit blauem Schild.
Wiederholbar (Ordner AshTests/0_TestKit wird vorher geleert). Speichert Tabelle und Karte.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_testkit.py" --timeout 300"""
import csv, io, unreal
TAG = "ASH-TESTKIT"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshTests"), world.get_path_name()
EAL, LIB = unreal.EditorAssetLibrary, unreal.DataTableFunctionLibrary
INHALT = [("Ash_Bow", 1), ("Ash_Arrow_Wood", 25), ("Ash_Arrow_Wood", 25), ("Ash_Hatchet_Stone", 1), ("Ash_Pickaxe_Stone", 1),
          ("Ash_Sword", 1), ("Ash_Cloth_Linen_Body", 1), ("Ash_Meat_Cooked", 10), ("Ash_Meat_Raw", 10), ("Ash_HealthPotion_2", 5),
          ("Ash_Wood", 100), ("Ash_SharpStone", 1), ("Ash_Linen", 20), ("Ash_Leather", 20)]   # 14 = Kistengröße BP_BigChest (an der Instanz gesperrt)
out = io.StringIO(); w = csv.writer(out, lineterminator="\n"); w.writerow(["---", "ID", "Minimum Spawn Amount", "Maximum Spawn Amount", "Chance"])
for i, (n, m) in enumerate(INHALT): w.writerow([f"{n}_{i + 1}", n, m, m, "1.000000"])
soll = out.getvalue()
P = "/Game/Ash/Dev/TestKit/DT_AshTestKit"
if EAL.does_asset_exist(P): dt = EAL.load_asset(P)
else:
    f = unreal.DataTableFactory(); f.struct = EAL.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemSpawner_Common").get_editor_property("row_struct")
    dt = unreal.AssetToolsHelpers.get_asset_tools().create_asset("DT_AshTestKit", "/Game/Ash/Dev/TestKit", unreal.DataTable, f)
assert LIB.fill_data_table_from_csv_string(dt, soll)
ist = list(csv.reader(io.StringIO(LIB.export_data_table_to_csv_string(dt))))
assert [z[:2] + [str(int(float(z[2]))), str(int(float(z[3])))] for z in ist[1:]] == [[f"{n}_{i + 1}", n, str(m), str(m)] for i, (n, m) in enumerate(INHALT)], ist[:3]
EAL.save_loaded_asset(dt, only_if_is_dirty=False)

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == "AshTests/0_TestKit": eas.destroy_actor(a)
O, x, y = "AshTests/0_TestKit", 200.0, -250.0   # PlayerStart steht bei 0/0, Platz 1 bei -300/-800
kiste = eas.spawn_actor_from_class(unreal.load_asset("/Game/Ash/Dev/TestKit/BP_AshTestKit").generated_class(),   # u3_testkit_klasse.py
                                   unreal.Vector(x, y, 0), unreal.Rotator(0, 0, 90))
kiste.set_actor_label("AshT_0_TestKit_Kiste"); kiste.set_folder_path(O)
komp = kiste.get_component_by_class(unreal.load_asset("/Game/Ash/Core/Components/BPC_ChestInventoryComponent").generated_class())
s = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, 260), unreal.Rotator(0, 0, 90))
tr = s.text_render; tr.set_text(unreal.Text("Test Kit")); tr.set_editor_property("world_size", 60.0)
tr.set_editor_property("text_render_color", unreal.Color(r=40, g=90, b=230, a=255))
tr.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
s.set_actor_label("AshT_0_TestKit_Schild"); s.set_folder_path(O)
# Tabelle und Zähler kommen aus der Klasse BP_AshTestKit (an der Instanz ging der Zähler beim Neuaufbau verloren)
komp = kiste.get_component_by_class(unreal.load_asset("/Game/Ash/Core/Components/BPC_ChestInventoryComponent").generated_class())
groesse = komp.get_editor_property("Inventory Size")
assert len(INHALT) <= groesse, (len(INHALT), groesse)
print(TAG, "gesetzt", komp.get_editor_property("Random Loot Data Table").get_name(), komp.get_editor_property("Random Loot Spawn Count"), "Größe", groesse)
les.save_current_level()
print(TAG, "FERTIG", len(INHALT), "Zeilen, Karte gespeichert")
