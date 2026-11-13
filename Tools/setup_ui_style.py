# Interface Task 1 (Paket 13), Stil-Grundlage: legt die Stil-Assets an, die fehlen, und speichert nur diese eigenen Assets.
# Ablauf (Editor offen, kein Play):
#   1) dieses Skript: Schriften, Texturen, Aufzählungen/Strukturen (leer), String Table, BFL_AshUI, Materialien, Probe-Widget
#   2) MSYS_NO_PATHCONV=1 node Tools/add_ui_style.mjs: Glieder der Aufzählungen/Strukturen über die Editor-Oberfläche, ruft
#      dieses Skript erneut (jetzt entstehen DT_AshUiStyle und DT_AshPlaces), dann BFL_AshUI-Logik und WBP_AshStyleProbe
#   3) dieses Skript erneut (Speichern nach der Blueprint-Arbeit)
# Aufruf: "<Engine-Python>" Tools/ue_remote.py G:/Game/Tools/setup_ui_style.py --project Ash --timeout 300
#
# Quellen: Schriften J:/Lager/_Sicherung/AshLager_alt/Fonts/<Familie>/*.ttf (Tools/fetch_ui_fonts.py), Pinsel und Symbole J:/Lager/_Sicherung/AshLager_alt/UI/{brushes,icons}
# (Tools/render_ui_brushes.py, 9-Slice-Ränder in brushes/margins.json, 2×-Pixel), Tabellen-Saat Tools/ash_tables/ash_ui_style.csv,
# ash_places.csv, ash_ui_strings.csv (Key,de,en – die String Table bekommt de).
# Wege, die in 5.8 funktionieren (für spätere Tasks):
#   - Font Face: AssetImportTask auf die TTF (automated, sonst fragt der Import nach einem Font-Asset); hinting/loading_policy per Python.
#   - Font: FontFactory, font_cache_type per Python; composite_font per CompositeFont.import_text (die Typeface-Strukturen sind in
#     Python nicht als Typen da, import_text geht).
#   - UserDefinedEnum/-Struct: EnumFactory/StructureFactory legen nur leere Assets an; Glieder setzt add_ui_style.mjs über die
#     Editor-Oberfläche (SlateInspector), weil weder Python noch die MCP-Blueprint-Werkzeuge Glieder anlegen können.
#   - String Table: StringTableLibrary.import_table_from_csv_string (Spalten Key,SourceString).
#   - DataTable: DataTableFactory(struct) + DataTableFunctionLibrary.fill_data_table_from_csv_string.
# Tabellen werden nur gefüllt, wenn sie neu sind oder ihnen Zeilen fehlen – danach ist das Asset die Quelle (Farbe ändern: nur in
# DT_AshUiStyle); Tools/export_tables.py legt die Kopien nach Tools/ash_tables.
import csv
import io
import json
import os
import unreal

TAG = "ASH-UISETUP"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary

LAGER = "J:/Lager/_Sicherung/AshLager_alt"
SRC_TABLES = "G:/Game/Tools/ash_tables"
CONTENT = "G:/Game/Ash/Content"
STYLE = "/Game/Ash/UI/Style"
BRUSHES = STYLE + "/Brushes"
ICONS = "/Game/Ash/UI/Icons"
CORE = "/Game/Ash/Core"
ST_PATH = CORE + "/Localization/ST_Ash_UI"
ST_ID = ST_PATH + ".ST_Ash_UI"
PROBE = "/Game/Ash/UI/Windows/WBP_AshStyleProbe"
ENUMS = ["E_AshFontRole", "E_AshRestyleScope", "E_AshHudDensity", "E_AshMarkerType", "E_AshWindow"]
STRUCTS = ["S_AshUiStyle", "S_AshPlace", "S_AshCompassMarker"]
FACES = {"FF_AshOswald_500": "Oswald/Oswald-Medium.ttf", "FF_AshSourceSans_400": "SourceSans3/SourceSans3-Regular.ttf",
         "FF_AshSourceSans_600": "SourceSans3/SourceSans3-Semibold.ttf",
         "FF_AshCormorant_400": "CormorantGaramond/CormorantGaramond-Regular.ttf"}
