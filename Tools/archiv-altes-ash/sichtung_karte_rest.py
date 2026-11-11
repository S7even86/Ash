"""Sichtungs-Karte 5 „Rest“ (S7even 11.10.): alle Animationen des Lagers, die NICHT auf den Karten 1–4 stehen – entfernte
(Pakete weg, Schusswaffen, Doppelte), Mischräume, Montagen, weggelassene kleine Pakete, Hilfsdateien, Animationen ohne Modell.
Sortierung: Grund -> Paket -> Pose. Nummern laufen nach den Karten 1–4 weiter (bestehende bleiben gültig).
Aufruf (Lager-Editor, kein Simulieren): ue_remote.py "G:/Game/Tools/sichtung_karte_rest.py" --project AshLager
Schreibt in Saved/sichtung_karte.json das Feld "rest" (Nr -> Grund/Paket/Pose/Name/Pfad)."""
import collections
import json
import re
import unreal

TAG = "ASH-KARTE5"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Simulieren läuft – erst beenden (Esc)")
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
    raise RuntimeError("ungespeicherte Karte offen – erst speichern")
SAVED = unreal.Paths.project_saved_dir()
f = SAVED + "sichtung_karte.json"
d = json.load(open(f, encoding="utf-8"))
on_map = {v["pfad"] for v in d["index"].values()}
removed = {v["pfad"]: v["grund"] for v in d.get("entfernt", {}).values()}
ar = unreal.AssetRegistryHelpers.get_asset_registry()
CLS = {"AnimSequence": "Sequenz", "AnimMontage": "Montage", "BlendSpace": "Mischraum", "BlendSpace1D": "Mischraum", "AimOffsetBlendSpace": "Mischraum"}
HELPER = re.compile(r"^(Manny|Quinn)_\w+_anim$|TPose|T_Pose|^A_test$|_ORIGIN_|_orig$|Pose$", re.I)
GRUND_ORDER = ["Paket weg (S7even)", "Schusswaffen", "Doppelte", "Mischraum", "Montage", "kleines Paket weggelassen", "Hilfsdatei", "ohne Modell", "sonst"]
POSES = [("Tod", r"Death|Dead|Dying|Die\b|Unconscious"), ("Treffer", r"Hit|Impact|Knock|Stagger|Evade|Hurt"),
         ("Block/Parieren", r"Block|Parry|Guard|Defend|Counter|Shield"), ("Zaubern", r"Spell|Magic|cast|Fireball|Staff|Mana|Levitat|Ritual|summon|absorb|enchant"),
         ("Zielen/Schießen", r"(?-i:AO)|Aim|Shoot|archery|Bow|Reload|ADS|Pistol|Rifle|Fire"), ("Werfen", r"Throw"),
         ("Angriff", r"Attack|_A[0-9]|Swing|Thrust|Jab|Slash|Combo|Strike|Punch|Kick|Hook|Stab|Cross|Uppercut|Assas|Takedown|Heavy|Light|Regular|Slam|Smash"),
         ("Arbeiten/Benutzen", r"Chop|Mining|Pickaxe|Hatchet|Hammer|Dig|Farm|Harvest|Plant|Water|Fish|Fixing|Interact|PickUp|Pickup|Grab|Pour|Sweep|Grind|Chest|Open|Use|Drink|Eat|Consume|Reading|Push|Carry"),
         ("Springen/Fallen/Landen", r"Jump|Land|Fall|Glide|Vault|Mantle|Climb|Traversal|Hurdle|Ledge|step_over"),
         ("Ducken/Kriechen", r"Crouch|Crawl|Stealth|Sneak|tiptoe|Prone"), ("Sprinten", r"Sprint"),
         ("Ausweichen/Rolle/Rutschen", r"Roll|Dodge|Dash|Slide|sidestep"), ("Drehen/Start/Stopp", r"Turn|Pivot|Start|Stop|_to_|direction_change|Trans"),
         ("Gehen/Laufen", r"Walk|Jog|Run|Strafe|Move|Locomotion|Sneak|Cycle|Loop(?<!Idle_Loop)"), ("Sitzen/Liegen", r"(?<![a-z])Sit|Lay|Lie|Lying|Sleep|Kneel|Squat"),
         ("Reden/Gesten", r"Talk|Convo|Listen|Emote|Wave|Yes|No_|Gesture|Clap|Point|Dance|Shout|Silly|Hello|Laugh"), ("Stehen", r"Idle|Stand|Breath|Wait|Rest")]
POSE_ORDER = ["Stehen", "Gehen/Laufen", "Sprinten", "Drehen/Start/Stopp", "Ducken/Kriechen", "Springen/Fallen/Landen", "Ausweichen/Rolle/Rutschen",
              "Angriff", "Block/Parieren", "Treffer", "Werfen", "Zielen/Schießen", "Zaubern", "Arbeiten/Benutzen", "Sitzen/Liegen", "Reden/Gesten", "Tod", "Sonstiges"]
SMALL = ("/Game/Mannequin/", "/Game/Vendor/Dungeon/", "/Game/ModularGothicFantasyEnvironment/", "/Game/RuinedCrypt/", "/Game/Sketchfab/",
         "/Game/Vendor/ParagonProps/", "/Game/AnimatedWoodenCrateV1/", "/Game/MedievalVillage/", "/Game/Vendor/ROG_Modular_Armor/", "/Game/ROG_Modular_Armor/",
         "/Game/CharacterEmotes/", "/Game/Vendor/PN_WildBerries/", "/Game/Vendor/MedievalGameEnvironment/")


def pose_of(n):
    for p, rx in POSES:
        if re.search(rx, n, re.I):
            return p
    return "Sonstiges"


