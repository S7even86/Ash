# Kapitel 16 (29.10., S7even zum Gerbgestell: „standard C, wenn Leder am Trocknen ist, wird es B“): Bauteil AC_AshCraftLook.
# Jede halbe Sekunde, nur auf dem Server (Koop-Handtest 29.10.: die Warteschlange BlueprintsQueue kommt beim Gast nicht an): hat die
# Herstellkomponente des Besitzers Aufträge, zeigt das Standmodell MeshAktiv, sonst MeshLeer. Das Standmodell repliziert (setup_tanningrack.py),
# so sehen Gäste den Wechsel. Die Modelle setzt der Besitzer-BP (Tools/setup_tanningrack.py).
# Köhlermeiler (29.10., S7even „wenn er brennt Rauch und Feuer“): dazu alle Bauteile mit Tag „AshAktiv“ an/aus (SetActive, repliziert).
# Der DSL kann keinen Parent-BeginPlay schreiben – darum ein eigenes Bauteil wie AC_AshShowStaticMesh.
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play, Oberfläche Englisch): ue_remote.py "G:/Game/Tools/setup_craftlook.py" --timeout 300
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

TAG = "ASH-CRAFTLOOK"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
P = "/Game/Ash/Items/AC_AshCraftLook"
if not eal.does_asset_exist(P):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.ActorComponent)
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("AC_AshCraftLook", "/Game/Ash/Items", None, f)
bp = unreal.load_asset(P)


def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


for n in ("MeshLeer", "MeshAktiv"):
    if n not in [str(x) for x in bel.list_member_variable_names(bp)]:
        bel.add_member_variable(bp, n, pin('(PinCategory="object",PinSubCategoryObject="/Script/Engine.StaticMesh")'))
if not bel.find_graph(bp, "Pruefen"):
    bel.add_function_graph(bp, "Pruefen")
CC = "/Game/EasySurvivalRPG/Blueprints/Components/BP_CraftingComponent.BP_CraftingComponent_C"
GRAPHEN = {
    "Pruefen": f'''(fn Pruefen ()
  (bind owner (Components|GetOwner))
  (if (not (Networking|HasAuthority :self owner))
    (return))
  (bind _cc (Utilities|Casting|CastToBP_CraftingComponent (Actor|GetComponentByClass :self owner :ComponentClass "{CC}"))
    (:then
      (bind aktiv (> (Utilities|Array|Length (Crafting|GetBlueprintsQueue :self _cc)) 0))
      (for fx (Actor|GetComponentsbyTag :self owner :ComponentClass "/Script/Engine.ActorComponent" :Tag "AshAktiv")
        (Components|Activation|SetActive :self fx :bNewActive aktiv :bReset false))
      (bind _sm (Utilities|Casting|CastToStaticMeshComponent (Actor|GetComponentByClass :self owner :ComponentClass "/Script/Engine.StaticMeshComponent"))
        (:then
          (if aktiv
            (Components|StaticMesh|SetStaticMesh :self _sm :NewMesh (Variables|Default|GetMeshAktiv))
            (else
              (Components|StaticMesh|SetStaticMesh :self _sm :NewMesh (Variables|Default|GetMeshLeer)))))))))''',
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
