# Himmels-Treiber für Ultra Dynamic Sky (27.10.2026, Kapitel 12 Aufgabe 1): /Game/Ash/Systems/Weather/BP_AshSkyDriver_UDS.
# Ablauf: 1) MSYS_NO_PATHCONV=1 node Tools/add_uds_driver.mjs (Klasse + Logik) → 2) dieses Skript (Standardwerte, Speichern,
# Treiber auf L_AshTests_UDS setzen). Editor offen, kein Play. Speichert nur den Treiber und die Probekarte.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_uds_driver.py --timeout 60
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-UDSDRV: Play läuft – erst beenden")
PATH = "/Game/Ash/Systems/Weather/BP_AshSkyDriver_UDS"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_UDS"
bp = unreal.load_asset(PATH)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
cdo = unreal.get_default_object(bp.generated_class())
DEFAULTS = {
    "CloudScale": 10.0,   # Bewölkung 0–1 → UDW Cloud Coverage 0–10
    "PrecipScale": 10.0,  # Regen/Schnee 0–1 → UDW 0–10
    "FogScale": 100.0,    # FogAdd des Managers (klar 0, bewölkt 0,02, Regen 0,03, Nebel 0,10) → UDW Fog bis 10
    "FogBase": 0.5,       # leichter Dunst bei klarem Wetter
    "SeasonMonth": [4, 7, 10, 1],  # Datum je Jahreszeit (Frühling, Sommer, Herbst, Winter) für echte Sonne und Mond
    "SeasonDay": 15,               # Monatsmitte – passend zu SeasonSunrise/-Sunset im Wettermanager (Tools/setup_sun_times.py)
    "LastSeasonIndex": -1,         # erzwingt das Setzen im ersten Bild
    "LastScreenDrops": -1,         # ebenso für die Bildschirmtropfen
    "AuroraChance": 0.125,         # Anteil der Nächte ≈ 2/π·asin(Wert) – 0,125 ≈ 8 %, etwa jede zwölfte Nacht (H8: selten)
    "AuroraStrength": 1.0,         # Stärke in UDS (Aurora Intensity)
    "AuroraMaxOvercast": 0.3,      # ab dieser Bewölkung kein Polarlicht
    "MorningFogUDS": 5.0,          # voller Morgennebel = UDW Fog +5 (Nebel-Wetter ≈ 10); Zeitfenster/Würfel: MorningStart … der Elternklasse
    "MorningFogRainCut": 4.0,      # Regen nimmt Morgen- und Abendnebel weg (ab Stärke 0,25 ganz)
    "EveningFogUDS": 4.0,          # voller Abendnebel = UDW Fog +4 (etwas leichter als morgens)
    "EveningFogChance": 0.4,       # Anteil der Abende mit Nebel × MorningSeason (Herbst 1,0 → 40 %)
    "EveningFogRise": 1.0,         # steigt in der ersten Stunde nach Sonnenuntergang
    "EveningFogEnd": 3.0,          # voll bis 3 h nach Sonnenuntergang …
    "EveningFogFade": 1.5,         # … dann in 1,5 h weg
}
for k, v in DEFAULTS.items():
    cdo.set_editor_property(k, v)
print("ASH-UDSDRV Treiber gespeichert:", unreal.EditorAssetLibrary.save_asset(PATH, only_if_is_dirty=False))

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not w.get_path_name().startswith(MAP):
    print("ASH-UDSDRV Probekarte nicht offen – Treiber dort nicht gesetzt")
else:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if not any(a.get_class() == bp.generated_class() for a in eas.get_all_level_actors()):
        a = eas.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0))
        a.set_actor_label("Ash_SkyDriver_UDS")
    print("ASH-UDSDRV Karte gespeichert:", unreal.EditorLoadingAndSavingUtils.save_map(w, MAP))
