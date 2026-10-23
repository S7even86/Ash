"""Vergleichsbilder einzelner Animationen im Lager (S7even 23.10.: „Bildvergleich der passenden Steh-Clips als Seite“), ohne Play.
Muster Tools/schwert_sichtung.py: je Clip eine Reihe aus vier Figuren (Schräg vorn und Seite, je Anfang und Mitte des Clips; jede auf
ihren Zeitpunkt eingefroren über animation_data, Wurzelweg herausgerechnet, Modell = Vorschau-Modell des Skeletts wie sichtung_karte.py),
je Reihe ein Foto der Editor-Ansicht. Weit außerhalb der Karte, danach alles wieder entfernt (Karte NICHT speichern).
Eingabe: JSON-Liste [[Kürzel, Animations-Pfad], …]. Ausgabe: <Ziel>/<Kürzel>.png
Aufruf: ue_remote.py "G:/Game/Tools/lager_pose_bilder.py <liste.json> <Zielordner>" --project AshLager --timeout 1800   (kein Play)"""
import json
import os
import sys
import unreal

TAG = "ASH-POSEBILD"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
LISTE = json.load(open(sys.argv[1], encoding="utf-8"))
ZIEL = sys.argv[2].rstrip("/") + "/"
os.makedirs(ZIEL, exist_ok=True)
ABSTAND, REIHE = 170.0, 3000.0
BASIS = unreal.Vector(-300000.0, -300000.0, 0.0)
ANSICHTEN = [(45.0, 0.0), (45.0, 0.5), (0.0, 0.0), (0.0, 0.5)]   # (Gier der Figur, Anteil der Clip-Länge): schräg vorn, Seite
AL = unreal.AnimationLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
mesh_cache = {}


def mesh_for(anim):
    # wie sichtung_karte.mesh_for: Vorschau-Modell des Skeletts, sonst irgendein Modell mit diesem Skelett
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


def blick_gier(anim):
    # Blickrichtung der Figur im Komponenten-Raum aus dem linken Fuß (foot_l -> ball_l); UE5-Manny ~90°, die UE4-Modelle der
    # Kubold-Pakete stehen anders gedreht (23.10.: dort zeigten die Bilder den Rücken)
    import math

    def ks(bone):
        w = unreal.Transform()
        for bn in reversed(list(AL.find_bone_path_to_root(anim, bone))):
            w = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(anim, bn, 0.0, False), w)
        return w.translation
    try:
        v = ks("ball_l") - ks("foot_l")
        return math.degrees(math.atan2(v.y, v.x))
    except Exception:
        return 90.0


# erst alles nachschlagen, dann aufstellen: ein Fehler beim Nachschlagen ließ 23.10. den Boden in der Karte liegen
vorrat = []
for kurz, pfad in LISTE:
    anim = unreal.load_asset(pfad)
    vorrat.append((kurz, pfad, anim, mesh_for(anim) if anim else None))
neu, reihen = [], []
boden = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), BASIS + unreal.Vector(0, len(LISTE) * REIHE / 2, 0))
boden.set_actor_scale3d(unreal.Vector(60, len(LISTE) * REIHE / 100 + 60, 1))
neu.append(boden)
for nr, (kurz, pfad, anim, mesh) in enumerate(vorrat):
    if not mesh:
        print(TAG, "ohne Modell", kurz, pfad)
        continue
    L = anim.get_play_length()
    y0 = nr * REIHE
    dreh = 90.0 - blick_gier(anim)   # alle Figuren wie der UE5-Manny ausrichten (Blick +Y bei Gier 0)
    for k, (gier, anteil) in enumerate(ANSICHTEN):
        t = L * anteil
        root = AL.get_bone_pose_for_time(anim, "root", t, False).translation
        ort = BASIS + unreal.Vector(-root.x, y0 + k * ABSTAND - root.y, 0.0)   # ponytail: Wurzelweg ungedreht abgezogen, bei Steh-Clips ~0
        act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, ort, unreal.Rotator(roll=0, pitch=0, yaw=gier + dreh))
        c = act.skeletal_mesh_component
        c.set_editor_property("skeletal_mesh_asset", mesh)
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=False, saved_playing=False, saved_position=t))
        c.set_editor_property("cast_shadow", False)
        neu.append(act)
    reihen.append((kurz, y0))
print(TAG, "aufgebaut", len(reihen), "Reihen")
st = {"i": 0, "warte": 0}


def tick(dt):
    if st["warte"] > 0:
        st["warte"] -= 1
        return
    if st["i"] >= len(reihen):
        unreal.unregister_slate_post_tick_callback(st["h"])
        for a in neu:
            try:
                eas.destroy_actor(a)
            except Exception:
                pass
        print(TAG, f"Fotos fertig: {len(reihen)} in {ZIEL}")
        return
    kurz, y0 = reihen[st["i"]]
    if not st.get("kamera"):
        mitte = y0 + (len(ANSICHTEN) - 1) * ABSTAND / 2
        ues.set_level_viewport_camera_info(BASIS + unreal.Vector(-560.0, mitte, 105.0), unreal.Rotator(roll=0, pitch=-2, yaw=0))
        st["kamera"], st["warte"] = True, 8
        return
    datei = f"{ZIEL}{kurz}.png"
    if not st.get("auftrag"):
        if os.path.exists(datei):
            os.remove(datei)
        unreal.AutomationLibrary.take_high_res_screenshot(1400, 560, datei)
        st["auftrag"], st["warte_datei"] = True, 0
        return
    st["warte_datei"] += 1
    if not os.path.exists(datei) and st["warte_datei"] < 600:
        return
    print(TAG, "Foto", kurz)
    st["i"] += 1
    st["kamera"], st["auftrag"], st["warte"] = False, False, 5


st["h"] = unreal.register_slate_post_tick_callback(tick)
