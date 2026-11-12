# ed31 (12.11.): C4 Hals/Ring-Plaetze im Inventar einklappen (W_ArmorPanel), C2 Hilfstexte im Lager-Menue groesser (WBP_AshMenuItem.ZusatzText, WBP_AshMenuBand.Untertitel).
# Speichert nur diese drei Pakete. Aufruf: bash Tools/hm_ue.sh "G:/Game/Tools/ed31_fix1.py"
import unreal
UI = "/Game/Ash/UI"
def wid(pk, name):
    unreal.load_asset(pk)
    o = unreal.find_object(None, "%s.%s:WidgetTree.%s" % (pk, pk.split("/")[-1], name))
    assert o, name
    return o
def comp(pk):
    bp = unreal.load_asset(pk)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print("ED31F saved", pk, unreal.EditorAssetLibrary.save_asset(pk, only_if_is_dirty=False))
pk = UI + "/W_ArmorPanel"
for n in ("AshSlot_Neck_S", "AshSlot_Ring1_S", "AshSlot_Ring2_S"):
    w = wid(pk, n)
    w.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    print("ED31F", n, w.get_editor_property("visibility"))
comp(pk)
for pk, n in ((UI + "/Menus/WBP_AshMenuItem", "ZusatzText"), (UI + "/Menus/WBP_AshMenuBand", "Untertitel")):
    w = wid(pk, n)
    f = w.get_editor_property("font")
    print("ED31F vorher", n, f.size)
    f.size = 14.0
    w.set_editor_property("font", f)
    comp(pk)
