# Grafik-Einstellung „Lumen“ (02.10.2026, S7even: „Denke an die Einstellung später zum Deaktivieren“):
# 1) dieses Skript legt die Assets an (falls sie fehlen) und sichert UI_GraphicSettings,
# 2) MSYS_NO_PATHCONV=1 node Tools/add_lumen_option.mjs (Logik, Menüzeile, Start-Anwendung),
# 3) dieses Skript erneut (Speichern). Editor offen, kein Play.
#   /Game/Ash/Core/BP_AshSettingsSave   SaveGame, Slot „AshSettings“: bLumenOff (Einstellungen je Rechner)
#   /Game/Ash/Core/BFL_AshSettings      IsLumenOn, SetLumenOn (schaltet + merkt), ApplyLumen, ApplySavedSettings
#   /Game/Ash/UI/WBP_AshLumenOption     Zeile „Lumen-Beleuchtung: Aus/An“ im ESRPG-Grafikmenü (UI_GraphicSettings)
# „Aus“ = r.Lumen.DiffuseIndirect.Allow 0 und r.Lumen.Reflections.Allow 0 (die Engine nimmt dann Himmelslicht und
# Bildschirm-Spiegelungen; Distanzfeld-Schatten des Himmelslichts bleiben). Gilt sofort, ohne „Übernehmen“.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_lumen_option.py --timeout 120
import os
import shutil
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-LUMENOPT: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MENU = "/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_GraphicSettings"
BACKUP = "G:/Game/Ash/Saved/VendorBackup/2026-10-02"
src = "G:/Game/Ash/Content/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_GraphicSettings.uasset"
if not os.path.exists(f"{BACKUP}/UI_GraphicSettings.uasset"):
    os.makedirs(BACKUP, exist_ok=True)
    shutil.copy2(src, BACKUP)
    print("ASH-LUMENOPT Sicherung", BACKUP)


def make_bp(path, parent, factory=None):
    if eal.does_asset_exist(path):
        return False
    folder, name = path.rsplit("/", 1)
    f = factory or unreal.BlueprintFactory()
    if parent is not None:
        f.set_editor_property("parent_class", parent)
    tools.create_asset(name, folder, None, f)
    print("ASH-LUMENOPT angelegt", path)
    return True


new = [make_bp("/Game/Ash/Core/BP_AshSettingsSave", unreal.SaveGame),
       make_bp("/Game/Ash/Core/BFL_AshSettings", None, unreal.BlueprintFunctionLibraryFactory())]
if not eal.does_asset_exist("/Game/Ash/UI/WBP_AshLumenOption"):
    tools.create_asset("WBP_AshLumenOption", "/Game/Ash/UI", unreal.WidgetBlueprint, unreal.WidgetBlueprintFactory())
    new.append(True)
    print("ASH-LUMENOPT angelegt /Game/Ash/UI/WBP_AshLumenOption")
if any(new):
    print("ASH-LUMENOPT jetzt Tools/add_lumen_option.mjs, dann dieses Skript erneut")
saved = []
for path in ("/Game/Ash/Core/BP_AshSettingsSave", "/Game/Ash/Core/BFL_AshSettings", "/Game/Ash/UI/WBP_AshLumenOption",
             MENU, "/Game/Ash/Core/BP_AshGameState"):
    b = unreal.load_asset(path)
    b.modify()
    saved.append((path.split("/")[-1], eal.save_loaded_asset(b, only_if_is_dirty=False)))
print("ASH-LUMENOPT gespeichert", saved)
