import unreal
bp = unreal.load_asset("/Game/Ash/Core/Components/AC_AshCharakterClient")
print("PROBE vars", bp.get_editor_property("generated_class"))
