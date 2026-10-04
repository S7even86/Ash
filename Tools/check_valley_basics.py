"""Prüft die ESRPG-Grundausstattung von L_AshValley (Tutorial-Abgleich 03.10., bV8HjBMehf8 / GUmaki7LewQ / eGfvr66mA6Q).
Nur lesend: zählt die Actors der Karte über die Asset-Registry (World Partition, ausgelagerte Actors) – lädt keine Karte,
ändert nichts. Aufruf: ue_remote.py "G:/Game/Tools/check_valley_basics.py" --project Ash
Urteil: ASH-VALLEYBASICS PASSED/FAILED (FAILED = Pflichtteil fehlt; HINWEIS-Zeilen sind nur zur Info)."""
import sys
import unreal

TAG = "ASH-VALLEYBASICS"
MAP = sys.argv[1] if len(sys.argv) > 1 else "/Game/Ash/World/Maps/L_AshValley"   # optional andere Karte (neues Tal)
EXT = "/Game/__ExternalActors__" + MAP[len("/Game"):]

reg = unreal.AssetRegistryHelpers.get_asset_registry()
reg.scan_paths_synchronous([EXT], True)
flt = unreal.ARFilter(package_paths=[EXT], recursive_paths=True)
counts = {}
for data in reg.get_assets(flt):
    name = str(data.asset_class_path.asset_name)
    counts[name] = counts.get(name, 0) + 1


def n(*names):
    return sum(v for k, v in counts.items() if any(x.lower() in k.lower() for x in names))


print(f"{TAG} {sum(counts.values())} ausgelagerte Actors, {len(counts)} Klassen")
rules = [
    # (Text, Anzahl, Minimum, Pflicht?)
    ("Respawn-/Startpunkte (PlayerStart, BP_RespawnPoint)", n("PlayerStart", "RespawnPoint"), 2, True),
    ("Navigationsbereich (NavMeshBoundsVolume) für KI und Spawnpunkte", n("NavMeshBoundsVolume"), 1, True),
    ("Karte/Minikarte (BP_MapSelectionVolume)", n("MapSelectionVolume"), 1, False),
    ("Quest-Steuerung (BP_LevelUpdater)", n("LevelUpdater"), 1, False),
    ("Wasser zum Schwimmen (PhysicsVolume mit Water / BP_WaterVolume)", n("PhysicsVolume", "WaterVolume", "WaterBody"), 1, False),
    ("Sperrzone Bauen im Dorf (BP_BlockBuildingZone)", n("BlockBuildingZone"), 1, False),
]
failed = False
for text, have, need, must in rules:
    ok = have >= need
    word = "OK" if ok else ("FEHLT" if must else "HINWEIS fehlt")
    print(f"{TAG} {word}: {text} = {have} (mindestens {need})")
    failed |= must and not ok
for k, v in sorted(counts.items(), key=lambda kv: -kv[1])[:25]:
    print(f"{TAG} Klasse {k} {v}")
print(f"{TAG} {'FAILED' if failed else 'PASSED'}")
