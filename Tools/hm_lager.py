# Aufgabe 9a: Lager-Szene (L_AshLobby). Abschnitte: lesen | ... (Aufruf: python -I Tools/ue_remote.py "G:/Game/Tools/hm_lager.py <abschnitt>" --project Ash)
import sys
import unreal

ABSCHNITT = sys.argv[1] if len(sys.argv) > 1 else "lesen"
TAG = "HM-LAGER"
MAP = "/Game/Ash/World/Maps/L_AshLobby"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")


def karte_laden():
    ws = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if ws.get_path_name().split(".")[0] == MAP:
        return
    dirty = [str(p) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"{TAG}: aktuelle Karte hat ungespeicherte Änderungen {dirty}, nicht laden")
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)


if ABSCHNITT == "lesen":
    karte_laden()
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        t = a.get_actor_transform()
        p, r = t.translation, t.rotation.rotator()
        print(TAG, a.get_class().get_name(), "|", a.get_actor_label(), "|", f"({p.x:.0f},{p.y:.0f},{p.z:.0f}) yaw {r.yaw:.0f}")


if ABSCHNITT == "kamera_suche":   # welche Blueprints setzen das Ansichtsziel (Kameras der Lager-Karte)?
    from editor_toolset.toolsets.blueprint import BlueprintTools as BT
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_path("/Game/Ash", recursive=True):
        n = str(a.asset_name)
        if str(a.asset_class_path.asset_name) not in ("Blueprint", "WidgetBlueprint") or not any(k in n for k in ("Lobby", "Lager", "LobbyMenu")):
            continue
        try:
            b = unreal.load_asset(str(a.package_name))
            for g in BT.list_graphs(b):
                d = str(BT.read_graph_dsl(g))
                for z in d.splitlines():
                    if "ViewTarget" in z or "CameraActor" in z or "GetAllActorsOfClass" in z:
                        print(TAG, n, g.get_name(), z.strip()[:200])
        except Exception as e:  # noqa: BLE001
            print(TAG, n, "?", str(e)[:80])


if ABSCHNITT == "info":
    karte_laden()
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        n = a.get_class().get_name()
        if n == "CameraActor":
            c = a.get_component_by_class(unreal.CameraComponent)
            print(TAG, "Kamera", a.get_actor_label(), "FOV", c.get_editor_property("field_of_view"), "auto", a.get_editor_property("auto_activate_for_player"))
        if n in ("SpotLight", "PointLight", "DirectionalLight", "SkyLight"):
            lc = a.get_component_by_class(unreal.LightComponentBase) or a.get_component_by_class(unreal.SceneComponent)
            try:
                print(TAG, "Licht", n, a.get_actor_label(), "Intensitaet", lc.get_editor_property("intensity"), "sichtbar", lc.get_editor_property("visible"))
            except Exception as e:  # noqa: BLE001
                print(TAG, "Licht", n, a.get_actor_label(), "?", str(e)[:60])
        if n == "PostProcessVolume":
            s = a.get_editor_property("settings")
            print(TAG, "PPV", a.get_actor_label(), "unbound", a.get_editor_property("unbound"), "Belichtung", s.get_editor_property("auto_exposure_method"), s.get_editor_property("auto_exposure_bias"), s.get_editor_property("override_auto_exposure_bias"))
    cls = unreal.load_class(None, "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky.Ultra_Dynamic_Sky_C")
    cdo = unreal.get_default_object(cls)
    import re
    t = cdo.export_text() if hasattr(cdo, "export_text") else ""
    print(TAG, "UDS Klasse", cls)
    names = []
    for p in ("Time of Day", "TimeOfDay", "Animate Time of Day", "AnimateTimeOfDay", "Day Length", "Time Of Day Speed"):
        try:
            print(TAG, "UDS", p, cdo.get_editor_property(p))
        except Exception as e:  # noqa: BLE001
            print(TAG, "UDS", p, "?", str(e)[:60])


def boden(x, y):
    """Bodenhöhe (Landschaft/Gelände) an x,y per Strahl von oben nach unten (Pods, Markierungen, Kameras und Texte werden übergangen); None, wenn nichts getroffen."""
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignor = [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_class().get_name() in ("BP_LobbyPod_C", "TextRenderActor", "CameraActor", "Ultra_Dynamic_Sky_C") or a.get_actor_label().startswith("Marke_")]
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 6000), unreal.Vector(x, y, -2000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignor, unreal.DrawDebugTrace.NONE, True)
    if h:
        return h.to_tuple()[4].z   # Location
    return None


