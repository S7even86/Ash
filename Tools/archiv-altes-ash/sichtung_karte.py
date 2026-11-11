"""Sichtungs-Karte (S7even 11.10.): ALLE Animationen eines Projekts auf einer Karte – je Paket ein Feld mit großem Schild,
im Feld Reihen nach Pose (Stehen, Gehen/Laufen, …), jede Figur mit eigenem Modell und Namensschild. Im Editor „Simulieren“
(Alt+S); animiert wird nur, was im Bild ist (Standard-Option der Figuren), damit ~3400 Figuren gehen.
Lager:  ue_remote.py "G:/Game/Tools/sichtung_karte.py" --project AshLager   -> /Game/Sichtung/L_Sichtung_1_GASP ... _4_Tiere
Ash:    ue_remote.py "G:/Game/Tools/sichtung_karte.py ash" --project Ash  -> /Game/Ash/Dev/Spike/Sichtung/L_Sichtung_Ash (Spike/ ist git-ignoriert)
Schwimmen (S7even 15.10.): „sichtung_karte.py schwimmen“ im Lager -> /Game/Sichtung/L_Sichtung_5_Schwimmen, nur Schwimm-Animationen,
        Reihen Ein-/Ausstieg, Tauchen, Treiben, Schwimmen; Nummern S1, S2 … (eigener Index Saved/sichtung_schwimmen.json).
Bogen (S7even 18.10.): „sichtung_karte.py bogen“ im Lager -> /Game/Sichtung/L_Sichtung_6_Bogen, nur die drei Bogen-Pakete (Archer Animset
        Pro nur In-Place, ohne Wurzelweg-Doppel und ohne Animationen des Bogens selbst), Reihen nach Bogen-Bewegung, Nummern B1, B2 …
        (eigener Index Saved/sichtung_bogen.json).
Schwert (S7even 23.10.): „sichtung_karte.py schwert“ im Lager -> /Game/Sichtung/L_Sichtung_11_Schwert, alle Schwert-Clips aller Pakete
        (SCHWERT_QUELLEN, Doppelte raus), Reihen nach Schwert-Handlung, Nummern W1, W2 … (Index Saved/sichtung_schwert.json);
        „schwert probe“ zählt nur die Einsortierung.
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
SCHWIMM = len(sys.argv) > 1 and sys.argv[1] == "schwimmen"
BOGEN = len(sys.argv) > 1 and sys.argv[1] == "bogen"
SCHWERT = len(sys.argv) > 1 and sys.argv[1] == "schwert"
PROBE = len(sys.argv) > 2 and sys.argv[2] == "probe"   # nur Einsortierung zählen, keine Karte
SAVED = unreal.Paths.project_saved_dir()
src = json.load(open(SAVED + "anim_sources.json", encoding="utf-8"))
PACKNAME = {"/Game/Vendor/Animations": "GASP", "/Game/SpearAnimationsV2": "Mega Spear", "/Game/Vendor/QuaterniusUAL": "Quaternius",
            "/Game/Vendor/FlexibleCombatSystem": "Flexible Combat", "/Game/Vendor/CloseCombatAnimSet": "Close Combat",
            "/Game/CombatMagicAnims": "Combat Magic", "/Game/Vendor/Motifect_Locomotion": "Motifect Locomotion",
            "/Game/Vendor/Motifect_Magic": "Motifect Magic", "/Game/Vendor/Fantasy_Pack": "Fantasy Characters", "/Game/Bitpart-Medieval": "Bitpart",
            "/Game/RamsterZ_FreeAnims_Volume1": "RamsterZ", "/Game/MCO_Mocap_Basics": "MCO Mocap", "/Game/FreeAnimsMixPack": "Free Anims Mix",
            "/Game/RIGIPOFreeAnims": "RIGIPO", "/Game/Vendor/AnimalVarietyPack": "Animal Variety", "/Game/Vendor/QuadrapedCreatures": "Quadraped Creatures",
            "/Game/Ash": "Ash heute (MetaHuman)", "/Game/Vendor/GASP": "GASP (in Ash)",
            "/Game/Vendor/ArcherySystem": "Third Person Archery", "/Game/Vendor/ActorCore_Sample_Motions": "ActorCore",
            "/Game/Vendor/CharacterEmotes": "Character Emotes", "/Game/Vendor/DeadBodies_Poses_nikoff": "Dead Bodies Poses",
            "/Game/Vendor/DynamicFalling": "Dynamic Falling", "/Game/Vendor/Free_Crawl_Animation": "Free Crawl",
            "/Game/Vendor/OpenWorldLocomotion": "Open World Locomotion (❓)", "/Game/Vendor/ArcherAnimsetPro": "Archer Animset Pro (❓)",
            "/Game/Vendor/Bow_MocapAnimPack": "Bow MocapAnimPack (❓)", "/Game/Vendor/OrcaGamesFullAnimBundle": "Orca Games Bundle (❓)",
            "/Game/Vendor/OpenWorldAnimset": "Open World Animset (❓)", "/Game/EasySwim": "Easy Swim",
            # 12.10.: ALS V4 (aus Alive_Survive), Animation Starter Pack (Fab), S7evens Alive_Survive-Bewegung (Blend Space)
            "/Game/AdvancedLocomotionV4": "ALS V4", "/Game/AnimStarterPack": "Animation Starter Pack",
            "/Game/0_Alpha": "Alive_Survive (❓ Unarmed)", "/Game/0_Import": "Alive_Survive (❓ OW Locomotion)"}
SKIP = {"/Game/Mannequin", "/Game/Vendor/Dungeon", "/Game/ModularGothicFantasyEnvironment", "/Game/RuinedCrypt", "/Game/Sketchfab",
        "/Game/Vendor/ParagonProps", "/Game/AnimatedWoodenCrateV1", "/Game/MedievalVillage", "/Game/Vendor/ROG_Modular_Armor", "/Game/ROG_Modular_Armor",
        "/Game/EasySurvivalRPG", "/Game/Vendor/PN_WildBerries", "/Game/CharacterEmotes", "/Game/Vendor/MedievalGameEnvironment", "/Game/MetaHumans"}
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

# ---- Filter beim Aufbau (S7even 11.10.): Schusswaffen raus, Doppelte (Variante neben normaler Fassung) raus; Liste wird geschrieben
GUN = re.compile(r"Pistol|Rifle|Gun|_ADS|Shotgun|Grenade|Blunderbuss|Revolver|SMG|Machine|Assault")   # mit Groß-/Kleinschreibung (gUn-Lehre)
VAR = re.compile(r"(_RM(?=[A-Z_])|_Root|_IPC|_IP\b|_IP$|_Loop)")
removed = []   # (paket, pose, name, pfad, grund)
WEG_PAKETE = {"Motifect Magic", "Motifect Locomotion", "Free Crawl", "Character Emotes", "Bitpart"}   # S7even 11.10.: „kann weg“
for pack in [p for p in packs if p in WEG_PAKETE]:
    for pose, paths in packs.pop(pack).items():
        removed += [(pack, pose, x.split("/")[-1], x, "Paket weg (S7even)") for x in paths]
for pack, poses in packs.items():
    names = {p.split("/")[-1] for v in poses.values() for p in v}
    for pose in list(poses):
        keep = []
        for path in poses[pose]:
            n = path.split("/")[-1]
            if GUN.search(n):
                removed.append((pack, pose, n, path, "Schusswaffen"))
                continue
            if pack != "GASP" and VAR.search(n):
                base = re.sub(r"(_Root|_IPC|_IP|_Loop)(?=_|$)", "", re.sub(r"_RM(?=[A-Z_])", "", n))
                if base != n and base in names:
                    removed.append((pack, pose, n, path, "Doppelte"))
                    continue
            keep.append(path)
        poses[pose] = keep

# ---- Schwimm-Karte: nur Schwimm-Animationen, eigene Reihen (Reihenfolge = Priorität beim Einsortieren)
SWIM = re.compile(r"Swim|Tread|Dive|Diving|Underwater|Paddl|Stroke|Drown|Wading|Wade", re.I)
SWIM_POSES = [("Ein-/Ausstieg", r"Enter|Exit|_Out|_In\b|_In_|Jump|Start|Stop|Climb|Get|To_|_to_"), ("Tauchen", r"Dive|Diving|Underwater|Sink|Drown|Vertical|Swim_Up"),
              ("Treiben", r"Idle|Tread|Float"), ("Schwimmen", r".")]
if SCHWIMM:
    for pack in list(packs):
        if pack in {"Animal_pack_ultra", "Animal Variety", "Quadraped Creatures"}:   # Fische/Tiere gehören nicht auf die Menschen-Karte
            del packs[pack]
            continue
        # 15.10.: auch Ordnernamen (Swimming/ bei Open World Locomotion); der Paketname „EasySwim“ allein zählt nicht
        alle = [x for v in packs[pack].values() for x in v if SWIM.search(x.replace("/Game/EasySwim/", "/"))]
        neu = collections.defaultdict(list)
        for x in alle:
            neu[next(pz for pz, rx in SWIM_POSES if re.search(rx, x.split("/")[-1], re.I))].append(x)
        if neu:
            packs[pack] = neu
        else:
            del packs[pack]

# ---- Bogen-Karte: drei Bogen-Pakete, Reihen nach Bogen-Bewegung (S7even 18.10.: auf der Kampf-Karte „voll unübersichtlich“, dort landete
# fast alles unter Zielen/Schießen, weil jeder Name „Bow“ enthält)
BOGEN_PAKETE = {"Archer Animset Pro (❓)", "Bow MocapAnimPack (❓)", "Third Person Archery"}
BOGEN_POSES = ["Stehen", "Gehen", "Laufen", "Sprinten", "Start/Stopp/Drehen", "Zielen/Spannen/Schießen", "Gehen mit Zielen", "Laufen mit Zielen",
               "Start/Stopp/Drehen mit Zielen", "Blickrichtung", "Geduckt", "Geduckt mit Zielen", "Nahkampf", "Ausweichen", "Springen/Fallen",
               "Ziehen/Wegstecken", "Treffer", "Tod", "Sonstiges"]


def bogen_pose(n):
    has = lambda rx: re.search(rx, n, re.I)
    for pose, rx in (("Blickrichtung", r"LookAt|AimOffset|(?-i:AO_)|_AO$"), ("Tod", r"Death|Dead|Dying"),
                     ("Treffer", r"Hit_R|Hit_L|Hit_F|Hit_B|_Hit|Reaction|Reatcion|Stun|Stagger|Knock"), ("Nahkampf", r"Melee|Attack|Bash|Kick|Punch"),
                     ("Ziehen/Wegstecken", r"Equip|Holster|Sheath|TakeUp|Take_Up|PutAway|Put_Away|TakeHide|Hide"), ("Ausweichen", r"Dodge|Roll|Evade|Dash"),
                     ("Springen/Fallen", r"Jump|Fall|Land")):
        if has(rx):
            return pose
    zielt = has(r"Aim|Pull|Shoot|Draw|Release|Fire|Charge|Nock")
    if has(r"Crouch|(^|_)Cr_|Sneak"):
        return "Geduckt mit Zielen" if zielt else "Geduckt"
    if has(r"Sprint"):
        return "Sprinten"
    if has(r"Turn|Trun|Rotate|Start|Stop|Pivot|_2_|_to_"):
        return "Start/Stopp/Drehen mit Zielen" if zielt else "Start/Stopp/Drehen"
    if has(r"Walk"):
        return "Gehen mit Zielen" if zielt else "Gehen"
    if has(r"Run|Jog|Strafe|Locomotion|Move"):
        return "Laufen mit Zielen" if zielt else "Laufen"
    if zielt:
        return "Zielen/Spannen/Schießen"
    if has(r"Idle|Stand|Patrol|Breath|Wait"):
        return "Stehen"
    return "Sonstiges"


if BOGEN:
    for pack in list(packs):
        if pack not in BOGEN_PAKETE:
            del packs[pack]
            continue
        neu = collections.defaultdict(list)
        for x in [x for v in packs[pack].values() for x in v]:
            if "/ArcherAnimsetPro/Animations/RootMotion/" in x or "/ArcherAnimsetPro/Animations/Bow/" in x or "/ArcherySystem/Bow/" in x:
                continue   # Wurzelweg-Doppel der In-Place-Fassungen, Animationen des Bogens selbst
            neu["Blickrichtung" if "AimOffset" in x else bogen_pose(x.split("/")[-1])].append(x)   # Bow_AimOffsets/St/Bow_St_Aim_* sind Blickrichtungs-Posen
        packs[pack] = neu

# ---- Schwert-Karte (S7even 23.10.: „map im lager mit allen schwert anims, sortiert … aber mit allen schwert anims“): alle Schwert-Clips
# aller Lager-Pakete direkt aus dem Asset-Verzeichnis (9CG steht nicht in anim_sources.json). Reine Schwert-Pakete ganz, gemischte Pakete
# nur Schwert-Clips. Doppelte wie immer raus: 9CG nur Sequence2 (UE5-Manny; Sequence1 = gleiche Bewegung am UE4-Skelett) ohne die
# Root-Motion-Kopien (_RM-Ordner), Kubold nur InPlace, Open World Locomotion nur UE5. Nicht dabei: Speer-„1H“, Zentaur, ALS-Pistole,
# Bitpart/Motifect (S7even 11.10. weg). Reihen nach Schwert-Handlung, Nummern W1, W2 … (Index Saved/sichtung_schwert.json).
SCHWERT_QUELLEN = [   # (Name, Ordner, Pfad-Filter oder None = alles, ausgeschlossene Pfad-Teile)
    ("9CG Sword Animation Pack", "/Game/Vendor/SwordAnimations9CG/Animations/Sequence2", None, ["_RM/"]),
    ("Essential Sword & Shield (❓)", "/Game/Vendor/EssentialSwordShieldAnimationPack", None, []),
    ("Sword Animset Pro (❓ Kubold)", "/Game/Vendor/SwordAnimsetPro", None, ["/RootMotion/"]),
    ("SnS Animset Pro (❓ Kubold)", "/Game/Vendor/SnSAnimsetPro", None, ["/RootMotion/"]),
    ("Flexible Combat", "/Game/Vendor/FlexibleCombatSystem/Animations", r"/(Dual-Wield|OneHandShield|TwoHanded|Assassinations)/", []),
    ("Simple Survival", "/Game/Vendor/SimpleSurvivalAnimationPack", r"1H", []),
    ("Open World Locomotion (❓)", "/Game/Vendor/OpenWorldLocomotion/Animations/UE5_Skeleton", r"Sword", []),
    ("Quaternius", "/Game/Vendor/QuaterniusUAL", r"Sword", []),
    ("Modern RPG", "/Game/Vendor/ModernRPG", r"Sword", []),
    ("RamsterZ", "/Game/RamsterZ_FreeAnims_Volume1", r"1HM", []),
    ("Free Anims Mix", "/Game/FreeAnimsMixPack", r"Sword", []),
    ("Free 100 Animations", "/Game/Vendor/Free100Animations", r"Blade|Sword", [])]
SCHWERT_POSES = ["Stehen", "Ziehen/Wegstecken", "Gehen", "Gehen in Kampfhaltung", "Laufen", "Laufen in Kampfhaltung", "Sprinten",
                 "Start/Stopp", "Drehen", "Geduckt", "Leichte Angriffe/Kombos", "Schwere Angriffe/Aufladen", "Lauf-/Sprung-/Luftangriffe",
                 "Block", "Bewegen im Block", "Parade/Konter", "Hinrichtung/Schleich-Angriff", "Opfer (Hinrichtung)", "Ausweichen/Rolle",
                 "Springen/Fallen/Klettern", "Treffer/Niederschlag/Aufstehen", "Tod", "Blickrichtung", "Gesten/Benutzen", "Sonstiges"]


def schwert_pose(pfad):
    n = pfad.split("/")[-1]
    has = lambda rx, s=n: re.search(rx, s, re.I)
    for pose, rx in (("Blickrichtung", r"AimOffset|(?-i:AO_)|_AO$|LookAt|_Look[A-Z]*_Add|Blade_(Centered|High|Low)|^Sword1h_[LRC]C$"),
                     ("Opfer (Hinrichtung)", r"Execution_Target|Victim|_Target"),
                     ("Tod", r"Death|Dead|Dying|_Die"), ("Hinrichtung/Schleich-Angriff", r"Execut|Assas|Takedown|Finisher|Stealth_?Attack|Backstab"),
                     ("Gesten/Benutzen", r"Taunt|Victory|Vicotry|Defeat|Surrender|Kneel|Pick_?Up|Potion|(^|_)Eat|Heal|Interaction|Throw|Prepare|BeltAdjust|Inspect|Sharpen|swordplay"),
                     ("Treffer/Niederschlag/Aufstehen", r"(?<!Block_)Hit(?!_Break)|Hurt|Knock|Get_?Up|Stagger|Stun|Impact|Flinch|Reaction"),
                     ("Parade/Konter", r"Parry|Counter|Riposte"), ("Ausweichen/Rolle", r"Dodge|Dodgle|Roll|Evade|Dash(?!_Air_Attack)|Sidestep|Skip_|Piruette"),
                     ("Ziehen/Wegstecken", r"Equip|Unequip|Sheath|Unsheath|Draw|Holster|PutAway|Put_Away|PullOut|Relaxed2Combat|(Lower|Rise)Weapons|Idle_To_Idle_Combat|Idle_Combat_To_Idle|_to_(Walk|Run)_Combat|Combat_to_(Walk|Run)"),
                     ("Start/Stopp", r"Brake")):
        if has(rx):
            return pose
    angriff = has(r"Attack|(?<!Walk_)Combo|Regular|Slash|Swing|Strike|Stab|Thrust|Cut|Chop|Kick|Bash|Hack|Lunge|_A[0-9]|Light|Heavy|Power|Charge|Smash")
    if angriff:
        if has(r"Run|Sprint|Jump|Air|Dash|Leap|Up_"):
            return "Lauf-/Sprung-/Luftangriffe"
        if has(r"Power|Heavy|Charge|Strong|Smash"):
            return "Schwere Angriffe/Aufladen"
        return "Leichte Angriffe/Kombos"
    if has(r"Block|Guard|Defend|Shield_?Up"):
        return "Bewegen im Block" if has(r"Walk|Run|Strafe|Move|Turn") else "Block"
    if has(r"Jump|Fall|Land|Climb"):
        return "Springen/Fallen/Klettern"
    if has(r"Crouch|(^|_)Cr_|Sneak"):
        return "Geduckt"
    if has(r"Turn|Rotate|Pivot"):
        return "Drehen"
    if has(r"Start|Stop|_2_|_to_"):
        return "Start/Stopp"
    kampf = has(r"Combat|Battle|Ready|Fight") or has(r"/02_Walk_Combat/|/02_Run_Combat/", pfad)
    if has(r"Sprint|Fast"):
        return "Sprinten"
    if has(r"Walk"):
        return "Gehen in Kampfhaltung" if kampf else "Gehen"
    if has(r"Run|Jog|Strafe|Locomotion|Move"):
        return "Laufen in Kampfhaltung" if kampf else "Laufen"
    if has(r"Idle|Stand(?!ard)|Breath|Wait|Rest|Pose"):   # 23.10.: Quaternius „StandardSword_Regular_*“ sind Hiebe
        return "Stehen"
    return "Sonstiges"


if SCHWERT:
    packs = collections.OrderedDict()
    klassen = [unreal.TopLevelAssetPath("/Script/Engine", "AnimSequence")]
    for name, ordner, filt, weg in SCHWERT_QUELLEN:
        flt = unreal.ARFilter(class_paths=klassen, recursive_classes=True, package_paths=[ordner], recursive_paths=True)
        neu = collections.defaultdict(list)
        for ad in unreal.AssetRegistryHelpers.get_asset_registry().get_assets(flt):
            p = str(ad.package_name)
            if any(w in p for w in weg) or (filt and not re.search(filt, p[len(ordner):], re.I)) or HELPER.search(p.split("/")[-1]):
                continue
            neu[schwert_pose(p[len(ordner):])].append(p)
        if neu:
            packs[name] = neu
    if PROBE:
        for pk, ps in packs.items():
            pa = pk.encode("ascii", "replace").decode()   # Fernausgabe ist cp1252 (das Fragezeichen-Zeichen bricht ab)
            print(TAG, "PROBE", pa, sum(len(v) for v in ps.values()), {k: len(v) for k, v in ps.items()})
            print(TAG, "PROBE-SONST", pa, [x.split("/")[-1] for x in ps.get("Sonstiges", [])][:40])
        raise SystemExit

# ---- Aufteilung in Karten (eine Karte mit allem bräuchte ~28 GB) – Nummern laufen über alle Karten durch
KAMPF = {"Mega Spear", "Archer Animset Pro", "Third Person Archery", "Bow MocapAnimPack", "Flexible Combat", "Close Combat",
         "Fantasy Characters", "Combat Magic", "RamsterZ", "Free Anims Mix"}
TEILE = [("L_Sichtung_1_GASP", lambda p: p.startswith("GASP")),
         ("L_Sichtung_2_Kampf", lambda p: p.split(" (")[0] in KAMPF),
         ("L_Sichtung_4_Tiere", lambda p: p in {"Animal Variety", "Quadraped Creatures"}),
         ("L_Sichtung_3_Bewegung", lambda p: True)]   # alles Übrige
if ASH:
    TEILE = [("L_Sichtung_Ash", lambda p: True)]
if SCHWIMM:
    TEILE = [("L_Sichtung_5_Schwimmen", lambda p: True)]
if BOGEN:
    TEILE = [("L_Sichtung_6_Bogen", lambda p: True)]
if SCHWERT:
    TEILE = [("L_Sichtung_11_Schwert", lambda p: True)]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def sign(text, loc, size, label):
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, loc, unreal.Rotator(roll=0, pitch=0, yaw=180))
    t.set_actor_label(label)
    tc = t.text_render
    tc.set_editor_property("text", text)
    tc.set_editor_property("world_size", size)
    tc.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_LEFT)
    if label.startswith("Karte_Paket_"):   # S7even 15.10.: Paket-Namen in Weiß schlecht lesbar -> blau
        tc.set_editor_property("text_render_color", unreal.Color(r=40, g=110, b=255, a=255))
    return t


STEP, ROW, PACKGAP, MAXCOL = 220.0, 420.0, 900.0, 40
if BOGEN or SCHWERT:   # S7even 18.10.: „nimm dir ruhig mehr Platz“
    STEP, ROW, PACKGAP = 320.0, 650.0, 1600.0
# Feste Reihen-Reihenfolge in JEDEM Paket (S7even 11.10.: „immer die gleiche Reihenfolge Idle … usw.“), leere Reihen bleiben stehen
POSE_ORDER = ["Stehen", "Gehen/Laufen", "Sprinten", "Drehen/Start/Stopp", "Ducken/Kriechen", "Springen/Fallen/Landen",
              "Ausweichen/Rolle/Rutschen", "Angriff", "Block/Parieren", "Treffer", "Werfen", "Zielen/Schießen", "Zaubern",
              "Arbeiten/Benutzen", "Sitzen/Liegen", "Reden/Gesten", "Tod", "Sonstiges"]
if SCHWIMM:
    POSE_ORDER = [pz for pz, _ in SWIM_POSES]
if BOGEN:
    POSE_ORDER = BOGEN_POSES
if SCHWERT:
    POSE_ORDER = SCHWERT_POSES
PRE = "S" if SCHWIMM else "B" if BOGEN else "W" if SCHWERT else ""
index, missing, nr, done_packs = {}, [], 0, set()
for mapname, sel in TEILE:
    my = sorted([(pk, ps) for pk, ps in packs.items() if pk not in done_packs and sel(pk)], key=lambda t: t[0].lower())   # Pakete alphabetisch
    # Bandbreite je Pose = so viele Reihen, wie das größte Paket dieser Karte braucht -> jede Pose liegt in jedem Paket an derselben Stelle
    band = {pose: max(1, max((-(-len(ps.get(pose, [])) // MAXCOL) for _, ps in my), default=1)) for pose in POSE_ORDER}
    if not my:
        continue
    done_packs |= {pk for pk, _ in my}
    MAP = ("/Game/Ash/Dev/Spike/Sichtung/" if ASH else "/Game/Sichtung/") + mapname
    if unreal.EditorAssetLibrary.does_asset_exist(MAP):
        les.load_level(MAP)
    else:
        les.new_level(MAP)
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(("Karte_", "Buehne_")):
            eas.destroy_actor(a)
    floor = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, 0, 0))
    floor.set_actor_label("Karte_Boden")
    eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-50, yaw=40)).set_actor_label("Karte_Licht")
    eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600)).set_actor_label("Karte_Himmel")
    x0, n_map = 0.0, 0
    with unreal.ScopedSlowTask(sum(len(v) for _, pk in my for v in pk.values()), f"Sichtungs-Karte {mapname}") as task:
        for pack, poses in my:
            sign(pack, unreal.Vector(x0 - 350, -400, 40), 160.0, f"Karte_Paket_{pack}")
            row = 0
            for pose in POSE_ORDER:
                items = sorted(poses.get(pose, []), key=lambda p: p.split("/")[-1].lower())
                if not items:
                    continue   # S7even 11.10.: „entferne Platzhalter“ – leere Reihen weg, Reihenfolge bleibt
                sign(f"{POSE_ORDER.index(pose) + 1}. {pose} · {len(items)}", unreal.Vector(x0 + row * ROW, -400, 120), 40.0, f"Karte_Pose_{pack}_{pose}")
                for chunk in range(0, len(items), MAXCOL):
                    x = x0 + (row + chunk // MAXCOL) * ROW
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
                        act.set_actor_label(f"Karte_{PRE}{nr:04d}")
                        comp = act.skeletal_mesh_component
                        comp.set_editor_property("skeletal_mesh_asset", mesh)
                        comp.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
                        comp.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True, saved_play_rate=1.0))
                        comp.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED)
                        comp.set_editor_property("cast_shadow", False)
                        sign(f"{PRE}{nr}\n{name}", unreal.Vector(x, y - 60, 215), 9.0, f"Karte_{PRE}{nr:04d}_Schild")
                        index[nr] = {"paket": pack, "pose": pose, "name": name, "pfad": path, "karte": mapname}
                        n_map += 1
                row += -(-len(items) // MAXCOL)
            x0 += row * ROW + PACKGAP
    floor.set_actor_scale3d(unreal.Vector(x0 / 100.0 + 20, MAXCOL * STEP / 100.0 + 20, 1))
    floor.set_actor_location(unreal.Vector(x0 / 2 - 400, MAXCOL * STEP / 2 - 400, 0), False, False)
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(
        unreal.Vector(-900, 1500, 600), unreal.Rotator(roll=0, pitch=-20, yaw=20))
    unreal.EditorLoadingAndSavingUtils.save_current_level()
    unreal.log_warning(f"{TAG} {mapname}: {n_map} Figuren ({', '.join(pk for pk, _ in my)})")
    unreal.SystemLibrary.collect_garbage()
entf = {str(10000 + i): {"paket": r[0], "pose": r[1], "name": r[2], "pfad": r[3], "grund": r[4]} for i, r in enumerate(removed)}
json.dump({"index": index, "fehlt": missing, "entfernt": entf}, open(SAVED + ("sichtung_schwimmen.json" if SCHWIMM else "sichtung_bogen.json" if BOGEN else "sichtung_schwert.json" if SCHWERT else "sichtung_karte.json"), "w", encoding="utf-8"), ensure_ascii=False)
if not ASH and not SCHWIMM and not BOGEN and not SCHWERT:
    lines = ["# Sichtungs-Karten: entfernte Animationen", "",
             "Nicht auf die Sichtungs-Karten `/Game/Sichtung/L_Sichtung_1…4` gestellt. **Die Dateien selbst liegen weiter im Lager**; gelöscht",
             "wird nur mit S7evens ausdrücklichem Ja. Erzeugt von `Tools/sichtung_karte.py` (Filter beim Aufbau).", ""]
    for g in ("Paket weg (S7even)", "Schusswaffen", "Doppelte"):
        rows = sorted(r for r in removed if r[4] == g)
        lines += [f"## {g} ({len(rows)})", "", "| Paket | Pose | Animation | Pfad |", "|---|---|---|---|"]
        lines += [f"| {r[0]} | {r[1]} | {r[2]} | `{r[3]}` |" for r in rows]
        lines.append("")
    open("G:/Game/docs/reference/animations-sichtung-entfernt.md", "w", encoding="utf-8").write("\n".join(lines))
print(f"{TAG} {len(index)} Figuren, ohne Modell {len(missing)}, gefiltert {len(removed)} "
      f"(Schusswaffen {sum(r[4] == 'Schusswaffen' for r in removed)}, Doppelte {sum(r[4] == 'Doppelte' for r in removed)})")
