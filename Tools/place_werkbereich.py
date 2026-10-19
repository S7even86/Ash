# Testkarte, Raum Herstellen: Werkbereich mit allen Ash-Herstellstationen (Auftrag 19.10.). Werkbank, Mörser und Lagerfeuer stehen
# schon (Ash_Test_Werkbank/_Moerser/_Lagerfeuer) und bleiben, wo sie sind. Neu: Schmelzofen + Esse (Stufe Furnace2), Amboss + Löschtrog
# + Blasebalg (Stufe Anvil3; AC_AshStationLevel sucht die Teile im Umkreis von 5 m), Schleifstein und eine Kiste mit allen Zutaten
# dieser Stationen, je ein voller Stapel (Beute-Zeile Ash_Debug_Werkbereich in Tools/ash_tables/ash_loot_slice.csv, vorher
# apply_loot.py Ash_Debug_Werkbereich). Mehrfach ausführbar (entfernt vorher alle Ash_Test_WB_*). Editor offen, kein Play.
# Speichert NICHT – L_AshTests speichern erst nach Absprache (andere Chats haben dort oft Ungespeichertes).
# Aufruf: Tools/ue_remote.py G:/Game/Tools/place_werkbereich.py --timeout 120
import unreal

TAG = "ASH-WB"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: Testkarte L_AshTests ist nicht geladen")
I = "/Game/Ash/Items/"
PLACE = [  # (Kennung, Klasse, x, y, Schild) – Raum Herstellen x 450..2000, y −68 (Zwischenwand) .. 1600
    ("Schmelzofen", I + "BP_AshFurnace", 800, 650, "Schmelzofen"),
    ("Esse", I + "Forge/BP_AshForge", 800, 950, "Esse (Ofen-Stufe 2)"),
    ("Loeschtrog", I + "QuenchTrough/BP_AshQuenchTrough", 1300, 550, "Löschtrog (Amboss-Stufe 2)"),
    ("Amboss", I + "BP_AshAnvil", 1300, 800, "Amboss"),
    ("Blasebalg", I + "Bellows/BP_AshBellows", 1300, 1050, "Blasebalg (Amboss-Stufe 3)"),
    ("Schleifstein", I + "Grindstone/BP_AshGrindstone", 1650, 600, "Schleifstein"),
    ("Kiste", "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1", 1050, 1400,
     "Zutaten aller Stationen"),
]
LOOT_ROW, SLOTS = "Ash_Debug_Werkbereich", 64
loot = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
if LOOT_ROW not in {str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(loot)}:
    raise RuntimeError(f"{TAG}: Beute-Zeile {LOOT_ROW} fehlt – erst apply_loot.py {LOOT_ROW}")
for a in list(eas.get_all_level_actors()):
    if a.get_actor_label().startswith("Ash_Test_WB_"):
        eas.destroy_actor(a)
for key, path, x, y, sign in PLACE:
    a = eas.spawn_actor_from_class(unreal.EditorAssetLibrary.load_blueprint_class(path), unreal.Vector(x, y, 0.0))
    a.set_actor_label("Ash_Test_WB_" + key)
    a.set_folder_path("Ash/Test/Werkbereich")
    if key == "Kiste":
        a.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=loot, row_name=LOOT_ROW))
        for c in a.get_components_by_class(unreal.ActorComponent):
            if c.get_class().get_name().startswith("BP_ContainerComponent"):
                c.set_editor_property("Slots", SLOTS)   # 53 Zutaten, Vorlage hat nur 15 Plätze
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x - 110.0, y, 220.0), unreal.Rotator(roll=0, pitch=0, yaw=180.0))
    r = t.text_render
    r.set_text(unreal.Text(sign))
    r.set_editor_property("world_size", 32.0)
    r.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    r.set_editor_property("text_render_color", unreal.Color(255, 230, 150, 255))
    t.set_actor_label("Ash_Test_WB_Schild_" + key)
    t.set_folder_path("Ash/Test/Werkbereich")
    print(f"{TAG} {key} bei {x}/{y}")
print(f"{TAG} fertig (Karte nicht gespeichert)")
