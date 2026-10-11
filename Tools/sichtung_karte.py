"""Sichtungs-Karte (S7even 11.10.): ALLE Animationen eines Projekts auf einer Karte – je Paket ein Feld mit großem Schild,
im Feld Reihen nach Pose (Stehen, Gehen/Laufen, …), jede Figur mit eigenem Modell und Namensschild. Im Editor „Simulieren“
(Alt+S); animiert wird nur, was im Bild ist (Standard-Option der Figuren), damit ~3400 Figuren gehen.
Lager:  ue_remote.py "G:/Game/Tools/sichtung_karte.py" --project AshLager   -> /Game/Sichtung/L_Sichtung_Alle
Ash:    ue_remote.py "G:/Game/Tools/sichtung_karte.py ash" --project Ash  -> /Game/Ash/Dev/Spike/Sichtung/L_Sichtung_Ash (Spike/ ist git-ignoriert)
Daten: <Projekt>/Saved/anim_sources.json (lager_anim_sources.py). Schreibt <Projekt>/Saved/sichtung_karte.json (Nummer -> Animation)."""
import collections
import json
import re
import sys
import unreal

TAG = "ASH-KARTE"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play/Simulieren läuft – erst beenden")
ASH = len(sys.argv) > 1 and sys.argv[1] == "ash"
SAVED = unreal.Paths.project_saved_dir()
src = json.load(open(SAVED + "anim_sources.json", encoding="utf-8"))
PACKNAME = {"/Game/Vendor/Animations": "GASP", "/Game/SpearAnimationsV2": "Mega Spear", "/Game/Vendor/QuaterniusUAL": "Quaternius",
            "/Game/Vendor/FlexibleCombatSystem": "Flexible Combat", "/Game/Vendor/CloseCombatAnimSet": "Close Combat",
            "/Game/CombatMagicAnims": "Combat Magic", "/Game/Vendor/Motifect_Locomotion": "Motifect Locomotion",
            "/Game/Vendor/Motifect_Magic": "Motifect Magic", "/Game/Vendor/Fantasy_Pack": "Fantasy Characters", "/Game/Bitpart-Medieval": "Bitpart",
            "/Game/RamsterZ_FreeAnims_Volume1": "RamsterZ", "/Game/MCO_Mocap_Basics": "MCO Mocap", "/Game/FreeAnimsMixPack": "Free Anims Mix",
            "/Game/RIGIPOFreeAnims": "RIGIPO", "/Game/Vendor/AnimalVarietyPack": "Animal Variety", "/Game/Vendor/QuadrapedCreatures": "Quadraped Creatures",
            "/Game/Ash": "Ash heute (MetaHuman)", "/Game/Vendor/GASP": "GASP (in Ash)"}
SKIP = {"/Game/Mannequin", "/Game/Vendor/Dungeon", "/Game/ModularGothicFantasyEnvironment", "/Game/RuinedCrypt", "/Game/Sketchfab",
        "/Game/Vendor/ParagonProps", "/Game/AnimatedWoodenCrateV1", "/Game/MedievalVillage", "/Game/Vendor/ROG_Modular_Armor", "/Game/ROG_Modular_Armor",
        "/Game/EasySurvivalRPG", "/Game/Vendor/PN_WildBerries", "/Game/Vendor/MedievalGameEnvironment", "/Game/MetaHumans"}
if ASH:
    # in Ash nur die MetaHuman-Animationen von heute (Rest liegt im Lager)
    src = {k: v for k, v in src.items() if k == "/Game/Ash"}
HELPER = re.compile(r"^(Manny|Quinn)_\w+_anim$|TPose|T_Pose|^A_test$|_ORIGIN_|_orig$", re.I)
# Pose (Reihe) – Reihenfolge = Priorität
POSES = [("Tod", r"Death|Dead|Dying|Die\b|Unconscious"), ("Treffer", r"Hit|Impact|Knock|Stagger|Evade|Hurt"),
         ("Block/Parieren", r"Block|Parry|Guard|Defend|Counter|Shield"), ("Zaubern", r"Spell|Magic|cast|Fireball|Staff|Mana|Levitat|Ritual|summon|absorb|enchant"),
         ("Zielen/Schießen", r"(?-i:AO)|Aim|Shoot|archery|Bow|Reload|ADS|Pistol|Rifle|Fire"), ("Werfen", r"Throw"),
         ("Angriff", r"Attack|_A[0-9]|Swing|Thrust|Jab|Slash|Combo|Strike|Punch|Kick|Hook|Stab|Cross|Uppercut|Assas|Takedown|Heavy|Light|Regular|Slam|Smash"),
         ("Arbeiten/Benutzen", r"Chop|Mining|Pickaxe|Hatchet|Hammer|Dig|Farm|Harvest|Plant|Water|Fish|Fixing|Interact|PickUp|Pickup|Grab|Pour|Sweep|Grind|Chest|Open|Use|Drink|Eat|Consume|Reading|Push|Carry"),
         ("Springen/Fallen/Landen", r"Jump|Land|Fall|Glide|Vault|Mantle|Climb|Traversal|Hurdle|Ledge|step_over"),
         ("Ducken/Kriechen", r"Crouch|Crawl|Stealth|Sneak|tiptoe|Prone"), ("Sprinten", r"Sprint"),
         ("Ausweichen/Rolle/Rutschen", r"Roll|Dodge|Dash|Slide|sidestep"),
         ("Drehen/Start/Stopp", r"Turn|Pivot|Start|Stop|_to_|direction_change|Trans"),
         ("Gehen/Laufen", r"Walk|Jog|Run|Strafe|Move|Locomotion|Sneak|Cycle|Loop(?<!Idle_Loop)"),
         ("Sitzen/Liegen", r"(?<![a-z])Sit|Lay|Lie|Lying|Sleep|Kneel|Squat"),
         ("Reden/Gesten", r"Talk|Convo|Listen|Emote|Wave|Yes|No_|Gesture|Clap|Point|Dance|Shout|Silly|Hello|Laugh"),
         ("Stehen", r"Idle|Stand|Breath|Wait|Rest")]


