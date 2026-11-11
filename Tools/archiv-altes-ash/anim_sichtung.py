"""Sichtungsliste fürs Animations-Kapitel (S7even 11.10.: „jede einzelne Animation angehen“, nichts vergessen).
Feste Plätze je Haltung (Wunschliste: Ruhehaltung, Laufen, Angriffe, Block, Treffer, Ziehen/Wegstecken …), je Platz die
aktuelle(n) Ash-Animation(en) und alle Kandidaten aus den Quellen. Jede Quell-Animation landet in mindestens einem Platz
oder im Topf „nicht zugeordnet“ (eigene Prüfung am Ende: nichts fehlt).
Eingaben: Ash/Saved/anim_inventory/liste.json (anim_inventory*.py), AshLager/Saved/anim_sources.json (lager_anim_sources.py)
Ausgabe:  Ash/Saved/anim_inventory/sichtung.json      Aufruf: python Tools/anim_sichtung.py"""
import collections
import io
import sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import json
import re


def rx(p, t):
    return re.search(p, t, re.I)

INV = "G:/Game/Ash/Saved/anim_inventory/"
cur = [o for o in json.load(open(INV + "liste.json", encoding="utf-8")) if o["who"].startswith("Spieler") and o["st"] != "rest"]
src_raw = json.load(open("G:/AshLager/AshLager/Saved/anim_sources.json", encoding="utf-8"))
PACKNAME = {"/Game/Vendor/Animations": "GASP", "/Game/SpearAnimationsV2": "Mega Spear", "/Game/Vendor/QuaterniusUAL": "Quaternius",
            "/Game/Vendor/FlexibleCombatSystem": "Flexible Combat", "/Game/Vendor/CloseCombatAnimSet": "Close Combat",
            "/Game/CombatMagicAnims": "Combat Magic", "/Game/Vendor/Motifect_Locomotion": "Motifect Locomotion",
            "/Game/Vendor/Motifect_Magic": "Motifect Magic", "/Game/Vendor/Fantasy_Pack": "Fantasy Characters", "/Game/Bitpart-Medieval": "Bitpart",
            "/Game/RamsterZ_FreeAnims_Volume1": "RamsterZ", "/Game/MCO_Mocap_Basics": "MCO Mocap", "/Game/FreeAnimsMixPack": "Free Anims Mix",
            "/Game/RIGIPOFreeAnims": "RIGIPO", "/Game/Vendor/AnimalVarietyPack": "Animal Variety", "/Game/Vendor/QuadrapedCreatures": "Quadraped Creatures",
            "/Game/Vendor/ArcherySystem": "Third Person Archery", "/Game/Vendor/ActorCore_Sample_Motions": "ActorCore",
            "/Game/Vendor/CharacterEmotes": "Character Emotes", "/Game/Vendor/DeadBodies_Poses_nikoff": "Dead Bodies Poses",
            "/Game/Vendor/DynamicFalling": "Dynamic Falling", "/Game/Vendor/Free_Crawl_Animation": "Free Crawl",
            "/Game/Vendor/OpenWorldLocomotion": "Open World Locomotion (❓)", "/Game/Vendor/ArcherAnimsetPro": "Archer Animset Pro (❓)",
            "/Game/Vendor/Bow_MocapAnimPack": "Bow MocapAnimPack (❓)", "/Game/Vendor/OrcaGamesFullAnimBundle": "Orca Games Bundle (❓)",
            "/Game/Vendor/OpenWorldAnimset": "Open World Animset (❓)"}
# Hilfsdateien ohne Bewegungswert (Posen-Knochen von Manny/Quinn, T-Posen, Testdateien) und reine Kulissen-Pakete
HELPER = re.compile(r"^(Manny|Quinn)_\w+_anim$|TPose|T_Pose|^A_test$|_ORIGIN_|_orig$|Pose$")
SKIP_PACKS = {"/Game/Mannequin", "/Game/Vendor/Dungeon", "/Game/ModularGothicFantasyEnvironment", "/Game/RuinedCrypt", "/Game/Sketchfab",
              "/Game/Vendor/ParagonProps", "/Game/AnimatedWoodenCrateV1", "/Game/CharacterEmotes", "/Game/Sichtung", "/Game/MedievalVillage", "/Game/Vendor/ROG_Modular_Armor", "/Game/ROG_Modular_Armor"}
