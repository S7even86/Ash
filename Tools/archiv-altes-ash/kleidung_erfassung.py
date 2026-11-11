# Kleidung 27.10.: Erfassung ALLER Kleidungs- und Rüstungsteile im AshLager für die neue Sichtungskarte (S7even: „mit allen Rüstungen und
# Kleidungsstücken, sauber sortiert nach Pack und Kleidungsstück sowie Material, dazu Vorschlags-Kombinationen“).
# Liest je Paket die Skelett-Modelle (starre Sketchfab-Stücke als StaticMesh), nimmt je Teil EINE Fassung (ROG liegt für mehrere Skelette vor),
# sortiert Körper/Köpfe/Haare/Waffen aus und teilt ein in Stück (Kopf, Umhang, Schultern, Brust, Robe, Arme, Hände, Gürtel/Zubehör, Hose,
# Beinschutz, Füße, Komplett) und Material (Stoff, Wolle, Leder, Fell, Knochen, Kette, Platte, Gemischt).
# Ausgabe: G:/AshLager/AshLager/Saved/kleidung_erfassung.json (Liste) + Zählung im Log.
# Aufruf (Lager geschlossen): UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript
#   -script="G:/Game/Tools/kleidung_erfassung.py" -unattended -nullrhi
import json
import re

import unreal

eal = unreal.EditorAssetLibrary
AUS = "G:/AshLager/AshLager/Saved/kleidung_erfassung.json"

# Pakete in Kartenreihenfolge. ordner: Wurzeln; nur: Pfad-Regex (Fassung wählen); ohne: Pfad-/Namens-Regex zum Ausschließen
PAKETE = [
    {"key": "rog_ruestung", "pack": "ROG Rüstung & Kleidung (Atlant)", "ordner": ["/Game/Vendor/ROG_Modular_Armor/Armor_Cloth/ROG_Male"]},
    {"key": "rog_roben", "pack": "ROG Roben, Umhänge & Zubehör (Atlant)", "ordner": ["/Game/ROG_Modular_Assets/Accessories_Robes/Characters_ROG_CodeSpartan/ROG_Male"]},
    {"key": "rogue", "pack": "Modular Rogue (Polyphoria, MetaHuman)", "ordner": ["/Game/ModularRogue/CharacterParts_Rogue/Meshes"], "nur": r"/Male/"},
    {"key": "cultist", "pack": "Cultist (Polyphoria, MetaHuman)", "ordner": ["/Game/Cultist/CharacterParts_Cultist/Meshes"]},
    {"key": "paladin", "pack": "Paladin RPG Set (Polyphoria, MetaHuman)", "ordner": ["/Game/Polyphoria/Polyphoria/Paladin"]},
    {"key": "asian", "pack": "Asian Armour (Polyphoria, MetaHuman)", "ordner": ["/Game/Asian_Armour"]},
    {"key": "primitive", "pack": "Primitive Characters (Bugrimov)", "ordner": ["/Game/Primitive_Characters_Pack/Mesh"]},
    {"key": "fantasy", "pack": "Fantasy Characters (Bugrimov)", "ordner": ["/Game/Vendor/Fantasy_Pack"]},
    {"key": "sknight", "pack": "Skeleton Knight Modular (buxoided)", "ordner": ["/Game/SKnight_modular"]},
    {"key": "armorpack", "pack": "Armor Pack 2 (Fantasy RPG)", "ordner": ["/Game/ArmorPack"]},
    {"key": "moore", "pack": "Moore's RPG Template (Platte, MetaHuman-Fassungen)", "ordner": ["/Game/MRPGT/SkeletalMeshes/Humans/Male_D"],
     "ohne": r"(?i)mounted|mntd|/SKM_Plate_Legs_C(_Black|_Green)?$"},
    {"key": "combat", "pack": "Combat Game Sample – Melee (Platte)", "ordner": ["/Game/CombatGameSample/Demo/Meshes/Armor"]},
    {"key": "rpginv", "pack": "RPG Inventory & Interaction (Platte F:)", "ordner": ["/Game/RPG_InventorySystem/Meshes/Skeletal/Armor"]},
    # 28.10.: neu aus dem Download-Ordner (Fab, UE 5.6); je Teil die UE5-Fassung der Einzelteile
    {"key": "warriors", "pack": "Fantasy Warriors Pack (Fab)", "ordner": ["/Game/Warriors_Pack/Mesh"], "nur": r"/Mesh_UE5/Separate/"},
    {"key": "enemies", "pack": "Fantasy Enemies Pack (Fab)", "ordner": ["/Game/Fantasy_Enemies_Pack/Meshes"], "nur": r"/Mesh_UE5/Separate/"},
    {"key": "sketchfab", "pack": "Sketchfab & CGTrader (starr, Platte)", "starr": True,
     "ordner": ["/Game/Sketchfab", "/Game/Vendor/Sketchfab/gambeson", "/Game/Vendor/Sketchfab/blacksmith_free", "/Game/Vendor/Sketchfab/medieval_clothing_free",
                "/Game/Vendor/Sketchfab/leather_armor_mh", "/Game/Vendor/CGTrader"]},
]

