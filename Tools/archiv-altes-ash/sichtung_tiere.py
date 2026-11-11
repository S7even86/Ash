# AshLager: Sichtungskarte aller Tier-Pakete (S7even 30.10.: „nimm sie alle auf die Sichtungsseite, mit Animationen etc“):
# /Game/Sichtung/L_Sichtung_18_Tiere. Je Paket je Tier alle Modelle (Felle/Varianten) nur im Idle, Zahl der Animationen auf dem Schild
# (S7even 30.10.: „nur die idle … sonst wird das zuviel“). Nummern T1, T2 … Index: G:/AshLager/AshLager/Saved/sichtung_tiere.json
# Aufruf (Lager geschlossen):  UnrealEditor-Cmd.exe <AshLager.uproject> -run=pythonscript
#   -script="G:/Game/Tools/sichtung_tiere.py" -unattended -nullrhi
import json
import re
import unreal

TAG = "ASH-TIERE"
MAP = "/Game/Sichtung/L_Sichtung_18_Tiere"
INDEX = "G:/AshLager/AshLager/Saved/sichtung_tiere.json"
# Anzeige, Ordner, Lizenz, nur diese Modelle (leer = alle)
PACKS = [
    ("Forest Animals Pack", "/Game/Vendor/ForestAnimalsPack", "offen", ""),
    ("AnimX Forest Animals", "/Game/Vendor/AnimX", "offen", ""),
    ("Animalia Gray Wolf jung", "/Game/Vendor/Animalia", "offen", ""),
    ("ROG Creatures Wolf", "/Game/Vendor/ROG_Creatures", "offen", ""),
    ("Animal Variety Pack", "/Game/Vendor/AnimalVarietyPack", "Fab", ""),
    ("Farm Animals Pack", "/Game/Vendor/FarmAnimalsPack", "offen", ""),
    ("African Animals Pack", "/Game/Vendor/AfricanAnimalsPack", "Fab", ""),
    ("Small Animal Behavior Set", "/Game/Vendor/SmallAnimalBehaviorSet", "offen", ""),
    ("Animal Behavior Kit Pro", "/Game/Vendor/AnimalBehaviorKit", "offen, UnrealAll-Link", ""),
    ("Advanced Taming (aus Kit Pro)", "/Game/Vendor/AdvancedTaming", "offen, UnrealAll-Link", ""),
    ("Quadruped Fantasy Creatures", "/Game/Vendor/QuadrapedCreatures", "Fab", ""),
    ("Ripper Dog", "/Game/Vendor/RipperDog", "nicht in Bibliothek", ""),
    ("Animal Pack Ultra", "/Game/Vendor/Animal_pack_ultra", "nicht in Bibliothek", ""),
    ("Fishing System", "/Game/Vendor/FishingSystem", "offen", r"Fish\d"),
]
STARR = [("Critters Vol. 2 Kraehen und Moewen", "/Game/Vendor/Critters/VOL2_Birds/Meshes", "offen")]   # Vertex-Animation im Material
WEG = re.compile(r"(?i)mannequin|manny|quinn|mnq|fpgun|_arms|cubemesh|arrow|_bow|beard|armor|mane$|mane_|mustache|_tail|tusk|saddle|rein")
AKTIONEN = [("Modelle", None), ("Stehen", None), ("Gehen", None), ("Rennen", None), ("Drehen", None), ("Springen", None), ("Schwimmen, Fliegen", None),
            ("Fressen, Trinken", None), ("Liegen, Schlafen", None), ("Angriff", None), ("Treffer", None), ("Tod", None), ("Laute", None), ("Sonstiges", None)]
# Reihenfolge = Vorrang: „Death“ enthält „eat“, „Idle_Eat“ ist Fressen, „Run_Turn“ ist Drehen
MUSTER = [("Tod", r"die|death|dead|dying"), ("Fressen, Trinken", r"(^|_)eat|eat(ing)?(_|$)|drink|graz|feed"),
          ("Liegen, Schlafen", r"sleep|(^|_)lie|(^|_)lay|(^|_)sit|rest|getup|get_up|(^|_)down"),
          ("Treffer", r"hurt|gethit|get_hit|damage|flinch|react|(^|_)hit"), ("Angriff", r"attack|bite|claw|charge|strike|combo"),
          ("Laute", r"howl|roar|bark|shout|hiss|growl|bleat|(^|_)moo|cluck|call"), ("Springen", r"jump|leap|land|fall|pounce"),
          ("Schwimmen, Fliegen", r"swim|fly|flap|hover|soar"), ("Drehen", r"turn|rotate|pivot"), ("Rennen", r"run|gallop|sprint|canter"),
          ("Gehen", r"walk|trot|strafe|glide"), ("Stehen", r"idle|stand|breath|look|alert|sniff")]