FONTS = {"F_AshOswald": [("Regular", "FF_AshOswald_500")],
         "F_AshSourceSans": [("Regular", "FF_AshSourceSans_400"), ("Bold", "FF_AshSourceSans_600")],
         "F_AshCormorant": [("Regular", "FF_AshCormorant_400")]}
mine = []   # eigene Asset-Pfade, die am Ende gespeichert werden


def create(path, cls, factory):
    """Asset anlegen, wenn es fehlt; gibt (Asset, neu?) zurück."""
    if eal.does_asset_exist(path):
        return unreal.load_asset(path), False
    folder, name = path.rsplit("/", 1)
    a = tools.create_asset(name, folder, cls, factory)
    print(f"{TAG} angelegt {path}")
    return a, True


def import_file(src, folder, name):
    """Datei importieren, wenn das Asset fehlt oder die Quelle neuer ist als die .uasset-Datei."""
    path = f"{folder}/{name}"
    uasset = CONTENT + path[len("/Game"):] + ".uasset"
    if eal.does_asset_exist(path) and os.path.exists(uasset) and os.path.getmtime(src) <= os.path.getmtime(uasset):
        return unreal.load_asset(path)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", src)
    task.set_editor_property("destination_path", folder)
    task.set_editor_property("destination_name", name)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", False)
    tools.import_asset_tasks([task])
    print(f"{TAG} importiert {path}")
    return unreal.load_asset(path)


def set_if(obj, prop, value):
    if obj.get_editor_property(prop) != value:
        obj.set_editor_property(prop, value)


