# Kapitel 16 (30.10., S7even zum Komposter: „voll soll er gefüllt sein und leer nix drin“): Bauteil AC_AshCompostLook.
# Jede halbe Sekunde, nur auf dem Server: liegen im Fach des Besitzers Kompost-Zutaten (3 verdorbenes Fleisch oder 10 Fasern, wie
# AC_AshCompost in Tools/add_farming.mjs) oder fertiger Dünger, zeigt das Standmodell MeshVoll, sonst MeshLeer. Das Standmodell repliziert
# (Tools/setup_kompost.py), so sehen Gäste den Wechsel. Muster: Tools/setup_craftlook.py (eigenes Bauteil, weil der DSL keinen
# Parent-BeginPlay schreiben kann).
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play, Oberfläche Englisch): ue_remote.py "G:/Game/Tools/setup_compostlook.py" --timeout 300
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

TAG = "ASH-COMPOSTLOOK"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
P = "/Game/Ash/Items/AC_AshCompostLook"
if not eal.does_asset_exist(P):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.ActorComponent)
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("AC_AshCompostLook", "/Game/Ash/Items", None, f)
bp = unreal.load_asset(P)


def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


for n in ("MeshLeer", "MeshVoll"):
    if n not in [str(x) for x in bel.list_member_variable_names(bp)]:
        bel.add_member_variable(bp, n, pin('(PinCategory="object",PinSubCategoryObject="/Script/Engine.StaticMesh")'))
if not bel.find_graph(bp, "Pruefen"):
    bel.add_function_graph(bp, "Pruefen")
DT_ITEMS = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items"
CONT_C = "/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent.BP_ContainerComponent_C"
ITEM = lambda row, n: f'(Utilities|Struct|MakeSTRItem (Utilities|Struct|MakeDataTableRowHandle :DataTable "{DT_ITEMS}" :RowName "{row}") {n} -1 -1.0 -1.0)'
GRAPHEN = {
    "Pruefen": f'''(fn Pruefen ()
  (bind owner (Components|GetOwner))
  (if (not (Networking|HasAuthority :self owner))
    (return))
  (bind c (Utilities|Casting|CastToBP_ContainerComponent :Object (Actor|GetComponentbyClass :self owner :ComponentClass "{CONT_C}"))
    (:then
      (bind voll (or (Container|Items|CheckRequiredItems :self c :RequiredItems (Utilities|Array|MakeArray {ITEM("Usable_SpoiledMeat", 3)}))
                     (or (Container|Items|CheckRequiredItems :self c :RequiredItems (Utilities|Array|MakeArray {ITEM("Component_Fiber", 10)}))
                         (Container|Items|CheckRequiredItems :self c :RequiredItems (Utilities|Array|MakeArray {ITEM("Component_Fertilizer", 1)})))))
      (bind _sm (Utilities|Casting|CastToStaticMeshComponent (Actor|GetComponentByClass :self owner :ComponentClass "/Script/Engine.StaticMeshComponent"))
        (:then
          (if voll
            (Components|StaticMesh|SetStaticMesh :self _sm :NewMesh (Variables|Default|GetMeshVoll))
            (else
              (Components|StaticMesh|SetStaticMesh :self _sm :NewMesh (Variables|Default|GetMeshLeer)))))))
    (:CastFailed)))''',
    "EventGraph": '''(event EventBeginPlay
  (Utilities|Time|SetTimerbyFunctionName self "Pruefen" 0.5 :bLooping true))''',
}
with tool_raising_exceptions():
    for name, code in GRAPHEN.items():
        g = BT.get_graph(bp, name)
        for n in BT.find_nodes(g, ""):
            if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
                BT.delete_node(n)
        BT.write_graph_dsl(g, code)
        print(f"{TAG} {name}: {BT.read_graph_dsl(g)!r}")
    BT.compile_blueprint(bp, True)
bp.modify()
print(f"{TAG} gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False))
