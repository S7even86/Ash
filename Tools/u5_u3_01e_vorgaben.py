# U5 u3 Schritt 1e (Freigabe Überwacher 09.11.): Klassen-Vorgaben für Spieler ohne Spielstand auf den K1-Standardsatz mit GenderType Metahuman.
#   BPC_PlayerComponent „Customization Data“ und BPC_LobbyComponent „Player Customization Data“ (S_PlayerCustomization), nur Daten, kein Graph.
#   Werte wie der Lobby-Standardsatz: FaceMesh K1, HairMesh Hair_S_BuzzCut, BeardMesh Beard_M_Stubble_K1, Eyebrows Eyebrows_M_FlatThick_K1
#   (erste Einträge aus Tools/ash_tables/ash_figur_teile.csv und ash_figur_grooms.csv). Vorher/Nachher im Log, kompilieren, speichern.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_01e_vorgaben.py" --project Ash --timeout 120
import csv
import re
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U3-01e"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary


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


for pfad, var in (("/Game/Ash/Core/Components/BPC_PlayerComponent", "Customization Data"),
                  ("/Game/Ash/Core/Components/BPC_LobbyComponent", "Player Customization Data")):
    bp = unreal.load_asset(pfad)
    cdo = unreal.get_default_object(bp.generated_class())
    daten = cdo.get_editor_property(var)
    vorher = daten.export_text()
    print(f"{TAG} {bp.get_name()} „{var}“ vorher: {vorher[:160]}…")
    daten.import_text(umschreiben(vorher))
    try:
        cdo.set_editor_property(var, daten)
    except Exception as e:  # noqa: BLE001  nicht instanz-editierbar → Merkmal setzen (nur Editor-Flag) und erneut
        print(f"{TAG} {bp.get_name()}: {str(e)[:100]} → Instance Editable setzen")
        BT.set_variable_instance_editable(bp, var, True)
        BT.compile_blueprint(bp)
        cdo = unreal.get_default_object(bp.generated_class())
        daten = cdo.get_editor_property(var)
        daten.import_text(umschreiben(daten.export_text()))
        cdo.set_editor_property(var, daten)
    BT.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    nachher = unreal.get_default_object(bp.generated_class()).get_editor_property(var).export_text()
    ok = "NewEnumerator3" in nachher and all(w.strip('"').rsplit(".", 1)[1] in nachher for w in WERTE.values())
    print(f"{TAG} {bp.get_name()} „{var}“ nachher: Metahuman={'NewEnumerator3' in nachher}, K1-Satz={ok}, gespeichert")
    if not ok:
        raise RuntimeError(f"{TAG}: {bp.get_name()} Vorgabe nicht vollständig gesetzt:\n{nachher}")
print(f"{TAG} schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
