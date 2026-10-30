# AshLager: alle Clips je Tier (Skelett) mit Handlung für die Tier-Auswahl (S7even 30.10.). Schreibt Saved/tierpakete_clips.json.
# Aufruf im offenen Lager: ue_remote.py "G:/Game/Tools/tierpakete_clips.py" --project AshLager --timeout 30
import json
import re
import unreal

MUSTER = [("Tod", r"die|death|dead|dying"), ("Fressen", r"(^|_)eat|eat(ing)?(_|$)|drink|graz|feed|chew"), ("Liegen", r"sleep|(^|_)lie|lying|(^|_)lay|(^|_)sit|rest|getup|get_up|goback|(^|_)down"),
          ("Treffer", r"hurt|gethit|get_hit|damage|flinch|react|(^|_)hit"), ("Angriff", r"attack|bite|claw|charge|strike|combo|angry|taunt"), ("Laute", r"howl|roar|bark|shout|hiss|growl|bleat|(^|_)moo|cluck|call"),
          ("Springen", r"jump|leap|land|fall|pounce|hop"), ("Schwimmen", r"swim"), ("Fliegen", r"fly|flap|hover|soar|takeoff"), ("Drehen", r"turn|rotate|pivot"), ("Rennen", r"run|gallop|sprint|canter"),
          ("Gehen", r"walk|trot|strafe|glide|sneak|crouch"), ("Stehen", r"idle|stand|breath|look|alert|sniff")]
AR = unreal.AssetRegistryHelpers.get_asset_registry()
ORDNER = ["ForestAnimalsPack", "AnimX", "Animalia", "ROG_Creatures", "AnimalVarietyPack", "FarmAnimalsPack", "SmallAnimalBehaviorSet", "QuadrapedCreatures", "RipperDog", "Animal_pack_ultra", "FishingSystem", "AnimalBehaviorKit"]
aus = {}
for o in ORDNER:
    aus[o] = {}
    for a in AR.get_assets_by_path("/Game/Vendor/" + o, recursive=True):
        if str(a.asset_class_path.asset_name) != "AnimSequence":
            continue
        c = unreal.load_asset(str(a.package_name) + "." + str(a.asset_name))
        s = c.get_editor_property("skeleton") if c else None
        if not s or c.get_editor_property("additive_anim_type") != unreal.AdditiveAnimationType.AAT_NONE:
            continue
        n = c.get_name().lower()
        h = next((k for k, m in MUSTER if re.search(m, n)), "Sonstiges")
        aus[o].setdefault(s.get_name(), {}).setdefault(h, []).append(c.get_name())
    unreal.SystemLibrary.collect_garbage()
json.dump(aus, open("G:/AshLager/AshLager/Saved/tierpakete_clips.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("FERTIG")