def pose_of(n):
    for p, rx in POSES:
        if re.search(rx, n, re.I):
            return p
    return "Sonstiges"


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


# Sammeln: Paket -> Pose -> [Pfad]
packs = collections.OrderedDict()
for key in sorted(src, key=lambda k: (PACKNAME.get(k, k) != "Ash heute (MetaHuman)", -len(src[k]["names"]))):
    if key in SKIP:
        continue
    for rel in src[key]["names"]:
        n = rel.split("/")[-1]
        if HELPER.search(n):
            continue
        # GASP: Ordnername (Idle, Walk, Run, …) sagt mehr als der Dateiname
        label = n if PACKNAME.get(key) != "GASP" else rel.split("/")[0] + "_" + n
        packs.setdefault(PACKNAME.get(key, key.split("/")[-1]), collections.defaultdict(list))[pose_of(label)].append(f"{key}/{rel}")

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
MAP = "/Game/Ash/Dev/Spike/Sichtung/L_Sichtung_Ash" if ASH else "/Game/Sichtung/L_Sichtung_Alle"
if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
else:
    les.new_level(MAP)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith(("Karte_", "Buehne_")):
        eas.destroy_actor(a)
floor = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, 0, 0))
floor.set_actor_label("Karte_Boden")
sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-50, yaw=40))
sun.set_actor_label("Karte_Licht")
sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600))
sky.set_actor_label("Karte_Himmel")


def sign(text, loc, size, label):
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, loc, unreal.Rotator(roll=0, pitch=0, yaw=180))
    t.set_actor_label(label)
    tc = t.text_render
    tc.set_editor_property("text", text)
    tc.set_editor_property("world_size", size)
    tc.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_LEFT)
    return t


STEP, ROW, PACKGAP, MAXCOL = 220.0, 420.0, 900.0, 40
index, missing, nr = {}, [], 0
x0 = 0.0
POSE_ORDER = [p for p, _ in POSES[::-1]] + ["Sonstiges"]   # Stehen zuerst
with unreal.ScopedSlowTask(sum(len(v) for pk in packs.values() for v in pk.values()), "Sichtungs-Karte") as task:
    for pack, poses in packs.items():
        sign(pack, unreal.Vector(x0 - 350, -400, 40), 160.0, f"Karte_Paket_{pack}")
        row = 0
        for pose in POSE_ORDER:
            items = sorted(poses.get(pose, []), key=lambda p: p.split("/")[-1].lower())
            if not items:
                continue
            for chunk in range(0, len(items), MAXCOL):
                x = x0 + row * ROW
                sign(f"{pose}" + (f" ({chunk // MAXCOL + 1})" if len(items) > MAXCOL else "") + f" · {len(items)}",
                     unreal.Vector(x, -400, 120), 40.0, f"Karte_Pose_{pack}_{pose}_{chunk}")
                for j, path in enumerate(items[chunk:chunk + MAXCOL]):
                    task.enter_progress_frame(1)
                    anim = unreal.load_asset(path)
                    mesh = mesh_for(anim) if isinstance(anim, unreal.AnimationAsset) else None
                    nr += 1
                    name = path.split("/")[-1]
                    if not mesh:
                        missing.append(f"{nr}|{pack}|{name}")
                        continue
                    y = j * STEP
                    act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(x, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=180))
                    act.set_actor_label(f"Karte_{nr:04d}")
                    comp = act.skeletal_mesh_component
                    comp.set_editor_property("skeletal_mesh_asset", mesh)
                    comp.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
                    comp.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True, saved_play_rate=1.0))
                    comp.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED)
                    comp.set_editor_property("cast_shadow", False)
                    sign(f"{nr}\n{name}", unreal.Vector(x, y - 60, 215), 9.0, f"Karte_{nr:04d}_Schild")
                    index[nr] = {"paket": pack, "pose": pose, "name": name, "pfad": path}
                row += 1
        x0 += row * ROW + PACKGAP
floor.set_actor_scale3d(unreal.Vector(x0 / 100.0 + 20, MAXCOL * STEP / 100.0 + 20, 1))
floor.set_actor_location(unreal.Vector(x0 / 2 - 400, MAXCOL * STEP / 2 - 400, 0), False, False)
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(
    unreal.Vector(-900, 1500, 600), unreal.Rotator(roll=0, pitch=-20, yaw=20))
unreal.EditorLoadingAndSavingUtils.save_current_level()
json.dump({"index": index, "fehlt": missing}, open(SAVED + "sichtung_karte.json", "w", encoding="utf-8"), ensure_ascii=False)
print(f"{TAG} {len(index)} Figuren in {len(packs)} Paketen aufgestellt, ohne Modell {len(missing)} -> {MAP}")
print(f"{TAG} Pakete: " + ", ".join(f"{p} {sum(len(v) for v in d.values())}" for p, d in packs.items()))
