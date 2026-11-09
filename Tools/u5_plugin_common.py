# U5 u2 (09.11.): Die MetaHuman-Plugin-Pakete, auf die der Ash-MetaHuman verweist und die H:\ASH unter
# /Game/MetaHumans/Common noch nicht hat, pfadgleich aus dem Engine-Plugin nach Common kopieren (samt Hülle im Plugin).
# Danach greift in H:\ASH die Umleitung /MetaHumanCharacter/... → /Game/MetaHumans/Common/ (DefaultEngine.ini).
# Nichts wird überschrieben. Aufruf: python -I Tools/u5_plugin_common.py [--kopieren]   (Liste: H:/ASH/Saved/u5_u2/plugin_kopiert.txt)
import os
import re
import shutil
import sys

PLUGIN = "G:/Unreal Engine/UE_5.8/Engine/Plugins/MetaHuman/MetaHumanCharacter/Content"
COMMON = "H:/ASH/Content/MetaHumans/Common"
LISTE = "H:/ASH/Saved/u5_u2/fremde_verweise.txt"   # aus Tools/u5_deps_offline.py
PF = re.compile(rb"/MetaHumanCharacter/[A-Za-z0-9_\-./]+")


def pdatei(pkg):
    q = os.path.join(PLUGIN, pkg[len("/MetaHumanCharacter/"):]) + ".uasset"
    return q if os.path.exists(q) else None


def cdatei(pkg):
    return os.path.exists(os.path.join(COMMON, pkg[len("/MetaHumanCharacter/"):]) + ".uasset")


seeds = set()
for zeile in open(LISTE, encoding="utf-8"):
    pkg = zeile.split("\t")[0].split(".")[0]
    if pkg.startswith("/MetaHumanCharacter/") and not cdatei(pkg) and pdatei(pkg):
        seeds.add(pkg)
seen, todo = set(), sorted(seeds)
while todo:
    pkg = todo.pop()
    if pkg in seen or cdatei(pkg):
        continue
    f = pdatei(pkg)
    if not f:
        continue
    seen.add(pkg)
    with open(f, "rb") as h:
        for m in PF.findall(h.read()):
            r = m.decode().split(".")[0].rstrip("/")
            if r != pkg and r not in seen:
                todo.append(r)
mb = sum(os.path.getsize(pdatei(p)[:-7] + e) for p in seen for e in (".uasset", ".uexp", ".ubulk", ".uptnl") if os.path.exists(pdatei(p)[:-7] + e)) / 2**20
print(f"U5-PLUGIN {len(seeds)} fehlende Zielpfade, Hülle {len(seen)} Pakete, {mb:.0f} MB")
for p in sorted(seen):
    print("  ", p)
if "--kopieren" in sys.argv:
    n = 0
    with open("H:/ASH/Saved/u5_u2/plugin_kopiert.txt", "w", encoding="utf-8") as liste:
        for p in sorted(seen):
            f = pdatei(p)
            for e in (".uasset", ".uexp", ".ubulk", ".uptnl"):
                q = f[:-7] + e
                if not os.path.exists(q):
                    continue
                z = os.path.join(COMMON, p[len("/MetaHumanCharacter/"):]) + e
                if os.path.exists(z):
                    continue
                os.makedirs(os.path.dirname(z), exist_ok=True)
                shutil.copy2(q, z)
                liste.write(z + "\n")
                n += 1
    print(f"U5-PLUGIN KOPIERT {n} Dateien nach {COMMON}")
