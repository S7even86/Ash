"""Bewegte Clip-Bilder (S7even 24.10.: „auf den Bildern kann man das nicht gut erkennen“ -> bewegte Clips auf der Seite), ohne Play.
Je Clip werden alle Zeitpunkte (FPS Bilder pro Sekunde über die ganze Länge) als eingefrorene Figuren am selben Ort aufgestellt
(Muster lager_pose_bilder.py: animation_data, Wurzelweg herausgerechnet, Ausrichtung am linken Fuß), immer nur eine sichtbar, jede
einzeln fotografiert. Waffe von Hand an den Sockel gesetzt (je Eintrag „StaticMesh@Sockel“). Weit außerhalb der Karte, danach alles
wieder entfernt (Karte NICHT speichern). Daraus baut Tools/clip_film_webp.py animierte Bilder.
Eingabe: JSON-Liste [[Kürzel, Animations-Pfad, Waffe@Sockel oder ""], …]. Ausgabe: <Ziel>/<Kürzel>/<Nr>.png, Log „ASH-CLIPFILM WEG“.
Aufruf: ue_remote.py "G:/Game/Tools/lager_clip_film.py <liste.json> <Zielordner> [fps=12] [gier=40]" --project AshLager --timeout 1800"""
import json
import math
import os
import sys
import unreal

TAG = "ASH-CLIPFILM"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
LISTE = json.load(open(sys.argv[1], encoding="utf-8"))
ZIEL = sys.argv[2].rstrip("/") + "/"
OPT = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
FPS, GIER = float(OPT.get("fps", 12)), float(OPT.get("gier", 40))
BILD = (600, 680)
BASIS = unreal.Vector(-500000.0, -500000.0, 0.0)
AL = unreal.AnimationLibrary
MM = unreal.MathLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
mesh_cache = {}


def mesh_for(anim):
    skel = anim.get_editor_property("skeleton")
    sp = skel.get_path_name()
    if sp not in mesh_cache:
        m = skel.get_preview_mesh() if hasattr(skel, "get_preview_mesh") else None
        if not m:
            flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "SkeletalMesh")], recursive_classes=True)
            m = next((ad.get_asset() for ad in ar.get_assets(flt) if skel.get_name() in str(ad.get_tag_value("Skeleton") or "")
                      and skel.get_outermost().get_name() in str(ad.get_tag_value("Skeleton") or "")), None)
        mesh_cache[sp] = m
    return mesh_cache[sp]


def ks(anim, bone, t):
    w = unreal.Transform()
    for bn in reversed(list(AL.find_bone_path_to_root(anim, bone))):
        w = MM.compose_transforms(AL.get_bone_pose_for_time(anim, bn, t, False), w)
    return w


def blick_gier(anim):
    try:
        v = ks(anim, "ball_l", 0.0).translation - ks(anim, "foot_l", 0.0).translation
        return math.degrees(math.atan2(v.y, v.x))
    except Exception:
        return 90.0


# erst nachschlagen (ein Fehler hier lässt nichts in der Karte liegen), dann aufstellen
vorrat = []
for e in LISTE:
    anim = unreal.load_asset(e[1])
    mesh = mesh_for(anim) if anim else None
    if not mesh:
        print(TAG, "ohne Modell", e[0])
        continue
    waffe, sock = (e[2].split("@") if len(e) > 2 and e[2] else (None, None))
    vorrat.append((e[0], anim, mesh, unreal.load_asset(waffe) if waffe else None, mesh.find_socket(sock) if sock else None))
neu, clips = [], []


def aufbauen():
    boden = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), BASIS)
    boden.set_actor_scale3d(unreal.Vector(40, 40, 1))
    neu.append(boden)
    # feste Belichtung (24.10.: die automatische schwang über die ersten Bilder nach -> überstrahlt), nur für die Aufnahme
    pv = eas.spawn_actor_from_class(unreal.PostProcessVolume, BASIS)
    pv.set_editor_property("unbound", True)
    s = pv.get_editor_property("settings")
    for k, v in (("override_auto_exposure_min_brightness", True), ("auto_exposure_min_brightness", 1.0),
                 ("override_auto_exposure_max_brightness", True), ("auto_exposure_max_brightness", 1.0)):
        s.set_editor_property(k, v)
    pv.set_editor_property("settings", s)
    neu.append(pv)
    for e_ in vorrat:
        figuren(*e_)


