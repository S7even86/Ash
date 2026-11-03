# Läden und Stall-Türen mit E (S7even 01.11., Entwurf docs/superpowers/specs/2026-11-01-fensterlaeden-mit-e-design.md), Teil im Blueprint außerhalb der Graphen. Abschnitte (Argument):
#   stall       BP_AshStall, BP_AshStall_Holz: AshTueren repliziert, Merker AshWeit an den oberen Läden. Die zehn Teile selbst replizieren nicht, Gäste drehen sie über OnRep_Stand. Nicht über setup_zucht.py: S7even hat den Holzstall von Hand gebaut
#   reichweite  BP_InteractionComponent: neue Funktion AshReichweite (600 cm bei Merker AshWeit, sonst UsableRange), Vergleich in UpdateTargetActor nimmt sie. ESRPG-Änderung: docs/esrpg-changes.md
#   aufwerten   BP_AshBuild_Window: CompleteUpgrade ruft zuerst AshLaden.Zuruecksetzen (Modell kommt neu und zu)
#   speichern   alles speichern, was add_laden.mjs geschrieben hat
# Wiederholbar. Speichert nur die genannten Blueprints. Aufruf: ue_remote.py "G:/Game/Tools/setup_laden.py <Abschnitt>" --project Ash --timeout 300   (Editor offen, kein Play, Oberfläche Englisch)
import sys

import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

TAG = "ASH-LADEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
F = "/Game/Ash/Systems/Farming/"
B = "/Game/Ash/Systems/Building/"
IC = "/Game/EasySurvivalRPG/Blueprints/Components/BP_InteractionComponent"
LAEDEN = ["BP_AshBuild_Window", "BP_AshBuild_WindowShutter_L", "BP_AshBuild_WindowShutter_R", "BP_AshBuild_WindowShutterArc_L", "BP_AshBuild_WindowShutterArc_R"]
WAS = sys.argv[1]


def speichern(pfad):
    a = unreal.load_asset(pfad)
    bel.compile_blueprint(a)
    a.modify()
    print(TAG, a.get_name(), "gespeichert", eal.save_loaded_asset(a, only_if_is_dirty=False))


if WAS == "stall":
    for n in ("BP_AshStall", "BP_AshStall_Holz"):
        bp = unreal.load_asset(F + n)
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(h), bp)
            name = o.get_name().replace("_GEN_VARIABLE", "") if o else ""
            if name == "AshTueren":
                o.set_editor_property("Offen", [False] * len(o.get_editor_property("Weg")))
                o.set_editor_property("replicates", True)
            elif name.startswith("Beweg"):
                o.set_editor_property("replicates", False)
                o.set_editor_property("component_tags", [name] + (["AshWeit"] if name in ("Beweg0", "Beweg1") else []))
        speichern(F + n)
