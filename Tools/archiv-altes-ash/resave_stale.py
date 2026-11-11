# Nach dem Content-Umzug (Spec v2 §3.1): findet Pakete, deren Dateien noch alte Pfade enthalten
# (/Game/Megascans/, /Game/Meshes/ … /Game/Ash/Maps/), lädt sie (die [CoreRedirects] in DefaultEngine.ini
# lösen die alten Pfade auf) und speichert sie neu, damit die neuen Pfade fest drinstehen.
# Externe Actor-Pakete (__ExternalActors__) und fremde Karten werden nur gezählt, nicht gespeichert.
import os
import unreal

EAL = unreal.EditorAssetLibrary
ELS = unreal.EditorLoadingAndSavingUtils
CONTENT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
OLD = [f"/Game/{d}/".encode() for d in ("Audio", "Blueprints", "Cinematics", "Effects", "Environment", "Maps", "Materials",
                                        "Megascans", "Meshes", "MSPresets", "PhysMat", "Textures", "ThirdParty", "Ash/Maps")]

def scan():
    hits = []
    for root, _, files in os.walk(CONTENT):
        for f in files:
            if not f.endswith((".uasset", ".umap")):
                continue
            path = os.path.join(root, f)
            with open(path, "rb") as fh:
                data = fh.read()
            if any(o in data for o in OLD):
                rel = os.path.relpath(path, CONTENT).replace("\\", "/")
                hits.append("/Game/" + rel.rsplit(".", 1)[0])
    return hits

def area(pkg):
    return "external" if "/__External" in pkg else "normal"

before = scan()
print("ASH-STALE before:", len(before), {a: sum(1 for p in before if area(p) == a) for a in ("normal", "external")})
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
saved, skipped = 0, []
for pkg in before:
    if area(pkg) == "external":
        continue
    name = pkg.rsplit("/", 1)[1]
    if world and world.get_outermost().get_name() == pkg:
        ok = ELS.save_packages([world.get_outermost()], False)
    elif EAL.find_asset_data(f"{pkg}.{name}").asset_class_path.asset_name == "World":
        skipped.append(pkg)
        continue
    else:
        ok = EAL.save_asset(f"{pkg}.{name}", False) if EAL.load_asset(f"{pkg}.{name}") else False
    saved += 1 if ok else 0
    if not ok:
        skipped.append(pkg)
after = scan()
print("ASH-STALE saved:", saved, "skipped:", skipped[:20])
print("ASH-STALE after:", len(after), {a: sum(1 for p in after if area(p) == a) for a in ("normal", "external")})
for p in [p for p in after if area(p) == "normal"][:30]:
    print("ASH-STALE left:", p)
