# 27.10. Essen-Umzug Aufgabe 1 (docs/superpowers/plans/2026-10-27-essen-umzug.md): alle Abhängigkeiten der Umzugs-Modelle im Lager,
# je Paket gezählt und gegen Ash geprüft (liegt die Datei unter demselben Pfad schon in G:/Game/Ash/Content?).
# Ändert keine Assets; schreibt die Liste der in Ash fehlenden Pakete nach Saved/lager_essen_umzug.txt.
# Aufruf: ue_remote.py "lager_essen_deps.py" --project AshLager  oder ohne Fenster per -run=pythonscript
# 28.10. Tränke: "lager_essen_deps.py <Liste.txt> <Paket> ..." nimmt nur die genannten Startmodelle und schreibt nach Saved/<Liste.txt>
import collections
import os
import sys
import unreal

ASH = "G:/Game/Ash/Content"
SEEDS = [   # Umzugs-Modelle nach dem Einsortieren (Vendor) und dem Verschieben der Eigenbauten (lager_essen_umziehen.py)
    "/Game/Vendor/ScavengersLootPack/Meshes/Food/SM_Meat", "/Game/Vendor/ScavengersLootPack/Meshes/Food/SM_Meat_02",
    "/Game/Vendor/HouseForge_01/Viking_Village_Props/Meshes/Props/FishnMeat/SM_Fish_01a",
    "/Game/Vendor/HouseForge_01/Viking_Village_Props/Meshes/Props/FishnMeat/SM_Fish_01c",
    "/Game/Vendor/Ship/Food/Meshes/SM_Food_Fish",
]
ar = unreal.AssetRegistryHelpers.get_asset_registry()
eal = unreal.EditorAssetLibrary
SEEDS += [a.split(".")[0] for a in eal.list_assets("/Game/Ash/Items/Food", True, False)]
SEEDS += [a.split(".")[0] for a in eal.list_assets("/Game/Vendor/ScavengersLootPack/Meshes/Health", True, False)]
SEEDS = sorted(set(SEEDS))
LISTE = "G:/AshLager/AshLager/Saved/lager_essen_umzug.txt"   # alle Pakete, die nach Ash fehlen (für die Kopie)
if len(sys.argv) > 2:
    LISTE, SEEDS = "G:/AshLager/AshLager/Saved/" + sys.argv[1], sys.argv[2:]
opts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True,
                                             include_searchable_names=False, include_soft_management_references=False,
                                             include_hard_management_references=False)
seen, todo = set(SEEDS), list(SEEDS)
while todo:
    for d in ar.get_dependencies(todo.pop(), opts) or []:
        d = str(d)
        if d.startswith("/Game/") and d not in seen:
            seen.add(d)
            todo.append(d)
gruppen = collections.defaultdict(lambda: [0, 0])
fehlen = []
for p in sorted(seen):
    if not os.path.exists(ASH + p[len("/Game"):] + ".uasset"):
        fehlen.append(p)
    teile = p.split("/")
    k = "/".join(teile[:4] if teile[2] in ("Vendor", "Ash") else teile[:3])
    in_ash = os.path.exists(ASH + p[len("/Game"):] + ".uasset")
    gruppen[k][0] += 1
    gruppen[k][1] += in_ash
    if not in_ash and teile[2] in ("Vendor",):
        unreal.log_warning(f"ASH-DEPS fehlt-in-Ash {p}")
for k, (n, da) in sorted(gruppen.items()):
    unreal.log_warning(f"ASH-DEPS {k}: {n} Pakete, davon {da} schon in Ash")
fremd = [p for p in fehlen if not p.startswith(("/Game/Vendor/", "/Game/Ash/"))]   # liegt nicht unter Vendor/Ash -> erst einsortieren
for p in fremd:
    unreal.log_warning(f"ASH-DEPS ausserhalb {p}")
open(LISTE, "w", encoding="utf-8").write("\n".join(fehlen) + "\n")
unreal.log_warning(f"ASH-DEPS seeds={len(SEEDS)} gesamt={len(seen)} fehlen_in_Ash={len(fehlen)} ausserhalb={len(fremd)} liste={LISTE}")
