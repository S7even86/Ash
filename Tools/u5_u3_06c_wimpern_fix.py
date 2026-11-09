# U5 u3 Schritt 6c Nachbesserung (09.11. 23:36, Kompilierfehler vor Play): write_graph_dsl band „Default|RemoveOldComponent“ an BP_CharacterView_C
# und „Groom|SetGroomAsset“ an GroomSolverComponent (Ziel-Pin leer → "must have a connection"). Funktion UpdateEyelashes mit ausdrücklichen Klassen
# neu schreiben, kompilieren, Fehler im Log zählen (0), DSL gegenlesen, speichern. Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_06c_wimpern_fix.py" --project Ash --timeout 120
import csv
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U3-06c-fix"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
VAR = "EyelashesComponent"
zeile = next(r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")) if r["kopf"] == "Kopf_K1" and r["groom"] == "Wimpern")
GROOM = zeile["asset"]
BINDUNG = GROOM + "_Binding"


def ref(pfad):
    return f'"{pfad}.{pfad.rsplit("/", 1)[1]}"'


VARIANTEN = [
    ("Class|ThirdPersonCharacter / Class|GroomComponent",
     "(fn UpdateEyelashes ()\n"
     "  ; Wimpern (Ueberwacher-Ja 09.11.): eigene Groom-Komponente am Gesicht, Bindung Kopf K1 (u6: je Kopf aus der CSV)\n"
     f"  (Class|ThirdPersonCharacter|RemoveOldComponent self false (Variables|Default|Get{VAR}))\n"
     f"  (Variables|Default|Set{VAR} (Groom|AddGroomComponent true 0))\n"
     f"  (Class|GroomComponent|SetGroomAsset (Variables|Default|Get{VAR}) {ref(GROOM)})\n"
     f"  (Class|GroomComponent|SetBindingAsset (Variables|Default|Get{VAR}) {ref(BINDUNG)})\n"
     f"  (Transformation|AttachComponentToComponent (Variables|Default|Get{VAR}) (Variables|Default|GetFaceComponent) \"None\" \"SnapToTarget\" \"SnapToTarget\" \"SnapToTarget\" false))"),
    ("CallFunction / Class|GroomComponent",
     "(fn UpdateEyelashes ()\n"
     f"  (CallFunction|RemoveOldComponent false (Variables|Default|Get{VAR}))\n"
     f"  (Variables|Default|Set{VAR} (Groom|AddGroomComponent true 0))\n"
     f"  (Class|GroomComponent|SetGroomAsset (Variables|Default|Get{VAR}) {ref(GROOM)})\n"
     f"  (Class|GroomComponent|SetBindingAsset (Variables|Default|Get{VAR}) {ref(BINDUNG)})\n"
     f"  (Transformation|AttachComponentToComponent (Variables|Default|Get{VAR}) (Variables|Default|GetFaceComponent) \"None\" \"SnapToTarget\" \"SnapToTarget\" \"SnapToTarget\" false))"),
]
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
fn = {g.get_name(): g for g in BT.list_graphs(bp)}["UpdateEyelashes"]
LOG = "H:/ASH/Saved/Logs/Ash.log"


def fehler_im_log():
    with open(LOG, encoding="utf-8", errors="ignore") as h:
        zeilen = h.readlines()
    return [z.strip()[:220] for z in zeilen if "LogBlueprint: Error" in z and "ThirdPersonCharacter" in z]


ok = False
for name, text in VARIANTEN:
    vorher = len(fehler_im_log())
    r = BT.write_graph_dsl(fn, text)
    dsl = str(BT.read_graph_dsl(fn))
    BT.compile_blueprint(bp)
    neu = fehler_im_log()[vorher:]
    print(f"{TAG} Variante {name}: write={str(r)[:80]} | Fehler nach Kompilieren: {len(neu)}")
    for z in neu:
        print(f"{TAG}   {z}")
    print(dsl)
    if not neu and all(m in dsl for m in ("RemoveOldComponent", "AddGroomComponent", "SetGroomAsset", "SetBindingAsset", "AttachComponentToComponent")):
        ok = True
        break
if not ok:
    raise RuntimeError(f"{TAG}: keine Variante kompiliert fehlerfrei – NICHT gespeichert (Rücknahme: git checkout 02577d7 -- Content/Ash/Core/ThirdPersonCharacter.uasset nach Editor-Ende)")
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} gespeichert; schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
