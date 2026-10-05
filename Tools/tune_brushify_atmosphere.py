"""Atmosphäre des Brushify-Tals an die Demo angleichen (05.10., S7even: "Die Atmosphäre der Demo sieht echt gut aus. Wirkt düsterer").
Werte aus der Demo (gelesen 05.10. im Lager): Nebeldichte 0,0242, Abfall 0,115, Grundfarbe (0,25 0,27 0,29), warmes Gegenlicht
(0,40 0,33 0,24) Exponent 4, Volumen-Nebel-Albedo (118 130 141), Streuung 0,5; Farbe/Kontrast der Demo bleiben über ihre
Nachbearbeitung (Kontrast 1,1) erhalten.
Setzt auf L_AshValley (Editor offen, kein Play):
  Ash_SkyDriver.DVSFogScale = <Nebel-Faktor>  (Dichte = Luftfeuchte * 0,0006 * Faktor; 1,0 ergab 0,0375, Demo 0,024 -> ~0,64)
  Ash_Hoehennebel: Farben/Exponent/Albedo/Streuung wie Demo
  Ash_Sky_DVS Nachbearbeitung: Belichtungs-Ausgleich <Belichtung> (vorher -1,5; kleiner = dunkler)
Vorgabe seit 05.10. abends (Variante C, S7even): Nebel-Faktor 1,0 (DVS schreibt die Dichte selbst), Belichtung -2,2.
Aufruf: ue_remote.py "G:/Game/Tools/tune_brushify_atmosphere.py [Nebel-Faktor 1.0] [Belichtung -2.2]" --project Ash"""
import sys
import unreal

TAG = "ASH-ATMO"
SETUP_RUN = sys.argv[0] == "setup"   # aus setup_brushify_valley: dort ist alles Ungespeicherte vom Aufbau selbst
FOG_SCALE = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
BIAS = float(sys.argv[2]) if len(sys.argv) > 2 else -2.2
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshValley."):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")
dirty_before = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
drv, fog, sky = acts.get("Ash_SkyDriver"), acts.get("Ash_Hoehennebel"), acts.get("Ash_Sky_DVS")
if not (drv and fog and sky):
    raise RuntimeError(f"{TAG}: Himmel-Actors fehlen")
drv.modify()
drv.set_editor_property("DVSFogScale", FOG_SCALE)
c = fog.component
fog.modify()
c.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.248, 0.269, 0.286, 1))
c.set_editor_property("directional_inscattering_luminance", unreal.LinearColor(0.40, 0.333, 0.240, 1))
c.set_editor_property("directional_inscattering_exponent", 4.0)
c.set_editor_property("volumetric_fog_albedo", unreal.Color(r=118, g=130, b=141, a=255))
c.set_editor_property("volumetric_fog_scattering_distribution", 0.5)
for pp in sky.get_components_by_class(unreal.PostProcessComponent):
    s = pp.settings
    if s.override_auto_exposure_bias:
        s.auto_exposure_bias = BIAS
        pp.settings = s
sky.modify()
print(f"{TAG} Nebel-Faktor {FOG_SCALE}, Belichtung {BIAS}, Nebelfarben wie Demo; "
      + (f"NICHT gespeichert (vorher offene Änderungen {dirty_before[:5]})" if dirty_before and not SETUP_RUN else
         f"gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}"))
