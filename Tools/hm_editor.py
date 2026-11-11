# Aufgabe 8 (a, b, d): Editor-Figur und Editor-Kameras. Abschnitte: anlegen | namen | karte
# Aufruf: hm_ue.sh "G:/Game/Tools/hm_editor.py <abschnitt>"
import sys
import unreal

TAG = "HM-EDITOR"
AB = sys.argv[1] if len(sys.argv) > 1 else ""
MAP = "/Game/Ash/World/Maps/L_AshLobby"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
FIGUR_PFAD = "/Game/Ash/Characters/Player/Figur"
FIGUR_NAME = "BP_AshEditorFigur"

if AB == "anlegen":   # Kind von BP_LobbyPod: hat alle Bauteile und Funktionen des Lager-Platzes (ApplyCustomization, LoadPlayerData), wird nur zur Laufzeit erzeugt
    if unreal.EditorAssetLibrary.does_asset_exist(f"{FIGUR_PFAD}/{FIGUR_NAME}"):
        print(TAG, "gibt es schon")
    else:
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset("/Game/Ash/Core/BP_LobbyPod").generated_class())
        a = unreal.AssetToolsHelpers.get_asset_tools().create_asset(FIGUR_NAME, FIGUR_PFAD, unreal.Blueprint, f)
        unreal.BlueprintEditorLibrary.compile_blueprint(a)
        print(TAG, "angelegt", a, str(a.get_editor_property("status")))
        unreal.EditorAssetLibrary.save_loaded_asset(a, only_if_is_dirty=False)

if AB == "namen":
    cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
    print(TAG, "Karte", cur, "dirty", [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        l = a.get_actor_label()
        if "Editor" in l or l in ("CameraActor", "PostProcessVolume2") or "LobbyPod" in l:
            p = a.get_actor_location()
            print(TAG, "Akteur", a.get_name(), "|", l, "|", a.get_class().get_name(), f"({p.x:.0f},{p.y:.0f},{p.z:.0f})", f"yaw {a.get_actor_rotation().yaw:.0f}")

if AB == "karte":   # Editor-Kameras scharf (wie die Lager-Kamera: Blende 22, Fokus = Abstand, Unschaerferadius 0, Farbsaum 0), Karte speichern
    cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
    if cur != MAP:
        raise RuntimeError(f"{TAG}: geladene Karte ist {cur}")
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        l = a.get_actor_label()
        if l in ("Kamera_Editor_Ganz", "Kamera_Editor_Gesicht"):
            cc = a.get_component_by_class(unreal.CameraComponent)
            a.modify()
            cc.modify()
            ps = cc.get_editor_property("post_process_settings")
            fok = 420.0 if l.endswith("Ganz") else 150.0
            for k, v in (("depth_of_field_fstop", 22.0), ("depth_of_field_focal_distance", fok), ("depth_of_field_depth_blur_radius", 0.0), ("scene_fringe_intensity", 0.0)):
                ps.set_editor_property("override_" + k, True)
                ps.set_editor_property(k, v)
            cc.set_editor_property("post_process_settings", ps)
            print(TAG, "scharf", l, a.get_name(), "Fokus", fok)
    print(TAG, "gespeichert", unreal.EditorLoadingAndSavingUtils.save_current_level())
    print(TAG, "danach dirty Karten", [str(p) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