if ABSCHNITT == "info2":
    karte_laden()
    alle = unreal.EditorLevelLibrary.get_all_level_actors()
    for a in alle:
        if a.get_class().get_name() == "BP_LobbyPod_C":
            print(TAG, "Pod", a.get_actor_label(), [(c.get_name(), c.get_class().get_name(), f"yaw {c.get_editor_property('relative_rotation').yaw:.0f}", str(c.get_editor_property("relative_location"))) for c in a.get_components_by_class(unreal.SceneComponent)][:12])
    for a in alle:
        if a.get_class().get_name() == "BP_LobbyPod_C" and a.get_actor_label() == "BP_LobbyPod2":
            for c in a.get_components_by_class(unreal.SceneComponent):
                print(TAG, "PodTeil", c.get_name(), c.get_class().get_name(), "rot", str(c.get_editor_property("relative_rotation")), "loc", str(c.get_editor_property("relative_location")), "sichtbar", c.get_editor_property("visible"))
    for (x, y) in ((12450, -16250), (11000, -16100), (12700, -16000), (11714, -16485), (11830, -16800), (10900, -16600), (12400, -16700)):
        near = sorted(((((a.get_actor_location().x - x) ** 2 + (a.get_actor_location().y - y) ** 2) ** 0.5, a.get_actor_label()) for a in alle if a.get_class().get_name() in ("StaticMeshActor", "BP_Environmental_Rock_C", "SkeletalMeshActor")))[:3]
        print(TAG, "Boden", (x, y), boden(x, y), [(f"{d:.0f}", n) for d, n in near])


# ---------- Gerüst: Himmel, vier Figuren-Plätze im Halbkreis, Editor-Platz, Kameras, Markierungen ----------
import math

FEUER = (11714.0, -16485.0)          # SM_Real_Campfire
RADIUS = 330.0
WINKEL = (202.5, 247.5, 292.5, 337.5)   # Grad ab +X, Halbkreis südlich vom Feuer, offen nach Norden (zur Lager-Kamera)
EDITOR_P = (12450.0, -16250.0)       # Editor-Platz: Osten, Figur schaut nach Westen zur Kamera
FOLDER = "Lager-Geruest"
HIMMEL_LABEL = "Himmel (Ultra Dynamic Sky)"
ERSETZT = ("Light Source2", "SkyLight", "BP_Sky_Sphere_Modulated", "VolumetricCloud")   # Sonne, Himmelslicht, Himmelskugel, Wolken: ersetzt der neue Himmel (nur ausgeblendet)


def yaw_nach(von, nach):
    return math.degrees(math.atan2(nach[1] - von[1], nach[0] - von[0]))


def vorhanden(label):
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None


def hole(label, klasse, ort, drehung=None):
    a = vorhanden(label)
    if a is not None:
        a.modify()
    if a is None:
        a = unreal.EditorLevelLibrary.spawn_actor_from_class(klasse, unreal.Vector(*ort), drehung or unreal.Rotator(roll=0, pitch=0, yaw=0))
        a.set_actor_label(label)
        a.set_folder_path(FOLDER)
        print(TAG, "neu", label)
    return a


def text_marke(label, ort, zeile, yaw, groesse=26.0, farbe=(255, 200, 80)):
    a = hole(label, unreal.TextRenderActor, ort, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    c = a.get_component_by_class(unreal.TextRenderComponent)
    c.set_editor_property("text", unreal.Text(zeile))
    c.set_editor_property("world_size", groesse)
    c.set_editor_property("text_render_color", unreal.Color(r=farbe[0], g=farbe[1], b=farbe[2], a=255))
    c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    c.set_editor_property("hidden_in_game", True)
    a.set_actor_location_and_rotation(unreal.Vector(*ort), unreal.Rotator(roll=0, pitch=0, yaw=yaw), False, False)
    return a


def scheibe(label, ort, durchmesser=120.0):
    a = hole(label, unreal.StaticMeshActor, ort)
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder"))
    a.set_actor_scale3d(unreal.Vector(durchmesser / 100.0, durchmesser / 100.0, 0.03))
    a.set_actor_location(unreal.Vector(*ort), False, False)
    c.set_editor_property("hidden_in_game", True)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("cast_shadow", False)
    return a


def kamera(label, ort, ziel, fov, versatz_grad=0.0):
    """Kamera an ort, Blick auf ziel (x,y,z). versatz_grad positiv: Szene wandert nach rechts im Bild (Kamera dreht nach links; in Unreal ist Yaw plus = nach rechts)."""
    a = hole(label, unreal.CameraActor, ort)
    yaw = yaw_nach(ort, ziel) - versatz_grad
    d = math.hypot(ziel[0] - ort[0], ziel[1] - ort[1])
    pitch = math.degrees(math.atan2(ziel[2] - ort[2], d))
    a.set_actor_location_and_rotation(unreal.Vector(*ort), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw), False, False)
    a.get_component_by_class(unreal.CameraComponent).set_editor_property("field_of_view", fov)
    return a


