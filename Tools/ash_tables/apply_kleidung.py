# Kleidung (Plan docs/superpowers/plans/2026-10-25-kleidung.md, Aufgabe 3): Zuordnung Gegenstand -> sichtbares Modell am MetaHuman.
# Quelle: Tools/ash_tables/ash_kleidung.csv (row, slot, mesh, mask, material, note)
#   row      = Gegenstands-Zeile in DT_Items (z. B. Ash_Cloth_Leather_Body)
#   slot     = Body | Legs | Feet  (Bauteile AshCloth_Body/Legs/Feet; ESRPG-Slots Body/Pants/Feet)
#   mesh     = Skelett-Modell (/Game/...), mask = Ausblend-Maske in der Körper-UV (Texture2D, leer = weiß), material = eigene
#              Material-Instanz fürs Modell (leer = Material des Modells), note = nur für Menschen
# Ziel: die fünf gleichlangen Listen Zeilen/Plaetze/Modelle/Masken/Materialien in den Vorgaben von AC_AshKleidung (Entscheidung
#   Aufgabe 3: Listen im Bauteil statt DataTable + eigener Struktur – Struktur-Glieder ließen sich nur per Oberflächen-Automatik anlegen),
#   dazu Weiss = T_AshClothMask_White, Unsichtbar = M_AshUnsichtbar, Bruche = MI_AshBruche_Leinen (knielange Leinenhose aus der
#   Cultist-Stoffhose, Standard seit 25.10. abends), BrucheMaske = T_AshClothMask_Knee (Becken, Oberschenkel, Bauch zwischen Saum und Bund).
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/ash_tables/apply_kleidung.py [--dry] [--check]"
#   --dry:   zeigt je Zeile, was eingespielt würde, ändert nichts.
#   --check: prüft nur (Dateien vorhanden, Listen im Bauteil = CSV) -> ASH-KLEIDUNG PASSED/FAILED.
import csv
import os
import sys

import unreal

TAG = "ASH-KLEIDUNG"
HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = "/Game/Ash/Characters/Player/Kleidung"
AC = f"{FOLDER}/AC_AshKleidung"
FEST = {"Weiss": f"{FOLDER}/T_AshClothMask_White", "Unsichtbar": f"{FOLDER}/M_AshUnsichtbar", "Bruche": f"{FOLDER}/MI_AshBruche_Leinen", "BrucheMaske": f"{FOLDER}/T_AshClothMask_Knee"}
SLOTS = ("Body", "Legs", "Feet", "Head", "Hands")   # Head seit 27.10. (Test-Helm)
eal = unreal.EditorAssetLibrary
dry, check = "--dry" in sys.argv, "--check" in sys.argv

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")


def rows():
    out = list(csv.DictReader(open(os.path.join(HERE, "ash_kleidung.csv"), encoding="utf-8")))
    bad = [r["row"] for r in out if r["slot"] not in SLOTS or not r["mesh"].startswith("/Game/")]
    if bad:
        raise RuntimeError(f"{TAG}: Zeilen mit falschem slot oder mesh: {bad}")
    return out


rs = rows()
fehlt = [(r["row"], k, r[k]) for r in rs for k in ("mesh", "mask", "material") if r[k] and not eal.does_asset_exist(r[k])]
fehlt += [(n, "fest", p) for n, p in FEST.items() if not eal.does_asset_exist(p)]
if dry:
    for r in rs:
        print(f"{TAG} {r['row']}: {r['slot']} -> {r['mesh']} | Maske {r['mask'] or '-'} | Material {r['material'] or '-'}")
    print(f"{TAG} dry: {len(rs)} Zeilen, fehlende Dateien: {fehlt or 'keine'}")
    sys.exit(0)

bp = eal.load_asset(AC) if eal.does_asset_exist(AC) else None
if bp is None:
    print(f"{TAG} {'FAILED: ' if check else ''}AC_AshKleidung fehlt – erst setup_combat_components.py AC_AshKleidung und add_kleidung.mjs vars")
    sys.exit(0 if check else 1)
cdo = unreal.get_default_object(bp.generated_class())
soll = {
    "Zeilen": [r["row"] for r in rs],
    "Plaetze": [r["slot"] for r in rs],
    "Modelle": [r["mesh"] for r in rs],
    "Masken": [r["mask"] for r in rs],
    "Materialien": [r["material"] for r in rs],
}


def ist(name):
    v = cdo.get_editor_property(name)
    return [(x.get_path_name().split(".")[0] if hasattr(x, "get_path_name") else str(x)) if x else "" for x in v]


if check:
    probleme = [f"fehlt: {m}" for m in fehlt]
    for k, v in soll.items():
        try:
            if ist(k) != v:
                probleme.append(f"{k}: {ist(k)} ≠ CSV")
        except Exception as e:
            probleme.append(f"{k}: {str(e)[:60]}")
    for n, p in FEST.items():
        try:
            w = cdo.get_editor_property(n)
            if not w or w.get_path_name().split(".")[0] != p:
                probleme.append(f"{n} nicht gesetzt")
        except Exception as e:
            probleme.append(f"{n}: {str(e)[:60]}")
    print(f"{TAG} {'FAILED: ' + '; '.join(probleme) if probleme else 'PASSED'}")
    sys.exit(0)

if fehlt:
    raise RuntimeError(f"{TAG}: Dateien fehlen: {fehlt}")
bp.modify()
cdo.set_editor_property("Zeilen", [unreal.Name(x) for x in soll["Zeilen"]])
cdo.set_editor_property("Plaetze", [unreal.Name(x) for x in soll["Plaetze"]])
cdo.set_editor_property("Modelle", [eal.load_asset(x) for x in soll["Modelle"]])
cdo.set_editor_property("Masken", [eal.load_asset(x) if x else None for x in soll["Masken"]])
cdo.set_editor_property("Materialien", [eal.load_asset(x) if x else None for x in soll["Materialien"]])
for n, p in FEST.items():
    cdo.set_editor_property(n, eal.load_asset(p))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eal.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} AC_AshKleidung: {len(rs)} Zeilen eingespielt; Abgleich", "gleich" if all(ist(k) == v for k, v in soll.items()) else "ABWEICHUNG")
puppe = unreal.load_asset("/Game/Ash/Items/AC_AshPuppe")   # 31.10.: die Kleiderpuppe zeigt dieselbe Kleidung (Tools/archiv-altes-ash/setup_kleiderpuppe.py)
if puppe:
    p_cdo = unreal.get_default_object(puppe.generated_class())
    for n in ("Zeilen", "Modelle", "Masken", "Materialien", "Weiss"):
        p_cdo.set_editor_property(n, cdo.get_editor_property(n))
    unreal.BlueprintEditorLibrary.compile_blueprint(puppe)
    eal.save_loaded_asset(puppe, only_if_is_dirty=False)