def pack_of(path):
    parts = path.split("/")
    return "/".join(parts[2:4]) if parts[2] == "Vendor" else parts[2]


rest = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))   # grund -> paket -> pose -> [pfad, klasse]
for cls in CLS:
    for ad in ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", cls), True):
        path = str(ad.package_name)
        if not path.startswith("/Game/") or path.startswith(("/Game/Sichtung/", "/Game/Spike/")) or path in on_map:
            continue
        name = path.split("/")[-1]
        if path in removed:
            grund = removed[path]
        elif CLS[cls] != "Sequenz":
            grund = CLS[cls]
        elif path.startswith(SMALL):
            grund = "kleines Paket weggelassen"
        elif HELPER.search(name):
            grund = "Hilfsdatei"
        else:
            grund = "ohne Modell"   # Rest der Karten-Liste: Sequenzen ohne Modell (sichtung_karte "fehlt")
        rest[grund][pack_of(path)][pose_of(name)].append((path, CLS[cls]))

mesh_cache = {}


def mesh_for(anim):
    skel = anim.get_editor_property("skeleton")
    if skel is None:
        return None
    sp = skel.get_path_name()
    if sp not in mesh_cache:
        m = None
        flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "SkeletalMesh")], recursive_classes=True)
        for a in ar.get_assets(flt):
            tag = str(a.get_tag_value("Skeleton") or "")
            if skel.get_name() in tag and skel.get_outermost().get_name() in tag:
                m = a.get_asset()
                break
        mesh_cache[sp] = m
    return mesh_cache[sp]


les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MAP = "/Game/Sichtung/L_Sichtung_5_Rest"
if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
else:
    les.new_level(MAP)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Karte_"):
        eas.destroy_actor(a)
floor = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, 0, 0))
floor.set_actor_label("Karte_Boden")
eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-50, yaw=40)).set_actor_label("Karte_Licht")
eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600)).set_actor_label("Karte_Himmel")


def sign(text, loc, size, label):
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, loc, unreal.Rotator(roll=0, pitch=0, yaw=180))
    t.set_actor_label(label)
    tc = t.text_render
    tc.set_editor_property("text", text)
    tc.set_editor_property("world_size", size)
    tc.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_LEFT)


STEP, ROW, GAP, MAXCOL = 220.0, 420.0, 900.0, 40
nr = max(int(k) for k in d["index"]) if d["index"] else 0
out, x0, figs = {}, 0.0, 0
total = sum(len(v) for g in rest.values() for p in g.values() for v in p.values())
with unreal.ScopedSlowTask(total, "Sichtungs-Karte 5 Rest") as task:
    for grund in GRUND_ORDER:
        if grund not in rest:
            continue
        n_g = sum(len(v) for p in rest[grund].values() for v in p.values())
        sign(f"GRUND: {grund} · {n_g}", unreal.Vector(x0 - 700, -400, 60), 220.0, f"Karte_Grund_{grund}")
        x0 += 600
        for pack in sorted(rest[grund], key=str.lower):
            sign(pack, unreal.Vector(x0 - 350, -400, 40), 140.0, f"Karte_Paket_{grund}_{pack}")
            row = 0
            for pose in POSE_ORDER:
                items = sorted(rest[grund][pack].get(pose, []), key=lambda t: t[0].split("/")[-1].lower())
                if not items:
                    continue
                sign(f"{POSE_ORDER.index(pose) + 1}. {pose} · {len(items)}", unreal.Vector(x0 + row * ROW, -400, 120), 40.0, f"Karte_Pose_{grund}_{pack}_{pose}")
                for chunk in range(0, len(items), MAXCOL):
                    x = x0 + (row + chunk // MAXCOL) * ROW
                    for j, (path, kind) in enumerate(items[chunk:chunk + MAXCOL]):
                        task.enter_progress_frame(1)
                        nr += 1
                        name = path.split("/")[-1]
                        y = j * STEP
                        anim = unreal.load_asset(path)
                        mesh = mesh_for(anim) if isinstance(anim, unreal.AnimationAsset) else None
                        label = f"{nr}\n{name}" + (f"\n[{kind}]" if kind != "Sequenz" else "")
                        if mesh:
                            act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(x, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=180))
                            act.set_actor_label(f"Karte_{nr:04d}")
                            comp = act.skeletal_mesh_component
                            comp.set_editor_property("skeletal_mesh_asset", mesh)
                            comp.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
                            comp.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True, saved_play_rate=1.0))
                            comp.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED)
                            comp.set_editor_property("cast_shadow", False)
                            figs += 1
                        else:
                            label += "\n(kein Modell)"
                        sign(label, unreal.Vector(x, y - 60, 215 if mesh else 40), 9.0, f"Karte_{nr:04d}_Schild")
                        out[str(nr)] = {"grund": grund, "paket": pack, "pose": pose, "name": name, "pfad": path, "art": kind, "modell": bool(mesh)}
                row += -(-len(items) // MAXCOL)
            x0 += row * ROW + GAP
        x0 += GAP
floor.set_actor_scale3d(unreal.Vector(x0 / 100.0 + 20, MAXCOL * STEP / 100.0 + 20, 1))
floor.set_actor_location(unreal.Vector(x0 / 2 - 400, MAXCOL * STEP / 2 - 400, 0), False, False)
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(
    unreal.Vector(-1500, 1500, 700), unreal.Rotator(roll=0, pitch=-20, yaw=20))
unreal.EditorLoadingAndSavingUtils.save_current_level()
d["rest"] = out
json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False)
per = collections.Counter(v["grund"] for v in out.values())
print(f"{TAG} {len(out)} Einträge ({figs} Figuren, {len(out) - figs} nur Schild) -> {MAP}: " + ", ".join(f"{g} {per[g]}" for g in GRUND_ORDER if per[g]))
