# Kapitel Tiere, Handtest 02.11. (S7even: der große Stall hängt beim Platzieren im Charakter): Die Vorschau sitzt mit der Mitte am Treffer des Blickstrahls, ein Stall mit 16 m Länge umschließt so die Figur.
# ESRPG BP_BuildingComponent: Bauten über GROSS cm Radius (heute nur die Ställe, nächstgrößtes Bauteil 512 cm) stehen mindestens Radius + RAND cm vor der Figur, auf den Boden gelegt.
# Der Blickstrahl reicht für sie REICHWEITE cm (UpdateProcess), sonst träfe er bei der Vorschau in dieser Entfernung den Boden nicht und sie bliebe stehen. Kleine Teile bleiben unverändert.
# Wiederholbar; speichert nur BP_BuildingComponent. Aufruf: ue_remote.py "G:/Game/Tools/setup_bau_abstand.py" --project Ash --timeout 300   (Editor offen, kein Play, Oberfläche Englisch)
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

TAG = "ASH-BAUABSTAND"
GROSS, RAND, REICHWEITE = 700.0, 250.0, 3000.0
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
PFAD = "/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent"
bp = unreal.load_asset(PFAD)
RADIUS = '''(fn AshBauRadius ()
  (Utilities|IsValid (Variables|State|GetBuildingObject)
    (:"Is Valid"
      (bind (o e r) (Collision|GetComponentBounds :Component (Class|BPBuildingBaseObject|GetStaticMesh (Variables|State|GetBuildingObject))))
      (return r))
    (:"Is Not Valid"
      (return 0.0))))'''
SETZEN = f'''(fn SetBuildingObjectTransform (NewTransform)
  (bind radius (CallFunction|AshBauRadius))
  (bind pawn (Pawn|GetControlledPawn (Variables|State|GetPlayerController)))
  (bind fuss (Transformation|GetActorLocation :self pawn))
  (bind vor (Transformation|GetActorForwardVector :self pawn))
  (bind ort (.location NewTransform))
  (if (and (> radius {GROSS}) (< (Math|Vector|DotProduct (- ort fuss) vor) (+ radius {RAND})))
    (bind weit (+ fuss (* vor (+ radius {RAND}))))
    (bind (h getroffen) (Collision|LineTraceByChannel :Start (Math|Vector|MakeVector (.x weit) (.y weit) (+ (.z weit) 400.0)) :End (Math|Vector|MakeVector (.x weit) (.y weit) (- (.z weit) 2000.0)) :ActorsToIgnore (Utilities|Array|MakeArray (Variables|State|GetBuildingObject))))
    (bind (b0 b1 t d hloc ip n inn pm a) (Collision|BreakHitResult h))
    (bind neu (Math|Transform|MakeTransform (Math|Vector|MakeVector (.x weit) (.y weit) (select getroffen (.z hloc) (.z ort))) (.rotation NewTransform) (.scale NewTransform)))
    (Variables|State|SetBuildTransform neu)
    (Transformation|SetActorTransform (Variables|State|GetBuildingObject) neu false true)
    (return true)
    (else
      (if (not (Math|Transform|NearlyEqual(Transform) NewTransform (Variables|State|GetBuildTransform) 0.010000 0.010000 0.010000))
        (bind _output_get (Variables|State|SetBuildTransform NewTransform))
        (Transformation|SetActorTransform (Variables|State|GetBuildingObject) _output_get false true)
        (return true)
        (else
          (return false))))))'''
# Der Blickstrahl selbst lässt sich nicht neu schreiben (MakeArray mit zwei Einträgen geht in der DSL nicht), darum setzt UpdateProcess vor jedem Strahl die Länge; Hammer und kleine Teile bekommen MaxTraceDistance (1000 cm).
PROZESS = f"""(fn UpdateProcess ()
  (if (Variables|State|GetIsLocalPlayer)
    (BuildingComponent|Other|PrintDebugInformation)
    (switch Utilities|FlowControl|Switch|SwitchonE_BuildingMode (Variables|State|GetBuildingMode)
      (:NewEnumerator0
        (Components|Tick|SetComponentTickEnabled false)
        (return true))
      (:NewEnumerator1
        (Variables|Settings|SetTraceDistance (select (> (CallFunction|AshBauRadius) {GROSS}) {REICHWEITE} (Variables|Settings|GetMaxTraceDistance)))
        (BuildingComponent|Process|UpdateBuildingPosition))
      (:NewEnumerator2
        (Variables|Settings|SetTraceDistance (Variables|Settings|GetMaxTraceDistance))
        (bind _hitresult (BuildingComponent|Process|GetTraceHitResult))
        (BuildingComponent|Process|UpdateTargetActor :HitResult _hitresult))
      (:NewEnumerator3)
      (:NewEnumerator4)
      (:NewEnumerator5)
      (:NewEnumerator6))
    (else
      (Components|Tick|SetComponentTickEnabled false))))"""


def schreiben(g, code):
    for n in BT.find_nodes(g, ""):
        if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
            BT.delete_node(n)
    BT.write_graph_dsl(g, code)


with tool_raising_exceptions():
    namen = [g.get_name() for g in BT.list_graphs(bp)]
    if "AshBauRadius" not in namen:
        BT.add_function_graph(bp, "AshBauRadius")
    try:
        BT.add_function_param(BT.get_graph(bp, "AshBauRadius"), "Radius", "float", False)
    except RuntimeError as e:
        print(f"{TAG} Rückgabewert schon da:", str(e)[-120:])
    schreiben(BT.get_graph(bp, "AshBauRadius"), RADIUS)
    BT.compile_blueprint(bp, True)
    schreiben(BT.get_graph(bp, "SetBuildingObjectTransform"), SETZEN)
    schreiben(BT.get_graph(bp, "UpdateProcess"), PROZESS)
    BT.compile_blueprint(bp, True)
    for n in ("AshBauRadius", "SetBuildingObjectTransform", "UpdateProcess"):
        print(f"{TAG} {n}:", BT.read_graph_dsl(BT.get_graph(bp, n))[:1800])
print(f"{TAG} BP_BuildingComponent gespeichert", unreal.EditorAssetLibrary.save_asset(PFAD, only_if_is_dirty=False))
