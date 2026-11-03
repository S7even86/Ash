# Kapitel Bauen, Handtest 02.11. (S7even: „tür snappt falsch herum rein. tür soll auch gedreht werden können“) und 03.11. („wenn ich sie hinten snappe dreht sich der ganze Türrahmen“): Tür drehbar, der Rahmen bleibt stehen.
# Die Zeitleiste dreht DoorAxis fest um 180 bis 80 Grad, die Tür hängt an DoorSocket darunter. Gedreht heißt: DoorAxis auf die andere Seite der Öffnung, DoorSocket um 180 Grad.
#   ESRPG BP_Building_DoorFrame  Variable AshGedreht (RepNotify, auch für Gäste nach dem Zurückkommen), OnRep_AshGedreht legt DoorAxis und DoorSocket, AshSeiteSetzen für den Server.
#                                Gespeichert wird nichts Neues: Beim Laden hängt sich die Tür neu an und liest die Seite aus ihrer gespeicherten Lage (die Angel bleibt beim Öffnen am Ort).
#   Rahmen BP_AshBuild_DoorFrame, _DoorFrameArc  CompleteRotate (Hammer auf den Rahmen): ESRPG-Drehung, andere angehängte Teile (Wand darüber, Decke) behalten ihre Welt-Lage.
#   Tür BP_AshBuild_Door, _DoorArc
#     GetSnapTransform        Vorschau: Mausrad (InputRotation) stellt die Tür auf die andere Seite, Lage aus VERSCHIEBEN
#     CheckAndAttachToTarget  Vor dem ESRPG-Ablauf: Seite aus der Lage der Tür zum Rahmen (Angel bei +x = gedreht)
#     CompleteRotate          Hammer auf die Tür: andere Seite
# Wiederholbar; speichert nur diese fünf Klassen. Aufruf: ue_remote.py "G:/Game/Tools/setup_tuer_drehen.py" --project Ash --timeout 300   (Editor offen, kein Play, Oberfläche Englisch)
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
TAG = "ASH-TUERDREHEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
bel = unreal.BlueprintEditorLibrary
AX, AY, AZ = VERSCHIEBEN["doorway"]["DoorAxis"][:3]
assert VERSCHIEBEN["doorway"]["DoorAxis"] == VERSCHIEBEN["doorwayarc"]["DoorAxis"]


def lage(x, y, gier):
    return f"(Math|Transform|MakeTransform (Math|Transform|TransformLocation rahmen (Math|Vector|MakeVector {x:.1f} {y:.1f} {AZ:.1f})) (Math|Transform|TransformRotation rahmen (Math|Rotator|MakeRotator 0.0 0.0 {gier:.1f})) (Math|Vector|MakeVector 1.0 1.0 1.0))"


RAHMEN = '''(fn CompleteRotate (PlayerController)
  (CallFunction|CompleteRotate(Multicast))
  (bind mitte (Transformation|GetActorLocation))
  (for a (Actor|GetAttachedActors)
    (if (not (== a (Variables|References|GetDoorReference)))
      (bind ort (Transformation|GetActorLocation :self a))
      (bind _s (Transformation|SetActorLocationAndRotation :self a :NewLocation (Math|Vector|MakeVector (- (* 2.0 (.x mitte)) (.x ort)) (- (* 2.0 (.y mitte)) (.y ort)) (.z ort)) :NewRotation (Math|Rotator|CombineRotators (Transformation|GetActorRotation :self a) (Math|Rotator|MakeRotator 0.0 0.0 180.0)) :bSweep false :bTeleport true))))
  (return true))'''
ELTERN = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Modular/BP_Building_DoorFrame"
SEITE = f'''(fn OnRep_AshGedreht ()
  (if (Variables|Default|GetAshGedreht)
    (Transformation|SetRelativeLocation :self (Variables|Default|GetDoorAxis) :NewLocation (Math|Vector|MakeVector {-AX:.1f} {-AY:.1f} {AZ:.1f}) :bSweep false :bTeleport true)
    (Transformation|SetRelativeRotation :self (Variables|Default|GetDoorSocket) :NewRotation (Math|Rotator|MakeRotator 0.0 0.0 0.0) :bSweep false :bTeleport true)
    (else
      (Transformation|SetRelativeLocation :self (Variables|Default|GetDoorAxis) :NewLocation (Math|Vector|MakeVector {AX:.1f} {AY:.1f} {AZ:.1f}) :bSweep false :bTeleport true)
      (Transformation|SetRelativeRotation :self (Variables|Default|GetDoorSocket) :NewRotation (Math|Rotator|MakeRotator 0.0 0.0 180.0) :bSweep false :bTeleport true))))'''
SETZEN = '''(fn AshSeiteSetzen (Gedreht)
  (Variables|Default|SetAshGedreht Gedreht))'''   # Setzen einer RepNotify-Variable ruft OnRep_AshGedreht auch beim Server auf
TUER = {
    "AshRahmenAbgleichen": '''(fn AshRahmenAbgleichen (Ziel)
  (bind r (Utilities|Casting|CastToBP_Building_DoorFrame Ziel)
    (:then
      (bind l (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform :self Ziel) (Transformation|GetActorLocation)))
      (Class|BPBuildingDoorFrame|AshSeiteSetzen :self r :Gedreht (> (.x l) 0.0)))
    (:CastFailed)))''',
    "GetSnapTransform": f'''(fn GetSnapTransform (TargetActor InputRotation HitLocation GridMode SnapNear)
  (bind schritt (BuildingSystemLibrary|GlobalSettings|GetGlobalBuildingRotationStep))
  (bind rahmen (Transformation|GetActorTransform :self TargetActor))
  (if (>= (Math|Float|%(Float) InputRotation (* 2.0 schritt)) schritt)
    (return {lage(-AX, -AY, 180)})
    (else
      (return {lage(AX, AY, 0)}))))''',
    "CompleteRotate": '''(fn CompleteRotate (PlayerController)
  (bind r (Variables|References|GetDoorFrameReference))
  (bind l (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform :self r) (Transformation|GetActorLocation)))
  (Class|BPBuildingDoorFrame|AshSeiteSetzen :self r :Gedreht (< (.x l) 0.0))
  (return true))''',
}


