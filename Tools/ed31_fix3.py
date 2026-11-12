# ed31 (12.11.): C8 Inventar, Feld Nearby: bei leerer Liste grauer Text "Nothing nearby" (ST_AshUI inv.nearby_none, DE "Nichts in der Naehe"), Take all halb durchsichtig.
# Aenderung: neuer Text AshNearbyNone in W_Inventory + zwei Zeilen am Ende von FIlterFoundNearbyLoot (laeuft je Tick). Speichert nur ST_AshUI und W_Inventory.
import csv, io, sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
CSV = "G:/Game/Tools/ash_tables/ash_st_texte.csv"
ST_PATH = "/Game/Ash/UI/Localization/ST_AshUI"
ST_ID = ST_PATH + ".ST_AshUI"
KEY = "inv.nearby_none"
PK = "/Game/Ash/UI/W_Inventory"
NL = chr(10)
# 1. Text in die String-Tabelle (CSV ist die Quelle, wie hm_menue.py Abschnitt st)
zeilen = list(csv.DictReader(open(CSV, encoding="utf-8")))
if KEY not in {z["Key"] for z in zeilen}:
    with open(CSV, "a", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator=NL).writerow([KEY, "Nothing nearby", "Nichts in der N\u00e4he"])
    zeilen = list(csv.DictReader(open(CSV, encoding="utf-8")))
assert len({z["Key"] for z in zeilen}) == len(zeilen)
out = io.StringIO(); w = csv.writer(out, lineterminator=NL); w.writerow(["Key", "SourceString"])
for z in zeilen:
    w.writerow([z["Key"], z["SourceString"]])
st_t = unreal.load_asset(ST_PATH)
have = {k: unreal.StringTableLibrary.get_table_entry_source_string(ST_ID, k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)}
if have != {z["Key"]: z["SourceString"] for z in zeilen}:
    st_t.modify()
    assert unreal.StringTableLibrary.import_table_from_csv_string(ST_ID, out.getvalue()), "ST nicht eingelesen"
assert unreal.StringTableLibrary.is_registered_table_entry(ST_ID, KEY)
# 2. Widget (Helfer add/w_/font/lin/slot/vis aus u4b_menue.py, Abschnitt "keiner" = nur Helfer laden)
sys.argv = ["ed31_fix3.py", "keiner"]
exec(open("G:/Game/Tools/u4b_menue.py", encoding="utf-8").read())
b = unreal.load_asset(PK)
box = w_(PK, "AshNearbyBox_V")
tb = add(PK, C["TextBlock"], "AshNearbyNone", "AshNearbyBox_V", 1)
assert [c.get_name() for c in box.get_all_children()] == ["AshNearbyHead", "AshNearbyNone", "NearbyLootSizebox"], [c.get_name() for c in box.get_all_children()]
tb.set_editor_property("text", unreal.TextLibrary.text_from_string_table(ST_ID, KEY))
tb.set_editor_property("font", font("F_AshSourceSans", "Regular", 14))
tb.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=lin("#8D887E")))
tb.set_editor_property("shadow_offset", unreal.Vector2D(0, 1))
tb.set_editor_property("shadow_color_and_opacity", SCHATTEN)
slot(tb, pad=(4, 8, 0, 0), h="LEFT")
vis(tb, "COLLAPSED")
antwort = reg("GetWidgets", widgetBlueprint=ref(bp_pfad(PK)))
if isinstance(antwort, dict):
    antwort = antwort.get("widgets") or antwort.get("returnValue", {}).get("widgets") or []
ist_var = {x.get("widgetName"): bool(x.get("bIsVariable")) for x in antwort}
print("ED31K ist_var", ist_var.get("AshNearbyNone"), ist_var.get("AshTakeAll"))
for nm in ("AshNearbyNone", "AshTakeAll"):   # als Variable freigeben (sonst gibt es kein GetAshNearbyNone); nur umschalten, wenn es noch keine ist
    if not ist_var.get(nm, False):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(PK)), widget=ref(f"{bp_pfad(PK)}:WidgetTree.{nm}"), bIsVariable=True)
BT.compile_blueprint(b, True)   # Variable AshNearbyNone anlegen lassen
# Die Funktion FIlterFoundNearbyLoot laesst sich per DSL nicht neu schreiben (Cast/ForEach -> "unreachable code"), darum eine eigene kleine Funktion,
# die im Tick direkt nach FIlterFoundNearbyLoot gerufen wird (Knoten-Chirurgie, bt_dsl.hook_after).
leer = '(Widget|Panel|HasAnyChildren (Variables|W_Inventory|GetNearbyLoot))'
N_ = "(Variables|W_Inventory|GetAshNearbyNone)"
T_ = "(Variables|W_Inventory|GetAshTakeAll)"
CODE = NL.join(["(fn AshNearbyLeer ()",
                "  (if " + leer,
                '    (Widget|SetVisibility ' + N_ + ' "Collapsed")',
                "    (Widget|SetRenderOpacity " + T_ + " 1.0)",
                "    (else",
                '      (Widget|SetVisibility ' + N_ + ' "HitTestInvisible")',
                "      (Widget|SetRenderOpacity " + T_ + " 0.35))))"])
if True:
    dsl = bt_dsl.write_fn(b, "AshNearbyLeer", [], CODE, muss=["GetAshNearbyNone", "SetRenderOpacity"])
    print("ED31K fn", dsl.replace(NL, " | ")[:500])
    gt = bt_dsl.graphs(b)["EventGraph"]
    typ = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(gt, "AshNearbyLeer")]
    if "AshNearbyLeer" in str(BT.read_graph_dsl(gt)):
        raise RuntimeError("Haken schon vorhanden")
    print("ED31K typ", typ)
    _, n0 = bt_dsl.compile_errors(b.get_name())
    neu, dsl2 = bt_dsl.hook_after(gt, "FIlterFoundNearbyLoot", typ[0])
    BT.compile_blueprint(b, True)
    fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
    print("ED31K hook fehler", fehler)
    assert not fehler and "AshNearbyLeer" in dsl2, "Haken fehlerhaft, NICHT gespeichert"
    i0 = dsl2.index("FIlterFoundNearbyLoot")
    print("ED31K tick", dsl2[i0 - 100:i0 + 160].replace(NL, " | "))
for p_ in (ST_PATH, PK):
    print("ED31K saved", p_, unreal.EditorAssetLibrary.save_asset(p_, only_if_is_dirty=False))
