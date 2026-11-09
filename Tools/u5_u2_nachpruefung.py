# U5 u2 Nachprüfung (09.11.): umgezogene Pakete laden; Skelett-Meshes, Grooms und alle Pakete mit Verweis auf /MetaHumanCharacter/ einmal speichern (Umleitung wird fest),
# fehlende Verweise über die Asset-Registry zählen. Zeitschranke: Argument HH:MM in ZEITSCHRANKE (Datei), Standard 21:14.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u2_nachpruefung.py" --project Ash --timeout 150
import datetime
import os
import unreal

LISTE = "H:/ASH/Saved/u5_u2/kopiert.txt"
AUSGABE = "H:/ASH/Saved/u5_u2/_nachpruefung.txt"
SCHRANKE = "21:14"
try:
    SCHRANKE = open("H:/ASH/Saved/u5_u2/ZEITSCHRANKE", encoding="utf-8").read().strip() or SCHRANKE
except OSError:
    pass
h, m = (int(x) for x in SCHRANKE.split(":"))
ENDE = datetime.datetime.now().replace(hour=h, minute=m, second=0, microsecond=0)
SPEICHERN = ("SkeletalMesh", "GroomAsset", "GroomBindingAsset")

zeilen = []


def p(*a):
    s = " ".join(str(x) for x in a)
    zeilen.append(s)
    print(s)


def zeit_um():
    return datetime.datetime.now() >= ENDE


pkgs = []
for z in open(LISTE, encoding="utf-8"):
    z = z.strip()
    if not z or z.startswith("#") or not z.endswith(".uasset"):
        continue
    rel = os.path.relpath(z, "H:/ASH/Content").replace("\\", "/")
    pkgs.append("/Game/" + rel[:-7])
pkgs = sorted(set(pkgs))
p(f"u2-Nachpruefung: {len(pkgs)} Pakete, Schranke {SCHRANKE}")

AR = unreal.AssetRegistryHelpers.get_asset_registry()
AR.scan_paths_synchronous(["/Game/MetaHumans", "/Game/Ash/Characters", "/Game/Vendor"], True)
klasse = {}
for pkg in pkgs:
    daten = AR.get_assets_by_package_name(pkg)
    klasse[pkg] = [str(d.asset_class_path.asset_name) for d in daten]

# 1 fehlende Verweise (Registry, harte Paketverweise)
opt = unreal.AssetRegistryDependencyOptions(include_soft_package_references=False, include_hard_package_references=True,
                                            include_searchable_names=False, include_soft_management_references=False,
                                            include_hard_management_references=False)
fehlend = {}
for pkg in pkgs:
    for dep in AR.get_dependencies(pkg, opt) or []:
        d = str(dep)
        if d.startswith("/Script/") or d.startswith("/Engine/"):
            continue
        if not AR.get_assets_by_package_name(d) and not os.path.exists("H:/ASH/Content/" + d[6:] + ".uasset"):
            fehlend.setdefault(d, []).append(pkg)
p(f"u2-Nachpruefung: fehlende harte Verweise: {len(fehlend)}")
for d, von in sorted(fehlend.items())[:40]:
    p(f"  FEHLT {d} <- {len(von)} Pakete, z.B. {von[0]}")

# 2 Skelett-Meshes und Grooms laden und speichern (Priorität: MetaHumans, Köpfe, Grooms, Kleidung, Vendor)
def rang(pkg):
    for i, w in enumerate(("/Game/MetaHumans/MH_Ash_M", "/Game/Ash/Characters/MetaHumans/Koepfe", "/Game/Ash/Characters/MetaHumans/Grooms",
                           "/Game/MetaHumans/Common", "/Game/Ash/Characters/Player", "/Game/Vendor")):
        if pkg.startswith(w):
            return i
    return 9


def verweist_auf_plugin(pkg):
    f = "H:/ASH/Content/" + pkg[6:] + ".uasset"
    try:
        with open(f, "rb") as h:
            return b"/MetaHumanCharacter/" in h.read()
    except OSError:
        return False


zu_speichern = sorted((pkg for pkg in pkgs if any(k in SPEICHERN for k in klasse.get(pkg, [])) or verweist_auf_plugin(pkg)), key=rang)
p(f"u2-Nachpruefung: zu speichern (Skelett-Meshes, Grooms, Bindungen): {len(zu_speichern)}")
gespeichert, lade_fehler, speicher_fehler, offen = [], [], [], []
for pkg in zu_speichern:
    if zeit_um():
        offen.append(pkg)
        continue
    obj = unreal.EditorAssetLibrary.load_asset(pkg)
    if obj is None:
        lade_fehler.append(pkg)
        continue
    try:
        if unreal.EditorAssetLibrary.save_loaded_asset(obj, False):
            gespeichert.append(pkg)
        else:
            speicher_fehler.append(pkg)
    except Exception as e:  # noqa: BLE001
        speicher_fehler.append(f"{pkg} ({e.__class__.__name__})")
p(f"u2-Nachpruefung: gespeichert {len(gespeichert)}, Ladefehler {len(lade_fehler)}, Speicherfehler {len(speicher_fehler)}, wegen Zeit offen {len(offen)}")
with open("H:/ASH/Saved/u5_u2/_gespeichert.txt", "w", encoding="utf-8") as f:
    f.write(chr(10).join(gespeichert) + chr(10))
for x in lade_fehler[:20]:
    p("  LADEFEHLER", x)
for x in speicher_fehler[:20]:
    p("  SPEICHERFEHLER", x)

# 3 restliche Pakete nur laden (bis zur Schranke)
rest = [pkg for pkg in pkgs if pkg not in zu_speichern]
geladen = rest_fehler = 0
rest_offen = []
for pkg in rest:
    if zeit_um():
        rest_offen.append(pkg)
        continue
    if unreal.EditorAssetLibrary.load_asset(pkg) is None:
        rest_fehler += 1
        p("  LADEFEHLER", pkg)
    else:
        geladen += 1
p(f"u2-Nachpruefung: übrige Pakete geladen {geladen}, Ladefehler {rest_fehler}, wegen Zeit offen {len(rest_offen)}")
with open("H:/ASH/Saved/u5_u2/_offen_nach_schranke.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(offen + rest_offen) + "\n")
with open(AUSGABE, "w", encoding="utf-8") as f:
    f.write("\n".join(zeilen) + "\n")
p("u2-Nachpruefung: fertig")
