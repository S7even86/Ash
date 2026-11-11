# Lobby an S7evens Entwurf anpassen (12.11. Auftrag). Abschnitte: lb_probe | lb_anpassen <json-Datei mit Parametern>
# Aufruf: hm_ue.sh "G:/Game/Tools/hm_lobby.py lb_probe"
import json
import math
import sys
import unreal

sys.path.insert(0, "G:/Game/Tools")
import hm_lager as L   # noqa: E402  (liefert boden, kamera, text_marke, scheibe, hole, vorhanden, yaw_nach; seine Abschnitte laufen bei fremdem Namen nicht)

TAG = "HM-LOBBY"
AB = sys.argv[1] if len(sys.argv) > 1 else ""
FEUER_ALT = (11714.0, -16485.0)
alle = lambda: unreal.EditorLevelLibrary.get_all_level_actors()   # noqa: E731


def feuer_neu():
    a = L.vorhanden("SM_Real_Campfire")
    p = a.get_actor_location()
    return (p.x, p.y, p.z)


def bodenmin(x, y, r=40):
    v = [L.boden(x + dx, y + dy) for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r))]
    v = [z for z in v if z is not None]
    return min(v) if v else None


if AB == "lb_probe":
    L.karte_laden()
    f = feuer_neu()
    print(TAG, "Feuer neu", f, "Boden", bodenmin(f[0], f[1]))
    print(TAG, "Feuer alt Boden", bodenmin(*FEUER_ALT))
    for a in alle():
        if a.get_class().get_name() == "BP_LobbyPod_C":
            p = a.get_actor_location()
            print(TAG, a.get_actor_label(), f"z {p.z:.1f} Boden {bodenmin(p.x, p.y)}")
    for n, (x, y) in (("EP1", (13250, -20550)), ("Cam_Ganz", (12830, -20550)), ("Cam_Gesicht", (13100, -20550)), ("LagerCam", (12800, -19000)), ("LagerCam2", (12700, -19200))):
        print(TAG, n, (x, y), bodenmin(x, y))
    for l in ("PointLight", "SpotLight2", "CUE_FireLoop", "Text_Feuer", "SpotLight"):
        a = L.vorhanden(l)
        if a:
            p = a.get_actor_location()
            print(TAG, "alt", l, f"({p.x:.0f},{p.y:.0f},{p.z:.0f})", "Boden alt", bodenmin(p.x, p.y))


if AB == "lb_probe2":   # Gelände nördlich vom Feuer (Kamera-Seite) und ringsum
    L.karte_laden()
    for y in range(-20300, -18400, 150):
        zeile = []
        for x in (12400, 12600, 12760, 12900, 13100):
            v = bodenmin(x, y)
            zeile.append(None if v is None else round(v))
        print(TAG, "Linie", y, zeile)


def param():
    return json.load(open("H:/ASH/Saved/qa/hm/lb_param.json", encoding="utf-8"))


if AB == "lb_kamera":   # Lager-Kamera nach Parametern: pos [x,y,z], ziel [x,y,z], fov, versatz (Grad, plus = Szene nach rechts im Bild)
    L.karte_laden()
    p = param()["kamera"]
    cam = L.vorhanden("CameraActor")
    cam.modify()
    cam.get_component_by_class(unreal.CameraComponent).modify()
    o, z = p["pos"], p["ziel"]
    yaw = L.yaw_nach(o, z) - p["versatz"]
    pitch = math.degrees(math.atan2(z[2] - o[2], math.hypot(z[0] - o[0], z[1] - o[1])))
    cam.set_actor_location_and_rotation(unreal.Vector(*o), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw), False, False)
    cam.get_component_by_class(unreal.CameraComponent).set_editor_property("field_of_view", p["fov"])
    print(TAG, "Kamera", o, f"yaw {yaw:.1f} pitch {pitch:.1f} fov {p['fov']}")


if AB == "lb_lichter":
    L.karte_laden()
    for l in ("PointLight", "SpotLight2", "SpotLight"):
        a = L.vorhanden(l)
        if not a:
            continue
        c = a.get_component_by_class(unreal.LightComponent)
        r = a.get_actor_rotation()
        print(TAG, l, a.get_class().get_name(), "int", c.get_editor_property("intensity"), "rad", c.get_editor_property("attenuation_radius") if hasattr(c, "get_editor_property") else "?",
              "rot", r.roll, r.pitch, r.yaw, "mobil", c.get_editor_property("mobility"), "sichtbar", c.get_editor_property("visible"), "hidden", a.is_hidden_ed())
        try:
            print(TAG, l, "cone", c.get_editor_property("outer_cone_angle"), c.get_editor_property("inner_cone_angle"), "farbe", c.get_editor_property("light_color"))
        except Exception as e:  # noqa: BLE001
            print(TAG, l, "cone?", str(e)[:50])
    for a in alle():
        if a.get_class().get_name() in ("AmbientSound",):
            p = a.get_actor_location()
            print(TAG, "Ton", a.get_actor_label(), f"({p.x:.0f},{p.y:.0f},{p.z:.0f})")


