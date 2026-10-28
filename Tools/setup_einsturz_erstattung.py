# Kapitel Bauen, Handtest 28.10. (S7even: „wenn ich den pfeiler abreiße gehen alle darüber hängenden items weg … was ist mit den mats?“
# → „Ja, wie Zerstören“): Teile, die einstürzen, weil ihnen die Stütze fehlt, geben ihre Zutaten zurück wie beim Zerstören – an den
# Spieler, der den Abriss ausgelöst hat (AshRefundDestruct der Baukomponente: Inventar, sonst vor die Füße). Einsturz durch Schaden
# (Gegner) übergibt ESRPG keinen Spieler → nichts.
# ESRPG-Änderungen (docs/esrpg-changes.md):
#   BP_BuildingComponent: Variable AshLetztesZiel; AshRefundDestruct merkt sich als ersten Schritt sein Ziel (Set-Knoten eingehängt,
#     steht auch im DSL von Tools/add_build_refund.mjs) – das Ziel von TryDestruct ist schon erstattet und wird unten übersprungen
#   BP_Building_BaseObject: Variable AshAbrissSpieler (Spieler des laufenden Abrisses; BP_AshBuild_Ceiling reicht ihn an CheckDestruction
#     weiter) und Funktion AshEinsturzErstatten(PlayerController), am Anfang von CompleteRemove eingehängt (Eintritt → AshEinsturzErstatten
#     → bisheriger erster Schritt): mit Spieler, nicht dessen letztes Zerstören-Ziel und ohne Stütze → AshRefundDestruct(sich selbst).
#     Das Ziel von TryRemove ist dort noch gestützt (nichts); ein frisch gebautes Teil, das gleich wieder fällt, bekommt seine Kosten zurück.
# Wiederholbar (hängt nur einmal ein). Speichert nur diese zwei Blueprints. Braucht saubere Pakete: sind sie im Editor ungespeichert
# (z. B. nur vom Lesen der Graphen), Editor ohne Speichern neu starten.
# Aufruf: ue_remote.py "G:/Game/Tools/setup_einsturz_erstattung.py" --project Ash --timeout 300   (Editor offen, kein Play, Oberfläche Englisch)
# Danach: setup_decke_stuetze.py (Decke reicht AshAbrissSpieler weiter). Nach einem neuen Lauf von add_build_refund.mjs genügt dieses Skript erneut.
import sys

import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

TAG = "ASH-EINSTURZ"
BASIS = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Base/BP_Building_BaseObject"
KOMP = "/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent"
BASIS_C = BASIS + ".BP_Building_BaseObject_C"
KOMP_C = KOMP + ".BP_BuildingComponent_C"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
schmutzig = [p for p in (BASIS, KOMP) if p in [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]]
if schmutzig and "--weiter" not in sys.argv:   # --weiter: nur nach einem eigenen, abgebrochenen Lauf
    raise RuntimeError(f"{TAG}: {schmutzig} im Editor ungespeichert – Editor ohne Speichern neu starten, nichts geändert")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
bel = unreal.BlueprintEditorLibrary


def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


def variable(bp, name, typ):
    if name not in [str(n) for n in bel.list_member_variable_names(bp)]:
        bel.add_member_variable(bp, name, pin(typ))


def einhaengen(bp, graph, type_id, merkmal, verbinde):
    # neuen Knoten direkt hinter den Funktions-Eintritt hängen: Eintritt.then → neu → bisheriger erster Schritt; verbinde = [(Eintritt-Ausgang, neu-Eingang)]
    g = BT.get_graph(bp, graph)
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    if any(merkmal in str(i.type_id) for i in infos):
        print(f"{TAG} {bp.get_name()}.{graph}: {merkmal} schon eingehängt")
        return
    eintritt = next(i for i in infos if i.node.get_class().get_name() == "K2Node_FunctionEntry")
    then = next(p for p in eintritt.output_pins if str(p.name) == "then")
    alt = list(then.connected_pins)
    if len(alt) != 1:
        raise RuntimeError(f"{TAG}: {bp.get_name()}.{graph}-Eintritt hat {len(alt)} Folgeschritte (erwartet 1) – nichts eingehängt")
    neu = BT.create_node(g, type_id, unreal.IntPoint(-200, -300))
    ni = BT.get_node_infos([neu])[0]
    ein = {str(p.name): p for p in ni.input_pins}
    aus = {str(p.name): p for p in ni.output_pins}
    BT.break_pins(then.pin_id, alt[0])
    BT.connect_pins(then.pin_id, ein["execute"].pin_id)
    BT.connect_pins(aus["then"].pin_id, alt[0])
    for e_aus, n_ein in verbinde:
        BT.connect_pins(next(p for p in eintritt.output_pins if str(p.name) == e_aus).pin_id, ein[n_ein].pin_id)
    print(f"{TAG} {bp.get_name()}.{graph}: {merkmal} eingehängt")