if ABSCHNITT == "geruest":
    karte_laden()
    # 1. Himmel
    cls = unreal.load_class(None, "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky.Ultra_Dynamic_Sky_C")
    himmel = hole(HIMMEL_LABEL, cls, (3413.0, 4750.0, 1053.0))
    himmel.modify()
    himmel.set_editor_property("Animate Time of Day", False)
    himmel.set_editor_property("Time of Day", 1400.0)
    for n in ERSETZT:
        a = vorhanden(n)
        if a:
            a.modify()
            a.set_actor_hidden_in_game(True)
            print(TAG, "ausgeblendet (nicht gelöscht):", n)
    # 2. Figuren-Plätze: die vier vorhandenen Pods von links nach rechts auf den Halbkreis
    pods = sorted([a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_class().get_name() == "BP_LobbyPod_C"], key=lambda a: a.get_actor_location().x)
    assert len(pods) == 4, f"{len(pods)} Pods"
    plaetze = []
    for i, (pod, w) in enumerate(zip(pods, WINKEL)):
        x, y = FEUER[0] + RADIUS * math.cos(math.radians(w)), FEUER[1] + RADIUS * math.sin(math.radians(w))
        z = min(v for v in (boden(x, y), boden(x + 40, y), boden(x - 40, y), boden(x, y + 40), boden(x, y - 40)) if v is not None) - 1.0
        blick = yaw_nach((x, y), FEUER)       # Figur schaut zum Feuer; ihre Blickrichtung ist die Pod-Richtung −X, also Pod-Yaw = Blick + 180
        pod.modify()
        pod.set_actor_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=blick + 180.0), False, False)
        plaetze.append((x, y, z, blick))
        print(TAG, f"Platz {i + 1}: {pod.get_actor_label()} -> ({x:.0f},{y:.0f},{z:.0f}) Blick {blick:.0f}")
    # 3. Lager-Kamera (die vorhandene CameraActor): Halbkreis liegt rechts vom Band (links 32 % des Bildes), FOV 40
    mitte = (FEUER[0], FEUER[1] - 150.0, plaetze[0][2] + 110.0)
    zeile = yaw_nach((11888.0, -15398.0), mitte)
    lager_cam = vorhanden("CameraActor")
    lager_cam.modify()
    lager_cam.get_component_by_class(unreal.CameraComponent).modify()
    c = (mitte[0] - 1900.0 * math.cos(math.radians(zeile)), mitte[1] - 1900.0 * math.sin(math.radians(zeile)), plaetze[0][2] + 240.0)
    lager_cam.set_actor_location_and_rotation(unreal.Vector(*c), unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(mitte[2] - c[2], 1900.0)), yaw=yaw_nach(c, mitte) - 6.5), False, False)
    lager_cam.get_component_by_class(unreal.CameraComponent).set_editor_property("field_of_view", 40.0)
    print(TAG, "Lager-Kamera", c)
    # 4. Editor-Platz und seine zwei Kameras (Figur schaut nach Westen, Kamera westlich davon, Feuer und Lager hinter der Kamera)
    ez = min(v for v in (boden(*EDITOR_P), boden(EDITOR_P[0] + 40, EDITOR_P[1]), boden(EDITOR_P[0] - 40, EDITOR_P[1])) if v is not None) - 1.0
    kz_g = ez + 130.0
    kamera("Kamera_Editor_Ganz", (EDITOR_P[0] - 420.0, EDITOR_P[1], kz_g), (EDITOR_P[0], EDITOR_P[1], ez + 95.0), 50.0, -8.5)
    kamera("Kamera_Editor_Gesicht", (EDITOR_P[0] - 150.0, EDITOR_P[1], ez + 165.0), (EDITOR_P[0], EDITOR_P[1], ez + 165.0), 30.0, -5.1)
    # 5. Markierungen (nur im Editor sichtbar)
    for i, (x, y, z, blick) in enumerate(plaetze):
        scheibe(f"Marke_Lager_Platz{i + 1}", (x, y, z + 3.0))
        text_marke(f"Text_Lager_Platz{i + 1}", (x, y, z + 230.0), f"LAGER-PLATZ {i + 1}", yaw_nach((x, y), tuple(lager_cam.get_actor_location().to_tuple()[:2])))
    scheibe("Marke_Editor_Platz", (EDITOR_P[0], EDITOR_P[1], ez + 3.0))
    text_marke("Text_Editor_Platz", (EDITOR_P[0], EDITOR_P[1], ez + 230.0), "EDITOR-PLATZ (Figur schaut nach Westen)", 180.0)
    text_marke("Text_Editor_Kamera_Ganz", (EDITOR_P[0] - 420.0, EDITOR_P[1], kz_g + 60.0), "EDITOR-KAMERA GANZ (FOV 50)", 0.0, 20.0)
    text_marke("Text_Editor_Kamera_Gesicht", (EDITOR_P[0] - 150.0, EDITOR_P[1], ez + 215.0), "EDITOR-KAMERA GESICHT (FOV 30)", 0.0, 12.0)
    text_marke("Text_Lager_Kamera", (c[0], c[1], c[2] + 60.0), "LAGER-KAMERA (FOV 40)", 0.0, 30.0)
    text_marke("Text_Feuer", (FEUER[0], FEUER[1], FEUER[2] if len(FEUER) > 2 else 1250.0), "FEUER", 0.0, 24.0)
    ok = unreal.EditorLoadingAndSavingUtils.save_current_level()
    print(TAG, "Geruest gebaut, Karte gespeichert:", ok)


