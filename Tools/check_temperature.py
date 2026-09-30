# Prüfung Paket 6 (Temperatur-Formel), läuft im Editor über Tools/ue_remote.py – ohne Play.
# Ergebnis: "ASH-TEMPCHECK PASSED" oder "ASH-TEMPCHECK FAILED: ...".
# Geprüft wird BFL_AshTemperature.CalcBodyTemperature(BaseTemp, WeatherMod, HeatFromSources, Insulation, bSheltered):
#   clamp(50 + (Base + Wetter − 15) × 1,5 + Wärmequellen + Isolation × 0,5 + (überdacht ? 10 : 0), 0, 100)
# 50 = neutral (15 °C, kein Wetter, keine Kleidung); unter 30 "kalt", unter 15 "frierend" (AC_AshTemperature).
import unreal

BFL = "/Game/Ash/Systems/Survival/BFL_AshTemperature"
CASES = [  # (Base, Wetter, Wärme, Isolation, überdacht) -> erwartet
    ((15.0, 0.0, 0.0, 0.0, False), 50.0),     # neutral
    ((-10.0, 0.0, 0.0, 0.0, False), 12.5),    # Frost ohne alles: frierend
    ((-10.0, 0.0, 25.0, 20.0, True), 57.5),   # Frost, am Lagerfeuer, Wollkleidung, unter Dach
    ((4.0, -14.0, 0.0, 0.0, False), 12.5),    # Herbstnacht im Regen (4 °C, Regen −6, Nacht −8)
    ((12.0, 0.0, 0.0, 10.0, False), 50.5),    # Herbsttag, Leinenhemd + -hose
    ((-60.0, 0.0, 0.0, 0.0, False), 0.0),     # untere Grenze
    ((40.0, 0.0, 50.0, 40.0, True), 100.0),   # obere Grenze
]
errs = []
asset = unreal.load_asset(BFL) if unreal.EditorAssetLibrary.does_asset_exist(BFL) else None
if not asset:
    errs.append(f"{BFL} fehlt")
else:
    cdo = unreal.get_default_object(asset.generated_class())
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for args, want in CASES:
        try:
            # Funktionen einer Blueprint-Bibliothek haben einen versteckten Eingang für den Welt-Kontext; seine Stelle
            # wechselt (erster oder letzter Eingang) -> mit Namen aufrufen
            names = ("base_temp", "weather_mod", "heat_from_sources", "insulation", "sheltered")
            got = cdo.call_method("CalcBodyTemperature", kwargs=dict(zip(names, args), world_context=world))
        except Exception as e:
            errs.append(f"CalcBodyTemperature{args}: {e}")
            break
        print(f"ASH-TEMPCHECK CalcBodyTemperature{args} = {got} (erwartet {want})")
        if not isinstance(got, float) or abs(got - want) > 0.001:
            errs.append(f"CalcBodyTemperature{args} = {got}, erwartet {want}")
print("ASH-TEMPCHECK " + ("PASSED" if not errs else "FAILED: " + " | ".join(errs)))
