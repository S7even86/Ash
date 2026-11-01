# Charakter-Erstellung (Plan docs/superpowers/plans/2026-10-25-charakter-erstellung-teil1.md): Assets anlegen, die kein DSL brauchen.
# Teile (Argument):
#   sg        – Spielstand-Klasse SG_AshFigur (SaveGame) unter /Game/Ash/Characters/Player/Figur (Aufgabe 1)
#   speichern – alle Figur-Blueprints und die Spielfigur speichern (nach add_figur.mjs)
#   speichern_menu – AC_AshFigur und WBP_AshCharacterPick speichern (nach add_figur_menu.mjs)
#   buehne    – Vorschau-Bühne in L_AshMainMenu: ESRPG-Vorschau-Platz, Kamera CamFigur, Lichter (Aufgabe 5)
#   replikation – AC_AshFigur: „Component Replicates“ an (Koop, 26.10.)
#   kulisse   – Waldlichtung hinter der Figur (Boden, Eichen, Feuer, Nebel; 26.10.); kulisse_weg entfernt alle „Kulisse_…“-Actors
#   namensfeld – Schrift und Hintergrund des Eingabefelds NameFeld im Fenster (nach add_figur_menu.mjs widgets)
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
elif TEIL == "replikation":
    # Bauteil muss replizieren (Class Defaults „Component Replicates“), sonst gehen weder Wahl/FigurName zum Gast noch das Server-Ereignis
    # ServerSetzeFigur zum Server (Koop-Prüfung 26.10.: Gast-Wahl blieb örtlich, Host-Wahl kam beim Gast nie an).
    bp = unreal.load_asset(f"{FOLDER}/AC_AshFigur")
    cdo = unreal.get_default_object(bp.generated_class())
    if not cdo.get_editor_property("replicates"):
        cdo.set_editor_property("replicates", True)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        print(f"{TAG} AC_AshFigur repliziert jetzt, gespeichert:", eal.save_loaded_asset(bp, only_if_is_dirty=False))
    else:
        print(f"{TAG} AC_AshFigur repliziert schon")
elif TEIL == "speichern":
    for p in (f"{FOLDER}/AC_AshFigur", f"{FOLDER}/SG_AshFigur", PLAYER, PSTATE):
        if eal.does_asset_exist(p):
            a = unreal.load_asset(p)
            unreal.BlueprintEditorLibrary.compile_blueprint(a)
            print(f"{TAG} gespeichert {p}:", eal.save_loaded_asset(a, only_if_is_dirty=False))