STEP_MIN, PACKGAP, MAXCOL = 240.0, 1800.0, 30
BLAU = unreal.Color(r=40, g=110, b=255, a=255)
AR = unreal.AssetRegistryHelpers.get_asset_registry()
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V, R = unreal.Vector, unreal.Rotator


def aktion(name):
    n = name.lower()
    for a, m in MUSTER:
        if re.search(m, n):
            return a
    return "Sonstiges"


def schild(text, x, y, z, groesse, label, blau=False):
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, V(x, y, z), R(roll=0, pitch=0, yaw=180))
    t.set_actor_label(label)
    c = t.text_render
    c.set_editor_property("text", text)
    c.set_editor_property("world_size", groesse)
    c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_LEFT)
    if True:   # S7even 30.10.: weisse Schrift nicht lesbar, alle Schilder blau
        c.set_editor_property("text_render_color", BLAU)


def assets(ordner, klasse):
    return sorted((str(a.package_name) + "." + str(a.asset_name) for a in AR.get_assets_by_path(ordner, recursive=True)
                   if str(a.asset_class_path.asset_name) == klasse), key=str.lower)


def figur(mesh, anim, x, y, label):
    a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, V(x, y, 0), R(roll=0, pitch=0, yaw=180))
    a.set_actor_label(label)
    c = a.skeletal_mesh_component
    c.set_editor_property("skeletal_mesh_asset", mesh)
    if anim:
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True, saved_play_rate=1.0))
    c.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED)
    c.set_editor_property("cast_shadow", False)


if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
else:
    les.new_level(MAP)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Karte_"):
        eas.destroy_actor(a)
eas.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 800), R(roll=0, pitch=-50, yaw=40)).set_actor_label("Karte_Licht")
eas.spawn_actor_from_class(unreal.SkyLight, V(0, 0, 600)).set_actor_label("Karte_Himmel")

