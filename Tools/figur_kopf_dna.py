# Charakter-Erstellung: neuen Kopf mit fremdem Gesicht auf UNSEREM Körper anlegen (DNA-Weg, 26.10.).
# Hintergrund: Wählt man im Creator eine Vorlage, kommt deren Körper mit; der Hals des gebackenen Gesichts passt dann nicht an den
# gemeinsamen Körper der Spielfigur (K1). Körper per Skript oder Creator angleichen griff nicht. Was geht: die Kopf-DNA der Vorlagen-Kopie
# exportieren und in eine frische Kopie von K1 importieren (nur Gesichtsform), dann automatisch riggen. Halsansatz aller Köpfe = 146,79.
# Ablauf je Kopf:
#   1. Vorlagen-Kopie (Gesicht von S7even im Creator gewählt) heißt z. B. MH_Ash_M_K4_alt und ist gerigged (sonst: Teil "rig").
#   2. ue_remote.py "Tools/figur_kopf_dna.py K4_alt K4"  -> exportiert DNA, legt MH_Ash_M_K4 als Kopie von K1 an, importiert, riggt, speichert.
#   3. ue_remote.py "Tools/figur_koepfe.py K4" (backen), dann figur_grooms_build.py K4 (15 Builds, Editor-Speicher beachten).
# Teile: "rig <Name>" riggt nur (blockierend, Joints+BlendShapes). Aufruf sonst: "<Quelle> <Ziel>". Editor offen, kein Play.
import glob
import os
import sys

import unreal

TAG = "ASH-KOPFDNA"
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
eal = unreal.EditorAssetLibrary
LIB = unreal.MetaHumanCharacterExportBlueprintLibrary
K = "/Game/Ash/Characters/MetaHumans/Koepfe"
QUELLE_K1 = f"{K}/MH_Ash_M_K1"
DNA_DIR = "G:/Game/Ash/Saved/AshFigurDNA"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")


def riggen(mh):
    if not sub.is_object_added_for_editing(mh):
        sub.try_add_object_to_edit(mh)
    p = unreal.MetaHumanCharacterAutoRiggingRequestParams()
    p.set_editor_property("blocking", True)
    p.set_editor_property("report_progress", False)
    p.set_editor_property("rig_type", unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES)
    sub.request_auto_rigging(mh, p)
    print(TAG, "gerigged", mh.get_name(), "gespeichert:", eal.save_loaded_asset(mh, only_if_is_dirty=False))
    sub.remove_object_to_edit(mh)


if sys.argv[1] == "rig":
    riggen(unreal.load_asset(f"{K}/MH_Ash_M_{sys.argv[2]}"))
    sys.exit(0)

quelle, ziel = sys.argv[1], sys.argv[2]
out = f"{DNA_DIR}/{quelle}"
os.makedirs(out, exist_ok=True)
for alt in glob.glob(out + "/*.dna"):
    os.remove(alt)
src = unreal.load_asset(f"{K}/MH_Ash_M_{quelle}")
p = unreal.MetaHumanDNAExportParams()
p.set_editor_property("dna_head", True)
p.set_editor_property("dna_body", False)
p.set_editor_property("external_path", out)
p.set_editor_property("project_path", f"{K}/DnaTmp")
p.set_editor_property("overwrite_existing_assets", True)
LIB.export_dna(src, p)
dateien = glob.glob(out + "/*.dna")
print(TAG, "DNA-Dateien:", dateien)
if not dateien:
    raise RuntimeError(f"{TAG}: keine Kopf-DNA – ist {quelle} gerigged? (Teil rig)")
zielpfad = f"{K}/MH_Ash_M_{ziel}"
if eal.does_asset_exist(zielpfad):
    z = unreal.load_asset(zielpfad)
    if sub.is_object_added_for_editing(z):
        sub.remove_object_to_edit(z)
    if not eal.delete_asset(zielpfad):
        raise RuntimeError(f"{TAG}: {zielpfad} ließ sich nicht ersetzen")
if not eal.duplicate_asset(QUELLE_K1, zielpfad):
    raise RuntimeError(f"{TAG}: Kopie von K1 nach {zielpfad} fehlgeschlagen")
mh = unreal.load_asset(zielpfad)
sub.try_add_object_to_edit(mh)
ip = unreal.ImportFromDNAParams()
ip.set_editor_property("import_whole_rig", False)
code = sub.import_from_face_dna(mh, dateien[0].replace("\\", "/"), ip)
print(TAG, "import_from_face_dna:", code)
sub.commit_face_state(mh)
eal.save_loaded_asset(mh, only_if_is_dirty=False)
if "SUCCESS" not in str(code):
    raise RuntimeError(f"{TAG}: Import fehlgeschlagen ({code})")
riggen(mh)
if eal.does_directory_exist(f"{K}/DnaTmp"):
    eal.delete_directory(f"{K}/DnaTmp")
print(TAG, "fertig", ziel)
