# Kapitel Bauen, Handtest 02.11. (S7even: „tür snappt falsch herum rein. tür soll auch gedreht werden können“): Tür drehbar.
# Die Angel sitzt fest im Rahmen und die Zeitleiste setzt DoorAxis absolut, darum dreht nicht die Tür allein, sondern der Rahmen samt Tür um 180 Grad (Rahmen RotateAngle 180). Der Stand wird mit der Lage des Rahmens
# gespeichert und repliziert, die Andockpunkte des Rahmens sind dazu symmetrisch.
#   Rahmen BP_AshBuild_DoorFrame, _DoorFrameArc
#     CompleteRotate          ESRPG-Drehung, danach behalten andere angehängte Teile (Wand darüber, Decke) ihre Welt-Lage. Gilt für den Hammer auf Rahmen und Tür.
#   Tür BP_AshBuild_Door, _DoorArc
#     GetSnapTransform        Vorschau: Mausrad (InputRotation) stellt die Tür auf die andere Seite, Lage aus VERSCHIEBEN
#     CheckAndAttachToTarget  Vor dem ESRPG-Ablauf: steht die neue Tür 180 Grad gegen den Rahmen, wird der Rahmen gedreht. Beim Laden steht eine offene Tür nur 100 Grad daneben, zählt also nicht.
#     CompleteRotate          Hammer: dreht den Rahmen statt der Tür
# Wiederholbar; speichert nur diese vier Klassen. Aufruf: ue_remote.py "G:/Game/Tools/setup_tuer_drehen.py" --project Ash --timeout 300   (Editor offen, kein Play, Oberfläche Englisch)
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
TUER = {
    "AshRahmenAbgleichen": '''(fn AshRahmenAbgleichen (Ziel)
  (bind r (Utilities|Casting|CastToBP_Building_BaseObject Ziel)
    (:then
      (if (< (Math|Vector|DotProduct (Transformation|GetActorForwardVector) (Transformation|GetActorForwardVector :self Ziel)) -0.9)
        (bind _ok (BuildingObject|Rotate|CompleteRotate :self r))))
    (:CastFailed)))''',
    "GetSnapTransform": f'''(fn GetSnapTransform (TargetActor InputRotation HitLocation GridMode SnapNear)
  (bind schritt (BuildingSystemLibrary|GlobalSettings|GetGlobalBuildingRotationStep))
  (bind rahmen (Transformation|GetActorTransform :self TargetActor))
  (if (>= (Math|Float|%(Float) InputRotation (* 2.0 schritt)) schritt)
    (return {lage(-AX, -AY, 180)})
    (else
      (return {lage(AX, AY, 0)}))))''',
    "CompleteRotate": '''(fn CompleteRotate (PlayerController)
  (bind _ok (BuildingObject|Rotate|CompleteRotate :self (Variables|References|GetDoorFrameReference) :PlayerController PlayerController))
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
