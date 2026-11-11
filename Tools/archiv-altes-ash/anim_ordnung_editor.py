"""Ordnung bei den Animationen – Ausführung im Editor (Plan aus Tools/anim_ordnung.py = Ash/Saved/anim_plan.json).
Aufruf (kein Play): ue_remote.py "G:/Game/Tools/anim_ordnung_editor.py <teil> [von bis]" --project Ash
  archiv [von bis]   Unbenutzte Clips nach /Game/Ash/_Archiv/Animations/… verschieben (Index-Bereich des Plans, z. B. 0 200 – in Stücken, RAM)
  zeilen             Tabellenzeilen löschen, die nur auf archivierte Clips zeigen und nirgends benutzt werden (Vorgaben, ESRPG, Skripte).
                     ACHTUNG 20.10.: ESRPG-Blueprints nennen Zeilen per Namen im Graphen – vorher Binär-Suche in allen .uasset (siehe docs/reference/animationen.md)
  umbenennen [von bis]  Benutzte Clips/BlendSpaces/Zielversätze/Montagen umbenennen (im gleichen Ordner)
  verweise           Umleitungen auflösen: alle Verweisenden laden und neu speichern, Umleitungen ohne Verweise löschen
  pruefen            Zählt Umleitungen und fehlende Ziele
Jeder Teil speichert sofort. Nach dem Lauf: Tools/anim_namen.json gilt für die Skripte (mh()/eb_pose()/sed)."""
import json
import sys
import unreal

TAG = "ASH-ORDNUNG"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
PART = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
VON = int(sys.argv[2]) if len(sys.argv) > 2 else 0
BIS = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 6
eal = unreal.EditorAssetLibrary
reg = unreal.AssetRegistryHelpers.get_asset_registry()
plan = json.load(open("G:/Game/Ash/Saved/anim_plan.json", encoding="utf-8"))
ANIM = "/Game/Ash/Characters/Animations"
ARCHIV = "/Game/Ash/_Archiv/Animations"


def verschieben(paare, label):
    ok, weg, fehl = 0, 0, []
    for i, (alt, neu) in enumerate(paare):
        if not eal.does_asset_exist(alt):
            if eal.does_asset_exist(neu):
                ok += 1
            else:
                weg += 1
            continue
        if eal.does_asset_exist(neu):
            fehl.append((alt, "Ziel existiert schon"))
            continue
        if eal.rename_asset(alt, neu):
            ok += 1
        else:
            fehl.append((alt, "rename_asset False"))
        if (i + 1) % 60 == 0:
            unreal.SystemLibrary.collect_garbage()
    unreal.SystemLibrary.collect_garbage()
    print(TAG, label, "ok", ok, "schon weg", weg, "Fehler", len(fehl), fehl[:8])


if PART == "archiv":
    verschieben(plan["archiv"][VON:BIS], f"archiv {VON}..{BIS}")

if PART == "umbenennen":
    verschieben(plan["umbenennen"][VON:BIS], f"umbenennen {VON}..{BIS}")

if PART == "zeilen":
    import csv, io
    E = json.load(open("G:/Game/Ash/Saved/anim_ergebnis.json", encoding="utf-8"))
    archiv_pfade = {a for a, _ in plan["archiv"]}
    loeschen = set()
    for e in E:
        if e["pfad"] in archiv_pfade:
            for r in e["zeilen"]:
                if r not in e["zeilen_ok"]:
                    loeschen.add(r)
    dt = unreal.load_asset(f"{ANIM}/DT_AshAnimations_Player")
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    vorher = len(rows) - 1
    rows = [rows[0]] + [r for r in rows[1:] if r[0] not in loeschen]
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    dt.modify()
    print(TAG, "zeilen: gelöscht", len(loeschen), "von", vorher, "->", len(rows) - 1, eal.save_loaded_asset(dt, only_if_is_dirty=False))
    json.dump(sorted(loeschen), open("G:/Game/Ash/Saved/anim_zeilen_geloescht.json", "w", encoding="utf-8"), indent=0)

if PART in ("verweise", "pruefen"):
    umleitungen = []
    for d in reg.get_assets_by_path(ANIM, True):
        if str(d.asset_class_path.asset_name) == "ObjectRedirector":
            umleitungen.append(str(d.package_name))
    print(TAG, "Umleitungen", len(umleitungen))
    if PART == "verweise":
        opt = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True, include_searchable_names=False, include_soft_management_references=False, include_hard_management_references=False)
        verweisende = set()
        for u in umleitungen:
            for r in reg.get_referencers(u, opt) or []:
                r = str(r)
                if r != u and not r.startswith("/Game/Ash/_Archiv/"):
                    verweisende.add(r)
        print(TAG, "Verweisende Pakete", len(verweisende))
        gespeichert, fehl = 0, []
        for i, r in enumerate(sorted(verweisende)):
            a = unreal.load_asset(r)
            if a is None:
                fehl.append(r); continue
            a.modify()
            if eal.save_loaded_asset(a, only_if_is_dirty=False):
                gespeichert += 1
            else:
                fehl.append(r)
            if (i + 1) % 40 == 0:
                unreal.SystemLibrary.collect_garbage()
        print(TAG, "neu gespeichert", gespeichert, "Fehler", len(fehl), fehl[:10])
        # Umleitungen ohne Verweise löschen
        geloescht, bleiben = 0, []
        for u in umleitungen:
            rest = [str(r) for r in (reg.get_referencers(u, opt) or []) if str(r) != u]
            if rest:
                bleiben.append((u, rest[:3]))
                continue
            if eal.delete_asset(u):
                geloescht += 1
        print(TAG, "Umleitungen gelöscht", geloescht, "bleiben", len(bleiben), bleiben[:10])
