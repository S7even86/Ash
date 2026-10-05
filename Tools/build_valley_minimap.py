"""Kartenbild fürs Brushify-Tal (05.10., S7evens Bild: Minikarte komplett weiß).
Das ESRPG-Kartensystem fotografiert nicht die Welt, sondern nur ein flaches Kartenbild (PaperSpriteActor) unter dem Gelände
(BP_MapRenderActor "Render Only Sprite"); BP_MapSelectionVolume.MapSprite zeigt darauf. Ash_Karte_Tal hatte keins -> weiß.
Wie in der ESRPG-Demo (SP_Map in Demo_Multiplayer, unter dem Gelände, flach):
  1. Himmel kurz auf 12:30 Uhr (Sonne hoch, kurze Schatten), Landschaft senkrecht von oben fotografieren (orthografisch,
     2.040 m, 4096 px, ohne Nebel, feste Belichtung +5,5, ohne S7evens N-Würfel), Uhrzeit zurück
     -> Textur T_Ash_Karte_Tal, Sprite SP_Ash_Karte_Tal (beides /Game/Ash/World/Regions/Valley, alte Fassungen werden ersetzt)
  2. PaperSpriteActor Ash_Kartenbild_Tal 60 m unter dem tiefsten Gelände, deckt die Karte genau ab, Bild-oben = +X (Norden),
     Bild-rechts = +Y (Osten) wie die Kartenkamera (Neigung -90, Gier 0); nicht räumlich geladen
  3. Ash_Karte_Tal.MapSprite = Ash_Kartenbild_Tal
Dazu gehört: die ESRPG-Kartenkamera ohne Nebel (Tools/fix_map_capture_fog.py), sonst deckt unser Bodennebel das Bild zu.
Speichert nur die eigenen Actors und Assets (offene Änderungen von S7even bleiben unangetastet).
Nach Änderungen an Gelände/Wasser neu ausführen. Prüfung: Tools/check_valley_minimap.py
Aufruf: ue_remote.py "G:/Game/Tools/build_valley_minimap.py" --project Ash   (L_AshValley offen, kein Play; Ergebnis im Editor-Log)"""
import unreal

TAG = "ASH-KARTE"
MAP = "/Game/Ash/World/Maps/L_AshValley"
FOLDER = "/Game/Ash/World/Regions/Valley"
TEX, SPR = "T_Ash_Karte_Tal", "SP_Ash_Karte_Tal"
RES = 4096
SIZE = 204000.0                     # cm, Landschaft 0..2040 m
CENTER = unreal.Vector(SIZE / 2, SIZE / 2, 0)
HOUR = 12.5
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")
dirty_before = {p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()}
vol = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == "Ash_Karte_Tal"), None)
dvs = next((a for a in eas.get_all_level_actors() if a.get_class().get_name() == "BP_AshDVS_C"), None)
if vol is None or dvs is None:
    raise RuntimeError(f"{TAG}: Ash_Karte_Tal oder Himmel fehlt")
old_hour = dvs.get_editor_property("CurrentTime")


def log(msg):
    unreal.log_warning(f"{TAG} {msg}")


