"""Auswahl-Karte im Lager (S7even 23.10.: „kannst du sie nebeneinander auf die map stellen?“): ausgewählte Animationen in EINER Reihe,
alle gleich ausgerichtet (Blick zur Kamera, Ausrichtung am linken Fuß wie lager_pose_bilder.py), in Schleife, je Figur ein Schild mit
Kürzel und Name. Neue Karte per new_level (nie Karte kopieren und gleich öffnen – Absturz 22.10.). Im Editor Alt+S zum Abspielen.
Eingabe: JSON-Liste [[Kürzel, Animations-Pfad], …] (wie lager_pose_bilder.py); optional [Kürzel, Pfad, Reihe] – dann je Reihe eine eigene
Zeile mit Reihen-Schild, Reihen hintereinander (S7even 24.10.: BCD-Bewegungs-Sätze je Paket vergleichen); optional als 4. Feld
„StaticMesh@Sockel“ = Waffe an den Sockel gehängt (läuft beim Simulieren mit). Zusatz „gier=<Grad>“ dreht alle Figuren aus der
Blickrichtung zur Kamera (45 = schräg, für Hiebe).
Aufruf: ue_remote.py "G:/Game/Tools/lager_auswahl_karte.py <liste.json> <Kartenname>" --project AshLager   (kein Play)"""
import json
import sys
import unreal

TAG = "ASH-AUSWAHL"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
LISTE = json.load(open(sys.argv[1], encoding="utf-8"))
MAP = "/Game/Sichtung/" + sys.argv[2]
GIER = float(dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a).get("gier", 0.0))
ABSTAND = 260.0
AL = unreal.AnimationLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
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


def blick_gier(anim):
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


def schild(text, ort, groesse, farbe=None):
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, ort, unreal.Rotator(roll=0, pitch=0, yaw=180))
    tc = t.text_render
    tc.set_editor_property("text", text)
    tc.set_editor_property("world_size", groesse)
    tc.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    if farbe:
        tc.set_editor_property("text_render_color", farbe)
    return t


if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("Auswahl_"):
            eas.destroy_actor(a)
else:
    les.new_level(MAP)
REIHEN = list(dict.fromkeys(e[2] if len(e) > 2 else "" for e in LISTE))
REIHE_ABSTAND = 450.0
spalten = {}
platz = []   # (x, y) je Eintrag
for e in LISTE:
    r = e[2] if len(e) > 2 else ""
    platz.append((REIHEN.index(r) * REIHE_ABSTAND, spalten.get(r, 0) * ABSTAND))
    spalten[r] = spalten.get(r, 0) + 1
breite = max(spalten.values()) * ABSTAND
boden = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector((len(REIHEN) - 1) * REIHE_ABSTAND / 2, breite / 2, 0))
boden.set_actor_scale3d(unreal.Vector(len(REIHEN) * REIHE_ABSTAND / 100 + 20, breite / 100 + 20, 1))
boden.set_actor_label("Auswahl_Boden")
eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-45, yaw=30)).set_actor_label("Auswahl_Licht")
eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600)).set_actor_label("Auswahl_Himmel")
n = 0
for r in REIHEN:
    if r:
        schild(r, unreal.Vector(REIHEN.index(r) * REIHE_ABSTAND, -330, 120), 40.0, unreal.Color(r=40, g=110, b=255, a=255)).set_actor_label(f"Auswahl_Reihe_{REIHEN.index(r)}")
for i, e in enumerate(LISTE):
    kurz, pfad = e[0], e[1]
    anim = unreal.load_asset(pfad)
    mesh = mesh_for(anim) if anim else None
    x, y = platz[i]
    if not mesh:
        print(TAG, "ohne Modell", kurz)
        continue
    act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(x, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=180.0 - blick_gier(anim) + GIER))
    act.set_actor_label(f"Auswahl_{kurz}")
    c = act.skeletal_mesh_component
    c.set_editor_property("skeletal_mesh_asset", mesh)
    c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    c.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True, saved_play_rate=1.0))
    if len(e) > 3 and e[3]:   # Waffe an den Sockel (Simulieren bewegt sie mit)
        wm, sock = e[3].split("@")
        wa = eas.spawn_actor_from_object(unreal.load_asset(wm), unreal.Vector(x, y, 0))
        wa.attach_to_actor(act, sock, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
        wa.set_actor_label(f"Auswahl_{kurz}_Waffe")
    name = pfad.split("/")[-1].replace("_Seq", "")
    schild(kurz, unreal.Vector(x, y, 230), 36.0, unreal.Color(r=40, g=110, b=255, a=255)).set_actor_label(f"Auswahl_{kurz}_Nr")
    schild(name, unreal.Vector(x, y, 205), 11.0).set_actor_label(f"Auswahl_{kurz}_Name")
    n += 1
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(
    unreal.Vector(-900 - 150 * (len(REIHEN) - 1), breite / 2, 160 + 110 * (len(REIHEN) - 1)), unreal.Rotator(roll=0, pitch=-5 - 4 * (len(REIHEN) - 1), yaw=0))
unreal.EditorLoadingAndSavingUtils.save_current_level()
print(TAG, MAP, n, "Figuren")