def schreiben(bp, name, code):
    g = BT.get_graph(bp, name)
    for n in BT.find_nodes(g, ""):
        if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
            BT.delete_node(n)
    BT.write_graph_dsl(g, code)


def einhaengen(bp):   # CheckAndAttachToTarget bleibt der ESRPG-Ablauf (der vom Überschreiben angelegte Aufruf der Elternklasse), davor der Abgleich
    if not bel.find_graph(bp, "CheckAndAttachToTarget"):
        bel.add_function_override(bp, "CheckAndAttachToTarget")
    g = BT.get_graph(bp, "CheckAndAttachToTarget")
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    if any("AshRahmenAbgleichen" in str(i.type_id) for i in infos):
        return
    eintritt = next(i for i in infos if i.node.get_class().get_name() == "K2Node_FunctionEntry")
    then = next(p for p in eintritt.output_pins if str(p.name) == "then")
    alt = list(then.connected_pins)
    if len(alt) != 1:
        raise RuntimeError(f"{TAG} {bp.get_name()}: Eintritt hat {len(alt)} Folgeschritte, nichts eingehängt")
    neu = BT.get_node_infos([BT.create_node(g, "CallFunction|AshRahmenAbgleichen", unreal.IntPoint(-200, -300))])[0]
    BT.break_pins(then.pin_id, alt[0])
    BT.connect_pins(then.pin_id, next(p for p in neu.input_pins if str(p.name) == "execute").pin_id)
    BT.connect_pins(next(p for p in neu.output_pins if str(p.name) == "then").pin_id, alt[0])
    BT.connect_pins(next(p for p in eintritt.output_pins if str(p.name) == "TargetActor").pin_id, next(p for p in neu.input_pins if str(p.name) == "Ziel").pin_id)


def speichern(bp, namen):
    leer = []
    for name in namen:
        t = str(BT.read_graph_dsl(BT.get_graph(bp, name)))
        print(TAG, bp.get_name(), name, ":", t.replace("\n", " ")[:600])
        if len(t) < 40:
            leer.append(name)
    if leer:
        raise RuntimeError(f"{TAG} {bp.get_name()}: Graphen leer {leer}, nicht gespeichert")
    bp.modify()
    print(TAG, bp.get_name(), "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))


eltern = unreal.load_asset(ELTERN)
with tool_raising_exceptions():
    if "AshGedreht" not in [str(n) for n in bel.list_member_variable_names(eltern)]:
        t = unreal.EdGraphPinType()
        t.import_text('(PinCategory="bool")')
        bel.add_member_variable(eltern, "AshGedreht", t)
    BT.set_variable_replication(eltern, "AshGedreht", unreal.BlueprintVariableReplication.REP_NOTIFY)
    BT.compile_blueprint(eltern, True)
    namen = [str(n) for n in bel.list_graph_names(eltern)]
    if "OnRep_AshGedreht" not in namen:
        BT.add_function_graph(eltern, "OnRep_AshGedreht")
    if "AshSeiteSetzen" not in namen:
        t = unreal.EdGraphPinType()
        t.import_text('(PinCategory="bool")')
        unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(eltern, "AshSeiteSetzen")).add_graph_input_parameter("Gedreht", t)
    BT.compile_blueprint(eltern, True)
    schreiben(eltern, "OnRep_AshGedreht", SEITE)
    BT.compile_blueprint(eltern, True)
    schreiben(eltern, "AshSeiteSetzen", SETZEN)
    BT.compile_blueprint(eltern, True)
speichern(eltern, ["OnRep_AshGedreht", "AshSeiteSetzen"])
for form in ("doorway", "doorwayarc"):
    bp = unreal.load_asset(klasse(form))
    with tool_raising_exceptions():
        if "CompleteRotate" not in [str(n) for n in bel.list_graph_names(bp)]:
            bel.add_function_override(bp, "CompleteRotate")
        schreiben(bp, "CompleteRotate", RAHMEN)
        BT.compile_blueprint(bp, True)
    speichern(bp, ["CompleteRotate"])
for form in ("door", "doorarc"):
    bp = unreal.load_asset(klasse(form))
    with tool_raising_exceptions():
        vorhanden = [str(n) for n in bel.list_graph_names(bp)]
        if "AshRahmenAbgleichen" not in vorhanden:
            t = unreal.EdGraphPinType()
            t.import_text('(PinCategory="object",PinSubCategoryObject="/Script/Engine.Actor")')
            unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(bp, "AshRahmenAbgleichen")).add_graph_input_parameter("Ziel", t)
        for name in ("GetSnapTransform", "CompleteRotate"):
            if name not in vorhanden:
                bel.add_function_override(bp, name)
        BT.compile_blueprint(bp, True)
        schreiben(bp, "AshRahmenAbgleichen", TUER["AshRahmenAbgleichen"])   # eigene Funktion zuerst, das Einhängen ruft sie auf
        BT.compile_blueprint(bp, True)
        for name in ("GetSnapTransform", "CompleteRotate"):
            schreiben(bp, name, TUER[name])
        einhaengen(bp)
        BT.compile_blueprint(bp, True)
    speichern(bp, list(TUER) + ["CheckAndAttachToTarget"])