KARTE = json.load(open("G:/AshLager/AshLager/Saved/sichtung_karte.json", encoding="utf-8"))
NR = {(v["paket"], v["name"]): int(k) for k, v in KARTE["index"].items()}
WEG = {(v["paket"], v["name"]) for v in KARTE.get("entfernt", {}).values()}
src = []
for key, v in src_raw.items():
    if key in SKIP_PACKS:
        continue
    for n in v["names"]:
        pk = PACKNAME.get(key, key.split("/")[-1])
        if (pk, n.split("/")[-1]) in WEG:
            continue
        src.append({"pack": pk, "n": n.split("/")[-1], "dir": "/".join(n.split("/")[:-1])})

# ---- Haltungen: (Name, Regex aktuelle Ash-Animation, Regex Quell-Animation, Platz-Arten)
WEAPON_SLOTS = ["Stehen", "Gehen/Laufen", "Sprinten", "Springen/Landen", "Angriffe", "Schwerer Angriff", "Block", "Block-Treffer",
                "Treffer", "Ziehen/Wegstecken", "Tod"]
H = [
    ("Hände (unbewaffnet)", r"Combat_Hands", r"Fist|H2H|Ninja|Punch|Melee_Hook|Kick|Jab|Cross|Uppercut|Hook", WEAPON_SLOTS),
    ("Messer/Dolch", r"(?!x)x", r"Knife|Dagger", WEAPON_SLOTS + ["Meucheln"]),
    ("Schwert (einhändig)", r"_OH_|_Sword_|_Combat_MH", r"Sword|1HM|Fencing|Warrior_(Attack|Get_Hit|Idle|Run|Walk|Take_Weapon)|magic_sword", WEAPON_SLOTS),
    ("Axt als Waffe", r"Polearm", r"Axe(?!.*Hatchet)", WEAPON_SLOTS),
    ("Speer", r"Spear", r"^A_(1H|2H)|Spear", WEAPON_SLOTS + ["Ducken", "Werfen"]),
    ("Beidhändig (P1)", r"(?!x)x", r"DualWield", WEAPON_SLOTS),
    ("Schild (P1)", r"(?!x)x", r"Shield", ["Stehen", "Gehen/Laufen", "Block", "Schildschlag"]),
    ("Zweihänder", r"_TH_|TwoHanded", r"^2H_|TwoHand|Greatsword", WEAPON_SLOTS + ["Parieren"]),
    ("Bogen", r"Bow", r"Bow|archery|Archer", ["Stehen", "Gehen/Laufen", "Sprinten", "Springen/Landen", "Pfeil anlegen/spannen",
                                             "Zielen (Blickrichtung)", "Loslassen/Schuss", "Treffer", "Ziehen/Wegstecken"]),
    ("Werkzeug: Beil/Baum fällen", r"Hatchet|Tools_|_Tool_", r"Hatchet|TreeChopping|Chop", ["Stehen", "Gehen/Laufen", "Sprinten", "Springen/Landen", "Arbeiten (Treffer)", "Arbeiten (daneben)", "Werfen"]),
    ("Werkzeug: Spitzhacke", r"Pickaxe", r"Pickaxe|Mining|Mine_", ["Arbeiten (Treffer)", "Arbeiten (daneben)"]),
    ("Werkzeug: Hammer/Bauen", r"Mallet|Blueprint|Reading", r"Hammer|Mallet|Fixing|Build|Blacksmith", ["Stehen", "Gehen/Laufen", "Sprinten", "Springen/Landen", "Arbeiten (Treffer)", "Bauplan lesen"]),
    ("Stein", r"Stone", r"Stone|OverhandThrow", ["Stehen", "Gehen/Laufen", "Sprinten", "Springen/Landen", "Arbeiten (Treffer)", "Arbeiten (daneben)", "Werfen"]),
    ("Schaufel", r"Sho(w|v)el", r"Shovel|Dig", ["Stehen", "Gehen/Laufen", "Sprinten", "Springen/Landen", "Arbeiten (Treffer)", "Arbeiten (daneben)", "Werfen"]),
    ("Fackel/Laterne", r"Torch", r"Torch|Lantern", ["Stehen", "Gehen/Laufen", "Sprinten", "Springen/Landen", "Angriffe", "Treffer", "Werfen", "Zielen (Blickrichtung)"]),
    ("Magie", r"Magic", r"Spell|Magic|cast_|Cast|Staff|Fireball|Levitat|Ritual|Mana|absorb|enchant|summon|Ascension|Revelation|Prayer",
     ["Stehen", "Gehen/Laufen", "Sprinten", "Springen/Landen", "Zaubern", "Schutz/Abwehr", "Treffer"]),
    ("Angel", r"FishingRod", r"Fish", ["Stehen", "Gehen/Laufen", "Sprinten", "Springen/Landen", "Auswerfen", "Warten (Angel im Wasser)", "Fang einholen"]),
    ("Gießkanne (Farming)", r"WaterCan|WateringCan", r"Watering|WaterCan", ["Stehen", "Gehen/Laufen", "Sprinten", "Springen/Landen", "Gießen", "Zielen (Blickrichtung)", "Treffer"]),
]
SLOT_RX = {
    "Stehen": r"Idle|Breath|Stand(?!Up|ard)|Wait",
    "Gehen/Laufen": r"Jog|Walk|Run(?!.*Hit)|Strafe|IdleRun",
    "Sprinten": r"Sprint",
    "Springen/Landen": r"Jump|Land|Fall",
    "Angriffe": r"_A[0-9]|Attack|Swing|Thrust|Jab|Slash|Combo|Strike|Punch|Kick|Hook|Light|Regular|Stab|Cross|Uppercut|Cut",
    "Schwerer Angriff": r"Heavy|Power|Aerial|GroundPound|Overhead|Spin|Smash|Slam",
    "Block": r"Block(?!.*(Hit|Impact))|Guard|Defend|Shield_OneShot",
    "Block-Treffer": r"Block.*(Hit|Impact)|BlockImpact",
    "Treffer": r"Hit(?!.*Block)|Impact|Get_Hit|Knock|Stagger|Evade",
    "Ziehen/Wegstecken": r"Draw(?!.*archery)|Sheath|Equip|Enter|Exit|Take_Weapon|_to_",
    "Tod": r"Death|Dead|Dying|Die",
    "Meucheln": r"Stealth|Assas|Kidney|Takedown",
    "Werfen": r"Throw",
    "Parieren": r"Parry|Counter",
    "Pfeil anlegen/spannen": r"Shoot_Start|Nock|nock|Charge|Draw|Shoot_Cycle",
    "Zielen (Blickrichtung)": r"(?-i:AO)|Aim",
    "Loslassen/Schuss": r"Shoot(?!_Start|_Cycle)|Release|Fire|rapid",
    "Arbeiten (Treffer)": r"Hit|Chop|Mining(?!_Miss)|Fixing|Hammer|Mallet|Dig|Build",
    "Arbeiten (daneben)": r"Miss",
    "Bauplan lesen": r"Reading|Blueprint_Idle",
    "Zaubern": r"Magic_(Create|Heal|Fire|Breath|Shield|MagicShield|Teleport|Ultimate)|Spell|cast|Cast|Fireball|Blast|Shot|Strike|Levitat|Ritual|absorb|enchant|summon|Prayer|Ascension|Revelation|Mana",
    "Auswerfen": r"Start|Cast",
    "Fang einholen": r"End|Catch|Reel",
    "Gießen": r"Watering",
    "Schutz/Abwehr": r"Defend|Shield",
    "Warten (Angel im Wasser)": r"Cycle",
    "Ducken": r"Crouch",
    "Schildschlag": r"Bash|OneShot|Dash",
}
# Allgemeine Plätze (ohne Gegenstand): Bewegung und Aktionen
GENERAL = [
    ("Bewegung", "Stehen (mit Variationen)", r"^A_Jess_Idle_MH$|Blueprint_Idle_MH$", r"Idle|Stand_Relaxed|idle_|Attitude"),
    ("Bewegung", "Gehen", r"Walk|BS_Jess_IdleRun_Common", r"(?<!Crouch)Walk|walk_"),
    ("Bewegung", "Joggen/Laufen", r"Jog(?!.*(Combat|Bow|Torch|Show|Stone|Magic|Blueprint))|BS_Jess_IdleRun_Common", r"Jog|Run(?!.*Hit)|run_"),
    ("Bewegung", "Sprinten", r"^A_Jess_Sprint", r"Sprint|sprint"),
    ("Bewegung", "Start/Stopp", r"(?!x)x", r"Start(?!.*(Spell|Fish|Shoot))|Stop|_to_Stand|stop_|start_"),
    ("Bewegung", "Drehen auf der Stelle / Richtungswechsel", r"(?!x)x", r"Turn|Pivot|turn_|direction_change"),
    ("Bewegung", "Ducken/Schleichen", r"Crouch", r"Crouch|crouch|Stealth|tiptoe"),
    ("Bewegung", "Springen", r"^A_Jess_Jump|Jump_Default", r"Jump|jump"),
    ("Bewegung", "Landen (hart/weich, Abrollen)", r"Landing", r"Land|land_|roll"),
    ("Bewegung", "Fallen", r"Fall", r"Fall|stumble"),
    ("Bewegung", "Ausweichen/Rolle", r"Roll|Dodge", r"Roll|Dodge|dodge|Evade|sidestep|dash|Dash"),
    ("Bewegung", "Schwimmen", r"Swim(?!.*Death)", r"Swim"),
    ("Bewegung", "Tauchen", r"(?!x)x", r"Dive|Underwater"),
    ("Bewegung", "Klettern/über Hindernis", r"(?!x)x", r"Climb|climb|Vault|vault|Mantle|Traversal|Hurdle|step_over|Ledge"),
    ("Bewegung", "Kriechen", r"(?!x)x", r"Crawl|crawl"),
    ("Bewegung", "Rutschen", r"(?!x)x", r"Slide"),
    ("Bewegung", "Zielhaltung ohne Gegenstand (Blickrichtung)", r"AO_Jess_Base|A_Jess_AO_", r"AimOffset|LookAt"),
    ("Aktionen", "Essen", r"Eat", r"Eat|Consume"),
    ("Aktionen", "Trinken (Flasche)", r"Drink", r"Drink|Consume"),
    ("Aktionen", "Trinken am Ufer (knien, schöpfen)", r"(?!x)x", r"Kneel|Fixing_Kneeling"),
    ("Aktionen", "Hinlegen / Schlafen", r"Sleep_Start|Sleep_Cycle|Logout", r"(?<![a-z])(Lay|Lie)|Sleep"),
    ("Aktionen", "Aufstehen", r"Sleep_End|Login", r"LayToIdle|GetUp|Get_Up|StandUp|rise"),
    ("Aktionen", "Liegen am Boden (Tod/7e)", r"(?!x)x", r"(?<![a-z])(Lay|Lying)|Unconscious|Dying_Idle"),
    ("Aktionen", "Aufheben", r"(?!x)x", r"PickUp|Pickup|Grab|Reaching"),
    ("Aktionen", "Truhe öffnen / benutzen", r"(?!x)x", r"Chest|Interact|Open"),
    ("Aktionen", "Tragen", r"(?!x)x", r"Carry|carry"),
    ("Aktionen", "Säen / Ernten", r"(?!x)x", r"Farm|Harvest|Plant"),
    ("Aktionen", "Sitzen", r"(?!x)x", r"(?<![a-z])Sit"),
    ("Aktionen", "Meucheln (von hinten)", r"(?!x)x", r"Assas|Stealth_|SneakNeckBreak|Takedown|Kidney"),
    ("Aktionen", "Reden", r"Talk", r"Talk|Convo|Listening"),
    ("Aktionen", "Gesten (Grüßen, Zeigen, Klatschen, Witz)", r"Emotion_(Hello|FingerPoint|Clap|BB)", r"Emote|Wave|Yes|No_|FoldArms|Point|Clap|Silly|Gesture|Shout"),
    ("Aktionen", "Tanzen", r"Dance", r"Danc"),
    ("Aktionen", "Treffer-Reaktion (vorne/hinten/links/rechts)", r"Ninja.*Hit", r"Hit|Impact"),
    ("Aktionen", "Tod", r"OH_Death", r"Death|Dead|Dying"),
    ("Aktionen", "Tod im Wasser", r"Swim_Death", r"(?!x)x"),
    ("Aktionen", "Schieben", r"(?!x)x", r"Push"),
    ("Aktionen", "Reiten (Pferd)", r"(?!x)x", r"horse"),
]

