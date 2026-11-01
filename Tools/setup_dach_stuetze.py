# Kapitel Bauen, Handtest 01.11. (S7even: Dach rastet die Schräge hinauf nicht ein): eigene Stützprüfung für BP_AshBuild_Roof und _Roof2.
# Ersetzt ESRPG BP_Building_Roof.CheckSupport ganz (der DSL kann keinen Parent-Knoten anlegen):
#   - Nachbau ESRPG: gestützt, wenn ein Halter kein Dach ist oder mindestens DACH_NACHBARN Dächer seitlich halten
#   - neu: gestützt durch das Dach direkt darunter (Kette endet immer am untersten Dach, hält sich also nicht gegenseitig)
#   - neu: gestützt durch das Dach direkt darüber, wenn dieses selbst einen Nicht-Dach-Halter hat (Überstand: ein Feld über die Wand hinaus)
# Halter über die Lage wie setup_decke_stuetze.py (reine Funktionen fremder Bauteile sind im DSL nicht aufrufbar). Beim Abriss prüft ESRPG die
# direkten Nachbarn neu, darum fällt eine Kette von unten nach oben. Wiederholbar; speichert nur die beiden Klassen.
# Aufruf: ue_remote.py "G:/Game/Tools/setup_dach_stuetze.py" --project Ash --timeout 300   (Editor offen, kein Play, Oberfläche Englisch)
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
TAG = "ASH-DACHSTUETZE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
DACH_NACHBARN = 2   # ESRPG BP_Building_Roof.CheckSupport (Knoten integer>=integer)
bel = unreal.BlueprintEditorLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary


def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


def dach_punkte():
    # alle Punkte mit Tag RoofSocket an Nicht-Dach-Klassen, in deren Koordinaten
    punkte = set()
    pfade = [klasse(f) for f, fo in FORMEN.items() if fo["eltern"] not in ("Roof", "Door", "Window", "Floor", "Base")] + [ESRPG + "Modular/BP_Building_RoofWall_Top"]
    for p in pfade:
        b = unreal.load_asset(p)
        for h in sds.k2_gather_subobject_data_for_blueprint(b):
            o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(h), b)
            if isinstance(o, unreal.SceneComponent) and "RoofSocket" in [str(t) for t in o.get_editor_property("component_tags")]:
                l = o.get_editor_property("relative_location")
                punkte.add((round(l.x, 1), round(l.y, 1), round(l.z, 1)))
    return sorted(punkte)


def PASST(v, punkte):   # (or …) über „v liegt auf einem der Punkte“ (2 cm Spiel)
    gl = [f"(< (Math|Vector|Distance(Vector) {v} (Math|Vector|MakeVector :X {x:.1f} :Y {y:.1f} :Z {z:.1f})) 2.0)" for x, y, z in punkte]
    out = gl[-1]
    for g in reversed(gl[:-1]):
        out = f"(or {g} {out})"
    return out


HALTER_PUNKTE = dach_punkte()
print(f"{TAG} Halter-Punkte {HALTER_PUNKTE}")
GRAPHEN = {
    "AshNichtDachHalter": f'''(fn AshNichtDachHalter (Dach)
  ; Wahr, sobald ein Halter kein Dach ist; zählt nebenbei die seitlichen Dächer in AshHalterZahl
  (Variables|Default|SetAshHalterZahl 0)
  (bind ort (Transformation|GetActorLocation :self Dach))
  (for n (BuildingObject|Base|GetSnappedObjects :self Dach)
    (Utilities|IsValid n
      (:"Is Valid"
        (if (not (== n Dach))
          (bind l (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform :self n) ort))
          (bind _d (Utilities|Casting|CastToBP_Building_Roof n)
            (:then
              (if (< (Math|Float|Absolute(Float) (.z l)) 2.0)
                (Variables|Default|SetAshHalterZahl (+ (Variables|Default|GetAshHalterZahl) 1))))
            (:CastFailed
              (if {PASST("l", HALTER_PUNKTE)}
                (return true))))))))
  (return false))''',
    "AshDachInDerSchraege": f'''(fn AshDachInDerSchraege ()
  ; das Dach direkt darunter hält immer, das direkt darüber nur mit eigenem Nicht-Dach-Halter
  (bind ort (Transformation|GetActorLocation))
  (for n (BuildingObject|Base|GetSnappedObjects)
    (Utilities|IsValid n
      (:"Is Valid"
        (if (not (== n self))
          (bind l (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform :self n) ort))
          (bind _d (Utilities|Casting|CastToBP_Building_Roof n)
            (:then
              (if {PASST("l", [(-300, 0, 300)])}
                (return true)
                (else
                  (if {PASST("l", [(300, 0, -300)])}
                    (bind halter (CallFunction|AshNichtDachHalter :Dach n))
                    (if halter
                      (return true))))))
            (:CastFailed))))))
  (return false))''',
    "CheckSupport": f'''(fn CheckSupport ()
  (bind direkt (CallFunction|AshNichtDachHalter :Dach self))
  (if direkt
    (return true)
    (else
      (if (>= (Variables|Default|GetAshHalterZahl) {DACH_NACHBARN})
        (return true)
        (else
          (bind schraege (CallFunction|AshDachInDerSchraege))
          (return schraege))))))''',
}
for form in ("roof", "roofv2"):
    pfad = klasse(form)
    bp = unreal.load_asset(pfad)
    if "AshHalterZahl" not in [str(n) for n in bel.list_member_variable_names(bp)]:
        bel.add_member_variable(bp, "AshHalterZahl", pin('(PinCategory="int")'))
    for name, ein, aus in (("AshNichtDachHalter", [("Dach", f'(PinCategory="object",PinSubCategoryObject="{ESRPG}Base/BP_Building_BaseObject.BP_Building_BaseObject_C")')], [("Ja", '(PinCategory="bool")')]),
                           ("AshDachInDerSchraege", [], [("Ja", '(PinCategory="bool")')])):
        if not bel.find_graph(bp, name):
            ed = unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(bp, name))
            for n, t in ein:
                ed.add_graph_input_parameter(n, pin(t))
            for n, t in aus:
                ed.add_graph_output_parameter(n, pin(t))
    if "CheckSupport" not in [str(n) for n in bel.list_graph_names(bp)]:
        bel.add_function_override(bp, "CheckSupport")
    with tool_raising_exceptions():
        for name, code in GRAPHEN.items():
            g = BT.get_graph(bp, name)
            for n in BT.find_nodes(g, ""):
                if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
                    BT.delete_node(n)
            BT.write_graph_dsl(g, code)
        BT.compile_blueprint(bp, True)
    bp.modify()
    print(f"{TAG} {form} gespeichert", unreal.EditorAssetLibrary.save_asset(pfad, only_if_is_dirty=False))
