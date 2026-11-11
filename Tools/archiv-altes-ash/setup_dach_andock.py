# Kapitel Bauen, Handtest 03.11. Punkt 4 (S7even: „Wooden roof overhang snapt nicht unten an wooden roof corner“, Dreiecksdach „snappt nur in eine richtung“). Andockpunkte stehen in ANDOCK (hausteile_plan.py).
#   Dachüberstand (BP_AshBuild_RoofOverhang, _2): ESRPG-Dach verlangt einen Halter, der kein Dach ist, oder zwei Dächer; die Dachecke zählt als Dach. CheckSupport bleibt der ESRPG-Ablauf,
#                 danach AshUeberstandHalt: gestützt auch, wenn der Überstand an einer Traufe einer Dachecke außen sitzt (Lage in deren Koordinaten).
#   Dreiecksdach (BP_AshBuild_RoofTriangle, _2, Inv, Inv2): GetSnapTransform bleibt der ESRPG-Ablauf, danach AshDreieckDrehen: Am Dach dreht das Mausrad in 90-Grad-Schritten (ESRPG dreht dort nicht).
#   Rampen (BP_AshBuild_Ramp, _RampHalf, _RampDouble), Punkt 16: ESRPG-Rampe verlangt Bodenkontakt. CheckSupport bleibt der ESRPG-Ablauf, danach AshUeberstandHalt mit den Rampenpunkten:
#                 gestützt auch, wenn die Rampe in einem Rampenpunkt von Wand, Decke, Dreieck-Decke oder Rampe sitzt (ANDOCK RampSocket).
#   03.11. Nachtest: Dachecken (innen, außen, je Variante) GetSnapTransform + AshEckeDrehen (Mausrad an Wand und Decke), Rampen zusätzlich GetSnapTransform + AshRampeDrehen
#                 (Mausrad, wenn die Rampe auf der Fläche steht, also in der Mitte des Halters). Halt an einer Rampe nur, wenn diese an einem festen Teil sitzt (RAMPE_HALT).
#   03.11. Nachtest Punkte 7 und 15 (S7even: „darf ins Gelände ragen, nicht ins Fundament“): Wandfamilie, Pfeiler, Balken CheckBuildStatus + AshPlatzGelaende:
#                 grün auch, wenn außer Gelände nichts sperrt (ESRPG sperrt Gelände für alle Teile außer Fundamenten). Balken ignorieren Fundamente (Bautyp), Wände nicht.
#   03.11. Nachtest Pfosten: Pfeiler CheckSupport + AshUeberstandHalt mit den Pfostenpunkten der Wand.
# Eingehängt hinter den Aufruf der Elternklasse, den das Überschreiben anlegt. Wiederholbar; speichert nur diese Klassen.
# Aufruf: ue_remote.py "G:/Game/Tools/setup_dach_andock.py" --project Ash --timeout 300   (Editor offen, kein Play, Oberfläche Englisch)
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
TAG = "ASH-DACHANDOCK"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":
    unreal.InternationalizationLibrary.set_current_culture("en", False)
bel = unreal.BlueprintEditorLibrary


def passt(orte, v="l"):
    return " ".join(["(or"] * (len(orte) - 1)) + " " + " ".join(
        f"(< (Math|Vector|Distance(Vector) {v} (Math|Vector|MakeVector :X {x:.1f} :Y {y:.1f} :Z {z:.1f})) 2.0)" + (")" if i else "") for i, (x, y, z, *_) in enumerate(orte))


HALT = '''(fn AshUeberstandHalt (Eltern)
  (if Eltern
    (return true))
  (bind ort (Transformation|GetActorLocation))
  (for m (BuildingObject|Base|GetSnappedObjects)
    (Utilities|IsValid m
      (:"Is Valid"
        (if (not (== m self))
          (bind l (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform :self m) ort))
          (if PASST
            (return true))))))
  (return false))'''
