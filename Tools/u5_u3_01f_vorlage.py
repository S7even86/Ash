# U5 u3 Schritt 1f (09.11.): Die Bauteil-Vorlage „BP_PlayerComponent“ in ThirdPersonCharacter überschreibt die Klassen-Vorgabe von
# BPC_PlayerComponent. Darum „Customization Data“ auch an dieser Vorlage auf den K1-Standardsatz mit GenderType Metahuman setzen
# (Variable dafür instanz-editierbar, nur Editor-Merkmal). Danach ThirdPersonCharacter kompilieren und speichern.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_01f_vorlage.py" --project Ash --timeout 120
import csv
import re
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U3-01f"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
VAR = "Customization Data"


def ref(pfad):
    return f'"{pfad}.{pfad.rsplit("/", 1)[1]}"'


teile = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_teile.csv", encoding="utf-8")))
grooms = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")))
kopf = next(r["asset"] for r in teile if r["art"] == "Kopf" and r["geschlecht"] == "M")
erster = lambda praefix: next(r["asset"] for r in grooms if r["kopf"] == "Kopf_K1" and r["groom"].startswith(praefix))
WERTE = {"FaceMesh": ref(kopf), "HairMesh": ref(erster("Haar_")), "BeardMesh": ref(erster("Bart_")), "Eyebrows": ref(erster("Brauen_"))}


def umschreiben(text):
    neu = re.sub(r"(GenderType[A-Za-z0-9_]*=)NewEnumerator[0-9]+", r"\1NewEnumerator3", text)
    for feld, wert in WERTE.items():
        neu, n = re.subn(rf"({feld}_[0-9A-F_]+=)[^,()]*", rf"\g<1>{wert}", neu)
        if n != 1:
            raise RuntimeError(f"{TAG}: Feld {feld} nicht genau einmal gefunden ({n})")
    return neu


komp_bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_PlayerComponent")
BT.set_variable_instance_editable(komp_bp, VAR, True)
BT.compile_blueprint(komp_bp)
eal.save_loaded_asset(komp_bp, only_if_is_dirty=False)
print(f"{TAG} BPC_PlayerComponent „{VAR}“ instanz-editierbar, gespeichert")

sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
vorlage = None
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    if str(lib.get_variable_name(d)) == "BP_PlayerComponent":
        vorlage = lib.get_object(d)
if vorlage is None:
    raise RuntimeError(f"{TAG}: Vorlage BP_PlayerComponent nicht gefunden")
daten = vorlage.get_editor_property(VAR)
vorher = daten.export_text()
print(f"{TAG} Vorlage vorher: Metahuman={'NewEnumerator3' in vorher}, Gesicht={'FaceMesh' in vorher and 'K1_FaceMesh' in vorher} | {vorher[:140]}…")
daten.import_text(umschreiben(vorher))
vorlage.set_editor_property(VAR, daten)
BT.compile_blueprint(bp)
eal.save_loaded_asset(bp, only_if_is_dirty=False)
nachher = vorlage.get_editor_property(VAR).export_text()
ok = "NewEnumerator3" in nachher and all(w.strip('"').rsplit(".", 1)[1] in nachher for w in WERTE.values())
print(f"{TAG} Vorlage nachher: Metahuman={'NewEnumerator3' in nachher}, K1-Satz={ok}; ThirdPersonCharacter kompiliert und gespeichert")
if not ok:
    raise RuntimeError(f"{TAG}: Vorlage nicht vollständig gesetzt:\n{nachher}")
print(f"{TAG} schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
