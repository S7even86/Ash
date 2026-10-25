# Charakter-Erstellung (Plan docs/superpowers/plans/2026-10-25-charakter-erstellung-teil1.md, Aufgabe 2): Groom-Bindung je Kopf × Groom.
# Die Plugin-Grooms sind an den Archetyp-Kopf MH_Groom_Head gebunden; für jeden unserer Köpfe braucht jedes Groom eine eigene Bindung
# (GroomBlueprintLibrary.create_new_groom_binding_asset_with_path, Quelle = Archetyp, Ziel = Gesichts-Mesh des Kopfes).
# Liest ash_figur_teile.csv (Köpfe mit asset, Grooms mit asset), schreibt die Bindungen nach
# /Game/Ash/Characters/MetaHumans/Grooms/Bindings/<Groom>_<Kopf> und ash_figur_bindungen.csv (ganz neu, alle Paare).
# Vorhandene Bindungen werden neu gebaut (Kopf K1 wird nach dem Backen ohne Haar ein anderes Mesh).
# Aufruf: ue_remote.py "G:/Game/Tools/figur_bindungen.py [Kopf_K1 ...]" --timeout 600   (Editor offen, kein Play; ohne Argument alle Köpfe)
# Ausgabe: ASH-FIGURBIND <Kopf> × <Groom> ok|FEHLER … ; letzte Zeile ASH-FIGURBIND fertig n/m (FAILED bei Fehlern)
import csv
import os
import sys

import unreal

TAG = "ASH-FIGURBIND"
HERE = "G:/Game/Tools/ash_tables"
ZIEL = "/Game/Ash/Characters/MetaHumans/Grooms/Bindings"
ROOT = "/MetaHumanCharacter/Optional/Grooms"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
nur = [a for a in sys.argv[1:] if a.startswith("Kopf_")]
nur_groom = [a for a in sys.argv[1:] if a.startswith(("Haar_", "Bart_", "Brauen_"))]   # zum Probieren: nur diese Grooms
factory = "--factory" in sys.argv   # Fallback erzwingen (Factory statt GroomLibrary)
teile = list(csv.DictReader(open(os.path.join(HERE, "ash_figur_teile.csv"), encoding="utf-8")))
koepfe = [r for r in teile if r["art"] == "Kopf" and r["asset"] and (not nur or r["row"] in nur)]
grooms = [r for r in teile if r["art"] in ("Haar", "Bart", "Brauen") and r["asset"] and (not nur_groom or r["row"] in nur_groom)]
def finde(endung):
    """Asset-Pfad im Plugin-Groom-Ordner nach Namensende (ohne Laden der anderen Assets)."""
    for p in eal.list_assets(ROOT, recursive=True, include_folder=False):
        if p.split(".")[0].endswith("/" + endung):
            return p.split(".")[0]
    raise RuntimeError(f"{TAG}: {endung} nicht unter {ROOT}")


# Werte wie in Epics Bindungen (Beard_S_Curly_Binding): Quelle = Archetyp-Kopf, Stützpunkte, Abschnitt
vorlage = unreal.load_asset(finde("Beard_S_Curly_Binding"))
quelle = vorlage.get_editor_property("source_skeletal_mesh") or unreal.load_asset(finde("MH_Groom_Head"))
punkte = vorlage.get_editor_property("num_interpolation_points")
abschnitt = vorlage.get_editor_property("matching_section")
print(f"{TAG} Archetyp: {quelle.get_path_name()}")
print(f"{TAG} Vorlage: Stützpunkte {punkte}, Abschnitt {abschnitt}; {len(koepfe)} Köpfe × {len(grooms)} Grooms")

alt = [b for b in csv.DictReader(open(os.path.join(HERE, "ash_figur_bindungen.csv"), encoding="utf-8"))]
alt = [b for b in alt if koepfe and b["kopf"] not in [k["row"] for k in koepfe]]   # andere Köpfe behalten
neu, fehler = [], 0
for k in koepfe:
    ziel = unreal.load_asset(k["asset"])
    if ziel is None:
        print(f"{TAG} {k['row']}: Gesichts-Mesh fehlt {k['asset']}"); fehler += len(grooms); continue
    for g in grooms:
        groom = unreal.load_asset(g["asset"])
        name = f"{g['asset'].split('/')[-1]}_{k['row']}"
        pfad = f"{ZIEL}/{name}"
        try:
            if eal.does_asset_exist(pfad):
                eal.delete_asset(pfad)
            lib = getattr(unreal, "GroomLibrary", None)
            if not factory and lib is not None and hasattr(lib, "create_new_groom_binding_asset_with_path"):
                b = lib.create_new_groom_binding_asset_with_path(pfad, groom, ziel, punkte, quelle, abschnitt)   # (Pfad, Groom, Ziel-Mesh, Stützpunkte, Quell-Mesh, Abschnitt)
            else:
                # Fallback: Bindung über die Factory anlegen, Felder wie in der Vorlage setzen, dann bauen
                ordner, name_ = pfad.rsplit("/", 1)
                b = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name_, ordner, unreal.GroomBindingAsset, unreal.GroomBindingFactory())
                b.set_editor_property("groom", groom)
                b.set_editor_property("target_skeletal_mesh", ziel)
                b.set_editor_property("source_skeletal_mesh", quelle)
                b.set_editor_property("num_interpolation_points", punkte)
                b.set_editor_property("matching_section", abschnitt)
                b.set_editor_property("target_binding_attribute", vorlage.get_editor_property("target_binding_attribute"))
            if b is None:
                raise RuntimeError("Rückgabe None")
            # create_new_groom_binding_asset_with_path baut die Bindung gleich mit; build() bräuchte einen Fertig-Delegaten
            eal.save_loaded_asset(b, only_if_is_dirty=False)
            ok = b.is_valid() if hasattr(b, "is_valid") else True
            print(f"{TAG} {k['row']} × {g['row']} {'ok' if ok else 'FEHLER ungültig'} -> {pfad}")
            if not ok:
                fehler += 1
            neu.append({"kopf": k["row"], "groom": g["row"], "binding": pfad})
        except Exception as e:
            fehler += 1
            print(f"{TAG} {k['row']} × {g['row']} FEHLER {e}")
with open(os.path.join(HERE, "ash_figur_bindungen.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["kopf", "groom", "binding"])
    w.writeheader()
    for b in alt + neu:
        w.writerow(b)
print(f"{TAG} {'FAILED' if fehler else 'fertig'} {len(neu)}/{len(koepfe) * len(grooms)} ({fehler} Fehler)")
