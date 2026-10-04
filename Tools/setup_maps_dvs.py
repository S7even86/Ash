# Karten auf den DVS-Himmel umstellen (02.10.2026, S7even: "Ja, DVS überall"). Mehrfach ausführbar.
# Editor offen, kein Play, keine ungespeicherten Karten-Änderungen. Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_maps_dvs.py --timeout 300
#   L_AshTests: Engine-Sonne, Himmelslicht, Atmosphäre und Wolken entfernt; BP_AshDVS gesetzt (benutzt den Höhennebel der
#     Karte); Himmels-Treiber → BP_AshSkyDriver_DVS.
#   L_AshValley: MGE-Tageszeit bleibt (Tag-/Nacht-Geräusche hängen an ihr), ihr Licht wird ausgeblendet: Sonne, Himmelslicht,
#     Atmosphäre und Wolken unsichtbar; ihre Nachbearbeitung zeigt auf ein wirkungsloses Volumen (sonst stellt sie die
#     manuelle MGE-Belichtung wieder ein); das Haupt-Volumen der Karte überlässt die Belichtung DVS. BP_AshDVS gesetzt (immer
#     geladen, benutzt ExponentialHeightFog2); Himmels-Treiber → BP_AshSkyDriver_DVS.
# Speichert nur Karten-Pakete (nicht die Hersteller-Blueprints, die durch Lesen "ungespeichert" erscheinen).
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-MAPDVS: Play läuft")
DVS = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshDVS").generated_class()
DRIVER_DVS = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshSkyDriver_DVS").generated_class()
DRIVER_BASE = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshSkyDriver").generated_class()


def actors():
    return eas.get_all_level_actors()


def of(cls_name):
    return [a for a in actors() if a.get_class().get_name() == cls_name]


def hide(a):
    a.modify()   # sonst gilt das Paket nicht als geändert und wird nicht gespeichert
    for c in a.get_components_by_class(unreal.SceneComponent):
        c.modify()
        c.set_visibility(False, True)
    print("ASH-MAPDVS ausgeblendet", a.get_actor_label())


def place_dvs(fog):
    dvs = next((a for a in actors() if unreal.MathLibrary.class_is_child_of(a.get_class(), DVS)), None)
    if dvs is None:
        dvs = eas.spawn_actor_from_class(DVS, unreal.Vector(0, 0, 0))
        dvs.set_actor_label("Ash_Sky_DVS")
        print("ASH-MAPDVS BP_AshDVS gesetzt")
    try:
        dvs.set_editor_property("is_spatially_loaded", False)
    except Exception:
        pass
    dvs.modify()
    dvs.set_editor_property("EnableCustomHeightFog", True)
    dvs.set_editor_property("CustomHeightFog", fog)
    print("ASH-MAPDVS DVS-Nebel =", fog.get_actor_label())


def replace_driver():
    old = [a for a in actors() if unreal.MathLibrary.class_is_child_of(a.get_class(), DRIVER_BASE)]
    if any(a.get_class() == DRIVER_DVS for a in old):
        print("ASH-MAPDVS Treiber ist schon DVS")
        return
    o = old[0]
    n = eas.spawn_actor_from_class(DRIVER_DVS, o.get_actor_location(), o.get_actor_rotation())
    label, folder = o.get_actor_label(), o.get_folder_path()
    eas.destroy_actor(o)
    n.set_actor_label(label)
    n.set_folder_path(folder)
    print("ASH-MAPDVS Treiber ersetzt:", label, "→ BP_AshSkyDriver_DVS")


def save(name):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    ok = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
    print(f"ASH-MAPDVS {name} gespeichert ({len(dirty)} Pakete):", ok)


def open_map(path):
    if not ues.get_editor_world().get_path_name().startswith(path):
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("ASH-MAPDVS: ungespeicherte Karten-Änderungen – erst speichern oder verwerfen")
        les.load_level(path)


