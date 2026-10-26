# Charakter-Erstellung (Plan docs/superpowers/plans/2026-10-25-charakter-erstellung-teil1.md, Aufgabe 2): Kopf per Creator-Subsystem backen.
# Kopie von MH_Ash_M -> /Game/Ash/Characters/MetaHumans/Koepfe/MH_Ash_M_K<n>, Haar/Brauen/Bart/Schnurrbart abwählen, Assemble
# (build_meta_human), Unpacked-Ordner speichern. Das Gesicht der Vorlage wählt S7even vorher im Creator (Doppelklick auf die Kopie,
# Reiter Head, Vorlage anklicken, speichern): get_face_model_coefficients liefert für Vorlage und Figur dieselben Werte (25.10.),
# die Übernahme per Skript (zweites Argument) greift deshalb nicht und meldet es. Achtung: das Laden einer Vorlage baut deren Kleidung und Texturen
# (Absturz 25.10. 19:54 bei knappem Speicher) -> vorher alles speichern, eine Vorlage je Lauf, Lager-Editor zu.
# Aufruf: ue_remote.py "G:/Game/Tools/figur_koepfe.py K1" bzw. "… K2 Victor" --timeout 900   (Editor offen, kein Play)
#   Teil „liste“: zeigt die Vorlagen-Namen des Plugins (ohne Laden).
# Ausgabe: ASH-KOEPFE … ; letzte Zeile ASH-KOEPFE fertig <Name> | FAILED
import sys
import time

import unreal

TAG = "ASH-KOEPFE"
QUELLE = "/Game/Ash/Characters/MetaHumans/MH_Ash_M"
ORDNER = "/Game/Ash/Characters/MetaHumans/Koepfe"
PRESETS = "/MetaHumanCharacter/Optional/Presets"
eal = unreal.EditorAssetLibrary
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
arg = sys.argv[1] if len(sys.argv) > 1 else "liste"
vorlage = sys.argv[2] if len(sys.argv) > 2 else None

if arg == "liste":
    print(TAG, "Vorlagen:", sorted(p.split("/")[-1].split(".")[0] for p in eal.list_assets(PRESETS, recursive=False, include_folder=False)))
    sys.exit(0)

# Frau (26.10.): Argument F1 -> Kopie von MH_Ash_F als MH_Ash_F_K1 (eigener Körper bleibt im Unpacked-Ordner), Tabellenzeile Kopf_F1
if arg.startswith("F"):
    QUELLE = "/Game/Ash/Characters/MetaHumans/MH_Ash_F"
    name = f"MH_Ash_F_K{arg[1:]}"
else:
    name = f"MH_Ash_M_{arg}"
kopfzeile = f"Kopf_{arg}"
ziel = f"{ORDNER}/{name}"
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
if not eal.does_asset_exist(ziel):
    if not eal.duplicate_asset(QUELLE, ziel):
        raise RuntimeError(f"{TAG}: Kopie {ziel} nicht angelegt")
    print(TAG, "Kopie angelegt", ziel)
mh = unreal.load_asset(ziel)
ok = sub.try_add_object_to_edit(mh)
print(TAG, "edit:", ok, "| registriert:", sub.is_object_added_for_editing(mh))
if not sub.is_object_added_for_editing(mh):
    raise RuntimeError(f"{TAG}: {name} ließ sich nicht zum Bearbeiten öffnen (try_add_object_to_edit False)")
summe = lambda co: round(sum(abs(float(x)) for x in co), 3)
vorher = sub.get_face_model_coefficients(mh)
print(TAG, "gesicht vorher: n =", len(vorher), "summe", summe(vorher))

# 1) Gesicht aus der Vorlage (nur Form; Haut und Augen folgen in Stufe 2, wenn die Form passt)
if vorlage:
    pre = unreal.load_asset(f"{PRESETS}/{vorlage}")
    if pre is None:
        raise RuntimeError(f"{TAG}: Vorlage {vorlage} fehlt")
    print(TAG, "vorlage edit:", sub.try_add_object_to_edit(pre))
    co = sub.get_face_model_coefficients(pre)
    print(TAG, "vorlage koeffizienten:", len(co))
    print(TAG, "vorlage summe", summe(co))
    sub.set_face_model_coefficients(mh, co)
    sub.commit_face_state(mh)
    nachher = sub.get_face_model_coefficients(mh)
    print(TAG, "gesicht nachher: summe", summe(nachher))
    if summe(nachher) == summe(vorher):
        raise RuntimeError(f"{TAG}: Gesichtswerte unverändert – Übernahme aus {vorlage} hat nicht gegriffen")
    try:
        sub.commit_skin_settings(mh, pre.get_editor_property("skin_settings"))
        sub.commit_eyes_settings(mh, pre.get_editor_property("eyes_settings"))
        print(TAG, "haut und augen der vorlage übernommen")
    except Exception as e:
        print(TAG, "haut/augen nicht übernommen:", e)
    sub.remove_object_to_edit(pre)