GZ = 1202.2          # Boden des neuen Lagers (flach, Strahlmessung 11.11.)
EP = (13250.0, -20550.0)   # Editor-Platz im neuen Lager: Figur schaut nach Westen, Feuer und Pods liegen hinter der Kamera


def bewegt(label, ort, yaw=None):
    a = L.vorhanden(label)
    a.modify()
    r = a.get_actor_rotation()
    a.set_actor_location_and_rotation(unreal.Vector(*ort), unreal.Rotator(roll=r.roll, pitch=r.pitch, yaw=r.yaw if yaw is None else yaw), False, False)
    return a


if AB == "lb_anpassen":
    L.karte_laden()
    f = feuer_neu()
    # 1. Pod BP_LobbyPod3 lag fast auf BP_LobbyPod2: rechts neben die Gruppe
    bewegt("BP_LobbyPod3", (13095.0, -20790.0, GZ))
    pods = sorted([a for a in alle() if a.get_class().get_name() == "BP_LobbyPod_C"], key=lambda a: a.get_actor_location().x)
    cam = L.vorhanden("CameraActor").get_actor_location()
    for i, pod in enumerate(pods):
        p = pod.get_actor_location()
        L.scheibe(f"Marke_Lager_Platz{i + 1}", (p.x, p.y, p.z + 3.0))
        L.text_marke(f"Text_Lager_Platz{i + 1}", (p.x, p.y, p.z + 230.0), f"LAGER-PLATZ {i + 1}", L.yaw_nach((p.x, p.y), (cam.x, cam.y)))
        print(TAG, f"Platz {i + 1}", pod.get_actor_label(), f"({p.x:.0f},{p.y:.0f},{p.z:.1f})")
    # 2. Feuer-Lichter, Ton, Schild und Fülllicht vom alten Feuer zum neuen
    bewegt("PointLight", (f[0] + 11.0, f[1] + 14.0, GZ + 33.0))
    bewegt("CUE_FireLoop", (f[0] - 4.0, f[1] + 5.0, GZ + 32.0))
    bewegt("Text_Feuer", (f[0], f[1], GZ + 162.0))
    sp = (f[0] + 45.0, f[1] + 375.0, GZ + 282.0)
    ziel = (12850.0, -20870.0, GZ + 80.0)
    pitch = math.degrees(math.atan2(ziel[2] - sp[2], math.hypot(ziel[0] - sp[0], ziel[1] - sp[1])))
    a = L.vorhanden("SpotLight2")
    a.modify()
    a.set_actor_location_and_rotation(unreal.Vector(*sp), unreal.Rotator(roll=0, pitch=pitch, yaw=L.yaw_nach(sp, ziel)), False, False)
    # 3. Editor-Platz mit seinen zwei Kameras (gleiche Abstände und Sichtfelder wie bisher)
    ez = GZ
    L.scheibe("Marke_Editor_Platz", (EP[0], EP[1], ez + 3.0))
    L.text_marke("Text_Editor_Platz", (EP[0], EP[1], ez + 230.0), "EDITOR-PLATZ (Figur schaut nach Westen)", 180.0)
    kz = ez + 130.0
    L.kamera("Kamera_Editor_Ganz", (EP[0] - 420.0, EP[1], kz), (EP[0], EP[1], ez + 95.0), 50.0, -8.5)
    L.kamera("Kamera_Editor_Gesicht", (EP[0] - 150.0, EP[1], ez + 165.0), (EP[0], EP[1], ez + 165.0), 30.0, -5.1)
    L.text_marke("Text_Editor_Kamera_Ganz", (EP[0] - 420.0, EP[1], kz + 60.0), "EDITOR-KAMERA GANZ (FOV 50)", 0.0, 20.0)
    L.text_marke("Text_Editor_Kamera_Gesicht", (EP[0] - 150.0, EP[1], ez + 215.0), "EDITOR-KAMERA GESICHT (FOV 30)", 0.0, 12.0)
    c = L.vorhanden("CameraActor").get_actor_location()
    L.text_marke("Text_Lager_Kamera", (c.x, c.y, c.z + 60.0), "LAGER-KAMERA (FOV 45)", 0.0, 30.0)
    print(TAG, "angepasst, ungespeichert")


