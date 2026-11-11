"""Sichtungs-Bühne im Lager (Animations-Kapitel): alle Kandidaten eines Sichtungs-Platzes nebeneinander auf einer Karte,
jede Figur mit ihrem eigenen Modell und einem Namensschild. Dann im Editor „Simulieren“ (Alt+S) – alle laufen gleichzeitig.
Daten: G:/Game/Ash/Saved/anim_inventory/sichtung.json (Plätze) + AshLager/Saved/anim_sources.json (Pfade).
Aufruf: ue_remote.py "G:/Game/Tools/sichtung_buehne.py <platz-id-teil>" --project AshLager
Karte /Game/Sichtung/L_Sichtung_Buehne wird je Aufruf neu belegt (nur im Lager, ohne Git)."""
import json
import re
import sys
import unreal

TAG = "ASH-BUEHNE"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play/Simulieren läuft – erst beenden")
if not unreal.Paths.get_project_file_path().endswith("AshLager.uproject"):
    raise RuntimeError("nur im Lager")
key = sys.argv[1].lower()
data = json.load(open("G:/Game/Ash/Saved/anim_inventory/sichtung.json", encoding="utf-8"))
place = next((p for p in data["places"] if key in p["id"]), None)
if not place:
    raise RuntimeError(f"kein Platz mit {key}")
src = json.load(open("G:/AshLager/AshLager/Saved/anim_sources.json", encoding="utf-8"))
LABEL = {"GASP": "/Game/Vendor/Animations", "Mega Spear": "/Game/SpearAnimationsV2", "Quaternius": "/Game/Vendor/QuaterniusUAL",
         "Flexible Combat": "/Game/Vendor/FlexibleCombatSystem", "Close Combat": "/Game/Vendor/CloseCombatAnimSet",
         "Combat Magic": "/Game/CombatMagicAnims", "Motifect Locomotion": "/Game/Vendor/Motifect_Locomotion",
         "Motifect Magic": "/Game/Vendor/Motifect_Magic", "Fantasy Characters": "/Game/Vendor/Fantasy_Pack", "Bitpart": "/Game/Bitpart-Medieval",
         "RamsterZ": "/Game/RamsterZ_FreeAnims_Volume1", "MCO Mocap": "/Game/MCO_Mocap_Basics", "Free Anims Mix": "/Game/FreeAnimsMixPack",
         "RIGIPO": "/Game/RIGIPOFreeAnims", "Animal Variety": "/Game/Vendor/AnimalVarietyPack", "Quadraped Creatures": "/Game/Vendor/QuadrapedCreatures"}


def path_of(pack, name):
    root = LABEL.get(pack, pack)
    for rel in src.get(root, {}).get("names", []):
        if rel.split("/")[-1] == name:
            return f"{root}/{rel}"
    return None


ar = unreal.AssetRegistryHelpers.get_asset_registry()
mesh_cache = {}


def mesh_for(anim):
    skel = anim.get_editor_property("skeleton")
    if skel is None:
        return None
    sp = skel.get_path_name()
    if sp not in mesh_cache:
        m = skel.get_preview_mesh() if hasattr(skel, "get_preview_mesh") else None
        if not m:
            flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "SkeletalMesh")], recursive_classes=True)
            for ad in ar.get_assets(flt):
                tag = str(ad.get_tag_value("Skeleton") or "")
                if skel.get_name() in tag and skel.get_outermost().get_name() in tag:
                    m = ad.get_asset()
                    break
        mesh_cache[sp] = m
    return mesh_cache[sp]


les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
MAP = "/Game/Sichtung/L_Sichtung_Buehne"
if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
else:
    les.new_level(MAP)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Sichtung_"):
        eas.destroy_actor(a)
# Boden + Licht einmalig
if not any(a.get_actor_label() == "Buehne_Boden" for a in eas.get_all_level_actors()):
    floor = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, 0, 0))
    floor.set_actor_label("Buehne_Boden")
    floor.set_actor_scale3d(unreal.Vector(80, 80, 1))
    sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 500), unreal.Rotator(roll=0, pitch=-45, yaw=30))
    sun.set_actor_label("Buehne_Licht")
    sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 300))
    sky.set_actor_label("Buehne_Himmel")

COLS, STEP = 8, 300.0
placed, missing = [], []
for i, (pack, name) in enumerate(place["cand"]):
    p = path_of(pack, name)
    anim = unreal.load_asset(p) if p else None
    if not anim or not isinstance(anim, unreal.AnimationAsset):
        missing.append(f"{pack}|{name}")
        continue
    mesh = mesh_for(anim)
    if not mesh:
        missing.append(f"{pack}|{name} (kein Modell)")
        continue
    x, y = (i // COLS) * STEP, (i % COLS) * STEP
    act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(x, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=180))
    act.set_actor_label(f"Sichtung_{i:02d}_{name}")
    comp = act.skeletal_mesh_component
    comp.set_skinned_asset_and_update(mesh) if hasattr(comp, "set_skinned_asset_and_update") else comp.set_editor_property("skeletal_mesh_asset", mesh)
    comp.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    comp.set_animation(anim)
    comp.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True, saved_play_rate=1.0))
    txt = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, 230), unreal.Rotator(roll=0, pitch=0, yaw=180))
    txt.set_actor_label(f"Sichtung_{i:02d}_Schild")
    tc = txt.text_render
    tc.set_editor_property("text", f"{i + 1}. {pack}\n{name}")
    tc.set_editor_property("world_size", 14.0)
    tc.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    placed.append(f"{i + 1}. {pack} | {name}")
# Kamera vor die erste Reihe
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(
    unreal.Vector(-700, (min(len(place["cand"]), COLS) - 1) * STEP / 2, 260), unreal.Rotator(roll=0, pitch=-12, yaw=0))
unreal.EditorLoadingAndSavingUtils.save_current_level()
print(f"{TAG} Platz {place['h']} / {place['p']}: {len(placed)} aufgestellt, fehlen {len(missing)}")
for l in placed:
    print(f"{TAG}  {l}")
for m in missing:
    print(f"{TAG}  FEHLT {m}")
