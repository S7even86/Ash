# ed69: Wertebereich der Zeile "UI scale" auf 75-110 % (125 % sprengt das Einstellungsfenster bei 1080p)
import unreal
b = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSettings"); c = unreal.get_default_object(b.generated_class())
k = list(c.get_editor_property("DKey")); i = k.index("ui:groesse")
w = list(c.get_editor_property("DWerte")); w[i] = "|".join("%d %%" % p for p in range(75, 111, 5)); c.set_editor_property("DWerte", w)
unreal.BlueprintEditorLibrary.compile_blueprint(b) if hasattr(unreal, "BlueprintEditorLibrary") else None
print(w[i], unreal.EditorAssetLibrary.save_loaded_asset(b, False))
