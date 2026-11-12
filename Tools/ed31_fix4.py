# ed31 (12.11.): Nachbesserung nach Bild. C4: nicht die SizeBoxen, sondern die Plaetze samt Beschriftung (VerticalBox AshSlot_Neck/Ring1/Ring2) unsichtbar,
# aber mit Platz (Hidden), damit Backpack und Shield an ihrem Ort bleiben. C5: der Border von W_Notification zeichnete nichts (NoDrawType) -> Vollflaeche, Farbe aus brush_color.
import unreal
def o(pk, n): return unreal.find_object(None, "%s.%s:WidgetTree.%s" % (pk, pk.split("/")[-1], n))
pa, pn = "/Game/Ash/UI/W_ArmorPanel", "/Game/Ash/UI/W_Notification"
unreal.load_asset(pa); unreal.load_asset(pn)
for n in ("Neck", "Ring1", "Ring2"):
    o(pa, "AshSlot_%s_S" % n).set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    o(pa, "AshSlot_" + n).set_editor_property("visibility", unreal.SlateVisibility.HIDDEN)
bd = o(pn, "Border_0")
bg = bd.get_editor_property("background")
bg.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
bd.set_editor_property("background", bg)
for p in (pa, pn):
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(p))
    print("ED31M saved", p, unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False))
