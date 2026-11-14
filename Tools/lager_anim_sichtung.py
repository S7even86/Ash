"""Animations-Sichtungskarten im Anims-Lager (S7even 14.11.): je Karte höchstens rund 40 Figuren (sonst lädt es zu langsam).
Auswahl aus Tools/anim_sichtung_kandidaten.json (Reihen je Lücke der Bedarfsliste). Jede Figur spielt ihre Animation in Schleife
auf einem Modell mit passendem Skelett (gleiches Paket bevorzugt, SK_Mannequin = Survival-RPG-Manny), blaues Schild mit Nummer
<Karte>.<NN>, Name, Paket, Länge. Karte "figuren": je Paket die mitgelieferten Figuren-Modelle mit einer Idle-Animation.
Karten: /Game/Sichtung/L_Sicht_Anim_<schlüssel>; Liste für die Urteilsseite: J:/Lager/AshLager_Anims/Saved/anim_sichtung.json
Aufruf je Karte (Lager geschlossen):  UnrealEditor-Cmd.exe J:/Lager/AshLager_Anims/AshLager_Anims.uproject -run=pythonscript
  "-script=G:/Game/Tools/lager_anim_sichtung.py 1_springen" -unattended -nullrhi
"""
import collections
import json
import os
import re
import sys
import unreal

ARGS = [a for a in sys.argv[1:] if not a.endswith(".py")]
KEY = ARGS[0] if ARGS else "1_springen"
AUSWAHL = json.load(open("G:/Game/Tools/anim_sichtung_kandidaten.json", encoding="utf-8"))
INDEX = "J:/Lager/AshLager_Anims/Saved/anim_sichtung.json"
MAP = f"/Game/Sichtung/L_Sicht_Anim_{KEY}"
SPALTE, REIHE = 400.0, 900.0   # cm zwischen Figuren / zwischen Reihen
BLAU = unreal.Color(r=20, g=90, b=255, a=255)   # Schilder blau (S7even)
MANNY = "/Game/Survival_RPG_Anim_Set/Demo/Characters/Mannequins/Meshes/SKM_Manny"
STUETZE = re.compile(r"UTA/Props/|_Simple$|NoHead")   # keine Figur: Türen/Schränke/Pistole, vereinfachte Doppel
V, R = unreal.Vector, unreal.Rotator
reg = unreal.AssetRegistryHelpers.get_asset_registry()
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def skel(a):   # Skelett-Pfad aus dem Registry-Tag, ohne Klassen-Vorsatz und Objektnamen
    t = str(a.get_tag_value("Skeleton") or "")
    return t.split("'")[1].split(".")[0] if "'" in t else t.split(".")[0]


def paket(p):
    return p.split("/")[2]


anims, meshes = [], collections.defaultdict(list)
for a in reg.get_assets_by_path("/Game", recursive=True):
    cls = str(a.asset_class_path.asset_name)
    p = f"{a.package_path}/{a.asset_name}"
    if cls == "AnimSequence":
        anims.append((p, skel(a)))
    elif cls == "SkeletalMesh":
        meshes[skel(a)].append(p)


def modell(anim_pfad, sk):
    kand = meshes.get(sk, [])
    if MANNY in kand:
        return MANNY
    gleich = [m for m in kand if paket(m) == paket(anim_pfad) and not STUETZE.search(m)]
    return (gleich or [m for m in kand if not STUETZE.search(m)] or kand or [None])[0]


if KEY == "figuren":   # je Paket alle Figuren-Modelle (Waffen-Mannequins von BCD/CombatMaster nur einmal)
    titel, reihen = "Figuren der Pakete", []
    for pk in sorted({paket(m) for ms in meshes.values() for m in ms}):
        eintraege = []
        for sk, ms in meshes.items():
            for m in ms:
                if paket(m) != pk or STUETZE.search(m):
                    continue
                passend = [x for x, s in anims if s == sk and paket(x) == pk] or [x for x, s in anims if s == sk]
                idle = [x for x in passend if re.search(r"(?i)idle", x.split("/")[-1])]
                eintraege.append((m, (idle or passend or [None])[0]))
        if pk in ("BCD_Anims", "CombatMasterAnimBundle"):
            eintraege = eintraege[:1]
        if eintraege:
            reihen.append({"nr": "-", "name": pk, "figuren": sorted(eintraege)})
