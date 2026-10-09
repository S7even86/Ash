# Bestandsaufnahme (nur lesen) für den ESRPG-Abbau (Entscheidung 0009, Runde 1): welche Assets unter /Game/EasySurvivalRPG
# werden von keinem Ash-Asset (/Game/Ash, rekursiv über harte und weiche Verweise) und keiner Projekteinstellung gebraucht?
# Ausgabe: Zusammenfassung je Ordner ins Log, vollständige Liste nach Ash/Saved/esrpg_unbenutzt.txt. Löscht nichts.
# Aufruf: ue_remote.py G:/Game/Tools/list_esrpg_unused.py --timeout 900   (Editor offen, kein Play)
import configparser
import os
import re
import unreal

TAG = "ASH-ESRPGLIST"
ar = unreal.AssetRegistryHelpers.get_asset_registry()
opts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True,
                                             include_searchable_names=False, include_soft_management_references=True,
                                             include_hard_management_references=True)

# Startpunkte: alle Ash-Pakete + Pakete aus den Projekt-Konfigurationen (GameInstance, Karten, Spielmodus …)
roots = set(str(p).split(".")[0] for p in unreal.EditorAssetLibrary.list_assets("/Game/Ash", recursive=True, include_folder=False))
for ini in ("DefaultEngine.ini", "DefaultGame.ini", "DefaultInput.ini"):
    path = f"G:/Game/Ash/Config/{ini}"
    if os.path.exists(path):
        for m in re.findall(r"(/Game/[A-Za-z0-9_/\-]+)", open(path, encoding="utf-8", errors="ignore").read()):
            roots.add(m.split(".")[0])
print(f"{TAG} Startpakete: {len(roots)}")

used, todo = set(), list(roots)
while todo:
    pkg = todo.pop()
    if pkg in used:
        continue
    used.add(pkg)
    for d in ar.get_dependencies(pkg, opts) or []:
        d = str(d)
        if d.startswith("/Game/") and d not in used:
            todo.append(d)
print(f"{TAG} gebrauchte /Game-Pakete: {len(used)}")

esrpg = sorted(set(str(p).split(".")[0] for p in unreal.EditorAssetLibrary.list_assets("/Game/EasySurvivalRPG", recursive=True, include_folder=False)))
unused = [p for p in esrpg if p not in used]
print(f"{TAG} ESRPG-Pakete: {len(esrpg)}, davon gebraucht {len(esrpg) - len(unused)}, unbenutzt {len(unused)}")

size = lambda p: os.path.getsize("G:/Game/Ash/Content/" + p[len("/Game/"):] + ".uasset") if os.path.exists("G:/Game/Ash/Content/" + p[len("/Game/"):] + ".uasset") else (
    os.path.getsize("G:/Game/Ash/Content/" + p[len("/Game/"):] + ".umap") if os.path.exists("G:/Game/Ash/Content/" + p[len("/Game/"):] + ".umap") else 0)
folders = {}
for p in unused:
    f = "/".join(p.split("/")[:4])
    n, b = folders.get(f, (0, 0))
    folders[f] = (n + 1, b + size(p))
for f, (n, b) in sorted(folders.items(), key=lambda kv: -kv[1][1]):
    print(f"{TAG}   {f}: {n} Pakete, {b / 1e6:.1f} MB")
maps = [p for p in esrpg if os.path.exists("G:/Game/Ash/Content/" + p[len("/Game/"):] + ".umap")]
print(f"{TAG} ESRPG-Karten: {[(m.split('/')[-1], 'gebraucht' if m in used else 'unbenutzt') for m in maps]}")
with open("G:/Game/Ash/Saved/esrpg_unbenutzt.txt", "w", encoding="utf-8") as out:
    out.write("\n".join(unused))
print(f"{TAG} Liste: Ash/Saved/esrpg_unbenutzt.txt ({sum(size(p) for p in unused) / 1e6:.0f} MB)")
