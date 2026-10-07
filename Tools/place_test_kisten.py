# Testkarte: die Kisten-Reihe auf dem Testboden neu und sortiert (S7even 07.10. morgens: „stell alle Kisten nochmal neu, sortiere
# sie: Rohstoffe, Steinwerkzeug, Metall usw.“). Entfernt alle bisherigen Test-Kisten und ihre Schilder und setzt die Reihe
# bei x 600 (Schilder x 480) von y −900 in 450-cm-Schritten neu, je Kiste eine Beute-Zeile aus Tools/ash_tables/ash_loot_slice.csv
# (vorher apply_loot.py). Mehrfach ausführbar. Editor offen, kein Play. Speichert die Karte.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/place_test_kisten.py --timeout 120
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
ROW = [  # (Kennung, Beute-Zeile, Schild)
    ("RohHolz", "Ash_Debug_Roh_Holz", "Rohstoffe: Holz und Fasern"),
    ("RohStein", "Ash_Debug_Roh_Stein", "Rohstoffe: Stein, Lehm, Kohle"),
    ("RohTier", "Ash_Debug_Roh_Tier", "Rohstoffe: Tier und Pflanze"),
    ("Steinwerkzeug", "Ash_Debug_Steinwerkzeug", "Steinwerkzeuge und Waffen"),
    ("Metall", "Ash_Debug_Metall", "Metall: Erz, Barren, Eisenwerkzeuge"),
    ("Kleidung", "Ash_Debug_Kleidung", "Kleidung"),
    ("Wasser", "Ash_Debug_Wasser", "Wasser: Krüge und Behälter"),
    ("Bauteile", "Ash_Debug_Bauteile", "Bauteile"),
    ("Plaene", "Ash_Debug_Plaene", "Baupläne"),
]
OLD_LABELS = ("Ash_Test_Kiste_", "Ash_Dev_TestKiste_", "AshWater_Test_Kiste", "Ash_Test_Schild_Kiste_", "AshWater_Test_Schild_Kiste",
              "Ash_Test_Schild_Werkzeuge", "Ash_Test_Schild_Bauteile")
X, X_SIGN, Y0, STEP, Z = 600.0, 480.0, -450.0, 450.0, 0.0
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-KISTEN: Play läuft")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError("ASH-KISTEN: Testkarte L_AshTests ist nicht geladen")
loot = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
rows = {str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(loot)}
missing = [r for _, r, _ in ROW if r not in rows]
if missing:
    raise RuntimeError(f"ASH-KISTEN: Beute-Zeilen fehlen {missing} – erst apply_loot.py")
cls = unreal.EditorAssetLibrary.load_blueprint_class("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1")
removed = []
for a in list(eas.get_all_level_actors()):
    if a.get_actor_label().startswith(OLD_LABELS):
        removed.append(a.get_actor_label())
        eas.destroy_actor(a)
print(f"ASH-KISTEN entfernt: {len(removed)} ({', '.join(removed)})")
others = [a for a in eas.get_all_level_actors()]
slots = []   # freie Plätze in der Reihe (belegte, z. B. durch Kampf_Bandit_A bei y −900, werden übersprungen)
y = Y0
while len(slots) < len(ROW) and y < Y0 + STEP * 20:
    blocking = [a.get_actor_label() for a in others if (a.get_actor_location() - unreal.Vector(X, y, Z)).length() < 220.0]
    if blocking:
        print(f"ASH-KISTEN Platz y {y:.0f} belegt von {blocking} – übersprungen")
    else:
        slots.append(y)
    y += STEP
if len(slots) < len(ROW):
    raise RuntimeError("ASH-KISTEN: nicht genug freie Plätze in der Reihe")
for i, (key, row, sign) in enumerate(ROW):
    x, y = X, slots[i]
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, Z), unreal.Rotator(roll=0, pitch=0, yaw=180.0))
    a.set_actor_label("Ash_Test_Kiste_" + key)
    a.set_folder_path("Ash/Test")
    a.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=loot, row_name=row))
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(X_SIGN, y, Z + 180.0), unreal.Rotator(roll=0, pitch=0, yaw=180.0))
    r = t.text_render
    r.set_text(unreal.Text(f"{i + 1} · {sign}"))
    r.set_editor_property("world_size", 42.0)
    r.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    r.set_editor_property("text_render_color", unreal.Color(255, 230, 150, 255))
    t.set_actor_label("Ash_Test_Schild_Kiste_" + key)
    t.set_folder_path("Ash/Test/Schilder")
    print(f"ASH-KISTEN {i + 1}: {sign} ({row}) bei {x:.0f}/{y:.0f}")
print("ASH-KISTEN gespeichert", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False))
