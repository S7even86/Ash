# Prüfung Interface Task 1 (Paket 13), Stil-Grundlage.
# Aufruf: Tools/run_check.sh Tools/check_ui_style.py ASH-UISTYLE   (Editor offen, kein Play; die Prüfung startet Play selbst)
# Teil 1 (Editor): alle Stil-Assets da; F_AshOswald/F_AshSourceSans/F_AshCormorant haben Typeface-Einträge mit geladenem Face;
#   Pinsel und Symbole UI-Gruppe, sRGB, ohne Mipmaps, UserInterface2D; DT_AshUiStyle hat „Default“, DT_AshPlaces 8 Zeilen;
#   ST_Ash_UI ≥ 60 Schlüssel = Tools/ash_tables/ash_ui_strings.csv (jede Zeile mit de und en, Text = de);
#   BFL_AshUI.GetPlaceName(Dorf-Mitte) = „[Dorf]“, (0,0,0) = „im Tal“; GetBrush liefert Box/Border/Image richtig.
# Teil 2 (Play, 1 Spieler; die Spieleranzahl wird gelesen, auf 1 gesetzt und danach zurückgesetzt): WBP_AshStyleProbe erzeugen,
#   in den Bildschirm legen, DoRestyle (= BFL_AshUI.Restyle) aufrufen: Textblöcke in F_AshOswald/F_AshSourceSans, 12 px -> 15 px,
#   Farbe #EFE9DC, Border-Pinsel T_AshUI_Box, Knopf-Stil Btn/BtnHover/BtnPressed, Lebensbalken in Health; ein zweiter Aufruf
#   ändert nichts (Seen). MakeKeyHint baut Tasten-Kästchen + Verb.
# Die Prüfung speichert nichts und wechselt die Karte nicht (Play läuft auf der offenen Karte).
import csv
import json
import os
import unreal

TAG = "ASH-UISTYLE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon – erst beenden")
eal = unreal.EditorAssetLibrary
STYLE, BRUSHES, ICONS, CORE = "/Game/Ash/UI/Style", "/Game/Ash/UI/Style/Brushes", "/Game/Ash/UI/Icons", "/Game/Ash/Core"
PROBE = "/Game/Ash/UI/Windows/WBP_AshStyleProbe"
ST_ID = CORE + "/Localization/ST_Ash_UI.ST_Ash_UI"
LAGER = "J:/Lager/_Sicherung/AshLager_alt/UI"
errs = []


def err(text):
    errs.append(text)
    print(f"{TAG} FEHLER {text}")


def srgb_hex(c):
    def enc(v):
        v = max(0.0, min(1.0, v))
        return round(255 * (v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))
    return "#%02X%02X%02X" % (enc(c.r), enc(c.g), enc(c.b))


def near_hex(a, b):
    return all(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) <= 1 for i in (1, 3, 5))


def res_name(brush):
    return brush.resource_object.get_name() if brush.resource_object else None


# ---------- Teil 1: Editor ----------
brushes = sorted(f[:-4] for f in os.listdir(f"{LAGER}/brushes") if f.startswith("T_AshUI_") and f.endswith(".png"))
icons = sorted(f[:-4] for f in os.listdir(f"{LAGER}/icons") if f.startswith("T_AshIcon_UI_") and f.endswith(".png"))
assets = ([f"{STYLE}/{n}" for n in ("FF_AshOswald_500", "FF_AshSourceSans_400", "FF_AshSourceSans_600", "FF_AshCormorant_400", "F_AshOswald",
                                    "F_AshSourceSans", "F_AshCormorant", "DT_AshUiStyle", "M_AshBar", "M_AshRing", "M_AshMapParchment")]
          + [f"{BRUSHES}/{n}" for n in brushes] + [f"{ICONS}/{n}" for n in icons]
          + [f"{CORE}/{n}" for n in ("E_AshFontRole", "E_AshRestyleScope", "E_AshHudDensity", "E_AshMarkerType", "E_AshWindow", "S_AshUiStyle", "S_AshPlace",
                                     "S_AshCompassMarker", "DT_AshPlaces", "BFL_AshUI", "Localization/ST_Ash_UI")] + [PROBE])
missing = [a for a in assets if not eal.does_asset_exist(a)]
if missing:
    err(f"Assets fehlen: {missing}")
if len(brushes) != 31 or len(icons) != 34:
    err(f"Quelldateien: {len(brushes)} Pinsel (erwartet 31), {len(icons)} Symbole (erwartet 34)")
