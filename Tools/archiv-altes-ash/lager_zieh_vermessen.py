# Lager (13.10.): Zieh-/Wegsteck-Kandidaten vermessen – wohin greift die rechte Hand? Nächster Abstand von hand_r zur linken/rechten
# Hüfte (thigh_l/thigh_r) und zum Rücken (spine_03, hinten), mit Zeitpunkt. Ergebnis: G:/Game/Ash/Saved/lager_zieh.txt
# Aufruf (Lager geschlossen): UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript
#   -script="G:/Game/Tools/lager_zieh_vermessen.py" -unattended -nullrhi
import unreal

PFADE = ["/Game/Vendor/SwordAnimsetPro", "/Game/Vendor/SnSAnimsetPro", "/Game/Vendor/ModernRPG", "/Game/Vendor/SurvivalGameKitV2", "/Game/Vendor/SmartAI", "/Game/Vendor/EssentialSwordShieldAnimationPack", "/Game/Vendor/FlexibleCombatSystem", "/Game/Vendor/OpenWorldLocomotion", "/Game/Vendor/SimpleSurvivalAnimationPack"]
WORTE = ("draw", "sheath", "pullout", "putaway", "equip", "holster")
AL, MM = unreal.AnimationLibrary, unreal.MathLibrary
out = []


def cs(seq, bone, t):
    xf = unreal.Transform()
    for b in [b for b in reversed(list(AL.find_bone_path_to_root(seq, bone))) if str(b) != "root"]:
        xf = MM.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
    return xf.translation


reg = unreal.AssetRegistryHelpers.get_asset_registry()
for pfad in PFADE:
    for ad in reg.get_assets_by_path(pfad, recursive=True):
        n = str(ad.asset_name)
        if str(ad.asset_class_path.asset_name) != "AnimSequence" or "Additive" in n or not any(w in n.lower().replace("_", "") for w in WORTE):
            continue
        seq = unreal.load_asset(str(ad.package_name))
        L = seq.get_play_length()
        best = {}
        try:
            # Gürtelpunkte 18 cm links/rechts vom Becken (Richtung thigh_r -> thigh_l); nur 10–90 % der Länge (Ruhehaltung am Anfang/Ende
            # hängt ohnehin neben dem rechten Bein). seitlich = wie weit die rechte Hand nach links kommt (cm, + = links vom Becken)
            for i in range(4, 37):
                t = L * i / 40
                h, pel = cs(seq, "hand_r", t), cs(seq, "pelvis", t)
                links = cs(seq, "thigh_l", t) - cs(seq, "thigh_r", t)
                links = links * (1.0 / max(links.length(), 1e-3))
                for name, punkt in (("Gürtel links", pel + links * 18.0), ("Gürtel rechts", pel - links * 18.0), ("Rücken", cs(seq, "spine_03", t))):
                    d = (h - punkt).length()
                    if name not in best or d < best[name][0]:
                        best[name] = (d, t)
                sw = (h - pel).dot(links)
                if "seitlich" not in best or sw > best["seitlich"][0]:
                    best["seitlich"] = (sw, t)
        except Exception as e:
            out.append(f"{ad.package_name}: Fehler {e}")
            continue
        ziel = min((k for k in best if k != "seitlich"), key=lambda k: best[k][0])
        out.append(f"{ad.package_name} | {L:.2f} s | greift zu: {ziel} | " +
                   ", ".join(f"{k} {v[0]:.0f} cm bei {v[1]:.2f} s" for k, v in best.items()))
open("G:/Game/Ash/Saved/lager_zieh.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("ASH-LAGERZIEH", len(out))