def linear(text):
    """'#RRGGBB' oder 'rgba(r,g,b,a)' (sRGB wie in der Vorgabe) -> unreal.LinearColor."""
    t = text.strip()
    if t.startswith("#"):
        rgb, a = [int(t[i:i + 2], 16) for i in (1, 3, 5)], 1.0
    else:
        parts = [p.strip() for p in t[t.index("(") + 1:t.index(")")].split(",")]
        rgb, a = [int(p) for p in parts[:3]], float(parts[3])

    def lin(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return unreal.LinearColor(*[lin(c) for c in rgb], a)


def color_text(c):
    return f"(R={c.r:.6f},G={c.g:.6f},B={c.b:.6f},A={c.a:.6f})"


def tex_ref(path):
    name = path.rsplit("/", 1)[1]
    return f"/Script/Engine.Texture2D'{path}.{name}'"


def csv_line(values):
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerow(values)
    return out.getvalue()


# ---------- 1) Schriften ----------
for name, rel in FACES.items():
    face = import_file(f"{LAGER}/Fonts/{rel}", STYLE, name)
    set_if(face, "hinting", unreal.FontHinting.AUTO)
    set_if(face, "loading_policy", unreal.FontLoadingPolicy.LAZY_LOAD)
    mine.append(f"{STYLE}/{name}")
for name, entries in FONTS.items():
    font, _ = create(f"{STYLE}/{name}", unreal.Font, unreal.FontFactory())
    set_if(font, "font_cache_type", unreal.FontCacheType.RUNTIME)
    fonts = ",".join(f'(Name="{tf}",Font=(FontFaceAsset="/Script/Engine.FontFace\'{STYLE}/{ff}.{ff}\'",Hinting=Auto,'
                     f'LoadingPolicy=LazyLoad))' for tf, ff in entries)
    want = unreal.CompositeFont()
    want.import_text(f"(DefaultTypeface=(Fonts=({fonts})))")
    if font.get_editor_property("composite_font").export_text() != want.export_text():
        font.set_editor_property("composite_font", want)
        print(f"{TAG} {name}: Typeface-Einträge {[tf for tf, _ in entries]}")
    mine.append(f"{STYLE}/{name}")

# ---------- 2) Pinsel und Symbole (UI-Gruppe, sRGB, keine Mipmaps, UserInterface2D) ----------
for src_dir, folder, prefix in ((f"{LAGER}/UI/brushes", BRUSHES, "T_AshUI_"), (f"{LAGER}/UI/icons", ICONS, "T_AshIcon_UI_")):
    for fn in sorted(os.listdir(src_dir)):
        if not (fn.startswith(prefix) and fn.endswith(".png")):
            continue
        tex = import_file(f"{src_dir}/{fn}", folder, fn[:-4])
        set_if(tex, "lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
        set_if(tex, "srgb", True)
        set_if(tex, "mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        set_if(tex, "compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        mine.append(f"{folder}/{fn[:-4]}")

# ---------- 3) Aufzählungen und Strukturen (Glieder: add_ui_style.mjs) ----------
for name in ENUMS:
    create(f"{CORE}/{name}", unreal.UserDefinedEnum, unreal.EnumFactory())
    mine.append(f"{CORE}/{name}")
for name in STRUCTS:
    create(f"{CORE}/{name}", unreal.UserDefinedStruct, unreal.StructureFactory())
    mine.append(f"{CORE}/{name}")

# ---------- 4) String Table ST_Ash_UI (Spalte de; en bleibt als Rohübersetzung in der CSV) ----------
st, _ = create(ST_PATH, unreal.StringTable, unreal.StringTableFactory())
rows = list(csv.DictReader(open(f"{SRC_TABLES}/ash_ui_strings.csv", encoding="utf-8")))
missing = [r["Key"] for r in rows if not r["de"].strip() or not r["en"].strip()]
if missing:
    raise RuntimeError(f"{TAG}: ash_ui_strings.csv ohne de/en: {missing}")
want = "Key,SourceString\n" + "".join(csv_line([r["Key"], r["de"]]) for r in rows)
have = {k: unreal.StringTableLibrary.get_table_entry_source_string(ST_ID, k)
        for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)}
if have != {r["Key"]: r["de"] for r in rows}:
    st.modify()
    if not unreal.StringTableLibrary.import_table_from_csv_string(ST_ID, want):
        raise RuntimeError(f"{TAG}: String Table nicht eingelesen")
    print(f"{TAG} ST_Ash_UI: {len(rows)} Einträge")
mine.append(ST_PATH)


# ---------- 5) Tabellen (erst, wenn die Strukturen ihre Glieder haben) ----------
def table(path, struct_name, columns, csv_text, rows_expected):
    struct = unreal.load_asset(f"{CORE}/{struct_name}")
    fac = unreal.DataTableFactory()
    fac.set_editor_property("struct", struct)
    dt, new = create(path, unreal.DataTable, fac)
    have_cols = [str(c) for c in unreal.DataTableFunctionLibrary.get_data_table_column_export_names(dt)]
    if not set(columns) <= set(have_cols):
        if new:
            eal.delete_asset(path)
        print(f"{TAG} {path.rsplit('/', 1)[1]} wartet: {struct_name} hat noch nicht alle Glieder (erst add_ui_style.mjs)")
        return
    if new or len(unreal.DataTableFunctionLibrary.get_data_table_row_names(dt)) < rows_expected:
        dt.modify()
        if not unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, csv_text):
            raise RuntimeError(f"{TAG}: {path} nicht gefüllt")
        print(f"{TAG} {path.rsplit('/', 1)[1]} gefüllt: {len(unreal.DataTableFunctionLibrary.get_data_table_row_names(dt))} Zeilen")
    mine.append(path)


seed = {r["Feld"]: r["Wert"] for r in csv.DictReader(open(f"{SRC_TABLES}/ash_ui_style.csv", encoding="utf-8"))}
margins = json.load(open(f"{LAGER}/UI/brushes/margins.json", encoding="utf-8"))
brush_names = sorted(fn[len("T_AshUI_"):-4] for fn in os.listdir(f"{LAGER}/UI/brushes") if fn.startswith("T_AshUI_") and fn.endswith(".png"))
style = {}
for k, v in seed.items():
    if k in ("BaseFontPx", "MinFontPx"):
        style[k] = f"{float(v):.6f}"
    elif k == "EsrpgFrameTextures":
        style[k] = "(" + ",".join(f'"{n}"' for n in v.split(";")) + ")"
    else:
        style[k] = color_text(linear(v))
style["Brushes"] = "(" + ",".join(f'("{n}", "{tex_ref(BRUSHES + "/T_AshUI_" + n)}")' for n in brush_names) + ")"
style["BrushMarginPx"] = "(" + ",".join(f'("{n}", {float(px):.6f})' for n, px in sorted(margins.items())) + ")"
style_cols = list(style.keys())
table(f"{STYLE}/DT_AshUiStyle", "S_AshUiStyle", style_cols,
      csv_line(["---"] + style_cols) + csv_line(["Default"] + [style[c] for c in style_cols]), 1)

places = list(csv.DictReader(open(f"{SRC_TABLES}/ash_places.csv", encoding="utf-8")))
place_cols = ["Id", "Name", "Location", "Radius", "Icon", "Services"]
place_csv = csv_line(["---"] + place_cols) + "".join(csv_line([
    p["Id"], p["Id"], f'LOCTABLE("{ST_ID}", "{p["NameKey"]}")',
    f'(X={float(p["X"]):.6f},Y={float(p["Y"]):.6f},Z={float(p["Z"]):.6f})', f'{float(p["Radius"]):.6f}',
    tex_ref(f'{ICONS}/{p["Icon"]}'), f'LOCTABLE("{ST_ID}", "{p["ServicesKey"]}")']) for p in places)
table(f"{CORE}/DT_AshPlaces", "S_AshPlace", place_cols, place_csv, len(places))

# ---------- 6) Funktionsbibliothek und Probe-Widget (Logik: add_ui_style.mjs) ----------
create(f"{CORE}/BFL_AshUI", None, unreal.BlueprintFunctionLibraryFactory())
mine.append(f"{CORE}/BFL_AshUI")
create(PROBE, unreal.WidgetBlueprint, unreal.WidgetBlueprintFactory())
mine.append(PROBE)


# ---------- 7) Materialien (Domain UI, durchscheinend) ----------
def node(m, cls, x, y, **props):
    e = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def link(a, a_out, b, b_in):
    if not mel.connect_material_expressions(a, a_out, b, b_in):
        raise RuntimeError(f"{TAG}: Verbindung {a.get_name()}.{a_out} -> {b.get_name()}.{b_in} fehlgeschlagen")


def op(m, cls, x, y, a, b, a_out="", b_out=""):
    """Zwei-Eingangs-Knoten (Multiply/Add/Subtract/Divide/DotProduct/Distance) mit A und B verbunden."""
    e = node(m, cls, x, y)
    link(a, a_out, e, "A")
    link(b, b_out, e, "B")
    return e


def const(m, x, y, v):
    return node(m, unreal.MaterialExpressionConstant, x, y, r=v)


def const3(m, x, y, c):
    return node(m, unreal.MaterialExpressionConstant3Vector, x, y, constant=c)


def branch(m, x, y, a, b, greater, less, a_out="", greater_out="", less_out=""):
    """If: A > B -> greater, sonst less (A == B zählt wie A > B)."""
    e = node(m, unreal.MaterialExpressionIf, x, y)
    link(a, a_out, e, "A")
    link(b, "", e, "B")
    link(greater, greater_out, e, "A > B")
    link(less, less_out, e, "A < B")
    return e


def mask(m, x, y, src, **channels):
    # alle vier Kanäle ausdrücklich setzen: ein neuer ComponentMask hat R und G schon an (09.10.: der Glanz lag deshalb links statt oben)
    channels = {c: channels.get(c, False) for c in ("r", "g", "b", "a")}
    e = node(m, unreal.MaterialExpressionComponentMask, x, y, **channels)
    link(src, "", e, "")
    return e


def material(name, build):
    path = f"{STYLE}/{name}"
    if not eal.does_asset_exist(path):
        m, _ = create(path, unreal.Material, unreal.MaterialFactoryNew())
        m.set_editor_property("material_domain", unreal.MaterialDomain.MD_UI)
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        emissive, opacity = build(m)
        mel.connect_material_property(emissive[0], emissive[1], unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        mel.connect_material_property(opacity[0], opacity[1], unreal.MaterialProperty.MP_OPACITY)
        mel.recompile_material(m)
    mine.append(path)


def build_bar(m):
    # Füllung von links (TexCoord.x < Fill), Glanzstreifen im oberen Drittel (v < 0,3 heller), Glow hebt die Farbe an
    tc = node(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    u = mask(m, -700, -60, tc, r=True)
    v = mask(m, -700, 80, tc, g=True)
    fill = node(m, unreal.MaterialExpressionScalarParameter, -700, -200, parameter_name="Fill", default_value=0.6)
    color = node(m, unreal.MaterialExpressionVectorParameter, -700, 220, parameter_name="Color", default_value=linear("#D9A84A"))
    glow = node(m, unreal.MaterialExpressionScalarParameter, -700, 380, parameter_name="Glow", default_value=0.0)
    filled = branch(m, -450, -120, u, fill, const(m, -600, -120, 0.0), const(m, -600, -40, 1.0))
    gloss = branch(m, -450, 60, v, const(m, -600, 120, 0.3), const(m, -600, 160, 1.0), const(m, -600, 200, 1.18))
    lit = op(m, unreal.MaterialExpressionMultiply, -250, 160, color, gloss)
    boost = op(m, unreal.MaterialExpressionAdd, -450, 380, const(m, -600, 420, 1.0), glow)
    rgb = op(m, unreal.MaterialExpressionMultiply, -100, 200, lit, boost)
    alpha = op(m, unreal.MaterialExpressionMultiply, -100, -60, filled, color, b_out="A")
    return (rgb, ""), (alpha, "")


def build_ring(m):
    # Füllung von unten nach oben (1 - v < Fill) in der Kreismaske RingMask; Critical (0..1) zieht die Farbe zu Rot
    tc = node(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    v = mask(m, -700, 0, tc, g=True)
    up = node(m, unreal.MaterialExpressionOneMinus, -550, 0)
    link(v, "", up, "")
    fill = node(m, unreal.MaterialExpressionScalarParameter, -700, -160, parameter_name="Fill", default_value=0.6)
    color = node(m, unreal.MaterialExpressionVectorParameter, -700, 200, parameter_name="Color", default_value=linear("#D9A84A"))
    critical = node(m, unreal.MaterialExpressionScalarParameter, -700, 380, parameter_name="Critical", default_value=0.0)
    ring = node(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, -400, parameter_name="RingMask",
                texture=unreal.load_asset(f"{BRUSHES}/T_AshUI_RingMask"))
    step = branch(m, -400, -60, up, fill, const(m, -550, -100, 0.0), const(m, -550, -40, 1.0))
    shape = op(m, unreal.MaterialExpressionMultiply, -250, -200, ring, step, a_out="A")
    alpha = op(m, unreal.MaterialExpressionMultiply, -100, -150, shape, color, b_out="A")
    rgb = node(m, unreal.MaterialExpressionLinearInterpolate, -150, 250)
    link(color, "", rgb, "A")
    link(const3(m, -400, 300, linear("#B8322A")), "", rgb, "B")
    link(critical, "", rgb, "Alpha")
    return (rgb, ""), (alpha, "")


def build_map(m):
    # Karte aus dem Render-Target MapRT: Luminanz/Grünanteil -> 5 Palettenfarben, Papierkorn, Vignette 12 %, Tinte an Kanten
    tc = node(m, unreal.MaterialExpressionTextureCoordinate, -1600, 0)
    weights = const3(m, -1400, 300, unreal.LinearColor(0.299, 0.587, 0.114, 1.0))

    def sample(x, y, uv):
        s = node(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y, parameter_name="MapRT",
                 texture=unreal.load_asset(f"{BRUSHES}/T_AshUI_Parchment"))
        link(uv, "", s, "UVs")
        return s

    def lum(s, x, y):
        return op(m, unreal.MaterialExpressionDotProduct, x, y, s, weights, a_out="RGB")
    base = sample(-1400, -200, tc)
    shift_x = op(m, unreal.MaterialExpressionAdd, -1500, 450, tc, node(m, unreal.MaterialExpressionConstant2Vector, -1650, 450, r=1 / 512, g=0.0))
    shift_y = op(m, unreal.MaterialExpressionAdd, -1500, 650, tc, node(m, unreal.MaterialExpressionConstant2Vector, -1650, 650, r=0.0, g=1 / 512))
    l0 = lum(base, -1150, -150)
    lx = lum(sample(-1400, 450, shift_x), -1150, 450)
    ly = lum(sample(-1400, 650, shift_y), -1150, 650)
    total = op(m, unreal.MaterialExpressionAdd, -1000, 100,
               op(m, unreal.MaterialExpressionDotProduct, -1150, 100, base, const3(m, -1400, 120, unreal.LinearColor(1, 1, 1, 1)), a_out="RGB"),
               const(m, -1150, 200, 0.001))
    green = op(m, unreal.MaterialExpressionDivide, -850, 50, base, total, a_out="G")
    pal = {n: const3(m, -900, 300 + 70 * i, linear(c)) for i, (n, c) in enumerate(
        (("Papier", "#8F8A6E"), ("Wasser", "#6E8783"), ("Wald", "#6D7452"), ("Berge", "#7C7562"), ("Wege", "#D8CBA0")))}
    high = branch(m, -650, 500, l0, const(m, -800, 560, 0.75), pal["Wege"], pal["Berge"])
    middle = branch(m, -500, 400, l0, const(m, -650, 440, 0.55), high, pal["Papier"])
    greenish = branch(m, -350, 300, green, const(m, -500, 340, 0.40), pal["Wald"], middle)
    land = branch(m, -200, 200, l0, const(m, -350, 240, 0.18), greenish, pal["Wasser"])
    grain_uv = op(m, unreal.MaterialExpressionMultiply, -500, -400, tc, const(m, -650, -350, 2.0))
    grain = node(m, unreal.MaterialExpressionTextureSampleParameter2D, -350, -450, parameter_name="Parchment",
                 texture=unreal.load_asset(f"{BRUSHES}/T_AshUI_Parchment"))
    link(grain_uv, "", grain, "UVs")
    paper = op(m, unreal.MaterialExpressionMultiply, -50, 100, land, grain, b_out="RGB")
    dist = op(m, unreal.MaterialExpressionDistance, -650, -650, tc, node(m, unreal.MaterialExpressionConstant2Vector, -800, -600, r=0.5, g=0.5))
    d = node(m, unreal.MaterialExpressionSaturate, -500, -650)
    link(op(m, unreal.MaterialExpressionMultiply, -550, -700, dist, const(m, -700, -700, 1.414)), "", d, "")
    vig = op(m, unreal.MaterialExpressionSubtract, -200, -650, const(m, -350, -700, 1.0),
             op(m, unreal.MaterialExpressionMultiply, -350, -600, op(m, unreal.MaterialExpressionMultiply, -420, -600, d, d), const(m, -500, -560, 0.12)))
    shaded = op(m, unreal.MaterialExpressionMultiply, 100, 0, paper, vig)
    ax = node(m, unreal.MaterialExpressionAbs, -950, 450)
    link(op(m, unreal.MaterialExpressionSubtract, -1000, 450, l0, lx), "", ax, "")
    ay = node(m, unreal.MaterialExpressionAbs, -950, 650)
    link(op(m, unreal.MaterialExpressionSubtract, -1000, 650, l0, ly), "", ay, "")
    ink = node(m, unreal.MaterialExpressionSaturate, -650, 700)
    link(op(m, unreal.MaterialExpressionMultiply, -750, 700, op(m, unreal.MaterialExpressionAdd, -850, 550, ax, ay), const(m, -850, 750, 6.0)), "", ink, "")
    rgb = node(m, unreal.MaterialExpressionLinearInterpolate, 300, 100)
    link(shaded, "", rgb, "A")
    link(const3(m, 100, 250, linear("#2F2A20")), "", rgb, "B")
    link(ink, "", rgb, "Alpha")
    return (rgb, ""), (const(m, 300, 300, 1.0), "")


material("M_AshBar", build_bar)
material("M_AshRing", build_ring)
material("M_AshMapParchment", build_map)

# ---------- 8) Speichern (nur eigene Assets) ----------
saved, failed = 0, []
for path in mine:
    if not eal.does_asset_exist(path):
        continue
    a = unreal.load_asset(path)
    if isinstance(a, unreal.Texture2D) or isinstance(a, unreal.FontFace):
        ok = eal.save_loaded_asset(a, only_if_is_dirty=True)
    else:
        a.modify()
        ok = eal.save_loaded_asset(a, only_if_is_dirty=False)
    saved += 1 if ok else 0
    if not ok:
        failed.append(path)
print(f"{TAG} gespeichert {saved} von {len(mine)} eigenen Assets" + (f", FEHLER bei {failed}" if failed else ""))