# ---- Testkarte ----
open_map("/Game/Ash/Dev/Maps/L_AshTests")
for cn in ("DirectionalLight", "SkyAtmosphere", "SkyLight", "VolumetricCloud"):
    for a in of(cn):
        print("ASH-MAPDVS entfernt", a.get_actor_label())
        eas.destroy_actor(a)
place_dvs(of("ExponentialHeightFog")[0])
replace_driver()
save("L_AshTests")

# ---- Tal ----
open_map("/Game/Ash/Dev/Maps/L_AshValley_Alt")
tod = of("BP_TimeOfDay_C")[0]
for name in ("DirectionalLight_V2", "SkyLight_V2", "SkyAtmosphere2", "VolumetricCloud2"):
    a = next((x for x in actors() if x.get_actor_label() == name), None)
    if a:
        hide(a)
dummy = next((x for x in actors() if x.get_actor_label() == "MGE_TOD_Nachbearbeitung_aus"), None)
if dummy is None:
    dummy = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, -100000))
    dummy.set_actor_label("MGE_TOD_Nachbearbeitung_aus")
    dummy.set_editor_property("unbound", False)
    dummy.set_editor_property("blend_weight", 0.0)
    dummy.set_editor_property("enabled", False)
    dummy.set_folder_path("PostProcessing")
    print("ASH-MAPDVS wirkungsloses Volumen für die MGE-Tageszeit gesetzt")
fogdummy = next((x for x in actors() if x.get_actor_label() == "MGE_TOD_Nebel_aus"), None)
if fogdummy is None:   # MGE-Tageszeit schreibt sonst ihren Nebel (nachts Dichte 0,6) in den Nebel, den DVS und wir benutzen
    fogdummy = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, -100000))
    fogdummy.set_actor_label("MGE_TOD_Nebel_aus")
    fogdummy.set_folder_path("Atmospherics/V2")
    hide(fogdummy)
    print("ASH-MAPDVS unsichtbarer Nebel für die MGE-Tageszeit gesetzt")
if tod.get_editor_property("HeightFog") != fogdummy:
    tod.modify()
    tod.set_editor_property("HeightFog", fogdummy)
    print("ASH-MAPDVS MGE-Tageszeit schreibt jetzt in den unsichtbaren Nebel")
main_ppv = next(x for x in actors() if isinstance(x, unreal.PostProcessVolume) and x.get_actor_label() == "PostProcessVolume")
if tod.get_editor_property("PostProcess") != dummy:
    print("ASH-MAPDVS MGE-Tageszeit stellte bisher:", tod.get_editor_property("PostProcess").get_actor_label() if tod.get_editor_property("PostProcess") else None)
    tod.modify()
    tod.set_editor_property("PostProcess", dummy)
main_ppv.modify()
s = main_ppv.settings
s.override_auto_exposure_method = False
s.override_auto_exposure_bias = False
main_ppv.settings = s
print("ASH-MAPDVS Haupt-Volumen: Belichtung an DVS")
# Eigener, frischer Höhennebel für DVS: ExponentialHeightFog2 (MGE) bringt Einstellungen mit, die mit dem DVS-Licht einen
# milchigen Schleier geben (Bilder dvs_echt_tal3/4); er wird ausgeblendet.
fog = next((x for x in actors() if x.get_actor_label() == "Ash_Hoehennebel"), None)
if fog is None:
    old_fog = next(x for x in actors() if x.get_actor_label() == "ExponentialHeightFog2")
    fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, old_fog.get_actor_location())
    fog.set_actor_label("Ash_Hoehennebel")
    fog.set_folder_path("Atmospherics")
    try:
        fog.set_editor_property("is_spatially_loaded", False)
    except Exception:
        pass
    hide(old_fog)
    print("ASH-MAPDVS eigener Höhennebel gesetzt, ExponentialHeightFog2 ausgeblendet")
place_dvs(fog)
replace_driver()
save("L_AshValley")
les.load_level("/Game/Ash/Dev/Maps/L_AshTests")
print("ASH-MAPDVS fertig")