# kein Kleidungsstück: Körper, Köpfe, Haare, Skelette, Waffen, Kreaturen, Hilfsnetze
WEG = re.compile(r"(?i)(_lod\d|physicsasset|mannequin|manny|quinn|_base$|basebody|base_body|(?<!armor)_body($|_(?!armors))|meta_body|body_(arms|legs|hands|head|half)|"
                 r"(^|_)head(_(?!cloth)|$)|hair|beard|mustache|brow|eyelash|teeth|(^|_)eyes?(_|$)|skin\d*$|"
                 r"(^|_)skeleton(_\w*)?$|^sk_skeleton_|_skeleton$|template|cube|sim_plane|knot_sim|combined_rigid|"
                 r"scabbard|sword|arrow|bow$|cudgel|hummer|golem|troll|dwarf|werewolf|orc|^sk_warrior$|flag|"
                 r"(^|_)arms?($|_average|_no_hand)|hands_average|_hands$|torso_upper$)")
# Primitive: Körperteile des Pakets (Arms = Arme der Figur)
WEG_PAKET = {"primitive": re.compile(r"(?i)(_arms$|_body$|_full$|_01_0[12]$|charater_0\d_0\d$)"),
             "sknight": re.compile(r"(?i)(^sk_skeleton_|_skeleton$|^sk_arrows?$)"),
             "fantasy": re.compile(r"(?i)(_full(_0\d)?$|_body$|_skin)"),
             "moore": re.compile(r"(?i)(chest_arms|^skm_(feet|hands|legs)(_b)?$|mergedbody)"),
             "sketchfab": re.compile(r"(?i)(mannequin|basemesh|^hands$|customfeet|metaface|scene_-_root)")}
# immer weg (alle Pakete): Schilde, Waffen, Bögen
WEG2 = re.compile(r"(?i)(shield|weapon|^skm?_wp_|_bow_|sword|axe$|spear)")
# starre Mehrteil-Modelle: ein Ordner = ein Stück, Stück/Material nach Ordnername
STARR_ORDNER = {"gambeson": ("Brust", "Stoff"), "blacksmith_free": ("Brust", "Leder"), "medieval_clothing_free": ("Komplett", "Stoff"),
                "winter_coat": ("Umhang", "Wolle"), "hooded_cloak": ("Umhang", "Stoff"), "simple_helmet": ("Kopf", "Platte"),
                "arm_guard": ("Arme", "Platte"), "arm_piece_armor": ("Arme", "Leder")}

