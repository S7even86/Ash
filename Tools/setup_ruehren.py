# Kapitel 16 (31.10., STAND „Mörser-Stößel animieren“): Bauteil AC_AshRuehren dreht beim Arbeiten alle Bauteile des Besitzers mit Tag „AshDreh“ um die Hochachse.
# Es trägt selbst den Tag „AshAktiv“: AC_AshCraftLook schaltet es auf dem Server an und aus (SetActive, repliziert, Muster Bienenschwarm), die Drehung läuft auf jedem Rechner selbst.
# Die Drehachse und den Tag setzt der Besitzer-BP (Tools/setup_moerser.py). Der DSL kann keinen Parent-BeginPlay schreiben, darum ein eigenes Bauteil wie AC_AshCraftLook.
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play, Oberfläche Englisch): ue_remote.py "G:/Game/Tools/setup_ruehren.py" --timeout 300
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

TAG = "ASH-RUEHREN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
P = "/Game/Ash/Items/AC_AshRuehren"
if not eal.does_asset_exist(P):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.ActorComponent)
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("AC_AshRuehren", "/Game/Ash/Items", None, f)
bp = unreal.load_asset(P)
alt = bel.find_graph(bp, "Drehen")   # erste Fassung mit Zeitgeber: der löste nicht aus
if alt:
    bel.remove_graph(bp, alt)
GRAPHEN = {
    "EventGraph": '''(event EventTick (DeltaSeconds)
  (if (Components|Activation|IsActive :self self)
    (for teil (Actor|GetComponentsbyTag :self (Components|GetOwner) :ComponentClass "/Script/Engine.SceneComponent" :Tag "AshDreh")
      (bind _s (Utilities|Casting|CastToSceneComponent teil)
        (:then
          (Transformation|AddLocalRotation :self _s :DeltaRotation (Math|Rotator|MakeRotator :Yaw (* DeltaSeconds 150.0))))))))''',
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
