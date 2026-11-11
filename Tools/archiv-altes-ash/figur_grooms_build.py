# Charakter-Erstellung (Plan Teil 1, Aufgabe 2): je Kopf und Frisur eine vom Creator angepasste Groom-Kopie samt Bindung.
# Warum: Plugin-Grooms liegen auf dem Archetyp-Kopf; eine Übertragung über den Archetyp verschiebt sie (Befund 25.10.). Der Creator passt
# ein gewähltes Groom beim Zusammenbau ans Gesicht an und legt die Kopie unter <Asset>/Unpacked/<Name>/Grooms ab (so entstand
# /Game/MetaHumans/MH_Ash_M/Grooms/GroomAsset_0). Deshalb: Wegwerf-Kopie des Kopfes mit genau einer Frisur bauen, Groom + MI_WI-Materialien
# nach /Game/Ash/Characters/MetaHumans/Grooms/<Kopf>/ verschieben, Bindung direkt an das kahle Kopf-Gesicht (ohne Quell-Kopf), Kopie löschen.
# Aufruf: ue_remote.py "G:/Game/Tools/figur_grooms_build.py K1 [Haar_BuzzCut ...]" --timeout 1800   (Editor offen, kein Play)
#   ohne Groom-Argumente: alle Haar/Bart/Brauen-Zeilen mit Plugin-Asset aus ash_figur_teile.csv.
# Schreibt ash_figur_bindungen.csv (Zeilen des Kopfes neu) und ash_figur_grooms.csv (kopf,groom,asset = angepasste Kopie).
# Ausgabe: ASH-GROOMBUILD … ; letzte Zeile ASH-GROOMBUILD fertig n/m | FAILED
import csv
import os
import sys
import time

import unreal

TAG = "ASH-GROOMBUILD"
HERE = "G:/Game/Tools/ash_tables"
KOEPFE = "/Game/Ash/Characters/MetaHumans/Koepfe"
GROOMS = "/Game/Ash/Characters/MetaHumans/Grooms"
TMP = f"{KOEPFE}/Tmp"
WI_ROOT = "/MetaHumanCharacter/Optional/Grooms/Bindings"
SLOT = {"Haar": "Hair", "Bart": "Beard", "Brauen": "Eyebrows"}
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
kopf = sys.argv[1] if len(sys.argv) > 1 else "K1"
nur = [a for a in sys.argv[2:] if a.startswith(("Haar_", "Bart_", "Brauen_"))]
teile = list(csv.DictReader(open(os.path.join(HERE, "ash_figur_teile.csv"), encoding="utf-8")))
kopfzeile = next((r for r in teile if r["row"] == f"Kopf_{kopf}"), None)
if not kopfzeile or not kopfzeile["asset"]:
    raise RuntimeError(f"{TAG}: Kopf_{kopf} fehlt in der Tabelle")
face = unreal.load_asset(kopfzeile["asset"])
grooms = [r for r in teile if r["art"] in SLOT and r["asset"].startswith("/MetaHumanCharacter") and (not nur or r["row"] in nur)]
wi_alle = [p.split(".")[0] for p in eal.list_assets(WI_ROOT, recursive=True, include_folder=False)]


def wi_fuer(groom_name):
    hits = [p for p in wi_alle if p.endswith("/WI_" + groom_name)]
    if not hits:
        raise RuntimeError(f"{TAG}: Garderoben-Stück WI_{groom_name} fehlt")
    return unreal.load_asset(hits[0])


def warte_bis(pfad, sekunden=20):
    for _ in range(sekunden * 2):
        if eal.does_asset_exist(pfad):
            return True
        time.sleep(0.5)
    return False


ergebnis, fehler = [], 0
eal.make_directory(f"{GROOMS}/{kopf}")
# Reste eines abgebrochenen Laufs (Absturz 25.10. 22:05 bei knappem Speicher) wegräumen
if eal.does_directory_exist(f"{TMP}/Unpacked"):
    eal.delete_directory(f"{TMP}/Unpacked")
    print(f"{TAG} alte Tmp/Unpacked-Reste gelöscht")