def capture_and_build():
    # alten Sprite-Actor und alte Assets weg (Actor zuerst, sonst hält er das Sprite-Asset fest). Nur eigene Actors (Review 05.10.:
    # vorher jede SceneCapture2D der Karte); Löschung des alten Kartenbilds mitspeichern, sonst bleibt es auf der Platte
    for a in eas.get_all_level_actors():
        if a.get_actor_label() in ("Ash_Kartenbild_Tal", "Ash_Kartenkamera_Tal"):
            if a.get_actor_label() == "Ash_Kartenbild_Tal":
                st["old_pk"].append(a.get_package())
            eas.destroy_actor(a)
    for name in (SPR, TEX, TEX + "1"):
        if eal.does_asset_exist(f"{FOLDER}/{name}"):
            if not eal.delete_asset(f"{FOLDER}/{name}"):
                raise RuntimeError(f"altes Asset {name} lässt sich nicht löschen")
    rt = unreal.RenderingLibrary.create_render_target2d(world, RES, RES, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(CENTER.x, CENTER.y, 80000), unreal.Rotator(roll=0, pitch=-90, yaw=0))
    cap.set_actor_label("Ash_Kartenkamera_Tal")
    try:
        cc = cap.capture_component2d
        cc.set_editor_property("projection_type", unreal.CameraProjectionMode.ORTHOGRAPHIC)
        cc.set_editor_property("ortho_width", SIZE)
        cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
        cc.set_editor_property("texture_target", rt)
        cc.set_editor_property("capture_every_frame", False)
        cc.set_editor_property("capture_on_movement", False)
        flags = []
        for name in ("Fog", "VolumetricFog", "Atmosphere", "Cloud", "Particles"):
            s = unreal.EngineShowFlagsSetting()
            s.set_editor_property("show_flag_name", name)
            s.set_editor_property("enabled", False)
            flags.append(s)
        cc.set_editor_property("show_flag_settings", flags)
        # feste Belichtung (automatische machte das Bild fast weiß; +5,5 im Vergleich +5..+14 am besten lesbar)
        pp = cc.get_editor_property("post_process_settings")
        pp.set_editor_property("override_auto_exposure_method", True)
        pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
        pp.set_editor_property("override_auto_exposure_bias", True)
        pp.set_editor_property("auto_exposure_bias", 5.5)
        pp.set_editor_property("override_auto_exposure_apply_physical_camera_exposure", True)
        pp.set_editor_property("auto_exposure_apply_physical_camera_exposure", False)
        cc.set_editor_property("post_process_settings", pp)
        cc.set_editor_property("post_process_blend_weight", 1.0)
        for a in eas.get_all_level_actors():           # S7evens N-Würfel (300 m hoch) werfen sonst einen Riesenschatten
            if a.get_actor_label().startswith("Cube"):
                cc.hide_actor_components(a, True)
        cc.capture_scene()
        tex = unreal.RenderingLibrary.render_target_create_static_texture2d_editor_only(rt, f"{FOLDER}/{TEX}")
    finally:
        eas.destroy_actor(cap)
    if tex is None or tex.get_name() != TEX:
        raise RuntimeError(f"Textur nicht wie erwartet erzeugt: {tex.get_name() if tex else None}")
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    eal.save_loaded_asset(tex, False)
    # Sprite: InitialTexture der Fabrik ist in Python nicht sichtbar -> leeres Sprite, dann SourceTexture setzen
    spr = unreal.AssetToolsHelpers.get_asset_tools().create_asset(SPR, FOLDER, unreal.PaperSprite, unreal.PaperSpriteFactory())
    spr.set_editor_property("source_texture", tex)
    if spr.get_editor_property("source_dimension").x < RES - 1:
        raise RuntimeError(f"Sprite übernimmt die Textur nicht ({spr.get_editor_property('source_dimension')})")
    eal.save_loaded_asset(spr, False)
    # Sprite-Actor unter dem Gelände
    not_land = [a for a in eas.get_all_level_actors() if not isinstance(a, unreal.LandscapeProxy)]
    low = 0.0
    for i in range(0, 11):
        for j in range(0, 11):
            h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(i * SIZE / 10, j * SIZE / 10, 60000), unreal.Vector(i * SIZE / 10, j * SIZE / 10, -60000),
                                                       unreal.TraceTypeQuery.ECC_VISIBILITY, True, not_land, unreal.DrawDebugTrace.NONE, True)
            if h:
                low = min(low, h.to_tuple()[4].z)
    # Gier 90 / Rollen -90: Sprite-X (Bild rechts) -> +Y, Sprite-Z (Bild oben) -> +X, Sprite-Y (Vorderseite) -> +Z (wie die Demo)
    act = eas.spawn_actor_from_object(spr, unreal.Vector(CENTER.x, CENTER.y, low - 6000), unreal.Rotator(roll=-90, pitch=0, yaw=90))
    act.set_actor_label("Ash_Kartenbild_Tal")
    act.set_folder_path("Ash/System")
    act.set_editor_property("is_spatially_loaded", False)
    c, e = act.get_actor_bounds(False)
    scale = SIZE / (2 * max(e.x, e.y))
    act.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    c, e = act.get_actor_bounds(False)
    log(f"Bild {RES} px um {HOUR} Uhr, Sprite-Actor Mitte {c.x / 100:.0f}/{c.y / 100:.0f} m, Größe {e.x * 2 / 100:.0f} x {e.y * 2 / 100:.0f} m, "
        f"{(low - 6000) / 100:.0f} m hoch (tiefstes Gelände {low / 100:.0f} m)")
    vol.modify()
    vol.set_editor_property("MapSprite", act)
    log(f"Ash_Karte_Tal.MapSprite = {vol.get_editor_property('MapSprite').get_actor_label()}")
    return act


st = {"t": 0.0, "h": None, "old_pk": []}


def tick(dt):
    st["t"] += dt
    if st["t"] < 2.0:                                    # Himmel braucht ein paar Takte, bis die Sonne steht
        return
    unreal.unregister_slate_post_tick_callback(st["h"])
    act = None
    try:
        act = capture_and_build()
    except Exception as ex:
        log(f"FEHLER {ex!r}")
    finally:
        dvs.set_editor_property("CurrentTime", old_hour)
    pk = [vol.get_package()] + ([act.get_package()] if act else []) + st["old_pk"]
    if dvs.get_package().get_name() not in dirty_before:
        pk.append(dvs.get_package())                  # nur die zurückgestellte Uhrzeit, sonst unverändert
    log(f"gespeichert {unreal.EditorLoadingAndSavingUtils.save_packages(pk, True)} ({len(pk)} Pakete; andere offene Änderungen: "
        f"{len(dirty_before)}, nicht angefasst) {'FERTIG' if act else 'FAILED'}")


dvs.set_editor_property("CurrentTime", HOUR)
st["h"] = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet (Uhrzeit {old_hour} -> {HOUR}), Ergebnis im Editor-Log")
