# Himmel aus Dynamic Volumetric Sky (02.10.2026, S7even: "die Nacht soll wie Nacht aussehen, paar Sterne … etwas ohne Fackel
# sehen" → "Ja, DVS überall"). Legt /Game/Ash/Systems/Weather/BP_AshDVS an (Kind von DVS BP_DynamicVolumetricSky) und stellt
# seine Standardwerte ein. Mehrfach ausführbar. Editor offen, kein Play.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_dvs.py --timeout 120
# Warum diese Werte (Bilderrunden Ash/Saved/Screenshots/Ash_Vergleich/dvs_tal_*.jpg):
#   - DVS rechnet mit sehr kleinen Lichtstärken (Sonne 10 lx, Belichtung EV100 0–8). Fackeln, Laternen und Materialien
#     im Tal (MGE/ESRPG) sind für eine Sonne von 12 000 lx gebaut → Sonne ×1200, Mond ×60, Sterne ×600, Belichtung je
#     Tageszeit um ~10 Blendenstufen angehoben. Nachts bleibt die Belichtung bei EV100 ≥ 6,5: es bleibt dunkel, aber im
#     Mondlicht sieht man Umrisse.
#   - Belichtungsmessung auf die hellen Bildteile (LowPercent 60, HighPercent 97) und Local Exposure (helle Bereiche 0,5):
#     sonst ist der Himmel unter den Bäumen weiß.
#   - Bloom gedämpft (0,5 statt bis 4), Sonnen-Schein 1 statt 8.
#   - Zeit und Wetter steuert unser Wettermanager (BP_AshSkyDriver_DVS): DynamicTime/DynamicWeather aus.
import re
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-DVSSETUP: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
PATH = "/Game/Ash/Systems/Weather/BP_AshDVS"
PARENT = "/Game/Vendor/DynamicVolumetricSky/Blueprints/BP_DynamicVolumetricSky"

if not eal.does_asset_exist(PATH):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(PARENT).generated_class())
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshDVS", "/Game/Ash/Systems/Weather", unreal.Blueprint, f)
    print("ASH-DVSSETUP BP_AshDVS angelegt", bp.get_path_name())
bp = unreal.load_asset(PATH)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
cdo = unreal.get_default_object(bp.generated_class())

VALUES = {
    "DynamicTime": False,            # Uhr kommt vom Wettermanager
    "DynamicWeather": False,         # Wetter kommt vom Wettermanager
    "AutoAddOcclusion": False,       # DVS-Innenraum-Erkennung: wirft mit unserer Figur Fehler (GetPlayerCharacter)
    "SunIntensityMultiplier": 1200.0,
    "MoonIntensityMultiplier": 15.0,   # 60 sah nachts wie Tag aus (S7even 02.10.)
    "StarsBrightness": 600.0,
    "SunBloomStrength": 1.0,
    "EnableVolumetricFog": True,     # Licht im Nebel (Tools/add_fog.mjs stellt den Nebel selbst)
    # Lumen (S7even 02.10.: "mache den Vergleich und wenn es gut aussieht lass es so") – braucht r.GenerateMeshDistanceFields=True
    # in Config/DefaultEngine.ini (sonst rote Meldung "Lumen is enabled, but has no ray tracing data"). Vergleich
    # Ash_Vergleich/lumen_vergleich.jpg: mehr Tiefe am Tag, Nacht mit Mondlicht; ca. 10–15 % weniger Bilder/s.
    # Grafik-Einstellung "Lumen aus" (02.10.): sperrt Lumen per r.Lumen.*.Allow, siehe Tools/add_lumen_option.mjs – hier nichts ändern.
    "GlobalIlluminationMethod": unreal.DynamicGlobalIlluminationMethod.LUMEN,
    "ReflectionMethod": unreal.ReflectionMethod.LUMEN,
}
for k, v in VALUES.items():
    cdo.set_editor_property(k, v)

STRUCTS = {
    "ExposurePerPeriod": {
        "*": {"ExposureCompensation": 0.0, "LowPercent": 60.0, "HighPercent": 97.0},
        "Sunrise": {"MinEV100": 9.0, "MaxEV100": 17.0, "HistogramMinEV100": 2.0, "HistogramMaxEV100": 20.0, "ExposureCompensation": -1.0},
        "Noon": {"MinEV100": 10.0, "MaxEV100": 17.0, "HistogramMinEV100": 2.0, "HistogramMaxEV100": 20.0, "ExposureCompensation": -1.5},
        "Sunset": {"MinEV100": 8.0, "MaxEV100": 17.0, "HistogramMinEV100": 0.0, "HistogramMaxEV100": 20.0, "ExposureCompensation": -0.5},
        "Night": {"MinEV100": 5.0, "MaxEV100": 12.0, "HistogramMinEV100": -2.0, "HistogramMaxEV100": 16.0},   # Mond ×15 + Lumen: dunkel, Landschaft im Mondlicht sichtbar (Bild lumen_nacht_ev5; ohne Lumen war 6,0 richtig)
    },
    "BloomPerPeriod": {"*": {"BloomIntensity": 0.5, "BloomSizeScale": 4.0}},
}
for prop, edits in STRUCTS.items():
    new_map = {}
    for period, struct in cdo.get_editor_property(prop).items():
        txt = struct.export_text()
        for field, val in {**edits.get("*", {}), **edits.get(str(period), {})}.items():
            txt, n = re.subn(rf"((?<=[(,]){field}_\d+_[0-9A-F]+=)[-0-9.]+", rf"\g<1>{float(val):.6f}", txt)
            if n != 1:
                raise RuntimeError(f"ASH-DVSSETUP: {prop}.{period}.{field} nicht gefunden")
        struct.import_text(txt)
        new_map[period] = struct
    cdo.set_editor_property(prop, new_map)

# Local Exposure (helle Bereiche 0,5, Schatten 0,9) stellt BP_AshSkyDriver_DVS zur Laufzeit am Nachbearbeitungs-Bauteil von
# DVS ein. NICHT hier über die Bauteil-Vorlage: geerbte Bauteile liefern die Vorlage der Elternklasse (Hersteller-Blueprint)!

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
cdo = unreal.get_default_object(bp.generated_class())
print("ASH-DVSSETUP Werte", {k: cdo.get_editor_property(k) for k in VALUES})
print("ASH-DVSSETUP Belichtung", {str(k): v.export_text()[:60] for k, v in cdo.get_editor_property("ExposurePerPeriod").items()})
bp.modify()
print("ASH-DVSSETUP gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False))