places = []
used_src, used_cur = collections.Counter(), set()


def add(haltung, platz, cur_rx, src_rx, cur_filter=None, src_filter=None):
    cs = [o["n"] for o in cur if (cur_filter is None or rx(cur_filter, o["n"])) and rx(cur_rx, o["n"])]
    ks = [s for s in src if not HELPER.search(s["n"]) and s["pack"] != "GASP" and (src_filter is None or rx(src_filter, s["n"])) and rx(src_rx, s["n"])]
    for c in cs:
        used_cur.add(c)
    for k in ks:
        used_src[(k["pack"], k["n"])] += 1
    pid = re.sub(r"\W+", "-", f"{haltung}-{platz}".lower()).strip("-")
    places.append({"id": pid, "h": haltung, "p": platz, "cur": sorted(cs), "cand": [[k["pack"], k["n"], NR.get((k["pack"], k["n"]))] for k in sorted(ks, key=lambda x: (x["pack"], x["n"]))]})


for haltung, cur_h, src_h, slots in H:
    for s in slots:
        add(haltung, s, SLOT_RX[s], SLOT_RX[s], cur_h, src_h)
for haltung, platz, cur_rx, src_rx in GENERAL:
    # allgemeine Plätze: keine Waffen-/Werkzeug-Animationen als aktuell oder Kandidat
    weapon = r"Combat_|Bow|Torch|Sho(w|v)el|DualWield|Shield|Stone|Magic|FishingRod|WaterCan|Hatchet|Pickaxe|Mallet|Tools_|Spear|Sword|^2H_|^A_(1H|2H)|Axe|Staff|Pistol|Rifle"
    cs = [o["n"] for o in cur if rx(cur_rx, o["n"]) and not rx(weapon, o["n"])]
    ks = [s for s in src if not HELPER.search(s["n"]) and s["pack"] != "GASP" and rx(src_rx, s["n"]) and not rx(weapon, s["n"])]
    if haltung == "Bewegung" and platz not in ("Tauchen", "Zielhaltung ohne Gegenstand (Blickrichtung)"):
        ks = [{"pack": "GASP", "n": "Motion-Matching-Satz (Probe läuft)"}] + ks
    for c in cs:
        used_cur.add(c)
    for k in ks:
        used_src[(k["pack"], k["n"])] += 1
    pid = re.sub(r"\W+", "-", f"{haltung}-{platz}".lower()).strip("-")
    places.append({"id": pid, "h": haltung, "p": platz, "cur": sorted(cs), "cand": [[k["pack"], k["n"], NR.get((k["pack"], k["n"]))] for k in ks]})

