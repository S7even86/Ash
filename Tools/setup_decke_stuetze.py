# Kapitel Bauen, Handtest 28.10. (S7even: Decke soll eine Weile frei überstehen, „geradeaus 2 Felder, schräg 1“): eigene Stützprüfung
# der Ash-Decke BP_AshBuild_Ceiling. Ersetzt ESRPG BP_Building_Ceiling.CheckSupport ganz (der DSL kann keinen Parent-Knoten anlegen):
#   - Nachbau ESRPG: gestützt, wenn ein Halter keine Decke ist (Wand, Pfeiler, Treppe) oder mindestens drei Decken halten
#     (Halter = Nachbar aus GetSnappedObjects, in dessen Andockpunkt die Decke sitzt – BuildingObjectinSocket)
#   - neu: gestützt, wenn eine gebaute Decke derselben Höhe mit eigenem Nicht-Decken-Halter höchstens DECKE_STUETZBEREICH entfernt ist
#   - RemoveAttachedObjects: beim Abriss einer Decke die Decken im Stützbereich neu prüfen lassen (ESRPG prüft nur direkte Nachbarn;
#     CheckDestruction wartet kurz, bis die Decke weg ist)
# Dreieck-Decken behalten die ESRPG-Regel (zählen aber als Decken-Halter). Wiederholbar; speichert nur BP_AshBuild_Ceiling.
# Vorher setup_einsturz_erstattung.py (Variable AshAbrissSpieler in BP_Building_BaseObject).
# Aufruf: ue_remote.py "G:/Game/Tools/setup_decke_stuetze.py" --project Ash --timeout 300   (Editor offen, kein Play, Oberfläche Englisch)
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
TAG = "ASH-DECKENSTUETZE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
PFAD = klasse("ceiling")
DECKE_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Modular/BP_Building_Ceiling.BP_Building_Ceiling_C"
BASIS_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Base/BP_Building_BaseObject.BP_Building_BaseObject_C"
bel = unreal.BlueprintEditorLibrary
bp = unreal.load_asset(PFAD)


def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


if "AshHalterZahl" not in [str(n) for n in bel.list_member_variable_names(bp)]:
    bel.add_member_variable(bp, "AshHalterZahl", pin('(PinCategory="int")'))
for name, ein, aus in (("AshNichtDeckenHalter", [("Decke", f'(PinCategory="object",PinSubCategoryObject="{BASIS_C}")')], [("Ja", '(PinCategory="bool")')]),
                       ("AshTreppeSteht", [("Treppe", f'(PinCategory="object",PinSubCategoryObject="{BASIS_C}")'), ("Decke", f'(PinCategory="object",PinSubCategoryObject="{BASIS_C}")')], [("Ja", '(PinCategory="bool")')]),
                       ("AshImStuetzBereich", [], [("Ja", '(PinCategory="bool")')])):
    if not bel.find_graph(bp, name):
        ed = unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(bp, name))
        for n, t in ein:
            ed.add_graph_input_parameter(n, pin(t))
        for n, t in aus:
            ed.add_graph_output_parameter(n, pin(t))
for name in ("CheckSupport", "RemoveAttachedObjects"):
    if name not in [str(n) for n in bel.list_graph_names(bp)]:
        bel.add_function_override(bp, name)

NAH = lambda d: (f"(and (not (== {d} self)) "   # gebaut lässt sich an fremden Teilen nicht lesen (Vorschau anderer Spieler: unerheblich)
                 f"(<= (Math|Vector|Distance2D(Vector) (Transformation|GetActorLocation :self {d}) (Transformation|GetActorLocation)) {DECKE_STUETZBEREICH}))")
# Deckenpunkte (CeilingSocket) je Halter in dessen Koordinaten: ESRPG-Wandfamilie (Wand, Tür-/Fensterrahmen) oben links/rechts,
# Ash-Pfeiler und -Treppen aus ANDOCK (doppelte Treppe = Obermenge der einfachen), ESRPG-Decke an ihren vier Seiten
HALTER_PUNKTE = [(0, 150, 150), (0, -150, 150)] + [p[:3] for p in ANDOCK["pillar01"]["CeilingSocket"] + ANDOCK["stairsdouble"]["CeilingSocket"]]
DECKE_PUNKTE = [(300, 0, 0), (0, 300, 0), (-300, 0, 0), (0, -300, 0)]
# 02.11. Handtest „Treppe nach unten“: Punkte, an denen eine Treppe wirklich steht (Fundament, Mitte einer Decke) statt an einer Decke oder Treppe zu hängen
TREPPE_STEHT = [p[:3] for p in ANDOCK["foundation"]["AshStairsSocket"] + ANDOCK["foundationtri"]["AshStairsSocket"]] + [(0, 0, 160)]


def PASST(v, punkte):   # (or …) über „v liegt auf einem der Punkte“ (2 cm Spiel)
    gl = [f"(< (Math|Vector|Distance(Vector) {v} (Math|Vector|MakeVector :X {x:.1f} :Y {y:.1f} :Z {z:.1f})) 2.0)" for x, y, z in punkte]
    out = gl[-1]
    for g in reversed(gl[:-1]):
        out = f"(or {g} {out})"
    return out


