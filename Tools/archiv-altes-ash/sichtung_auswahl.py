"""Kleine Auswahl-Karte für einen Schritt des Animations-Kapitels (S7even 11.10.: „eins nach dem anderen“, Runde 1).
Stellt ausgewählte Nummern der großen Sichtungs-Karten nebeneinander – Nummern bleiben dieselben wie im Index.
Lager:  ue_remote.py "G:/Game/Tools/sichtung_auswahl.py Stehen Haupt-Haltung=10,2,1 Variationen=4,5" --project AshLager
        -> /Game/Sichtung/L_Sichtung_Stehen (Gruppen nebeneinander in einer Linie, Schild mit Nummer + Paket + Name)."""
import json
import sys
import unreal

TAG = "ASH-AUSWAHL"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play/Simulieren läuft – erst beenden")
name, groups = sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]]
index = json.load(open(unreal.Paths.project_saved_dir() + "sichtung_karte.json", encoding="utf-8"))["index"]
ar = unreal.AssetRegistryHelpers.get_asset_registry()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
mesh_cache = {}


def mesh_for(anim):   # wie sichtung_karte.py: Vorschau-Modell des Skeletts, sonst erstes passende Modell
    skel = anim.get_editor_property("skeleton")
    if skel is None:
        return None
    sp = skel.get_path_name()
    if sp not in mesh_cache:
        m = skel.get_preview_mesh() if hasattr(skel, "get_preview_mesh") else None
        if not m:
            flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "SkeletalMesh")], recursive_classes=True)
            m = next((ad.get_asset() for ad in ar.get_assets(flt)
                      if skel.get_name() in str(ad.get_tag_value("Skeleton") or "") and skel.get_outermost().get_name() in str(ad.get_tag_value("Skeleton") or "")), None)
        mesh_cache[sp] = m
    return mesh_cache[sp]


def sign(text, loc, size, label):
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, loc, unreal.Rotator(roll=0, pitch=0, yaw=180))
    t.set_actor_label(label)
    t.text_render.set_editor_property("text", text)
    t.text_render.set_editor_property("world_size", size)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_LEFT)


MAP = "/Game/Sichtung/L_Sichtung_" + name
if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
else:
    les.new_level(MAP)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Auswahl_"):
        eas.destroy_actor(a)
STEP, GAP = 250.0, 600.0   # alle Gruppen in einer Linie (nichts verdeckt), zwischen den Gruppen Abstand
total = sum(len(nrs.split(",")) for _, nrs in groups) * STEP + len(groups) * GAP
floor = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, 0, 0))
floor.set_actor_label("Auswahl_Boden")
floor.set_actor_scale3d(unreal.Vector(20, total / 100 + 10, 1))
floor.set_actor_location(unreal.Vector(0, total / 2 - 500, 0), False, False)
eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-50, yaw=200)).set_actor_label("Auswahl_Licht")
eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600)).set_actor_label("Auswahl_Himmel")
count, missing, y = 0, [], 0.0
for title, nrs in groups:
    sign(title, unreal.Vector(0, y - 150, 260), 50.0, f"Auswahl_Gruppe_{title}")
    for nr in (n.strip() for n in nrs.split(",")):
        e = index.get(nr)
        anim = unreal.load_asset(e["pfad"]) if e else None
        mesh = mesh_for(anim) if anim else None
        if not mesh:
            missing.append(nr)
            continue
        act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=180))
        act.set_actor_label(f"Auswahl_{nr}")
        comp = act.skeletal_mesh_component
        comp.set_editor_property("skeletal_mesh_asset", mesh)
        comp.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        comp.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True, saved_play_rate=1.0))
        comp.set_editor_property("cast_shadow", False)
        sign(f"{nr}\n{e['paket']}\n{e['name']}", unreal.Vector(-40, y - 70, 215), 10.0, f"Auswahl_{nr}_Schild")
        count += 1
        y += STEP
    y += GAP
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(
    unreal.Vector(-600, 0, 220), unreal.Rotator(roll=0, pitch=-8, yaw=20))
unreal.EditorLoadingAndSavingUtils.save_current_level()
print(f"{TAG} {MAP}: {count} Figuren, ohne Modell/unbekannt: {missing}")