STUECK = [  # Reihenfolge = Reihen auf der Karte (Kopf oben bis Füße, zuletzt Komplett)
    ("Kopf", r"helm|helmet|hood|(^|_)hat(_|$|\d)|(^|_)cap(_|$)|mask|coif|crown|scarf|bandana|headmask|skullmask|barbute|bycocket|horns|leather_face"),
    ("Umhang", r"cloak|cape|mantle|coat_?$|_coat"),
    ("Schultern", r"shoulder|pauldron|spaulder"),
    ("Robe", r"robe|dress|darkmage|gown|long_skirt"),
    ("Brust", r"chest|shirt|tunic|torso|jacket|vest|gambeson|cuirass|breastplate|clothes|clothing|leather_0|leather_piece|wool|cloth$|_cloth_|blacksmith|winter|rogue_\d"),
    ("Arme", r"bracer|vambrace|armsarmor|arm_?armor|elbow|arm_guard|arm_piece|tapes|wraps?$"),
    ("Hände", r"glove|gauntlet|hand_?wrap"),
    ("Gürtel & Zubehör", r"belt|bag|pouch|backpack|quiver|decara|decora|bone|necklace|skull|shackle|tapes"),
    ("Hose", r"pants|trouser|braies|legs?(_|$)|legs\d|skirt|loin"),
    ("Beinschutz", r"greave|pantsarmor|knee|thigh"),
    ("Füße", r"boot|shoe|feet|sandal|sabaton"),
    ("Komplett", r"full|combine|armor0\d|^sk_armor\d|armors?$|npc_combined|_set$|cultist_knight$"),
]
MATERIAL = [  # erste passende Regel gewinnt (Namen + Material-Namen)
    ("Kette", r"chain|mail"),
    ("Platte", r"heavy|plate|paladin|crus|knight|sknight|armor0\d|cuirass|breastplate|chestplate|steel|iron|metal|bronze|tin|_mos_|helm_?close|barbute|great_helm|sabaton|spaulder|gauntlets_c|gold|silver"),
    ("Knochen", r"bone|skull|skeleton"),
    ("Fell", r"fur|wolf|fox|crow|barb|barbarian|primitive_02"),
    ("Wolle", r"wool"),
    ("Leder", r"leather|hunt|medium|bsmth|blacksmith|rogue|glove|boot|bracer|belt|bag|shoe|strap|quiver"),
    ("Stoff", r"light|robe|cloth|shirt|linen|tunic|dress|hood|cloak|cape|cultist|darkmage|scarf|pants|winter|coat|gambeson|hat|mask|civilian|braies|bycocket"),
]
MAT_REIHE = ["Stoff", "Wolle", "Leder", "Fell", "Knochen", "Kette", "Platte", "Gemischt"]
STUFE = re.compile(r"(?i)_T(\d)")


PRUEF = sorted(STUECK, key=lambda sr: 0 if sr[0] == "Umhang" else 1)


def einteilen(name, pfad, matnamen):
    n = name.lower()
    stueck = next((s for s, rx in PRUEF if re.search(rx, n)), None)
    if stueck is None:   # Pfad hilft bei Paketen mit Ordnern je Teil (ROG Common/Boots…)
        stueck = next((s for s, rx in PRUEF if re.search(rx, pfad.lower().rsplit("/", 2)[-2])), "Sonstiges")
    text = n + " " + " ".join(matnamen).lower()
    material = next((m for m, rx in MATERIAL if re.search(rx, text)), "Gemischt")
    st = STUFE.search(name)
    return stueck, material, int(st.group(1)) if st else 0


def grund(name):
    # Name ohne Fassungs-/Farbzusatz für die Doppelten-Prüfung (ROG: gleiche Namen in mehreren Ordnern)
    g = re.sub(r"(?i)^skm?_(ma_|m_)?(meta_)?(tal_nrw_)?", "", name).lower()
    return re.sub(r"_mh\d?$", "", g)   # Moore: Grund- und MetaHuman-Fassung gleich (MetaHuman zuerst sortiert)