elif TEIL == "namensfeld":
    # Eingabefeld NameFeld: Schrift wie die Werte (Source Sans Bold 19, FVal bekommt sie erst zur Laufzeit), dunkler Hintergrund, Goldton; die DSL kann am Textfeld keine Schrift setzen (26.10.)
    WBP = "/Game/Ash/UI/Menus/WBP_AshCharacterPick"
    wbp = unreal.load_asset(WBP)
    # Designer-Elemente sind Unterobjekte des WidgetTree (widget_tree ist in Python nicht sichtbar)
    feld = unreal.load_object(None, f"{WBP}.WBP_AshCharacterPick:WidgetTree.NameFeld")
    val = unreal.load_object(None, f"{WBP}.WBP_AshCharacterPick:WidgetTree.FVal0")
    st = feld.get_editor_property("widget_style")
    ts = st.get_editor_property("text_style")
    f = ts.get_editor_property("font")
    f.font_object = unreal.load_asset("/Game/Ash/UI/Style/F_AshSourceSans")
    f.typeface_font_name = "Bold"
    f.size = 19.0
    ts.set_editor_property("font", f)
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
    # Platzhalter-Mesh (ESRPGs SK_Jess) im Spiel verstecken: es blitzte beim Schließen des Fensters kurz auf (S7even 26.10.);
    # auch im Editor-Fenster unsichtbar (S7even 27.10. „im editor steht noch jess“)
    for c in platz.get_components_by_class(unreal.SkeletalMeshComponent):
        c.set_editor_property("hidden_in_game", True)
        c.set_editor_property("visible", False)
    cam = spawn("CamFigur", unreal.CameraActor, (-420, 0, 100), (-2, 0))
    cc = cam.get_editor_property("camera_component")
    cc.set_editor_property("field_of_view", 50.0)
    cc.set_editor_property("constrain_aspect_ratio", False)
    # Lichter von vorn (26.10., S7even „wirkt alles zu dunkel“: mit Gierwinkel 150/220 standen beide hinter der Figur, Gesicht im Schatten).
    # Die Figur schaut nach -X; Hauptlicht von vorn links, Ausgleich von vorn rechts, Himmel heller. Drehung wird auch bei Vorhandenen gesetzt.
    key = spawn("LichtFigurHaupt", unreal.DirectionalLight, (0, 0, 300), (-30, -40))
    key.set_actor_rotation(unreal.Rotator(roll=0, pitch=-30, yaw=-40), False)
    # 27.10. Handtest 29 (S7even „leuchtet noch immer sehr viel, gerne natürliches Licht“): kein Studio-Licht mehr – Hauptlicht halb so
    # stark und kühl wie Abendhimmel, Ausgleich fast aus, Wärme kommt vom Lagerfeuer (kulisse)
    key.get_editor_property("light_component").set_editor_property("intensity", 2.5)
    key.get_editor_property("light_component").set_editor_property("light_color", unreal.Color(255, 228, 205, 255))
    fill = spawn("LichtFigurAusgleich", unreal.DirectionalLight, (0, 0, 300), (-20, 45))
    fill.set_actor_rotation(unreal.Rotator(roll=0, pitch=-20, yaw=45), False)
    fill.get_editor_property("light_component").set_editor_property("intensity", 0.4)
    fill.get_editor_property("light_component").set_editor_property("light_color", unreal.Color(170, 195, 255, 255))
    fill.get_editor_property("light_component").set_editor_property("cast_shadows", False)
    sky = spawn("LichtFigurHimmel", unreal.SkyLight, (0, 0, 300), (0, 0))
    sky.get_editor_property("light_component").set_editor_property("intensity", 1.0)
    # Feste Belichtung (26.10., S7even: „zuerst hell, dann scharf“): die Augenanpassung startet beim Kamerawechsel vom schwarzen Menü weit
    # aufgeblendet. Gemessen (ShowFlag.VisualizeHDR) pendelt die Bühne bei EV100 0,5 ein; Min = Max = 0,5 schaltet die Anpassung ab.
    ppv = spawn("BelichtungFigur", unreal.PostProcessVolume, (0, 0, 0), (0, 0))
    ppv.set_editor_property("unbound", True)
    pps = ppv.get_editor_property("settings")
    # 27.10. S7even „der char ist noch etwas überlichtet“: 0,9 statt 0,5 (≈ drei Viertel so hell)
    for k, v in (("auto_exposure_min_brightness", 0.9), ("auto_exposure_max_brightness", 0.9)):
        pps.set_editor_property(f"override_{k}", True)
        pps.set_editor_property(k, v)
    ppv.set_editor_property("settings", pps)
    print(f"{TAG} Karte gespeichert:", les.save_current_level())
    if vorher != KARTE:
        les.load_level(vorher)
        print(f"{TAG} Karte zurück: {vorher}")
