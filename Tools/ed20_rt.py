# ed20: Render-Target der Inventar-Vorschau Groesse setzen/lesen. Aufruf: ed20_rt.py <breite> <hoehe> | speichern
import sys, unreal
P = "/Game/Ash/Shared/BaseAssets/Assets/Art/RenderTarget/RT_CharacterView"
rt = unreal.load_asset(P)
if sys.argv[1] == "speichern":
    print("ED20-RT gespeichert", unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
else:
    rt.set_editor_property("size_x", int(sys.argv[1])); rt.set_editor_property("size_y", int(sys.argv[2]))
    print("ED20-RT", rt.get_editor_property("size_x"), rt.get_editor_property("size_y"))
