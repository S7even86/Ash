# Übergang beim Durchschlafen (02.10.2026, S7even: "Übergang fürs Schlafen, ca. 3–5 Sekunden mit einem Text"):
# 1) dieses Skript legt /Game/Ash/UI/WBP_AshSleepFade an (falls es fehlt), 2) MSYS_NO_PATHCONV=1 node Tools/add_sleep_fade.mjs
# (Aufbau und Logik), 3) dieses Skript erneut (Stellwerte, Speichern). Editor offen, kein Play.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_sleep_fade.py --timeout 120
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-SLEEPFADE: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
WIDGET = "/Game/Ash/UI/WBP_AshSleepFade"
if not eal.does_asset_exist(WIDGET):
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("WBP_AshSleepFade", "/Game/Ash/UI", unreal.WidgetBlueprint, unreal.WidgetBlueprintFactory())
    print("ASH-SLEEPFADE WBP_AshSleepFade angelegt – jetzt Tools/add_sleep_fade.mjs, dann dieses Skript erneut")
MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager"
VALUES = {
    "SleepFadeIn": 1.0,      # s: Bild wird schwarz
    "SleepFadeHold": 2.5,    # s: schwarz mit Text "Die Nacht vergeht …" (in dieser Zeit springt die Uhr auf den Morgen)
    "SleepFadeOut": 1.5,     # s: Bild kommt zurück – zusammen 5 s
    "SleepSkipDelay": 1.3,   # s nach Beginn: Uhr springt, alle stehen auf (Bild ist dann schwarz)
}
bp = unreal.load_asset(MANAGER)
cdo = unreal.get_default_object(bp.generated_class())
try:
    for k, v in VALUES.items():
        cdo.set_editor_property(k, v)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print("ASH-SLEEPFADE Wettermanager", {k: unreal.get_default_object(bp.generated_class()).get_editor_property(k) for k in VALUES})
except Exception as e:
    print("ASH-SLEEPFADE Stellwerte fehlen noch (erst add_sleep_fade.mjs):", e)
saved = []
for path in (MANAGER, WIDGET, "/Game/Ash/UI/WBP_AshSurvivalInfo", "/Game/Ash/Core/BP_AshGameState"):
    b = unreal.load_asset(path)
    b.modify()
    saved.append((path.split("/")[-1], eal.save_loaded_asset(b, only_if_is_dirty=False)))
print("ASH-SLEEPFADE gespeichert", saved)