def figuren(kurz, anim, mesh, wsm, so):
    L = anim.get_play_length()
    n = max(2, int(L * FPS) + 1)
    dreh = 180.0 - blick_gier(anim) + GIER   # zur Kamera (-X) plus GIER schräg
    r0, r1 = ks(anim, "root", 0.0).translation, ks(anim, "root", L).translation
    print(TAG, "WEG", kurz, round(((r1.x - r0.x) ** 2 + (r1.y - r0.y) ** 2) ** 0.5), round(L, 2))
    bilder = []
    for k in range(n):
        t = min(L, k / FPS)
        root = AL.get_bone_pose_for_time(anim, "root", t, False).translation
        rot = unreal.Rotator(roll=0, pitch=0, yaw=dreh)
        ort = BASIS - MM.transform_direction(unreal.Transform(unreal.Vector(0, 0, 0), rot, unreal.Vector(1, 1, 1)), unreal.Vector(root.x, root.y, 0.0))
        act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, ort, rot)
        c = act.skeletal_mesh_component
        c.set_editor_property("skeletal_mesh_asset", mesh)
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=False, saved_playing=False, saved_position=t))
        teile = [act]
        if wsm and so:
            w = MM.compose_transforms(so.get_socket_local_transform(), ks(anim, str(so.get_editor_property("bone_name")), t))
            w = MM.compose_transforms(w, act.get_actor_transform())
            teile.append(eas.spawn_actor_from_object(wsm, w.translation, w.rotation.rotator()))
        for a in teile:
            a.set_is_temporarily_hidden_in_editor(True)
        neu.extend(teile)
        bilder.append(teile)
    clips.append((kurz, bilder))


try:
    aufbauen()
except Exception:
    for a_ in neu:   # nichts in der Karte liegen lassen (24.10.: Boden blieb nach einem Fehler liegen)
        try:
            eas.destroy_actor(a_)
        except Exception:
            pass
    raise
print(TAG, "aufgebaut", len(clips), "Clips", sum(len(b) for _, b in clips), "Bilder")
ues.set_level_viewport_camera_info(BASIS + unreal.Vector(-200.0, 0.0, 95.0), unreal.Rotator(roll=0, pitch=-6, yaw=0))
st = {"c": 0, "b": 0, "warte": 150, "auftrag": False}   # Belichtung einschwingen lassen (erste Bilder waren überstrahlt)


def zeigen(teile, an):
    for a in teile:
        a.set_is_temporarily_hidden_in_editor(not an)


def tick(dt):
    if st["warte"] > 0:
        st["warte"] -= 1
        return
    if st["c"] >= len(clips):
        unreal.unregister_slate_post_tick_callback(st["h"])
        for a in neu:
            try:
                eas.destroy_actor(a)
            except Exception:
                pass
        print(TAG, f"fertig: {len(clips)} Clips in {ZIEL}")
        return
    kurz, bilder = clips[st["c"]]
    datei = f"{ZIEL}{kurz}/{st['b']:03d}.png"
    if not st["auftrag"]:
        os.makedirs(f"{ZIEL}{kurz}", exist_ok=True)
        if os.path.exists(datei):
            os.remove(datei)
        zeigen(bilder[st["b"]], True)
        st["auftrag"], st["warte"], st["foto"] = True, 2, False
        return
    if not st["foto"]:
        unreal.AutomationLibrary.take_high_res_screenshot(BILD[0], BILD[1], datei)
        st["foto"], st["warte_datei"] = True, 0
        return
    st["warte_datei"] += 1
    if not os.path.exists(datei) and st["warte_datei"] < 300:
        return
    zeigen(bilder[st["b"]], False)
    st["auftrag"] = False
    st["b"] += 1
    if st["b"] >= len(bilder):
        print(TAG, "Clip", kurz, len(bilder))
        st["c"], st["b"] = st["c"] + 1, 0


st["h"] = unreal.register_slate_post_tick_callback(tick)