RAMPE = sorted({p for f in ("wall", "ceiling", "ceilingtri", "foundation", "ramp", "ramphalf", "rampdouble") for d in ("RampSocket", "AshRampHalfSocket") for p in ANDOCK[f].get(d, [])})
# 03.11. Nachtest: Dachecke an Wand und Decke, Rampe auf Fundament und Decke: ESRPG dreht dort nicht mit dem Mausrad
ECKE_DREH = '''(fn AshEckeDrehen (T Ziel Rad)
  (bind d (Utilities|Casting|CastToBP_Building_Roof Ziel)
    (:then
      (return T))
    (:CastFailed
      (bind schritt (BuildingSystemLibrary|GlobalSettings|GetGlobalBuildingRotationStep))
      (bind gier (* (/ (Math|Float|%(Float) Rad (* 4.0 schritt)) schritt) 90.0))
      (return (Math|Transform|MakeTransform (.location T) (Math|Rotator|CombineRotators (.rotation T) (Math|Rotator|MakeRotator 0.0 0.0 gier)) (.scale T))))))'''
# 03.11. nachts (S7even: „Rampen halten zu weit frei“): eine Rampe an einer Rampe zählt nur, wenn diese an einem festen Teil sitzt (nicht selbst nur an einer Rampe).
# Grenze also: höchstens eine freie Rampe weiter; vorher hielt jede Rampe die nächste ohne Ende.
RAMPE_HALT = '''(fn AshUeberstandHalt (Eltern)
  (if Eltern
    (return true))
  (bind ort (Transformation|GetActorLocation))
  (for m (BuildingObject|Base|GetSnappedObjects)
    (Utilities|IsValid m
      (:"Is Valid"
        (if (not (== m self))
          (bind l (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform :self m) ort))
          (if PASST
            (bind r (Utilities|Casting|CastToBP_Building_Ramp m)
              (:then
                (bind ort2 (Transformation|GetActorLocation :self m))
                (for n (BuildingObject|Base|GetSnappedObjects :self m)
                  (Utilities|IsValid n
                    (:"Is Valid"
                      (bind r2 (Utilities|Casting|CastToBP_Building_Ramp n)
                        (:then)
                        (:CastFailed
                          (bind l2 (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform :self n) ort2))
                          (if PASST2
                            (return true))))))))
              (:CastFailed
                (return true))))))))
  (return false))'''
RAMPE_DREH = '''(fn AshRampeDrehen (T Ziel Rad)
  (bind l (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform :self Ziel) (.location T)))
  (if (< (+ (* (.x l) (.x l)) (* (.y l) (.y l))) 2500.0)
    (bind schritt (BuildingSystemLibrary|GlobalSettings|GetGlobalBuildingRotationStep))
    (bind gier (* (/ (Math|Float|%(Float) Rad (* 4.0 schritt)) schritt) 90.0))
    (return (Math|Transform|MakeTransform (.location T) (Math|Rotator|CombineRotators (.rotation T) (Math|Rotator|MakeRotator 0.0 0.0 gier)) (.scale T))))
  (return T))'''
DREH = '''(fn AshDreieckDrehen (T Ziel Rad)
  (bind d (Utilities|Casting|CastToBP_Building_Roof Ziel)
    (:then
      (bind schritt (BuildingSystemLibrary|GlobalSettings|GetGlobalBuildingRotationStep))
      (bind gier (* (/ (Math|Float|%(Float) Rad (* 4.0 schritt)) schritt) 90.0))
      (return (Math|Transform|MakeTransform (.location T) (Math|Rotator|CombineRotators (.rotation T) (Math|Rotator|MakeRotator 0.0 0.0 gier)) (.scale T))))
    (:CastFailed
      (return T))))'''


def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


def funktion(bp, name, ein, aus, code):
    if not bel.find_graph(bp, name):
        ed = unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(bp, name))
        for n, t in ein:
            ed.add_graph_input_parameter(n, pin(t))
        for n, t in aus:
            ed.add_graph_output_parameter(n, pin(t))
        BT.compile_blueprint(bp, True)
    g = BT.get_graph(bp, name)
    for n in BT.find_nodes(g, ""):
        if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
            BT.delete_node(n)
    BT.write_graph_dsl(g, code)
    BT.compile_blueprint(bp, True)