def speicher():
    try:
        st = unreal.SystemLibrary.get_memory_stats() if hasattr(unreal.SystemLibrary, "get_memory_stats") else None
        return f"{st}" if st else ""
    except Exception:
        return ""

def schreibe_tabellen():
    """Bindungen und angepasste Groom-Kopien des Kopfes in die CSV (Zeilen der gebauten Grooms ersetzen, Rest behalten)."""
    fertig = [e["groom"] for e in ergebnis]
    bpath = os.path.join(HERE, "ash_figur_bindungen.csv")
    alt = [b for b in csv.DictReader(open(bpath, encoding="utf-8")) if not (b["kopf"] == f"Kopf_{kopf}" and b["groom"] in fertig)]
    with open(bpath, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["kopf", "groom", "binding"]); w.writeheader()
        for b in alt + [{"kopf": e["kopf"], "groom": e["groom"], "binding": e["binding"]} for e in ergebnis]:
            w.writerow(b)
    gpath = os.path.join(HERE, "ash_figur_grooms.csv")
    alt = []
    if os.path.exists(gpath):
        alt = [g for g in csv.DictReader(open(gpath, encoding="utf-8")) if not (g["kopf"] == f"Kopf_{kopf}" and g["groom"] in fertig)]
    with open(gpath, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["kopf", "groom", "asset", "materialien"]); w.writeheader()
        for g in alt + [{"kopf": e["kopf"], "groom": e["groom"], "asset": e["asset"], "materialien": e["materialien"]} for e in ergebnis]:
            w.writerow(g)