if ABSCHNITT == "pruefe":
    karte_laden()
    for l in ("CameraActor", "Kamera_Editor_Ganz", "Kamera_Editor_Gesicht", "BP_LobbyPod2", "BP_LobbyPod5"):
        a = vorhanden(l)
        t = a.get_actor_transform() if a else None
        print(TAG, "Ist", l, None if t is None else f"({t.translation.x:.0f},{t.translation.y:.0f},{t.translation.z:.0f}) yaw {t.rotation.rotator().yaw:.1f} pitch {t.rotation.rotator().pitch:.1f}")
    print(TAG, "dirty", [str(p) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()], [str(p) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()][:10])


if ABSCHNITT == "umfeld":   # Actors im Umkreis des Feuers mit Ausdehnung (Plätze frei von Felsen/Stapeln/Rucksack finden)
    karte_laden()
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        p = a.get_actor_location()
        d = math.hypot(p.x - FEUER[0], p.y - FEUER[1])
        if d < 1100 and a.get_class().get_name() not in ("TextRenderActor", "LandscapeStreamingProxy", "Landscape") and not a.get_actor_label().startswith(("Marke_", "Text_")):
            o, e = a.get_actor_bounds(False)
            hid = a.is_hidden_ed() if hasattr(a, "is_hidden_ed") else "?"
            print(TAG, "U", f"{d:.0f}", a.get_class().get_name(), "|", a.get_actor_label(), f"({p.x:.0f},{p.y:.0f},{p.z:.0f}) ext({e.x:.0f},{e.y:.0f},{e.z:.0f}) hidden {hid}")
    lc = vorhanden("CameraActor").get_actor_transform()
    print(TAG, "LagerKamera", lc.translation, lc.rotation.rotator())


HALBKREIS = ((135, 300.0), (100, 340.0), (60, 300.0), (0, 300.0))   # Winkel ab +X um das Feuer, Radius; Kamera-Seite, frei von Fels, Stapel, Rucksack (Suche mit Sichtstrahlen, 11.11.)

if ABSCHNITT == "halbkreis":   # nur die vier Plätze (Pods) samt Marken versetzen, Kulisse unberührt
    karte_laden()
    pods = sorted([a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_class().get_name() == "BP_LobbyPod_C"], key=lambda a: a.get_actor_location().x)
    assert len(pods) == 4
    cam = vorhanden("CameraActor").get_actor_location().to_tuple()[:2]
    # linke Platzmarke zuerst: nach Bildlage von links nach rechts (Winkel absteigend)
    for i, (pod, (w, r)) in enumerate(zip(pods, HALBKREIS)):
        x, y = FEUER[0] + r * math.cos(math.radians(w)), FEUER[1] + r * math.sin(math.radians(w))
        z = min(v for v in (boden(x, y), boden(x + 40, y), boden(x - 40, y), boden(x, y + 40), boden(x, y - 40)) if v is not None) - 1.0
        blick = yaw_nach((x, y), FEUER)
        pod.modify()
        pod.set_actor_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=blick + 180.0), False, False)
        scheibe(f"Marke_Lager_Platz{i + 1}", (x, y, z + 3.0))
        text_marke(f"Text_Lager_Platz{i + 1}", (x, y, z + 230.0), f"LAGER-PLATZ {i + 1}", yaw_nach((x, y), cam))
        print(TAG, f"Platz {i + 1}: {pod.get_actor_label()} -> ({x:.0f},{y:.0f},{z:.0f}) Blick {blick:.0f}")
    print(TAG, "Karte gespeichert:", unreal.EditorLoadingAndSavingUtils.save_current_level())
