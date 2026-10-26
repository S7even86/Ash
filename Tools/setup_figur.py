# Charakter-Erstellung (Plan docs/superpowers/plans/2026-10-25-charakter-erstellung-teil1.md): Assets anlegen, die kein DSL brauchen.
# Teile (Argument):
#   sg        – Spielstand-Klasse SG_AshFigur (SaveGame) unter /Game/Ash/Characters/Player/Figur (Aufgabe 1)
#   speichern – alle Figur-Blueprints und die Spielfigur speichern (nach add_figur.mjs)
#   speichern_menu – AC_AshFigur und WBP_AshCharacterPick speichern (nach add_figur_menu.mjs)
#   buehne    – Vorschau-Bühne in L_AshMainMenu: ESRPG-Vorschau-Platz, Kamera CamFigur, Lichter (Aufgabe 5)
# Mehrfach ausführbar (Vorhandenes bleibt). Aufruf: ue_remote.py "G:/Game/Tools/setup_figur.py sg" --timeout 120   (Editor offen, kein Play)
import sys

import unreal

TAG = "ASH-FIGURSETUP"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
FOLDER = "/Game/Ash/Characters/Player/Figur"
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
PSTATE = "/Game/Ash/Core/BP_AshPlayerState"
TEIL = sys.argv[1] if len(sys.argv) > 1 else "sg"


def blueprint(path, parent):
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    folder, name = path.rsplit("/", 1)
    fac = unreal.BlueprintFactory()
    fac.set_editor_property("parent_class", parent)
    bp = tools.create_asset(name, folder, unreal.Blueprint, fac)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(f"{TAG} angelegt {path}")
    return bp


if TEIL == "sg":
    blueprint(f"{FOLDER}/SG_AshFigur", unreal.SaveGame)
    print(f"{TAG} sg fertig")
elif TEIL == "speichern":
    for p in (f"{FOLDER}/AC_AshFigur", f"{FOLDER}/SG_AshFigur", PLAYER, PSTATE):
        if eal.does_asset_exist(p):
            a = unreal.load_asset(p)
            unreal.BlueprintEditorLibrary.compile_blueprint(a)
            print(f"{TAG} gespeichert {p}:", eal.save_loaded_asset(a, only_if_is_dirty=False))
elif TEIL == "namensfeld":
    # Eingabefeld NameFeld: Schrift wie die Werte (FVal0), dunkler Hintergrund, Goldton; die DSL kann am Textfeld keine Schrift setzen (26.10.)
    WBP = "/Game/Ash/UI/Menus/WBP_AshCharacterPick"
    wbp = unreal.load_asset(WBP)
    # Designer-Elemente sind Unterobjekte des WidgetTree (widget_tree ist in Python nicht sichtbar)
    feld = unreal.load_object(None, f"{WBP}.WBP_AshCharacterPick:WidgetTree.NameFeld")
    val = unreal.load_object(None, f"{WBP}.WBP_AshCharacterPick:WidgetTree.FVal0")
    st = feld.get_editor_property("widget_style")
    ts = st.get_editor_property("text_style")
    ts.set_editor_property("font", val.get_editor_property("font"))
    ts.set_editor_property("color_and_opacity", val.get_editor_property("color_and_opacity"))
    st.set_editor_property("text_style", ts)
    for k in ("background_image_normal", "background_image_hovered", "background_image_focused", "background_image_read_only"):
        br = st.get_editor_property(k)
        br.set_editor_property("tint_color", unreal.SlateColor(unreal.LinearColor(0.0, 0.0, 0.0, 0.35)))
        st.set_editor_property(k, br)
    st.set_editor_property("foreground_color", val.get_editor_property("color_and_opacity"))
    st.set_editor_property("focused_foreground_color", val.get_editor_property("color_and_opacity"))
    feld.set_editor_property("widget_style", st)
    unreal.BlueprintEditorLibrary.compile_blueprint(wbp)
    print(f"{TAG} namensfeld gestylt, gespeichert:", eal.save_loaded_asset(wbp, only_if_is_dirty=False))
elif TEIL == "speichern_menu":
    for p in (f"{FOLDER}/AC_AshFigur", "/Game/Ash/UI/Menus/WBP_AshCharacterPick", "/Game/Ash/UI/Menus/WBP_AshPauseMenu"):
        a = unreal.load_asset(p)
        unreal.BlueprintEditorLibrary.compile_blueprint(a)
        print(f"{TAG} gespeichert {p}:", eal.save_loaded_asset(a, only_if_is_dirty=False))