for r in grooms:
    gname = r["asset"].split("/")[-1]
    slot = SLOT[r["art"]]
    tmp_name = f"Tmp_{kopf}_{gname}"
    tmp = f"{TMP}/{tmp_name}"
    t0 = time.time()
    try:
        if eal.does_asset_exist(tmp):
            eal.delete_asset(tmp)
        if eal.does_directory_exist(f"{TMP}/Unpacked/{tmp_name}"):
            eal.delete_directory(f"{TMP}/Unpacked/{tmp_name}")
        if not eal.duplicate_asset(f"{KOEPFE}/MH_Ash_M_{kopf}", tmp):
            raise RuntimeError("Kopie nicht angelegt")
        mh = unreal.load_asset(tmp)
        if not sub.try_add_object_to_edit(mh):
            raise RuntimeError("try_add_object_to_edit False")
        col = sub.get_preview_collection(mh)
        inst = col.get_editor_property("default_instance")
        wi = wi_fuer(gname)
        keys = [k for k in col.get_item_keys_for_slot(slot) if gname in str(col.get_item_display_name(k))]
        if not keys:
            ok = col.try_add_item_from_wardrobe_item(slot, wi)   # (bool, Schlüssel) – zwei Argumente
            key = ok[1] if isinstance(ok, tuple) and len(ok) > 1 else None
            if key is None:
                keys = [k for k in col.get_item_keys_for_slot(slot) if gname in str(col.get_item_display_name(k))]
                key = keys[0] if keys else None
            if key is None:
                raise RuntimeError(f"Stück {gname} nicht in die Sammlung bekommen ({ok})")
        else:
            key = keys[0]
        # genau dieses Groom im Slot, alle anderen Haar-Slots leer (das Gesicht wird am Ende nicht verwendet)
        leer = unreal.MetaHumanPaletteItemKey()
        for s in ("Hair", "Eyebrows", "Beard", "Mustache"):
            inst.set_single_slot_selection(s, leer)
        inst.set_single_slot_selection(slot, key)
        sub.on_edit_preview_collection(mh)
        params = unreal.MetaHumanCharacterEditorBuildParameters()
        params.set_editor_property("name_override", tmp_name)
        params.set_editor_property("pipeline_type", unreal.MetaHumanDefaultPipelineType.OPTIMIZED)
        params.set_editor_property("pipeline_quality", unreal.MetaHumanQualityLevel.HIGH)
        sub.build_meta_human(mh, params)
        sub.remove_object_to_edit(mh)
        unpacked = f"{TMP}/Unpacked/{tmp_name}"
        eal.save_directory(unpacked, only_if_is_dirty=False, recursive=True)
        gefunden = [p.split(".")[0] for p in eal.list_assets(f"{unpacked}/Grooms", recursive=False, include_folder=False)]
        # nach Klasse wählen: der Creator nennt Groom und Bindung nicht einheitlich (Bürstenschnitt: Bindung heißt Hair_S_BrushCut,
        # Groom GroomAsset_0); daneben liegen immer die Wimpern (fest gewählt) -> GroomAsset, kein Eyelashes*
        groom_out = [p for p in gefunden if isinstance(unreal.load_asset(p), unreal.GroomAsset) and not p.split("/")[-1].startswith("Eyelashes")]
        mats = [p for p in gefunden if p.split("/")[-1].startswith("MI_WI_" + gname)]
        if len(groom_out) != 1:
            raise RuntimeError(f"erwartet genau ein Groom (ohne Wimpern) in {unpacked}/Grooms, gefunden {groom_out} aus {gefunden}")
        # Groom + Materialien in den Kopf-Ordner, mit sprechendem Namen
        # Groom + Materialien als Kopie unter eigenem Namen <Groom>_<Kopf> (Umbenennen scheiterte an Altobjekten gleichen Namens)
        ziel_groom = f"{GROOMS}/{kopf}/{gname}_{kopf}"
        if eal.does_asset_exist(ziel_groom) and not eal.delete_asset(ziel_groom):
            raise RuntimeError(f"alte Kopie {ziel_groom} ließ sich nicht löschen")
        if not eal.duplicate_asset(groom_out[0], ziel_groom):
            raise RuntimeError(f"Kopie {groom_out[0]} -> {ziel_groom} fehlgeschlagen")
        mat_ziele = []
        for m in mats:
            z = f"{GROOMS}/{kopf}/{m.split('/')[-1]}_{kopf}"
            if eal.does_asset_exist(z):
                eal.delete_asset(z)
            if not eal.duplicate_asset(m, z):
                raise RuntimeError(f"Material-Kopie {m} -> {z} fehlgeschlagen")
            mat_ziele.append(z)
        groom = unreal.load_asset(ziel_groom)
        if not isinstance(groom, unreal.GroomAsset):
            raise RuntimeError(f"{ziel_groom} ist kein GroomAsset: {groom.get_class().get_name() if groom else None}")
        bind = f"{GROOMS}/Bindings/{gname}_Kopf_{kopf}"
        if eal.does_asset_exist(bind):
            eal.delete_asset(bind)
        b = unreal.GroomLibrary.create_new_groom_binding_asset_with_path(bind, groom, face, 100, None, 0)
        if b is None:
            raise RuntimeError("Bindung nicht gebaut")
        eal.save_loaded_asset(b, only_if_is_dirty=False)
        eal.save_loaded_asset(groom, only_if_is_dirty=False)
        eal.delete_directory(unpacked)
        eal.delete_asset(tmp)
        unreal.SystemLibrary.collect_garbage()   # Texturen und Meshes des Wegwerf-Baus freigeben (Speicher!)
        ergebnis.append({"kopf": f"Kopf_{kopf}", "groom": r["row"], "asset": ziel_groom, "binding": bind, "materialien": ";".join(mat_ziele)})
        print(f"{TAG} {kopf} × {r['row']} ok ({round(time.time() - t0)} s): {ziel_groom} | {len(mats)} Materialien | {bind}")
        schreibe_tabellen()
    except Exception as e:
        fehler += 1
        print(f"{TAG} {kopf} × {r['row']} FEHLER {e}")

print(f"{TAG} {'FAILED' if fehler else 'fertig'} {len(ergebnis)}/{len(grooms)} ({fehler} Fehler)")
