# Testkarte: zwei Kisten für die Asset-Leiter Stufe 1 (S7even 07.10. morgens: „eine neue Kiste mit den ganzen neuen Werkzeugen“):
# „Neue Werkzeuge“ (Beute-Zeile Ash_Debug_Werkzeuge: Steinwerkzeuge, Messer, Fackel, Eisenwerkzeuge, Erz, Barren, Stein) und
# „Neue Bauteile“ (Ash_Debug_Bauteile: Lagerfeuer, Werkbank, Truhe, Flagge, Tür, Wandfackel, Bett, Fenster, Stehfackel) –
# Zeilen in Tools/ash_tables/ash_loot_slice.csv, eingespielt mit apply_loot.py. Neben der Kiste „Kleidung“, Muster
# Tools/place_kleidung_kiste.py. Mehrfach ausführbar. Editor offen, kein Play. Speichert die Karte.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/place_werkzeug_kisten.py --timeout 60
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
CHESTS = [("Ash_Test_Kiste_Werkzeuge", "Ash_Debug_Werkzeuge", "Kiste: Neue Werkzeuge", 450.0),
          ("Ash_Test_Kiste_Bauteile", "Ash_Debug_Bauteile", "Kiste: Neue Bauteile", 900.0)]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-KISTE: Play läuft")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError("ASH-KISTE: Testkarte L_AshTests ist nicht geladen")
loot = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
rows = {str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(loot)}
cls = unreal.EditorAssetLibrary.load_blueprint_class("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1")
actors = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
ref = actors["Ash_Test_Kiste_Kleidung"].get_actor_location()
for label, row, sign, dy in CHESTS:
    if row not in rows:
        raise RuntimeError(f"ASH-KISTE: Beute-Zeile {row} fehlt – erst apply_loot.py")
    if label in actors:
        print("ASH-KISTE schon da:", label)
        continue
    # erster freier Platz in der Kisten-Reihe (neben „Kleidung“ steht schon die Wasser-Kiste): 450-cm-Schritte in +y, dann -y
    x, y = ref.x, None
    for cand in (450.0, 900.0, 1350.0, 1800.0, 2250.0, -450.0, -900.0, -1350.0):
        blocking = [l for l, a in actors.items() if (a.get_actor_location() - unreal.Vector(x, ref.y + cand, ref.z)).length() < 250.0]
        if not blocking:
            y = ref.y + cand
            break
    if y is None:
        raise RuntimeError(f"ASH-KISTE: kein freier Platz in der Kisten-Reihe für {label}")
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, ref.z), unreal.Rotator(roll=0, pitch=0, yaw=180.0))
    a.set_actor_label(label)
    a.set_folder_path("Ash/Test")
    a.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=loot, row_name=row))
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x - 120.0, y, ref.z + 180.0), unreal.Rotator(roll=0, pitch=0, yaw=180.0))
    r = t.text_render
    r.set_text(unreal.Text(sign))
    r.set_editor_property("world_size", 42.0)
    r.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    r.set_editor_property("text_render_color", unreal.Color(255, 230, 150, 255))
    t.set_actor_label("Ash_Test_Schild_" + label.split("_")[-1])
    t.set_folder_path("Ash/Test/Schilder")
    actors[label] = a
    print(f"ASH-KISTE gesetzt: {label} ({row}) bei {x:.0f}/{y:.0f}")
print("ASH-KISTE gespeichert", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False))
