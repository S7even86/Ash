# Nach Tools/add_fog.mjs: Standardwerte für Bodennebel, Morgennebel und Nebelschwaden, kompilieren, speichern (02.10.2026).
# Werte aus den Bilder-Spikes (Ash/Saved/Screenshots/Ash_Vergleich/nebel_runde*.jpg). Editor offen, kein Play.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_fog.py --timeout 60
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-FOGSETUP: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
DRIVER = "/Game/Ash/Systems/Weather/BP_AshSkyDriver"
DRIVER_MGE = "/Game/Ash/Systems/Weather/BP_AshSkyDriver_MGE"
MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager"
DEFAULTS = {
    DRIVER: {
        # Nebel-Wetter: zweite Nebelschicht am Boden unter der Kamera
        "GroundFogDensity": 0.8,       # Dichte am Boden bei vollem Nebel (Sicht etwa 40–60 m)
        "GroundFogFalloff": 0.45,      # Abnahme nach oben (kleiner = Nebel reicht höher; 0,45 ≈ halbe Dichte alle 22 m)
        # Morgennebel (auch bei klarem Wetter), Ash-Uhr; im Tal geht die MGE-Sonne gegen 8:30 auf
        "MorningFogDensity": 0.25,     # 0,3 wirkte im MGE-Morgenlicht wie Rauch (Bogen nebel_runde6)
        "MorningFogFalloff": 2.0,      # Höchstwert der Engine: flacher Bodendunst, liegt in Senken, Hügel ragen heraus
        "MorningStart": 5.0, "MorningFullFrom": 7.0, "MorningFullTo": 9.5, "MorningEnd": 11.5,
        "MorningChance": 0.7,          # Anteil der Tage mit Morgennebel × Jahreszeit-Faktor
        "MorningSeason": [0.8, 0.4, 1.0, 0.6],  # Frühling, Sommer, Herbst, Winter
        "FogScatter": 0.2,             # Streuung des Volumennebels sonst (Tal: 0,16)
        "MorningScatter": 0.7,         # bei Morgennebel: Lichtschein gegen die Sonne
        "FogFollowSpeed": 0.5,         # wie schnell die Nebelschicht der Bodenhöhe unter der Kamera folgt
        "FogEyeHeight": 160.0,         # Kamera über dem Boden (cm)
        "VolumetricFogOn": True,       # Volumennebel immer an (Licht im Nebel); die Testkarte hatte ihn aus
        "VolFogClear": 0.05,           # Volumennebel-Dichte bei klarem Wetter (02.10. DVS: sonst milchiger Schleier)
        "VolFogFull": 1.0,             # … bei Nebel/Morgennebel
        "RainNightGlow": 8.0,          # Eigenschimmer der Regenstriche nachts (M_AshRain; Befund 03.10. Regennacht; Bilder 0,3 / 3 / 8: Ash_Vergleich/regen_nacht_vergleich.png)
        "VolFogNight": 0.15,           # nachts × 0,15 (Fackel leuchtet den Nebel sonst orange aus, Befund n4)
        # Nebelschwaden: Engine-Local-Fog-Volumes um die Kamera
        "WispCount": 10,
        "WispDistance": 2500.0,        # cm: Abstand der Bänke zur Kamera (40–100 %)
        "WispScale": 4.0,              # × 5 m Radius = 20 m
        "WispFlat": 0.35,              # Höhe/Breite: flache Bänke
        "WispDensity": 2.0,            # Dichte bei vollem Nebel (3 = deutlich dichtere Stellen, Bogen nebel_wisp_*)
        "WispRecycle": 4000.0,         # weiter weg → neuer Platz um die Kamera
        "WispDrift": unreal.Vector(40.0, 15.0, 0.0),  # cm/s: langsames Ziehen
    },
    MANAGER: {
        "WeatherGroundFog": [0.0, 1.0, 0.1, 0.0],  # Bodennebel je Wetter (klar, Nebel, Regen: leichter Dunst, bewölkt)
        "WeatherOvercast": [0.0, 0.8, 0.8, 0.6],   # Nebel 0,5 → 0,8: weicheres, graueres Licht; bewölkt 0,6 (auch in setup_paket6.py)
    },
}
for path, values in DEFAULTS.items():
    bp = unreal.load_asset(path)
    cdo = unreal.get_default_object(bp.generated_class())
    for key, value in values.items():
        cdo.set_editor_property(key, value)
    print(f"ASH-FOGSETUP {path.split('/')[-1]}:", {k: cdo.get_editor_property(k) for k in values})

saved = []
for path in (DRIVER, DRIVER_MGE, MANAGER):
    b = unreal.load_asset(path)
    unreal.BlueprintEditorLibrary.compile_blueprint(b)
    b.modify()
    saved.append((path.split("/")[-1], eal.save_loaded_asset(b, only_if_is_dirty=False)))
cdo = unreal.get_default_object(unreal.load_asset(DRIVER_MGE).generated_class())
print("ASH-FOGSETUP MGE-Kind erbt:", {k: cdo.get_editor_property(k) for k in ("GroundFogDensity", "WispCount", "MorningFogDensity")})
print("ASH-FOGSETUP gespeichert:", saved)