def p_(info, name, aus=True):
    return next(p for p in (info.output_pins if aus else info.input_pins) if str(p.name) == name)


def haken(bp, override, eigen, rueck, extra):   # Elternaufruf -> eigene Funktion -> Rückgabe; extra: Eingang der eigenen Funktion -> Ausgang des Eintritts
    if not bel.find_graph(bp, override):
        bel.add_function_override(bp, override)
    g = BT.get_graph(bp, override)
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    if any(eigen in str(i.type_id) for i in infos):
        return
    eltern = next(i for i in infos if "CallParentFunction" in i.node.get_class().get_name())
    ziel = next(i for i in infos if i.node.get_class().get_name() == "K2Node_FunctionResult")
    eintritt = next(i for i in infos if i.node.get_class().get_name() == "K2Node_FunctionEntry")
    neu = BT.get_node_infos([BT.create_node(g, f"CallFunction|{eigen}", unreal.IntPoint(300, 200))])[0]
    BT.break_pins(p_(eltern, "then").pin_id, p_(ziel, "execute", False).pin_id)
    BT.connect_pins(p_(eltern, "then").pin_id, p_(neu, "execute", False).pin_id)
    BT.connect_pins(p_(neu, "then").pin_id, p_(ziel, "execute", False).pin_id)
    if rueck is None:   # Rückgabe-Anschluss der Funktion (CheckBuildStatus: einziger Wert)
        rueck = next(str(p.name) for p in ziel.input_pins if str(p.name) != "execute")
    rein, raus = extra[0]
    BT.break_pins(p_(eltern, rueck).pin_id, p_(ziel, rueck, False).pin_id)
    BT.connect_pins(p_(eltern, rueck).pin_id, p_(neu, rein, False).pin_id)
    BT.connect_pins(p_(neu, raus).pin_id, p_(ziel, rueck, False).pin_id)
    for e_in, e_out in extra[1:]:
        BT.connect_pins(p_(eintritt, e_out).pin_id, p_(neu, e_in, False).pin_id)


