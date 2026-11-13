# ED44: Kopfteil-Flags im Klassen-Standard von AC_AshFigur (nur lesen)
import unreal
ac = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur").generated_class()
cdo = unreal.get_default_object(ac)
for f in ("Face", "Hair", "Beard", "Brows", "Lashes"):
    try:
        c = cdo.get_editor_property(f)
        print(f"ED44-CDO {f} {c} main={c.get_editor_property('render_in_main_pass')} onosee={c.get_editor_property('owner_no_see')} hiddenshadow={c.get_editor_property('cast_hidden_shadow')}")
    except Exception as e:
        print(f"ED44-CDO {f} FEHL {e}")
