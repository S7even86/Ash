# AshLager: Kennzahlen aller Tier-Pakete (S7even 30.10.: „prüfe alle Pakete genau nach Animation, Optik, Vielfalt und KI“).
# Modelle: Ecken, LOD-Stufen, Materialien, größte Textur, leere Materialien. Animationen: Handlungen, Wurzelbewegung, Länge.
# Paket: KI-Bausteine, Blueprints, Replikation, Geräusche. Lädt jedes Modell einzeln, schreibt G:/AshLager/AshLager/Saved/tierpakete_pruefung.json.
# Aufruf im offenen Lager: ue_remote.py "G:/Game/Tools/tierpakete_pruefen.py" --project AshLager --timeout 30
import collections
import json
import re
import unreal

ZIEL = "G:/AshLager/AshLager/Saved/tierpakete_pruefung.json"
d = json.load(open("G:/AshLager/AshLager/Saved/sichtung_tiere.json", encoding="utf-8"))
ORDNER = {"Forest Animals Pack": "ForestAnimalsPack", "AnimX Forest Animals": "AnimX", "Animalia Gray Wolf jung": "Animalia", "ROG Creatures Wolf": "ROG_Creatures",
          "Animal Variety Pack": "AnimalVarietyPack", "Farm Animals Pack": "FarmAnimalsPack", "African Animals Pack": "AfricanAnimalsPack",
          "Small Animal Behavior Set": "SmallAnimalBehaviorSet", "Animal Behavior Kit Pro": "AnimalBehaviorKit", "Advanced Taming (aus Kit Pro)": "AdvancedTaming",
          "Quadruped Fantasy Creatures": "QuadrapedCreatures", "Ripper Dog": "RipperDog", "Animal Pack Ultra": "Animal_pack_ultra", "Fishing System": "FishingSystem",
          "Critters Vol. 2 Kraehen und Moewen": "Critters"}
MUSTER = [("Tod", r"die|death|dead|dying"), ("Fressen", r"(^|_)eat|eat(ing)?(_|$)|drink|graz|feed"), ("Liegen", r"sleep|(^|_)lie|(^|_)lay|lying|(^|_)sit|rest|getup|get_up|(^|_)down"),
          ("Treffer", r"hurt|gethit|get_hit|damage|flinch|react|(^|_)hit"), ("Angriff", r"attack|bite|claw|charge|strike|combo"), ("Laute", r"howl|roar|bark|shout|hiss|growl|bleat|(^|_)moo|cluck|call"),
          ("Springen", r"jump|leap|land|fall|pounce"), ("Schwimmen_Fliegen", r"swim|fly|flap|hover|soar"), ("Drehen", r"turn|rotate|pivot"), ("Rennen", r"run|gallop|sprint|canter"),
          ("Gehen", r"walk|trot|strafe|glide|sneak"), ("Stehen", r"idle|stand|breath|look|alert|sniff")]
AR = unreal.AssetRegistryHelpers.get_asset_registry()
ml = unreal.MaterialEditingLibrary
ses = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)


def handlung(n):
    n = n.lower()
    return next((a for a, m in MUSTER if re.search(m, n)), "Sonstiges")


def materialien(mesh, skeletal):
    slots = mesh.get_editor_property("materials") if skeletal else mesh.get_editor_property("static_materials")
    groesste, leer, namen = 0, 0, []
    for s in slots:
        m = s.get_editor_property("material_interface")
        if not m:
            leer += 1
            continue
        namen.append(m.get_name())
        tex, x = [], m
        while isinstance(x, unreal.MaterialInstance):   # Instanz: eigene Texturen, dann Eltern bis zum Grundmaterial
            tex += [v.get_editor_property("parameter_value") for v in x.get_editor_property("texture_parameter_values") if v.get_editor_property("parameter_value")]
            x = x.get_editor_property("parent")
        if isinstance(x, unreal.Material):
            tex += list(ml.get_used_textures(x) or [])
        echte = [t for t in tex if "/Engine/" not in t.get_path_name()]
        if not echte:
            leer += 1
        for t in echte:
            try:
                groesste = max(groesste, t.blueprint_get_size_x())
            except Exception:
                pass
    return {"slots": len(slots), "ohne_textur": leer, "textur_max": groesste, "namen": namen[:6]}