index, fehlt, tiere, zusatz, nr, x0, tiefe = {}, [], [], [], 0, 0.0, 0.0
for pack, ordner, lizenz, muster in PACKS:
    meshes = {}
    for p in assets(ordner, "SkeletalMesh"):
        name = p.split(".")[-1]
        if WEG.search(name) or (muster and not re.search(muster, name)):
            continue
        m = unreal.load_asset(p)
        s = m.get_editor_property("skeleton") if m else None
        if s:
            meshes.setdefault(s.get_path_name(), []).append(m)
    anims = {}
    for p in assets(ordner, "AnimSequence"):
        a = unreal.load_asset(p)
        s = a.get_editor_property("skeleton") if a else None
        # Zusatz-Clips (Additive) laufen allein nicht, sie stehen nur im Index
        if a and a.get_editor_property("additive_anim_type") != unreal.AdditiveAnimationType.AAT_NONE:
            zusatz.append(p)
            continue
        if s and s.get_path_name() in meshes:
            anims.setdefault(s.get_path_name(), []).append(a)
    if not meshes:
        fehlt.append(pack)
        unreal.log_warning(f"{TAG} kein Modell: {pack}")
        continue
    schild(f"{pack}  ({lizenz})", x0 - 400, -500, 600, 600.0, f"Karte_Paket_{pack}", True)
    row = 0.0
    for sk, ms in sorted(meshes.items()):
        # Fell vor Nacktmodell: laufende Clips zeigen das erste Modell mit Fell
        ms.sort(key=lambda m: ("nofur" in m.get_name().lower().replace("_", ""), m.get_name().lower()))
        tier = ms[0].get_name()
        ext = ms[0].get_bounds().box_extent
        step = max(STEP_MIN, 2.6 * max(ext.x, ext.y))
        reihe = max(420.0, 2.6 * max(ext.x, ext.y) + 200)
        gruppen = {a: [] for a, _ in AKTIONEN}
        for a in anims.get(sk, []):
            gruppen[aktion(a.get_name())].append(a)
        # echtes Idle vor Alert/Look, vierbeinig vor aufgerichtet, ohne Wurzelbewegung vor „_RM“
        idle = min(gruppen["Stehen"] or anims.get(sk) or [None], key=lambda a: ("idle" not in a.get_name().lower(), "2leg" in a.get_name().lower(), "_rm" in a.get_name().lower(), a.get_name().lower()) if a else ())
        schild(f"{tier} · {len(anims.get(sk, []))} Animationen", x0 + row - 150, -300, 40, 70.0, f"Karte_Tier_{pack}_{tier}", True)
        tiere.append({"paket": pack, "lizenz": lizenz, "tier": tier, "modelle": [m.get_name() for m in ms], "animationen": len(anims.get(sk, [])),
                      "hoehe_cm": round(ext.z * 2), "laenge_cm": round(max(ext.x, ext.y) * 2)})
        for akt in ["Modelle"]:
            eintraege = [(m, idle, m.get_name()) for m in ms] if akt == "Modelle" else [(ms[0], a, a.get_name()) for a in sorted(gruppen[akt], key=lambda a: a.get_name().lower())]
            if not eintraege:
                continue
            schild(f"{akt} · {len(eintraege)}", x0 + row, -150, 120, 36.0, f"Karte_Akt_{pack}_{tier}_{akt}")
            for i, (m, a, name) in enumerate(eintraege):
                nr += 1
                x, y = x0 + row + (i // MAXCOL) * reihe, (i % MAXCOL) * step
                figur(m, a, x, y, f"Karte_T{nr:04d}")
                schild(f"T{nr}\n{name}\n{len(anims.get(sk, []))} Animationen", x, y - 60, ext.z * 2 + 40, 14.0, f"Karte_T{nr:04d}_Schild")
                index[nr] = {"paket": pack, "lizenz": lizenz, "tier": tier, "aktion": akt, "name": name, "pfad": a.get_path_name() if a else "", "modell": m.get_path_name()}
                tiefe = max(tiefe, y)
            row += (-(-len(eintraege) // MAXCOL)) * reihe
        row += 500.0
    x0 += row + PACKGAP
    unreal.log_warning(f"{TAG} {pack}: {len(meshes)} Tiere, {sum(len(v) for v in anims.values())} Animationen")
    unreal.SystemLibrary.collect_garbage()
for pack, ordner, lizenz in STARR:
    schild(f"{pack}  ({lizenz})", x0 - 400, -500, 600, 600.0, f"Karte_Paket_{pack}", True)
    for i, p in enumerate(assets(ordner, "StaticMesh")):
        nr += 1
        m = unreal.load_asset(p)
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(x0, i * STEP_MIN, 0), R(roll=0, pitch=0, yaw=180))
        a.set_actor_label(f"Karte_T{nr:04d}")
        a.static_mesh_component.set_static_mesh(m)
        schild(f"T{nr}\n{m.get_name()}", x0, i * STEP_MIN - 60, 150, 9.0, f"Karte_T{nr:04d}_Schild")
        index[nr] = {"paket": pack, "lizenz": lizenz, "tier": m.get_name(), "aktion": "Modelle", "name": m.get_name(), "pfad": "", "modell": p}
        tiere.append({"paket": pack, "lizenz": lizenz, "tier": m.get_name(), "modelle": [m.get_name()], "animationen": 0})
    x0 += 800.0
boden = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(x0 / 2 - 500, tiefe / 2, 0))
boden.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
boden.set_actor_label("Karte_Boden")
boden.set_actor_scale3d(V(x0 / 100.0 + 40, tiefe / 100.0 + 40, 1))
les.save_current_level()
json.dump({"index": index, "tiere": tiere, "ohne_modell": fehlt, "zusatz_clips": zusatz}, open(INDEX, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
unreal.log_warning(f"{TAG} FERTIG {len(tiere)} Tiere, {nr} Figuren, ohne Modell {fehlt}")