elif WAS == "reichweite":
    komp = unreal.load_asset(IC)
    with tool_raising_exceptions():
        if not bel.find_graph(komp, "AshReichweite"):
            ed = unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(komp, "AshReichweite"))
            ed.set_is_pure_function(True)
            t = unreal.EdGraphPinType()
            t.import_text('(PinCategory="object",PinSubCategoryObject="/Script/Engine.PrimitiveComponent")')
            ed.add_graph_input_parameter("Komponente", t)
            t = unreal.EdGraphPinType()
            t.import_text('(PinCategory="real",PinSubCategory="double")')
            ed.add_graph_output_parameter("Reichweite", t)
        g = BT.get_graph(komp, "AshReichweite")
        for n in BT.find_nodes(g, ""):
            if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
                BT.delete_node(n)
        BT.write_graph_dsl(g, '''(fn AshReichweite (Komponente)
  ; Ash 01.11. (S7even „Einzeln“): die oberen Stall-Läden hängen ab 4,1 m, vom Boden liegt der Treffer weiter als UsableRange. Nur Teile mit Merker AshWeit bekommen 6 m, alles andere bleibt
  (return (select (Components|ComponentHasTag :self Komponente :Tag "AshWeit") 600.0 (Variables|Settings|GetUsableRange))))''')
        g = BT.get_graph(komp, "UpdateTargetActor")
        infos = BT.get_node_infos(BT.find_nodes(g, ""))
        if any("AshReichweite" in str(i.type_id) for i in infos):
            print(TAG, "UpdateTargetActor: AshReichweite schon eingehängt")
        else:
            usable = [i for i in infos if "GetUsableRange" in str(i.type_id)]
            bruch = [i for i in infos if "BreakHitResult" in str(i.type_id)]
            if len(usable) != 1 or not bruch or len(usable[0].output_pins[0].connected_pins) != 1:
                raise RuntimeError(f"{TAG}: UpdateTargetActor anders als erwartet: UsableRange {len(usable)}, BreakHitResult {len(bruch)} – nichts eingehängt")
            aus = usable[0].output_pins[0]
            vergleich = aus.connected_pins[0]
            neu = BT.get_node_infos([BT.create_node(g, "CallFunction|AshReichweite", unreal.IntPoint(0, 400))])[0]
            BT.break_pins(aus.pin_id, vergleich)
            BT.connect_pins(next(p for p in neu.output_pins if str(p.name) == "Reichweite").pin_id, vergleich)
            BT.connect_pins(next(p for p in bruch[0].output_pins if str(p.name) == "HitComponent").pin_id, next(p for p in neu.input_pins if str(p.name) == "Komponente").pin_id)
            BT.delete_node(usable[0].node)
            print(TAG, "UpdateTargetActor: AshReichweite eingehängt")
        BT.compile_blueprint(komp, False)
    print(TAG, "UpdateTargetActor:", str(BT.read_graph_dsl(BT.get_graph(komp, "UpdateTargetActor"))).replace("\n", " ")[:700])   # vor dem Speichern lesen: read_graph_dsl markiert das Paket als ungespeichert
    speichern(IC)
elif WAS == "aufwerten":
    bp = unreal.load_asset(B + "BP_AshBuild_Window")
    with tool_raising_exceptions():
        if not bel.find_graph(bp, "CompleteUpgrade"):
            bel.add_function_override(bp, "CompleteUpgrade")
        g = BT.get_graph(bp, "CompleteUpgrade")
        infos = BT.get_node_infos(BT.find_nodes(g, ""))
        if any("Zuruecksetzen" in str(i.type_id) for i in infos):
            print(TAG, "CompleteUpgrade: Zuruecksetzen schon eingehängt")
        else:
            eintritt = next(i for i in infos if i.node.get_class().get_name() == "K2Node_FunctionEntry")
            then = next(p for p in eintritt.output_pins if str(p.name) == "then")
            alt = list(then.connected_pins)
            if len(alt) != 1:
                raise RuntimeError(f"{TAG}: CompleteUpgrade-Eintritt hat {len(alt)} Folgeschritte – nichts eingehängt")
            neu = BT.get_node_infos([BT.create_node(g, "Class|ACAshStallTuer|Zuruecksetzen", unreal.IntPoint(-200, -300))])[0]
            haken = BT.get_node_infos([BT.create_node(g, "Variables|Default|GetAshLaden", unreal.IntPoint(-400, -200))])[0]
            BT.break_pins(then.pin_id, alt[0])
            BT.connect_pins(then.pin_id, next(p for p in neu.input_pins if str(p.name) == "execute").pin_id)
            BT.connect_pins(next(p for p in neu.output_pins if str(p.name) == "then").pin_id, alt[0])
            BT.connect_pins(haken.output_pins[0].pin_id, next(p for p in neu.input_pins if str(p.name) == "self").pin_id)
            print(TAG, "CompleteUpgrade: Zuruecksetzen eingehängt")
        BT.compile_blueprint(bp, False)
    print(TAG, "CompleteUpgrade:", str(BT.read_graph_dsl(BT.get_graph(bp, "CompleteUpgrade"))).replace("\n", " ")[:400])
    speichern(B + "BP_AshBuild_Window")
elif WAS == "speichern":
    for p in [F + "AC_AshStallTuer", F + "BP_AshStall", F + "BP_AshStall_Holz"] + [B + n for n in LAEDEN]:
        speichern(p)
else:
    raise RuntimeError(f"{TAG}: unbekannter Abschnitt {WAS}")
print(TAG, WAS, "fertig; offen", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