# 2) Haar, Brauen, Bart, Schnurrbart abwählen (leerer Schlüssel = nichts gewählt)
col = sub.get_preview_collection(mh)
inst = col.get_editor_property("default_instance")
leer = unreal.MetaHumanPaletteItemKey()
for slot in ("Hair", "Eyebrows", "Beard", "Mustache"):
    try:
        inst.set_single_slot_selection(slot, leer)
        print(TAG, "abgewählt", slot)
    except Exception as e:
        print(TAG, "abwählen fehlgeschlagen", slot, e)
sub.on_edit_preview_collection(mh)
sel = inst.get_slot_selection_data()
print(TAG, "auswahl jetzt:", [str(x)[:80] for x in sel])

# 3) Backen (Assemble) wie der Knopf im Creator
params = unreal.MetaHumanCharacterEditorBuildParameters()
params.set_editor_property("name_override", name)
# Pipeline „Optimized“ wie MH_Ash_M (4 Gesichts-Stufen, Slots head_LOD1/LOD3/LOD57); „Cinematic“ gäbe 8 Stufen und andere Slots,
# dann passen LODSync-Zuordnung und UseUnbakedScalpSkin nicht mehr (Befund 25.10. abends: Haare unsichtbar).
PT = unreal.MetaHumanDefaultPipelineType
print(TAG, "pipeline-typen:", [x for x in dir(PT) if x.isupper()])
params.set_editor_property("pipeline_type", getattr(PT, "OPTIMIZED"))
params.set_editor_property("pipeline_quality", unreal.MetaHumanQualityLevel.HIGH)   # High = Stufen 1/3/5/7 wie MH_Ash_M; Medium ließe LOD1 weg (3 Stufen)
print(TAG, "params:", params.export_text() if hasattr(params, "export_text") else params)
print(TAG, "kann bauen:", sub.can_build_meta_human(mh, True))
if not sub.can_build_meta_human(mh, True):
    # „Dem Charakter fehlen Texturen“ (MH_Ash_F, 26.10.): Texturquellen blockierend herunterladen (Creator-Knopf „Texturquellen herunterladen“)
    tp = unreal.MetaHumanCharacterTextureRequestParams()
    tp.set_editor_property("blocking", True)
    t0 = time.time()
    sub.request_texture_sources(mh, tp)
    print(TAG, "texturquellen nach", round(time.time() - t0, 1), "s; kann bauen:", sub.can_build_meta_human(mh, True))
if not sub.can_build_meta_human(mh, True):
    # unrigged (z. B. MH_Ash_F): blockierend riggen wie figur_kopf_dna.py, dann bauen
    p = unreal.MetaHumanCharacterAutoRiggingRequestParams()
    p.set_editor_property("blocking", True)
    p.set_editor_property("rig_type", unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES)
    t0 = time.time()
    sub.request_auto_rigging(mh, p)
    print(TAG, "gerigged nach", round(time.time() - t0, 1), "s; kann bauen:", sub.can_build_meta_human(mh, True))
t0 = time.time()
sub.build_meta_human(mh, params)
print(TAG, "build_meta_human zurück nach", round(time.time() - t0, 1), "s")
sub.remove_object_to_edit(mh)
eal.save_loaded_asset(mh, only_if_is_dirty=False)
# Der Creator legt die gebauten Dateien neben das Character-Asset unter Koepfe/Unpacked/<Name>/… – nur im Speicher, deshalb speichern
unpacked = f"{ORDNER}/Unpacked/{name}"
print(TAG, "gespeichert:", eal.save_directory(unpacked, only_if_is_dirty=False, recursive=True))
# Wimpern je Kopf (26.10.): der Bake liefert Eyelashes_S_Sparse + Binding auf dieses Gesicht; AC_AshFigur.Anwenden sucht "<Kopf>+Wimpern".
# Der Schnurrbart der Standardfigur bleibt an K1 gebunden und wird bei jeder Wahl abgeschaltet (zerrte auf K2–K4 Strähnen über die Wange).
import csv, os
HERE = "G:/Game/Tools/ash_tables"
for fn, fields, row in (("ash_figur_bindungen.csv", ["kopf", "groom", "binding"], {"kopf": kopfzeile, "groom": "Wimpern", "binding": f"{unpacked}/Grooms/Eyelashes_S_Sparse_Binding"}),
                        ("ash_figur_grooms.csv", ["kopf", "groom", "asset", "materialien"], {"kopf": kopfzeile, "groom": "Wimpern", "asset": f"{unpacked}/Grooms/Eyelashes_S_Sparse", "materialien": f"{unpacked}/Grooms/MI_WI_Eyelashes_S_Sparse_Hair"})):
    fp = os.path.join(HERE, fn)
    rows = [r for r in csv.DictReader(open(fp, encoding="utf-8"))] if os.path.exists(fp) else []
    rows = [r for r in rows if not (r["kopf"] == row["kopf"] and r["groom"] == "Wimpern")] + [row]
    with open(fp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    print(TAG, "Wimpern-Zeile", fn, row["kopf"])
gebaut = [p.split(".")[0] for p in eal.list_assets(unpacked, recursive=True, include_folder=False) if "FaceMesh" in p and "DNA" not in p]
print(TAG, "gesichts-mesh:", gebaut)
print(TAG, "fertig" if gebaut else "FAILED", name)