modelle = []
for t in d["tiere"]:
    for v in d["index"].values():
        if v["paket"] != t["paket"] or v["tier"] != t["tier"]:
            continue
        m = unreal.load_asset(v["modell"])
        if not m:
            continue
        sk = isinstance(m, unreal.SkeletalMesh)
        e = {"paket": t["paket"], "tier": t["tier"], "nr": next(k for k, x in d["index"].items() if x is v), "modell": m.get_name()}
        e.update(materialien(m, sk))
        if sk:
            e["lods"] = ses.get_lod_count(m)
            e["ecken"] = ses.get_num_verts(m, 0)
            e["physik"] = bool(m.physics_asset) if hasattr(m, "physics_asset") else None
        modelle.append(e)
    unreal.SystemLibrary.collect_garbage()

pakete = {}
for pack, o in ORDNER.items():
    wurzel = "/Game/Vendor/" + o
    assets = AR.get_assets_by_path(wurzel, recursive=True)
    klassen = collections.Counter(str(a.asset_class_path.asset_name) for a in assets)
    bps = []
    for a in assets:
        if str(a.asset_class_path.asset_name) != "Blueprint":
            continue
        name = str(a.asset_name)
        eltern = str(a.get_tag_value("ParentClass") or "").split(".")[-1].rstrip("'")
        bps.append((name, eltern))
    ki = [n for n, e in bps if re.search(r"AIController|Controller", e) or re.search(r"(?i)aicontroller|^bt[st]?_|bttask|btservice|decorator", n)]
    figuren = []
    for n, e in bps:
        if re.search(r"Character|Pawn", e) or re.search(r"(?i)^(charbp|bp_.*(animal|chicken|rabbit|fish|dog|deer|bear|wolf))", n):
            figuren.append((n, e))
    repl = 0
    gelesen = 0
    for a in assets:
        if str(a.asset_class_path.asset_name) == "Blueprint" and gelesen < 150 and any(str(a.asset_name) == f[0] for f in figuren):
            b = unreal.load_asset(str(a.package_name))
            gelesen += 1
            g = b.generated_class() if b else None
            cdo = unreal.get_default_object(g) if g else None
            if cdo and isinstance(cdo, unreal.Actor) and cdo.get_editor_property("replicates"):
                repl += 1
    laenge, wurzelweg, roh, hand = 0.0, 0, 0, collections.Counter()
    for a in assets:
        if str(a.asset_class_path.asset_name) != "AnimSequence":
            continue
        an = unreal.load_asset(str(a.package_name) + "." + str(a.asset_name))
        if not an:
            continue
        roh += 1
        laenge += an.get_play_length()
        wurzelweg += 1 if an.get_editor_property("enable_root_motion") else 0
        hand[handlung(str(a.asset_name))] += 1
    pakete[pack] = {"dateien": len(assets), "klassen": {k: klassen[k] for k in ("SkeletalMesh", "StaticMesh", "AnimSequence", "AnimMontage", "AnimBlueprint", "BlendSpace", "BlendSpace1D", "BehaviorTree",
                    "BlackboardData", "EnvQuery", "Blueprint", "SoundWave", "SoundCue", "MetaSoundSource", "NiagaraSystem", "ParticleSystem", "GroomAsset", "PhysicsAsset") if klassen[k]},
                    "ki_bps": ki[:40], "ki_bps_zahl": len(ki), "figuren": figuren[:30], "figuren_repliziert": repl, "figuren_gelesen": gelesen,
                    "anim_gesamt": roh, "anim_sekunden": round(laenge), "wurzelbewegung": wurzelweg, "handlungen": hand}
    unreal.SystemLibrary.collect_garbage()
    unreal.log_warning(f"ASH-PRUEF {pack}: {roh} Clips")
json.dump({"modelle": modelle, "pakete": pakete}, open(ZIEL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("FERTIG", len(modelle), "Modelle", len(pakete), "Pakete")