GRAPHEN = {
    "AshTreppeSteht": f'''(fn AshTreppeSteht (Treppe Decke)
  ; Eine Treppe trägt eine Decke nur, wenn sie selbst steht. Eine hängende Treppe, die Decke an ihrer Seite und der Stützbereich hielten sich sonst nach dem Abriss der Wand im Kreis in der Luft
  (bind ort (Transformation|GetActorLocation :self Treppe))
  (for m (BuildingObject|Base|GetSnappedObjects :self Treppe)
    (Utilities|IsValid m
      (:"Is Valid"
        (if (and (not (== m Decke)) (not (== m Treppe)))
          (bind l (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform :self m) ort))
          (if {PASST("l", TREPPE_STEHT)}
            (return true))))))
  (return false))''',
    "AshNichtDeckenHalter": f'''(fn AshNichtDeckenHalter (Decke)
  ; ESRPG-Halter der Decke = Nachbar (GetSnappedObjects), in dessen CeilingSocket sie sitzt. Die Blueprint-Sprache kann Variablen und reine
  ; Funktionen fremder Bauteile nicht aufrufen (BuildingObjectinSocket, SocketTransforms) – darum über die Lage: Decke in Nachbar-
  ; Koordinaten gleich einem bekannten Deckenpunkt (Wand oben links/rechts, Pfeiler-Ecken, Treppen-Felder bzw. Nachbardecke).
  ; Wahr, sobald ein Halter keine Decke ist; zählt nebenbei die Decken-Halter in AshHalterZahl (ESRPG: ab drei Decken gestützt)
  (Variables|Default|SetAshHalterZahl 0)
  (bind ort (Transformation|GetActorLocation :self Decke))
  (for n (BuildingObject|Base|GetSnappedObjects :self Decke)
    (Utilities|IsValid n
      (:"Is Valid"
        (if (not (== n Decke))
          (bind l (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform :self n) ort))
          (bind _d (Utilities|Casting|CastToBP_Building_Ceiling n)
            (:then
              (if {PASST("l", DECKE_PUNKTE)}
                (Variables|Default|SetAshHalterZahl (+ (Variables|Default|GetAshHalterZahl) 1))))
            (:CastFailed
              (bind _t (Utilities|Casting|CastToBP_Building_Ceiling_Triangle n)
                (:then
                  (if (< (Math|Float|Absolute(Float) (.z l)) 2.0)
                    (Variables|Default|SetAshHalterZahl (+ (Variables|Default|GetAshHalterZahl) 1))))
                (:CastFailed
                  (if {PASST("l", HALTER_PUNKTE)}
                    (bind _tr (Utilities|Casting|CastToBP_Building_Stairs n)
                      (:then
                        (bind steht (CallFunction|AshTreppeSteht :Treppe n :Decke Decke))
                        (if steht
                          (return true)))
                      (:CastFailed
                        (return true))))))))))))
  (return false))''',
    "AshImStuetzBereich": f'''(fn AshImStuetzBereich ()
  ; Stützbereich: gebaute Decke derselben Höhe mit eigenem Nicht-Decken-Halter, Mitte zu Mitte höchstens {DECKE_STUETZBEREICH} cm
  (for d (Actor|GetAllActorsOfClass :ActorClass "{DECKE_C}")
    (if (and {NAH("d")} (< (Math|Float|Absolute(Float) (- (.z (Transformation|GetActorLocation :self d)) (.z (Transformation|GetActorLocation)))) 50.0))
      (bind halter (CallFunction|AshNichtDeckenHalter :Decke (Utilities|Casting|CastToBP_Building_BaseObject d)))
      (if halter
        (return true))))
  (return false))''',
    "CheckSupport": '''(fn CheckSupport ()
  ; ersetzt ESRPG BP_Building_Ceiling.CheckSupport: eigener Nicht-Decken-Halter, sonst drei Decken-Halter, sonst Stützbereich
  (bind direkt (CallFunction|AshNichtDeckenHalter :Decke self))
  (if direkt
    (return true)
    (else
      (if (>= (Variables|Default|GetAshHalterZahl) 3)
        (return true)
        (else
          (bind bereich (CallFunction|AshImStuetzBereich))
          (return bereich))))))''',
    "RemoveAttachedObjects": f'''(fn RemoveAttachedObjects (Destruct)
  ; Decken im Stützbereich neu prüfen lassen (ESRPG prüft nach dem Abriss nur direkte Nachbarn); Spieler des Abrisses aus
  ; AshAbrissSpieler (setup_einsturz_erstattung.py), damit auch diese Decken ihre Zutaten zurückgeben
  (for d (Actor|GetAllActorsOfClass :ActorClass "{DECKE_C}")
    (if {NAH("d")}
      (CallFunction|CheckDestruction :self (Utilities|Casting|CastToBP_Building_BaseObject d) :PlayerController (Variables|Default|GetAshAbrissSpieler))))
  (return false))''',
}
with tool_raising_exceptions():
    BT.compile_blueprint(bp, True)   # neue Funktionen müssen beim Schreiben der Aufrufe schon da sein
    for name, code in GRAPHEN.items():
        g = BT.get_graph(bp, name)
        for n in BT.find_nodes(g, ""):
            if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
                BT.delete_node(n)
        BT.write_graph_dsl(g, code)
        print(f"{TAG} {name} geschrieben")
    BT.compile_blueprint(bp, True)
print(f"{TAG} kompiliert")
bp.modify()
print(f"{TAG} gespeichert", unreal.EditorAssetLibrary.save_asset(PFAD, only_if_is_dirty=False))
