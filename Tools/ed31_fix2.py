# ed31 (12.11.): C5 Ueberschrift der Aufnahme-Meldung "Rucksack" -> aus ST_AshUI (frame.backpack: EN "Backpack", DE "Rucksack").
# Haengt an jedes CLIENTAddNotification mit der Ueberschrift "Rucksack" in BPC_PlayerInventoryComponent zwei Knoten (Text aus String-Tabelle -> ToString(Text)).
# W_Notification: Hintergrund der Meldung dunkler, Schatten kraeftiger. Speichert nur diese zwei Pakete.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
ST_ID = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"
KEY = "frame.backpack"
assert unreal.StringTableLibrary.is_registered_table_entry(ST_ID, KEY)
PK = "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent"
b = unreal.load_asset(PK)
gs = bt_dsl.graphs(b)
T_ST, T_TS = "Utilities|Text|MakeTextfromStringTable(Advanced)", "Utilities|String|ToString(Text)"
n_ok = 0
for gn in ("Add Or Drop Item", "Remove Item", "Add Item"):
    g = gs[gn]
    for i in BT.get_node_infos(BT.find_nodes(g, "")):
        if not str(i.type_id).endswith("|CLIENTAddNotification"):
            continue
        p = next((p for p in i.input_pins if "NotificationName" in str(p.name)), None)
        if p is None or str(p.value) != "Rucksack" or list(p.connected_pins):
            continue
        x, y = i.position.x, i.position.y
        st = BT.get_node_infos([BT.create_node(g, T_ST, unreal.IntPoint(x - 700, y + 600 + 160 * n_ok))])[0]
        ts = BT.get_node_infos([BT.create_node(g, T_TS, unreal.IntPoint(x - 350, y + 600 + 160 * n_ok))])[0]
        if n_ok == 0:
            print("ED31G pins", [(str(q.name), str(q.type_id)) for q in st.input_pins], [(str(q.name), str(q.type_id)) for q in st.output_pins], [str(q.name) for q in ts.input_pins], [str(q.name) for q in ts.output_pins])
        tid = next(q for q in st.input_pins if "table" in str(q.name).lower())
        key = next(q for q in st.input_pins if "key" in str(q.name).lower())
        BT.set_pin_value(tid.pin_id, ST_ID)
        BT.set_pin_value(key.pin_id, KEY)
        BT.connect_pins(st.output_pins[0].pin_id, ts.input_pins[0].pin_id)
        BT.connect_pins(ts.output_pins[0].pin_id, p.pin_id)
        n_ok += 1
        print("ED31G", gn, "Knoten verdrahtet", n_ok)
assert n_ok == 4, n_ok
# W_Notification
pk = "/Game/Ash/UI/W_Notification"
unreal.load_asset(pk)
bd = unreal.find_object(None, pk + ".W_Notification:WidgetTree.Border_0")
c = bd.get_editor_property("brush_color")
c.a = 0.6
bd.set_editor_property("brush_color", c)
for n in ("NotificationName", "Notification"):
    t = unreal.find_object(None, pk + ".W_Notification:WidgetTree." + n)
    t.set_editor_property("shadow_offset", unreal.Vector2D(1.0, 1.0))
    t.set_editor_property("shadow_color_and_opacity", unreal.LinearColor(0, 0, 0, 1.0))
for p_ in (PK, pk):
    bp = unreal.load_asset(p_)
    BT.compile_blueprint(bp, True) if p_ == PK else unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    fehler, _ = bt_dsl.compile_errors(bp.get_name()) if p_ == PK else (0, 0)
    print("ED31G compile", p_, "Fehler", fehler)
    assert not fehler, "Kompilierfehler, nicht gespeichert"
for p_ in (PK, pk):
    print("ED31G saved", p_, unreal.EditorAssetLibrary.save_asset(p_, only_if_is_dirty=False))