for font, faces in (("F_AshOswald", [("Regular", "FF_AshOswald_500")]), ("F_AshCormorant", [("Regular", "FF_AshCormorant_400")]),
                    ("F_AshSourceSans", [("Regular", "FF_AshSourceSans_400"), ("Bold", "FF_AshSourceSans_600")])):
    f = unreal.load_asset(f"{STYLE}/{font}")
    if f.get_editor_property("font_cache_type") != unreal.FontCacheType.RUNTIME:
        err(f"{font}: Font Cache Type nicht Runtime")
    text = f.get_editor_property("composite_font").export_text()
    for typeface, face in faces:
        if f'Name="{typeface}"' not in text or f"{face}.{face}" not in text:
            err(f"{font}: Typeface-Eintrag {typeface} -> {face} fehlt ({text[:160]})")
        ff = unreal.load_asset(f"{STYLE}/{face}")
        size = os.path.getsize(f"G:/Game/Ash/Content/Ash/UI/Style/{face}.uasset")
        if ff is None or not ff.get_editor_property("source_filename") or size < 50000:
            err(f"{face}: Face nicht geladen (Quelle {ff and ff.get_editor_property('source_filename')}, {size} Bytes)")
for path in [f"{BRUSHES}/{n}" for n in brushes] + [f"{ICONS}/{n}" for n in icons]:
    t = unreal.load_asset(path)
    if t is None:
        continue
    if (t.get_editor_property("lod_group") != unreal.TextureGroup.TEXTUREGROUP_UI or not t.get_editor_property("srgb")
            or t.get_editor_property("mip_gen_settings") != unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS
            or t.get_editor_property("compression_settings") != unreal.TextureCompressionSettings.TC_EDITOR_ICON):
        err(f"{path.rsplit('/', 1)[1]}: nicht UI/sRGB/ohne Mips/UserInterface2D")
rows_style = [str(r) for r in unreal.DataTableFunctionLibrary.get_data_table_row_names(unreal.load_asset(f"{STYLE}/DT_AshUiStyle"))]
rows_places = [str(r) for r in unreal.DataTableFunctionLibrary.get_data_table_row_names(unreal.load_asset(f"{CORE}/DT_AshPlaces"))]
if rows_style != ["Default"]:
    err(f"DT_AshUiStyle Zeilen {rows_style}, erwartet [Default]")
if len(rows_places) != 8:
    err(f"DT_AshPlaces {len(rows_places)} Zeilen, erwartet 8")
strings = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_ui_strings.csv", encoding="utf-8")))
keys = [str(k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)]
if len(keys) < 60:
    err(f"ST_Ash_UI hat {len(keys)} Schlüssel, erwartet mindestens 60")
for r in strings:
    if not r["de"].strip() or not r["en"].strip():
        err(f"ash_ui_strings.csv {r['Key']}: de oder en leer")
    elif unreal.StringTableLibrary.get_table_entry_source_string(ST_ID, r["Key"]) != r["de"]:
        err(f"ST_Ash_UI {r['Key']} ist nicht „{r['de']}“")
if sorted(keys) != sorted(r["Key"] for r in strings):
    err("ST_Ash_UI-Schlüssel weichen von ash_ui_strings.csv ab")
editor_world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
bfl_cdo = unreal.get_default_object(unreal.load_asset(f"{CORE}/BFL_AshUI").generated_class())
for loc, want in (((141500, 82000, 0), "[Dorf]"), ((0, 0, 0), "im Tal"), ((133000, 101000, 500), "[Fluss]")):
    got = str(bfl_cdo.call_method("GetPlaceName", (editor_world, unreal.Vector(*loc))))
    if got != want:
        err(f"GetPlaceName{loc} = „{got}“, erwartet „{want}“")
for name, draw, margin_x in (("Box", unreal.SlateBrushDrawType.BOX, 0.0625), ("DashedGold", unreal.SlateBrushDrawType.BORDER, 0.25),
                             ("Medallion", unreal.SlateBrushDrawType.IMAGE, 0.0)):
    b = bfl_cdo.call_method("GetBrush", (editor_world, name))
    if res_name(b) != f"T_AshUI_{name}" or b.draw_as != draw or abs(b.margin.left - margin_x) > 1e-4:
        err(f"GetBrush({name}) = {res_name(b)} {b.draw_as} Rand {b.margin.left:.4f}")
print(f"{TAG} Teil 1: {len(assets)} Assets, {len(keys)} Texte, {len(rows_places)} Orte, {len(errs)} Fehler")