ar = unreal.AssetRegistryHelpers.get_asset_registry()
liste, gesehen, zaehl = [], set(), {}
for p in PAKETE:
    nur = re.compile(p["nur"]) if p.get("nur") else None
    pfade = []
    for o in p["ordner"]:
        if eal.does_directory_exist(o):
            pfade += eal.list_assets(o, True, False)
    starr_gruppen = {}
    for a in sorted(set(pfade), key=lambda x: (0 if re.search(r"(?i)_MH\d?$", x.split(".")[0]) or "meta_tal" in x else 1, x)):
        pfad = a.split(".")[0]
        name = pfad.rsplit("/", 1)[1]
        if nur and not nur.search(pfad):
            continue
        d = eal.find_asset_data(pfad)
        cls = str(d.asset_class_path.asset_name)
        if cls != "SkeletalMesh" and not (p.get("starr") and cls == "StaticMesh"):
            continue
        if WEG.search(name) or WEG2.search(name) or (WEG_PAKET.get(p["key"]) and WEG_PAKET[p["key"]].search(name)):
            continue
        if p.get("ohne") and re.search(p["ohne"], pfad):
            continue
        if cls == "StaticMesh":   # starre Mehrteil-Modelle: je Ordner sammeln, unten als ein Stück
            starr_gruppen.setdefault(pfad.rsplit("/", 1)[0], []).append(pfad)
            continue
        g = (p["key"], grund(name))
        if g in gesehen:
            continue
        gesehen.add(g)
        m = unreal.load_asset(pfad)
        if not m:
            continue
        if cls == "SkeletalMesh":
            mats = [str(s.get_editor_property("material_slot_name")) + " " + (s.get_editor_property("material_interface").get_name() if s.get_editor_property("material_interface") else "")
                    for s in m.get_editor_property("materials")]
            b = m.get_bounds()
            lo, hi = b.origin - b.box_extent, b.origin + b.box_extent
            skel = m.get_editor_property("skeleton")
            skel = skel.get_path_name().split(".")[0] if skel else None
        else:
            mats = [str(s.material_slot_name) + " " + (s.material_interface.get_name() if s.material_interface else "") for s in m.static_materials]
            bb = m.get_bounding_box()
            lo, hi = bb.min, bb.max
            skel = None
        stueck, material, stufe = einteilen(name, pfad, mats)
        liste.append({"key": p["key"], "pack": p["pack"], "pfad": pfad, "name": name, "stueck": stueck, "material": material, "stufe": stufe,
                      "skelett": skel, "starr": cls == "StaticMesh", "materialien": mats[:4],
                      "lo": [round(lo.x, 1), round(lo.y, 1), round(lo.z, 1)], "hi": [round(hi.x, 1), round(hi.y, 1), round(hi.z, 1)]})
        zaehl[p["pack"]] = zaehl.get(p["pack"], 0) + 1
    for ordner, teile in starr_gruppen.items():
        kurz = ordner.rsplit("/", 1)[1]
        if kurz.lower() in ("staticmeshes", "meshes", "mesh", "models"):   # Sketchfab-Import: Unterordner -> Paketordner
            kurz = ordner.rsplit("/", 2)[1]
        gruppen = [[t] for t in teile] if kurz == "CGTrader" else [teile]   # CGTrader: drei lose Stücke einzeln
        for gruppe in gruppen:
            lo = hi = None
            for t in gruppe:
                bb = unreal.load_asset(t).get_bounding_box()
                lo = bb.min if lo is None else unreal.Vector(min(lo.x, bb.min.x), min(lo.y, bb.min.y), min(lo.z, bb.min.z))
                hi = bb.max if hi is None else unreal.Vector(max(hi.x, bb.max.x), max(hi.y, bb.max.y), max(hi.z, bb.max.z))
            name = f"CGTrader {gruppe[0].rsplit('/', 1)[1]}" if kurz == "CGTrader" else kurz
            st, mat, _ = einteilen(name, ordner + "/x/y", [])
            vorgabe = STARR_ORDNER.get(kurz, (None, None))
            liste.append({"key": p["key"], "pack": p["pack"], "pfad": gruppe[0], "name": name, "stueck": vorgabe[0] or st, "material": vorgabe[1] or mat,
                          "stufe": 0, "skelett": None, "starr": True, "teile": gruppe, "materialien": [],
                          "lo": [round(lo.x, 1), round(lo.y, 1), round(lo.z, 1)], "hi": [round(hi.x, 1), round(hi.y, 1), round(hi.z, 1)]})
            zaehl[p["pack"]] = zaehl.get(p["pack"], 0) + 1

json.dump(liste, open(AUS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in zaehl.items():
    unreal.log_warning(f"ASH-ERFASSUNG {k}: {v}")
unreal.log_warning(f"ASH-ERFASSUNG gesamt {len(liste)} Teile, sonstiges {sum(1 for x in liste if x['stueck'] == 'Sonstiges')} -> {AUS}")
