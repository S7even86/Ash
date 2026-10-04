"""Repariert Verweise auf alte Pfade nach dem Einsortieren in Unterordnern (04.10.: Material-Instanzen zeigten auf
/Game/<Pack>/… statt /Game/Vendor/<Pack>/…, beim Neuspeichern unauflösbar -> Textur-Parameter None, grüne/graue Optik).
Zwei Stufen, Ash geschlossen:
  1) py -3 Tools/repair_vendor_refs.py copy <Pack>[,<Pack>]   – kopiert für jeden alten Pfad, auf den ein Asset des Packs
     verweist und der unter Vendor existiert, die Vendor-Dateien an den alten Platz (Liste -> Ash/Saved/repair_pairs.json)
  2) UnrealEditor-Cmd Ash.uproject -run=pythonscript -script="G:/Game/Tools/repair_vendor_refs.py consolidate"
     – konsolidiert jede Kopie auf das Vendor-Asset (alle Verweise umschreiben, Kopie löschen), speichert.
  3) py -3 Tools/repair_vendor_refs.py cleanup  – entfernt leere alte Ordner/Restdateien und meldet übrige Alt-Verweise."""
import json
import os
import re
import shutil
import sys

ROOT = os.environ.get("ASH_REPAIR_ROOT", "G:/Game/Ash/Content")   # z. B. G:/AshLager/AshLager/Content
PAIRS = os.path.join(os.path.dirname(ROOT), "Saved", "repair_pairs.json")
PAT = re.compile(rb"/Game/[A-Za-z0-9_/\-]+")


def stale_paths(packs):
    out = set()
    for pack in packs:
        for dp, _, fs in os.walk(f"{ROOT}/Vendor/{pack}"):
            for f in fs:
                if not f.endswith(".uasset"):
                    continue
                for m in set(PAT.findall(open(os.path.join(dp, f), "rb").read())):
                    p = m.decode()
                    if p.startswith("/Game/Vendor/"):
                        continue
                    rel = p[len("/Game/"):]
                    if os.path.exists(f"{ROOT}/{rel}.uasset") or os.path.isdir(f"{ROOT}/{rel}"):
                        continue
                    if os.path.exists(f"{ROOT}/Vendor/{rel}.uasset"):
                        out.add(p)
    return sorted(out)


def stage_copy(packs):
    pairs = []
    for old in stale_paths(packs):
        rel = old[len("/Game/"):]
        src_base, dst_base = f"{ROOT}/Vendor/{rel}", f"{ROOT}/{rel}"
        os.makedirs(os.path.dirname(dst_base), exist_ok=True)
        for ext in (".uasset", ".uexp", ".ubulk", ".uptnl"):
            if os.path.exists(src_base + ext):
                shutil.copy2(src_base + ext, dst_base + ext)
        pairs.append([old, "/Game/Vendor/" + rel])
    json.dump(pairs, open(PAIRS, "w"), indent=0)
    print(f"ASH-REPAIR copy: {len(pairs)} Kopien angelegt -> {PAIRS}")


def stage_consolidate():
    import unreal
    eal = unreal.EditorAssetLibrary
    pairs = json.load(open(PAIRS))
    ok = fail = 0
    for old, new in pairs:
        a_new, a_old = eal.load_asset(new), eal.load_asset(old)
        if a_new is None or a_old is None:
            unreal.log_warning(f"ASH-REPAIR fehlt: {old if a_old is None else new}")
            fail += 1
            continue
        if eal.consolidate_assets(a_new, [a_old]):
            ok += 1
        else:
            unreal.log_warning(f"ASH-REPAIR konsolidieren fehlgeschlagen: {old}")
            fail += 1
    saved = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log_warning(f"ASH-REPAIR consolidate: ok={ok} fehler={fail} gespeichert={saved}")


def stage_cleanup():
    left = []
    for old, _ in json.load(open(PAIRS)):
        rel = old[len("/Game/"):]
        for ext in (".uasset", ".uexp", ".ubulk", ".uptnl"):
            if os.path.exists(f"{ROOT}/{rel}{ext}"):
                left.append(rel + ext)
    tops = sorted({old[len("/Game/"):].split("/")[0] for old, _ in json.load(open(PAIRS))})
    removed = []
    for t in tops:
        d = f"{ROOT}/{t}"
        if os.path.isdir(d) and t not in ("Ash", "Vendor", "EasySurvivalRPG", "MetaHumans"):
            files = [os.path.join(dp, f) for dp, _, fs in os.walk(d) for f in fs]
            if not files:
                shutil.rmtree(d)
                removed.append(t)
    print(f"ASH-REPAIR cleanup: Restdateien an alten Plaetzen {len(left)} {left[:5]} | leere Ordner entfernt {removed}")


if True:   # läuft auch im pythonscript-Commandlet
    mode = sys.argv[1]
    if mode == "copy":
        stage_copy(sys.argv[2].split(","))
    elif mode == "consolidate":
        stage_consolidate()
    elif mode == "cleanup":
        stage_cleanup()