# ---------- Teil 2: Play mit 1 Spieler ----------
probe_cls = unreal.load_asset(PROBE).generated_class()   # vor Play auflösen (während Play findet die Asset-Bibliothek nichts)
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
PLAY_SECTION = ("Editor", "LevelEditor", "PlayIn")
players_before = json.loads(cfg.call_method("GetSectionPropertyValues", (*PLAY_SECTION, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
if players_before != 1:
    cfg.call_method("SetSectionProperties", (*PLAY_SECTION, json.dumps({"PlayNumberOfClients": 1})))
st = {"t": 0.0, "wall": 0.0, "step": 0, "probe": None, "snap": {}}


def snapshot(p):
    out = {}
    for n in ("Txt12", "Txt19", "Txt28"):
        tb = p.get_editor_property(n)
        f = tb.get_editor_property("font")
        out[n] = (f.font_object.get_name() if f.font_object else None, str(f.typeface_font_name), round(f.size, 2),
                  srgb_hex(tb.get_editor_property("color_and_opacity").specified_color))
    out["Frame"] = res_name(p.get_editor_property("Frame").get_editor_property("background"))
    bs = p.get_editor_property("BtnRestyle").get_editor_property("widget_style")
    out["Btn"] = (res_name(bs.normal), res_name(bs.hovered), res_name(bs.pressed))
    bar = p.get_editor_property("HealthBar")
    out["Bar"] = (srgb_hex(bar.get_editor_property("fill_color_and_opacity")), res_name(bar.get_editor_property("widget_style").background_image))
    out["Seen"] = len(p.get_editor_property("Seen"))
    return out


def create(_):
    world = unreal.EditorLevelLibrary.get_pie_worlds(False)[0]
    pc = unreal.GameplayStatics.get_player_controller(world, 0)
    # WidgetBlueprintLibrary.Create („Create Widget“) ist in Python nicht freigegeben, über die Reflexion aber aufrufbar
    p = unreal.get_default_object(unreal.WidgetLibrary).call_method("Create", (world, probe_cls, pc))
    p.add_to_viewport(100)
    st["probe"] = p
    st["snap"]["vorher"] = snapshot(p)
    print(f"{TAG} vorher: {st['snap']['vorher']}")


def restyle(name):
    def f(_):
        st["probe"].call_method("DoRestyle")
        st["snap"][name] = snapshot(st["probe"])
        print(f"{TAG} {name}: {st['snap'][name]}")
    return f


def verdict_data(_):
    before, one, two = st["snap"]["vorher"], st["snap"]["Restyle 1"], st["snap"]["Restyle 2"]
    if before["Txt12"][0] == one["Txt12"][0]:
        err("Restyle hat die Schrift nicht getauscht")
    want = {"Txt12": ("F_AshSourceSans", "Regular", 15.0), "Txt19": ("F_AshSourceSans", "Regular", 19.0), "Txt28": ("F_AshOswald", "Regular", 28.0)}
    for n, (font, typeface, size) in want.items():
        got = one[n]
        if got[:3] != (font, typeface, size):
            err(f"{n}: {got[:3]}, erwartet {(font, typeface, size)}")
        if not near_hex(got[3], "#EFE9DC"):
            err(f"{n}: Farbe {got[3]}, erwartet #EFE9DC")
    if one["Frame"] != "T_AshUI_Box":
        err(f"Border-Pinsel {one['Frame']}, erwartet T_AshUI_Box")
    if one["Btn"] != ("T_AshUI_Btn", "T_AshUI_BtnHover", "T_AshUI_BtnPressed"):
        err(f"Knopf-Stil {one['Btn']}, erwartet Btn/BtnHover/BtnPressed")
    if not near_hex(one["Bar"][0], "#C8382C") or one["Bar"][1] != "T_AshUI_BarBack":
        err(f"Lebensbalken {one['Bar']}, erwartet Füllung #C8382C und Grund T_AshUI_BarBack")
    if one["Seen"] != 10:
        err(f"Seen hat {one['Seen']} Widgets, erwartet 10 (ganzer Baum des Testfensters)")
    if two != one:
        err(f"zweiter Restyle hat etwas geändert: {two} statt {one}")
    world = unreal.EditorLevelLibrary.get_pie_worlds(False)[0]
    hint = bfl_cdo.call_method("MakeKeyHint", (world, unreal.Text("E"), unreal.Text("Benutzen")))
    kids = list(hint.get_all_children()) if isinstance(hint, unreal.HorizontalBox) else []
    if len(kids) != 2 or not isinstance(kids[0], unreal.Border) or res_name(kids[0].get_editor_property("background")) != "T_AshUI_Key":
        err(f"MakeKeyHint: {hint} mit {kids}, erwartet HorizontalBox aus Border (T_AshUI_Key) und Text")
    st["probe"].remove_from_parent()


STEPS = [(4.0, create), (4.5, restyle("Restyle 1")), (5.0, restyle("Restyle 2")), (5.2, verdict_data), (5.5, None)]


def finish():
    if players_before != 1:
        cfg.call_method("SetSectionProperties", (*PLAY_SECTION, json.dumps({"PlayNumberOfClients": players_before})))
    print(f"{TAG} " + ("PASSED" if not errs else "FAILED: " + " | ".join(errs)))


def tick(dt):
    try:
        if st["step"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(handle)
                finish()
            return
        st["wall"] += dt
        if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
            st["t"] += dt
        elif st["wall"] > 120.0:
            err("Play startet nicht (2 Minuten gewartet)")
            st["step"] = len(STEPS)
            return
        t, fn = STEPS[st["step"]]
        if st["t"] < t:
            return
        st["step"] += 1
        if fn:
            fn(None)
        else:
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme in Schritt {st['step']}: {e}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
handle = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet (Spieler vorher {players_before})")
