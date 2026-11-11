# Paket 5 Schritt 3: Standardwerte für /Game/Ash/Items/BP_AshCarcass (Kind von BP_LootContainer).
# Logik (per DSL): HasRequiredTool prüft das Item in der Hand (Hotbar) auf RequiredToolTag; TryInteract_BPI (Server)
# öffnet nur mit Werkzeug und füllt beim ersten Öffnen aus InitialLootHandle; Hinweis "Zerlegen" / "Messer nötig".
import unreal

bp = unreal.load_asset("/Game/Ash/Items/BP_AshCarcass")
cdo = unreal.get_default_object(bp.generated_class())
tag = unreal.GameplayTag()
tag.import_text('(TagName="Ash.Tool.Knife")')
cdo.set_editor_property("RequiredToolTag", tag)
cdo.set_editor_property("ContainerName", unreal.Text("Kadaver"))
cdo.set_editor_property("DestroyTime", 1800.0)  # 30 min bis zum Verschwinden (0 erzeugt ESRPG-Timer-Warnung)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
cdo = unreal.get_default_object(bp.generated_class())
print("ASH-CARC", cdo.get_editor_property("RequiredToolTag").export_text(), cdo.get_editor_property("ContainerName"),
      cdo.get_editor_property("DestroyTime"), cdo.get_editor_property("InitialLootHandle").export_text())