if AB == "lb_feuer":
    L.karte_laden()
    f = feuer_neu()
    for a in alle():
        n = (a.get_actor_label() + a.get_class().get_name()).lower()
        if any(k in n for k in ("fire", "smoke", "spark", "ember", "glut", "niagara", "emitter", "flame", "glow")):
            p = a.get_actor_location()
            print(TAG, "F", a.get_class().get_name(), a.get_actor_label(), f"({p.x:.0f},{p.y:.0f},{p.z:.0f})", "Abstand neu", round(math.hypot(p.x - f[0], p.y - f[1])), "alt", round(math.hypot(p.x - FEUER_ALT[0], p.y - FEUER_ALT[1])))
            for c in a.get_components_by_class(unreal.SceneComponent):
                q = c.get_world_location()
                print(TAG, "   Komp", c.get_name(), c.get_class().get_name(), f"({q.x:.0f},{q.y:.0f},{q.z:.0f})")
    # alles im Umkreis 250 um das alte Feuer
    for a in alle():
        p = a.get_actor_location()
        if math.hypot(p.x - FEUER_ALT[0], p.y - FEUER_ALT[1]) < 250:
            print(TAG, "alt-nah", a.get_class().get_name(), a.get_actor_label(), f"({p.x:.0f},{p.y:.0f},{p.z:.0f})")


if AB == "lb_unschaerfe":
    L.karte_laden()
    cam = L.vorhanden("CameraActor").get_component_by_class(unreal.CameraComponent)
    ps = cam.get_editor_property("post_process_settings")
    print(TAG, "Cam PP-Gewicht", cam.get_editor_property("post_process_blend_weight"))
    for k in ("override_depth_of_field_fstop", "depth_of_field_fstop", "override_depth_of_field_focal_distance", "depth_of_field_focal_distance", "override_depth_of_field_sensor_width", "depth_of_field_sensor_width",
              "override_depth_of_field_min_fstop", "depth_of_field_min_fstop", "override_motion_blur_amount", "motion_blur_amount", "override_motion_blur_max", "motion_blur_max", "override_scene_fringe_intensity", "scene_fringe_intensity",
              "override_vignette_intensity", "vignette_intensity", "override_bloom_intensity", "bloom_intensity", "override_film_grain_intensity", "film_grain_intensity", "override_sharpen", "sharpen", "override_auto_exposure_method", "override_depth_of_field_depth_blur_radius", "depth_of_field_depth_blur_radius"):
        try:
            print(TAG, "Cam", k, ps.get_editor_property(k))
        except Exception as e:  # noqa: BLE001
            print(TAG, "Cam", k, "?")
    for a in alle():
        if a.get_class().get_name() == "PostProcessVolume":
            s = a.get_editor_property("settings")
            print(TAG, "PPV", a.get_actor_label(), "unbound", a.get_editor_property("unbound"), "prio", a.get_editor_property("priority"), "gewicht", a.get_editor_property("blend_weight"), "aktiv", a.get_editor_property("enabled"))
            for k in ("override_depth_of_field_fstop", "depth_of_field_fstop", "override_depth_of_field_focal_distance", "depth_of_field_focal_distance", "override_motion_blur_amount", "motion_blur_amount", "override_motion_blur_max", "motion_blur_max",
                      "override_scene_fringe_intensity", "scene_fringe_intensity", "override_vignette_intensity", "vignette_intensity", "override_film_grain_intensity", "film_grain_intensity", "override_sharpen", "sharpen", "override_bloom_intensity", "bloom_intensity",
                      "override_depth_of_field_depth_blur_radius", "depth_of_field_depth_blur_radius", "override_depth_of_field_sensor_width", "depth_of_field_sensor_width"):
                try:
                    print(TAG, "  PPV", k, s.get_editor_property(k))
                except Exception as e:  # noqa: BLE001
                    pass


if AB == "lb_scharf":   # Lager-Kamera scharf: Tiefenunschaerfe des Volumes (Fokus 500) und Farbsaum an der Kamera uebersteuern; Flamme auf das Holz
    L.karte_laden()
    cc = L.vorhanden("CameraActor").get_component_by_class(unreal.CameraComponent)
    cc.modify()
    ps = cc.get_editor_property("post_process_settings")
    for k, v in (("depth_of_field_fstop", 22.0), ("depth_of_field_focal_distance", 1400.0), ("depth_of_field_depth_blur_radius", 0.0), ("scene_fringe_intensity", 0.0)):
        ps.set_editor_property("override_" + k, True)
        ps.set_editor_property(k, v)
    cc.set_editor_property("post_process_settings", ps)
    a = L.vorhanden("P_Fire")
    a.modify()
    p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x, p.y, feuer_neu()[2] + 3.0), False, False)
    print(TAG, "scharf, P_Fire z", a.get_actor_location().z)