def speichern(bp, namen):
    for n in namen:
        t = str(BT.read_graph_dsl(BT.get_graph(bp, n)))
        print(TAG, bp.get_name(), n, ":", t.replace("\n", " ")[:500])
        if len(t) < 40:
            raise RuntimeError(f"{TAG} {bp.get_name()} {n} leer, nicht gespeichert")
    bp.modify()
    print(TAG, bp.get_name(), "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))


BASIS_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Base/BP_Building_BaseObject.BP_Building_BaseObject_C"
for form in ("roofoverhang", "roofoverhangv2"):
    bp = unreal.load_asset(klasse(form))
    with tool_raising_exceptions():
        funktion(bp, "AshUeberstandHalt", [("Eltern", '(PinCategory="bool")')], [("Ja", '(PinCategory="bool")')], HALT.replace("PASST", passt(ANDOCK["roofcornerout"]["AshRoofOverhangSocket"])))
        haken(bp, "CheckSupport", "AshUeberstandHalt", "HasSupport", [("Eltern", "Ja")])
        BT.compile_blueprint(bp, True)
    speichern(bp, ["AshUeberstandHalt", "CheckSupport"])
for form in ("rooftri", "rooftriv2", "rooftriinv", "rooftriinvv2"):
    bp = unreal.load_asset(klasse(form))
    with tool_raising_exceptions():
        funktion(bp, "AshDreieckDrehen", [("T", '(PinCategory="struct",PinSubCategoryObject="/Script/CoreUObject.Transform")'), ("Ziel", '(PinCategory="object",PinSubCategoryObject="/Script/Engine.Actor")'),
                                          ("Rad", '(PinCategory="real",PinSubCategory="double")')], [("Neu", '(PinCategory="struct",PinSubCategoryObject="/Script/CoreUObject.Transform")')], DREH)
        haken(bp, "GetSnapTransform", "AshDreieckDrehen", "ReturnTransform", [("T", "Neu"), ("Ziel", "TargetActor"), ("Rad", "InputRotation")])
        BT.compile_blueprint(bp, True)
    speichern(bp, ["AshDreieckDrehen", "GetSnapTransform"])
DREH_EIN = [("T", '(PinCategory="struct",PinSubCategoryObject="/Script/CoreUObject.Transform")'), ("Ziel", '(PinCategory="object",PinSubCategoryObject="/Script/Engine.Actor")'),
            ("Rad", '(PinCategory="real",PinSubCategory="double")')]
DREH_AUS = [("Neu", '(PinCategory="struct",PinSubCategoryObject="/Script/CoreUObject.Transform")')]
for form in ("ramp", "ramphalf", "rampdouble"):
    bp = unreal.load_asset(klasse(form))
    with tool_raising_exceptions():
        funktion(bp, "AshUeberstandHalt", [("Eltern", '(PinCategory="bool")')], [("Ja", '(PinCategory="bool")')], RAMPE_HALT.replace("PASST2", passt(RAMPE, "l2")).replace("PASST", passt(RAMPE)))
        haken(bp, "CheckSupport", "AshUeberstandHalt", "HasSupport", [("Eltern", "Ja")])
        funktion(bp, "AshRampeDrehen", DREH_EIN, DREH_AUS, RAMPE_DREH)
        haken(bp, "GetSnapTransform", "AshRampeDrehen", "ReturnTransform", [("T", "Neu"), ("Ziel", "TargetActor"), ("Rad", "InputRotation")])
        BT.compile_blueprint(bp, True)
    speichern(bp, ["AshUeberstandHalt", "CheckSupport", "AshRampeDrehen", "GetSnapTransform"])
for form in ("roofcornerin", "roofcornerinv2", "roofcornerout", "roofcorneroutv2"):
    bp = unreal.load_asset(klasse(form))
    with tool_raising_exceptions():
        funktion(bp, "AshEckeDrehen", DREH_EIN, DREH_AUS, ECKE_DREH)
        haken(bp, "GetSnapTransform", "AshEckeDrehen", "ReturnTransform", [("T", "Neu"), ("Ziel", "TargetActor"), ("Rad", "InputRotation")])
        BT.compile_blueprint(bp, True)
    speichern(bp, ["AshEckeDrehen", "GetSnapTransform"])
GELAENDE = '''(fn AshPlatzGelaende (Eltern)
  (if Eltern
    (return true))
  (if (not (BuildingObject|Base|CheckSupport))
    (return false))
  (for a (Collision|GetOverlappingActors 0)
    (if (not (BuildingSystemLibrary|Utilities|ActorIsLandscape a))
      (if (not (BuildingObject|Base|CheckBuildCollisions a))
        (return false))))
  (return true))'''
for form in ("wall", "wallv2", "wallwindow", "wallwindowv2", "wallwindowlarge", "wallwindowarc", "doorway", "doorwayarc", "fencefoundation", "pillar01", "beam1", "beam2"):
    bp = unreal.load_asset(klasse(form))
    with tool_raising_exceptions():
        funktion(bp, "AshPlatzGelaende", [("Eltern", '(PinCategory="bool")')], [("Ja", '(PinCategory="bool")')], GELAENDE)
        haken(bp, "CheckBuildStatus", "AshPlatzGelaende", None, [("Eltern", "Ja")])
        BT.compile_blueprint(bp, True)
    speichern(bp, ["AshPlatzGelaende", "CheckBuildStatus"])
# 03.11. Nachtest Pfosten: Stein-Pfeiler oben auf einem Wandende fand bei ESRPG keine Stütze (anderes Ende ging); gestützt auch im Pfostenpunkt einer Wand
bp = unreal.load_asset(klasse("pillar01"))
with tool_raising_exceptions():
    funktion(bp, "AshUeberstandHalt", [("Eltern", '(PinCategory="bool")')], [("Ja", '(PinCategory="bool")')], HALT.replace("PASST", passt(ANDOCK["wall"]["AshPillarSocket"])))
    haken(bp, "CheckSupport", "AshUeberstandHalt", "HasSupport", [("Eltern", "Ja")])
    BT.compile_blueprint(bp, True)
speichern(bp, ["AshUeberstandHalt", "CheckSupport", "AshPlatzGelaende", "CheckBuildStatus"])
