# U5 u6.2 (trocken vorbereitet 09.11. nachts, nicht gelaufen): Bauteil AC_AshFigur neu in H:\ASH (ohne ESRPG), Listen wie apply_figur.py sie
# erwartet (Kategorie Ash|Figur|Listen), Wahl als Zahlenliste AshFigurCode (Entwurf u6, 18 Felder), „Component Replicates“ an.
# Danach: python Tools/ue_remote.py "G:/Game/Tools/ash_tables/apply_figur.py --check" (Listen aus den CSV einspielen/prüfen), dann die Logik
# (Anwenden/Zufall/Finde*-Funktionen) aus add_figur.mjs mit bt_dsl.write_fn portieren – DSL dort nutzt benannte Pins (:Zeile …), die dieser
# Schreiber verwirft: VOR dem Portieren alle Aufrufe auf positional umstellen und jede Funktion einzeln mit compile_errors gegenprüfen.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u6_02_ac_figur.py" --project Ash --timeout 180
import unreal
import sys
sys.path.insert(0, "G:/Game/Tools")   # ue_remote führt das Skript im Editor aus; Tools liegt nicht im Pfad
import bt_dsl
import importlib
importlib.reload(bt_dsl)   # der Editor hält das Modul im Speicher; Änderungen sonst erst nach Editor-Neustart (10.11.)

TAG = "ASH-U6-02"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
FOLDER = "/Game/Ash/Characters/Player/Figur"
PFAD = f"{FOLDER}/AC_AshFigur"
if eal.does_asset_exist(PFAD):
    bp = unreal.load_asset(PFAD)
    print(f"{TAG} {PFAD} vorhanden")
else:
    fac = unreal.BlueprintFactory()
    fac.set_editor_property("parent_class", unreal.ActorComponent)
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("AC_AshFigur", FOLDER, unreal.Blueprint, fac)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {PFAD} angelegt")
OBJ = unreal.Object.static_class()
L = {"container": "ARRAY", "category": "Ash|Figur|Listen"}
VARS = [
    ("TeileArt", "name", L), ("TeileZeile", "name", L), ("TeileName", "string", L), ("TeileGeschlecht", "name", L), ("TeileAsset", OBJ, L),
    ("TeileStaerke", "float", L), ("TeileMaterial", OBJ, L),
    ("FarbenArt", "name", L), ("FarbenZeile", "name", L), ("FarbenName", "string", L), ("FarbenFarbe", unreal.LinearColor.static_struct(), L),
    ("FarbenP1", "float", L), ("FarbenP2", "float", L),
    ("BindKopf", "name", L), ("BindGroom", "name", L), ("BindAsset", OBJ, L), ("BindGroomAsset", OBJ, L),
    # Zusatzlisten, die apply_figur.py mit einspielt (BindSchluessel „Kopf+Groom“, geordnete Zeilen je Art; 10.11.)
    *[(n, "name", L) for n in ("BindSchluessel", "KopfZeilen", "HaarZeilen", "BartZeilen", "BrauenZeilen", "HauttonZeilen", "HaarfarbeZeilen", "AugenZeilen",
                                "NarbeZeilen", "TaetowierungZeilen", "SommersprossenZeilen", "AlterZeilen", "SchmutzZeilen", "TattoofarbeZeilen")],
    ("AshFigurCode", "int", {"container": "ARRAY", "category": "Ash|Figur", "rep": "Replicated"}),
    ("Face", unreal.SkeletalMeshComponent.static_class(), {"category": "Default"}), ("Body", unreal.SkeletalMeshComponent.static_class(), {"category": "Default"}),
    ("Hair", unreal.GroomComponent.static_class(), {"category": "Default"}), ("Beard", unreal.GroomComponent.static_class(), {"category": "Default"}),
    ("Brows", unreal.GroomComponent.static_class(), {"category": "Default"}), ("Lashes", unreal.GroomComponent.static_class(), {"category": "Default"}),
]
bt_dsl.ensure_vars(bp, VARS)
cdo = unreal.get_default_object(bp.generated_class())
if not cdo.get_editor_property("replicates"):
    cdo.set_editor_property("replicates", True)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eal.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} Variablen {len(VARS)} vorhanden, repliziert, gespeichert – weiter: apply_figur.py --check, dann Logik mit bt_dsl")