elif TEIL == "buehne":
    # Vorschau-Bühne in L_AshMainMenu (die Karte ist leer, das Siegelbild deckt alles): ESRPGs Vorschau-Platz BP_PreviewCharacterMesh
    # (CreateDefaultPreviewCharacter setzt die Spielfigur dorthin), Kamera CamFigur (Ganzfigur), zwei Richtungslichter. Die Figur steht
    # am Ursprung (Mesh -97, Kopf z ≈ 72) und schaut nach -X zur Kamera. Ganzfigur: Kamera (-420, -110, 10) FOV 50; Gesicht: (-150, -16, 84) FOV 30 (Fenster schaltet).
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ED = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    KARTE = "/Game/Ash/World/Maps/L_AshMainMenu"
    vorher = ED.get_editor_world().get_path_name().split(".")[0]
    les.load_level(KARTE)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    vorhanden = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

    def spawn(label, cls_or_asset, loc, rot):
        if label in vorhanden:
            return vorhanden[label]
        if isinstance(cls_or_asset, str):
            a = eas.spawn_actor_from_object(unreal.load_asset(cls_or_asset), unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=rot[0], yaw=rot[1]))
        else:
            a = eas.spawn_actor_from_class(cls_or_asset, unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=rot[0], yaw=rot[1]))
        a.set_actor_label(label)
        print(f"{TAG} gesetzt {label} ({a.get_class().get_name()})")
        return a

    platz = spawn("FigurPlatz", "/Game/EasySurvivalRPG/Blueprints/Misc/Other/BP_PreviewCharacterMesh", (0, 0, 0), (0, 180))
    # Platzhalter-Mesh (ESRPGs SK_Jess) im Spiel verstecken: es blitzte beim Schließen des Fensters kurz auf (S7even 26.10.)
    for c in platz.get_components_by_class(unreal.SkeletalMeshComponent):
        c.set_editor_property("hidden_in_game", True)
    cam = spawn("CamFigur", unreal.CameraActor, (-420, 0, 100), (-2, 0))
    cc = cam.get_editor_property("camera_component")
    cc.set_editor_property("field_of_view", 50.0)
    cc.set_editor_property("constrain_aspect_ratio", False)
    # Lichter von vorn (26.10., S7even „wirkt alles zu dunkel“: mit Gierwinkel 150/220 standen beide hinter der Figur, Gesicht im Schatten).
    # Die Figur schaut nach -X; Hauptlicht von vorn links, Ausgleich von vorn rechts, Himmel heller. Drehung wird auch bei Vorhandenen gesetzt.
    key = spawn("LichtFigurHaupt", unreal.DirectionalLight, (0, 0, 300), (-30, -40))
    key.set_actor_rotation(unreal.Rotator(roll=0, pitch=-30, yaw=-40), False)
    key.get_editor_property("light_component").set_editor_property("intensity", 5.0)
    fill = spawn("LichtFigurAusgleich", unreal.DirectionalLight, (0, 0, 300), (-20, 45))
    fill.set_actor_rotation(unreal.Rotator(roll=0, pitch=-20, yaw=45), False)
    fill.get_editor_property("light_component").set_editor_property("intensity", 2.0)
    fill.get_editor_property("light_component").set_editor_property("cast_shadows", False)
    sky = spawn("LichtFigurHimmel", unreal.SkyLight, (0, 0, 300), (0, 0))
    sky.get_editor_property("light_component").set_editor_property("intensity", 1.2)
    # Feste Belichtung (26.10., S7even: „zuerst hell, dann scharf“): die Augenanpassung startet beim Kamerawechsel vom schwarzen Menü weit
    # aufgeblendet. Gemessen (ShowFlag.VisualizeHDR) pendelt die Bühne bei EV100 0,5 ein; Min = Max = 0,5 schaltet die Anpassung ab.
    ppv = spawn("BelichtungFigur", unreal.PostProcessVolume, (0, 0, 0), (0, 0))
    ppv.set_editor_property("unbound", True)
    pps = ppv.get_editor_property("settings")
    for k, v in (("auto_exposure_min_brightness", 0.5), ("auto_exposure_max_brightness", 0.5)):
        pps.set_editor_property(f"override_{k}", True)
        pps.set_editor_property(k, v)
    ppv.set_editor_property("settings", pps)
    print(f"{TAG} Karte gespeichert:", les.save_current_level())
    if vorher != KARTE:
        les.load_level(vorher)
        print(f"{TAG} Karte zurück: {vorher}")
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {TEIL}")
