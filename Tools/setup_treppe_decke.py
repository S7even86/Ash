# Kapitel Bauen, Handtest 02.11. (S7even: „treppe snappt nicht von der ceiling her nach unten sowie snappt es nicht von einer anderen treppe nach unten“). Die Andockpunkte stehen in ANDOCK (hausteile_plan.py), hier die Logik dazu:
#   BP_AshBuild_Ceiling  GetNearestSocketTransform: Die Decke hat für Treppen den Punkt in der Mitte (Treppe steht darauf) und je Seite einen Punkt ein Feld davor (Treppe hängt an der Kante). ESRPG nimmt den Punkt,
#                        der dem Treffer am nächsten liegt; auf der Oberseite läge die Grenze 7 cm vor der Kante. Darum zählt für Treppen der waagerechte Abstand zur Deckenmitte doppelt, ab rund 70 cm von der Mitte gilt die Seite.
#   BP_AshBuild_Stairs, _StairsHalf, _StairsDouble, _StairsLong  GetSocketTransforms: frisch aus den Bauteilen statt aus der Liste von BeginPlay. Der Hammer dreht eine Treppe um 90 Grad, die Liste bliebe sonst bei der alten Lage
#                        (der Fuß läge 424 cm neben dem richtigen Punkt, eine angehängte Treppe fiele bei der nächsten Prüfung). DestroyBuildComponents löscht nur Primitive, die Andockpunkte bleiben also erhalten.
# Wiederholbar; speichert nur diese fünf Klassen. Aufruf: ue_remote.py "G:/Game/Tools/setup_treppe_decke.py" --project Ash --timeout 300   (Editor offen, kein Play, Oberfläche Englisch)
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
TAG = "ASH-TREPPEDECKE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
bel = unreal.BlueprintEditorLibrary
DECKE = '''(fn GetNearestSocketTransform (Location SocketName)
  (bind orte (BuildingObject|Base|GetSocketTransforms :SocketName SocketName))
  (if (or (== SocketName "AshStairsSocket") (or (== SocketName "AshStairsHalfSocket") (== SocketName "StairsSocket")))
    (bind mitte (Transformation|GetActorLocation))
    (bind seite (BuildingObject|Base|GetNearestTransform :Location (Math|Vector|MakeVector (- (* 2.0 (.x Location)) (.x mitte)) (- (* 2.0 (.y Location)) (.y mitte)) (.z Location)) :Transforms orte))
    (return seite)
    (else
      (bind nah (BuildingObject|Base|GetNearestTransform :Location Location :Transforms orte))
      (return nah))))'''
TREPPE = '''(fn GetSocketTransforms (SocketName)
  (bind frisch (BuildingObject|Base|MakeSocketTransforms :SocketName SocketName))
  (return frisch))'''
for form, name, code, muss in [("ceiling", "GetNearestSocketTransform", DECKE, "AshStairsSocket")] + [(f, "GetSocketTransforms", TREPPE, "MakeSocketTransforms") for f in ("stairs", "stairshalf", "stairsdouble", "stairslong")]:
    bp = unreal.load_asset(klasse(form))
    with tool_raising_exceptions():
        if not bel.find_graph(bp, name):
            bel.add_function_override(bp, name)
        g = BT.get_graph(bp, name)
        for n in BT.find_nodes(g, ""):
            if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
                BT.delete_node(n)
        BT.write_graph_dsl(g, code)
        BT.compile_blueprint(bp, True)
        gelesen = str(BT.read_graph_dsl(BT.get_graph(bp, name)))
    print(TAG, bp.get_name(), "gelesen:", gelesen.replace("\n", " ")[:900])
    if muss not in gelesen:
        raise RuntimeError(f"{TAG} {bp.get_name()}: Graph nach dem Schreiben unvollständig, nicht gespeichert")
    bp.modify()
    print(TAG, bp.get_name(), "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
