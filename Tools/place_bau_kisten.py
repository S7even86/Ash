# Testkarte L_AshTests: Bauteile-Kisten je Stufe (S7even 28.10.: „bitte für alle 3 arten stein holz stroh jeweils eine kiste mit den
# bauteilen, bitte auch höhere stückzahlen. die alte kiste entfernen“). Entfernt die alte Kiste „Bauteile“ samt Schild und stellt an ihren
# Platz eine Reihe: Stroh, Holz, Stein (Beute Ash_Debug_Bauteile_<Stufe>, alle Teile der Stufe) und Stationen (Ash_Debug_Bauteile, nur
# noch Werkbank, Lagerfeuer, Esse …). Inhalt aus Tools/gen_build_items.py → ash_loot_slice.csv → apply_loot.py.
# Mehrfach ausführbar (ersetzt die eigenen Kisten). Editor offen, kein Play, Karte ohne ungespeicherte Änderungen; speichert nur die Karte.
# Aufruf: ue_remote.py "G:/Game/Tools/place_bau_kisten.py" --project Ash --timeout 120
import unreal

TAG = "ASH-BAUKISTEN"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
REIHE = [  # (Kennung, Beute-Zeile, Schild, Plätze)
    ("Bau_Stroh", "Ash_Debug_Bauteile_Prim", "Bauteile Stroh", 52),
    ("Bau_Holz", "Ash_Debug_Bauteile_Holz", "Bauteile Holz", 44),
    ("Bau_Stein", "Ash_Debug_Bauteile_Stein", "Bauteile Stein", 44),
    ("Bau_Stationen", "Ash_Debug_Bauteile", "Stationen", 20),
]
ALT = ("Ash_Test_Kiste_Bauteile", "Ash_Test_Schild_Kiste_Bauteile") + tuple(p + k for k, _, _, _ in REIHE for p in ("Ash_Test_Kiste_", "Ash_Test_Schild_Kiste_"))
START = unreal.Vector(1929.0, 2728.0, 0.0)   # Platz der alten Kiste; die Reihe läuft von dort nach −y (bei y 3028 steht „Baupläne“)
SCHRITT = 300.0
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: Testkarte L_AshTests ist nicht geladen")
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
    raise RuntimeError(f"{TAG}: Karte hat ungespeicherte Änderungen (fremde?) – erst klären, nichts geändert")
loot = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
rows = {str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(loot)}
fehlt = [r for _, r, _, _ in REIHE if r not in rows]
if fehlt:
    raise RuntimeError(f"{TAG}: Beute-Zeilen fehlen {fehlt} – erst apply_loot.py")
cls = unreal.EditorAssetLibrary.load_blueprint_class("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1")

# Aussehen von Kiste und Schild von der alten Kiste übernehmen
alt = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(ALT)}
kiste_alt, schild_alt = alt.get("Ash_Test_Kiste_Bauteile"), alt.get("Ash_Test_Schild_Kiste_Bauteile")
dreh = kiste_alt.get_actor_rotation() if kiste_alt else unreal.Rotator(roll=0, pitch=0, yaw=180.0)
s_vers = (schild_alt.get_actor_location() - kiste_alt.get_actor_location()) if kiste_alt and schild_alt else unreal.Vector(41.0, 0.0, 180.0)
s_dreh = schild_alt.get_actor_rotation() if schild_alt else unreal.Rotator(roll=0, pitch=0, yaw=180.0)
s_groesse = schild_alt.text_render.get_editor_property("world_size") if schild_alt else 42.0
s_farbe = schild_alt.text_render.get_editor_property("text_render_color") if schild_alt else unreal.Color(255, 230, 150, 255)
for l, a in alt.items():
    eas.destroy_actor(a)
print(f"{TAG} entfernt: {sorted(alt)}")

andere = list(eas.get_all_level_actors())
plaetze, p = [], START
while len(plaetze) < len(REIHE) and (START - p).length() < SCHRITT * 12:
    im_weg = [a.get_actor_label() for a in andere if (a.get_actor_location() - p).length() < 150.0 and not isinstance(a, unreal.TextRenderActor)]
    if im_weg:
        print(f"{TAG} Platz {p.y:.0f} belegt von {im_weg[:3]} – übersprungen")
    else:
        plaetze.append(p)
    p = p - unreal.Vector(0.0, SCHRITT, 0.0)
if len(plaetze) < len(REIHE):
    raise RuntimeError(f"{TAG}: nicht genug freie Plätze")
for (kenn, row, schild, n), ort in zip(REIHE, plaetze):
    k = eas.spawn_actor_from_class(cls, ort, dreh)
    k.set_actor_label("Ash_Test_Kiste_" + kenn)
    k.set_folder_path("Ash/Test")
    k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=loot, row_name=row))
    for c in k.get_components_by_class(unreal.ActorComponent):
        if c.get_name() == "ContainerComponent":
            c.set_editor_property("Slots", n)   # Vorlage hat nur 15 Plätze, Stroh hat 49 Teile
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, ort + s_vers, s_dreh)
    t.text_render.set_text(unreal.Text(schild))
    t.text_render.set_editor_property("world_size", s_groesse)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    t.text_render.set_editor_property("text_render_color", s_farbe)
    t.set_actor_label("Ash_Test_Schild_Kiste_" + kenn)
    t.set_folder_path("Ash/Test/Schilder")
    print(f"{TAG} {schild} ({row}, {n} Plätze) bei {ort.x:.0f}/{ort.y:.0f}")
print(f"{TAG} gespeichert", les.save_current_level())