with tool_raising_exceptions():
    # 1. Baukomponente: Zerstören-Ziel merken
    komp = unreal.load_asset(KOMP)
    variable(komp, "AshLetztesZiel", f'(PinCategory="object",PinSubCategoryObject="{BASIS_C}")')
    einhaengen(komp, "AshRefundDestruct", "Variables|Default|SetAshLetztesZiel", "AshLetztesZiel", [("TargetObject", "AshLetztesZiel")])
    BT.compile_blueprint(komp, False)
    print(f"{TAG} BP_BuildingComponent kompiliert")
    # 2. Grundklasse: Rückgabe beim Einsturz
    bp = unreal.load_asset(BASIS)
    variable(bp, "AshAbrissSpieler", '(PinCategory="object",PinSubCategoryObject="/Script/Engine.PlayerController")')
    if not bel.find_graph(bp, "AshEinsturzErstatten"):
        ed = unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(bp, "AshEinsturzErstatten"))
        ed.add_graph_input_parameter("PlayerController", pin('(PinCategory="object",PinSubCategoryObject="/Script/Engine.PlayerController")'))
    g = BT.get_graph(bp, "AshEinsturzErstatten")
    for n in BT.find_nodes(g, ""):
        if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
            BT.delete_node(n)
    BT.write_graph_dsl(g, f'''(fn AshEinsturzErstatten (PlayerController)
  ; Ash 28.10. (S7even „wie Zerstören“): fällt das Teil, weil ihm die Stütze fehlt, bekommt der Spieler, der den Abriss ausgelöst hat,
  ; die Zutaten zurück (AshRefundDestruct). Übersprungen: sein letztes Zerstören-Ziel (schon erstattet), gestützte Teile (Ziel von
  ; TryRemove), Abriss ohne Spieler (Schaden). Merkt den Spieler für Nachprüfungen (BP_AshBuild_Ceiling.RemoveAttachedObjects).
  (Variables|Default|SetAshAbrissSpieler PlayerController)
  (Utilities|IsValid PlayerController
    (:"Is Valid"
      (bind bc (Utilities|Casting|CastToBP_BuildingComponent :Object (Actor|GetComponentbyClass :self PlayerController :ComponentClass "{KOMP_C}"))
        (:then
          (if (not (== (Class|BPBuildingComponent|GetAshLetztesZiel :self bc) self))
            (bind halt (BuildingObject|Base|CheckSupport))
            (if (not halt)
              (Class|BPBuildingComponent|AshRefundDestruct :self bc :TargetObject self))))))))''')
    print(f"{TAG} AshEinsturzErstatten geschrieben")
    einhaengen(bp, "CompleteRemove", "CallFunction|AshEinsturzErstatten", "AshEinsturzErstatten", [("PlayerController", "PlayerController")])
    BT.compile_blueprint(bp, False)
    print(f"{TAG} BP_Building_BaseObject kompiliert")
# Kontrolle vor dem Speichern lesen: read_graph_dsl markiert das Paket als ungespeichert
print(f"{TAG} CompleteRemove:", str(BT.read_graph_dsl(BT.get_graph(bp, "CompleteRemove")))[:300].replace("\n", " "))
print(f"{TAG} AshRefundDestruct:", str(BT.read_graph_dsl(BT.get_graph(komp, "AshRefundDestruct")))[:300].replace("\n", " "))
for p, a in ((KOMP, komp), (BASIS, bp)):
    a.modify()
    print(f"{TAG} gespeichert {p.split('/')[-1]}", unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False))
