# U5 u4.8 (10.11. nachts, Überwacher-Auftrag Frage 14 Block 4): Blick nach unten in der Ich-Sicht – Kamera höchstens EyeMaxForward (30 cm)
# vor der Figurenmitte, wie im alten Ash (add_first_person.mjs UpdateEyeOffset, S7even 02.10.). UMPS hängt den CameraBoom in der Ich-Sicht
# fest an den Sockel AshEyes (u4.2); beim Hinunterschauen beugt die Animation den Kopf bis 35 cm vor, die Kamera sieht dann nur Boden.
# Lösung ohne Umbau der UMPS-Logik: AC_AshFigur (sitzt schon am Spieler) setzt je Tick, solange der Boom am Sockel AshEyes hängt, die
# Weltposition des Booms auf die Augen mit auf EyeMaxForward begrenztem X im Raum der Figur. Höhe und Seite folgen den Augen.
# Wiederholbar. Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u4_08_blick_unten.py" --project Ash --timeout 180
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U4-08"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
bp = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
bt_dsl.ensure_vars(bp, [("EyeMaxForward", "float"), ("FigurGeladen", "bool")])   # FigurGeladen: u6.3, einmal je Spielfigur
BT.set_variable_category(bp, "EyeMaxForward", "Default")     # Kategorie ändert den DSL-Pfad (Variables|<Kategorie>|Get…), 10.11.
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("EyeMaxForward", 30.0)
tick = cdo.get_editor_property("primary_component_tick")
tick.set_editor_property("tick_group", unreal.TickingGroup.TG_POST_PHYSICS)   # nach der Pose des Körpers rechnen (Sockel AshEyes aktuell), 10.11.
cdo.set_editor_property("primary_component_tick", tick)
print(TAG, "Boom-TargetOffset Vorgabe:", unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter").generated_class()).get_editor_property("CameraBoom").get_editor_property("target_offset") if False else "nicht lesbar am CDO")

for n in ("FigurDiagA", "FigurDiagB"):                        # Diagnose-Graphen vom 10.11. 04:30 entfernen, falls im Speicher
    g_ = next((x for x in BT.list_graphs(bp) if x.get_name() == n), None)
    if g_:
        BT.remove_function_graph(bp, n)                          # erwartet den Namen (10.11.)
F = """(fn FigurAugenBegrenzen (DeltaSeconds)
  (bind ch (Utilities|Casting|CastToThirdPersonCharacter :Object (Components|GetOwner))
    (:then
      ; u6.3 (10.11. 07:05): gespeicherten Aussehen-Code einmal laden, sobald die Figur dem oertlichen Spieler gehoert. Der Einhaengepunkt in
      ; Update Customization laeuft beim Erscheinen noch vor der Besitznahme (IsLocallyControlled falsch); hier ist der Besitz sicher da.
      (if (and (== (Variables|Default|GetFigurGeladen) false) (Pawn|IsLocallyControlled :self ch))
        (Variables|Default|SetFigurGeladen true)
        (CallFunction|FigurLaden))
      (bind boom (Class|ThirdPersonCharacter|GetCameraBoom :self ch))
      ; nur in der Ich-Sicht: UMPS haengt den Boom dort an den Sockel AshEyes (u4.2). Der Boom folgt dem Sockel fest, darum nicht die
      ; Position setzen (die Animation schiebt sie je Bild wieder vor), sondern den TargetOffset des Federarms wie im alten Ash
      ; (UpdateEyeOffset): Versatz = begrenzte Augen minus Augen, im Weltraum. Schulter-Sicht: Versatz 0.
      ; Ich-Sicht erkennen ueber den Eltern-Verweis (Name-Vergleich mit Literal "AshEyes" war im Play immer falsch). Ein einziger Setter mit
      ; select: (if A B) legt B hinter A in denselben Zweig (kein Sonst-Zweig, Branch-Knoten else=0), das zweite Set hob das erste auf (10.11.)
      (bind t (Transformation|GetActorTransform :self ch))
      (bind eyes (Transformation|GetSocketLocation :self (Class|ThirdPersonCharacter|GetBodyMesh :self ch) :InSocketName "AshEyes"))
      (bind lok (Math|Transform|InverseTransformLocation :T t :Location eyes))
      (bind ziel (Math|Transform|TransformLocation :T t
                   :Location (Math|Vector|MakeVector :X (Math|Float|Min(Float) (.x lok) (Variables|Default|GetEyeMaxForward)) :Y (.y lok) :Z (.z lok))))
      (Class|SpringArmComponent|SetTargetOffset
        :TargetOffset (select (== (Transformation|GetAttachParent :self boom) (Class|ThirdPersonCharacter|GetBodyMesh :self ch))
                        (- ziel eyes)
                        (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))
        :self boom))
    (:CastFailed)))"""
dsl = bt_dsl.write_fn(bp, "FigurAugenBegrenzen", [("DeltaSeconds", "float")], F, muss=("GetAttachParent", "SetTargetOffset", "Min", "FigurLaden", "IsLocallyControlled"))
print(TAG, "Funktion", len(dsl))

# EventGraph: Tick → FigurAugenBegrenzen (BeginPlay-Ereignis bleibt leer wie bisher)
g = BT.get_graph(bp, "EventGraph")
alt = str(BT.read_graph_dsl(g))
if "FigurAugenBegrenzen" not in alt:
    for k in BT.find_nodes(g, ""):
        BT.delete_node(k)
    _, n0 = bt_dsl.compile_errors(bp.get_name())
    BT.write_graph_dsl(g, """(event EventBeginPlay)
(event EventTick (DeltaSeconds)
  (CallFunction|FigurAugenBegrenzen :DeltaSeconds DeltaSeconds))""")
    BT.compile_blueprint(bp)
    fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
    neu = str(BT.read_graph_dsl(g))
    if fehler or "FigurAugenBegrenzen" not in neu:
        raise RuntimeError(f"{TAG}: EventGraph – Fehler {fehler} – NICHT gespeichert\n{neu}")
    print(TAG, "EventGraph", neu)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
pt = unreal.get_default_object(bp.generated_class()).get_editor_property("primary_component_tick")
print(TAG, "tick", pt.get_editor_property("start_with_tick_enabled"), pt.get_editor_property("tick_group"))
print(TAG, "FN", str(BT.read_graph_dsl(BT.get_graph(bp, "FigurAugenBegrenzen"))).replace(chr(10), " / ")[-700:])

# Bauteil „AshFigur“ auch an der Spielfigur ThirdPersonCharacter (bisher nur am BP_LobbyPod, u6.5d) – sonst läuft der Tick dort nie.
# Muster u5_u6_05d_pod_bauteil.py. Gleichzeitig der Platz für u6.3/u6.4 (Aussehen-Code an der Spielfigur).
tpc = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sds.k2_gather_subobject_data_for_blueprint(tpc)
namen = [str(lib.get_variable_name(sds.k2_find_subobject_data_from_handle(h))) for h in handles]
if "AshFigur" not in namen:
    neu, grund = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=bp.generated_class(), blueprint_context=tpc))
    sds.rename_subobject(neu, "AshFigur")
    unreal.BlueprintEditorLibrary.compile_blueprint(tpc)
    handles = sds.k2_gather_subobject_data_for_blueprint(tpc)
    namen = [str(lib.get_variable_name(sds.k2_find_subobject_data_from_handle(h))) for h in handles]
    if "AshFigur" not in namen:
        raise RuntimeError(f"{TAG}: AshFigur fehlt an ThirdPersonCharacter: {namen}")
    unreal.EditorAssetLibrary.save_loaded_asset(tpc, only_if_is_dirty=False)
    print(f"{TAG} ThirdPersonCharacter: Bauteil AshFigur angehängt ({grund}), gespeichert")
print(f"{TAG} PASSED AC_AshFigur: EyeMaxForward 30, FigurAugenBegrenzen je Tick, an ThirdPersonCharacter und BP_LobbyPod, gespeichert")