elif TEIL in ("kulisse", "kulisse_weg"):
    # Kulisse hinter der Vorschau-Figur (26.10., S7even: „nicht nur schwarz, zauber etwas“): Waldlichtung in der Dämmerung –
    # Waldweg-Kacheln als Boden, Laub und Farne, Eichen als Silhouetten, moosiger Stamm und Felsen, Lagerfeuer vorn rechts mit warmem
    # Licht, kühles Kantenlicht von hinten, Höhennebel (gibt dem schwarzen Hintergrund einen blaugrauen Verlauf). Alle Actors heißen
    # „Kulisse_…“; „kulisse_weg“ entfernt sie wieder. Figur am Ursprung, Boden bei z = -97, Kamera bei (-420, -110, 10) schaut nach +X.
    import random
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ED = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    KARTE = "/Game/Ash/World/Maps/L_AshMainMenu"
    vorher = ED.get_editor_world().get_path_name().split(".")[0]
    les.load_level(KARTE)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    vorhanden = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    if TEIL == "kulisse_weg":
        n = 0
        for label, a in vorhanden.items():
            if label.startswith("Kulisse_"):
                eas.destroy_actor(a); n += 1
        print(f"{TAG} Kulisse entfernt: {n} Actors; Karte gespeichert:", les.save_current_level())
    else:
        MAE = "/Game/Vendor/MAEOakForest/Meshes/Environments"
        M = {"weg": f"{MAE}/Road/SM_Road_Mesh_01", "eicheA": f"{MAE}/Trees/SM_Oak_Tree_a", "eicheB": f"{MAE}/Trees/SM_Oak_Tree_b",
             "stamm": f"{MAE}/Logs/SM_Mossy_Log_a", "fels": f"{MAE}/Rocks/SM_Mossy_Rock_a", "farn": f"{MAE}/GroundPlants/Male_Fern/SM_Male_Fern_a",
             "laub": f"{MAE}/Covers/SM_Dried_Oak_Leaves_a", "busch": f"{MAE}/GroundPlants/DownyOak/SM_Downy_Oak_a",
             "feuer": "/Game/EasySurvivalRPG/Meshes/Structures/Placeable/SM_Campfire_001"}
        BODEN = -97.0
        rnd = random.Random(7)   # feste Saat: gleiche Kulisse bei jedem Lauf

        def mesh(label, key, loc, yaw=0.0, scale=1.0, pitch=0.0):
            if label in vorhanden:
                return vorhanden[label]
            a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))
            a.set_actor_label(label)
            c = a.get_editor_property("static_mesh_component")
            c.set_editor_property("static_mesh", unreal.load_asset(M[key]))
            a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
            a.set_mobility(unreal.ComponentMobility.STATIC)
            return a

        def actor(label, cls, loc, rot=(0, 0)):
            if label in vorhanden:
                return vorhanden[label]
            a = eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=rot[0], yaw=rot[1]))
            a.set_actor_label(label)
            return a

        # Boden: 5 x 5 Waldweg-Kacheln (je 6 m), Oberkante auf -97
        for ix in range(-2, 3):
            for iy in range(-2, 3):
                mesh(f"Kulisse_Boden_{ix+2}{iy+2}", "weg", (ix * 600, iy * 600, BODEN - 10), yaw=rnd.choice((0, 90, 180, 270)))
        # Laub und Farne rund um die Figur (vorn frei: x > -150 oder weit seitlich)
        for i in range(14):
            r, w = rnd.uniform(180, 520), rnd.uniform(0, 360)
            x, y = r * unreal.MathLibrary.cos(unreal.MathLibrary.degrees_to_radians(w)), r * unreal.MathLibrary.sin(unreal.MathLibrary.degrees_to_radians(w))
            if x < -120 and abs(y) < 200:
                x = 150 + abs(x)
            mesh(f"Kulisse_Laub_{i}", "laub", (x, y, BODEN + 1), yaw=rnd.uniform(0, 360), scale=rnd.uniform(0.9, 1.4))
        for i, (x, y) in enumerate(((320, -380), (420, 120), (260, 460), (-60, -520), (560, -160), (180, 640), (-260, 560), (700, 420))):
            mesh(f"Kulisse_Farn_{i}", "farn", (x, y, BODEN), yaw=rnd.uniform(0, 360), scale=rnd.uniform(0.8, 1.2))
        for i, (x, y) in enumerate(((520, -620), (-420, 760), (820, 760))):
            mesh(f"Kulisse_Busch_{i}", "busch", (x, y, BODEN), yaw=rnd.uniform(0, 360), scale=rnd.uniform(1.0, 1.4))
        # Stamm und Felsen hinter der Figur
        mesh("Kulisse_Stamm", "stamm", (300, -230, BODEN), yaw=35, scale=1.3)
        mesh("Kulisse_Fels_0", "fels", (340, 330, BODEN), yaw=120, scale=1.6)
        mesh("Kulisse_Fels_1", "fels", (-40, 380, BODEN), yaw=10, scale=1.1)
        mesh("Kulisse_Fels_2", "fels", (520, -40, BODEN), yaw=200, scale=2.2)
        # Eichen als Waldrand (Höhe ~ 22–28 m), Kronen über dem Bild, Stämme hinter der Figur
        for i, (k, x, y, yaw, s) in enumerate((("eicheA", 950, 520, 20, 1.0), ("eicheB", 1150, -720, 140, 1.1), ("eicheA", 620, -1350, 260, 0.9),
                                               ("eicheB", 780, 1400, 60, 1.0), ("eicheA", 1900, 150, 300, 1.3), ("eicheB", 1700, -1500, 10, 1.2),
                                               ("eicheA", 1500, 1300, 190, 1.2), ("eicheB", -300, -1600, 80, 1.0), ("eicheA", -500, 1500, 240, 1.0))):
            mesh(f"Kulisse_Eiche_{i}", k, (x, y, BODEN), yaw=yaw, scale=s)
        # Lagerfeuer vorn rechts am Bildrand, warmes Licht auf die Figur, Flammen (Megascans-Niagara)
        mesh("Kulisse_Feuer", "feuer", (-140, 100, BODEN), yaw=0)
        fl = actor("Kulisse_FeuerLicht", unreal.PointLight, (-140, 100, BODEN + 55))
        lc = fl.get_editor_property("light_component")
        lc.set_editor_property("intensity", 22.0)   # 27.10.: Feuer trägt jetzt die Wärme (Hauptlicht schwächer)
        #   # Bühne ist auf EV100 0,5 und 5 lx Hauptlicht geeicht: 600 cd überstrahlten die Figur
        lc.set_editor_property("light_color", unreal.Color(255, 150, 70, 255))
        lc.set_editor_property("attenuation_radius", 900.0)
        lc.set_editor_property("source_radius", 25.0)
        lc.set_editor_property("cast_shadows", True)
        fx = actor("Kulisse_Flammen", unreal.NiagaraActor, (-140, 100, BODEN + 12))
        fx.get_editor_property("niagara_component").set_editor_property("asset", unreal.load_asset("/Game/Vendor/MedievalGameEnvironment/Effects/Flames/NS_Fire"))
        # Kühles Kantenlicht von hinten links (trennt die Figur vom dunklen Wald)
        rim = actor("Kulisse_Kantenlicht", unreal.SpotLight, (320, -260, 160), (-25, 140))
        rc = rim.get_editor_property("light_component")
        rc.set_editor_property("intensity", 50.0)
        rc.set_editor_property("light_color", unreal.Color(150, 190, 255, 255))
        rc.set_editor_property("attenuation_radius", 900.0)
        rc.set_editor_property("outer_cone_angle", 32.0)
        rc.set_editor_property("inner_cone_angle", 12.0)
        rc.set_editor_property("cast_shadows", False)
        # Höhennebel: blaugrauer Verlauf statt Schwarz, leicht volumetrisch
        fog = actor("Kulisse_Nebel", unreal.ExponentialHeightFog, (0, 0, BODEN))
        fc = fog.get_editor_property("component")
        # erster Wurf (Dichte 0,035, Leuchten 0,045) war weiß überstrahlt – jetzt dünn, dunkelblau, erst ab 3 m
        fc.set_editor_property("fog_density", 0.006)
        fc.set_editor_property("fog_height_falloff", 0.3)
        fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.012, 0.018, 0.03, 1.0))
        fc.set_editor_property("start_distance", 300.0)
        fc.set_editor_property("enable_volumetric_fog", True)
        fc.set_editor_property("volumetric_fog_scattering_distribution", 0.5)
        fc.set_editor_property("volumetric_fog_extinction_scale", 0.5)
        # Volumen-Nebel: nur das Hauptlicht darf die „eine“ Richtungslichtquelle sein (sonst Warnung „Multiple directional lights…“)
        for label, prio in (("LichtFigurHaupt", 1), ("LichtFigurAusgleich", 0)):
            if label in vorhanden:
                vorhanden[label].get_editor_property("light_component").set_editor_property("forward_shading_priority", prio)
        print(f"{TAG} Kulisse gesetzt; Karte gespeichert:", les.save_current_level())
    if vorher != KARTE:
        les.load_level(vorher)
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {TEIL}")
