# Kapitel Bauen, Handtest 01.11. (S7even: in der Bauvorschau ist vorn und hinten nicht zu unterscheiden): die Vorschau zeigt das echte Modell,
# Grün/Rot liegt nur noch als durchsichtige Schicht darüber. Ersetzt ESRPG BP_BuildingComponent.SetBuildingObjectMaterials (vorher: jedes
# Material durch die einfarbigen MI_Can_Build/MI_Cant_Build ersetzt) und setzt deren Deckkraft. Wiederholbar; speichert nur diese vier Assets (dazu MM_Build_T).
# Aufruf: ue_remote.py "G:/Game/Tools/setup_bauvorschau.py" --project Ash --timeout 300   (Editor offen, kein Play, Oberfläche Englisch)
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

TAG = "ASH-BAUVORSCHAU"
DECKKRAFT = 0.35
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
eal = unreal.EditorAssetLibrary
for n in ("MI_Can_Build", "MI_Cant_Build"):
    p = "/Game/EasySurvivalRPG/Materials/Instances/" + n
    mi = unreal.load_asset(p)
    unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(mi, "Opacity", DECKKRAFT)
    unreal.MaterialEditingLibrary.update_material_instance(mi)
    print(f"{TAG} {n} gespeichert", eal.save_asset(p, only_if_is_dirty=False))
# 02.11. Handtest S7even „seine haare sind dann komisch wenn der kopf über dem bauteil liegt“: Die Schicht lief nach der Tiefenunschärfe und damit nach dem Zusammensetzen der Haarsträhnen, sie malte über die Haare.
# Vor der Tiefenunschärfe setzt die Engine die Haare danach darüber (r.HairStrands.ComposeAfterTranslucency = 1, DeferredShadingRenderer.cpp).
m = unreal.load_asset("/Game/EasySurvivalRPG/Materials/Masters/MM_Build_T")
if m.get_editor_property("translucency_pass") != unreal.MaterialTranslucencyPass.MTP_BEFORE_DOF:   # Neuübersetzen legt sonst bei jedem Lauf eine neue Fassung der Datei an
    m.set_editor_property("translucency_pass", unreal.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    unreal.MaterialEditingLibrary.recompile_material(m)
print(f"{TAG} MM_Build_T gespeichert", eal.save_asset("/Game/EasySurvivalRPG/Materials/Masters/MM_Build_T", only_if_is_dirty=True))
PFAD = "/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent"
bp = unreal.load_asset(PFAD)
CODE = '''(fn SetBuildingObjectMaterials (CanBeBuilt)
  (bind _buildingobject (Variables|State|GetBuildingObject))
  (Utilities|IsValid _buildingobject
    (:"Is Valid"
      (for _el (Actor|GetComponentsByClass _buildingobject "/Script/Engine.MeshComponent")
        (Rendering|Material|SetOverlayMaterial _el (select CanBeBuilt (Variables|GlobalSettings|GetCanBuildMaterial) (Variables|GlobalSettings|GetCannotBuildMaterial)))
        ; House-Forge-Modelle sind Nanite: dort wird die Schicht nicht gezeichnet, die Vorschau läuft darum ohne Nanite
        (bind _sm (Utilities|Casting|CastToStaticMeshComponent _el)
          (:then
            (Rendering|SetForceDisableNanite _sm true))
          (:CastFailed)))
      (return true))))'''
with tool_raising_exceptions():
    g = BT.get_graph(bp, "SetBuildingObjectMaterials")
    for n in BT.find_nodes(g, ""):
        if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
            BT.delete_node(n)
    BT.write_graph_dsl(g, CODE)
    BT.compile_blueprint(bp, True)
    print(f"{TAG} neu:", BT.read_graph_dsl(g)[:500])
bp.modify()
print(f"{TAG} BP_BuildingComponent gespeichert", eal.save_asset(PFAD, only_if_is_dirty=False))
