# Paket 3 (First Person), Schritte 1–2. Mehrfach ausführbar.
#   1. Taste: Aktion "AshToggleCamera" = V (Projekt-Eingaben, landet in Config/DefaultInput.ini).
#   2. Kamera-Werte: Zeile "Player_FirstPerson" in ESRPG DT_StanceCameraSettings (Eintrag in docs/esrpg-changes.md).
#      Federarm-Länge 0, Kamera 2 cm vor dem Drehpunkt. Den Drehpunkt legt AC_AshCameraMode über den Ziel-Versatz des
#      Federarms an die Augen (Socket AshEyes am Kopf), nicht über CameraOffset.Z: der dreht mit dem Blick und würde die
#      Kamera beim Hinunterschauen aus dem Körper schieben. CameraLag 100 = praktisch ohne Nachziehen (0 würde beim
#      Überblenden kurz „fast 0“ = Kamera bleibt stehen bedeuten, weil ESRPG den Wert weich überblendet).
import unreal

ACTION, KEY = "AshToggleCamera", "V"
ROW = "Player_FirstPerson"
SETTINGS = "(CameraOffset=(X=2.000000,Y=0.000000,Z=0.000000),CameraLength=0.000000,CameraLag=100.000000,MinPitch=-80.000000,MaxPitch=80.000000)"
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_StanceCameraSettings"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-FP: Play-Sitzung läuft – erst beenden")

# 1. Taste
inp = unreal.InputSettings.get_input_settings()
have = [m for m in inp.get_editor_property("action_mappings") if str(m.action_name) == ACTION]
used = [str(m.action_name) for m in inp.get_editor_property("action_mappings") if str(m.key.export_text()) == KEY and str(m.action_name) != ACTION]
if used:
    raise RuntimeError(f"ASH-FP: Taste {KEY} ist schon belegt: {used}")
if not have:
    key = unreal.Key()
    key.import_text(KEY)
    inp.add_action_mapping(unreal.InputActionKeyMapping(action_name=ACTION, key=key))
    inp.save_key_mappings()
    inp.force_rebuild_keymaps()
print("ASH-FP Taste:", [(str(m.action_name), m.key.export_text()) for m in inp.get_editor_property("action_mappings") if str(m.action_name) == ACTION],
      "(neu)" if not have else "(vorhanden)")

# 2. Tabellenzeile (über CSV; alle alten Zeilen müssen danach unverändert sein)
lib = unreal.DataTableFunctionLibrary
dt = unreal.load_asset(DT)
before = lib.export_data_table_to_csv_string(dt)
line = f'{ROW},"{SETTINGS}","{SETTINGS}"'
old_lines = [l for l in before.splitlines() if l.strip()]
if any(l == line for l in old_lines):
    print("ASH-FP Zeile vorhanden, unverändert")
else:
    kept = [l for l in old_lines if not l.startswith(ROW + ",")]
    if not lib.fill_data_table_from_csv_string(dt, "\n".join(kept + [line]) + "\n"):
        raise RuntimeError("ASH-FP: CSV-Import fehlgeschlagen")
    after = [l for l in lib.export_data_table_to_csv_string(dt).splitlines() if l.strip()]
    if [l for l in after if not l.startswith(ROW + ",")] != kept or line not in after:
        raise RuntimeError("ASH-FP: Tabelle nach dem Import nicht wie erwartet – NICHT gespeichert (Editor: Don't Save)")
    dt.modify()
    unreal.EditorAssetLibrary.save_loaded_asset(dt, only_if_is_dirty=False)
    print(f"ASH-FP Zeile {ROW} geschrieben, {len(kept) - 1} alte Zeilen unverändert, gespeichert")
print("ASH-FP Zeilen:", len(lib.get_data_table_row_names(dt)))

# 3. Bauteil AC_AshCameraMode anlegen (leer; Variablen und Logik schreibt Tools/add_first_person.mjs), Standardwerte setzen
#    und alles speichern, was Paket 3 anfasst. Reihenfolge insgesamt: dieses Skript -> add_first_person.mjs ->
#    create_player_character.py (hängt das Bauteil an die Figur) -> add_first_person.mjs -> dieses Skript.
AC_PATH, AC_NAME = "/Game/Ash/Systems/Camera", "AC_AshCameraMode"
DEFAULTS = {"EyeHeightOffset": 12.0,   # Ersatz-Augenhöhe (cm über dem Federarm-Drehpunkt), falls dem Körper der Socket AshEyes fehlt
            "BlendSpeed": 12.0,        # Tempo, mit dem die Kamera den Augen folgt (dämpft das Wackeln der Animation)
            # Kopf/Haare ausblenden, wenn die Kamera näher als … cm an den Augen ist (der Hinterkopf liegt ca. 20–25 cm
            # hinter den Augen, die Kamera schneidet ab 10 cm davor) bzw. wieder einblenden ab … cm. Bei langen Frisuren
            # erhöhen. Einblenden muss klar unter ca. 60 cm bleiben (engste Schulter-Kamera: Zielen mit dem Gewehr).
            "HeadHideDistance": 45.0,
            "HeadShowDistance": 45.0,
            "FinishSpeed": 400.0}      # cm/s für die letzte Strecke der Kamera durch den ausgeblendeten Kopf
eal = unreal.EditorAssetLibrary
ac = unreal.load_asset(f"{AC_PATH}/{AC_NAME}")
if not ac:
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", unreal.ActorComponent)
    ac = unreal.AssetToolsHelpers.get_asset_tools().create_asset(AC_NAME, AC_PATH, unreal.Blueprint, factory)
    print("ASH-FP Bauteil angelegt:", ac.get_path_name())
cdo = unreal.get_default_object(ac.generated_class())
try:
    for key, value in DEFAULTS.items():
        cdo.set_editor_property(key, value)
    unreal.BlueprintEditorLibrary.compile_blueprint(ac)
    cdo = unreal.get_default_object(ac.generated_class())
    print("ASH-FP Standardwerte:", {k: cdo.get_editor_property(k) for k in DEFAULTS})
except Exception as e:  # Variablen fehlen noch -> erst add_first_person.mjs ausführen
    print("ASH-FP Standardwerte noch nicht gesetzt (erst add_first_person.mjs):", e)
saved = []
# alle Körper-Meshes mit dem Socket AshEyes (add_first_person.mjs legt ihn an jedem vorhandenen MetaHuman-Körper an)
bodies = [str(d.package_name) for d in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path("/Game/MetaHumans", recursive=True)
          if str(d.asset_class_path.asset_name) == "SkeletalMesh" and str(d.asset_name).endswith("_BodyMesh")]
for path in [f"{AC_PATH}/{AC_NAME}", "/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Settings",
             "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"] + bodies:
    asset = unreal.load_asset(path)
    asset.modify()
    saved.append((path.split("/")[-1], eal.save_loaded_asset(asset, only_if_is_dirty=False)))
print("ASH-FP gespeichert:", saved)