else:
    karte = AUSWAHL[KEY]
    titel, reihen = karte["titel"], []
    for r in karte["reihen"]:
        treffer = sorted((p, sk) for p, sk in anims if re.search(r["muster"], p))
        reihen.append({"nr": r["nr"], "name": r["name"], "figuren": [(modell(p, sk), p) for p, sk in treffer]})

if eal.does_asset_exist(MAP):
    eal.delete_asset(MAP)
if eal.does_asset_exist(MAP):   # Löschen klappt im Commandlet nicht immer (wie lager_ressourcen_karte.py): laden und leeren
    if not les.load_level(MAP):
        raise RuntimeError(f"ASH-ANIM {MAP} lässt sich nicht ersetzen")
    eas.destroy_actors(eas.get_all_level_actors())
elif not les.new_level(MAP):
    raise RuntimeError(f"ASH-ANIM {MAP}: neue Karte nicht angelegt")
sun = eas.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 2000), R(roll=0, pitch=-40, yaw=-30))
sun.light_component.set_editor_property("atmosphere_sun_light", True)
eas.spawn_actor_from_class(unreal.SkyAtmosphere, V(0, 0, 0))
sky = eas.spawn_actor_from_class(unreal.SkyLight, V(0, 0, 300))
sky.light_component.set_editor_property("real_time_capture", True)
eas.spawn_actor_from_class(unreal.PlayerStart, V(-900, 0, 100), R(0, 0, 0))


def schild(text, ort, groesse, links=False):
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, ort, R(roll=0, pitch=0, yaw=180))   # zum Betrachter bei -X
    t.text_render.set_text(text)
    t.text_render.set_editor_property("world_size", groesse)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_LEFT if links else unreal.HorizTextAligment.EHTA_CENTER)
    t.text_render.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_BOTTOM)
    t.text_render.set_editor_property("text_render_color", BLAU)
    return t


kurz = KEY.split("_")[0]
index, i, breite = [], 0, 0.0
for ri, r in enumerate(reihen):
    x = ri * REIHE
    ordner = f"{ri + 1:02d} {r['name']}"
    schild(f"{'Nr ' + str(r['nr']) + ' ' if r['nr'] != '-' else ''}{r['name']}", V(x - 150, -SPALTE * 1.2, 5), 45, links=True).set_folder_path(ordner)
    for k, (m, anim) in enumerate(r["figuren"]):
        i += 1
        nummer = f"{kurz}.{i:02d}"
        y = k * SPALTE
        a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, V(x, y, 0), R(roll=0, pitch=0, yaw=90))   # Netz schaut nach +Y -> gedreht nach -X
        c = a.skeletal_mesh_component
        sek, umrechnen = 0.0, None
        if m:
            c.set_skeletal_mesh_asset(unreal.load_asset(m))
        if m and anim:
            seq = unreal.load_asset(anim)
            sek = round(seq.get_play_length(), 2)
            c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
            c.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=seq, saved_looping=True, saved_playing=True, saved_position=0.0))
            # „im Editor abspielen“ (bUpdateAnimationInEditor) wird nicht gespeichert: ansehen mit Alt + S (Simulieren)
            umrechnen = "SK_Mannequin" not in seq.get_editor_property("skeleton").get_path_name()
        name = (anim or m or "?").split("/")[-1]
        a.set_actor_label(f"{nummer}_{name}")
        a.set_folder_path(ordner)
        zeile2 = f"{paket(anim or m)} · {sek} s" + (" · umrechnen" if umrechnen else "")
        schild(f"{nummer}\n{name}\n{zeile2}", V(x - 140, y, 2), 11).set_folder_path(ordner)
        index.append({"nr": nummer, "luecke": r["nr"], "reihe": r["name"], "anim": anim, "modell": m, "sekunden": sek, "umrechnen": umrechnen})
        if not m:
            unreal.log_warning(f"ASH-ANIM kein Modell für {anim}")
    breite = max(breite, len(r["figuren"]) * SPALTE)
floor = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(len(reihen) * REIHE / 2, breite / 2, -1))
floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
floor.set_actor_scale3d(V(len(reihen) * REIHE / 100 + 30, breite / 100 + 30, 1))
schild(f"{titel}  ({i} Figuren)", V(-600, 0, 5), 90, links=True)
les.save_current_level()
alt = json.load(open(INDEX, encoding="utf-8")) if os.path.exists(INDEX) else {}
alt[KEY] = {"karte": MAP, "titel": titel, "figuren": index}
json.dump(alt, open(INDEX, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
unreal.log_warning(f"ASH-ANIM {MAP}: {i} Figuren in {len(reihen)} Reihen")