# Topf: was in keinem Platz vorkommt (GASP-Dateien gehören als Datenbank zum Bewegungs-Satz; Tiere = eigener Topf)
rest = collections.defaultdict(list)
animals = {"Animal Variety", "Quadraped Creatures"}
gasp_n = 0
for s in src:
    if HELPER.search(s["n"]):
        continue
    if s["pack"] == "GASP":
        gasp_n += 1
        continue
    if (s["pack"], s["n"]) in used_src:
        continue
    grp = s["pack"] + (" · " + s["dir"].split("/")[0] if s["pack"] in animals and s["dir"] else "")
    nr = NR.get((s["pack"], s["n"]))
    rest[grp].append(f'{s["n"]} · Nr. {nr}' if nr else s["n"])
cur_rest = sorted(o["n"] for o in cur if o["n"] not in used_cur)
if cur_rest:
    rest["Ash aktuell (keinem Platz zugeordnet)"] = cur_rest
out = {"places": places, "rest": {k: sorted(v) for k, v in sorted(rest.items())}, "gasp_files": gasp_n,
       "n_src": sum(1 for s in src if not HELPER.search(s["n"])), "n_cur": len(cur)}
json.dump(out, open(INV + "sichtung.json", "w", encoding="utf-8"), ensure_ascii=False)
print(f"Plätze {len(places)}, aktuelle {len(cur)} (ohne Platz {len(cur_rest)}), Quellen {out['n_src']} "
      f"(in Plätzen {len(used_src)}, GASP-Datenbank {gasp_n}, Topf {sum(len(v) for v in rest.values()) - len(cur_rest)})")
print("leere Plätze:", [p["h"] + "/" + p["p"] for p in places if not p["cur"] and not p["cand"]])
print("Topf:", {k: len(v) for k, v in out["rest"].items()})
