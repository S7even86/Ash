# U4b Schritt 3: Ash-Hauptmenü in H:\ASH (Band, Einträge, Szene, Verdrahtung über W_LobbyMenu als Hülle).
# Aufruf je Abschnitt (kein Play, Oberfläche Englisch):
#   ue_remote.py "G:/Game/Tools/u4b_menue.py <abschnitt>" --project Ash --timeout 300
#   lesen   nur lesen: Widget-Baum W_LobbyMenu, W_Credits, Schriften, Schriftgrößen der U4a-Fenster
import sys
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT, ContainerType as CT
from toolset_registry import tool_raising_exceptions

TAG = "Ash menue:"
ABSCHNITT = sys.argv[1] if len(sys.argv) > 1 else "lesen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play läuft")
eal = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()


def baum(pfad):
    """Alle Widgets eines Widget-Blueprints: (Name, Klasse, Eltern, Sichtbarkeit)."""
    unreal.load_asset(pfad)
    name = pfad.rsplit("/", 1)[1]
    wt = unreal.find_object(None, f"{pfad}.{name}:WidgetTree")
    out = []
    for w in unreal.ObjectIterator(unreal.Widget):
        if w.get_outer() == wt:
            sl = w.get_editor_property("slot")
            par = sl.get_outer().get_name() if sl else "-"
            out.append((w.get_name(), w.get_class().get_name(), par, str(w.get_editor_property("visibility")).split(".")[-1]))
    return out


if ABSCHNITT == "lesen":
    for e in baum("/Game/Ash/UI/Lobby/W_LobbyMenu"):
        print(TAG, "LobbyMenu", e)
    for a in ar.get_assets_by_path("/Game/Ash/UI", recursive=True):
        n = str(a.asset_name)
        if "Credit" in n or n in ("W_Crafting", "W_InventoryHUD", "W_AshCraftHeader"):
            print(TAG, "Asset", a.package_name, a.asset_class_path.asset_name)
    for f in ("F_AshCinzel", "F_AshOswald", "F_AshSourceSans"):
        cf = unreal.load_asset(f"/Game/Ash/UI/Style/{f}").get_editor_property("composite_font").export_text()
        print(TAG, f, cf[:400])
    for t in ("T_AshMenuLogo",):
        print(TAG, t, eal.does_asset_exist(f"/Game/Ash/UI/Menus/{t}"))
    # Schriftgrößen der U4a-Fenster (Vergleich mit der Fenster-Vorgabe)
    for p in ("/Game/Ash/UI/W_Crafting", "/Game/Ash/UI/W_AshCraftHeader"):
        if not eal.does_asset_exist(p):
            continue
        unreal.load_asset(p)
        wt = unreal.find_object(None, f"{p}.{p.rsplit('/', 1)[1]}:WidgetTree")
        for w in unreal.ObjectIterator(unreal.TextBlock):
            if w.get_outer() == wt:
                fi = w.get_editor_property("font")
                fo = fi.get_editor_property("font_object")
                print(TAG, p.rsplit("/", 1)[1], w.get_name(), repr(str(w.get_editor_property("text")))[:30],
                      fo.get_name() if fo else None, fi.get_editor_property("typeface_font_name"), fi.get_editor_property("size"),
                      fi.get_editor_property("letter_spacing"))


# ===================== Bau-Helfer =====================
import json
MENUS = "/Game/Ash/UI/Menus"
STYLE = "/Game/Ash/UI/Style"
LOBBY = "/Game/Ash/UI/Lobby/W_LobbyMenu"
P_ITEM, P_BAND, P_SZENE, P_MAIN = (f"{MENUS}/WBP_AshMenuItem", f"{MENUS}/WBP_AshMenuBand",
                                   f"{MENUS}/WBP_AshMenuSzene", f"{MENUS}/WBP_AshMainMenu")
P_CREDITS = "/Game/Ash/UI/Lobby/W_Credits"
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
bel = unreal.BlueprintEditorLibrary
meine = []   # eigene Pakete, die am Ende des Abschnitts gespeichert werden

TX = {  # Texte aus Tools/ash_tables/ash_ui_strings.csv (Spalte de)
    "me_continue": "Weiterspielen", "me_new": "Neues Spiel", "me_load": "Laden", "me_coop": "Koop beitreten",
    "me_settings": "Einstellungen", "me_quit": "Beenden", "me_title": "ASH", "me_subtitle": "Arbeitstitel · Slice 0.1",
    "me_version": "Slice 0.1 · Unreal Engine 5.8", "me_choose": "Wählen", "me_nosave": "kein Spielstand",
    "me_quit_ask": "Das Spiel beenden?", "me_yes": "Ja", "me_cancel": "Abbrechen"}
EINTRAEGE = ["me_continue", "me_new", "me_load", "me_coop", "me_settings", "me_quit"]


def lin(hexc, a=1.0):
    """'#RRGGBB' (sRGB) + Deckkraft -> LinearColor."""
    def l(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
    return unreal.LinearColor(l(r), l(g), l(b), a)


def reg(tool, **args):
    """UMG-Werkzeug über die Toolset-Registry (läuft synchron)."""
    r = unreal.ToolsetRegistry.execute_tool("UMGToolSet.UMGToolSet", tool, json.dumps(args))
    if str(r.error):
        raise RuntimeError(f"{tool}: {r.error}")
    v = json.loads(str(r.get_value_as_json_string()))
    return json.loads(v) if isinstance(v, str) else v


def ref(p):
    return {"refPath": p}


def bp_pfad(p):
    return f"{p}.{p.rsplit('/', 1)[1]}"


def w_(bp, name):
    return unreal.find_object(None, f"{bp_pfad(bp)}:WidgetTree.{name}")


def add(bp, cls, name, parent=None, idx=-1):
    """Widget anlegen (gibt es den Namen schon, bleibt es stehen); cls = Klassenpfad."""
    w = w_(bp, name)
    if w:
        return w
    a = dict(widgetBlueprint=ref(bp_pfad(bp)), widgetClass=ref(cls), widgetDisplayName=name, childIndex=idx)
    if parent:
        a["parentWidget"] = ref(f"{bp_pfad(bp)}:WidgetTree.{parent}")
    reg("AddWidget", **a)
    w = w_(bp, name)
    if not w:
        raise RuntimeError(f"{name} nicht angelegt")
    return w


C = {n: f"/Script/UMG.{n}" for n in ("HorizontalBox", "VerticalBox", "Overlay", "SizeBox", "Image", "TextBlock",
                                      "Border", "Button", "NamedSlot", "ScrollBox")}


def slot(w, pad=None, h=None, v=None, fill=None):
    s = w.get_editor_property("slot")
    if pad is not None:
        s.set_editor_property("padding", unreal.Margin(*pad))
    if h:
        s.set_editor_property("horizontal_alignment", getattr(unreal.HorizontalAlignment, "H_ALIGN_" + h))
    if v:
        s.set_editor_property("vertical_alignment", getattr(unreal.VerticalAlignment, "V_ALIGN_" + v))
    if fill is not None:
        sz = s.get_editor_property("size")
        sz.set_editor_property("size_rule", unreal.SlateSizeRule.FILL if fill else unreal.SlateSizeRule.AUTOMATIC)
        s.set_editor_property("size", sz)


def font(fam, face, size, ls=0, mat=None):
    fi = unreal.SlateFontInfo()
    fi.set_editor_property("font_object", unreal.load_asset(f"{STYLE}/{fam}"))
    fi.set_editor_property("typeface_font_name", face)
    fi.set_editor_property("size", size)
    fi.set_editor_property("letter_spacing", ls)
    if mat:
        fi.set_editor_property("font_material", unreal.load_asset(mat))
    return fi


SCHATTEN = lin("#000000", 0.9)   # §3b: Versatz (0, 1), #000000 (90 %)


def text(w, t, fi, col, upper=False, shadow=None, wrap=False):
    w.set_editor_property("text", unreal.Text(t))
    w.set_editor_property("font", fi)
    w.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=col))
    if upper:
        w.set_editor_property("text_transform_policy", unreal.TextTransformPolicy.TO_UPPER)
    if shadow:
        w.set_editor_property("shadow_offset", unreal.Vector2D(0, 1))
        w.set_editor_property("shadow_color_and_opacity", shadow)
    if wrap:
        w.set_editor_property("auto_wrap_text", True)


def brush(res=None, size=None, draw="IMAGE", tint=None, outline=None):
    """SlateBrush; outline = (Breite, LinearColor), Ecken 0."""
    b = unreal.SlateBrush()
    if res:
        b.set_editor_property("resource_object", unreal.load_asset(res))
    if size:
        isz = b.get_editor_property("image_size")
        isz.import_text(f"(X={size[0]},Y={size[1]})")
        b.set_editor_property("image_size", isz)
    b.set_editor_property("draw_as", getattr(unreal.SlateBrushDrawType, draw))
    if tint:
        b.set_editor_property("tint_color", unreal.SlateColor(specified_color=tint))
    if outline is not None:
        o = b.get_editor_property("outline_settings")
        wdt, col = outline
        o.import_text(f"(CornerRadii=(X=0,Y=0,Z=0,W=0),Color=(SpecifiedColor=(R={col.r},G={col.g},B={col.b},A={col.a})),"
                      f"Width={wdt},RoundingType=FixedRadius,bUseBrushTransparency=False)")
        b.set_editor_property("outline_settings", o)
    return b


def image(w, b, col=None):
    w.set_editor_property("brush", b)
    if col:
        w.set_editor_property("color_and_opacity", col)


def vis(w, v):
    w.set_editor_property("visibility", getattr(unreal.SlateVisibility, v))


def drehen(w, grad):
    t = unreal.WidgetTransform()
    t.set_editor_property("angle", grad)
    w.set_editor_property("render_transform", t)


def neues_wbp(p):
    if not eal.does_asset_exist(p):
        folder, name = p.rsplit("/", 1)
        tools.create_asset(name, folder, unreal.WidgetBlueprint, unreal.WidgetBlueprintFactory())
        print(TAG, "angelegt", p)
    meine.append(p)
    return unreal.load_asset(p)


def variable(bp, name, typ, editierbar=False, objekt=None, liste=False):
    b = unreal.load_asset(bp)
    if name in BT.list_variables(b):
        return
    ct = CT.ARRAY if liste and hasattr(unreal, "ContainerType") else None
    if objekt:
        BT.add_object_variable(b, name, objekt, container_type=ct)
    else:
        BT.add_variable(b, name, typ, container_type=ct)
    if editierbar:
        BT.set_variable_instance_editable(b, name, True)


def kompilieren(bp):
    b = unreal.load_asset(bp)
    bel.compile_blueprint(b)
    st = str(b.get_editor_property("status")).split(".")[-1]
    print(TAG, "kompiliert", bp, st)
    return st


def speichern():
    for p in dict.fromkeys(meine):
        print(TAG, "gespeichert" if eal.save_asset(p, only_if_is_dirty=False) else "NICHT gespeichert", p)


# ---------- Material-Helfer (Muster setup_ui_style.py) ----------
def node(m, cls, x, y, **props):
    e = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def link(a, a_out, b, b_in):
    if not mel.connect_material_expressions(a, a_out, b, b_in):
        raise RuntimeError(f"Verbindung {a.get_name()}.{a_out} -> {b.get_name()}.{b_in}")


def op(m, cls, x, y, a, b, a_out="", b_out=""):
    e = node(m, cls, x, y)
    link(a, a_out, e, "A")
    link(b, b_out, e, "B")
    return e


def const(m, x, y, v):
    return node(m, unreal.MaterialExpressionConstant, x, y, r=v)


def const3(m, x, y, c):
    return node(m, unreal.MaterialExpressionConstant3Vector, x, y, constant=c)


def mask(m, x, y, src, ch):
    e = node(m, unreal.MaterialExpressionComponentMask, x, y, **{c: c == ch for c in ("r", "g", "b", "a")})
    link(src, "", e, "")
    return e


def sat(m, x, y, src):
    e = node(m, unreal.MaterialExpressionSaturate, x, y)
    link(src, "", e, "")
    return e


def lerp(m, x, y, a, b, alpha):
    e = node(m, unreal.MaterialExpressionLinearInterpolate, x, y)
    link(a, "", e, "A")
    link(b, "", e, "B")
    link(alpha, "", e, "Alpha")
    return e


def rampe(m, x, y, s, lo, hi):
    """saturate((s - lo) / (hi - lo))"""
    d = op(m, unreal.MaterialExpressionSubtract, x, y, s, const(m, x - 150, y + 40, lo))
    return sat(m, x + 300, y, op(m, unreal.MaterialExpressionDivide, x + 150, y, d, const(m, x, y + 80, hi - lo)))


def wenn(m, x, y, a, b, groesser, kleiner):
    e = node(m, unreal.MaterialExpressionIf, x, y)
    link(a, "", e, "A")
    link(b, "", e, "B")
    link(groesser, "", e, "A > B")
    link(groesser, "", e, "A == B")
    link(kleiner, "", e, "A < B")
    return e


def material(name, build):
    """UI-Material (durchscheinend); Farbe und Deckkraft jeweils mal Vertex-Farbe (Tönung bzw. Text-/Schattenfarbe)."""
    path = f"{STYLE}/{name}"
    if not eal.does_asset_exist(path):
        m = tools.create_asset(name, STYLE, unreal.Material, unreal.MaterialFactoryNew())
        m.set_editor_property("material_domain", unreal.MaterialDomain.MD_UI)
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        rgb, alpha = build(m)
        vc = node(m, unreal.MaterialExpressionVertexColor, -300, 500)
        rgb2 = op(m, unreal.MaterialExpressionMultiply, 0, 0, rgb, vc)
        a2 = op(m, unreal.MaterialExpressionMultiply, 0, 200, alpha, vc, b_out="A")
        mel.connect_material_property(rgb2, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        mel.connect_material_property(a2, "", unreal.MaterialProperty.MP_OPACITY)
        mel.recompile_material(m)
        print(TAG, "Material angelegt", path)
    meine.append(path)


def b_textgold(m):   # §3b Schriftzug: senkrecht #F6DD9E -> #C08F3A (55 %) -> #6E4E1D; Text-UV 0..1 liegt in TexCoord[1]
    v = mask(m, -1200, 0, node(m, unreal.MaterialExpressionTextureCoordinate, -1400, 0, coordinate_index=1), "g")
    c0, c1, c2 = const3(m, -900, -300, lin("#F6DD9E")), const3(m, -900, -200, lin("#C08F3A")), const3(m, -900, -100, lin("#6E4E1D"))
    oben = lerp(m, -400, -250, c0, c1, rampe(m, -1000, 100, v, 0.0, 0.55))
    unten = lerp(m, -400, -50, c1, c2, rampe(m, -1000, 300, v, 0.55, 1.0))
    return wenn(m, -200, -150, v, const(m, -350, 100, 0.55), unten, oben), const(m, -200, 300, 1.0)


def b_bandgrund(m):   # §3b Band: waagerecht #080808, 0 % (92 %) -> 75 % (80 %) -> 100 % (0 %)
    u = mask(m, -1200, 0, node(m, unreal.MaterialExpressionTextureCoordinate, -1400, 0), "r")
    a1 = lerp(m, -400, -100, const(m, -600, -150, 0.92), const(m, -600, -100, 0.80), rampe(m, -1000, 100, u, 0.0, 0.75))
    a2 = lerp(m, -400, 100, const(m, -600, 150, 0.80), const(m, -600, 200, 0.0), rampe(m, -1000, 300, u, 0.75, 1.0))
    return const3(m, -200, -200, lin("#080808")), wenn(m, -200, 0, u, const(m, -350, 250, 0.75), a2, a1)


def b_vignette(m):   # Szene: oben und unten dunkel (je 28 % der Höhe, quadratisch auslaufend, höchstens 75 %)
    v = mask(m, -1200, 0, node(m, unreal.MaterialExpressionTextureCoordinate, -1400, 0), "g")
    oben = node(m, unreal.MaterialExpressionOneMinus, -500, -100)
    link(rampe(m, -1000, -100, v, 0.0, 0.28), "", oben, "")
    mx = op(m, unreal.MaterialExpressionMax, -350, 0, oben, rampe(m, -1000, 200, v, 0.72, 1.0))
    a = op(m, unreal.MaterialExpressionMultiply, -150, 0, op(m, unreal.MaterialExpressionMultiply, -250, 0, mx, mx), const(m, -300, 150, 0.75))
    return const3(m, -200, -200, lin("#000000")), a


def b_knopfgold(m):   # §3b Hauptknopf: senkrecht #ECC777 -> #A8782B
    v = mask(m, -800, 0, node(m, unreal.MaterialExpressionTextureCoordinate, -1000, 0), "g")
    return lerp(m, -400, 0, const3(m, -600, -100, lin("#ECC777")), const3(m, -600, 0, lin("#A8782B")), v), const(m, -300, 200, 1.0)


KNOPF_GRUND, KNOPF_RAND, HELL = lin("#0A0908", 0.30), lin("#C9963E", 0.55), lin("#F0CF7A")


def taste_box(bp, name, parent, zeichen):   # Tasten-Kästchen (abgeleitet): wie Knopf, Innenabstand 2/6, Oswald 500 13
    b = add(bp, C["Border"], name, parent)
    b.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=KNOPF_GRUND, outline=(1, KNOPF_RAND)))
    b.set_editor_property("padding", unreal.Margin(6, 2, 6, 2))
    t = add(bp, C["TextBlock"], name + "Text", name)
    text(t, zeichen, font("F_AshOswald", "Regular", 13), HELL)
    return b, t


def kasten_brush():   # über heller Szene mind. 85 % deckend (Fenster-Vorgabe Teil 3), Rand wie Knopf
    return brush(draw="ROUNDED_BOX", tint=lin("#0E0C0B", 0.92), outline=(1, KNOPF_RAND))


def knopf_stil(haupt):
    st = unreal.ButtonStyle()
    if haupt:   # Verlauf #ECC777 -> #A8782B; Maus: Rand 2 px #F0CF7A
        n = brush(res=f"{STYLE}/M_AshKnopfGold", draw="ROUNDED_BOX", tint=lin("#FFFFFF"), outline=(0, lin("#000000", 0)))
        h = brush(res=f"{STYLE}/M_AshKnopfGold", draw="ROUNDED_BOX", tint=lin("#FFFFFF"), outline=(2, HELL))
    else:       # Grund #0A0908 (30 %), Rand 1 px #C9963E (55 %); Maus: Rand 2 px #F0CF7A
        n = brush(draw="ROUNDED_BOX", tint=KNOPF_GRUND, outline=(1, KNOPF_RAND))
        h = brush(draw="ROUNDED_BOX", tint=KNOPF_GRUND, outline=(2, HELL))
    for k, b in (("normal", n), ("hovered", h), ("pressed", h), ("disabled", n)):
        st.set_editor_property(k, b)
    st.set_editor_property("normal_padding", unreal.Margin(0, 0, 0, 0))
    st.set_editor_property("pressed_padding", unreal.Margin(0, 1, 0, -1))   # gedrückt 1 px nach unten
    return knopf_klang(st) if "knopf_klang" in globals() else st   # Klick/Überfahren-Klang bleibt bei jedem Neu-Stil (Abschnitt klaenge)


if ABSCHNITT == "assets":
    if not eal.does_asset_exist(f"{MENUS}/T_AshMenu_Siegelbild"):
        t = unreal.AssetImportTask()
        for k, v in dict(filename="G:/Game/docs/concept-art/ash-startmenue-siegel-A-v1.png", destination_path=MENUS,
                         destination_name="T_AshMenu_Siegelbild", automated=True, replace_existing=False, save=False).items():
            t.set_editor_property(k, v)
        tools.import_asset_tasks([t])
        print(TAG, "importiert", [o.get_path_name() for o in t.get_objects()])
    tex = unreal.load_asset(f"{MENUS}/T_AshMenu_Siegelbild")
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    meine.append(f"{MENUS}/T_AshMenu_Siegelbild")
    material("M_AshTextGold", b_textgold)
    material("M_AshMenuBandGrund", b_bandgrund)
    material("M_AshMenuVignette", b_vignette)
    material("M_AshKnopfGold", b_knopfgold)
    speichern()


if ABSCHNITT == "item":
    bp = P_ITEM
    neues_wbp(bp)
    z = add(bp, C["HorizontalBox"], "Zeile")
    vis(z, "VISIBLE")   # Maus-Treffer für IsHovered, Kinder treffen nicht
    rf = add(bp, C["SizeBox"], "RauteFeld", "Zeile")
    rf.set_width_override(22)
    slot(rf, v="TOP")
    vis(rf, "HIT_TEST_INVISIBLE")
    r = add(bp, C["Image"], "Raute", "RauteFeld")
    image(r, brush(size=(8, 8)), HELL)       # 8 x 8, 45°, #F0CF7A, 22 px links vom Text, 7 px unter der Oberkante
    slot(r, pad=(0, 7, 0, 0), h="LEFT", v="TOP")
    drehen(r, 45.0)
    r.set_editor_property("render_opacity", 0.0)
    sp = add(bp, C["VerticalBox"], "Spalte", "Zeile")
    vis(sp, "HIT_TEST_INVISIBLE")
    kl = add(bp, C["Overlay"], "KopfUndLinie", "Spalte")
    kopf = add(bp, C["HorizontalBox"], "Kopf", "KopfUndLinie")
    t = add(bp, C["TextBlock"], "Text", "Kopf")
    text(t, "Eintrag", font("F_AshCinzel", "SemiBold", 24, 140), lin("#C9BFA9"), upper=True, shadow=lin("#F0CF7A", 0.0))
    slot(t, v="CENTER")
    tb, _ = taste_box(bp, "Taste", "Kopf", "")
    slot(tb, pad=(12, 0, 0, 0), v="CENTER")
    vis(tb, "COLLAPSED")
    ul = add(bp, C["Image"], "Unterlinie", "KopfUndLinie")
    image(ul, brush(size=(134, 1)), lin("#C9963E", 0.65))   # 134 x 1, 6 px unter dem Text, links bündig
    slot(ul, pad=(0, 0, 0, -7), h="LEFT", v="BOTTOM")
    ul.set_editor_property("render_opacity", 0.0)
    zt = add(bp, C["TextBlock"], "ZusatzText", "Spalte")
    text(zt, "", font("F_AshSourceSans", "Regular", 12), lin("#B5AB97"))
    slot(zt, pad=(0, 9, 0, 0))   # unter der Unterlinie (6 px unter dem Text)
    vis(zt, "COLLAPSED")
    for n, typ in (("Label", "text"), ("Zusatz", "text"), ("TasteZeichen", "text")):
        variable(bp, n, typ, editierbar=True)
    for n, typ in (("Gewaehlt", "bool"), ("Gedimmt", "bool"), ("Alpha", "float")):
        variable(bp, n, typ)
    for n in ("Text", "Taste", "TasteText", "Raute", "Unterlinie", "ZusatzText", "Kopf"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    kompilieren(bp)
    speichern()


if ABSCHNITT == "band":
    bp = P_BAND
    neues_wbp(bp)
    bb = add(bp, C["SizeBox"], "BandBreite")
    bb.set_width_override(518)                # 27 % von 1920
    o = add(bp, C["Overlay"], "Band", "BandBreite")
    slot(o, h="FILL", v="FILL")
    g = add(bp, C["Image"], "Grund", "Band")
    image(g, brush(res=f"{STYLE}/M_AshMenuBandGrund"))
    slot(g, h="FILL", v="FILL")
    for n, x, a in (("Linie1", 445, 0.60), ("Linie2", 450, 0.25)):   # bei 86 % (445 px), 4 px Abstand, 7 % bis 93 % der Höhe
        l = add(bp, C["Image"], n, "Band")
        image(l, brush(size=(1, 1)), lin("#C9963E", a))
        slot(l, pad=(x, 76, 0, 76), h="LEFT", v="FILL")
    ih = add(bp, C["VerticalBox"], "Inhalt", "Band")
    slot(ih, pad=(50, 61, 50, 61), h="FILL", v="FILL")
    sg = add(bp, C["Image"], "Siegel", "Inhalt")
    image(sg, brush(res=f"{MENUS}/T_AshMenuLogo", size=(88, 88)))
    slot(sg, h="LEFT")
    sz = add(bp, C["TextBlock"], "Schriftzug", "Inhalt")
    text(sz, TX["me_title"], font("F_AshCinzel", "Medium", 63, 200, mat=f"{STYLE}/M_AshTextGold"), lin("#FFFFFF"), shadow=SCHATTEN)
    slot(sz, pad=(0, 8, 0, 0), h="LEFT")
    ut = add(bp, C["TextBlock"], "Untertitel", "Inhalt")
    text(ut, TX["me_subtitle"], font("F_AshCinzel", "Regular", 14, 200), lin("#B5AB97"), upper=True)
    slot(ut, pad=(0, 7, 0, 0), h="LEFT")
    ls = add(bp, C["NamedSlot"], "Liste", "Inhalt")
    slot(ls, pad=(5, 50, 0, 0), h="FILL")     # Text 27 px eingerückt = 5 px + 22 px Rautenfeld im Eintrag
    kompilieren(bp)
    speichern()


if ABSCHNITT == "szene":
    bp = P_SZENE
    neues_wbp(bp)
    o = add(bp, C["Overlay"], "Szene")
    vis(o, "HIT_TEST_INVISIBLE")
    b = add(bp, C["Image"], "Bild", "Szene")
    image(b, brush(res=f"{MENUS}/T_AshMenu_Siegelbild"), lin("#999999"))   # Helligkeit 60 % (sRGB 153/255)
    slot(b, h="FILL", v="FILL")
    v = add(bp, C["Image"], "Vignette", "Szene")
    image(v, brush(res=f"{STYLE}/M_AshMenuVignette"))
    slot(v, h="FILL", v="FILL")
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.Bild"), bIsVariable=True)
    kompilieren(bp)
    speichern()


if ABSCHNITT == "main":
    bp = P_MAIN
    neues_wbp(bp)
    o = add(bp, C["Overlay"], "Wurzel")
    band = add(bp, f"{bp_pfad(P_BAND)}_C", "Band", "Wurzel")
    slot(band, h="LEFT", v="FILL")
    if not w_(bp, "Liste"):
        reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.Band"),
            slotName="Liste", widgetClass=ref(C["VerticalBox"]), widgetName="Liste")
    for i, k in enumerate(EINTRAEGE):
        e = add(bp, f"{bp_pfad(P_ITEM)}_C", f"E{i}", "Liste")
        e.set_editor_property("Label", unreal.Text(TX[k]))
        slot(e, pad=(0, 0, 0, 19 if i < len(EINTRAEGE) - 1 else 0), h="LEFT")   # Abstand zwischen Einträgen 19 px
    ver = add(bp, C["TextBlock"], "Version", "Wurzel")
    text(ver, TX["me_version"], font("F_AshSourceSans", "Regular", 12), lin("#B5AB97"))
    slot(ver, pad=(50, 0, 0, 28), h="LEFT", v="BOTTOM")
    un = add(bp, C["HorizontalBox"], "Unten", "Wurzel")
    slot(un, pad=(0, 0, 50, 28), h="RIGHT", v="BOTTOM")
    sn = add(bp, C["TextBlock"], "Spielername", "Unten")
    text(sn, "", font("F_AshSourceSans", "Regular", 12), lin("#ECE4D2"))
    slot(sn, v="CENTER")
    te, _ = taste_box(bp, "TasteE", "Unten", "E")
    slot(te, pad=(24, 0, 0, 0), v="CENTER")
    wa = add(bp, C["TextBlock"], "Waehlen", "Unten")
    text(wa, TX["me_choose"], font("F_AshSourceSans", "Regular", 12), lin("#B5AB97"))
    slot(wa, pad=(6, 0, 0, 0), v="CENTER")
    # Rückfrage Beenden: Abdunklung + Kasten mittig
    rf = add(bp, C["Border"], "Rueckfrage", "Wurzel")
    rf.set_editor_property("background", brush(tint=lin("#000000", 0.55)))
    rf.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    rf.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    slot(rf, h="FILL", v="FILL")
    vis(rf, "COLLAPSED")
    rk = add(bp, C["Border"], "RueckKasten", "Rueckfrage")
    rk.set_editor_property("background", kasten_brush())
    rk.set_editor_property("padding", unreal.Margin(21, 21, 21, 21))   # Innenabstand 21 px
    rs = add(bp, C["VerticalBox"], "RueckSpalte", "RueckKasten")
    rt = add(bp, C["TextBlock"], "RueckText", "RueckSpalte")
    text(rt, TX["me_quit_ask"], font("F_AshSourceSans", "Regular", 15), lin("#ECE4D2"))
    rkn = add(bp, C["HorizontalBox"], "RueckKnoepfe", "RueckSpalte")
    slot(rkn, pad=(0, 17, 0, 0), h="RIGHT")
    kn = add(bp, C["Button"], "KnopfNein", "RueckKnoepfe")
    kn.set_editor_property("widget_style", knopf_stil(False))
    knt = add(bp, C["TextBlock"], "KnopfNeinText", "KnopfNein")
    text(knt, TX["me_cancel"], font("F_AshOswald", "Regular", 13, 60), HELL, upper=True)   # Knopf: Oswald 500 13, LS 60
    slot(knt, pad=(11, 7, 11, 7), h="CENTER", v="CENTER")
    kj = add(bp, C["Button"], "KnopfJa", "RueckKnoepfe")
    kj.set_editor_property("widget_style", knopf_stil(True))
    slot(kj, pad=(8, 0, 0, 0))
    kjs = add(bp, C["VerticalBox"], "KnopfJaSpalte", "KnopfJa")
    slot(kjs, pad=(0, 0, 0, 0), h="FILL", v="FILL")
    ok = add(bp, C["Image"], "KnopfJaOberkante", "KnopfJaSpalte")
    image(ok, brush(size=(1, 1)), lin("#FFF0C8", 0.6))    # Oberkante 1 px #FFF0C8 (60 %)
    slot(ok, h="FILL")
    kjt = add(bp, C["TextBlock"], "KnopfJaText", "KnopfJaSpalte")
    text(kjt, TX["me_yes"], font("F_AshCinzel", "SemiBold", 13, 60), lin("#1A130A"), upper=True)   # Hauptknopf: Cinzel 600 13
    slot(kjt, pad=(11, 6, 11, 7), h="CENTER")
    for n in ("Liste", "Rueckfrage", "Spielername", "KnopfJa", "KnopfNein") + tuple(f"E{i}" for i in range(6)):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    cdo = unreal.get_default_object(unreal.load_asset(bp).generated_class())
    kompilieren(bp)
    speichern()


# ===================== Logik (Blueprint-DSL) =====================
def lc(hexc, a=1.0):   # LinearColor als Text für DSL-Pins
    c = lin(hexc, a)
    return f"(R={c.r:.6f},G={c.g:.6f},B={c.b:.6f},A={c.a:.6f})"


def sc(hexc, a=1.0):   # SlateColor als Text
    return f"(SpecifiedColor={lc(hexc, a)},ColorUseRule=UseColor_Specified)"


def graph_neu(b, name, params=()):
    """Funktionsgraph anlegen (bleibt, wenn da) und leeren; params = [(Name, Typ, Eingang)]."""
    if name not in [g.get_name() for g in BT.list_graphs(b)]:
        BT.add_function_graph(b, name)
        for pn, pt, inp in params:
            BT.add_function_param(BT.get_graph(b, name), pn, pt, inp)
    g = BT.get_graph(b, name)
    leeren(g)
    return g


def leeren(g):
    for n in BT.find_nodes(g, ""):
        if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
            BT.delete_node(n)


def knopf_delegaten(g, paare):
    """Bind-Event-Knoten: Delegate-Pin mit OutputDelegate des passenden eigenen Ereignisses verbinden."""
    import re
    k = lambda pid: re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(pid))   # PinID-Text ohne Speicheradresse
    alle = BT.get_node_infos(BT.find_nodes(g, ""))
    by_pin = {}
    for ni in alle:
        for p in list(ni.input_pins) + list(ni.output_pins):
            by_pin[k(p.pin_id)] = ni
    events = {}
    for ni in alle:
        for p in ni.output_pins:
            if str(p.name) == "OutputDelegate":
                events[str(ni.type_id).split("|")[-1]] = p.pin_id
    print(TAG, "Ereignisse mit Delegat:", list(events))
    n = 0
    for ni in alle:
        if "BindEventtoOnClicked" not in str(ni.type_id):
            continue
        selfp = next(p for p in ni.input_pins if str(p.name) == "self")
        quelle = [str(by_pin[k(c)].type_id) for c in selfp.connected_pins if k(c) in by_pin]
        getter = next((q.split("|")[-1] for q in quelle), "")
        ev = paare.get(getter)
        if ev:
            dp = next(p for p in ni.input_pins if str(p.name) == "Delegate")
            BT.connect_pins(events[ev], dp.pin_id)
            n += 1
            print(TAG, "verbunden", getter, "->", ev)
    if n != len(paare):
        raise RuntimeError(f"nur {n} von {len(paare)} Knopf-Delegaten verbunden")


def schreiben(g, code):
    with tool_raising_exceptions():
        BT.write_graph_dsl(g, code)
    print(TAG, "geschrieben", g.get_name())


ITEM_ZUSTAND = f"""(fn Zustand (Wahl Dimm)
  (Variables|Default|SetGewaehlt Wahl)
  (Variables|Default|SetGedimmt Dimm)
  (bind t (Variables|WBP_AshMenuItem|GetText))
  (Widget|SetRenderOpacity (Variables|WBP_AshMenuItem|GetRaute) (select Wahl 1.0 0.0))
  (Widget|SetRenderOpacity (Variables|WBP_AshMenuItem|GetUnterlinie) (select Wahl 1.0 0.0))
  (if Wahl
    (Class|Text|SetColorandOpacity :self t :ColorAndOpacity "{sc('#F0CF7A')}")
    (Appearance|SetShadowColorandOpacity :self t :InShadowColorAndOpacity "{lc('#F0CF7A', 0.35)}")
    (else
      (Appearance|SetShadowColorandOpacity :self t :InShadowColorAndOpacity "{lc('#F0CF7A', 0.0)}")
      (if Dimm
        (Class|Text|SetColorandOpacity :self t :ColorAndOpacity "{sc('#C9BFA9', 0.4)}")
        (else
          (Class|Text|SetColorandOpacity :self t :ColorAndOpacity "{sc('#C9BFA9')}"))))))"""

ITEM_EG = """(event UserInterface|EventPreConstruct (IsDesignTime)
  (Widget|SetText(Text) (Variables|WBP_AshMenuItem|GetText) (Variables|Default|GetLabel))
  (CallFunction|ZusatzSetzen :Neu (Variables|Default|GetZusatz))
  (CallFunction|Zustand :Wahl (Variables|Default|GetGewaehlt) :Dimm (Variables|Default|GetGedimmt)))"""

ITEM_ZUSATZ = """(fn ZusatzSetzen (Neu)
  (Variables|Default|SetZusatz Neu)
  (bind z (Variables|WBP_AshMenuItem|GetZusatzText))
  (Widget|SetText(Text) z Neu)
  (if (Utilities|Text|TextIsEmpty Neu)
    (Widget|SetVisibility z "Collapsed")
    (else
      (Widget|SetVisibility z "HitTestInvisible"))))"""

if ABSCHNITT == "logik_item":
    b = unreal.load_asset(P_ITEM)
    schreiben(graph_neu(b, "Zustand", [("Wahl", "bool", True), ("Dimm", "bool", True)]), ITEM_ZUSTAND)
    schreiben(graph_neu(b, "ZusatzSetzen", [("Neu", "text", True)]), ITEM_ZUSATZ)
    BT.compile_blueprint(b, True)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, ITEM_EG)
    meine.append(P_ITEM)
    kompilieren(P_ITEM)
    for gn in ("Zustand", "ZusatzSetzen", "EventGraph"):
        print(TAG, gn, BT.read_graph_dsl(BT.get_graph(b, gn)).replace(chr(10), " ¶ ")[:2500])
    speichern()


LOB = '"/Game/Ash/UI/Lobby/W_LobbyMenu.W_LobbyMenu_C"'
H, U = "(return (Widget|EventReply|Handled))", "(return (Widget|EventReply|Unhandled))"
MAIN_ZEIGEN = """(fn Zeigen ()
  (bind liste (Variables|WBP_AshMainMenu|GetListe))
  (bind hat (Variables|Default|GetHatStand))
  (bind aw (Variables|Default|GetAuswahl))
  (for i (range 6)
    (bind it (Utilities|Casting|CastToWBP_AshMenuItem :Object (Widget|Panel|GetChildAt liste i))
      (:then
        (Class|WBPAshMenuItem|Zustand :self it :Wahl (== i aw) :Dimm (and (== i 0) (not hat))))
      (:CastFailed))))"""
MAIN_SCHRITT = """(fn Schritt (Richtung)
  (bind roh (+ (Variables|Default|GetAuswahl) Richtung))
  (bind n (select (< roh 0) 5 (select (> roh 5) 0 roh)))
  (if (and (== n 0) (not (Variables|Default|GetHatStand)))
    (Variables|Default|SetAuswahl (select (> Richtung 0) 1 5))
    (CallFunction|Zeigen)
    (else
      (Variables|Default|SetAuswahl n)
      (CallFunction|Zeigen))))"""
# Ziele: Laden und Neues Spiel öffnen vorerst beide W_SaveSelector über Start (Ziel folgt in Schritt 4),
# Koop -> OpenServerMenu (Schritt 7), Einstellungen -> OpenOptions (Schritt 6)
MAIN_BEST = """(fn Bestaetigen ()
  (bind lob (Variables|Default|GetLobby))
  (switch int (Variables|Default|GetAuswahl)
    (:0
      (if (Variables|Default|GetHatStand)
        (Class|BPIGameInstance|BPIGameInstanceSetServerSaveName(Message) (Game|GetGameInstance) (Variables|Default|GetStandName))
        (Class|WLobbyMenu|StartGame :self lob :Level (Variables|Default|GetStandLevel))))
    (:1 (Class|WLobbyMenu|Start :self lob))
    (:2 (Class|WLobbyMenu|Start :self lob))
    (:3 (Class|WLobbyMenu|OpenServerMenu :self lob))
    (:4 (Class|WLobbyMenu|OpenOptions :self lob))
    (:5 (Widget|SetVisibility (Variables|WBP_AshMainMenu|GetRueckfrage) "Visible"))))"""
MAIN_ANNEHMEN = """(fn Annehmen ()
  (if (Widget|IsVisible (Variables|WBP_AshMainMenu|GetRueckfrage))
    (Class|WLobbyMenu|ExitGame :self (Variables|Default|GetLobby))
    (else
      (CallFunction|Bestaetigen))))"""
MAIN_ZURUECK = """(fn Zurueck ()
  (bind rf (Variables|WBP_AshMainMenu|GetRueckfrage))
  (if (Widget|IsVisible rf)
    (Widget|SetVisibility rf "Collapsed")
    (else
      (Widget|SetVisibility rf "Visible"))))"""
MAIN_KEY = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (if (Widget|Panel|HasAnyChildren (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)))
    {U}
    (else
      (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))) "E")
        (CallFunction|Annehmen)
        {H}
        (else
          (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
            (:Accept (CallFunction|Annehmen) {H})
            (:Back (CallFunction|Zurueck) {H})
            (:Invalid
              (if (Widget|IsVisible (Variables|WBP_AshMainMenu|GetRueckfrage))
                {U}
                (else
                  (switch Utilities|FlowControl|Switch|SwitchonEUINavigation (Input|KeyEvent|GetKeyEventNavigationDirection InKeyEvent)
                    (:Up (CallFunction|Schritt :Richtung -1) {H})
                    (:Down (CallFunction|Schritt :Richtung 1) {H})
                    (:Invalid {U})))))))))))"""
MAIN_MAUS = f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if (Widget|IsVisible (Variables|WBP_AshMainMenu|GetRueckfrage))
    {U}
    (else
      (if (Widget|IsHovered (Widget|Panel|GetChildAt (Variables|WBP_AshMainMenu|GetListe) (Variables|Default|GetAuswahl)))
        (CallFunction|Bestaetigen)
        {H}
        (else
          {U})))))"""
MAIN_NAME = """(fn NameSetzen ()
  (bind ps (Game|GetPlayerState 0))
  (Utilities|IsValid ps
    (:"Is Valid"
      (Widget|SetText(Text) (Variables|WBP_AshMainMenu|GetSpielername) (Utilities|Text|ToText(String) (PlayerState|GetPlayerName ps)))
      (Variables|Default|SetNameGesetzt true))
    (:"Is Not Valid")))"""
MAIN_EG = f"""(event Custom|BeendenJa
  (Class|WLobbyMenu|ExitGame :self (Variables|Default|GetLobby)))

(event Custom|BeendenNein
  (Widget|SetVisibility (Variables|WBP_AshMainMenu|GetRueckfrage) "Collapsed"))

(event UserInterface|EventConstruct
  (Variables|Default|SetLobby (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass {LOB}) 0))
  (Button|Event|BindEventtoOnClicked :self (Variables|WBP_AshMainMenu|GetKnopfJa))
  (Button|Event|BindEventtoOnClicked :self (Variables|WBP_AshMainMenu|GetKnopfNein))
  (Variables|Default|SetHatStand false)
  (Variables|Default|SetBestZeit -1.0)
  (bind saves (Class|BPIGameInstance|BPIGameInstanceGetSaves(Message) (Game|GetGameInstance)))
  (for k (Utilities|Map|Keys saves)
    (bind (d gefunden) (Utilities|Map|Find saves k))
    (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData d))
    (bind t (Math|DateTime|ToUnixTimestampDouble lp))
    (if (and (SaveGame|DoesSaveGameExist k 0) (> t (Variables|Default|GetBestZeit)))
      (Variables|Default|SetBestZeit t)
      (Variables|Default|SetStandName k)
      (Variables|Default|SetStandLevel lv)
      (Variables|Default|SetHatStand true)))
  (if (Variables|Default|GetHatStand)
    (Variables|Default|SetAuswahl 0)
    (else
      (Variables|Default|SetAuswahl 1)
      (Class|WBPAshMenuItem|ZusatzSetzen :self (Variables|WBP_AshMainMenu|GetE0) :Neu "{TX['me_nosave']}")))
  (CallFunction|Zeigen)
  (Widget|SetKeyboardFocus self))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (if (not (Variables|Default|GetNameGesetzt))
    (CallFunction|NameSetzen))
  (if (not (Widget|Panel|HasAnyChildren (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby))))
    (if (not (Widget|HasAnyUserFocusedDescendants self))
      (Widget|SetKeyboardFocus self))
    (if (not (Widget|IsVisible (Variables|WBP_AshMainMenu|GetRueckfrage)))
      (bind liste (Variables|WBP_AshMainMenu|GetListe))
      (for i (range 6)
        (if (and (Widget|IsHovered (Widget|Panel|GetChildAt liste i)) (!= i (Variables|Default|GetAuswahl)))
          (if (or (!= i 0) (Variables|Default|GetHatStand))
            (Variables|Default|SetAuswahl i)
            (CallFunction|Zeigen)))))))"""

SZENE_EG = """(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (bind t (Utilities|Time|GetRealTimeSeconds))
  (Widget|Transform|SetRenderTranslation (Variables|WBP_AshMenuSzene|GetBild) (Math|Vector2D|MakeVector2D (* 18.0 (Math|Trig|Sin(Radians) (* t 0.05))) (* 8.0 (Math|Trig|Sin(Radians) (* t 0.037))))))"""

if ABSCHNITT == "logik_szene":   # langsame Drift (§15); Bild 4 % größer, damit die Ränder nicht frei werden
    b = unreal.load_asset(P_SZENE)
    bild = w_(P_SZENE, "Bild")
    t = unreal.WidgetTransform()
    t.set_editor_property("scale", unreal.Vector2D(1.04, 1.04))
    bild.set_editor_property("render_transform", t)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, SZENE_EG)
    meine.append(P_SZENE)
    kompilieren(P_SZENE)
    print(TAG, "Szene", BT.read_graph_dsl(eg).replace(chr(10), " ¶ ")[:800])
    speichern()

if ABSCHNITT == "logik_main":
    b = unreal.load_asset(P_MAIN)
    leeren(BT.get_graph(b, "EventGraph"))   # Reste eines abgebrochenen Laufs blockieren sonst das Kompilieren
    for n, typ in (("Auswahl", "int"), ("HatStand", "bool"), ("StandName", "string"), ("StandLevel", "string"),
                   ("BestZeit", "float"), ("NameGesetzt", "bool")):
        variable(P_MAIN, n, typ)
    if "Lobby" not in BT.list_variables(b):
        BT.add_object_variable(b, "Lobby", unreal.load_asset(LOBBY).generated_class())
    for gn, params in (("Zeigen", []), ("Schritt", [("Richtung", "int", True)]), ("Bestaetigen", []),
                       ("Annehmen", []), ("Zurueck", []), ("NameSetzen", [])):
        graph_neu(b, gn, params)
    BT.compile_blueprint(b, True)
    for gn, code in (("Zeigen", MAIN_ZEIGEN), ("Schritt", MAIN_SCHRITT), ("Bestaetigen", MAIN_BEST),
                     ("Annehmen", MAIN_ANNEHMEN), ("Zurueck", MAIN_ZURUECK), ("NameSetzen", MAIN_NAME)):
        schreiben(BT.get_graph(b, gn), code)
    BT.compile_blueprint(b, True)
    for gn, code in (("OnKeyDown", MAIN_KEY), ("OnMouseButtonDown", MAIN_MAUS)):
        schreiben(graph_neu(b, gn), code)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    try:   # die DSL verbindet keine Delegat-Pins: Kompilierfehler „Event Dispatcher pin is not connected“ ist hier erwartet
        schreiben(eg, MAIN_EG)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopfJa": "BeendenJa", "GetKnopfNein": "BeendenNein"})
    meine.append(P_MAIN)
    kompilieren(P_MAIN)
    unreal.get_default_object(b.generated_class()).set_editor_property("is_focusable", True)
    kompilieren(P_MAIN)
    for gn in ("Zeigen", "Bestaetigen", "OnKeyDown", "EventGraph"):
        print(TAG, gn, BT.read_graph_dsl(BT.get_graph(b, gn)).replace(chr(10), " ¶ ")[:3000])
    speichern()

if ABSCHNITT == "lobby":   # Weg A Hülle: W_LobbyMenu bleibt, UMPS-Optik aus, Ash-Szene + Ash-Menü hinein
    bp = LOBBY
    sz = add(bp, f"{bp_pfad(P_SZENE)}_C", "AshSzene", "Widget", 1)       # über Image_1, unter MainMenu (bleibt beim Fenster-Öffnen)
    slot(sz, h="FILL", v="FILL")
    am = add(bp, f"{bp_pfad(P_MAIN)}_C", "AshMain", "MainMenu", 0)       # im MainMenu: blendet mit A_Blend aus, wenn ein Fenster offen ist
    slot(am, h="FILL", v="FILL")
    for n in ("HorizontalBox_0", "Image_126", "VerticalBox_1", "W_Chat"):
        vis(w_(bp, n), "COLLAPSED")
        print(TAG, "ausgeblendet", n)
    meine.append(bp)
    kompilieren(bp)
    for e in baum(bp):
        if e[2] in ("Widget", "MainMenu"):
            print(TAG, "Baum", e)
    speichern()


# ===================== Nacharbeit Schritt 3 (Überwacher 08.11.) =====================
P_FRAME = f"{MENUS}/WBP_AshWindowFrame"
GOLD_LC = lc("#F0CF7A")


def b_fenstergrund(m):   # §3b Fenster: senkrecht #0E0C0B (80 %) oben -> #080808 (66 %) unten
    v = mask(m, -1000, 0, node(m, unreal.MaterialExpressionTextureCoordinate, -1200, 0), "g")
    return (lerp(m, -400, -100, const3(m, -600, -150, lin("#0E0C0B")), const3(m, -600, -50, lin("#080808")), v),
            lerp(m, -400, 100, const(m, -600, 100, 0.80), const(m, -600, 150, 0.66), v))


def b_zierlinie(m):   # §3b Titel-Zierlinie: waagerecht #C9963E, 0 % (0) -> 18 % (75 %) -> 82 % (75 %) -> 100 % (0)
    u = mask(m, -1200, 0, node(m, unreal.MaterialExpressionTextureCoordinate, -1400, 0), "r")
    links = rampe(m, -1000, 100, u, 0.0, 0.18)
    eins_minus = node(m, unreal.MaterialExpressionOneMinus, -1100, 300)
    link(u, "", eins_minus, "")
    rechts = rampe(m, -1000, 300, eins_minus, 0.0, 0.18)
    a = op(m, unreal.MaterialExpressionMultiply, -250, 200, op(m, unreal.MaterialExpressionMin, -400, 200, links, rechts), const(m, -400, 350, 0.75))
    return const3(m, -200, -200, lin("#C9963E")), a


if ABSCHNITT == "rahmen_assets":
    if not eal.does_asset_exist(f"{STYLE}/T_AshFensterEcke"):
        t = unreal.AssetImportTask()
        for k, v in dict(filename="G:/Game/Tools/u4b_assets/T_AshFensterEcke.png", destination_path=STYLE,
                         destination_name="T_AshFensterEcke", automated=True, replace_existing=False, save=False).items():
            t.set_editor_property(k, v)
        tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{STYLE}/T_AshFensterEcke")
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    meine.append(f"{STYLE}/T_AshFensterEcke")
    material("M_AshFensterGrund", b_fenstergrund)
    material("M_AshZierlinie", b_zierlinie)
    speichern()

FRAME_KURVE = """(fn Kurve (T)
  (if (<= T 0.0)
    (return 0.0)
    (elif (< T 0.15)
      (return (* (/ T 0.15) 0.65))
      (elif (< T 0.3)
        (return (+ 0.65 (* (/ (- T 0.15) 0.15) 0.27)))
        (elif (< T 0.45)
          (return (+ 0.92 (* (/ (- T 0.3) 0.15) 0.07)))
          (elif (< T 0.6)
            (return (+ 0.99 (* (/ (- T 0.45) 0.15) 0.01)))
            (else
              (return 1.0))))))))"""
FRAME_KINDER = """(fn Kinder (Z)
  (bind c (Utilities|Casting|CastToPanelWidget :Object (Widget|Panel|GetChildAt (Variables|WBP_AshWindowFrame|GetInhalt) 0))
    (:then
      (for i (range (Widget|Panel|GetChildrenCount c))
        (bind k (CallFunction|Kurve :T (- Z (* 0.07 (+ i 1)))))
        (Widget|SetRenderOpacity (Widget|Panel|GetChildAt c i) k)))
    (:CastFailed)))"""
FRAME_OEFFNEN = """(fn Oeffnen ()
  (Variables|Default|SetZeit 0.0)
  (Widget|SetRenderOpacity self 0.0))"""
FRAME_EG = """(event UserInterface|EventPreConstruct (IsDesignTime)
  (Widget|SetText(Text) (Variables|WBP_AshWindowFrame|GetTitelText) (Variables|Default|GetTitel))
  (Variables|Default|SetZeit -1.0))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (if (>= (Variables|Default|GetZeit) 0.0)
    (Variables|Default|SetZeit (+ (Variables|Default|GetZeit) InDeltaTime))
    (bind z (Variables|Default|GetZeit))
    (bind k (CallFunction|Kurve :T z))
    (Widget|SetRenderOpacity self k)
    (Widget|Transform|SetRenderScale (Variables|WBP_AshWindowFrame|GetRahmen) (Math|Vector2D|MakeVector2D (+ 0.04 (* 0.96 k)) 1.0))
    (CallFunction|Kinder :Z z)
    (if (> z 1.2)
      (Variables|Default|SetZeit -1.0))))"""

if ABSCHNITT == "rahmen":   # WBP_AshWindowFrame nach §3b (Fenster, Ecken, Titel, Zierlinie, Öffnen 0,6 s)
    bp = P_FRAME
    neues_wbp(bp)
    keinhit = lambda w: vis(w, "HIT_TEST_INVISIBLE")
    r = add(bp, C["Overlay"], "Rahmen")
    g = add(bp, C["Image"], "Grund", "Rahmen")
    image(g, brush(res=f"{STYLE}/M_AshFensterGrund"))
    slot(g, h="FILL", v="FILL")
    keinhit(g)
    for n, pad, wdt, col in (("Linie1", 0, 1, lin("#C9963E", 0.55)), ("Streifen", 1, 4, lin("#0C0B0A", 0.78)),
                             ("Linie2", 5, 1, lin("#C9963E", 0.22))):
        l = add(bp, C["Image"], n, "Rahmen")
        image(l, brush(draw="ROUNDED_BOX", tint=lin("#000000", 0.0), outline=(wdt, col)))
        slot(l, pad=(pad, pad, pad, pad), h="FILL", v="FILL")
        keinhit(l)
    sp = add(bp, C["VerticalBox"], "Spalte", "Rahmen")
    slot(sp, pad=(21, 21, 21, 21), h="FILL", v="FILL")
    tt = add(bp, C["TextBlock"], "TitelText", "Spalte")
    text(tt, "Titel", font("F_AshCinzel", "Medium", 15, 180), lin("#E6C784"), upper=True, shadow=SCHATTEN)
    slot(tt, h="LEFT")
    z = add(bp, C["Overlay"], "Zier", "Spalte")
    slot(z, pad=(0, 6, 0, 0), h="FILL")    # 11 px unter der Schriftlinie (Textblock reicht ~5 px unter die Linie)
    zl = add(bp, C["Image"], "ZierLinie", "Zier")
    image(zl, brush(res=f"{STYLE}/M_AshZierlinie", size=(1, 1)))
    slot(zl, h="FILL", v="CENTER")
    zr = add(bp, C["Image"], "ZierRaute", "Zier")
    image(zr, brush(draw="ROUNDED_BOX", size=(8, 8), tint=lin("#16130F"), outline=(1, HELL)))
    slot(zr, h="CENTER", v="CENTER")
    drehen(zr, 45.0)
    for w in (zl, zr):
        keinhit(w)
    ns = add(bp, C["NamedSlot"], "Inhalt", "Spalte")
    slot(ns, pad=(0, 17, 0, 0), h="FILL", v="FILL", fill=True)   # Inhalt füllt den Kasten (Knöpfe unten)
    for n, h, v, pad, sx, sy in (("EckeOL", "LEFT", "TOP", (-2, -2, 0, 0), 1, 1), ("EckeOR", "RIGHT", "TOP", (0, -2, -2, 0), -1, 1),
                                 ("EckeUL", "LEFT", "BOTTOM", (-2, 0, 0, -2), 1, -1), ("EckeUR", "RIGHT", "BOTTOM", (0, 0, -2, -2), -1, -1)):
        e = add(bp, C["Image"], n, "Rahmen")
        image(e, brush(res=f"{STYLE}/T_AshFensterEcke", size=(38, 38)))
        slot(e, pad=pad, h=h, v=v)
        t = unreal.WidgetTransform()
        t.set_editor_property("scale", unreal.Vector2D(sx, sy))
        e.set_editor_property("render_transform", t)
        keinhit(e)
    for n in ("Rahmen", "TitelText", "Inhalt"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    variable(bp, "Titel", "text", editierbar=True)
    variable(bp, "Zeit", "float")
    b = unreal.load_asset(bp)
    leeren(BT.get_graph(b, "EventGraph"))
    graph_neu(b, "Kurve", [("T", "float", True), ("Wert", "float", False)])
    graph_neu(b, "Kinder", [("Z", "float", True)])
    graph_neu(b, "Oeffnen")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "Kurve"), FRAME_KURVE)
    schreiben(BT.get_graph(b, "Kinder"), FRAME_KINDER)
    schreiben(BT.get_graph(b, "Oeffnen"), FRAME_OEFFNEN)
    schreiben(BT.get_graph(b, "EventGraph"), FRAME_EG)
    kompilieren(bp)
    for gn in ("Kurve", "Kinder", "EventGraph"):
        print(TAG, gn, BT.read_graph_dsl(BT.get_graph(b, gn)).replace(chr(10), " ¶ ")[:1500])
    speichern()

# --- Eintrag: Übergang 0,15 s (Alpha läuft im Tick zum Ziel, Farbe/Raute/Linie/Schein folgen Alpha) ---
ITEM_ZUSTAND = f"""(fn Zustand (Wahl Dimm)
  (Variables|Default|SetGewaehlt Wahl)
  (Variables|Default|SetGedimmt Dimm)
  (if Dimm
    (Variables|Default|SetGrund "{lc('#C9BFA9', 0.4)}")
    (else
      (Variables|Default|SetGrund "{lc('#C9BFA9')}")))
  (CallFunction|Anwenden))"""
ITEM_ANWENDEN = f"""(fn Anwenden ()
  (bind a (Variables|Default|GetAlpha))
  (bind t (Variables|WBP_AshMenuItem|GetText))
  (Widget|SetRenderOpacity (Variables|WBP_AshMenuItem|GetRaute) a)
  (Widget|SetRenderOpacity (Variables|WBP_AshMenuItem|GetUnterlinie) a)
  (Class|Text|SetColorandOpacity :self t :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor (Math|Color|Lerp(LinearColor) :A (Variables|Default|GetGrund) :B "{GOLD_LC}" :Alpha a) :ColorUseRule "UseColor_Specified"))
  (Appearance|SetShadowColorandOpacity :self t :InShadowColorAndOpacity (Utilities|Struct|MakeLinearColor :R {lin('#F0CF7A').r:.6f} :G {lin('#F0CF7A').g:.6f} :B {lin('#F0CF7A').b:.6f} :A (* 0.35 a))))"""
ITEM_EG2 = """(event UserInterface|EventPreConstruct (IsDesignTime)
  (Widget|SetText(Text) (Variables|WBP_AshMenuItem|GetText) (Variables|Default|GetLabel))
  (CallFunction|ZusatzSetzen :Neu (Variables|Default|GetZusatz))
  (CallFunction|Zustand :Wahl (Variables|Default|GetGewaehlt) :Dimm (Variables|Default|GetGedimmt))
  (Variables|Default|SetAlpha (select (Variables|Default|GetGewaehlt) 1.0 0.0))
  (CallFunction|Anwenden))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (bind ziel (select (Variables|Default|GetGewaehlt) 1.0 0.0))
  (if (!= (Variables|Default|GetAlpha) ziel)
    (Variables|Default|SetAlpha (Math|Interpolation|FInterptoConstant (Variables|Default|GetAlpha) ziel InDeltaTime 6.666667))
    (CallFunction|Anwenden)))"""

# --- Hauptmenü: Rückfrage im Fensterkasten, Avatar und Name ---
MAIN_RUECKAUF = """(fn RueckAuf ()
  (Widget|SetVisibility (Variables|WBP_AshMainMenu|GetRueckfrage) "Visible")
  (Class|WBPAshWindowFrame|Oeffnen :self (Variables|WBP_AshMainMenu|GetRueckRahmen)))"""
MAIN_NAME2 = """(fn NameSetzen ()
  (Variables|Default|SetNameGesetzt true)
  (bind id (Online|AdvancedFriends|SteamAPI|GetLocalSteamIDFromSteam))
  (if (Online|AdvancedSessions|PlayerInfo|PlayerID|IsValidUniqueNetID id)
    (bind n (Online|AdvancedFriends|SteamAPI|GetSteamPersonaName id))
    (Widget|SetText(Text) (Variables|WBP_AshMainMenu|GetSpielername) (Utilities|Text|ToText(String) n))
    (bind bild (Online|AdvancedFriends|SteamAPI|GetSteamFriendAvatar :UniqueNetId id :AvatarSize "SteamAvatar_Medium")
      (:OnSuccess
        (Appearance|SetBrushfromTexture :self (Variables|WBP_AshMainMenu|GetAvatar) :Texture bild))
      (:AsyncLoading
        (Variables|Default|SetNameGesetzt false))
      (:OnFailure))
    (else
      (Widget|SetText(Text) (Variables|WBP_AshMainMenu|GetSpielername) (Utilities|Text|ToText(String) (Utilities|Platform|GetPlatformUserName))))))"""

if ABSCHNITT == "nacharbeit":
    # Eintrag
    b = unreal.load_asset(P_ITEM)
    variable(P_ITEM, "Grund", "LinearColor")
    leeren(BT.get_graph(b, "EventGraph"))
    graph_neu(b, "Anwenden")
    BT.compile_blueprint(b, True)
    schreiben(graph_neu(b, "Zustand", [("Wahl", "bool", True), ("Dimm", "bool", True)]), ITEM_ZUSTAND)
    schreiben(BT.get_graph(b, "Anwenden"), ITEM_ANWENDEN)
    schreiben(BT.get_graph(b, "EventGraph"), ITEM_EG2)
    meine.append(P_ITEM)
    kompilieren(P_ITEM)
    # Hauptmenü: Baum
    bp = P_MAIN
    if not w_(bp, "RueckRahmen"):
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.RueckSpalte"),
            newParent=ref(f"{bp_pfad(bp)}:WidgetTree.Wurzel"), childIndex=-1)
        reg("RemoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.RueckKasten"))
        rb = add(bp, C["SizeBox"], "RueckBreite", "Rueckfrage")
        rb.set_width_override(440)
        fr = add(bp, f"{bp_pfad(P_FRAME)}_C", "RueckRahmen", "RueckBreite")
        reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.RueckRahmen"),
            slotName="Inhalt", widgetClass=ref(C["VerticalBox"]), widgetName="RueckInhalt")
        for i, n in enumerate(("RueckText", "RueckKnoepfe")):
            reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"),
                newParent=ref(f"{bp_pfad(bp)}:WidgetTree.RueckInhalt"), childIndex=i)
        reg("RemoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.RueckSpalte"))
    fr = w_(bp, "RueckRahmen")
    fr.set_editor_property("Titel", unreal.Text(TX["me_quit"]))
    slot(w_(bp, "RueckKnoepfe"), pad=(0, 17, 0, 0), h="RIGHT")
    if not w_(bp, "Avatar"):
        ab = add(bp, C["SizeBox"], "AvatarBox", "Unten", 0)
        ab.set_width_override(38)                 # 2 % von 1920
        ab.set_height_override(38)
        slot(ab, v="CENTER")
        av = add(bp, C["Border"], "Avatar", "AvatarBox")
        av.set_editor_property("background", brush(res=f"{MENUS}/T_AshMenuLogo"))   # ohne Steam: Siegel als Platzhalter
    slot(w_(bp, "Spielername"), pad=(10, 0, 0, 0), v="CENTER")
    for n in ("RueckRahmen", "Avatar"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    # Hauptmenü: Logik
    b = unreal.load_asset(bp)
    leeren(BT.get_graph(b, "EventGraph"))
    graph_neu(b, "RueckAuf")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "RueckAuf"), MAIN_RUECKAUF)
    best = MAIN_BEST.replace('(:5 (Widget|SetVisibility (Variables|WBP_AshMainMenu|GetRueckfrage) "Visible"))', "(:5 (CallFunction|RueckAuf))")
    zur = MAIN_ZURUECK.replace('(Widget|SetVisibility rf "Visible")', "(CallFunction|RueckAuf)")
    assert best != MAIN_BEST and zur != MAIN_ZURUECK
    schreiben(graph_neu(b, "Bestaetigen"), best)
    schreiben(graph_neu(b, "Zurueck"), zur)
    schreiben(graph_neu(b, "NameSetzen"), MAIN_NAME2)
    eg = BT.get_graph(b, "EventGraph")
    try:
        schreiben(eg, MAIN_EG)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopfJa": "BeendenJa", "GetKnopfNein": "BeendenNein"})
    meine.append(bp)
    kompilieren(bp)
    for gn in ("NameSetzen", "Zurueck"):
        print(TAG, gn, BT.read_graph_dsl(BT.get_graph(b, gn)).replace(chr(10), " ¶ ")[:1500])
    speichern()


# ===================== Schritt 4: Spielstände (Seite „Ash Spielstände“, Fassung „Liste und großes Bild“) =====================
P_BFL, P_ROW, P_SAVE = f"{MENUS}/BFL_AshMenue", f"{MENUS}/WBP_AshSaveRow", f"{MENUS}/WBP_AshSaveWindow"
SSD = "/Game/Ash/Core/Structs/S_SaveSelectorData"


def struct_ssd():
    for p in (SSD, "/Game/Ash/UI/S_SaveSelectorData", "/Game/Ash/Core/S_SaveSelectorData"):
        if eal.does_asset_exist(p):
            return unreal.load_asset(p)
    for a in ar.get_assets_by_path("/Game/Ash", recursive=True):
        if str(a.asset_name) == "S_SaveSelectorData":
            return unreal.load_asset(str(a.package_name))
    raise RuntimeError("S_SaveSelectorData nicht gefunden")


def hilfen(b):
    """OrtName und StandZeile als eigene Funktionen im Widget (BFL-Funktionen findet die DSL nicht)."""
    graph_neu(b, "OrtName", [("Level", "string", True), ("Ort", "string", False)])
    g2 = graph_neu(b, "StandZeile")
    if "Daten" not in str(BT.read_graph_dsl(g2)):
        BT.add_struct_function_param(g2, "Daten", struct_ssd(), True)
        BT.add_function_param(g2, "Zeile", "string", False)
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "OrtName"), BFL_ORT)
    schreiben(BT.get_graph(b, "StandZeile"), BFL_ZEILE)
    BT.compile_blueprint(b, True)


def fid(g, name):
    """eigene Funktion des Widgets: Aufruf über CallFunction"""
    return f"CallFunction|{name}"
    ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, name)]
    ids = [i for i in ids if i.split("|")[-1].lower() == name.lower() and not i.startswith("Variables")]
    if not ids:
        raise RuntimeError(f"Knoten {name} nicht gefunden")
    return ids[0]


def knopf(bp, name, parent, label, taste, haupt=False):
    """Knopf nach §3b mit Tasten-Kästchen rechts vom Text (Tasten an Knöpfen)."""
    b = add(bp, C["Button"], name, parent)
    b.set_editor_property("widget_style", knopf_stil(haupt))
    h = add(bp, C["HorizontalBox"], name + "Inhalt", name)
    slot(h, pad=(11, 7 if not haupt else 6, 11, 7), h="CENTER", v="CENTER")
    t = add(bp, C["TextBlock"], name + "Text", name + "Inhalt")
    if haupt:
        text(t, label, font("F_AshCinzel", "SemiBold", 13, 60), lin("#1A130A"), upper=True)
    else:
        text(t, label, font("F_AshOswald", "Regular", 13, 60), HELL, upper=True)
    slot(t, v="CENTER")
    if taste:
        k, _ = taste_box(bp, name + "Taste", name + "Inhalt", taste)
        slot(k, pad=(8, 0, 0, 0), v="CENTER")
    if eal.does_asset_exist(P_HOVER):
        knopf_schein(bp, name)   # gemeinsamer Baustein: Rand und Schein mit Übergang (Nacharbeit Schritt 4)
    return b


def wert_zeile(bp, parent, name, label):
    h = add(bp, C["HorizontalBox"], name + "Zeile", parent)
    slot(h, pad=(0, 6, 0, 0), h="FILL")
    l = add(bp, C["TextBlock"], name + "Label", name + "Zeile")
    text(l, label, font("F_AshSourceSans", "Regular", 13), lin("#A9A294"))
    slot(l, fill=True)
    v = add(bp, C["TextBlock"], name, name + "Zeile")
    text(v, "", font("F_AshSourceSans", "Regular", 13), lin("#ECE4D2"))
    return v


BFL_ORT = """(fn OrtName (Level)
  (if (Utilities|String|EqualExactly(String) Level "L_AshWorld")
    (return "Aschtal")
    (elif (Utilities|String|EqualExactly(String) Level "L_AshTests")
      (return "Testgelände")
      (else
        (return Level)))))"""
BFL_ZEILE = """(fn StandZeile (Daten)
  (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData Daten))
  (bind ort (CallFunction|OrtName :Level lv))
  (return (Utilities|String|Append (Utilities|String|Append ort " · ") (Utilities|String|ToString(Text) (Utilities|Text|AsDateTime(fromUTC) lp)))))"""

if ABSCHNITT == "s4_bfl":
    if not eal.does_asset_exist(P_BFL):
        tools.create_asset("BFL_AshMenue", MENUS, unreal.Blueprint, unreal.BlueprintFunctionLibraryFactory())
    b = unreal.load_asset(P_BFL)
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([b])   # sonst fehlt der Graph-Editor für die DSL
    graph_neu(b, "OrtName", [("Level", "string", True), ("Ort", "string", False)])
    g2 = graph_neu(b, "StandZeile")
    if "Daten" not in str(BT.read_graph_dsl(g2)):
        BT.add_struct_function_param(g2, "Daten", struct_ssd(), True)
        BT.add_function_param(g2, "Zeile", "string", False)
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "OrtName"), BFL_ORT)
    schreiben(BT.get_graph(b, "StandZeile"), BFL_ZEILE)
    meine.append(P_BFL)
    kompilieren(P_BFL)
    speichern()

ROW_EG = """(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (bind ziel (select (Variables|Default|GetGewaehlt) 1.0 0.0))
  (if (!= (Variables|Default|GetAlpha) ziel)
    (Variables|Default|SetAlpha (Math|Interpolation|FInterptoConstant (Variables|Default|GetAlpha) ziel InDeltaTime 6.666667))
    (Widget|SetRenderOpacity (Variables|WBP_AshSaveRow|GetGrundWahl) (Variables|Default|GetAlpha))))"""
ROW_ZUSTAND = """(fn Zustand (Wahl)
  (Variables|Default|SetGewaehlt Wahl))"""

if ABSCHNITT == "s4_row":   # eine Zeile der Liste: Welt, „Ort · gespeichert“, Herkunft; gewählt Goldrahmen
    bp = P_ROW
    neues_wbp(bp)
    ab = add(bp, C["Border"], "Abstand")
    ab.set_editor_property("background", brush(tint=lin("#000000", 0.0)))
    ab.set_editor_property("padding", unreal.Margin(0, 0, 0, 6))
    vis(ab, "SELF_HIT_TEST_INVISIBLE")
    r = add(bp, C["Overlay"], "Rahmen", "Abstand")
    vis(r, "VISIBLE")
    for n, tint, ol in (("GrundNormal", lin("#121216", 0.5), (1, lin("#FFFFFF", 0.08))),
                        ("GrundWahl", lin("#D9A84A", 0.08), (1, lin("#D9A84A")))):
        i = add(bp, C["Image"], n, "Rahmen")
        image(i, brush(draw="ROUNDED_BOX", tint=tint, outline=ol))
        slot(i, h="FILL", v="FILL")
        vis(i, "HIT_TEST_INVISIBLE")
    w_(bp, "GrundWahl").set_editor_property("render_opacity", 0.0)
    z = add(bp, C["HorizontalBox"], "Zeile", "Rahmen")
    slot(z, pad=(14, 10, 14, 10), h="FILL", v="CENTER")
    vis(z, "HIT_TEST_INVISIBLE")
    tx = add(bp, C["VerticalBox"], "Texte", "Zeile")
    slot(tx, fill=True, v="CENTER")
    we = add(bp, C["TextBlock"], "Welt", "Texte")
    text(we, "Welt", font("F_AshCinzel", "Medium", 17, 60), lin("#ECE4D2"))
    inf = add(bp, C["TextBlock"], "Info", "Texte")
    text(inf, "", font("F_AshSourceSans", "Regular", 13), lin("#C9C2B4"))
    he = add(bp, C["TextBlock"], "Herkunft", "Zeile")
    text(he, "Autospeichern", font("F_AshOswald", "Regular", 12, 60), lin("#A9A294"), upper=True)   # UMPS speichert laufend
    slot(he, v="CENTER")
    for n in ("GrundWahl", "Welt", "Info", "Herkunft"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    variable(bp, "Key", "string")
    variable(bp, "Gewaehlt", "bool")
    variable(bp, "Alpha", "float")
    b = unreal.load_asset(bp)
    if "Daten" not in BT.list_variables(b):
        BT.add_struct_variable(b, "Daten", struct_ssd())
    leeren(BT.get_graph(b, "EventGraph"))
    graph_neu(b, "Zustand", [("Wahl", "bool", True)])
    gs = graph_neu(b, "Setzen", [("NeuKey", "string", True)])
    if "NeuDaten" not in str(BT.read_graph_dsl(gs)):
        BT.add_struct_function_param(gs, "NeuDaten", struct_ssd(), True)
    BT.compile_blueprint(b, True)
    hilfen(b)
    zeile = fid(gs, "StandZeile")
    schreiben(BT.get_graph(b, "Zustand"), ROW_ZUSTAND)
    schreiben(gs, f"""(fn Setzen (NeuKey NeuDaten)
  (Variables|Default|SetKey NeuKey)
  (Variables|Default|SetDaten NeuDaten)
  (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData NeuDaten))
  (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetWelt) (Utilities|Text|ToText(Name) sn))
  (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetInfo) (Utilities|Text|ToText(String) ({zeile} :Daten NeuDaten))))""")
    schreiben(BT.get_graph(b, "EventGraph"), ROW_EG)
    kompilieren(bp)
    speichern()

SAVE_LOB = LOB
ROWC = '"/Game/Ash/UI/Menus/WBP_AshSaveRow.WBP_AshSaveRow_C"'
GETSAVES = "(Class|BPIGameInstance|BPIGameInstanceGetSaves(Message) (Game|GetGameInstance))"
V = "Variables|WBP_AshSaveWindow|Get"
S_EINORDNEN = """(fn Einordnen (Key Zeit)
  (bind zeiten (Variables|Default|GetZeiten))
  (Variables|Default|SetPos (Utilities|Array|Length zeiten))
  (for i (range (Utilities|Array|Length zeiten))
    (if (and (> Zeit (Utilities|Array|Get(acopy) zeiten i)) (> (Variables|Default|GetPos) i))
      (Variables|Default|SetPos i)))
  (Utilities|Array|Insert (Variables|Default|GetKeys) Key (Variables|Default|GetPos))
  (Utilities|Array|Insert zeiten Zeit (Variables|Default|GetPos)))"""
S_FUELLEN = f"""(fn Fuellen ()
  (bind liste ({V}Liste))
  (Widget|Panel|ClearChildren liste)
  (Utilities|Array|Clear (Variables|Default|GetKeys))
  (Utilities|Array|Clear (Variables|Default|GetZeiten))
  (bind saves {GETSAVES})
  (for k (Utilities|Map|Keys saves)
    (if (SaveGame|DoesSaveGameExist k 0)
      (bind (d gef) (Utilities|Map|Find saves k))
      (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData d))
      (CallFunction|Einordnen :Key k :Zeit (Math|DateTime|ToUnixTimestampDouble lp))))
  (for i (range (Utilities|Array|Length (Variables|Default|GetKeys)))
    (bind key (Utilities|Array|Get(acopy) (Variables|Default|GetKeys) i))
    (bind (d2 g2) (Utilities|Map|Find saves key))
    (bind row (UserInterface|CreateWidget {ROWC} (Widget|GetOwningPlayer)))
    (Class|WBPAshSaveRow|Setzen :self row :NeuKey key :NeuDaten d2)
    (Widget|Panel|AddChild liste row)))"""
S_DETAIL_T = """(fn Detail ()
  (bind n (Utilities|Array|Length (Variables|Default|GetKeys)))
  (if (== n 0)
    (Widget|SetVisibility ({V}Leer) "HitTestInvisible")
    (Widget|SetVisibility ({V}DetailDaten) "Hidden")
    (Widget|SetVisibility ({V}KnopfLaden) "Collapsed")
    (Widget|SetVisibility ({V}KnopfLoeschen) "Collapsed")
    (else
      (Widget|SetVisibility ({V}Leer) "Collapsed")
      (Widget|SetVisibility ({V}DetailDaten) "SelfHitTestInvisible")
      (Widget|SetVisibility ({V}KnopfLaden) "Visible")
      (Widget|SetVisibility ({V}KnopfLoeschen) "Visible")
      (bind key (Utilities|Array|Get(acopy) (Variables|Default|GetKeys) (Variables|Default|GetAuswahl)))
      (bind (d g) (Utilities|Map|Find {GETSAVES} key))
      (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData d))
      (Widget|SetText(Text) ({V}DWelt) (Utilities|Text|ToText(Name) sn))
      (Widget|SetText(Text) ({V}DZeile) (Utilities|Text|ToText(String) ({ZEILE} :Daten d)))
      (Widget|SetText(Text) ({V}WGespeichert) (Utilities|Text|AsDateTime(fromUTC) lp))
      (Widget|SetText(Text) ({V}WErstellt) (Utilities|Text|AsDateTime(fromUTC) ct))
      (Widget|SetText(Text) ({V}WKarte) (Utilities|Text|ToText(String) ({ORT} :Level lv)))
      (bind tex (Class|BFLAsh|GetLevelSaveImage lv))
      (Utilities|IsValid tex
        (:"Is Valid"
          (Appearance|SetBrushfromTexture :self ({V}Bild) :Texture tex))
        (:"Is Not Valid"
          (Appearance|SetBrushfromTexture :self ({V}Bild) :Texture "/Game/Ash/UI/Menus/T_AshMenu_Siegelbild.T_AshMenu_Siegelbild"))))))"""
S_ZEIGEN = f"""(fn Zeigen ()
  (bind liste ({V}Liste))
  (for i (range (Utilities|Array|Length (Variables|Default|GetKeys)))
    (bind r (Utilities|Casting|CastToWBP_AshSaveRow :Object (Widget|Panel|GetChildAt liste i))
      (:then
        (Class|WBPAshSaveRow|Zustand :self r :Wahl (== i (Variables|Default|GetAuswahl))))
      (:CastFailed)))
  (CallFunction|Detail))"""
S_SCHRITT = f"""(fn Schritt (Richtung)
  (bind n (Utilities|Array|Length (Variables|Default|GetKeys)))
  (if (> n 0)
    (Variables|Default|SetAuswahl (Math|Integer|Clamp(Integer) (+ (Variables|Default|GetAuswahl) Richtung) 0 (- n 1)))
    (CallFunction|Zeigen)
    (Widget|ScrollWidgetIntoView ({V}Liste) (Widget|Panel|GetChildAt ({V}Liste) (Variables|Default|GetAuswahl)))))"""
S_LADEN = f"""(fn Laden ()
  (if (> (Utilities|Array|Length (Variables|Default|GetKeys)) 0)
    (bind key (Utilities|Array|Get(acopy) (Variables|Default|GetKeys) (Variables|Default|GetAuswahl)))
    (bind (d g) (Utilities|Map|Find {GETSAVES} key))
    (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData d))
    (Class|BPIGameInstance|BPIGameInstanceCreateModifySave(Message) (Game|GetGameInstance) key (Utilities|Struct|MakeSSaveSelectorData sn (Math|DateTime|UTCNow) ct lv))
    (Class|BPIGameInstance|BPIGameInstanceSetServerSaveName(Message) (Game|GetGameInstance) key)
    (Utilities|IsValid (Variables|Default|GetLobby)
      (:"Is Valid"
        (Class|WLobbyMenu|StartGame :self (Variables|Default|GetLobby) :Level lv)
        (Widget|RemovefromParent self))
      (:"Is Not Valid"   ; in der Welt (Pause): Server-Reise, verbundene Gäste reisen mit
        (Development|ExecuteConsoleCommand (Utilities|String|Append (Utilities|String|Append "servertravel " lv) "?listen") (Game|GetPlayerController 0))
        (Widget|RemovefromParent self)))))"""
S_LOESCHEN = f"""(fn Loeschen ()
  (Widget|SetVisibility ({V}Rueckfrage) "Collapsed")
  (if (> (Utilities|Array|Length (Variables|Default|GetKeys)) 0)
    (bind weg (Utilities|Array|Get(acopy) (Variables|Default|GetKeys) (Variables|Default|GetAuswahl)))
    (SaveGame|DeleteGameinSlot weg 0)   ; UMPS nimmt nur den Listeneintrag weg, die Datei bliebe liegen
    (Class|BPIGameInstance|BPIGameInstanceRemoveSavebyName(Message) (Game|GetGameInstance) weg)
    (Variables|Default|SetAuswahl 0)
    (CallFunction|Fuellen)
    (CallFunction|Zeigen)))"""
S_FRAGE = f"""(fn FrageAuf ()
  (if (> (Utilities|Array|Length (Variables|Default|GetKeys)) 0)
    (Widget|SetVisibility ({V}Rueckfrage) "Visible")
    (Class|WBPAshWindowFrame|Oeffnen :self ({V}FrageRahmen))))"""
S_KEY = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (bind name (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))))
  (if (or (Utilities|String|EqualExactly(String) name "Delete") (Utilities|String|EqualExactly(String) name "Entf"))
    (CallFunction|FrageAuf)
    {H}
    (else
      (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
        (:Accept
          (if (Widget|IsVisible ({V}Rueckfrage))
            (CallFunction|Loeschen)
            (else
              (CallFunction|Laden)))
          {H})
        (:Back
          (if (Widget|IsVisible ({V}Rueckfrage))
            (Widget|SetVisibility ({V}Rueckfrage) "Collapsed")
            (else
              (Widget|RemovefromParent self)))
          {H})
        (:Invalid
          (if (Widget|IsVisible ({V}Rueckfrage))
            {U}
            (else
              (switch Utilities|FlowControl|Switch|SwitchonEUINavigation (Input|KeyEvent|GetKeyEventNavigationDirection InKeyEvent)
                (:Up (CallFunction|Schritt :Richtung -1) {H})
                (:Down (CallFunction|Schritt :Richtung 1) {H})
                (:Invalid {U})))))))))"""
S_MAUS = f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if (Widget|IsVisible ({V}Rueckfrage))
    {U}
    (else
      (bind liste ({V}Liste))
      (for i (range (Utilities|Array|Length (Variables|Default|GetKeys)))
        (if (Widget|IsHovered (Widget|Panel|GetChildAt liste i))
          (Variables|Default|SetAuswahl i)
          (CallFunction|Zeigen)))
      {H})))"""
S_EG = f"""(event Custom|KlickLaden
  (CallFunction|Laden))

(event Custom|KlickZurueck
  (Widget|RemovefromParent self))

(event Custom|KlickLoeschen
  (CallFunction|FrageAuf))

(event Custom|KlickJa
  (CallFunction|Loeschen))

(event Custom|KlickNein
  (Widget|SetVisibility ({V}Rueckfrage) "Collapsed"))

(event UserInterface|EventDestruct
  (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self (Variables|Default|GetLobby)) "Collapsed"))

(event UserInterface|EventConstruct
  (Variables|Default|SetLobby (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass {SAVE_LOB}) 0))
  (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self (Variables|Default|GetLobby)) "Collapsed")
  (Button|Event|BindEventtoOnClicked :self ({V}KnopfLaden))
  (Button|Event|BindEventtoOnClicked :self ({V}KnopfZurueck))
  (Button|Event|BindEventtoOnClicked :self ({V}KnopfLoeschen))
  (Button|Event|BindEventtoOnClicked :self ({V}FrageJa))
  (Button|Event|BindEventtoOnClicked :self ({V}FrageNein))
  (Variables|Default|SetAuswahl 0)
  (CallFunction|Fuellen)
  (CallFunction|Zeigen)
  (Class|WBPAshWindowFrame|Oeffnen :self ({V}ListeRahmen))
  (Class|WBPAshWindowFrame|Oeffnen :self ({V}DetailRahmen))
  (Widget|SetKeyboardFocus self))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (if (not (Widget|HasAnyUserFocusedDescendants self))
    (Widget|SetKeyboardFocus self)))"""

if ABSCHNITT == "s4_fenster":
    bp = P_SAVE
    neues_wbp(bp)
    o = add(bp, C["Overlay"], "Wurzel")
    ab = add(bp, C["Image"], "Abdunklung", "Wurzel")
    image(ab, brush(tint=lin("#08080A", 0.80)))
    slot(ab, h="FILL", v="FILL")
    # Reiter oben: Q Laden · Speichern E (Speichern nur im Spiel als Host -> hier grau)
    ring = add(bp, C["HorizontalBox"], "Ring", "Wurzel")
    slot(ring, pad=(0, 32, 0, 0), h="CENTER", v="TOP")
    tq, _ = taste_box(bp, "RingQ", "Ring", "Q")
    slot(tq, v="CENTER")
    rl = add(bp, C["VerticalBox"], "ReiterLadenBox", "Ring")
    slot(rl, pad=(26, 0, 0, 0), v="CENTER")
    t = add(bp, C["TextBlock"], "ReiterLaden", "ReiterLadenBox")
    text(t, "Laden", font("F_AshCinzel", "SemiBold", 18, 140), HELL, upper=True)
    ln = add(bp, C["Image"], "ReiterLinie", "ReiterLadenBox")
    image(ln, brush(size=(1, 2)), lin("#D9A84A"))
    slot(ln, pad=(0, 4, 0, 0), h="FILL")
    t = add(bp, C["TextBlock"], "ReiterSpeichern", "Ring")
    text(t, "Speichern", font("F_AshCinzel", "SemiBold", 18, 140), lin("#8D887E"), upper=True)
    slot(t, pad=(30, 0, 26, 6), v="CENTER")
    te, _ = taste_box(bp, "RingE", "Ring", "E")
    slot(te, v="CENTER")
    # links die Liste (5 % bis 55 %), rechts Bild und Werte (57 % bis 95 %), oben 12 %, unten 10 %
    lr = add(bp, f"{bp_pfad(P_FRAME)}_C", "ListeRahmen", "Wurzel")
    slot(lr, pad=(96, 130, 864, 108), h="FILL", v="FILL")
    lr.set_editor_property("Titel", unreal.Text("Spielstände"))
    dr = add(bp, f"{bp_pfad(P_FRAME)}_C", "DetailRahmen", "Wurzel")
    slot(dr, pad=(1094, 130, 96, 108), h="FILL", v="FILL")
    dr.set_editor_property("Titel", unreal.Text("Laden"))
    for host, inhalt in (("ListeRahmen", "ListeInhalt"), ("DetailRahmen", "DetailInhalt")):
        if not w_(bp, inhalt):
            reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.{host}"),
                slotName="Inhalt", widgetClass=ref(C["VerticalBox"]), widgetName=inhalt)
    sb = add(bp, C["ScrollBox"], "Liste", "ListeInhalt")
    slot(sb, fill=True, h="FILL")
    leer = add(bp, C["TextBlock"], "Leer", "ListeInhalt")
    text(leer, "Noch kein Spielstand.", font("F_AshSourceSans", "Regular", 15), lin("#B5AB97"))
    vis(leer, "COLLAPSED")
    dd = add(bp, C["VerticalBox"], "DetailDaten", "DetailInhalt")
    slot(dd, fill=True, h="FILL")
    bb = add(bp, C["SizeBox"], "BildBox", "DetailDaten")
    bb.set_height_override(387)                  # 16:9 auf 688 px Innenbreite
    bild = add(bp, C["Border"], "Bild", "BildBox")
    bild.set_editor_property("background", brush(res=f"{MENUS}/T_AshMenu_Siegelbild"))
    bild.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))
    rb = add(bp, C["Image"], "BildRand", "Bild")
    image(rb, brush(draw="ROUNDED_BOX", tint=lin("#000000", 0.0), outline=(1, lin("#FFFFFF", 0.15))))
    slot(rb, h="FILL", v="FILL")
    dw = add(bp, C["TextBlock"], "DWelt", "DetailDaten")
    text(dw, "", font("F_AshCinzel", "Medium", 24, 100), lin("#ECE4D2"), upper=True, shadow=SCHATTEN)
    slot(dw, pad=(0, 16, 0, 0))
    dz = add(bp, C["TextBlock"], "DZeile", "DetailDaten")
    text(dz, "", font("F_AshSourceSans", "Regular", 14), lin("#C9C2B4"))
    slot(dz, pad=(0, 4, 0, 10))
    for n, lbl in (("WGespeichert", "Gespeichert"), ("WErstellt", "Angelegt"), ("WKarte", "Welt"), ("WVersion", "Version")):
        wert_zeile(bp, "DetailDaten", n, lbl)
    w_(bp, "WVersion").set_editor_property("text", unreal.Text("Slice 0.1"))
    kn = add(bp, C["HorizontalBox"], "Knoepfe", "DetailInhalt")
    slot(kn, pad=(0, 17, 0, 0), h="RIGHT")
    for n, lbl, ts, haupt in (("KnopfLoeschen", "Löschen", "Entf", False), ("KnopfZurueck", "Zurück", "Esc", False),
                              ("KnopfLaden", "Laden", "Enter", True)):
        k = knopf(bp, n, "Knoepfe", lbl, ts, haupt)
        slot(k, pad=(8, 0, 0, 0))
    # Rückfrage Löschen
    rf = add(bp, C["Border"], "Rueckfrage", "Wurzel")
    rf.set_editor_property("background", brush(tint=lin("#000000", 0.55)))
    rf.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    rf.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    slot(rf, h="FILL", v="FILL")
    vis(rf, "COLLAPSED")
    fb = add(bp, C["SizeBox"], "FrageBreite", "Rueckfrage")
    fb.set_width_override(440)
    fr = add(bp, f"{bp_pfad(P_FRAME)}_C", "FrageRahmen", "FrageBreite")
    fr.set_editor_property("Titel", unreal.Text("Löschen"))
    if not w_(bp, "FrageInhalt"):
        reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.FrageRahmen"),
            slotName="Inhalt", widgetClass=ref(C["VerticalBox"]), widgetName="FrageInhalt")
    ft = add(bp, C["TextBlock"], "FrageText", "FrageInhalt")
    text(ft, "Diesen Spielstand löschen?", font("F_AshSourceSans", "Regular", 15), lin("#ECE4D2"))
    fk = add(bp, C["HorizontalBox"], "FrageKnoepfe", "FrageInhalt")
    slot(fk, pad=(0, 17, 0, 0), h="RIGHT")
    knopf(bp, "FrageNein", "FrageKnoepfe", "Abbrechen", "Esc")
    slot(knopf(bp, "FrageJa", "FrageKnoepfe", "Löschen", "Enter", True), pad=(8, 0, 0, 0))
    for n in ("Liste", "Leer", "DetailDaten", "Bild", "DWelt", "DZeile", "WGespeichert", "WErstellt", "WKarte", "KnopfLaden",
              "KnopfZurueck", "KnopfLoeschen", "Rueckfrage", "FrageRahmen", "FrageJa", "FrageNein", "ListeRahmen", "DetailRahmen"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    for n, typ in (("Auswahl", "int"), ("Pos", "int")):
        variable(bp, n, typ)
    b = unreal.load_asset(bp)
    if "Keys" not in BT.list_variables(b):
        BT.add_variable(b, "Keys", "string", container_type=CT.ARRAY)
        BT.add_variable(b, "Zeiten", "float", container_type=CT.ARRAY)
    if "Lobby" not in BT.list_variables(b):
        BT.add_object_variable(b, "Lobby", unreal.load_asset(LOBBY).generated_class())
    leeren(BT.get_graph(b, "EventGraph"))
    for gn, params in (("Einordnen", [("Key", "string", True), ("Zeit", "float", True)]), ("Fuellen", []), ("Detail", []),
                       ("Zeigen", []), ("Schritt", [("Richtung", "int", True)]), ("Laden", []), ("Loeschen", []), ("FrageAuf", [])):
        graph_neu(b, gn, params)
    BT.compile_blueprint(b, True)
    hilfen(b)
    gd = BT.get_graph(b, "Detail")
    detail = S_DETAIL_T.replace("{V}", V).replace("{GETSAVES}", GETSAVES).replace("{ZEILE}", fid(gd, "StandZeile")).replace("{ORT}", fid(gd, "OrtName"))
    for gn, code in (("Einordnen", S_EINORDNEN), ("Fuellen", S_FUELLEN), ("Detail", detail), ("Zeigen", S_ZEIGEN),
                     ("Schritt", S_SCHRITT), ("Laden", S_LADEN), ("Loeschen", S_LOESCHEN), ("FrageAuf", S_FRAGE)):
        schreiben(BT.get_graph(b, gn), code)
    BT.compile_blueprint(b, True)
    for gn, code in (("OnKeyDown", S_KEY), ("OnMouseButtonDown", S_MAUS)):
        schreiben(graph_neu(b, gn), code)
    eg = BT.get_graph(b, "EventGraph")
    try:
        schreiben(eg, S_EG)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopfLaden": "KlickLaden", "GetKnopfZurueck": "KlickZurueck", "GetKnopfLoeschen": "KlickLoeschen",
                         "GetFrageJa": "KlickJa", "GetFrageNein": "KlickNein"})
    kompilieren(bp)
    unreal.get_default_object(b.generated_class()).set_editor_property("is_focusable", True)
    kompilieren(bp)
    speichern()

# --- Hauptmenü: Neues Spiel legt einen Stand an und startet, Laden öffnet das Ash-Fenster, Weiterspielen merkt „zuletzt gespielt“ ---
M_NEU = f"""(fn NeuesSpiel ()
  (Variables|Default|SetNeuId (InventorySystem|GenerateRandomTimestampID "SAVE_"))   ; reiner Knoten: einmal festhalten, sonst je Verwendung neu
  (bind id (Variables|Default|GetNeuId))
  (bind jetzt (Math|DateTime|UTCNow))
  (bind name (Utilities|String|Append "Welt " (Utilities|String|ToString(Integer) (+ (Utilities|Map|Length {GETSAVES}) 1))))
  (Class|BPIGameInstance|BPIGameInstanceCreateModifySave(Message) (Game|GetGameInstance) id (Utilities|Struct|MakeSSaveSelectorData (Utilities|String|StringToName name) jetzt jetzt "L_AshWorld"))
  (SaveGame|SaveGametoSlot (SaveGame|CreateSaveGameObject "/Game/Ash/Core/Save/SAV_ServerData.SAV_ServerData_C") id 0)
  (Class|BPIGameInstance|BPIGameInstanceSetServerSaveName(Message) (Game|GetGameInstance) id)
  (Class|WLobbyMenu|StartGame :self (Variables|Default|GetLobby) :Level "L_AshWorld"))"""
M_LADENAUF = """(fn LadenAuf ()
  (bind w (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshSaveWindow.WBP_AshSaveWindow_C" (Widget|GetOwningPlayer)))
  (bind sl (Widget|AddChildtoOverlay (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)) w))
  (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
  (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill"))"""
M_WEITER = f"""(fn Weiterspielen ()
  (if (Variables|Default|GetHatStand)
    (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData (Variables|Default|GetStandDaten)))
    (Class|BPIGameInstance|BPIGameInstanceCreateModifySave(Message) (Game|GetGameInstance) (Variables|Default|GetStandName) (Utilities|Struct|MakeSSaveSelectorData sn (Math|DateTime|UTCNow) ct lv))
    (Class|BPIGameInstance|BPIGameInstanceSetServerSaveName(Message) (Game|GetGameInstance) (Variables|Default|GetStandName))
    (Class|WLobbyMenu|StartGame :self (Variables|Default|GetLobby) :Level lv)))"""

if ABSCHNITT == "s4_main":
    b = unreal.load_asset(P_MAIN)
    if "StandDaten" not in BT.list_variables(b):
        BT.add_struct_variable(b, "StandDaten", struct_ssd())
    variable(P_MAIN, "NeuId", "string")
    leeren(BT.get_graph(b, "EventGraph"))
    for gn in ("NeuesSpiel", "LadenAuf", "Weiterspielen"):
        graph_neu(b, gn)
    BT.compile_blueprint(b, True)
    hilfen(b)
    zeile = fid(BT.get_graph(b, "NeuesSpiel"), "StandZeile")
    schreiben(BT.get_graph(b, "NeuesSpiel"), M_NEU)
    schreiben(BT.get_graph(b, "LadenAuf"), M_LADENAUF)
    schreiben(BT.get_graph(b, "Weiterspielen"), M_WEITER)
    alt0 = """    (:0
      (if (Variables|Default|GetHatStand)
        (Class|BPIGameInstance|BPIGameInstanceSetServerSaveName(Message) (Game|GetGameInstance) (Variables|Default|GetStandName))
        (Class|WLobbyMenu|StartGame :self lob :Level (Variables|Default|GetStandLevel))))
    (:1 (Class|WLobbyMenu|Start :self lob))
    (:2 (Class|WLobbyMenu|Start :self lob))"""
    best = MAIN_BEST.replace(alt0, """    (:0 (CallFunction|Weiterspielen))
    (:1 (CallFunction|NeuesSpiel))
    (:2 (CallFunction|LadenAuf))""").replace('(:5 (Widget|SetVisibility (Variables|WBP_AshMainMenu|GetRueckfrage) "Visible"))', "(:5 (CallFunction|RueckAuf))")
    assert "LadenAuf" in best and "RueckAuf" in best
    schreiben(graph_neu(b, "Bestaetigen"), best)
    eg_neu = MAIN_EG.replace("""      (Variables|Default|SetStandLevel lv)
""", """      (Variables|Default|SetStandLevel lv)
      (Variables|Default|SetStandDaten d)
""").replace("""  (if (Variables|Default|GetHatStand)
    (Variables|Default|SetAuswahl 0)
""", f"""  (if (Variables|Default|GetHatStand)
    (Variables|Default|SetAuswahl 0)
    (Class|WBPAshMenuItem|ZusatzSetzen :self (Variables|WBP_AshMainMenu|GetE0) :Neu (Utilities|Text|ToText(String) ({zeile} :Daten (Variables|Default|GetStandDaten))))
""")
    assert "SetStandDaten" in eg_neu and "ZusatzSetzen :self (Variables|WBP_AshMainMenu|GetE0) :Neu (Utilities" in eg_neu
    eg = BT.get_graph(b, "EventGraph")
    try:
        schreiben(eg, eg_neu)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopfJa": "BeendenJa", "GetKnopfNein": "BeendenNein"})
    meine.append(P_MAIN)
    kompilieren(P_MAIN)
    speichern()


# ===================== Schritt 5: Pause (§16, Seite „Ash Pause“, Fassung „Altes Ash, aufgeräumt“) =====================
P_PAUSE, P_HELP = f"{MENUS}/WBP_AshPauseMenu", f"{MENUS}/WBP_AshHelpWindow"
W_PAUSE = "/Game/Ash/UI/Mission/W_PauseMenu"
PAUSE_EINTRAEGE = [("Weiter", "Esc"), ("Tagebuch", ""), ("Karte", "M"), ("Fertigkeiten", ""), ("Einstellungen", ""),
                   ("Speichern", ""), ("Laden", ""), ("Hilfe", ""), ("Hauptmenü", ""), ("Beenden", "")]
HILFE_BEREICHE = ["Bewegung", "Kampf", "Fenster und Tasten", "Rucksack", "Herstellen", "Bauen", "Reparieren", "Händler", "Koop"]
HILFE_SEITEN = [   # (Bereich, Titel, Text) – Tasten aus IMC_Default und den Tasten-Schildern der Fenster (U4a, QA 07.11.)
    (0, "Laufen und Springen", "W A S D laufen, Maus umsehen.\nShift halten: sprinten.\nLeertaste: springen."),
    (0, "Ducken, Liegen, Ausweichen", "Strg oder C: ducken.\nY: hinlegen.\nAlt: ausweichen (Rolle).\nV: Ansicht wechseln."),
    (1, "Angreifen", "Linke Maustaste: angreifen oder benutzen.\nRechte Maustaste: zielen.\nR: nachladen."),
    (1, "Schnellleiste", "1 bis 9: Platz der Schnellleiste nehmen.\nF: Licht."),
    (2, "Fenster öffnen", "Tab: Rucksack.\nM: Karte.\nP: Pause.\nE: mit Dingen und Stationen umgehen."),
    (2, "In den Fenstern", "Q und E: Reiter wechseln.\nEsc: schließen.\nEnter: bestätigen."),
    (3, "Benutzen und Menü", "Q und E: Reiter wechseln.\nDoppelklick oder Enter: benutzen.\nRechtsklick: Menü am Gegenstand.\nShift+Klick: in das andere Fenster übertragen."),
    (3, "Teilen und Ablegen", "Shift- oder Alt-Ziehen: Stapel teilen.\nG: ein Teil fallen lassen.\nEntf: zerstören (mit Rückfrage).\nF: sortieren."),
    (3, "An der Kiste", "T: alles nehmen.\nShift+G: alles einlagern.\nEsc: Kiste schließen."),
    (4, "Herstellen", "E an einer Station öffnet ihr Herstellen.\nRezept wählen, Enter: herstellen.\nF: Rezept anheften.\nAufträge laufen in der Reihe nacheinander."),
    (5, "Bauen", "Bauen geht im Bereich einer eigenen Fahne.\nSchlafrolle und Lagerfeuer gehen überall.\nBauteile stellst du an der Werkbank her."),
    (6, "Reparieren", "Reparieren geht an Werkbank, Amboss und Schneiderbank.\nIm Rucksack das Teil wählen, dann Reparieren."),
    (7, "Handeln", "E gedrückt halten spricht den Händler an.\nIm Händlerfenster kaufen und verkaufen."),
    (8, "Zusammen spielen", "In der Pause „Freunde einladen“ (Tab) öffnet die Steam-Einladung.\nNur der Gastgeber speichert und lädt."),
]
V5 = "Variables|WBP_AshPauseMenu|Get"
VH = "Variables|WBP_AshHelpWindow|Get"

BAND_EG = """(event UserInterface|EventPreConstruct (IsDesignTime)
  (if (Variables|Default|GetKompakt)
    (Widget|SetVisibility (Variables|WBP_AshMenuBand|GetSiegel) "Collapsed")
    (Widget|SetVisibility (Variables|WBP_AshMenuBand|GetSchriftzug) "Collapsed")
    (Widget|SetText(Text) (Variables|WBP_AshMenuBand|GetUntertitel) (Variables|Default|GetTitel))))"""
ITEM_EG3 = ITEM_EG2.replace("""  (CallFunction|ZusatzSetzen :Neu (Variables|Default|GetZusatz))
""", """  (CallFunction|ZusatzSetzen :Neu (Variables|Default|GetZusatz))
  (Widget|SetText(Text) (Variables|WBP_AshMenuItem|GetTasteText) (Variables|Default|GetTasteZeichen))
  (if (Utilities|Text|TextIsEmpty (Variables|Default|GetTasteZeichen))
    (Widget|SetVisibility (Variables|WBP_AshMenuItem|GetTaste) "Collapsed")
    (else
      (Widget|SetVisibility (Variables|WBP_AshMenuItem|GetTaste) "HitTestInvisible")))
""")

if ABSCHNITT == "s5_band":   # Band: kompakte Form (ohne Siegel und Schriftzug, Titel klein) und Platz unten für die Gruppe
    bp = P_BAND
    add(bp, C["Overlay"], "Fueller", "Inhalt")
    slot(w_(bp, "Fueller"), fill=True)
    add(bp, C["NamedSlot"], "Unten", "Inhalt")
    for n in ("Siegel", "Schriftzug", "Untertitel"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    variable(bp, "Kompakt", "bool", editierbar=True)
    variable(bp, "Titel", "text", editierbar=True)
    b = unreal.load_asset(bp)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    BT.compile_blueprint(b, True)
    schreiben(eg, BAND_EG)
    meine.append(bp)
    kompilieren(bp)
    # Eintrag: Tasten-Kästchen aus TasteZeichen
    b = unreal.load_asset(P_ITEM)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, ITEM_EG3)
    meine.append(P_ITEM)
    kompilieren(P_ITEM)
    speichern()


def gruppe_dsl():
    z = [f"""(fn Gruppe ()
  (bind ps (Class|GameStateBase|GetPlayerArray (Game|GetGameState)))
  (bind n (Utilities|Array|Length ps))
  (Widget|SetText(Text) ({V5}GruppeKopf) (Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|Append "Gruppe · " (Utilities|String|ToString(Integer) n)) " von 4")))"""]
    for i in range(4):
        z.append(f"""  (if (> n {i})
    (bind name{i} (PlayerState|GetPlayerName (Utilities|Array|Get(acopy) ps {i})))
    (Widget|SetText(Text) ({V5}G{i}Name) (Utilities|Text|ToText(String) name{i}))
    (Widget|SetText(Text) ({V5}G{i}Info) "{'Host · im Spiel' if i == 0 else 'im Spiel'}")
    (Widget|SetText(Text) ({V5}G{i}Kurz) (Utilities|Text|ToText(String) (Utilities|String|GetSubstring name{i} 0 1)))
    (Widget|SetRenderOpacity ({V5}G{i}Zeile) 1.0)
    (else
      (Widget|SetText(Text) ({V5}G{i}Name) "Freund einladen")
      (Widget|SetText(Text) ({V5}G{i}Info) "Platz frei")
      (Widget|SetText(Text) ({V5}G{i}Kurz) "+")
      (Widget|SetRenderOpacity ({V5}G{i}Zeile) 0.55)))""")
    return "\n".join(z) + ")"


P_ZEIGEN = f"""(fn Zeigen ()
  (bind liste ({V5}Liste))
  (for i (range 10)
    (bind it (Utilities|Casting|CastToWBP_AshMenuItem :Object (Widget|Panel|GetChildAt liste i))
      (:then
        (Class|WBPAshMenuItem|Zustand :self it :Wahl (== i (Variables|Default|GetAuswahl)) :Dimm (Utilities|Array|Get(acopy) (Variables|Default|GetDimm) i)))
      (:CastFailed))))"""
P_SCHRITT = """(fn Schritt (Richtung)
  (bind roh (+ (Variables|Default|GetAuswahl) Richtung))
  (Variables|Default|SetAuswahl (select (< roh 0) 9 (select (> roh 9) 0 roh)))
  (if (Utilities|Array|Get(acopy) (Variables|Default|GetDimm) (Variables|Default|GetAuswahl))
    (bind roh2 (+ (Variables|Default|GetAuswahl) Richtung))
    (Variables|Default|SetAuswahl (select (< roh2 0) 9 (select (> roh2 9) 0 roh2))))
  (CallFunction|Zeigen))"""
P_FENSTER = f"""(fn FensterAuf (Klasse)
  (bind w (UserInterface|CreateWidget Klasse (Widget|GetOwningPlayer)))
  (bind sl (Widget|AddChildtoOverlay ({V5}Fenster) w))
  (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
  (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill"))"""
P_SPEICHERN = f"""(fn Speichern ()
  (bind sys (Actor|GetComponentbyClass (Game|GetGameMode) "/Game/Ash/Core/Components/BPC_ServerSaveSystem.BPC_ServerSaveSystem_C"))
  (Class|BPCServerSaveSystem|ServerSaveDataImmediate :self sys)
  (bind name (Class|BPIGameInstance|BPIGameInstanceGetServerSaveName(Message) (Game|GetGameInstance)))
  (bind (d gef) (Utilities|Map|Find (Class|BPIGameInstance|BPIGameInstanceGetSaves(Message) (Game|GetGameInstance)) name))
  (if gef
    (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData d))
    (Class|BPIGameInstance|BPIGameInstanceCreateModifySave(Message) (Game|GetGameInstance) name (Utilities|Struct|MakeSSaveSelectorData sn (Math|DateTime|UTCNow) ct lv)))
  (Class|WBPAshMenuItem|ZusatzSetzen :self ({V5}P5) :Neu (Utilities|Text|ToText(String) (Utilities|String|Append "gespeichert · " (Utilities|String|ToString(Text) (Utilities|Text|AsTime(fromUTC) (Math|DateTime|UTCNow)))))))"""
P_RUECK = f"""(fn RueckAuf (Modus)
  (Variables|Default|SetRueckModus Modus)
  (Widget|SetText(Text) ({V5}RueckText) (select (== Modus 1) "Zurück ins Hauptmenü?" "Das Spiel beenden?"))
  (if (Variables|Default|GetIstHost)
    (Widget|SetText(Text) ({V5}RueckHinweis) "Die Welt endet damit für alle Mitspieler.")
    (else
      (Widget|SetText(Text) ({V5}RueckHinweis) "Du verlässt die Welt; die anderen spielen weiter.")))
  (Widget|SetVisibility ({V5}Rueckfrage) "Visible")
  (Class|WBPAshWindowFrame|Oeffnen :self ({V5}RueckRahmen)))"""
P_SA = "(Class|BFLShortcuts|GetSharedActionsComponent (Game|GetPlayerController 0))"
P_BEST = f"""(fn Bestaetigen ()
  (bind pm (Variables|Default|GetPause))
  (switch int (Variables|Default|GetAuswahl)
    (:0 (Class|WPauseMenu|ResumeClick :self pm))
    (:1 (Class|BPCSharedActions|TogglePauseMenu :self {P_SA}) (Class|BPCSharedActions|ToggleMenu {P_SA} 0)
        (bind h1 (Utilities|Casting|CastToW_HUD :Object (PlayerController|Player|BPIGetMainUI(Message) (Game|GetPlayerController 0)))
          (:then (Class|WInventoryHUD|LoadQuestlog :self (Class|WHUD|GetW_InventoryHUD :self h1)))
          (:CastFailed)))
    (:2 (Class|BPCSharedActions|TogglePauseMenu :self {P_SA}) (Class|BPCSharedActions|ToggleMenu {P_SA} 1))
    (:3 (Class|BPCSharedActions|TogglePauseMenu :self {P_SA}) (Class|BPCSharedActions|ToggleMenu {P_SA} 0)
        (bind h3 (Utilities|Casting|CastToW_HUD :Object (PlayerController|Player|BPIGetMainUI(Message) (Game|GetPlayerController 0)))
          (:then (Class|WInventoryHUD|LoadSkillTree :self (Class|WHUD|GetW_InventoryHUD :self h3)))
          (:CastFailed)))
    (:4 (Class|WPauseMenu|OptionsClick :self pm))
    (:5 (if (Variables|Default|GetIstHost) (CallFunction|Speichern)))
    (:6 (if (Variables|Default|GetIstHost) (bind w6 (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshSaveWindow.WBP_AshSaveWindow_C" (Widget|GetOwningPlayer))) (bind s6 (Widget|AddChildtoOverlay ({V5}Fenster) w6)) (Layout|OverlaySlot|SetHorizontalAlignment s6 "HAlign_Fill") (Layout|OverlaySlot|SetVerticalAlignment s6 "VAlign_Fill")))
    (:7 (bind w7 (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshHelpWindow.WBP_AshHelpWindow_C" (Widget|GetOwningPlayer))) (bind s7 (Widget|AddChildtoOverlay ({V5}Fenster) w7)) (Layout|OverlaySlot|SetHorizontalAlignment s7 "HAlign_Fill") (Layout|OverlaySlot|SetVerticalAlignment s7 "VAlign_Fill"))
    (:8 (CallFunction|RueckAuf :Modus 1))
    (:9 (CallFunction|RueckAuf :Modus 2))))"""
P_ANNEHMEN = f"""(fn Annehmen ()
  (if (Widget|IsVisible ({V5}Rueckfrage))
    (if (== (Variables|Default|GetRueckModus) 1)
      (Class|BPIPlayerController|BPIPlayerControllerDisconnect(Message) (Game|GetPlayerController 0))
      (else
        (Game|QuitGame (Game|GetPlayerController 0))))
    (else
      (CallFunction|Bestaetigen))))"""
P_KEY = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (if (or (Widget|Panel|HasAnyChildren ({V5}Fenster)) (Widget|Panel|HasAnyChildren (Class|WPauseMenu|GetSecondaryMenu :self (Variables|Default|GetPause))))
    {U}
    (else
      (bind name (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))))
      (if (Utilities|String|EqualExactly(String) name "E")
        (CallFunction|Annehmen)
        {H}
        (elif (Utilities|String|EqualExactly(String) name "Tab")
          (CallFunction|Einladen)
          {H}
          (elif (and (Utilities|String|EqualExactly(String) name "M") (not (Widget|IsVisible ({V5}Rueckfrage))))
            (Variables|Default|SetAuswahl 2)
            (CallFunction|Bestaetigen)
            {H}
            (else
              (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
                (:Accept (CallFunction|Annehmen) {H})
                (:Back
                  (if (Widget|IsVisible ({V5}Rueckfrage))
                    (Widget|SetVisibility ({V5}Rueckfrage) "Collapsed")
                    (else
                      (Class|WPauseMenu|ResumeClick :self (Variables|Default|GetPause))))
                  {H})
                (:Invalid
                  (if (Widget|IsVisible ({V5}Rueckfrage))
                    {U}
                    (else
                      (switch Utilities|FlowControl|Switch|SwitchonEUINavigation (Input|KeyEvent|GetKeyEventNavigationDirection InKeyEvent)
                        (:Up (CallFunction|Schritt :Richtung -1) {H})
                        (:Down (CallFunction|Schritt :Richtung 1) {H})
                        (:Invalid {U})))))))))))))"""
P_MAUS = f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if (or (Widget|IsVisible ({V5}Rueckfrage)) (Widget|Panel|HasAnyChildren ({V5}Fenster)))
    {U}
    (else
      (if (Widget|IsHovered (Widget|Panel|GetChildAt ({V5}Liste) (Variables|Default|GetAuswahl)))
        (CallFunction|Bestaetigen)
        {H}
        (else
          {U})))))"""
P_EINLADEN = """(fn Einladen ()
  (Online|AdvancedExternalUI|ShowInviteUI (Game|GetPlayerController 0)
    (:OnSuccess)
    (:OnFailure)))"""
P_EG = f"""(event Custom|KlickJa
  (CallFunction|Annehmen))

(event Custom|KlickNein
  (Widget|SetVisibility ({V5}Rueckfrage) "Collapsed"))

(event Custom|KlickEinladen
  (CallFunction|Einladen))

(event UserInterface|EventConstruct
  (Variables|Default|SetPause (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass "{W_PAUSE}.W_PauseMenu_C") 0))
  (Button|Event|BindEventtoOnClicked :self ({V5}RueckJa))
  (Button|Event|BindEventtoOnClicked :self ({V5}RueckNein))
  (Button|Event|BindEventtoOnClicked :self ({V5}KnopfEinladen))
  (Variables|Default|SetIstHost (Networking|HasAuthority (Game|GetPlayerController 0)))
  (bind gast (not (Variables|Default|GetIstHost)))
  (Utilities|Array|Clear (Variables|Default|GetDimm))
  (for i (range 10)
    (Utilities|Array|Add (Variables|Default|GetDimm) (and gast (or (== i 5) (== i 6)))))
  (if gast
    (Class|WBPAshMenuItem|ZusatzSetzen :self ({V5}P5) :Neu "nur der Host")
    (Class|WBPAshMenuItem|ZusatzSetzen :self ({V5}P6) :Neu "nur der Host"))
  (Variables|Default|SetAuswahl 0)
  (CallFunction|Gruppe)
  (CallFunction|Zeigen)
  (Widget|SetKeyboardFocus self))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (bind umps (Widget|Panel|HasAnyChildren (Class|WPauseMenu|GetSecondaryMenu :self (Variables|Default|GetPause))))
  (Widget|SetRenderOpacity self (select umps 0.0 1.0))
  (if (not (or umps (Widget|Panel|HasAnyChildren ({V5}Fenster))))
    (if (not (Widget|HasAnyUserFocusedDescendants self))
      (Widget|SetKeyboardFocus self))
    (if (not (Widget|IsVisible ({V5}Rueckfrage)))
      (bind liste ({V5}Liste))
      (for i (range 10)
        (if (and (Widget|IsHovered (Widget|Panel|GetChildAt liste i)) (!= i (Variables|Default|GetAuswahl)))
          (if (not (Utilities|Array|Get(acopy) (Variables|Default|GetDimm) i))
            (Variables|Default|SetAuswahl i)
            (CallFunction|Zeigen)))))))"""


def gruppen_zeile(bp, i):
    z = add(bp, C["HorizontalBox"], f"G{i}Zeile", "GruppeListe")
    slot(z, pad=(0, 0, 0, 7), h="FILL")
    sb = add(bp, C["SizeBox"], f"G{i}BildBox", f"G{i}Zeile")
    sb.set_width_override(30)
    sb.set_height_override(30)
    slot(sb, v="CENTER")
    bi = add(bp, C["Border"], f"G{i}Bild", f"G{i}BildBox")
    bi.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#2A2B30"), outline=(1, lin("#C9963E", 0.35))))
    bi.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    bi.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    k = add(bp, C["TextBlock"], f"G{i}Kurz", f"G{i}Bild")
    text(k, "+", font("F_AshOswald", "Regular", 13), lin("#ECE4D2"), upper=True)
    tx = add(bp, C["VerticalBox"], f"G{i}Texte", f"G{i}Zeile")
    slot(tx, pad=(10, 0, 0, 0), fill=True, v="CENTER")
    n = add(bp, C["TextBlock"], f"G{i}Name", f"G{i}Texte")
    text(n, "Freund einladen", font("F_AshSourceSans", "Regular", 14), lin("#ECE4D2"))
    inf = add(bp, C["TextBlock"], f"G{i}Info", f"G{i}Texte")
    text(inf, "Platz frei", font("F_AshSourceSans", "Regular", 12), lin("#A9A294"))
    h = add(bp, C["TextBlock"], f"G{i}Host", f"G{i}Zeile")
    text(h, "◆", font("F_AshSourceSans", "Regular", 12), lin("#D9A84A"))
    slot(h, v="CENTER")
    vis(h, "HIT_TEST_INVISIBLE" if i == 0 else "COLLAPSED")   # vorläufig: Platz 0 ist der Host
    for nm in (f"G{i}Zeile", f"G{i}Name", f"G{i}Info", f"G{i}Kurz"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{nm}"), bIsVariable=True)


if ABSCHNITT == "s5_pause":
    bp = P_PAUSE
    neues_wbp(bp)
    o = add(bp, C["Overlay"], "Wurzel")
    band = add(bp, f"{bp_pfad(P_BAND)}_C", "Band", "Wurzel")
    slot(band, h="LEFT", v="FILL")
    band.set_editor_property("Kompakt", True)
    band.set_editor_property("Titel", unreal.Text("Pause"))
    for slotname, wname in (("Liste", "Liste"), ("Unten", "Gruppe")):
        if not w_(bp, wname):
            reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.Band"),
                slotName=slotname, widgetClass=ref(C["VerticalBox"]), widgetName=wname)
    for i, (lbl, ts) in enumerate(PAUSE_EINTRAEGE):
        e = add(bp, f"{bp_pfad(P_ITEM)}_C", f"P{i}", "Liste")
        e.set_editor_property("Label", unreal.Text(lbl))
        e.set_editor_property("TasteZeichen", unreal.Text(ts))
        if lbl == "Fertigkeiten":   # „und Berufe“ klein darunter, sonst ragt der Eintrag über die Bandlinie
            e.set_editor_property("Zusatz", unreal.Text("und Berufe"))
        slot(e, pad=(0, 0, 0, 14 if i < 9 else 0), h="LEFT")
    gk = add(bp, C["TextBlock"], "GruppeKopf", "Gruppe")
    text(gk, "Gruppe · 1 von 4", font("F_AshOswald", "Regular", 13, 80), lin("#D9A84A"), upper=True)
    slot(gk, pad=(0, 0, 0, 10))
    add(bp, C["VerticalBox"], "GruppeListe", "Gruppe")
    for i in range(4):
        gruppen_zeile(bp, i)
    ke = knopf(bp, "KnopfEinladen", "Gruppe", "Freunde einladen", "Tab")
    slot(ke, pad=(0, 6, 0, 0), h="LEFT")
    # Chip oben rechts
    ch = add(bp, C["Border"], "Chip", "Wurzel")
    ch.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#08080A", 0.75), outline=(1, lin("#FFFFFF", 0.12))))
    ch.set_editor_property("padding", unreal.Margin(12, 5, 12, 5))
    slot(ch, pad=(0, 43, 58, 0), h="RIGHT", v="TOP")
    chh = add(bp, C["HorizontalBox"], "ChipZeile", "Chip")
    dot = add(bp, C["Image"], "ChipPunkt", "ChipZeile")
    image(dot, brush(draw="ROUNDED_BOX", size=(9, 9), tint=lin("#8FB36A")))
    slot(dot, v="CENTER")
    ct = add(bp, C["TextBlock"], "ChipText", "ChipZeile")
    text(ct, "Spiel läuft weiter", font("F_AshOswald", "Regular", 13, 80), lin("#ECE4D2"), upper=True)
    slot(ct, pad=(8, 0, 0, 0), v="CENTER")
    # Tasten unten rechts: E Wählen · Esc Weiter
    un = add(bp, C["HorizontalBox"], "Unten", "Wurzel")
    slot(un, pad=(0, 0, 50, 28), h="RIGHT", v="BOTTOM")
    for nm, z, t, padl in (("TasteE", "E", "Wählen", 0), ("TasteEsc", "Esc", "Weiter", 24)):
        k, _ = taste_box(bp, nm, "Unten", z)
        slot(k, pad=(padl, 0, 0, 0), v="CENTER")
        tt = add(bp, C["TextBlock"], nm + "Wort", "Unten")
        text(tt, t, font("F_AshSourceSans", "Regular", 12), lin("#B5AB97"))
        slot(tt, pad=(6, 0, 0, 0), v="CENTER")
    # Fenster-Platz (Laden, Hilfe) und Rückfrage
    fe = add(bp, C["Overlay"], "Fenster", "Wurzel")
    slot(fe, h="FILL", v="FILL")
    vis(fe, "SELF_HIT_TEST_INVISIBLE")
    rf = add(bp, C["Border"], "Rueckfrage", "Wurzel")
    rf.set_editor_property("background", brush(tint=lin("#000000", 0.55)))
    rf.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    rf.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    slot(rf, h="FILL", v="FILL")
    vis(rf, "COLLAPSED")
    rb = add(bp, C["SizeBox"], "RueckBreite", "Rueckfrage")
    rb.set_width_override(470)
    fr = add(bp, f"{bp_pfad(P_FRAME)}_C", "RueckRahmen", "RueckBreite")
    fr.set_editor_property("Titel", unreal.Text("Verlassen"))
    if not w_(bp, "RueckInhalt"):
        reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.RueckRahmen"),
            slotName="Inhalt", widgetClass=ref(C["VerticalBox"]), widgetName="RueckInhalt")
    rt = add(bp, C["TextBlock"], "RueckText", "RueckInhalt")
    text(rt, "", font("F_AshSourceSans", "Regular", 15), lin("#ECE4D2"))
    rh = add(bp, C["TextBlock"], "RueckHinweis", "RueckInhalt")
    text(rh, "", font("F_AshSourceSans", "Regular", 13), lin("#B5AB97"), wrap=True)
    slot(rh, pad=(0, 6, 0, 0))
    rk = add(bp, C["HorizontalBox"], "RueckKnoepfe", "RueckInhalt")
    slot(rk, pad=(0, 17, 0, 0), h="RIGHT")
    knopf(bp, "RueckNein", "RueckKnoepfe", "Abbrechen", "Esc")
    slot(knopf(bp, "RueckJa", "RueckKnoepfe", "Ja", "Enter", True), pad=(8, 0, 0, 0))
    for n in ("Liste", "GruppeKopf", "Fenster", "Rueckfrage", "RueckRahmen", "RueckText", "RueckHinweis", "RueckJa", "RueckNein",
              "KnopfEinladen") + tuple(f"P{i}" for i in range(10)):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    for n, typ in (("Auswahl", "int"), ("RueckModus", "int"), ("IstHost", "bool")):
        variable(bp, n, typ)
    b = unreal.load_asset(bp)
    if "Dimm" not in BT.list_variables(b):
        BT.add_variable(b, "Dimm", "bool", container_type=CT.ARRAY)
    if "Pause" not in BT.list_variables(b):
        BT.add_object_variable(b, "Pause", unreal.load_asset(W_PAUSE).generated_class())
    leeren(BT.get_graph(b, "EventGraph"))
    for gn, params in (("Gruppe", []), ("Zeigen", []), ("Schritt", [("Richtung", "int", True)]), ("Speichern", []),
                       ("RueckAuf", [("Modus", "int", True)]), ("Bestaetigen", []), ("Annehmen", []), ("Einladen", [])):
        graph_neu(b, gn, params)
    BT.compile_blueprint(b, True)
    for gn, code in (("Gruppe", gruppe_dsl()), ("Zeigen", P_ZEIGEN), ("Schritt", P_SCHRITT),
                     ("Speichern", P_SPEICHERN), ("RueckAuf", P_RUECK), ("Einladen", P_EINLADEN), ("Bestaetigen", P_BEST),
                     ("Annehmen", P_ANNEHMEN)):
        schreiben(BT.get_graph(b, gn), code)
    BT.compile_blueprint(b, True)
    for gn, code in (("OnKeyDown", P_KEY), ("OnMouseButtonDown", P_MAUS)):
        schreiben(graph_neu(b, gn), code)
    eg = BT.get_graph(b, "EventGraph")
    try:
        schreiben(eg, P_EG)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetRueckJa": "KlickJa", "GetRueckNein": "KlickNein", "GetKnopfEinladen": "KlickEinladen"})
    kompilieren(bp)
    unreal.get_default_object(b.generated_class()).set_editor_property("is_focusable", True)
    kompilieren(bp)
    speichern()


# --- Hilfe: Bereiche links, Seite rechts, vor/zurück (S7even 08.11.) ---
H_ZEIGEN = f"""(fn Zeigen ()
  (bind s (Variables|Default|GetSeite))
  (bind b (Utilities|Array|Get(acopy) (Variables|Default|GetSBereich) s))
  (for i (range {len(HILFE_BEREICHE)})
    (bind t (Utilities|Casting|CastToTextBlock :Object (Widget|Panel|GetChildAt ({VH}Bereiche) i))
      (:then
        (if (== i b)
          (Class|Text|SetColorandOpacity :self t :ColorAndOpacity "{sc('#F0CF7A')}")
          (else
            (Class|Text|SetColorandOpacity :self t :ColorAndOpacity "{sc('#C9BFA9')}"))))
      (:CastFailed)))
  (Variables|Default|SetNr 0)
  (Variables|Default|SetAnz 0)
  (for j (range (Utilities|Array|Length (Variables|Default|GetSBereich)))
    (if (== (Utilities|Array|Get(acopy) (Variables|Default|GetSBereich) j) b)
      (Variables|Default|SetAnz (+ (Variables|Default|GetAnz) 1))
      (if (<= j s)
        (Variables|Default|SetNr (+ (Variables|Default|GetNr) 1)))))
  (Widget|SetText(Text) ({VH}STitel) (Utilities|Text|ToText(String) (Utilities|Array|Get(acopy) (Variables|Default|GetTitelliste) s)))
  (Widget|SetText(Text) ({VH}SText) (Utilities|Text|ToText(String) (Utilities|Array|Get(acopy) (Variables|Default|GetTextliste) s)))
  (Widget|SetText(Text) ({VH}SZaehler) (Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append "Seite " (Utilities|String|ToString(Integer) (Variables|Default|GetNr))) " von ") (Utilities|String|ToString(Integer) (Variables|Default|GetAnz))))))"""
H_BLAETTERN = """(fn Blaettern (Richtung)
  (Variables|Default|SetSeite (Math|Integer|Clamp(Integer) (+ (Variables|Default|GetSeite) Richtung) 0 (- (Utilities|Array|Length (Variables|Default|GetSBereich)) 1)))
  (CallFunction|Zeigen))"""
H_BEREICH = """(fn BereichWahl (Ziel)
  (bind z (Math|Integer|Clamp(Integer) Ziel 0 (- (Utilities|Array|Length (Variables|Default|GetSBereich)) 1)))
  (Variables|Default|SetGefunden false)
  (for j (range (Utilities|Array|Length (Variables|Default|GetSBereich)))
    (if (and (not (Variables|Default|GetGefunden)) (== (Utilities|Array|Get(acopy) (Variables|Default|GetSBereich) j) Ziel))
      (Variables|Default|SetSeite j)
      (Variables|Default|SetGefunden true)))
  (CallFunction|Zeigen))"""
H_KEY = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
    (:Back (Widget|RemovefromParent self) {H})
    (:Accept (CallFunction|Blaettern :Richtung 1) {H})
    (:Invalid
      (bind b (Utilities|Array|Get(acopy) (Variables|Default|GetSBereich) (Variables|Default|GetSeite)))
      (switch Utilities|FlowControl|Switch|SwitchonEUINavigation (Input|KeyEvent|GetKeyEventNavigationDirection InKeyEvent)
        (:Left (CallFunction|Blaettern :Richtung -1) {H})
        (:Right (CallFunction|Blaettern :Richtung 1) {H})
        (:Up (CallFunction|BereichWahl :Ziel (- b 1)) {H})
        (:Down (CallFunction|BereichWahl :Ziel (+ b 1)) {H})
        (:Invalid {U})))))"""
H_MAUS = f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (for i (range {len(HILFE_BEREICHE)})
    (if (Widget|IsHovered (Widget|Panel|GetChildAt ({VH}Bereiche) i))
      (CallFunction|BereichWahl :Ziel i)))
  {H})"""
H_EG = f"""(event Custom|KlickVor
  (CallFunction|Blaettern :Richtung 1))

(event Custom|KlickZurueck
  (CallFunction|Blaettern :Richtung -1))

(event Custom|KlickZu
  (Widget|RemovefromParent self))

(event UserInterface|EventConstruct
  (Button|Event|BindEventtoOnClicked :self ({VH}KnopfVor))
  (Button|Event|BindEventtoOnClicked :self ({VH}KnopfZurueck))
  (Button|Event|BindEventtoOnClicked :self ({VH}KnopfZu))
  (Variables|Default|SetSeite 0)
  (CallFunction|Zeigen)
  (Class|WBPAshWindowFrame|Oeffnen :self ({VH}HilfeRahmen))
  (Widget|SetKeyboardFocus self))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (if (not (Widget|HasAnyUserFocusedDescendants self))
    (Widget|SetKeyboardFocus self)))"""

if ABSCHNITT == "s5_hilfe":
    bp = P_HELP
    neues_wbp(bp)
    add(bp, C["Overlay"], "Wurzel")
    ab = add(bp, C["Image"], "Abdunklung", "Wurzel")
    image(ab, brush(tint=lin("#08080A", 0.80)))
    slot(ab, h="FILL", v="FILL")
    gr = add(bp, C["SizeBox"], "Groesse", "Wurzel")
    gr.set_width_override(1100)
    gr.set_height_override(720)
    slot(gr, h="CENTER", v="CENTER")
    fr = add(bp, f"{bp_pfad(P_FRAME)}_C", "HilfeRahmen", "Groesse")
    fr.set_editor_property("Titel", unreal.Text("Hilfe"))
    if not w_(bp, "HilfeInhalt"):
        reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.HilfeRahmen"),
            slotName="Inhalt", widgetClass=ref(C["HorizontalBox"]), widgetName="HilfeInhalt")
    bb = add(bp, C["SizeBox"], "BereichBreite", "HilfeInhalt")
    bb.set_width_override(270)
    be = add(bp, C["VerticalBox"], "Bereiche", "BereichBreite")
    for i, n in enumerate(HILFE_BEREICHE):
        t = add(bp, C["TextBlock"], f"B{i}", "Bereiche")
        text(t, n, font("F_AshCinzel", "Medium", 16, 60), lin("#C9BFA9"), upper=True)
        slot(t, pad=(0, 0, 0, 13))
        vis(t, "VISIBLE")
    li = add(bp, C["Image"], "Trenner", "HilfeInhalt")
    image(li, brush(size=(1, 1)), lin("#C9963E", 0.35))
    slot(li, pad=(10, 0, 26, 0), v="FILL")
    se = add(bp, C["VerticalBox"], "Seite", "HilfeInhalt")
    slot(se, fill=True)
    st = add(bp, C["TextBlock"], "STitel", "Seite")
    text(st, "", font("F_AshCinzel", "Medium", 22, 100), lin("#ECE4D2"), upper=True, shadow=SCHATTEN)
    sz = add(bp, C["TextBlock"], "SZaehler", "Seite")
    text(sz, "", font("F_AshOswald", "Regular", 13, 60), lin("#A9A294"), upper=True)
    slot(sz, pad=(0, 4, 0, 0))
    sx = add(bp, C["TextBlock"], "SText", "Seite")
    text(sx, "", font("F_AshSourceSans", "Regular", 17), lin("#ECE4D2"), wrap=True)
    sx.set_editor_property("line_height_percentage", 1.25)
    slot(sx, pad=(0, 18, 0, 0))
    fu = add(bp, C["Overlay"], "Fueller", "Seite")
    slot(fu, fill=True)
    kn = add(bp, C["HorizontalBox"], "Knoepfe", "Seite")
    slot(kn, h="RIGHT")
    for n, lbl, ts, haupt in (("KnopfZu", "Schliessen", "Esc", False), ("KnopfZurueck", "Zurück", "‹", False), ("KnopfVor", "Weiter", "›", True)):
        slot(knopf(bp, n, "Knoepfe", lbl, ts, haupt), pad=(8, 0, 0, 0))
    for n in ("Bereiche", "STitel", "SZaehler", "SText", "HilfeRahmen", "KnopfVor", "KnopfZurueck", "KnopfZu"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    for n, typ in (("Seite", "int"), ("Nr", "int"), ("Anz", "int"), ("Gefunden", "bool")):
        variable(bp, n, typ)
    b = unreal.load_asset(bp)
    for n, typ in (("SBereich", "int"), ("Titelliste", "string"), ("Textliste", "string")):   # nicht STitel/SText: so heißen die Textfelder
        if n not in BT.list_variables(b):
            BT.add_variable(b, n, typ, container_type=CT.ARRAY)
    leeren(BT.get_graph(b, "EventGraph"))
    for gn, params in (("Zeigen", []), ("Blaettern", [("Richtung", "int", True)]), ("BereichWahl", [("Ziel", "int", True)])):
        graph_neu(b, gn, params)
    BT.compile_blueprint(b, True)
    for gn, code in (("Zeigen", H_ZEIGEN), ("Blaettern", H_BLAETTERN), ("BereichWahl", H_BEREICH)):
        schreiben(BT.get_graph(b, gn), code)
    BT.compile_blueprint(b, True)
    for gn, code in (("OnKeyDown", H_KEY), ("OnMouseButtonDown", H_MAUS)):
        schreiben(graph_neu(b, gn), code)
    eg = BT.get_graph(b, "EventGraph")
    try:
        schreiben(eg, H_EG)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopfVor": "KlickVor", "GetKnopfZurueck": "KlickZurueck", "GetKnopfZu": "KlickZu"})
    kompilieren(bp)
    cdo = unreal.get_default_object(b.generated_class())
    cdo.set_editor_property("is_focusable", True)
    cdo.set_editor_property("SBereich", [s[0] for s in HILFE_SEITEN])
    cdo.set_editor_property("Titelliste", [s[1] for s in HILFE_SEITEN])
    cdo.set_editor_property("Textliste", [s[2] for s in HILFE_SEITEN])
    kompilieren(bp)
    print(TAG, "Seiten", len(unreal.get_default_object(b.generated_class()).get_editor_property("Titelliste")))
    speichern()

# --- W_PauseMenu als Hülle: UMPS-Liste aus, Ash-Pause hinein ---
if ABSCHNITT == "s5_huelle":
    bp = W_PAUSE
    if not w_(bp, "AshPause"):
        kinder = [e[0] for e in baum(bp) if e[2] == "Overlay_26"]
        print(TAG, "Kinder Overlay_26", kinder)
    ap = add(bp, f"{bp_pfad(P_PAUSE)}_C", "AshPause", "Overlay_26", 2)
    slot(ap, h="FILL", v="FILL")
    kinder = [e[0] for e in baum(bp) if e[2] == "Overlay_26"]
    reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.AshPause"),
        newParent=ref(f"{bp_pfad(bp)}:WidgetTree.Overlay_26"), childIndex=3)   # unter SecondaryMenu (UMPS-Einstellungen bis Schritt 6)
    vis(w_(bp, "PrimaryMenu"), "COLLAPSED")
    meine.append(bp)
    kompilieren(bp)
    for e in baum(bp):
        if e[2] == "Overlay_26":
            print(TAG, "Baum", e)
    speichern()

# --- Spielstand-Fenster auch in der Welt: Laden über servertravel, Zurück-Knopf der Lobby nur, wenn es sie gibt ---
if ABSCHNITT == "s5_savewelt":
    b = unreal.load_asset(P_SAVE)
    laden = S_LADEN.replace("""    (Class|WLobbyMenu|StartGame :self (Variables|Default|GetLobby) :Level lv)
    (Widget|RemovefromParent self)))""", """    (Widget|RemovefromParent self)
    (Utilities|IsValid (Variables|Default|GetLobby)
      (:"Is Valid"
        (Class|WLobbyMenu|StartGame :self (Variables|Default|GetLobby) :Level lv))
      (:"Is Not Valid"
        (Development|ExecuteConsoleCommand (Utilities|String|Append (Utilities|String|Append "servertravel " lv) "?listen") (Game|GetPlayerController 0))))))""")
    assert laden != S_LADEN
    eg_neu = S_EG.replace("""(event UserInterface|EventDestruct
  (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self (Variables|Default|GetLobby)) "Collapsed"))""", """(event UserInterface|EventDestruct
  (Utilities|IsValid (Variables|Default|GetLobby)
    (:"Is Valid"
      (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self (Variables|Default|GetLobby)) "Collapsed"))
    (:"Is Not Valid")))""").replace("""  (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self (Variables|Default|GetLobby)) "Collapsed")
""", "").replace("""  (Widget|SetKeyboardFocus self))

(event UserInterface|EventTick""", """  (Widget|SetKeyboardFocus self)
  (Utilities|IsValid (Variables|Default|GetLobby)
    (:"Is Valid"
      (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self (Variables|Default|GetLobby)) "Collapsed"))
    (:"Is Not Valid")))

(event UserInterface|EventTick""")
    assert eg_neu.count("IsValid") == 2
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(graph_neu(b, "Laden"), laden)
    try:
        schreiben(eg, eg_neu)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopfLaden": "KlickLaden", "GetKnopfZurueck": "KlickZurueck", "GetKnopfLoeschen": "KlickLoeschen",
                         "GetFrageJa": "KlickJa", "GetFrageNein": "KlickNein"})
    meine.append(P_SAVE)
    kompilieren(P_SAVE)
    speichern()

if ABSCHNITT == "s5_zustand":   # Zustand wendet Farbe sofort an (gedimmt sichtbar ohne Übergang)
    b = unreal.load_asset(P_ITEM)
    schreiben(graph_neu(b, "Zustand", [("Wahl", "bool", True), ("Dimm", "bool", True)]), ITEM_ZUSTAND)
    meine.append(P_ITEM)
    kompilieren(P_ITEM)
    speichern()


# ===================== Schritt 6: Einstellungen (§17, Seite „Ash Einstellungen“, Fassung „Vollbild wie die Spiel-Fenster“) =====================
P_SROW, P_SET = f"{MENUS}/WBP_AshSettingRow", f"{MENUS}/WBP_AshSettings"
SAV_OPT = "/Game/Ash/Core/Save/SAV_Options"
REITER = ["Spiel", "Anzeige", "Grafik", "Ton", "Steuerung", "Barrierefreiheit", "Über"]
UMPS_SEITE = {2: "/Game/Ash/UI/Lobby/W_Option_Video.W_Option_Video_C", 3: "/Game/Ash/UI/Lobby/W_Option_Audio.W_Option_Audio_C",
              4: "/Game/Ash/UI/Lobby/W_Option_Controlls.W_Option_Controlls_C"}
FOLGT = " Gespeichert; im Spiel wirkt es mit dem HUD-Umbau."
FOV = "|".join(str(x) for x in range(70, 115, 5))
# (Reiter, Schlüssel, Name, Werte, Standard, Erklärung); Schlüssel „#“ = Gruppenkopf
EINST = [
    (0, "#", "Anzeige im Spiel", "", 0, ""),
    (0, "hud", "HUD-Dichte", "Voll|Schlank|Aus", 0, "Wie viel die Anzeige im Spiel zeigt. Schlank blendet Leisten aus, solange sie nichts melden." + FOLGT),
    (0, "lebensanzeige", "Lebensanzeige", "Rauten bei Bedarf|Immer", 0, "Rauten bei Bedarf: das Siegel glimmt erst bei Gefahr. Immer: die Rauten bleiben sichtbar." + FOLGT),
    (0, "kompass", "Kompass", "An|Aus", 0, "Kompass am oberen Rand mit Lager, Mitspielern und Zielen." + FOLGT),
    (0, "zahlen", "Zahlen an den Leisten", "An|Aus", 0, "Zeigt Werte wie 86 / 100 neben Leben und Ausdauer." + FOLGT),
    (0, "schaden", "Schadenszahlen", "Aus|An", 0, "Zahlen über getroffenen Gegnern." + FOLGT),
    (0, "textgroesse", "Textgröße", "Klein|Mittel|Groß", 1, "Größe der Schrift in Fenstern und Anzeigen." + FOLGT),
    (0, "#", "Kamera", "", 0, ""),
    (0, "fov_ich", "Sichtfeld Ich-Sicht", FOV, 4, "Wie weit du in der Ich-Sicht siehst, in Grad." + FOLGT),
    (0, "fov_dritte", "Sichtfeld Dritte Person", FOV, 4, "Wie weit die Kamera hinter der Figur sieht, in Grad." + FOLGT),
    (0, "#", "Spiel", "", 0, ""),
    (0, "untertitel", "Untertitel", "An|Aus", 0, "Untertitel für Stimmen und Gespräche." + FOLGT),
    (0, "hinweise", "Hinweise für Einsteiger", "An|Aus", 0, "Kurze Hinweise beim ersten Mal, z. B. an Stationen." + FOLGT),
    (0, "autosave", "Autospeichern (nur Host)", "Aus|5 min|10 min|20 min", 2, "Wie oft der Gastgeber die Welt zusätzlich sichert. Die Welt speichert ohnehin laufend." + FOLGT),
    (0, "sprache", "Sprache", "Deutsch|English", 0, "Sprache der Oberfläche. Wirkt nach einem Neustart." + FOLGT),
    (1, "#", "Bildschirm", "", 0, ""),
    (1, "fenster", "Fenstermodus", "Vollbild|Fenster|Randloses Fenster", 0, "Vollbild, eigenes Fenster oder randloses Fenster in Bildschirmgröße. Wirkt sofort."),
    (1, "aufloesung", "Auflösung", "1280x720|1600x900|1920x1080|2560x1440|3840x2160", 2, "Bildpunkte des Spiels. Wirkt sofort."),
    (1, "vsync", "VSync", "Aus|An", 0, "Gleicht die Bildrate an den Bildschirm an und verhindert Risse im Bild. Wirkt sofort."),
    (1, "bildrate", "Bildrate", "30|60|120|144|Unbegrenzt", 4, "Höchstzahl der Bilder je Sekunde. Wirkt sofort."),
    (5, "#", "Lesbarkeit", "", 0, ""),
    (5, "textgroesse", "Textgröße", "Klein|Mittel|Groß", 1, "Gleiche Einstellung wie unter Spiel." + FOLGT),
    (5, "untertitelgroesse", "Untertitelgröße", "Klein|Mittel|Groß", 1, "Größe der Untertitel." + FOLGT),
    (5, "#", "Bewegung", "", 0, ""),
    (5, "kameraschwanken", "Kameraschwanken", "An|Reduziert|Aus", 0, "Wie stark die Kamera beim Laufen und bei Treffern wackelt." + FOLGT),
    (5, "farbenblind", "Farbenblind-Modus", "Aus", 0, "Kommt später."),
    (6, "#", "Ash", "", 0, ""),
    (6, "@", "Arbeitstitel · Slice 0.1", "", 0, "S7 Games"),
    (6, "@", "Engine", "", 0, "Unreal Engine 5.8, Epic Games"),
    (6, "#", "Schriften", "", 0, ""),
    (6, "@", "Cinzel", "", 0, "Natanael Gama, SIL Open Font License 1.1"),
    (6, "@", "Oswald", "", 0, "Vernon Adams u. a., SIL Open Font License 1.1"),
    (6, "@", "Source Sans 3", "", 0, "Paul D. Hunt, Adobe, SIL Open Font License 1.1"),
    (6, "#", "Weitere Inhalte", "", 0, ""),
    (6, "@", "Modelle, Klänge und Animationen", "", 0, "Vollständige Liste mit Namensnennungen folgt im Abspann."),
]
VR = "Variables|WBP_AshSettingRow|Get"
VS = "Variables|WBP_AshSettings|Get"
GUS = "(Settings|GetGameUserSettings)"
LOCAL = "(Class|BPIGameInstance|BPIGameInstanceGetLocalSaveObject(Message) (Game|GetGameInstance))"

R_SETZEN = f"""(fn Setzen (NeuKey NeuLabel NeuWerte NeuStd NeuText)
  (Variables|Default|SetKey NeuKey)
  (Variables|Default|SetLabel NeuLabel)
  (Variables|Default|SetStd NeuStd)
  (Variables|Default|SetErklaerung NeuText)
  (Variables|Default|SetWerte (Utilities|String|ParseIntoArray NeuWerte "|" true))
  (bind kopf (Utilities|String|EqualExactly(String) NeuKey "#"))
  (bind info (Utilities|String|EqualExactly(String) NeuKey "@"))
  (Widget|SetText(Text) ({VR}Name) (Utilities|Text|ToText(String) NeuLabel))
  (if kopf
    (Widget|SetVisibility ({VR}Kopf) "HitTestInvisible")
    (Widget|SetVisibility ({VR}Zeile) "Collapsed")
    (Widget|SetText(Text) ({VR}Kopf) (Utilities|Text|ToText(String) NeuLabel))
    (else
      (Widget|SetVisibility ({VR}Kopf) "Collapsed")
      (if info
        (Widget|SetVisibility ({VR}Wert) "Collapsed")
        (Widget|SetText(Text) ({VR}Info) (Utilities|Text|ToText(String) NeuText))
        (Widget|SetVisibility ({VR}Info) "HitTestInvisible")
        (else
          (bind (gespeichert gef) (Utilities|Map|Find (Class|SAVOptions|GetAshWerte {LOCAL}) NeuKey))
          (Variables|Default|SetIndex (select gef gespeichert NeuStd))
          (CallFunction|Anzeigen))))))"""
R_ANZEIGEN = f"""(fn Anzeigen ()
  (bind w (Variables|Default|GetWerte))
  (if (> (Utilities|Array|Length w) 0)
    (Variables|Default|SetIndex (Math|Integer|Clamp(Integer) (Variables|Default|GetIndex) 0 (- (Utilities|Array|Length w) 1)))
    (Widget|SetText(Text) ({VR}WertText) (Utilities|Text|ToText(String) (Utilities|Array|Get(acopy) w (Variables|Default|GetIndex))))))"""
R_AENDERN = f"""(fn Aendern (Schritt)
  (bind n (Utilities|Array|Length (Variables|Default|GetWerte)))
  (if (and (> n 1) (not (Utilities|String|EqualExactly(String) (Variables|Default|GetKey) "#")))
    (bind roh (+ (Variables|Default|GetIndex) Schritt))
    (Variables|Default|SetIndex (select (< roh 0) (- n 1) (select (>= roh n) 0 roh)))
    (CallFunction|Anzeigen)
    (CallFunction|Uebernehmen)))"""
R_UEBERNEHMEN = f"""(fn Uebernehmen ()
  (bind save {LOCAL})
  (Utilities|Map|Add (Class|SAVOptions|GetAshWerte save) (Variables|Default|GetKey) (Variables|Default|GetIndex))
  (Class|BPIGameInstance|BPIGameInstanceRequestLocalSave(Message) (Game|GetGameInstance))
  (bind key (Variables|Default|GetKey))
  (bind i (Variables|Default|GetIndex))
  (bind wert (Utilities|Array|Get(acopy) (Variables|Default|GetWerte) i))
  (if (Utilities|String|EqualExactly(String) key "fenster")
    (if (== i 0)
      (Settings|SetFullscreenMode {GUS} "Fullscreen")
      (elif (== i 1)
        (Settings|SetFullscreenMode {GUS} "Windowed")
        (else
          (Settings|SetFullscreenMode {GUS} "WindowedFullscreen"))))
    (Settings|ApplySettings {GUS} false)
    (Settings|SaveSettings {GUS})
    (elif (Utilities|String|EqualExactly(String) key "aufloesung")
      (bind teile (Utilities|String|ParseIntoArray wert "x" true))
      (Settings|SetScreenResolution {GUS} (Utilities|Struct|MakeIntPoint (Utilities|String|StringToInteger (Utilities|Array|Get(acopy) teile 0)) (Utilities|String|StringToInteger (Utilities|Array|Get(acopy) teile 1))))
      (Settings|ApplySettings {GUS} false)
      (Settings|SaveSettings {GUS})
      (elif (Utilities|String|EqualExactly(String) key "vsync")
        (Settings|SetVSyncEnabled {GUS} (== i 1))
        (Settings|ApplySettings {GUS} false)
        (Settings|SaveSettings {GUS})
        (elif (Utilities|String|EqualExactly(String) key "bildrate")
          (Settings|SetFrameRateLimit {GUS} (select (== i 4) 0.0 (Utilities|String|StringToFloat wert)))
          (Settings|ApplySettings {GUS} false)
          (Settings|SaveSettings {GUS}))))))"""
R_ZUSTAND = """(fn Zustand (Wahl)
  (Variables|Default|SetGewaehlt Wahl))"""
R_EG = f"""(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (bind ziel (select (Variables|Default|GetGewaehlt) 1.0 0.0))
  (if (!= (Variables|Default|GetAlpha) ziel)
    (Variables|Default|SetAlpha (Math|Interpolation|FInterptoConstant (Variables|Default|GetAlpha) ziel InDeltaTime 6.666667))
    (bind a (Variables|Default|GetAlpha))
    (Widget|SetRenderOpacity ({VR}Grund) a)
    (Widget|SetRenderOpacity ({VR}Raute) a)
    (Class|Text|SetColorandOpacity :self ({VR}Name) :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor (Math|Color|Lerp(LinearColor) :A "{lc('#ECE4D2')}" :B "{GOLD_LC}" :Alpha a) :ColorUseRule "UseColor_Specified"))))"""
R_MAUS = f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if (Widget|IsHovered ({VR}Links))
    (CallFunction|Aendern :Schritt -1)
    (else
      (CallFunction|Aendern :Schritt 1)))
  {H})"""


def b_zeilegrund(m):   # §3b Zeile Maus/gewählt: waagerecht #C9963E (24 %) -> (0 %)
    u = mask(m, -1000, 0, node(m, unreal.MaterialExpressionTextureCoordinate, -1200, 0), "r")
    return const3(m, -200, -200, lin("#C9963E")), lerp(m, -400, 100, const(m, -600, 100, 0.24), const(m, -600, 150, 0.0), u)


if ABSCHNITT == "s6_zeile":
    material("M_AshZeileGrund", b_zeilegrund)
    # SAV_Options: Ash-Werte (Schlüssel -> Index) im selben Platz wie die übrigen Einstellungen
    so = unreal.load_asset(SAV_OPT)
    if "AshWerte" not in BT.list_variables(so):
        BT.add_variable(so, "AshWerte", "int", container_type=CT.MAP)
        BT.compile_blueprint(so, True)
    meine.append(SAV_OPT)
    bp = P_SROW
    neues_wbp(bp)
    o = add(bp, C["Overlay"], "Rahmen")
    vis(o, "VISIBLE")
    g = add(bp, C["Image"], "Grund", "Rahmen")
    image(g, brush(res=f"{STYLE}/M_AshZeileGrund"))
    slot(g, h="FILL", v="FILL")
    g.set_editor_property("render_opacity", 0.0)
    vis(g, "HIT_TEST_INVISIBLE")
    ln = add(bp, C["Image"], "Linie", "Rahmen")
    image(ln, brush(size=(1, 1)), lin("#FFFFFF", 0.06))
    slot(ln, h="FILL", v="BOTTOM")
    vis(ln, "HIT_TEST_INVISIBLE")
    kp = add(bp, C["TextBlock"], "Kopf", "Rahmen")
    text(kp, "", font("F_AshOswald", "Regular", 13, 80), lin("#D9A84A"), upper=True)
    slot(kp, pad=(10, 16, 10, 6))
    vis(kp, "COLLAPSED")
    z = add(bp, C["HorizontalBox"], "Zeile", "Rahmen")
    slot(z, pad=(10, 7, 10, 7), h="FILL", v="CENTER")
    vis(z, "SELF_HIT_TEST_INVISIBLE")
    rt = add(bp, C["Image"], "Raute", "Zeile")
    image(rt, brush(size=(7, 7)), HELL)
    slot(rt, pad=(0, 0, 8, 0), v="CENTER")
    drehen(rt, 45.0)
    rt.set_editor_property("render_opacity", 0.0)
    sp = add(bp, C["VerticalBox"], "Texte", "Zeile")
    slot(sp, fill=True, v="CENTER")
    nm = add(bp, C["TextBlock"], "Name", "Texte")
    text(nm, "Einstellung", font("F_AshSourceSans", "Regular", 15), lin("#ECE4D2"))
    inf = add(bp, C["TextBlock"], "Info", "Texte")
    text(inf, "", font("F_AshSourceSans", "Regular", 13), lin("#A9A294"), wrap=True)
    vis(inf, "COLLAPSED")
    wt = add(bp, C["HorizontalBox"], "Wert", "Zeile")
    slot(wt, v="CENTER")
    vis(wt, "VISIBLE")
    l = add(bp, C["TextBlock"], "Links", "Wert")
    text(l, "‹", font("F_AshSourceSans", "Regular", 15), HELL)
    vis(l, "VISIBLE")
    sb = add(bp, C["SizeBox"], "WertBreite", "Wert")
    sb.set_width_override(160)
    wx = add(bp, C["TextBlock"], "WertText", "WertBreite")
    text(wx, "", font("F_AshOswald", "Regular", 15), lin("#ECE4D2"))
    wx.set_editor_property("justification", unreal.TextJustify.CENTER)
    r = add(bp, C["TextBlock"], "Rechts", "Wert")
    text(r, "›", font("F_AshSourceSans", "Regular", 15), HELL)
    vis(r, "VISIBLE")
    for n in ("Grund", "Kopf", "Zeile", "Raute", "Name", "Info", "Wert", "Links", "WertText", "Rechts"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    for n, typ in (("Key", "string"), ("Label", "string"), ("Erklaerung", "string"), ("Index", "int"), ("Std", "int"),
                   ("Gewaehlt", "bool"), ("Alpha", "float")):
        variable(bp, n, typ)
    b = unreal.load_asset(bp)
    if "Werte" not in BT.list_variables(b):
        BT.add_variable(b, "Werte", "string", container_type=CT.ARRAY)
    leeren(BT.get_graph(b, "EventGraph"))
    for gn, params in (("Setzen", [("NeuKey", "string", True), ("NeuLabel", "string", True), ("NeuWerte", "string", True),
                                   ("NeuStd", "int", True), ("NeuText", "string", True)]),
                       ("Anzeigen", []), ("Aendern", [("Schritt", "int", True)]), ("Uebernehmen", []), ("Zustand", [("Wahl", "bool", True)])):
        graph_neu(b, gn, params)
    BT.compile_blueprint(b, True)
    for gn, code in (("Anzeigen", R_ANZEIGEN), ("Uebernehmen", R_UEBERNEHMEN), ("Zustand", R_ZUSTAND), ("Aendern", R_AENDERN), ("Setzen", R_SETZEN)):
        schreiben(BT.get_graph(b, gn), code)
    BT.compile_blueprint(b, True)
    schreiben(graph_neu(b, "OnMouseButtonDown"), R_MAUS)
    schreiben(BT.get_graph(b, "EventGraph"), R_EG)
    meine.append(bp)
    kompilieren(bp)
    kompilieren(SAV_OPT)
    speichern()


S_ROWC = '"/Game/Ash/UI/Menus/WBP_AshSettingRow.WBP_AshSettingRow_C"'


def umps_zweig(t):
    cls = UMPS_SEITE[t]
    k = cls.rsplit(".", 1)[1][:-2].replace("_", "")   # Endung _C abschneiden
    return f"""(bind seite{t} (UserInterface|CreateWidget "{cls}" (Widget|GetOwningPlayer)))
      (Widget|Panel|AddChild ({VS}Seite) seite{t})
      (Variables|Default|SetUmps seite{t})
      (Widget|SetVisibility (Widget|GetParent (Widget|GetParent (Class|{k}|GetDescriptionName :self seite{t}))) "Collapsed")"""


E_REITER = f"""(fn ReiterZeigen (Nr)
  (Variables|Default|SetTab Nr)
  (for i (range {len(REITER)})
    (bind kasten (Utilities|Casting|CastToVerticalBox :Object (Widget|Panel|GetChildAt ({VS}Reiter) i))
      (:then
        (bind t (Utilities|Casting|CastToTextBlock :Object (Widget|Panel|GetChildAt kasten 0))
          (:then
            (if (== i Nr)
              (Class|Text|SetColorandOpacity :self t :ColorAndOpacity "{sc('#F0CF7A')}")
              (else
                (Class|Text|SetColorandOpacity :self t :ColorAndOpacity "{sc('#8D887E')}")))
            (Widget|SetRenderOpacity (Widget|Panel|GetChildAt kasten 1) (select (== i Nr) 1.0 0.0)))
          (:CastFailed)))
      (:CastFailed)))
  (Widget|SetText(Text) (Class|WBPAshWindowFrame|GetTitelText :self ({VS}SeiteRahmen)) (Utilities|Text|ToText(String) (Utilities|Array|Get(acopy) (Variables|Default|GetReiterNamen) Nr)))
  (Widget|Panel|ClearChildren ({VS}Seite))
  (Variables|Default|SetUmps)
  (Variables|Default|SetAuswahl -1)
  (if (== Nr 2)
    {umps_zweig(2)}
    (elif (== Nr 3)
      {umps_zweig(3)}
      (elif (== Nr 4)
        {umps_zweig(4)}
        (else
          (CallFunction|ZeilenBauen :Nr Nr)))))
  (CallFunction|Schritt :Richtung 1))"""
E_ZEILEN = f"""(fn ZeilenBauen (Nr)
  (for j (range (Utilities|Array|Length (Variables|Default|GetDTab)))
    (if (== (Utilities|Array|Get(acopy) (Variables|Default|GetDTab) j) Nr)
      (bind row (UserInterface|CreateWidget {S_ROWC} (Widget|GetOwningPlayer)))
      (Class|WBPAshSettingRow|Setzen :self row :NeuKey (Utilities|Array|Get(acopy) (Variables|Default|GetDKey) j) :NeuLabel (Utilities|Array|Get(acopy) (Variables|Default|GetDLabel) j) :NeuWerte (Utilities|Array|Get(acopy) (Variables|Default|GetDWerte) j) :NeuStd (Utilities|Array|Get(acopy) (Variables|Default|GetDStd) j) :NeuText (Utilities|Array|Get(acopy) (Variables|Default|GetDText) j))
      (Widget|Panel|AddChild ({VS}Seite) row)))
  (if (== Nr 1)
    (bind ui (UserInterface|CreateWidget "/Game/Ash/UI/Lobby/W_Option_UI.W_Option_UI_C" (Widget|GetOwningPlayer)))
    (Widget|Panel|AddChild ({VS}Seite) ui)
    (Variables|Default|SetUmps ui)
    (Widget|SetVisibility (Widget|GetParent (Widget|GetParent (Class|WOptionUI|GetDescriptionName :self ui))) "Collapsed")))"""
E_ZEILE_AT = """(fn ZeileAt (Nr)
  (bind r (Utilities|Casting|CastToWBP_AshSettingRow :Object (Widget|Panel|GetChildAt (Variables|WBP_AshSettings|GetSeite) Nr))
    (:then
      (return r))
    (:CastFailed
      (return))))"""
E_SCHRITT = f"""(fn Schritt (Richtung)
  (bind n (Widget|Panel|GetChildrenCount ({VS}Seite)))
  (Variables|Default|SetGefunden false)
  (for k (range n)
    (bind kand (+ (Variables|Default|GetAuswahl) (* Richtung (+ k 1))))
    (if (and (not (Variables|Default|GetGefunden)) (and (>= kand 0) (< kand n)))
      (bind r (CallFunction|ZeileAt :Nr kand))
      (Utilities|IsValid r
        (:"Is Valid"
          (if (and (not (Utilities|String|EqualExactly(String) (Class|WBPAshSettingRow|GetKey :self r) "#")) (not (Utilities|String|EqualExactly(String) (Class|WBPAshSettingRow|GetKey :self r) "@")))
            (Variables|Default|SetAuswahl kand)
            (Variables|Default|SetGefunden true)))
        (:"Is Not Valid"))))
  (CallFunction|Zeigen))"""
E_ZEIGEN = f"""(fn Zeigen ()
  (for i (range (Widget|Panel|GetChildrenCount ({VS}Seite)))
    (bind r (CallFunction|ZeileAt :Nr i))
    (Utilities|IsValid r
      (:"Is Valid"
        (Class|WBPAshSettingRow|Zustand :self r :Wahl (== i (Variables|Default|GetAuswahl))))
      (:"Is Not Valid")))
  (bind a (CallFunction|ZeileAt :Nr (Variables|Default|GetAuswahl)))
  (Utilities|IsValid a
    (:"Is Valid"
      (Widget|SetText(Text) ({VS}ETitel) (Utilities|Text|ToText(String) (Class|WBPAshSettingRow|GetLabel :self a)))
      (Widget|SetText(Text) ({VS}EText) (Utilities|Text|ToText(String) (Class|WBPAshSettingRow|GetErklaerung :self a)))
      (bind w (Class|WBPAshSettingRow|GetWerte :self a))
      (if (> (Utilities|Array|Length w) 0)
        (Widget|SetText(Text) ({VS}EStd) (Utilities|Text|ToText(String) (Utilities|String|Append "Standard: " (Utilities|Array|Get(acopy) w (Class|WBPAshSettingRow|GetStd :self a)))))
        (else
          (Widget|SetText(Text) ({VS}EStd) ""))))
    (:"Is Not Valid"
      (Widget|SetText(Text) ({VS}ETitel) "")
      (Widget|SetText(Text) ({VS}EText) "Mit der Maus über eine Zeile fahren; ein Klick ändert den Wert.")
      (Widget|SetText(Text) ({VS}EStd) ""))))"""
E_STANDARD = f"""(fn Standard ()
  (for i (range (Widget|Panel|GetChildrenCount ({VS}Seite)))
    (bind r (CallFunction|ZeileAt :Nr i))
    (Utilities|IsValid r
      (:"Is Valid"
        (if (> (Utilities|Array|Length (Class|WBPAshSettingRow|GetWerte :self r)) 0)
          (Class|WBPAshSettingRow|SetIndex :self r :Index (Class|WBPAshSettingRow|GetStd :self r))
          (Class|WBPAshSettingRow|Anzeigen :self r)
          (Class|WBPAshSettingRow|Uebernehmen :self r)))
      (:"Is Not Valid")))
  (CallFunction|Zeigen))"""
E_KEY = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (bind name (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))))
  (if (Utilities|String|EqualExactly(String) name "Q")
    (CallFunction|ReiterZeigen :Nr (select (== (Variables|Default|GetTab) 0) {len(REITER) - 1} (- (Variables|Default|GetTab) 1)))
    {H}
    (elif (Utilities|String|EqualExactly(String) name "E")
      (CallFunction|ReiterZeigen :Nr (select (== (Variables|Default|GetTab) {len(REITER) - 1}) 0 (+ (Variables|Default|GetTab) 1)))
      {H}
      (elif (Utilities|String|EqualExactly(String) name "F")
        (CallFunction|Standard)
        {H}
        (else
          (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
            (:Back (Widget|RemovefromParent self) {H})
            (:Accept
              (bind a (CallFunction|ZeileAt :Nr (Variables|Default|GetAuswahl)))
              (Utilities|IsValid a
                (:"Is Valid" (Class|WBPAshSettingRow|Aendern :self a :Schritt 1) {H})
                (:"Is Not Valid" {H})))
            (:Invalid
              (bind a2 (CallFunction|ZeileAt :Nr (Variables|Default|GetAuswahl)))
              (switch Utilities|FlowControl|Switch|SwitchonEUINavigation (Input|KeyEvent|GetKeyEventNavigationDirection InKeyEvent)
                (:Up (CallFunction|Schritt :Richtung -1) {H})
                (:Down (CallFunction|Schritt :Richtung 1) {H})
                (:Left
                  (Utilities|IsValid a2
                    (:"Is Valid" (Class|WBPAshSettingRow|Aendern :self a2 :Schritt -1) (CallFunction|Zeigen) {H})
                    (:"Is Not Valid" {H})))
                (:Right
                  (Utilities|IsValid a2
                    (:"Is Valid" (Class|WBPAshSettingRow|Aendern :self a2 :Schritt 1) (CallFunction|Zeigen) {H})
                    (:"Is Not Valid" {H})))
                (:Invalid {U})))))))))"""
E_EG = f"""(event Custom|KlickStandard
  (CallFunction|Standard))

(event Custom|KlickZurueck
  (Widget|RemovefromParent self))

(event UserInterface|EventDestruct
  (bind lob (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Lobby/W_LobbyMenu.W_LobbyMenu_C") 0))
  (Utilities|IsValid lob
    (:"Is Valid"
      (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self lob) "Collapsed"))
    (:"Is Not Valid")))

(event UserInterface|EventConstruct
  (Button|Event|BindEventtoOnClicked :self ({VS}KnopfStandard))
  (Button|Event|BindEventtoOnClicked :self ({VS}KnopfZurueck))
  (CallFunction|ReiterZeigen :Nr 0)
  (Class|WBPAshWindowFrame|Oeffnen :self ({VS}SeiteRahmen))
  (Class|WBPAshWindowFrame|Oeffnen :self ({VS}ErklaerRahmen))
  (Widget|SetKeyboardFocus self)
  (bind lob (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Lobby/W_LobbyMenu.W_LobbyMenu_C") 0))
  (Utilities|IsValid lob
    (:"Is Valid"
      (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self lob) "Collapsed"))
    (:"Is Not Valid")))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (bind umps (Variables|Default|GetUmps))
  (if (not (Widget|HasAnyUserFocusedDescendants self))
    (Widget|SetKeyboardFocus self))
  (for i (range (Widget|Panel|GetChildrenCount ({VS}Seite)))
    (if (and (Widget|IsHovered (Widget|Panel|GetChildAt ({VS}Seite) i)) (!= i (Variables|Default|GetAuswahl)))
      (bind r (CallFunction|ZeileAt :Nr i))
      (Utilities|IsValid r
        (:"Is Valid"
          (if (not (or (Utilities|String|EqualExactly(String) (Class|WBPAshSettingRow|GetKey :self r) "#") (Utilities|String|EqualExactly(String) (Class|WBPAshSettingRow|GetKey :self r) "@")))
            (Variables|Default|SetAuswahl i)
            (CallFunction|Zeigen)))
        (:"Is Not Valid"
          (CallFunction|UmpsText))))))"""



def reiter_kasten(bp, i, name):
    v = add(bp, C["VerticalBox"], f"Reiter{i}", "Reiter")
    slot(v, pad=(14 if i else 0, 0, 14, 0), v="CENTER")
    t = add(bp, C["TextBlock"], f"Reiter{i}Text", f"Reiter{i}")
    text(t, name, font("F_AshCinzel", "SemiBold", 16, 120), lin("#8D887E"), upper=True)
    vis(t, "VISIBLE")
    l = add(bp, C["Image"], f"Reiter{i}Linie", f"Reiter{i}")
    image(l, brush(size=(1, 2)), lin("#D9A84A"))
    slot(l, pad=(0, 4, 0, 0), h="FILL")
    l.set_editor_property("render_opacity", 0.0)


if ABSCHNITT == "s6_fenster":
    bp = P_SET
    neues_wbp(bp)
    add(bp, C["Overlay"], "Wurzel")
    ab = add(bp, C["Image"], "Abdunklung", "Wurzel")
    image(ab, brush(tint=lin("#08080A", 0.78)))
    slot(ab, h="FILL", v="FILL")
    ring = add(bp, C["HorizontalBox"], "Ring", "Wurzel")
    slot(ring, pad=(0, 32, 0, 0), h="CENTER", v="TOP")
    tq, _ = taste_box(bp, "RingQ", "Ring", "Q")
    slot(tq, pad=(0, 0, 18, 0), v="CENTER")
    add(bp, C["HorizontalBox"], "Reiter", "Ring")
    for i, n in enumerate(REITER):
        reiter_kasten(bp, i, n)
    te, _ = taste_box(bp, "RingE", "Ring", "E")
    slot(te, pad=(18, 0, 0, 0), v="CENTER")
    sr = add(bp, f"{bp_pfad(P_FRAME)}_C", "SeiteRahmen", "Wurzel")
    slot(sr, pad=(96, 130, 826, 108), h="FILL", v="FILL")      # links 5 % bis 57 %
    sr.set_editor_property("Titel", unreal.Text("Spiel"))
    er = add(bp, f"{bp_pfad(P_FRAME)}_C", "ErklaerRahmen", "Wurzel")
    slot(er, pad=(1133, 130, 96, 108), h="FILL", v="FILL")     # rechts 59 % bis 95 %
    er.set_editor_property("Titel", unreal.Text("Erklärung"))
    for host, inhalt in (("SeiteRahmen", "SeiteInhalt"), ("ErklaerRahmen", "ErklaerInhalt")):
        if not w_(bp, inhalt):
            reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.{host}"),
                slotName="Inhalt", widgetClass=ref(C["VerticalBox"]), widgetName=inhalt)
    sb = add(bp, C["ScrollBox"], "Seite", "SeiteInhalt")
    slot(sb, fill=True, h="FILL")
    et = add(bp, C["TextBlock"], "ETitel", "ErklaerInhalt")
    text(et, "", font("F_AshCinzel", "Medium", 20, 100), lin("#ECE4D2"), upper=True, shadow=SCHATTEN)
    ex = add(bp, C["TextBlock"], "EText", "ErklaerInhalt")
    text(ex, "", font("F_AshSourceSans", "Regular", 15), lin("#ECE4D2"), wrap=True)
    slot(ex, pad=(0, 12, 0, 0))
    es = add(bp, C["TextBlock"], "EStd", "ErklaerInhalt")
    text(es, "", font("F_AshSourceSans", "Regular", 13), lin("#A9A294"))
    slot(es, pad=(0, 12, 0, 0))
    fu = add(bp, C["Overlay"], "Fueller", "ErklaerInhalt")
    slot(fu, fill=True)
    kn = add(bp, C["HorizontalBox"], "Knoepfe", "ErklaerInhalt")
    slot(kn, h="RIGHT")
    slot(knopf(bp, "KnopfStandard", "Knoepfe", "Standardwerte", "F"), pad=(0, 0, 0, 0))
    slot(knopf(bp, "KnopfZurueck", "Knoepfe", "Zurück", "Esc", True), pad=(8, 0, 0, 0))
    for n in ("Reiter", "SeiteRahmen", "ErklaerRahmen", "Seite", "ETitel", "EText", "EStd", "KnopfStandard", "KnopfZurueck"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    for n, typ in (("Tab", "int"), ("Auswahl", "int"), ("Gefunden", "bool")):
        variable(bp, n, typ)
    for k in ("W_Option_Video", "W_Option_Audio", "W_Option_Controlls", "W_Option_UI"):
        unreal.load_asset(f"/Game/Ash/UI/Lobby/{k}")   # damit die DSL ihre Getter und Casts findet
    b = unreal.load_asset(bp)
    for n, typ in (("DTab", "int"), ("DKey", "string"), ("DLabel", "string"), ("DWerte", "string"), ("DStd", "int"), ("DText", "string"),
                   ("ReiterNamen", "string")):
        if n not in BT.list_variables(b):
            BT.add_variable(b, n, typ, container_type=CT.ARRAY)
    if "Umps" not in BT.list_variables(b):
        BT.add_object_variable(b, "Umps", unreal.UserWidget.static_class())
    leeren(BT.get_graph(b, "EventGraph"))
    for gn, params in (("ZeilenBauen", [("Nr", "int", True)]), ("ReiterZeigen", [("Nr", "int", True)]), ("Schritt", [("Richtung", "int", True)]),
                       ("Zeigen", []), ("Standard", []), ("UmpsText", [])):
        graph_neu(b, gn, params)
    gz = graph_neu(b, "ZeileAt", [("Nr", "int", True)])
    try:   # Rückgabe „Zeile“ (schon da -> Fehler, dann bleibt sie)
        BT.add_object_function_param(gz, "Zeile", unreal.load_asset(P_SROW).generated_class(), False)
    except Exception as e:
        print(TAG, "Zeile-Rückgabe", str(e)[-80:])
    BT.compile_blueprint(b, True)
    for gn, code in (("ZeileAt", E_ZEILE_AT), ("ZeilenBauen", E_ZEILEN), ("Zeigen", E_ZEIGEN), ("Standard", E_STANDARD),
                     ("Schritt", E_SCHRITT), ("ReiterZeigen", E_REITER)):
        schreiben(BT.get_graph(b, gn), code)
    # UMPS-Seiten: Beschreibung der Seite in den Erklärkasten spiegeln (Casts verschachtelt, je Klasse eigener Getter)
    def zweig(liste):
        if not liste:
            return ""
        cls = liste[0]
        k = cls.replace("_", "")
        rest = zweig(liste[1:])
        return f"""(bind c{k} (Utilities|Casting|CastTo{cls} :Object u)
      (:then
        (Widget|SetText(Text) ({VS}ETitel) (Widget|GetText(Text) (Class|{k}|GetDescriptionName :self c{k})))
        (Widget|SetText(Text) ({VS}EText) (Widget|GetText(Text) (Class|{k}|GetDescriptionText :self c{k})))
        (Widget|SetText(Text) ({VS}EStd) ""))
      (:CastFailed {rest}))"""
    umps = f"""(fn UmpsText ()
  (bind u (Variables|Default|GetUmps))
  {zweig(["W_Option_Video", "W_Option_Audio", "W_Option_Controlls", "W_Option_UI"])})"""
    schreiben(BT.get_graph(b, "UmpsText"), umps)
    BT.compile_blueprint(b, True)
    schreiben(graph_neu(b, "OnKeyDown"), E_KEY)
    eg = BT.get_graph(b, "EventGraph")
    try:
        schreiben(eg, E_EG)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopfStandard": "KlickStandard", "GetKnopfZurueck": "KlickZurueck"})
    kompilieren(bp)
    cdo = unreal.get_default_object(b.generated_class())
    cdo.set_editor_property("is_focusable", True)
    cdo.set_editor_property("DTab", [e[0] for e in EINST])
    cdo.set_editor_property("DKey", [e[1] for e in EINST])
    cdo.set_editor_property("DLabel", [e[2] for e in EINST])
    cdo.set_editor_property("DWerte", [e[3] for e in EINST])
    cdo.set_editor_property("DStd", [e[4] for e in EINST])
    cdo.set_editor_property("DText", [e[5] for e in EINST])
    cdo.set_editor_property("ReiterNamen", REITER)
    kompilieren(bp)
    print(TAG, "Zeilen", len(unreal.get_default_object(b.generated_class()).get_editor_property("DKey")))
    speichern()

if ABSCHNITT == "s6_umps":   # UMPS-Seiten und -Zeilen in Ash-Optik (§3b WBP_AshSettingRow), Logik bleibt
    for k in ("W_Option_Video", "W_Option_Audio", "W_Option_Controlls", "W_Option_UI"):
        p = f"/Game/Ash/UI/Lobby/{k}"
        unreal.load_asset(p)
        kopf = w_(p, "TextBlock_59")
        if kopf:
            kopf.set_editor_property("font", font("F_AshOswald", "Regular", 13, 80))
            kopf.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=lin("#D9A84A")))
            kopf.set_editor_property("text_transform_policy", unreal.TextTransformPolicy.TO_UPPER)
        for bn in ("Border_103",):
            bo = w_(p, bn)
            if bo:
                bo.set_editor_property("background", brush(tint=lin("#000000", 0.0)))
        meine.append(p)
        kompilieren(p)
    for k in ("W_OptionButton_Video", "W_OptionButton_UI", "W_OptionButton_Controlls"):
        p = f"/Game/Ash/UI/Lobby/{k}"
        unreal.load_asset(p)
        ot = w_(p, "OptionText")
        ot.set_editor_property("font", font("F_AshSourceSans", "Regular", 15))
        ot.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=lin("#ECE4D2")))
        ot.set_editor_property("text_transform_policy", unreal.TextTransformPolicy.NONE)
        for vn in ("Quality_Text", "TextBlock_70"):
            v = w_(p, vn)
            if v:
                v.set_editor_property("font", font("F_AshOswald", "Regular", 15))
                v.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=lin("#ECE4D2")))
        bo = w_(p, "Border_0")
        bo.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#000000", 0.0), outline=(1, lin("#FFFFFF", 0.06))))
        sl = w_(p, "Slider_330")
        if sl:
            sl.set_editor_property("slider_bar_color", lin("#C9963E", 0.45))
            sl.set_editor_property("slider_handle_color", HELL)
        meine.append(p)
        kompilieren(p)
    speichern()

M_EINST = """(fn EinstellungenAuf ()
  (bind w (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshSettings.WBP_AshSettings_C" (Widget|GetOwningPlayer)))
  (bind sl (Widget|AddChildtoOverlay (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)) w))
  (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
  (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill"))"""

if ABSCHNITT == "s6_anbinden":
    # Hauptmenü: Einstellungen -> Ash-Fenster
    b = unreal.load_asset(P_MAIN)
    graph_neu(b, "EinstellungenAuf")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "EinstellungenAuf"), M_EINST)
    alt = "(:4 (Class|WLobbyMenu|OpenOptions :self lob))"
    best = MAIN_BEST.replace("""    (:0
      (if (Variables|Default|GetHatStand)
        (Class|BPIGameInstance|BPIGameInstanceSetServerSaveName(Message) (Game|GetGameInstance) (Variables|Default|GetStandName))
        (Class|WLobbyMenu|StartGame :self lob :Level (Variables|Default|GetStandLevel))))
    (:1 (Class|WLobbyMenu|Start :self lob))
    (:2 (Class|WLobbyMenu|Start :self lob))""", """    (:0 (CallFunction|Weiterspielen))
    (:1 (CallFunction|NeuesSpiel))
    (:2 (CallFunction|LadenAuf))""").replace('(:5 (Widget|SetVisibility (Variables|WBP_AshMainMenu|GetRueckfrage) "Visible"))', "(:5 (CallFunction|RueckAuf))").replace(alt, "(:4 (CallFunction|EinstellungenAuf))")
    assert "EinstellungenAuf" in best and "LadenAuf" in best and "RueckAuf" in best
    schreiben(graph_neu(b, "Bestaetigen"), best)
    meine.append(P_MAIN)
    kompilieren(P_MAIN)
    # Pause: Einstellungen -> Ash-Fenster im eigenen Fenster-Platz
    b = unreal.load_asset(P_PAUSE)
    alt = "(:4 (Class|WPauseMenu|OptionsClick :self pm))"
    assert alt in P_BEST
    auf = '''(bind w4 (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshSettings.WBP_AshSettings_C" (Widget|GetOwningPlayer))) (bind s4 (Widget|AddChildtoOverlay ({V5}Fenster) w4)) (Layout|OverlaySlot|SetHorizontalAlignment s4 "HAlign_Fill") (Layout|OverlaySlot|SetVerticalAlignment s4 "VAlign_Fill")'''.replace("{V5}", V5)
    schreiben(graph_neu(b, "Bestaetigen"), P_BEST.replace(alt, f"(:4 {auf})"))
    meine.append(P_PAUSE)
    kompilieren(P_PAUSE)
    speichern()


# ===================== Schritt 7: Koop (§18, Seite „Ash Koop“) =====================
P_WROW, P_COOP = f"{MENUS}/WBP_AshWorldRow", f"{MENUS}/WBP_AshCoop"
VW = "Variables|WBP_AshWorldRow|Get"
VC = "Variables|WBP_AshCoop|Get"
SBR = "/Script/OnlineSubsystemUtils.BlueprintSessionResult"

W_SETZEN = f"""(fn Setzen (Neu)
  (Variables|Default|SetErgebnis Neu)
  (bind cur (Online|Session|GetCurrentPlayers Neu))
  (bind max (Online|Session|GetMaxPlayers Neu))
  (Widget|SetText(Text) ({VW}Name) (Utilities|Text|ToText(String) (Online|Session|GetServerName Neu)))
  (Widget|SetText(Text) ({VW}Info) (Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append "Spieler " (Utilities|String|ToString(Integer) cur)) " / ") (Utilities|String|ToString(Integer) max)) " · Ping ") (Utilities|String|Append (Utilities|String|ToString(Integer) (Online|Session|GetPinginMs Neu)) " ms"))))
  (if (>= cur max)
    (Widget|SetVisibility ({VW}KnopfBeitreten) "Collapsed")
    (Widget|SetVisibility ({VW}Voll) "HitTestInvisible")
    (Widget|SetRenderOpacity ({VW}Texte) 0.5)))"""
W_EG = f"""(event Custom|KlickBeitreten
  (Class|BPCLobbyComponent|JoinToSession (Class|BFLLobby|GetLobbyComponent (Game|GetPlayerController 0)) (Variables|Default|GetErgebnis)))

(event UserInterface|EventConstruct
  (Button|Event|BindEventtoOnClicked :self ({VW}KnopfBeitreten)))"""

if ABSCHNITT == "s7_zeile":
    bp = P_WROW
    neues_wbp(bp)
    ab = add(bp, C["Border"], "Abstand")
    ab.set_editor_property("background", brush(tint=lin("#000000", 0.0)))
    ab.set_editor_property("padding", unreal.Margin(0, 0, 0, 6))
    r = add(bp, C["Overlay"], "Rahmen", "Abstand")
    g = add(bp, C["Image"], "Grund", "Rahmen")
    image(g, brush(draw="ROUNDED_BOX", tint=lin("#121216", 0.5), outline=(1, lin("#FFFFFF", 0.08))))
    slot(g, h="FILL", v="FILL")
    z = add(bp, C["HorizontalBox"], "Zeile", "Rahmen")
    slot(z, pad=(14, 10, 14, 10), h="FILL", v="CENTER")
    tx = add(bp, C["VerticalBox"], "Texte", "Zeile")
    slot(tx, fill=True, v="CENTER")
    n = add(bp, C["TextBlock"], "Name", "Texte")
    text(n, "Welt", font("F_AshCinzel", "Medium", 17, 60), lin("#ECE4D2"))
    i = add(bp, C["TextBlock"], "Info", "Texte")
    text(i, "", font("F_AshSourceSans", "Regular", 13), lin("#C9C2B4"))
    v = add(bp, C["TextBlock"], "Voll", "Zeile")
    text(v, "voll", font("F_AshOswald", "Regular", 12, 60), lin("#A9A294"), upper=True)
    slot(v, v="CENTER")
    vis(v, "COLLAPSED")
    slot(knopf(bp, "KnopfBeitreten", "Zeile", "Beitreten", "", True), pad=(10, 0, 0, 0), v="CENTER")
    for nm in ("Name", "Info", "Voll", "Texte", "KnopfBeitreten"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{nm}"), bIsVariable=True)
    b = unreal.load_asset(bp)
    if "Ergebnis" not in BT.list_variables(b):
        BT.add_struct_variable(b, "Ergebnis", unreal.load_object(None, SBR))
    leeren(BT.get_graph(b, "EventGraph"))
    gs = graph_neu(b, "Setzen")
    try:
        BT.add_struct_function_param(gs, "Neu", unreal.load_object(None, SBR), True)
    except Exception as e:
        print(TAG, "Neu", str(e)[-60:])
    BT.compile_blueprint(b, True)
    schreiben(gs, W_SETZEN)
    eg = BT.get_graph(b, "EventGraph")
    try:
        schreiben(eg, W_EG)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopfBeitreten": "KlickBeitreten"})
    meine.append(bp)
    kompilieren(bp)
    speichern()

C_TABS = ["Freunde", "Offene Welten", "Code"]
C_REITER = f"""(fn ReiterZeigen (Nr)
  (Variables|Default|SetTab Nr)
  (for i (range 3)
    (bind t (Utilities|Casting|CastToTextBlock :Object (Widget|Panel|GetChildAt ({VC}Reiter) i))
      (:then
        (if (== i Nr)
          (Class|Text|SetColorandOpacity :self t :ColorAndOpacity "{sc('#F0CF7A')}")
          (else
            (Class|Text|SetColorandOpacity :self t :ColorAndOpacity "{sc('#8D887E')}"))))
      (:CastFailed)))
  (Widget|SetVisibility ({VC}TafelFreunde) "Collapsed")
  (Widget|SetVisibility ({VC}TafelWelten) "Collapsed")
  (Widget|SetVisibility ({VC}TafelCode) "Collapsed")
  (if (== Nr 0)
    (Widget|SetVisibility ({VC}TafelFreunde) "SelfHitTestInvisible")
    (elif (== Nr 1)
      (Widget|SetVisibility ({VC}TafelWelten) "SelfHitTestInvisible")
      (else
        (Widget|SetVisibility ({VC}TafelCode) "SelfHitTestInvisible"))))
  (if (== Nr 1)
    (CallFunction|Suchen)))"""
C_SUCHEN = f"""(event Custom|Suchen
  (Widget|Panel|ClearChildren ({VC}Welten))
  (Widget|SetText(Text) ({VC}WeltenInfo) "Suche nach offenen Welten …")
  (Online|AdvancedSessions|FindSessionsAdvanced (Game|GetPlayerController 0) 20 false "AllServers"
    (:OnSuccess
      (bind ergebnisse _results)
      (for r ergebnisse
        (bind row (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshWorldRow.WBP_AshWorldRow_C" (Widget|GetOwningPlayer)))
        (Class|WBPAshWorldRow|Setzen :self row :Neu r)
        (Widget|Panel|AddChild ({VC}Welten) row))
      (Widget|SetText(Text) ({VC}WeltenInfo) (select (> (Utilities|Array|Length ergebnisse) 0) "Offene Welten ohne Passwort. Volle Welten sind gedimmt." "Keine offene Welt gefunden. Mit R neu suchen.")))
    (:OnFailure
      (Widget|SetText(Text) ({VC}WeltenInfo) "Suche nicht möglich (Steam nicht verbunden). Mit R neu versuchen."))))"""
C_START = """(fn Starten ()
  (bind m (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Menus/WBP_AshMainMenu.WBP_AshMainMenu_C") 0))
  (Widget|RemovefromParent self)
  (if (Class|WBPAshMainMenu|GetHatStand :self m)
    (Class|WBPAshMainMenu|Weiterspielen :self m)
    (else
      (Class|WBPAshMainMenu|NeuesSpiel :self m))))"""
C_STAND = """(fn StandWaehlen ()
  (bind w (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshSaveWindow.WBP_AshSaveWindow_C" (Widget|GetOwningPlayer)))
  (Widget|RemovefromParent self)
  (bind lob (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Lobby/W_LobbyMenu.W_LobbyMenu_C") 0))
  (bind sl (Widget|AddChildtoOverlay (Class|WLobbyMenu|GetSecondaryMenu :self lob) w))
  (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
  (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill"))"""
C_EINLADEN = """(fn Einladen ()
  (Online|AdvancedExternalUI|ShowInviteUI (Game|GetPlayerController 0)
    (:OnSuccess)
    (:OnFailure)))"""
C_FREUNDE = """(fn Freunde ()
  (Online|AdvancedExternalUI|ShowFriendsUI (Game|GetPlayerController 0)
    (:OnSuccess)
    (:OnFailure)))"""
C_KEY = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (bind name (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))))
  (if (Utilities|String|EqualExactly(String) name "Q")
    (CallFunction|ReiterZeigen :Nr (select (== (Variables|Default|GetTab) 0) 2 (- (Variables|Default|GetTab) 1)))
    {H}
    (elif (Utilities|String|EqualExactly(String) name "E")
      (CallFunction|ReiterZeigen :Nr (select (== (Variables|Default|GetTab) 2) 0 (+ (Variables|Default|GetTab) 1)))
      {H}
      (elif (Utilities|String|EqualExactly(String) name "R")
        (CallFunction|Suchen)
        {H}
        (elif (Utilities|String|EqualExactly(String) name "Tab")
          (CallFunction|Einladen)
          {H}
          (else
            (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
              (:Back (Widget|RemovefromParent self) {H})
              (:Accept (CallFunction|Starten) {H})
              (:Invalid {U}))))))))"""
C_EG = f"""(event Custom|KlickFreunde
  (CallFunction|Freunde))

(event Custom|KlickAktualisieren
  (CallFunction|Suchen))

(event Custom|KlickEinladen
  (CallFunction|Einladen))

(event Custom|KlickStand
  (CallFunction|StandWaehlen))

(event Custom|KlickStart
  (CallFunction|Starten))

(event Custom|KlickZurueck
  (Widget|RemovefromParent self))

(event UserInterface|EventDestruct
  (bind lob (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Lobby/W_LobbyMenu.W_LobbyMenu_C") 0))
  (Utilities|IsValid lob
    (:"Is Valid"
      (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self lob) "Collapsed"))
    (:"Is Not Valid")))

(event UserInterface|EventConstruct
  (Button|Event|BindEventtoOnClicked :self ({VC}KnopfFreunde))
  (Button|Event|BindEventtoOnClicked :self ({VC}KnopfAktualisieren))
  (Button|Event|BindEventtoOnClicked :self ({VC}KnopfEinladen))
  (Button|Event|BindEventtoOnClicked :self ({VC}KnopfStand))
  (Button|Event|BindEventtoOnClicked :self ({VC}KnopfStart))
  (Button|Event|BindEventtoOnClicked :self ({VC}KnopfZurueck))
  (CallFunction|ReiterZeigen :Nr 0)
  (Class|WBPAshWindowFrame|Oeffnen :self ({VC}BeitretenRahmen))
  (Class|WBPAshWindowFrame|Oeffnen :self ({VC}EigeneRahmen))
  (Widget|SetKeyboardFocus self)
  (bind lob (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Lobby/W_LobbyMenu.W_LobbyMenu_C") 0))
  (Utilities|IsValid lob
    (:"Is Valid"
      (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self lob) "Collapsed"))
    (:"Is Not Valid")))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (if (not (Widget|HasAnyUserFocusedDescendants self))
    (Widget|SetKeyboardFocus self)))"""


def absatz(bp, name, parent, t, groesse=15, farbe="#ECE4D2", pad=(0, 0, 0, 12)):
    w = add(bp, C["TextBlock"], name, parent)
    text(w, t, font("F_AshSourceSans", "Regular", groesse), lin(farbe), wrap=True)
    slot(w, pad=pad)
    return w


if ABSCHNITT == "s7_fenster":
    unreal.load_asset(P_MAIN)
    bp = P_COOP
    neues_wbp(bp)
    add(bp, C["Overlay"], "Wurzel")
    ab = add(bp, C["Image"], "Abdunklung", "Wurzel")
    image(ab, brush(tint=lin("#08080A", 0.55)))
    slot(ab, h="FILL", v="FILL")
    br = add(bp, f"{bp_pfad(P_FRAME)}_C", "BeitretenRahmen", "Wurzel")
    slot(br, pad=(600, 130, 700, 108), h="FILL", v="FILL")
    br.set_editor_property("Titel", unreal.Text("Beitreten"))
    er = add(bp, f"{bp_pfad(P_FRAME)}_C", "EigeneRahmen", "Wurzel")
    slot(er, pad=(1260, 130, 96, 108), h="FILL", v="FILL")
    er.set_editor_property("Titel", unreal.Text("Eigene Welt"))
    for host, inhalt in (("BeitretenRahmen", "BeitretenInhalt"), ("EigeneRahmen", "EigeneInhalt")):
        if not w_(bp, inhalt):
            reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.{host}"),
                slotName="Inhalt", widgetClass=ref(C["VerticalBox"]), widgetName=inhalt)
    # Beitreten: Reiter Freunde · Offene Welten · Code
    rz = add(bp, C["HorizontalBox"], "ReiterZeile", "BeitretenInhalt")
    slot(rz, pad=(0, 0, 0, 14))
    tq, _ = taste_box(bp, "ReiterQ", "ReiterZeile", "Q")
    slot(tq, pad=(0, 0, 12, 0), v="CENTER")
    add(bp, C["HorizontalBox"], "Reiter", "ReiterZeile")
    for i, n in enumerate(C_TABS):
        t = add(bp, C["TextBlock"], f"C{i}", "Reiter")
        text(t, n, font("F_AshCinzel", "SemiBold", 14, 100), lin("#8D887E"), upper=True)
        slot(t, pad=(0 if i == 0 else 18, 0, 0, 0), v="CENTER")
    te, _ = taste_box(bp, "ReiterE", "ReiterZeile", "E")
    slot(te, pad=(12, 0, 0, 0), v="CENTER")
    ta = add(bp, C["Overlay"], "Tafel", "BeitretenInhalt")
    slot(ta, fill=True, h="FILL")
    tf = add(bp, C["VerticalBox"], "TafelFreunde", "Tafel")
    absatz(bp, "FreundeText", "TafelFreunde", "Deine Steam-Freunde siehst du im Steam-Overlay. Spielt jemand Ash, trittst du dort mit „Spiel beitreten“ bei; Einladungen an dich nimmst du dort an.")
    slot(knopf(bp, "KnopfFreunde", "TafelFreunde", "Steam-Freunde öffnen", "", False), h="LEFT")
    tw = add(bp, C["VerticalBox"], "TafelWelten", "Tafel")
    absatz(bp, "WeltenInfo", "TafelWelten", "", 13, "#A9A294")
    sb = add(bp, C["ScrollBox"], "Welten", "TafelWelten")
    slot(sb, fill=True, h="FILL")
    slot(knopf(bp, "KnopfAktualisieren", "TafelWelten", "Aktualisieren", "R", False), pad=(0, 10, 0, 0), h="LEFT")
    tc = add(bp, C["VerticalBox"], "TafelCode", "Tafel")
    absatz(bp, "CodeTitel", "TafelCode", "Mit Einladungscode beitreten")
    cf = add(bp, C["TextBlock"], "CodeFeld", "TafelCode")
    text(cf, "ASH-____-____", font("F_AshOswald", "Regular", 22, 200), lin("#8D887E"))
    slot(cf, pad=(0, 0, 0, 12))
    absatz(bp, "CodeHinweis", "TafelCode", "Codes kommen mit der Steam-Anbindung. Bis dahin: Einladung über Steam.", 13, "#A9A294")
    # Eigene Welt
    absatz(bp, "EigeneText", "EigeneInhalt", "Deine Welt läuft als Steam-Sitzung für bis zu vier Spieler. Freunde treten über Steam bei oder kommen über deine Einladung.")
    absatz(bp, "EigeneStand", "EigeneInhalt", "Start nimmt deinen neuesten Spielstand; ohne Spielstand beginnt eine neue Welt.", 13, "#A9A294")
    slot(knopf(bp, "KnopfStand", "EigeneInhalt", "Spielstand wählen", "", False), pad=(0, 4, 0, 0), h="LEFT")
    fu = add(bp, C["Overlay"], "Fueller", "EigeneInhalt")
    slot(fu, fill=True)
    kn = add(bp, C["HorizontalBox"], "Knoepfe", "EigeneInhalt")
    slot(kn, h="RIGHT")
    knopf(bp, "KnopfZurueck", "Knoepfe", "Zurück", "Esc", False)
    slot(knopf(bp, "KnopfEinladen", "Knoepfe", "Freunde einladen", "Tab", False), pad=(8, 0, 0, 0))
    slot(knopf(bp, "KnopfStart", "Knoepfe", "Start", "Enter", True), pad=(8, 0, 0, 0))
    for n in ("Reiter", "TafelFreunde", "TafelWelten", "TafelCode", "Welten", "WeltenInfo", "BeitretenRahmen", "EigeneRahmen",
              "KnopfFreunde", "KnopfAktualisieren", "KnopfEinladen", "KnopfStand", "KnopfStart", "KnopfZurueck"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    variable(bp, "Tab", "int")
    b = unreal.load_asset(bp)
    leeren(BT.get_graph(b, "EventGraph"))
    if "Suchen" in [g.get_name() for g in BT.list_graphs(b)]:
        unreal.BlueprintEditorLibrary.remove_function_graph(b, "Suchen")   # früherer Versuch als Funktion
    for gn, params in (("ReiterZeigen", [("Nr", "int", True)]), ("Starten", []), ("StandWaehlen", []),
                       ("Einladen", []), ("Freunde", [])):
        graph_neu(b, gn, params)
    BT.compile_blueprint(b, True)
    for gn, code in (("Starten", C_START), ("StandWaehlen", C_STAND), ("Einladen", C_EINLADEN), ("Freunde", C_FREUNDE)):
        schreiben(BT.get_graph(b, gn), code)
    BT.compile_blueprint(b, True)
    eg = BT.get_graph(b, "EventGraph")
    try:   # Suche wartet auf Steam -> als Ereignis im Ereignisgraphen
        schreiben(eg, C_SUCHEN + chr(10) + chr(10) + C_EG)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopfFreunde": "KlickFreunde", "GetKnopfAktualisieren": "KlickAktualisieren", "GetKnopfEinladen": "KlickEinladen",
                         "GetKnopfStand": "KlickStand", "GetKnopfStart": "KlickStart", "GetKnopfZurueck": "KlickZurueck"})
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "ReiterZeigen"), C_REITER)
    schreiben(graph_neu(b, "OnKeyDown"), C_KEY)
    kompilieren(bp)
    unreal.get_default_object(b.generated_class()).set_editor_property("is_focusable", True)
    kompilieren(bp)
    # Hauptmenü: Koop beitreten -> Koop-Fenster
    b = unreal.load_asset(P_MAIN)
    graph_neu(b, "KoopAuf")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "KoopAuf"), M_EINST.replace("EinstellungenAuf", "KoopAuf").replace("WBP_AshSettings.WBP_AshSettings_C", "WBP_AshCoop.WBP_AshCoop_C"))
    best = MAIN_BEST.replace("""    (:0
      (if (Variables|Default|GetHatStand)
        (Class|BPIGameInstance|BPIGameInstanceSetServerSaveName(Message) (Game|GetGameInstance) (Variables|Default|GetStandName))
        (Class|WLobbyMenu|StartGame :self lob :Level (Variables|Default|GetStandLevel))))
    (:1 (Class|WLobbyMenu|Start :self lob))
    (:2 (Class|WLobbyMenu|Start :self lob))""", """    (:0 (CallFunction|Weiterspielen))
    (:1 (CallFunction|NeuesSpiel))
    (:2 (CallFunction|LadenAuf))""").replace('(:5 (Widget|SetVisibility (Variables|WBP_AshMainMenu|GetRueckfrage) "Visible"))', "(:5 (CallFunction|RueckAuf))").replace(
        "(:4 (Class|WLobbyMenu|OpenOptions :self lob))", "(:4 (CallFunction|EinstellungenAuf))").replace(
        "(:3 (Class|WLobbyMenu|OpenServerMenu :self lob))", "(:3 (CallFunction|KoopAuf))")
    assert "KoopAuf" in best and "EinstellungenAuf" in best
    schreiben(graph_neu(b, "Bestaetigen"), best)
    meine.append(P_MAIN)
    kompilieren(P_MAIN)
    speichern()

if ABSCHNITT == "s8_schwarz":   # W_Black: Siegel mittig (Übergang mit Siegel, Plan Schritt 8)
    bp = "/Game/Ash/UI/Lobby/W_Black"
    if not w_(bp, "AshSiegel"):
        if not w_(bp, "AshHuelle"):
            r = reg("WrapWidgets", widgetBlueprint=ref(bp_pfad(bp)), widgets=[ref(f"{bp_pfad(bp)}:WidgetTree.Background")], wrapperClass=ref(C["Overlay"]))
            print(TAG, "Hülle", str(r)[:200])
            hu = [e[0] for e in baum(bp) if e[1] == "Overlay"][0]
            reg("RenameWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{hu}"), newDisplayName="AshHuelle")
        sg = add(bp, C["Image"], "AshSiegel", "AshHuelle")
        image(sg, brush(res=f"{MENUS}/T_AshMenuLogo", size=(96, 96)))
        slot(sg, h="CENTER", v="CENTER")
        vis(sg, "HIT_TEST_INVISIBLE")
        slot(w_(bp, "Background"), h="FILL", v="FILL")
    meine.append(bp)
    kompilieren(bp)
    for e in baum(bp):
        print(TAG, "Baum", e)
    speichern()

if ABSCHNITT == "s9_karte":   # W_Bigmap in Ash-Optik: Pergament-Ton, dunkler Rand, Ash-Zoomzeile, Tasten-Kasten statt englischer Hinweise
    bp = "/Game/Ash/UI/W_Bigmap"
    unreal.load_asset(bp)
    m = w_(bp, "Map")
    m.set_editor_property("color_and_opacity", lin("#E6D3A8"))          # Pergament-Ton über der Kartenfläche
    b60 = w_(bp, "Border_60")
    print(TAG, "Border_60 vorher", b60.get_editor_property("background").export_text()[:160])
    bg = b60.get_editor_property("background")
    bg.set_editor_property("tint_color", unreal.SlateColor(specified_color=lin("#0E0C0B", 0.92)))
    b60.set_editor_property("background", bg)
    b60.set_editor_property("brush_color", lin("#FFFFFF"))
    tz = w_(bp, "TextZoom")
    tz.set_editor_property("font", font("F_AshOswald", "Regular", 15, 80))
    tz.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=HELL))
    vis(w_(bp, "HorizontalBox_0"), "COLLAPSED")
    k = add(bp, C["Border"], "AshTasten", "Overlay_1")
    k.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#0E0C0B", 0.88), outline=(1, KNOPF_RAND)))
    k.set_editor_property("padding", unreal.Margin(14, 10, 14, 10))
    slot(k, pad=(0, 0, 24, 24), h="RIGHT", v="BOTTOM")
    vis(k, "HIT_TEST_INVISIBLE")
    sp = add(bp, C["VerticalBox"], "AshTastenSpalte", "AshTasten")
    for i, (taste, was) in enumerate((("Rad", "Zoomen"), ("Ziehen", "Karte verschieben"), ("Doppelklick", "Marker setzen"), ("M", "Karte schließen"))):
        z = add(bp, C["HorizontalBox"], f"AshTaste{i}", "AshTastenSpalte")
        slot(z, pad=(0, 0 if i == 0 else 6, 0, 0))
        tb, _ = taste_box(bp, f"AshTaste{i}Box", f"AshTaste{i}", taste)
        slot(tb, v="CENTER")
        t = add(bp, C["TextBlock"], f"AshTaste{i}Text", f"AshTaste{i}")
        text(t, was, font("F_AshSourceSans", "Regular", 14), lin("#ECE4D2"))
        slot(t, pad=(10, 0, 0, 0), v="CENTER")
    meine.append(bp)
    kompilieren(bp)
    speichern()

SHOP_TEXTE = {"Remaining Balance {cash}$": "Deine Münzen: {cash}", "CLICK TO SELL": "Klick: verkaufen", "CLICK TO PURCHASE": "Klick: kaufen",
              "+$ {price}": "+{price} Münzen", "$ {price}": "{price} Münzen"}

if ABSCHNITT == "s10_haendler":   # Händler: Ash-Münzen statt $, deutsche Texte, Ash-Schriften (Logik unverändert)
    import re
    for p in ("/Game/Ash/UI/W_Shop", "/Game/Ash/UI/W_Shop_Item"):
        b = unreal.load_asset(p)
        for g in BT.list_graphs(b):
            for ni in BT.get_node_infos(BT.find_nodes(g, "")):
                for pin in ni.input_pins:
                    v = str(getattr(pin, "value", "") or "")
                    m = re.search(r'NSLOCTEXT\("([^"]*)", "([^"]*)", "(.*)"\)$', v)
                    if m and m.group(3) in SHOP_TEXTE:
                        neu = f'NSLOCTEXT("{m.group(1)}", "{m.group(2)}", "{SHOP_TEXTE[m.group(3)]}")'
                        BT.set_pin_value(pin.pin_id, neu)
                        print(TAG, "Text", p.rsplit("/", 1)[1], m.group(3), "->", SHOP_TEXTE[m.group(3)])
        meine.append(p)
    bp = "/Game/Ash/UI/W_Shop"
    for n, t in (("SellText", "Verkaufen"), ("SellText_1", "Kaufen"), ("TextBlock_155", "Händler")):
        w = w_(bp, n)
        w.set_editor_property("text", unreal.Text(t))
        w.set_editor_property("font", font("F_AshCinzel", "Medium", 18 if n != "TextBlock_155" else 24, 120))
        w.set_editor_property("text_transform_policy", unreal.TextTransformPolicy.TO_UPPER)
        w.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=lin("#E6C784")))
    for n in ("SellHeader", "SellHeader_1", "Border_368"):   # farbige Paket-Leisten -> Ash-Dunkel mit Goldrand
        w_(bp, n).set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#0E0C0B", 0.88), outline=(1, KNOPF_RAND)))
        w_(bp, n).set_editor_property("brush_color", lin("#FFFFFF"))
    bal = w_(bp, "Balance")
    bal.set_editor_property("font", font("F_AshOswald", "Regular", 15, 60))
    bal.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=HELL))
    bi = "/Game/Ash/UI/W_Shop_Item"
    unreal.load_asset(bi)
    w_(bi, "ItemName").set_editor_property("font", font("F_AshSourceSans", "Regular", 15))
    tp = w_(bi, "TextPrice")
    tp.set_editor_property("font", font("F_AshOswald", "Regular", 15))
    tp.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=HELL))
    for n in ("TextBlock_194", "TextBlock_274"):
        w_(bi, n).set_editor_property("font", font("F_AshSourceSans", "Regular", 12))
    for p in ("/Game/Ash/UI/W_Shop", "/Game/Ash/UI/W_Shop_Item"):
        kompilieren(p)
    speichern()


# ===================== Nacharbeit Schritt 4: Weltdaten im Spielstand (Tag, Uhrzeit, Spielzeit, Gruppe, Figur, Herkunft) =====================
P_SAVSV = "/Game/Ash/Core/Save/SAV_ServerData"
P_WELT = "/Game/Ash/Core/Components/BPC_AshWeltDaten"
P_SGM = "/Game/Ash/Core/SurvivalGamemode"
WM_C = '"/Game/Ash/World/Actors/BP_WeatherManager.BP_WeatherManager_C"'
UDS_C = '"/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky.Ultra_Dynamic_Sky_C"'
INV_C = '"/Game/Ash/Core/Components/BPC_MasterInventoryComponent.BPC_MasterInventoryComponent_C"'
SV = "Class|SAVServerData|"

# gemeinsame Hilfsfunktionen (je Blueprint eingesetzt, weil die DSL keine BFL-Funktionen findet)
H_ZWEI = """(fn Zwei (Zahl)
  (if (< Zahl 10)
    (return (Utilities|String|Append "0" (Utilities|String|ToString(Integer) Zahl)))
    (else
      (return (Utilities|String|ToString(Integer) Zahl)))))"""
H_UHRTEXT = """(fn UhrText (Uhr)
  (bind h (Math|Float|Truncate (/ Uhr 100.0)))
  (bind m (Math|Float|Truncate (* (- (/ Uhr 100.0) h) 60.0)))
  (bind mm (CallFunction|Zwei :Zahl m))
  (return (Utilities|String|Append (Utilities|String|ToString(Integer) h) (Utilities|String|Append ":" mm))))"""
H_NAME = """(fn AnzeigeName (Roh)
  (bind i (Utilities|String|FindSubstring Roh "-" false true -1))
  (if (and (> i 0) (>= (- (Utilities|String|Len Roh) i) 12))
    (return (Utilities|String|Left Roh i))
    (else
      (return Roh))))"""
HILFS_PARAMS = {"Zwei": [("Zahl", "int", True), ("Text", "string", False)],
                "UhrText": [("Uhr", "float", True), ("Text", "string", False)],
                "AnzeigeName": [("Roh", "string", True), ("Name", "string", False)]}


HELFER = ["Zwei", "UhrText", "AnzeigeName", "SpielerName", "TagLaenge", "OrtName", "StandLaden", "TagUhr", "HerkunftText", "Datum", "Dauer", "StandZeile",
          "Uhrzeit", "UhrSetzen", "Figur", "GruppeText"]


def eigen(code, suf):
    """Hilfsfunktionen je Blueprint eindeutig benennen: die DSL löst CallFunction|Name sonst auf gleichnamige Funktionen
    anderer Blueprints auf (z. B. OrtName aus WBP_AshMainMenu in WBP_AshSaveRow)."""
    import re
    if not suf:
        return code
    for n in HELFER:
        code = re.sub(r"\(fn %s " % n, "(fn %s%s " % (n, suf), code)
        code = re.sub(r"CallFunction\|%s(?=[\s)])" % n, "CallFunction|%s%s" % (n, suf), code)
    return code


def hilfs_fn(b, namen, suf=""):
    for n in namen:
        graph_neu(b, n + suf, HILFS_PARAMS[n])
    BT.compile_blueprint(b, True)
    code = {"Zwei": H_ZWEI, "UhrText": H_UHRTEXT, "AnzeigeName": H_NAME}
    for n in namen:
        schreiben(BT.get_graph(b, n + suf), eigen(code[n], suf))


P5_NAME_W = """(fn SpielerNameW (St)
  (bind roh (PlayerState|GetPlayerName St))
  (bind i (Utilities|String|FindSubstring roh "-" false true -1))
  (if (and (> i 0) (>= (- (Utilities|String|Len roh) i) 12))
    (if (== St (Class|Controller|GetPlayerState :self (Game|GetPlayerController 0)))   ; eigener Spieler (GetPlayerState 0 ist nur der erste Listeneintrag)
      (return (Utilities|Platform|GetPlatformUserName))
      (else
        (return (Utilities|String|Left roh i))))
    (else
      (return roh))))"""
W_TAGLAENGE = f"""(fn TagLaenge ()
  (bind (t tf) (Utilities|Map|Find (Class|SAVOptions|GetAshWerte (Class|BPIGameInstance|BPIGameInstanceGetLocalSaveObject(Message) (Game|GetGameInstance))) "coop_tag"))
  (bind minuten (select tf (* (+ t 1) 30.0) 60.0))
  (bind wm (Actor|GetActorOfClass {WM_C}))
  (Utilities|IsValid wm
    (:"Is Valid"
      (Class|BPWeatherManager|SetDayLength (/ minuten 2.0) :self wm)
      (Class|BPWeatherManager|SetNightLength (/ minuten 2.0) :self wm))
    (:"Is Not Valid"
      (bind uds (Actor|GetActorOfClass {UDS_C}))
      (Utilities|IsValid uds
        (:"Is Valid"
          (Class|UltraDynamicSky|SetDayLength minuten :self uds))
        (:"Is Not Valid")))))"""
W_UHRZEIT = f"""(fn Uhrzeit ()
  (bind wm (Actor|GetActorOfClass {WM_C}))
  (Utilities|IsValid wm
    (:"Is Valid"
      (return (Class|BPWeatherManager|GetCurrentTime :self wm)))
    (:"Is Not Valid"
      (bind uds (Actor|GetActorOfClass {UDS_C}))
      (Utilities|IsValid uds
        (:"Is Valid"
          (return (Class|UltraDynamicSky|GetTimeOfDay :self uds)))
        (:"Is Not Valid"
          (return -1.0))))))"""
W_UHRSETZEN = f"""(fn UhrSetzen (Wert)
  (bind wm (Actor|GetActorOfClass {WM_C}))
  (Utilities|IsValid wm
    (:"Is Valid"
      (Class|BPWeatherManager|SetCurrentTime Wert :self wm))
    (:"Is Not Valid"
      (bind uds (Actor|GetActorOfClass {UDS_C}))
      (Utilities|IsValid uds
        (:"Is Valid"
          (Class|UltraDynamicSky|SetTimeOfDay Wert :self uds))
        (:"Is Not Valid")))))"""
W_GRUPPE = """(fn GruppeText ()
  (Variables|Default|SetText "")
  (bind ps (Class|GameStateBase|GetPlayerArray (Game|GetGameState)))
  (for i (range (Utilities|Array|Length ps))
    (bind n (CallFunction|SpielerName :St (Utilities|Array|Get(acopy) ps i)))
    (if (== i 0)
      (Variables|Default|SetText (Utilities|String|Append n " (Host)"))
      (else
        (Variables|Default|SetText (Utilities|String|Append (Variables|Default|GetText) (Utilities|String|Append ", " n))))))
  (return (Variables|Default|GetText)))"""
W_FIGUR = f"""(fn Figur ()
  (bind n (CallFunction|SpielerName :St (Class|Controller|GetPlayerState :self (Game|GetPlayerController 0))))
  (bind c (Utilities|Casting|CastToThirdPersonCharacter :Object (Game|GetPlayerPawn 0))
    (:then
      (Variables|Default|SetText (Utilities|String|Append n (Utilities|String|Append " · " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round (Class|ThirdPersonCharacter|GetHealth :self c))) " Leben"))))
      (bind inv (Actor|GetComponentbyClass (Game|GetPlayerController 0) {INV_C}))   ; Inventar hängt am Controller
      (Utilities|IsValid inv
        (:"Is Valid"
        (bind w (Math|Float|Round (* (Class|BPCMasterInventoryComponent|GetWeight :self inv) 10.0)))
        (Variables|Default|SetText (Utilities|String|Append (Variables|Default|GetText) (Utilities|String|Append " · " (Utilities|String|Append (Utilities|String|ToString(Integer) (/ w 10)) (Utilities|String|Append "," (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Integer|%(Integer) w 10)) " kg"))))))
        (return (Variables|Default|GetText)))
        (:"Is Not Valid"
          (return (Variables|Default|GetText)))))
    (:CastFailed
      (return n))))"""
W_TAKT = f"""(fn Takt (Dt)
  (bind gm (Utilities|Casting|CastToSurvivalGamemode :Object (Game|GetGameMode))
    (:then
      (bind sv (Class|SurvivalGamemode|BPIServerSaveSystemGetServerSave :self gm))
      (Utilities|IsValid sv
        (:"Is Valid"
        (if (not (Variables|Default|GetBereit))
          (Variables|Default|SetBereit true)
          (CallFunction|TagLaenge)
          (if (< ({SV}GetAshTag :self sv) 1)
            ({SV}SetAshTag :self sv :AshTag 1)
            (else
              (if (>= ({SV}GetAshUhrzeit :self sv) 0.0)
                (CallFunction|UhrSetzen :Wert ({SV}GetAshUhrzeit :self sv)))))
          (bind u0 (CallFunction|Uhrzeit))
          (Variables|Default|SetLetzte u0))
        (bind uhr (CallFunction|Uhrzeit))
        (if (< uhr (- (Variables|Default|GetLetzte) 1200.0))
          ({SV}SetAshTag :self sv :AshTag (+ ({SV}GetAshTag :self sv) 1)))
        (Variables|Default|SetLetzte uhr)
        ({SV}SetAshUhrzeit :self sv :AshUhrzeit uhr)
        ({SV}SetAshSpielzeit :self sv :AshSpielzeit (+ ({SV}GetAshSpielzeit :self sv) Dt))
        (bind gr (CallFunction|GruppeText))
        ({SV}SetAshGruppe :self sv :AshGruppe gr)
        (bind fi (CallFunction|Figur))
        ({SV}SetAshFigur :self sv :AshFigur fi)
        (bind ps (Class|GameStateBase|GetPlayerArray (Game|GetGameState)))
        (for i (range (Utilities|Array|Length ps))
          (bind st (Utilities|Array|Get(acopy) ps i))
          (bind p (PlayerState|GetPawn st))
          (bind n (Utilities|String|Append (Utilities|String|Append (Game|GetCurrentLevelName true) "|") (CallFunction|AnzeigeName :Roh (PlayerState|GetPlayerName st))))   ; je Karte: Testkarte und Welt teilen sich sonst den Standard-Spielstand
          (Utilities|IsValid p
            (:"Is Valid"
              (if (Utilities|Array|ContainsItem (Variables|Default|GetGesetzt) n)
                (Utilities|Map|Add ({SV}GetAshOrte :self sv) n (Transformation|GetActorTransform p))
                (else
                  (Utilities|Array|Add (Variables|Default|GetGesetzt) n)
                  (bind (t gef) (Utilities|Map|Find ({SV}GetAshOrte :self sv) n))
                  (if gef
                    (Transformation|SetActorTransform :self p :NewTransform t)))))
            (:"Is Not Valid"))))
        (:"Is Not Valid")))
    (:CastFailed)))"""
W_EG = """(event EventTick (DeltaSeconds)
  (Variables|Default|SetAkku (+ (Variables|Default|GetAkku) DeltaSeconds))
  (if (>= (Variables|Default|GetAkku) 1.0)
    (CallFunction|Takt :Dt (Variables|Default|GetAkku))
    (Variables|Default|SetAkku 0.0)))"""

if ABSCHNITT == "s4n_daten":
    sv = unreal.load_asset(P_SAVSV)
    for n, t in (("AshTag", "int"), ("AshUhrzeit", "float"), ("AshSpielzeit", "float"), ("AshGruppe", "string"),
                 ("AshFigur", "string"), ("AshHerkunft", "string")):
        if n not in BT.list_variables(sv):
            BT.add_variable(sv, n, t)
    if "AshOrte" not in BT.list_variables(sv):   # Ort je Spieler (Anzeigename -> Transform); UMPS speichert nur den Respawn-Punkt
        BT.add_variable(sv, "AshOrte", "Transform", container_type=CT.MAP)
    meine.append(P_SAVSV)
    kompilieren(P_SAVSV)
    if not eal.does_asset_exist(P_WELT):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.ActorComponent)
        tools.create_asset("BPC_AshWeltDaten", P_WELT.rsplit("/", 1)[0], unreal.Blueprint, f)
    b = unreal.load_asset(P_WELT)
    meine.append(P_WELT)
    for n, t in (("Akku", "float"), ("Letzte", "float"), ("Bereit", "bool"), ("Text", "string")):
        variable(P_WELT, n, t)
    if "Gesetzt" not in BT.list_variables(b):   # Spieler, deren Ort schon zurückgesetzt ist
        BT.add_variable(b, "Gesetzt", "string", container_type=CT.ARRAY)
    if "Takt" in [g.get_name() for g in BT.list_graphs(b)]:
        leeren(BT.get_graph(b, "Takt"))   # alte Aufrufe zuerst weg, sonst scheitert das Kompilieren
    alt = [g.get_name() for g in BT.list_graphs(b)]
    hilfs_fn(b, ["Zwei", "AnzeigeName"], "W")
    if "SpielerNameW" not in [g.get_name() for g in BT.list_graphs(b)]:
        BT.add_function_graph(b, "SpielerNameW")
        BT.add_function_param(BT.get_graph(b, "SpielerNameW"), "Name", "string", False)
        BT.add_object_function_param(BT.get_graph(b, "SpielerNameW"), "St", unreal.PlayerState.static_class(), True)
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "SpielerNameW"), P5_NAME_W)
    for gn, params in (("Uhrzeit", [("Uhr", "float", False)]), ("UhrSetzen", [("Wert", "float", True)]),
                       ("GruppeText", [("Namen", "string", False)]), ("Figur", [("Werte", "string", False)]), ("Takt", [("Dt", "float", True)])):
        graph_neu(b, gn if gn == "Takt" else gn + "W", params)
    BT.compile_blueprint(b, True)
    graph_neu(b, "TagLaengeW")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "TagLaengeW"), eigen(W_TAGLAENGE.replace("(fn TagLaenge ()", "(fn TagLaengeW ()"), "W"))
    for gn, code in (("UhrzeitW", W_UHRZEIT), ("UhrSetzenW", W_UHRSETZEN), ("GruppeTextW", W_GRUPPE), ("FigurW", W_FIGUR), ("Takt", W_TAKT)):
        schreiben(BT.get_graph(b, gn), eigen(code, "W"))
    for n in ("Zwei", "AnzeigeName", "Uhrzeit", "UhrSetzen", "GruppeText", "Figur"):
        if n in alt:
            bel.remove_function_graph(b, n)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, W_EG)
    kompilieren(P_WELT)
    # an den Spielmodus hängen (nur auf dem Server vorhanden)
    sgm = unreal.load_asset(P_SGM)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = sds.k2_gather_subobject_data_for_blueprint(sgm)
    namen = [str(unreal.SubobjectDataBlueprintFunctionLibrary.get_variable_name(sds.k2_find_subobject_data_from_handle(h))) for h in handles]
    if "AshWeltDaten" not in namen:
        p = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=b.generated_class(), blueprint_context=sgm)
        h, fail = sds.add_new_subobject(p)
        print(TAG, "Komponente", fail)
        sds.rename_subobject(h, unreal.Text("AshWeltDaten"))
    meine.append(P_SGM)
    kompilieren(P_SGM)
    speichern()


# ===================== Nacharbeit Schritt 4, Punkt 9: gemeinsamer Knopf-Baustein (§3b Maus: Rand 2 px #F0CF7A, Schein #D9A84A 40 %, Übergang 0,15 s) =====================
# WBP_AshButtonHover sitzt in jedem Ash-Knopf (Button -> Overlay „<Name>Huelle“ -> [Hover, Inhalt]) und blendet Rand und Schein weich ein,
# solange der Knopf unter der Maus liegt oder per Tastatur gewählt ist. So erben alle Fenster, die knopf() benutzen, dasselbe Verhalten.
P_HOVER = f"{MENUS}/WBP_AshButtonHover"
HOVER_EG = """(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (bind knopf (Widget|GetParent (Widget|GetParent self)))
  (bind ziel (select (or (Widget|IsHovered knopf) (Widget|HasKeyboardFocus knopf)) 1.0 0.0))
  (if (!= (Variables|Default|GetAlpha) ziel)
    (Variables|Default|SetAlpha (Math|Interpolation|FInterptoConstant (Variables|Default|GetAlpha) ziel InDeltaTime 6.666667))
    (Widget|SetRenderOpacity (Variables|WBP_AshButtonHover|GetSchein) (Variables|Default|GetAlpha))
    (Widget|SetRenderOpacity (Variables|WBP_AshButtonHover|GetRand) (Variables|Default|GetAlpha))))"""

if ABSCHNITT == "s4n_hover":
    if not eal.does_asset_exist(f"{STYLE}/T_AshKnopfSchein"):
        t = unreal.AssetImportTask()
        for k, v in dict(filename="G:/Game/Tools/u4b_assets/T_AshKnopfSchein.png", destination_path=STYLE,
                         destination_name="T_AshKnopfSchein", automated=True, replace_existing=False, save=False).items():
            t.set_editor_property(k, v)
        tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{STYLE}/T_AshKnopfSchein")
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    meine.append(f"{STYLE}/T_AshKnopfSchein")
    bp = P_HOVER
    neues_wbp(bp)
    o = add(bp, C["Overlay"], "Wurzel")
    vis(o, "HIT_TEST_INVISIBLE")
    s = add(bp, C["Image"], "Schein", "Wurzel")
    sb = brush(res=f"{STYLE}/T_AshKnopfSchein", draw="BOX", tint=lin("#D9A84A", 0.40))
    sb.set_editor_property("margin", unreal.Margin(0.5, 0.5, 0.5, 0.5))
    image(s, sb)
    slot(s, pad=(-16, -16, -16, -16), h="FILL", v="FILL")
    r = add(bp, C["Image"], "Rand", "Wurzel")
    image(r, brush(draw="ROUNDED_BOX", tint=lin("#000000", 0.0), outline=(2, HELL)))
    slot(r, h="FILL", v="FILL")
    for n in ("Schein", "Rand"):
        w_(bp, n).set_editor_property("render_opacity", 0.0)
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    variable(bp, "Alpha", "float")
    b = unreal.load_asset(bp)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, HOVER_EG)
    kompilieren(bp)
    speichern()


def knopf_schein(bp, name):
    """Button <name>: Inhalt in Overlay „<name>Huelle“ packen und WBP_AshButtonHover dazulegen (idempotent).
    Der Maus-Zustand des Buttons selbst bleibt wie normal, Rand und Schein kommen weich aus dem Hover-Baustein."""
    btn = w_(bp, name)
    st = btn.get_editor_property("widget_style")
    st.set_editor_property("hovered", st.get_editor_property("normal"))
    st.set_editor_property("pressed", st.get_editor_property("normal"))
    btn.set_editor_property("widget_style", st)
    if w_(bp, name + "Hover"):
        for e in baum(bp):
            if e[2] == name + "Huelle" and e[0] != name + "Hover" and (e[0].endswith("Inhalt") or e[0].endswith("Text")):
                haupt = "KnopfGold" in str(st.get_editor_property("normal").get_editor_property("resource_object"))
                slot(w_(bp, e[0]), pad=(11, 6 if haupt else 7, 11, 7), h="CENTER", v="CENTER")
        return
    kids = [e for e in baum(bp) if e[2] == name]
    if not kids:
        return
    if kids[0][1] == "Overlay":   # schon eingepackt (abgebrochener Lauf)
        kind = w_(bp, [e[0] for e in baum(bp) if e[2] == kids[0][0]][0])
        pad, ha, va = unreal.Margin(11, 7, 11, 7), unreal.HorizontalAlignment.H_ALIGN_CENTER, unreal.VerticalAlignment.V_ALIGN_CENTER
    else:
        kind = w_(bp, kids[0][0])
        ks = kind.get_editor_property("slot")
        pad, ha, va = ks.get_editor_property("padding"), ks.get_editor_property("horizontal_alignment"), ks.get_editor_property("vertical_alignment")
        reg("WrapWidgets", widgetBlueprint=ref(bp_pfad(bp)), widgets=[ref(f"{bp_pfad(bp)}:WidgetTree.{kids[0][0]}")], wrapperClass=ref(C["Overlay"]))
    hu = [e[0] for e in baum(bp) if e[2] == name][0]
    if hu != name + "Huelle":
        reg("RenameWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{hu}"), newDisplayName=name + "Huelle")
    h = w_(bp, name + "Huelle")
    hs = h.get_editor_property("slot")
    hs.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))
    hs.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    hs.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
    ks = kind.get_editor_property("slot")
    if kind.get_name().endswith("Inhalt") or kind.get_name().endswith("Text"):   # Knopf nach §3b: Innenabstand 7 / 11 px
        haupt = "KnopfGold" in str(st.get_editor_property("normal").get_editor_property("resource_object"))
        pad = unreal.Margin(11, 6 if haupt else 7, 11, 7)
        ha, va = unreal.HorizontalAlignment.H_ALIGN_CENTER, unreal.VerticalAlignment.V_ALIGN_CENTER
    ks.set_editor_property("padding", pad)
    ks.set_editor_property("horizontal_alignment", ha)
    ks.set_editor_property("vertical_alignment", va)
    hv = add(bp, f"{bp_pfad(P_HOVER)}_C", name + "Hover", name + "Huelle", 0)
    slot(hv, pad=(0, 0, 0, 0), h="FILL", v="FILL")
    vis(hv, "HIT_TEST_INVISIBLE")


KNOPF_BPS = [P_MAIN, f"{MENUS}/WBP_AshSaveWindow", f"{MENUS}/WBP_AshPauseMenu", f"{MENUS}/WBP_AshSettings", f"{MENUS}/WBP_AshCoop",
             f"{MENUS}/WBP_AshHelpWindow", f"{MENUS}/WBP_AshWorldRow"]

if ABSCHNITT == "s4n_knoepfe":   # alle vorhandenen Ash-Knöpfe umstellen
    for bp in KNOPF_BPS:
        if not eal.does_asset_exist(bp):
            continue
        namen = [e[0] for e in baum(bp) if e[1] == "Button"]
        for n in namen:
            knopf_schein(bp, n)
        print(TAG, bp.rsplit("/", 1)[1], "Knöpfe", namen)
        meine.append(bp)
        kompilieren(bp)
    speichern()


# ===================== Nacharbeit Schritt 4: Fenster Spielstände nach Vorlage (Zeile, Detail, Datum, Bild, Weiterspielen) =====================
SVC = '"/Game/Ash/Core/Save/SAV_ServerData.SAV_ServerData_C"'


def ap(*x):
    return x[0] if len(x) == 1 else f"(Utilities|String|Append {x[0]} {ap(*x[1:])})"


N_ORT = """(fn OrtName (Level)
  (if (Utilities|String|EqualExactly(String) Level "L_AshWorld")
    (return "Aschtal")
    (elif (Utilities|String|EqualExactly(String) Level "L_AshTests")
      (return "Testgelände")
      (else
        (return "unbekannter Ort")))))"""
N_LADE = f"""(fn StandLaden (Key)
  (bind sv (Utilities|Casting|CastToSAV_ServerData :Object (SaveGame|LoadGameFromSlot Key 0))
    (:then
      (return sv))
    (:CastFailed
      (return (Variables|Default|GetLeerStand)))))"""
N_TAGUHR = f"""(fn TagUhr (Sv Komma)
  (Utilities|IsValid Sv
    (:"Is Not Valid"
      (return ""))
    (:"Is Valid"
      (bind tag ({SV}GetAshTag :self Sv))
      (if (< tag 1)
        (return "")
        (else
          (bind uhr ({SV}GetAshUhrzeit :self Sv))
          (if (< uhr 0.0)
            (return {ap('"Tag "', '(Utilities|String|ToString(Integer) tag)')})
            (else
              (bind ut (CallFunction|UhrText :Uhr uhr))
              (return {ap('"Tag "', '(Utilities|String|ToString(Integer) tag)', '(select Komma ", " " · ")', 'ut')}))))))))"""
N_HERKUNFT = f"""(fn HerkunftText (Sv)
  (Utilities|IsValid Sv
    (:"Is Not Valid"
      (return "Autospeichern"))
    (:"Is Valid"
      (if (Utilities|String|IsEmpty ({SV}GetAshHerkunft :self Sv))
        (return "Autospeichern")
        (else
          (return ({SV}GetAshHerkunft :self Sv)))))))"""
N_DATUM = f"""(fn Datum (Zeit)
  (bind u (Math|DateTime|ToUnixTimestampDouble Zeit))
  (if (< u 1735776000.0)
    (return "–")
    (else
      (bind off (- (Math|DateTime|ToUnixTimestampDouble (Math|DateTime|Now)) (Math|DateTime|ToUnixTimestampDouble (Math|DateTime|UTCNow))))
      (bind lokal (+ u off))
      (bind tag (Math|Float|Floor (/ lokal 86400.0)))
      (bind heute (Math|Float|Floor (/ (+ (Math|DateTime|ToUnixTimestampDouble (Math|DateTime|UTCNow)) off) 86400.0)))
      (bind sek (- lokal (* tag 86400.0)))
      (bind h (Math|Float|Truncate (/ sek 3600.0)))
      (bind mi (CallFunction|Zwei :Zahl (Math|Float|Truncate (/ (- sek (* h 3600.0)) 60.0))))
      (bind uhr {ap('(Utilities|String|ToString(Integer) h)', '":"', 'mi')})
      (if (== tag heute)
        (return {ap('"heute "', 'uhr')})
        (elif (== tag (- heute 1))
          (return {ap('"gestern "', 'uhr')})
          (else
            (bind d (Math|DateTime|FromUnixTimestamp (Math|Float|Truncate lokal)))
            (bind tt (CallFunction|Zwei :Zahl (Math|DateTime|GetDay d)))
            (bind mo (CallFunction|Zwei :Zahl (Math|DateTime|GetMonth d)))
            (return {ap('tt', '"."', 'mo', '"."', '(Utilities|String|ToString(Integer) (Math|DateTime|GetYear d))', '" "', 'uhr')})))))))"""
N_DAUER = f"""(fn Dauer (Sek)
  (if (< Sek 60.0)
    (return "–")
    (else
      (bind h (Math|Float|Truncate (/ Sek 3600.0)))
      (bind m (Math|Float|Truncate (/ (- Sek (* h 3600.0)) 60.0)))
      (if (> h 0)
        (return {ap('(Utilities|String|ToString(Integer) h)', '" h "', '(Utilities|String|ToString(Integer) m)', '" min"')})
        (else
          (return {ap('(Utilities|String|ToString(Integer) m)', '" min"')}))))))"""
# Zeile der Liste: „Tag 3 · 19:40 · Aschtal“ (alte Stände „– · Aschtal“); Hauptmenü: „Weltname · Tag 3, 19:40“
# „New Save Game“ ist die Paket-Standardwelt DefaultServerSave (nur wenn im Editor eine Karte direkt startet): als „Testwelt“ zeigen.
N_ZEILE_ROW = f"""(fn StandZeile (Daten)
  (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData Daten))
  (bind ort (CallFunction|OrtName :Level lv))
  (bind tu (CallFunction|TagUhr :Sv (CallFunction|StandLaden :Key (Variables|Default|GetKey)) :Komma false))
  (if (Utilities|String|IsEmpty tu)
    (return {ap('"– · "', 'ort')})
    (else
      (return {ap('tu', '" · "', 'ort')}))))"""
N_ZEILE_MAIN = f"""(fn StandZeile (Daten)
  (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData Daten))
  (bind ort (CallFunction|OrtName :Level lv))
  (bind tu (CallFunction|TagUhr :Sv (CallFunction|StandLaden :Key (Variables|Default|GetStandName)) :Komma true))
  (if (Utilities|String|IsEmpty tu)
    (return {ap('(select (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) sn) "New Save Game") "Testwelt" (Utilities|String|ToString(Name) sn))', '" · "', 'ort')})
    (else
      (return {ap('(select (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) sn) "New Save Game") "Testwelt" (Utilities|String|ToString(Name) sn))', '" · "', 'tu')}))))"""
N_ROW_SETZEN = f"""(fn Setzen (NeuKey NeuDaten)
  (Variables|Default|SetKey NeuKey)
  (Variables|Default|SetDaten NeuDaten)
  (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData NeuDaten))
  (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetWelt) (Utilities|Text|ToText(String) (select (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) sn) "New Save Game") "Testwelt" (Utilities|String|ToString(Name) sn))))
  (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetInfo) (Utilities|Text|ToText(String) (CallFunction|StandZeile :Daten NeuDaten)))
  (bind he (CallFunction|HerkunftText :Sv (CallFunction|StandLaden :Key NeuKey)))
  (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetHerkunft) (Utilities|Text|ToText(String) he))
  (if (Utilities|String|EqualExactly(String) he "Autospeichern")
    (Class|Text|SetColorandOpacity :self (Variables|WBP_AshSaveRow|GetHerkunft) :ColorAndOpacity "{sc("#A9A294")}")
    (else
      (Class|Text|SetColorandOpacity :self (Variables|WBP_AshSaveRow|GetHerkunft) :ColorAndOpacity "{sc("#F0CF7A")}"))))"""
N_DETAIL = f"""(fn Detail ()
  (bind n (Utilities|Array|Length (Variables|Default|GetKeys)))
  (if (== n 0)
    (Widget|SetVisibility ({V}Leer) "HitTestInvisible")
    (Widget|SetVisibility ({V}DetailDaten) "Hidden")
    (Widget|SetVisibility ({V}KnopfLaden) "Collapsed")
    (Widget|SetVisibility ({V}KnopfLoeschen) "Collapsed")
    (else
      (Widget|SetVisibility ({V}Leer) "Collapsed")
      (Widget|SetVisibility ({V}DetailDaten) "SelfHitTestInvisible")
      (Widget|SetVisibility ({V}KnopfLaden) "Visible")
      (Widget|SetVisibility ({V}KnopfLoeschen) "Visible")
      (bind key (Utilities|Array|Get(acopy) (Variables|Default|GetKeys) (Variables|Default|GetAuswahl)))
      (Variables|Default|SetKey key)
      (bind (d g) (Utilities|Map|Find {GETSAVES} key))
      (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData d))
      (bind sv (CallFunction|StandLaden :Key key))
      (Widget|SetText(Text) ({V}DWelt) (Utilities|Text|ToText(String) (select (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) sn) "New Save Game") "Testwelt" (Utilities|String|ToString(Name) sn))))
      (Widget|SetText(Text) ({V}DZeile) (Utilities|Text|ToText(String) (CallFunction|StandZeile :Daten d)))
      (Widget|SetText(Text) ({V}WGespeichert) (Utilities|Text|ToText(String) {ap('(CallFunction|Datum :Zeit lp)', '" · "', '(CallFunction|HerkunftText :Sv sv)')}))
      (if (Utilities|String|EqualExactly(String) lv "L_AshWorld")
        (Appearance|SetBrushfromTexture :self ({V}Bild) :Texture "/Game/Ash/UI/Menus/T_AshLoad_Wald.T_AshLoad_Wald")
        (else
          (Appearance|SetBrushfromTexture :self ({V}Bild) :Texture "/Game/Ash/UI/Menus/T_AshMenu_Siegelbild.T_AshMenu_Siegelbild")))
      (Utilities|IsValid sv
        (:"Is Valid"
        (Widget|SetText(Text) ({V}WSpielzeit) (Utilities|Text|ToText(String) (CallFunction|Dauer :Sek ({SV}GetAshSpielzeit :self sv))))
        (Widget|SetText(Text) ({V}WGruppe) (Utilities|Text|ToText(String) (select (Utilities|String|IsEmpty ({SV}GetAshGruppe :self sv)) "–" ({SV}GetAshGruppe :self sv))))
        (Widget|SetText(Text) ({V}WFigur) (Utilities|Text|ToText(String) (select (Utilities|String|IsEmpty ({SV}GetAshFigur :self sv)) "–" ({SV}GetAshFigur :self sv))))
        )
        (:"Is Not Valid"
          (Widget|SetText(Text) ({V}WSpielzeit) "–")
          (Widget|SetText(Text) ({V}WGruppe) "–")
          (Widget|SetText(Text) ({V}WFigur) "–"))))))"""
N_PARAMS = {"OrtName": [("Level", "string", True), ("Ort", "string", False)], "StandLaden": [("Key", "string", True)],
            "TagUhr": [("Komma", "bool", True), ("Text", "string", False)], "HerkunftText": [("Text", "string", False)],
            "Datum": [("Text", "string", False)], "Dauer": [("Sek", "float", True), ("Text", "string", False)],
            "StandZeile": [("Zeile", "string", False)]}
N_CODE = {"OrtName": N_ORT, "StandLaden": N_LADE, "TagUhr": N_TAGUHR, "HerkunftText": N_HERKUNFT, "Datum": N_DATUM, "Dauer": N_DAUER}


def stand_fn(b, namen, zeile, suf=""):
    """Hilfsfunktionen für Spielstände in Blueprint b anlegen (Objekt-/Struktur-Parameter von Hand)."""
    svk = unreal.load_asset(P_SAVSV).generated_class()
    if "LeerStand" not in BT.list_variables(b):
        BT.add_object_variable(b, "LeerStand", svk)
    for n in ["Zwei", "UhrText"]:
        graph_neu(b, n + suf, HILFS_PARAMS[n])
    for n in namen + ["StandZeile"]:
        g = graph_neu(b, n + suf, N_PARAMS[n])
        dsl = str(BT.read_graph_dsl(g))
        if n == "StandLaden" and "Sv" not in dsl:
            BT.add_object_function_param(g, "Sv", svk, False)
        if n in ("TagUhr", "HerkunftText") and "Sv" not in dsl:
            BT.add_object_function_param(g, "Sv", svk, True)
        if n == "StandZeile" and "Daten" not in dsl:
            BT.add_struct_function_param(g, "Daten", struct_ssd(), True)
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "Zwei" + suf), eigen(H_ZWEI, suf))
    schreiben(BT.get_graph(b, "UhrText" + suf), eigen(H_UHRTEXT, suf))
    for n in namen:
        schreiben(BT.get_graph(b, n + suf), eigen(N_CODE[n], suf))
    schreiben(BT.get_graph(b, "StandZeile" + suf), eigen(zeile, suf))


def datum_param(b, suf=""):
    g = BT.get_graph(b, "Datum" + suf)
    if "Zeit" not in str(BT.read_graph_dsl(g)):
        BT.add_struct_function_param(g, "Zeit", unreal.DateTime.static_struct(), True)


if ABSCHNITT == "s4n_row":
    bp = P_ROW
    b = unreal.load_asset(bp)
    meine.append(bp)
    alt = [g.get_name() for g in BT.list_graphs(b)]
    leeren(BT.get_graph(b, "Setzen"))
    stand_fn(b, ["OrtName", "StandLaden", "TagUhr", "HerkunftText"], N_ZEILE_ROW, "R")
    schreiben(BT.get_graph(b, "Setzen"), eigen(N_ROW_SETZEN, "R"))
    for n in ("Zwei", "UhrText", "OrtName", "StandLaden", "TagUhr", "HerkunftText", "StandZeile"):
        if n in alt:
            bel.remove_function_graph(b, n)
    kompilieren(bp)
    speichern()

if ABSCHNITT == "s4n_fenster":
    bp = P_SAVE
    b = unreal.load_asset(bp)
    meine.append(bp)
    # Detail: Angelegt und Welt (interner Kartenname) fallen weg, dazu Spielzeit, Gruppe, Figur
    for n in ("WErstellt", "WKarte"):
        if w_(bp, n + "Zeile"):
            reg("RemoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}Zeile"))
    for i, (n, lbl) in enumerate((("WSpielzeit", "Spielzeit"), ("WGruppe", "Gruppe"), ("WFigur", "Figur"))):
        if not w_(bp, n):
            h = add(bp, C["HorizontalBox"], n + "Zeile", "DetailDaten", 4 + i)
            slot(h, pad=(0, 6, 0, 0), h="FILL")
            l = add(bp, C["TextBlock"], n + "Label", n + "Zeile")
            text(l, lbl, font("F_AshSourceSans", "Regular", 13), lin("#A9A294"))
            slot(l, fill=True)
            v = add(bp, C["TextBlock"], n, n + "Zeile")
            text(v, "–", font("F_AshSourceSans", "Regular", 13), lin("#ECE4D2"))
            reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    # Reiter Speichern: Grund für das Grau
    if not w_(bp, "SpeichernGrund"):
        g = add(bp, C["TextBlock"], "SpeichernGrund", "Wurzel")
        text(g, "Speichern nur im Spiel, nur der Host", font("F_AshSourceSans", "Regular", 12), lin("#8D887E"))
        slot(g, pad=(150, 74, 0, 0), h="CENTER", v="TOP")
    w_(bp, "Bild").set_editor_property("background", brush(res=f"{MENUS}/T_AshMenu_Siegelbild"))
    variable(bp, "Key", "string")
    leeren(BT.get_graph(b, "Detail"))   # alte Detail-Knoten zeigen auf entfernte Zeilen
    alt = [g.get_name() for g in BT.list_graphs(b)]
    graph_neu(b, "DatumF", N_PARAMS["Datum"])
    datum_param(b, "F")
    stand_fn(b, ["OrtName", "StandLaden", "TagUhr", "HerkunftText", "Datum", "Dauer"], N_ZEILE_ROW, "F")
    schreiben(BT.get_graph(b, "Detail"), eigen(N_DETAIL.replace("{V}", V).replace("{GETSAVES}", GETSAVES), "F"))
    for n in ("Zwei", "UhrText", "OrtName", "StandLaden", "TagUhr", "HerkunftText", "Datum", "Dauer", "StandZeile"):
        if n in alt:
            bel.remove_function_graph(b, n)
    kompilieren(bp)
    speichern()

if ABSCHNITT == "s4n_main":
    b = unreal.load_asset(P_MAIN)
    meine.append(P_MAIN)
    stand_fn(b, ["OrtName", "StandLaden", "TagUhr"], N_ZEILE_MAIN)
    kompilieren(P_MAIN)
    speichern()


if ABSCHNITT == "s4n_loeschen":   # Löschen entfernt auch die Spielstand-Datei
    b = unreal.load_asset(P_SAVE)
    meine.append(P_SAVE)
    schreiben(BT.get_graph(b, "Loeschen"), S_LOESCHEN.replace("{V}", V))
    kompilieren(P_SAVE)
    speichern()


# ===================== Nacharbeit Schritt 5: Pause (§16) – Namen, Zustand und Lebenslinie, J/K, Speicher-Sperre, Lücke, Host-Zeichen =====================
# Ersetzt in WBP_AshPauseMenu die Graphen Gruppe, Speichern, OnKeyDown und EventGraph aus „s5_pause“.
BED_C = '"/Game/Ash/Buildings/Blueprints/Final/BP_Bed.BP_Bed_C"'
ZONE_C = '"/Game/Ash/World/Actors/BP_Safezone.BP_Safezone_C"'
SGM_C = "Utilities|Casting|CastToSurvivalGamemode"

P5_NAME = """(fn SpielerNameP (St)
  (bind roh (PlayerState|GetPlayerName St))
  (bind i (Utilities|String|FindSubstring roh "-" false true -1))
  (if (and (> i 0) (>= (- (Utilities|String|Len roh) i) 12))
    (if (== St (Class|Controller|GetPlayerState :self (Game|GetPlayerController 0)))   ; eigener Spieler (GetPlayerState 0 ist nur der erste Listeneintrag)
      (return (Utilities|Platform|GetPlatformUserName))
      (else
        (return (Utilities|String|Left roh i))))
    (else
      (return roh))))"""
P5_LAGER = f"""(fn LagerArtP (P Radius)
  (Variables|Default|SetOrtText "")
  (bind betten (Actor|GetAllActorsOfClass {BED_C}))
  (for i (range (Utilities|Array|Length betten))
    (if (< (Transformation|GetDistanceTo :self P :OtherActor (Utilities|Array|Get(acopy) betten i)) Radius)
      (Variables|Default|SetOrtText "Bett")))
  (bind zonen (Actor|GetAllActorsOfClass {ZONE_C}))
  (for j (range (Utilities|Array|Length zonen))
    (if (Collision|IsOverlappingActor :self (Utilities|Array|Get(acopy) zonen j) :Other P)
      (Variables|Default|SetOrtText "Dorf")))
  (return (Variables|Default|GetOrtText)))"""
P5_SPORT = """(fn SpeicherOrtP ()
  (bind p (Game|GetPlayerPawn 0))
  (Utilities|IsValid p
    (:"Is Valid"
      (bind o (CallFunction|LagerArtP :P p :Radius 600.0))
      (return o))
    (:"Is Not Valid"
      (return ""))))"""
P5_ZEILE = """(fn ZeileP (Info Leben St Host)
  (bind p (PlayerState|GetPawn St))
  (Utilities|IsValid p
    (:"Is Valid"
      (bind ort (CallFunction|LagerArtP :P p :Radius 2000.0))
      (bind zu (select (Utilities|String|IsEmpty ort) "unterwegs" "im Lager"))
      (Widget|SetText(Text) Info (Utilities|Text|ToText(String) (select Host (Utilities|String|Append "Host · " zu) zu)))
      (bind c (Utilities|Casting|CastToThirdPersonCharacter :Object p)
        (:then
          (Progress|SetPercent :self Leben :InPercent (/ (Class|ThirdPersonCharacter|GetHealth :self c) 100.0)))
        (:CastFailed)))
    (:"Is Not Valid"
      (Widget|SetText(Text) Info (Utilities|Text|ToText(String) (select Host "Host · im Spiel" "im Spiel"))))))"""
P5_ZULETZT = f"""(fn ZuletztP ()
  (bind name (Class|BPIGameInstance|BPIGameInstanceGetServerSaveName(Message) (Game|GetGameInstance)))
  (bind (d gef) (Utilities|Map|Find (Class|BPIGameInstance|BPIGameInstanceGetSaves(Message) (Game|GetGameInstance)) name))
  (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData d))
  (bind t (CallFunction|DatumP :Zeit lp))
  (return (Utilities|String|Append "zuletzt " (Utilities|String|Replace t "heute " ""))))"""


def p5_gruppe():
    z = [f"""(fn Gruppe ()
  (bind roh (Class|GameStateBase|GetPlayerArray (Game|GetGameState)))
  (bind n (Utilities|Array|Length roh))
  (Variables|Default|SetHostNr 0)
  (for k (range n)
    (if (< (Class|PlayerState|GetPlayerId :self (Utilities|Array|Get(acopy) roh k)) (Class|PlayerState|GetPlayerId :self (Utilities|Array|Get(acopy) roh (Variables|Default|GetHostNr))))
      (Variables|Default|SetHostNr k)))
  (Utilities|Array|Clear (Variables|Default|GetReihe))
  (Utilities|Array|Add (Variables|Default|GetReihe) (Utilities|Array|Get(acopy) roh (Variables|Default|GetHostNr)))
  (for k2 (range n)
    (if (!= k2 (Variables|Default|GetHostNr))
      (Utilities|Array|Add (Variables|Default|GetReihe) (Utilities|Array|Get(acopy) roh k2))))
  (bind ps (Variables|Default|GetReihe))
  (Widget|SetText(Text) ({V5}GruppeKopf) (Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|Append "Gruppe · " (Utilities|String|ToString(Integer) n)) " von 4")))"""]
    for i in range(4):
        z.append(f"""  (if (> n {i})
    (bind st{i} (Utilities|Array|Get(acopy) ps {i}))
    (bind name{i} (CallFunction|SpielerNameP :St st{i}))
    (Widget|SetText(Text) ({V5}G{i}Name) (Utilities|Text|ToText(String) name{i}))
    (Widget|SetText(Text) ({V5}G{i}Kurz) (Utilities|Text|ToText(String) (Utilities|String|GetSubstring name{i} 0 1)))
    (Widget|SetRenderOpacity ({V5}G{i}Zeile) 1.0)
    (Widget|SetVisibility ({V5}G{i}Leben) "HitTestInvisible")
    (CallFunction|ZeileP :Info ({V5}G{i}Info) :Leben ({V5}G{i}Leben) :St st{i} :Host {'true' if i == 0 else 'false'})
    (else
      (Widget|SetText(Text) ({V5}G{i}Name) "Freund einladen")
      (Widget|SetText(Text) ({V5}G{i}Info) "Platz frei")
      (Widget|SetText(Text) ({V5}G{i}Kurz) "+")
      (Widget|SetVisibility ({V5}G{i}Leben) "Collapsed")
      (Widget|SetRenderOpacity ({V5}G{i}Zeile) 0.55)))""")
    return "\n".join(z) + ")"


P5_SPEICHERN = f"""(fn Speichern ()
  (bind ort (CallFunction|SpeicherOrtP))
  (if (not (Utilities|String|IsEmpty ort))
    (bind gm ({SGM_C} :Object (Game|GetGameMode))
      (:then
        (Class|SAVServerData|SetAshHerkunft :self (Class|SurvivalGamemode|BPIServerSaveSystemGetServerSave :self gm) :AshHerkunft ort)
        (bind sys (Actor|GetComponentbyClass (Game|GetGameMode) "/Game/Ash/Core/Components/BPC_ServerSaveSystem.BPC_ServerSaveSystem_C"))
        (Class|BPCServerSaveSystem|ServerSaveDataImmediate :self sys)
        (bind name (Class|BPIGameInstance|BPIGameInstanceGetServerSaveName(Message) (Game|GetGameInstance)))
        (bind (d gef) (Utilities|Map|Find (Class|BPIGameInstance|BPIGameInstanceGetSaves(Message) (Game|GetGameInstance)) name))
        (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData d))
        (Class|BPIGameInstance|BPIGameInstanceCreateModifySave(Message) (Game|GetGameInstance) name (Utilities|Struct|MakeSSaveSelectorData sn (Math|DateTime|UTCNow) ct lv))
        (bind z (CallFunction|ZuletztP))
        (Class|WBPAshMenuItem|ZusatzSetzen :self ({V5}P5) :Neu (Utilities|Text|ToText(String) (Utilities|String|Append "gespeichert · " (Utilities|String|Replace z "zuletzt " "")))))
      (:CastFailed))))"""
_alt = """          (elif (and (Utilities|String|EqualExactly(String) name "M") (not (Widget|IsVisible ({V5}Rueckfrage))))
            (Variables|Default|SetAuswahl 2)""".replace("{V5}", V5)
_neu = """          (elif (and (Utilities|String|EqualExactly(String) name "J") (not (Widget|IsVisible ({V5}Rueckfrage))))
            (Variables|Default|SetAuswahl 1)
            (CallFunction|Bestaetigen)
            {H}
          (elif (and (Utilities|String|EqualExactly(String) name "K") (not (Widget|IsVisible ({V5}Rueckfrage))))
            (Variables|Default|SetAuswahl 3)
            (CallFunction|Bestaetigen)
            {H}
          (elif (and (Utilities|String|EqualExactly(String) name "M") (not (Widget|IsVisible ({V5}Rueckfrage))))
            (Variables|Default|SetAuswahl 2)""".replace("{V5}", V5).replace("{H}", H)
assert _alt in P_KEY, "M-Zweig nicht gefunden"
P5_KEY = P_KEY.replace(_alt, _neu) + "))"   # zwei elif mehr = zwei Ebenen mehr
P5_EG = P_EG.replace("""  (Variables|Default|SetIstHost (Networking|HasAuthority (Game|GetPlayerController 0)))
  (bind gast (not (Variables|Default|GetIstHost)))
  (Utilities|Array|Clear (Variables|Default|GetDimm))
  (for i (range 10)
    (Utilities|Array|Add (Variables|Default|GetDimm) (and gast (or (== i 5) (== i 6)))))
  (if gast
    (Class|WBPAshMenuItem|ZusatzSetzen :self ({V5}P5) :Neu "nur der Host")
    (Class|WBPAshMenuItem|ZusatzSetzen :self ({V5}P6) :Neu "nur der Host"))""".replace("{V5}", V5), f"""  (Variables|Default|SetIstHost (Networking|HasAuthority (Game|GetPlayerController 0)))
  (bind gast (not (Variables|Default|GetIstHost)))
  (bind ort (CallFunction|SpeicherOrtP))
  (bind sperre (and (not gast) (Utilities|String|IsEmpty ort)))
  (Utilities|Array|Clear (Variables|Default|GetDimm))
  (for i (range 10)
    (Utilities|Array|Add (Variables|Default|GetDimm) (or (and gast (or (== i 5) (== i 6))) (and sperre (== i 5)))))
  (if gast
    (Class|WBPAshMenuItem|ZusatzSetzen :self ({V5}P5) :Neu "nur der Host")
    (Class|WBPAshMenuItem|ZusatzSetzen :self ({V5}P6) :Neu "nur der Host")
    (else
      (if sperre
        (Class|WBPAshMenuItem|ZusatzSetzen :self ({V5}P5) :Neu "nur im Bett oder im Dorf")
        (else
          (bind zl (CallFunction|ZuletztP))
          (Class|WBPAshMenuItem|ZusatzSetzen :self ({V5}P5) :Neu (Utilities|Text|ToText(String) zl))))))""")
assert P5_EG != P_EG, "Construct-Stelle nicht gefunden"

if ABSCHNITT == "s5n_pause":
    bp = P_PAUSE
    b = unreal.load_asset(bp)
    meine.append(bp)
    # Tasten an Tagebuch und Fertigkeiten (§16, Fenster-Vorgabe Teil 2: K), Lücke vor Hauptmenü, Abstand zur Gruppe
    w_(bp, "P1").set_editor_property("TasteZeichen", unreal.Text("J"))
    w_(bp, "P3").set_editor_property("TasteZeichen", unreal.Text("K"))
    for i in range(10):   # enger, damit die Gruppe mit vier Plätzen und Einladen-Knopf ins Band passt
        slot(w_(bp, f"P{i}"), pad=(0, 0, 0, 28 if i == 7 else (4 if i < 9 else 0)))
    slot(w_(bp, "GruppeKopf"), pad=(0, 16, 0, 8))
    for i in range(4):
        slot(w_(bp, f"G{i}Zeile"), pad=(0, 0, 0, 4), h="FILL")
    for i in range(4):
        # Host-Zeichen gold direkt hinter dem Namen statt am Bandrand
        if not w_(bp, f"G{i}NameZeile"):
            reg("WrapWidgets", widgetBlueprint=ref(bp_pfad(bp)), widgets=[ref(f"{bp_pfad(bp)}:WidgetTree.G{i}Name")], wrapperClass=ref(C["HorizontalBox"]))
            hu = [e[0] for e in baum(bp) if e[2] == f"G{i}Texte" and e[1] == "HorizontalBox"][0]
            reg("RenameWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{hu}"), newDisplayName=f"G{i}NameZeile")
            reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.G{i}Host"),
                newParent=ref(f"{bp_pfad(bp)}:WidgetTree.G{i}NameZeile"), childIndex=-1)
        slot(w_(bp, f"G{i}Host"), pad=(6, 0, 0, 0), v="CENTER")
        # kleine Lebenslinie unter dem Zustand
        if not w_(bp, f"G{i}Leben"):
            lbx = add(bp, C["SizeBox"], f"G{i}LebenBox", f"G{i}Texte")
            lbx.set_height_override(3)
            lbx.set_width_override(110)
            slot(lbx, pad=(0, 4, 0, 0), h="LEFT")
            lb = add(bp, f"/Script/UMG.ProgressBar", f"G{i}Leben", f"G{i}LebenBox")
            st = lb.get_editor_property("widget_style")
            st.set_editor_property("background_image", brush(draw="BOX", tint=lin("#FFFFFF", 0.10)))
            st.set_editor_property("fill_image", brush(draw="BOX", tint=lin("#FFFFFF")))
            lb.set_editor_property("widget_style", st)
            lb.set_editor_property("fill_color_and_opacity", lin("#B8433A"))
            lb.set_editor_property("percent", 1.0)
            reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.G{i}Leben"), bIsVariable=True)
    variable(bp, "OrtText", "string")
    variable(bp, "HostNr", "int")
    if "Reihe" not in BT.list_variables(b):   # Spieler in Anzeige-Reihenfolge, Host zuerst
        BT.add_object_variable(b, "Reihe", unreal.PlayerState.static_class(), container_type=CT.ARRAY)
    # Hilfsfunktionen (eigene Endung P, siehe eigen())
    for gn, params in (("SpielerNameP", [("Name", "string", False)]), ("LagerArtP", [("Radius", "float", True), ("Art", "string", False)]),
                       ("SpeicherOrtP", [("Art", "string", False)]), ("ZeileP", [("Host", "bool", True)]), ("ZuletztP", [("Text", "string", False)])):
        neu = gn not in [x.get_name() for x in BT.list_graphs(b)]
        g = graph_neu(b, gn, params)
        if neu and gn == "SpielerNameP":
            BT.add_object_function_param(g, "St", unreal.PlayerState.static_class(), True)
        if neu and gn == "LagerArtP":
            BT.add_object_function_param(g, "P", unreal.Actor.static_class(), True)
        if neu and gn == "ZeileP":
            BT.add_object_function_param(g, "Info", unreal.TextBlock.static_class(), True)
            BT.add_object_function_param(g, "Leben", unreal.ProgressBar.static_class(), True)
            BT.add_object_function_param(g, "St", unreal.PlayerState.static_class(), True)
    graph_neu(b, "ZweiP", HILFS_PARAMS["Zwei"])
    graph_neu(b, "DatumP", N_PARAMS["Datum"])
    datum_param(b, "P")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "ZweiP"), eigen(H_ZWEI, "P"))
    schreiben(BT.get_graph(b, "DatumP"), eigen(N_DATUM, "P"))
    for gn, code in (("SpielerNameP", P5_NAME), ("LagerArtP", P5_LAGER), ("SpeicherOrtP", P5_SPORT), ("ZeileP", P5_ZEILE),
                     ("ZuletztP", P5_ZULETZT), ("Gruppe", p5_gruppe()), ("Speichern", P5_SPEICHERN)):
        schreiben(BT.get_graph(b, gn), code)
    schreiben(graph_neu(b, "OnKeyDown"), P5_KEY)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    try:
        schreiben(eg, P5_EG)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetRueckJa": "KlickJa", "GetRueckNein": "KlickNein", "GetKnopfEinladen": "KlickEinladen"})
    kompilieren(bp)
    speichern()


# ===================== Nacharbeit Schritt 5: Tasten J (Tagebuch) und K (Fertigkeiten) im Spiel; Nahbereichs-Chat K -> L =====================
# Der Eingabe-Graph des Controllers wird NICHT per DSL geschrieben (Zurücklesen verliert die Inhalte), nur zwei Knotenpaare dazu.
P_PC = "/Game/Ash/Core/BP_PlayerController"
P_IMC = "/Game/Ash/Core/Input/Player/IMC_Default"
PC_TAGEBUCH = """(fn AshTagebuch ()
  (bind sa (Class|BFLShortcuts|GetSharedActionsComponent self))
  (Class|BPCSharedActions|ToggleMenu sa 0)
  (bind h (Utilities|Casting|CastToW_HUD :Object (PlayerController|Player|BPIGetMainUI(Message) self))
    (:then
      (Class|WInventoryHUD|LoadQuestlog :self (Class|WHUD|GetW_InventoryHUD :self h)))
    (:CastFailed)))"""
PC_FERTIG = PC_TAGEBUCH.replace("AshTagebuch", "AshFertigkeiten").replace("LoadQuestlog", "LoadSkillTree")

if ABSCHNITT == "s5n_tasten":
    b = unreal.load_asset(P_PC)
    for gn, code in (("AshTagebuch", PC_TAGEBUCH), ("AshFertigkeiten", PC_FERTIG)):
        if gn not in [g.get_name() for g in BT.list_graphs(b)]:
            BT.add_function_graph(b, gn)
        g = BT.get_graph(b, gn)
        leeren(g)
        schreiben(g, code)
    ig = BT.get_graph(b, "Input Graph")
    da = {}
    for n in BT.find_nodes(ig, ""):
        if n.get_class().get_name() == "K2Node_InputKey":
            da[str(n.get_editor_property("input_key").get_editor_property("key_name"))] = n
    for taste, fn, y in (("J", "AshTagebuch", 3200), ("K", "AshFertigkeiten", 3400)):
        if taste in da:
            print(TAG, "Taste schon da", taste)
            continue
        ev = BT.create_node(ig, f"Input|KeyboardEvents|{taste}", unreal.IntPoint(-2400, y))
        ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(ig, fn)]
        ruf = BT.create_node(ig, [i for i in ids if i.endswith("|" + fn)][0], unreal.IntPoint(-2000, y))
        ei, ri = BT.get_node_infos([ev, ruf])
        aus = next(p for p in ei.output_pins if str(p.name) == "Pressed")
        ein = next(p for p in ri.input_pins if str(p.name) == "execute")
        BT.connect_pins(aus.pin_id, ein.pin_id)
        print(TAG, "Taste", taste, "->", fn)
    meine.append(P_PC)
    kompilieren(P_PC)
    # Nahbereichs-Chat (Paket) lag auf K; K gehört laut Fenster-Vorgabe Teil 2 den Fertigkeiten -> L (vorläufig, umkehrbar)
    imc = unreal.load_asset(P_IMC)
    dm = imc.get_editor_property("default_key_mappings")
    ms = list(dm.get_editor_property("mappings"))
    for m in ms:
        if m.get_editor_property("action").get_name() == "IA_ProximityChat" and str(m.get_editor_property("key").get_editor_property("key_name")) == "K":
            k = unreal.Key()
            k.set_editor_property("key_name", "L")   # import_text liefert hier einen leeren Namen
            m.set_editor_property("key", k)
            print(TAG, "IA_ProximityChat K -> L")
    dm.set_editor_property("mappings", ms)
    imc.set_editor_property("default_key_mappings", dm)
    meine.append(P_IMC)
    speichern()

if ABSCHNITT == "s5n_launch":   # leerer LaunchURL-Knoten aus 623b49d (Link dreamrise.ai) raus
    b = unreal.load_asset(W_PAUSE)
    for g in BT.list_graphs(b):
        for n, ni in zip(BT.find_nodes(g, ""), BT.get_node_infos(BT.find_nodes(g, ""))):
            if "LaunchURL" in str(ni.type_id):
                BT.delete_node(n)
                print(TAG, "LaunchURL entfernt aus", g.get_name())
    meine.append(W_PAUSE)
    kompilieren(W_PAUSE)
    speichern()


# ===================== Nacharbeit Schritt 5: Hilfe mit einem Bild je Seite (Ash-Symbole) =====================
ICONS = "/Game/Ash/UI/Icons/T_AshIcon_"
HILFE_BILDER = ["Ash_Cloth_Leather_Shoes", "UI_Person", "Weapon_Sword_Steel", "UI_Fackel", "UI_Kat_Alles", "UI_Pin", "Ash_Bandage",
                "UI_Gewicht", "Ash_Build_ChestMedium", "Building_Workbench", "Tool_Mallet", "Ash_Build_Anvil", "UI_Muenze", "UI_Steam"]
assert len(HILFE_BILDER) == len(HILFE_SEITEN)
H_ZEIGEN_N = H_ZEIGEN.replace("""  (Widget|SetText(Text) ({VH}SText)""".replace("{VH}", VH), """  (Appearance|SetBrushfromTexture :self ({VH}SBild) :Texture (Utilities|Array|Get(acopy) (Variables|Default|GetBildliste) s))
  (Widget|SetText(Text) ({VH}SText)""".replace("{VH}", VH))
assert H_ZEIGEN_N != H_ZEIGEN

if ABSCHNITT == "s5n_hilfe":
    bp = P_HELP
    b = unreal.load_asset(bp)
    meine.append(bp)
    if not w_(bp, "SBildKasten"):
        kids = [e[0] for e in baum(bp) if e[2] == "Seite"]
        k = add(bp, C["Border"], "SBildKasten", "Seite", 2)   # nach Titel und Zähler, vor dem Text
        k.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#0A0908", 0.55), outline=(1, lin("#C9963E", 0.32))))
        k.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        k.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
        k.set_editor_property("padding", unreal.Margin(0, 14, 0, 14))
        slot(k, pad=(0, 16, 0, 0), h="FILL")
        sb = add(bp, C["SizeBox"], "SBildGroesse", "SBildKasten")
        sb.set_width_override(150)
        sb.set_height_override(150)
    if w_(bp, "SBild") and w_(bp, "SBild").get_class().get_name() == "Image":   # Border statt Image: der DSL-Knoten SetBrushfromTexture ist der Border-Knoten
        reg("RemoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.SBild"))
    if not w_(bp, "SBild"):
        im = add(bp, C["Border"], "SBild", "SBildGroesse")
        im.set_editor_property("background", brush(res=ICONS + HILFE_BILDER[0]))
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.SBild"), bIsVariable=True)
    if "Bildliste" not in BT.list_variables(b):
        BT.add_object_variable(b, "Bildliste", unreal.Texture2D.static_class(), container_type=CT.ARRAY)
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "Zeigen"), H_ZEIGEN_N)
    kompilieren(bp)
    cdo = unreal.get_default_object(b.generated_class())
    cdo.set_editor_property("Bildliste", [unreal.load_asset(ICONS + n) for n in HILFE_BILDER])
    kompilieren(bp)
    print(TAG, "Bilder", len(unreal.get_default_object(b.generated_class()).get_editor_property("Bildliste")))
    speichern()


# ===================== Nacharbeit Schritt 6: Einstellungen ganz in Ash-Zeilen (§17), Werte wirken, Über mit Namensnennungen =====================
# Schlüssel-Vorsilben: „g:“ Grafik über GameUserSettings, „l:“ Lumen (Konsolenbefehle), „c%:/cf:/cs:“ Paket-Map ControlSettings
# (Prozent / Grad / Empfindlichkeit, Schlüssel = Enum-Name aus E_Control_Settings), „u:“ Paket-Map UISettings (An/Aus),
# „k:“ Kamerawackeln (Kamera-Modifier). Ohne Vorsilbe wie bisher nur in SAV_Options.AshWerte.
PROZENT = "|".join(f"{p} %" for p in range(0, 101, 5))
QUALI = "Niedrig|Mittel|Hoch|Episch"
EMPF = "|".join(str(x) for x in range(1, 11))
GRAFIK = [("ViewDistance", "Sichtweite", "Wie weit Dinge und Schatten in der Ferne gezeichnet werden."),
          ("AntiAliasing", "Kantenglättung", "Glättet treppige Kanten."),
          ("PostProcessing", "Nachbearbeitung", "Bildeffekte wie Unschärfe, Leuchten und Farbstimmung."),
          ("Shadow", "Schatten", "Schärfe und Reichweite der Schatten."),
          ("Texture", "Texturen", "Schärfe der Oberflächen. Höher braucht mehr Grafikspeicher."),
          ("VisualEffect", "Effekte", "Feuer, Funken, Staub und andere Teilchen."),
          ("Foliage", "Vegetation", "Dichte und Reichweite von Gras und Büschen."),
          ("Shading", "Schattierung", "Genauigkeit von Licht auf Oberflächen.")]
STEUER_TASTEN = [("Laufen", "W A S D"), ("Springen", "Leertaste"), ("Sprinten", "Shift"), ("Ducken", "Strg oder C"),
                 ("Benutzen", "E"), ("Rucksack", "Tab"), ("Karte", "M"), ("Tagebuch", "J"), ("Fertigkeiten", "K"),
                 ("Pause", "P"), ("Nahbereichs-Chat", "L")]
CCBY = [   # nur, was in H:\ASH liegt (Content/Vendor/Sketchfab, geprüft 08.11.); Lager-Inhalte kommen dazu, sobald sie umziehen
        ("Bow & Arrow", "Froggreen"), ("Cool Bow", "Incg5764"), ("Medieval water Bag", "Sizu"), ("Primal hunter", "minghau")]
SOFORT = " Wirkt nach Apply."   # ed62 14.11.: Änderungen gelten erst nach dem Knopf Apply (Übernehmen)
EINST_N = [
    (0, "#", "Anzeige im Spiel", "", 0, ""),
] + [e[:5] + (e[5].replace(FOLGT, SOFORT),) for e in EINST if e[0] == 0 and e[1] in ("kompass", "zahlen")] + [   # ed62: hud, lebensanzeige, schaden, textgroesse ohne Gegenstück im HUD, bis zum HUD-Umbau aus der Liste
    (0, "#", "Kamera", "", 0, ""),
    (0, "cf:NewEnumerator11", "Sichtfeld Ich-Sicht", FOV, 4, "Wie weit du in der Ich-Sicht siehst, in Grad." + SOFORT),
    (0, "cf:NewEnumerator12", "Sichtfeld Dritte Person", FOV, 4, "Wie weit die Kamera hinter der Figur sieht, in Grad." + SOFORT),
    (0, "#", "Spiel", "", 0, ""),
    (0, "u:NewEnumerator11", "Untertitel", "An|Aus", 0, "Untertitel für Stimmen und Gespräche."),
] + [
    (0, "s:sprache", "Sprache", "English|Deutsch", 0, "Sprache der Oberfläche." + SOFORT),   # Leitung 09.11.: Englisch Quelle, Deutsch Übersetzung
    (1, "#", "Bildschirm", "", 0, ""),
] + [e[:5] + (e[5].replace(" Wirkt sofort.", SOFORT),) for e in EINST if e[0] == 1 and e[1] != "#"] + [
    (1, "#", "Oberfläche", "", 0, ""),
    (1, "u:NewEnumerator0", "Minikarte", "An|Aus", 0, "Kleine Karte am Bildschirmrand."),
    (1, "u:NewEnumerator1", "Chat", "An|Aus", 0, "Textchat im Spiel."),
    (1, "u:NewEnumerator9", "Bildrate anzeigen", "Aus|An", 0, "Zeigt die Bilder je Sekunde in einer Ecke."),
    (2, "#", "Qualität", "", 0, ""),
] + [(2, f"g:{k}", n, QUALI, 3, t + SOFORT) for k, n, t in GRAFIK] + [
    (2, "#", "Beleuchtung", "", 0, ""),
    (2, "l:lumen", "Globale Beleuchtung (Lumen)", "An|Aus", 0, "Licht, das von Wänden und Boden zurückstrahlt. Aus spart viel Leistung, Innenräume werden dunkler." + SOFORT),
    (3, "#", "Lautstärke", "", 0, ""),
    (3, "c%:NewEnumerator9", "Gesamt", PROZENT, 15, "Lautstärke aller Klänge." + SOFORT),
    (3, "c%:NewEnumerator13", "Musik", PROZENT, 20, "Lautstärke der Musik." + SOFORT),
    (3, "c%:NewEnumerator14", "Welt", PROZENT, 20, "Wind, Tiere, Wasser und andere Klänge der Welt." + SOFORT),
    (3, "c%:NewEnumerator15", "Effekte", PROZENT, 20, "Schläge, Schritte, Werkzeuge." + SOFORT),
    (3, "c%:NewEnumerator17", "Stimmen", PROZENT, 20, "Gesprochene Texte." + SOFORT),
    (3, "c%:NewEnumerator16", "Nahbereichs-Chat", PROZENT, 20, "Sprache der Mitspieler in deiner Nähe." + SOFORT),
    (4, "#", "Maus", "", 0, ""),
    (4, "cs:NewEnumerator0", "Mausempfindlichkeit", EMPF, 4, "Wie schnell sich die Kamera mit der Maus dreht." + SOFORT),
    (4, "cs:NewEnumerator1", "Empfindlichkeit beim Zielen", EMPF, 4, "Wie schnell sich die Kamera beim Zielen dreht." + SOFORT),
    (4, "#", "Tasten", "", 0, ""),
] + [(4, "@", n, "", 0, t) for n, t in STEUER_TASTEN] + [
    (5, "#", "Bewegung", "", 0, ""),
    (5, "k:wackeln", "Kamerawackeln", "An|Aus", 0, "Wackeln der Kamera bei Treffern, Sprüngen und Landungen." + SOFORT),
    (6, "#", "Ash", "", 0, ""),
    (6, "@", "Arbeitstitel · Slice 0.1", "", 0, "S7 Games"),
    (6, "@", "Engine", "", 0, "Unreal Engine 5.8, Epic Games"),
    (6, "#", "Schriften", "", 0, ""),
    (6, "@", "Cinzel", "", 0, "Natanael Gama · SIL Open Font License 1.1"),
    (6, "@", "Oswald", "", 0, "Vernon Adams u. a. · SIL Open Font License 1.1"),
    (6, "@", "Source Sans 3", "", 0, "Paul D. Hunt, Adobe · SIL Open Font License 1.1"),
    (6, "#", "Namensnennungen (CC BY 4.0)", "", 0, ""),
] + [(6, "@", t, "", 0, f"{a} · CC BY 4.0") for t, a in CCBY]
UEBER_TEXT = "Wer an Ash mitgewirkt hat und unter welcher Lizenz Modelle, Musik und Schriften stehen. Die Liste ist nur zum Lesen; Esc führt zurück."
CTRL_MAP = f"(Class|SAVOptions|GetControlSettings {LOCAL})"
UI_MAP = f"(Class|SAVOptions|GetUISettings {LOCAL})"
SOUND = {"NewEnumerator13": "SC_Music", "NewEnumerator14": "SC_World", "NewEnumerator15": "SC_Effects", "NewEnumerator16": "SC_VoiceChat",
         "NewEnumerator17": "SC_Dubbing"}
MIX = '"/Game/Ash/Shared/BaseAssets/Audio/Mix/SCM_Master.SCM_Master"'


def sc_pfad(n):
    return f'"/Game/Ash/Shared/BaseAssets/Audio/Mix/{n}.{n}"'


def sonder_lesen():
    """Index der Zeile aus dem echten Wert (-1 = kein Sonderschlüssel)."""
    zweige = []
    for k, _, _ in GRAFIK:
        zweige.append((f'"g:{k}"', f"(bind gus{k} {GUS})\n        (bind q{k} (Settings|Get{k}Quality :self gus{k}))\n        (return q{k})"))
    for e in ("NewEnumerator9", "NewEnumerator13", "NewEnumerator14", "NewEnumerator15", "NewEnumerator16", "NewEnumerator17"):
        zweige.append((f'"c%:{e}"', f'(bind (v{e} f{e}) (Utilities|Map|Find {CTRL_MAP} "{e}"))\n        (return (select f{e} (Math|Float|Round (* v{e} 20.0)) -1))'))
    for e in ("NewEnumerator0", "NewEnumerator1"):
        zweige.append((f'"cs:{e}"', f'(bind (v{e} f{e}) (Utilities|Map|Find {CTRL_MAP} "{e}"))\n        (return (select f{e} (- (Math|Float|Round (* v{e} 10.0)) 1) -1))'))
    for e in ("NewEnumerator11", "NewEnumerator12"):
        zweige.append((f'"cf:{e}"', f'(bind (v{e} f{e}) (Utilities|Map|Find {CTRL_MAP} "{e}"))\n        (return (select f{e} (Utilities|Array|FindItem (Variables|Default|GetWerte) (Utilities|String|ToString(Integer) (Math|Float|Round v{e}))) -1))'))
    for e, an in (("NewEnumerator11", True), ("NewEnumerator0", True), ("NewEnumerator1", True), ("NewEnumerator9", False)):
        zweige.append((f'"u:{e}"', f'(bind (v{e}u f{e}u) (Utilities|Map|Find {UI_MAP} "{e}"))\n        (return (select f{e}u (select v{e}u {0 if an else 1} {1 if an else 0}) -1))'))
    zweige.append(('"s:sprache"', '(bind kult (Utilities|Internationalization|GetCurrentCulture))\n        (return (select (Utilities|String|StartsWith kult "de") 1 0))'))
    # ed62 14.11.: Bildschirm-Zeilen zeigen beim Öffnen den echten Wert aus GameUserSettings (vorher nur den gespeicherten Index)
    zweige.append(('"fenster"', f'(bind gusf {GUS})\n        (switch Utilities|FlowControl|Switch|SwitchonEWindowMode (Settings|GetFullscreenMode :self gusf)\n          (:Fullscreen (return 0))\n          (:Windowed (return 1))\n          (:WindowedFullscreen (return 2)))'))
    zweige.append(('"aufloesung"', f'(bind gusa {GUS})\n        (bind (rx ry) (Utilities|Struct|BreakIntPoint (Settings|GetScreenResolution :self gusa)))\n        (return (Utilities|Array|FindItem (Variables|Default|GetWerte) (Utilities|String|Append (Utilities|String|Append (Utilities|String|ToString(Integer) rx) "x") (Utilities|String|ToString(Integer) ry))))'))
    zweige.append(('"vsync"', f'(bind gusv {GUS})\n        (return (select (Settings|IsVSyncEnabled :self gusv) 1 0))'))
    zweige.append(('"bildrate"', f'(bind gusb {GUS})\n        (bind fl (Settings|GetFrameRateLimit :self gusb))\n        (return (select (<= fl 0.0) 4 (Utilities|Array|FindItem (Variables|Default|GetWerte) (Utilities|String|ToString(Integer) (Math|Float|Round fl)))))'))
    code = "(fn SonderLesen (Key)\n"
    tiefe = 0
    for i, (k, body) in enumerate(zweige):
        pre = "  " * (tiefe + 1)
        code += f"{pre}({'if' if i == 0 else 'elif'} (Utilities|String|EqualExactly(String) Key {k})\n{pre}  {body}\n"
        tiefe += 1
    code += "  " * (tiefe + 1) + "(else\n" + "  " * (tiefe + 2) + "(return -1))" + ")" * tiefe + ")"
    return code


def sonder_schreiben():
    """Wert anwenden und im Paket-Speicher ablegen (Index i, Text wert)."""
    z = []
    for k, _, _ in GRAFIK:
        z.append((f'"g:{k}"', f"(Settings|Set{k}Quality {GUS} i)\n        (Settings|ApplySettings {GUS} false)\n        (Settings|SaveSettings {GUS})"))
    z.append(('"l:lumen"', '(Development|ExecuteConsoleCommand (select (== i 0) "r.DynamicGlobalIlluminationMethod 1" "r.DynamicGlobalIlluminationMethod 0") (Game|GetPlayerController 0))\n        (Development|ExecuteConsoleCommand (select (== i 0) "r.ReflectionMethod 1" "r.ReflectionMethod 2") (Game|GetPlayerController 0))'))
    for e, sc in SOUND.items():
        z.append((f'"c%:{e}"', f'(Audio|PushSoundMixModifier {MIX})\n        (Utilities|Map|Add {CTRL_MAP} "{e}" (* i 0.05))\n        (bind (g{e} gf{e}) (Utilities|Map|Find {CTRL_MAP} "NewEnumerator9"))\n        (Audio|SetSoundMixClassOverride {MIX} {sc_pfad(sc)} (* (* i 0.05) (select gf{e} g{e} 1.0)) 1.0 0.0)'))
    z.append(('"c%:NewEnumerator9"', f'(Audio|PushSoundMixModifier {MIX})\n        (Utilities|Map|Add {CTRL_MAP} "NewEnumerator9" (* i 0.05))\n        (CallFunction|TonAlle)'))
    for e in ("NewEnumerator0", "NewEnumerator1"):
        z.append((f'"cs:{e}"', f'(Utilities|Map|Add {CTRL_MAP} "{e}" (* (+ i 1) 0.1))'))
    for e in ("NewEnumerator11", "NewEnumerator12"):
        z.append((f'"cf:{e}"', f'(Utilities|Map|Add {CTRL_MAP} "{e}" (Utilities|String|StringToFloat Wert))'))
    for e, an in (("NewEnumerator11", True), ("NewEnumerator0", True), ("NewEnumerator1", True), ("NewEnumerator9", False)):
        z.append((f'"u:{e}"', f'(Utilities|Map|Add {UI_MAP} "{e}" (== i {0 if an else 1}))'))
    z.append(('"s:sprache"', '(Utilities|Internationalization|SetCurrentCulture (select (== i 0) "en" "de") true)'))   # speichert im Spiel (nicht im Editor)
    z.append(('"k:wackeln"', '(bind mod (Game|Player|FindCameraModifierbyClass (Game|GetPlayerCameraManager 0) "/Script/Engine.CameraModifier_CameraShake"))\n        (if (== i 0)\n          (CameraModifier|EnableModifier mod)\n          (else\n            (CameraModifier|DisableModifier mod true)))'))
    code = "(fn SonderSchreiben (Key i Wert)\n"
    tiefe = 0
    for j, (k, body) in enumerate(z):
        pre = "  " * (tiefe + 1)
        code += f"{pre}({'if' if j == 0 else 'elif'} (Utilities|String|EqualExactly(String) Key {k})\n{pre}  {body}\n"
        tiefe += 1
    code += "  " * (tiefe + 1) + "(else)" + ")" * tiefe + ")"
    return code


R_TONALLE = f"""(fn TonAlle ()
  (Audio|PushSoundMixModifier {MIX})
  (bind (g gf) (Utilities|Map|Find {CTRL_MAP} "NewEnumerator9"))
  (bind gesamt (select gf g 1.0))
""" + "".join(f"""  (bind (v{e} f{e}) (Utilities|Map|Find {CTRL_MAP} "{e}"))
  (Audio|SetSoundMixClassOverride {MIX} {sc_pfad(sc)} (* gesamt (select f{e} v{e} 1.0)) 1.0 0.0)
""" for e, sc in SOUND.items()) + ")"
R_SETZEN_N = R_SETZEN.replace("""          (bind (gespeichert gef) (Utilities|Map|Find (Class|SAVOptions|GetAshWerte {LOCAL}) NeuKey))
          (Variables|Default|SetIndex (select gef gespeichert NeuStd))""".replace("{LOCAL}", LOCAL), """          (bind (gespeichert gef) (Utilities|Map|Find (Class|SAVOptions|GetAshWerte {LOCAL}) NeuKey))
          (bind sonder (CallFunction|SonderLesen :Key NeuKey))
          (Variables|Default|SetIndex (select (>= sonder 0) sonder (select gef gespeichert NeuStd)))""".replace("{LOCAL}", LOCAL))
assert R_SETZEN_N != R_SETZEN
R_UEBERNEHMEN_N = R_UEBERNEHMEN.replace("""  (bind wert (Utilities|Array|Get(acopy) (Variables|Default|GetWerte) i))
""", """  (bind wert (Utilities|Array|Get(acopy) (Variables|Default|GetWerte) i))
  (CallFunction|SonderSchreiben :Key key :i i :Wert wert)
  (Class|BPIGameInstance|BPIGameInstanceRequestLocalSave(Message) (Game|GetGameInstance))
""")
assert R_UEBERNEHMEN_N != R_UEBERNEHMEN
E_REITER_N = E_REITER.replace(f"""  (if (== Nr 2)
    {umps_zweig(2)}
    (elif (== Nr 3)
      {umps_zweig(3)}
      (elif (== Nr 4)
        {umps_zweig(4)}
        (else
          (CallFunction|ZeilenBauen :Nr Nr)))))""", """  (CallFunction|ZeilenBauen :Nr Nr)""")
assert E_REITER_N != E_REITER
E_ZEILEN_N = E_ZEILEN.replace(f"""  (if (== Nr 1)
    (bind ui (UserInterface|CreateWidget "/Game/Ash/UI/Lobby/W_Option_UI.W_Option_UI_C" (Widget|GetOwningPlayer)))
    (Widget|Panel|AddChild ({VS}Seite) ui)
    (Variables|Default|SetUmps ui)
    (Widget|SetVisibility (Widget|GetParent (Widget|GetParent (Class|WOptionUI|GetDescriptionName :self ui))) "Collapsed")))""", ")")
assert E_ZEILEN_N != E_ZEILEN
E_ZEIGEN_N = E_ZEIGEN.replace("""      (Widget|SetText(Text) ({VS}ETitel) "")
      (Widget|SetText(Text) ({VS}EText) "Mit der Maus über eine Zeile fahren; ein Klick ändert den Wert.")""".replace("{VS}", VS), f"""      (if (== (Variables|Default|GetTab) 6)
        (Widget|SetText(Text) ({VS}ETitel) "Über Ash")
        (Widget|SetText(Text) ({VS}EText) "{UEBER_TEXT}")
        (else
          (Widget|SetText(Text) ({VS}ETitel) "")
          (Widget|SetText(Text) ({VS}EText) "Mit der Maus über eine Zeile fahren; ein Klick ändert den Wert.")))""")
assert E_ZEIGEN_N != E_ZEIGEN
E_EG_N = E_EG.replace("""        (:"Is Not Valid"
          (CallFunction|UmpsText))))))""", """        (:"Is Not Valid")))))""")
assert E_EG_N != E_EG

if ABSCHNITT == "s6n_zeile":
    bp = P_SROW
    b = unreal.load_asset(bp)
    meine.append(bp)
    for gn, params in (("SonderLesen", [("Key", "string", True), ("Index", "int", False)]),
                       ("SonderSchreiben", [("Key", "string", True), ("i", "int", True), ("Wert", "string", True)]), ("TonAlle", [])):
        graph_neu(b, gn, params)
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "TonAlle"), R_TONALLE)
    schreiben(BT.get_graph(b, "SonderLesen"), sonder_lesen())
    schreiben(BT.get_graph(b, "SonderSchreiben"), sonder_schreiben())
    schreiben(BT.get_graph(b, "Setzen"), R_SETZEN_N)
    schreiben(BT.get_graph(b, "Uebernehmen"), R_UEBERNEHMEN_N)
    kompilieren(bp)
    speichern()

if ABSCHNITT == "s6n_fenster":
    bp = P_SET
    b = unreal.load_asset(bp)
    meine.append(bp)
    w_(bp, "Abdunklung").get_editor_property("brush").set_editor_property("tint_color", unreal.SlateColor(specified_color=lin("#08080A", 0.94)))
    image(w_(bp, "Abdunklung"), brush(tint=lin("#08080A", 0.94)))
    leeren(BT.get_graph(b, "UmpsText"))
    for gn, code in (("ReiterZeigen", E_REITER_N), ("ZeilenBauen", E_ZEILEN_N), ("Zeigen", E_ZEIGEN_N)):
        schreiben(BT.get_graph(b, gn), code)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    try:
        schreiben(eg, E_EG_N)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopfStandard": "KlickStandard", "GetKnopfZurueck": "KlickZurueck"})
    bel.remove_function_graph(b, "UmpsText")
    kompilieren(bp)
    cdo = unreal.get_default_object(b.generated_class())
    cdo.set_editor_property("DTab", [e[0] for e in EINST_N])
    cdo.set_editor_property("DKey", [e[1] for e in EINST_N])
    cdo.set_editor_property("DLabel", [e[2] for e in EINST_N])
    cdo.set_editor_property("DWerte", [e[3] for e in EINST_N])
    cdo.set_editor_property("DStd", [e[4] for e in EINST_N])
    cdo.set_editor_property("DText", [e[5] for e in EINST_N])
    kompilieren(bp)
    print(TAG, "Zeilen", len(unreal.get_default_object(b.generated_class()).get_editor_property("DKey")))
    # dunkler Grund auch hinter Spielständen und Hilfe (Kästen dürfen kein Menü durchscheinen lassen)
    for p in (P_SAVE, P_HELP):
        image(w_(p, "Abdunklung"), brush(tint=lin("#08080A", 0.94)))
        meine.append(p)
        kompilieren(p)
    speichern()

if ABSCHNITT == "s6n_grund":   # Fenstergrund nach Vorgabe Farben: Kästen mindestens 85 % deckend (vorher 80 % -> 66 %)
    m = unreal.load_asset(f"{STYLE}/M_AshFensterGrund")
    neu = {0.80: 0.94, 0.66: 0.88}
    n = 0
    for e in unreal.ObjectIterator(unreal.MaterialExpressionConstant):
        if e.get_outer() == m:
            r = round(e.get_editor_property("r"), 2)
            if r in neu:
                e.set_editor_property("r", neu[r])
                n += 1
    print(TAG, "Deckkraft geändert", n)
    mel.recompile_material(m)
    meine.append(f"{STYLE}/M_AshFensterGrund")
    speichern()


# --- Nacharbeit Schritt 6: Einstellungen beim Start anwenden (Lumen, Lautstärken, Kamerawackeln) – Komponente am Controller ---
P_EINSTK = "/Game/Ash/Core/Components/BPC_AshEinstellungen"
ASHW = f"(Class|SAVOptions|GetAshWerte {LOCAL})"
K_ANWENDEN = f"""(fn AnwendenE ()
  (bind (lu luf) (Utilities|Map|Find {ASHW} "l:lumen"))
  (if (and luf (== lu 1))
    (Development|ExecuteConsoleCommand "r.DynamicGlobalIlluminationMethod 0" (Game|GetPlayerController 0))
    (Development|ExecuteConsoleCommand "r.ReflectionMethod 2" (Game|GetPlayerController 0)))
  (CallFunction|TonAlleE))"""
K_WACKELN = f"""(fn WackelnE ()
  (bind (wa waf) (Utilities|Map|Find {ASHW} "k:wackeln"))
  (if (and waf (== wa 1))
    (bind mod (Game|Player|FindCameraModifierbyClass (Game|GetPlayerCameraManager 0) "/Script/Engine.CameraModifier_CameraShake"))
    (Utilities|IsValid mod
      (:"Is Valid"
        (CameraModifier|DisableModifier mod true))
      (:"Is Not Valid"))))"""
K_EG = """(event EventBeginPlay
  (CallFunction|AnwendenE))

(event EventTick (DeltaSeconds)
  (Variables|Default|SetAkku (+ (Variables|Default|GetAkku) DeltaSeconds))
  (if (>= (Variables|Default|GetAkku) 1.0)
    (Variables|Default|SetAkku 0.0)
    (CallFunction|WackelnE)))"""

if ABSCHNITT == "s6n_start":
    if not eal.does_asset_exist(P_EINSTK):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.ActorComponent)
        tools.create_asset("BPC_AshEinstellungen", P_EINSTK.rsplit("/", 1)[0], unreal.Blueprint, f)
    b = unreal.load_asset(P_EINSTK)
    meine.append(P_EINSTK)
    variable(P_EINSTK, "Akku", "float")
    for gn in ("AnwendenE", "WackelnE", "TonAlleE"):
        graph_neu(b, gn)
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "TonAlleE"), R_TONALLE.replace("(fn TonAlle ()", "(fn TonAlleE ()"))
    schreiben(BT.get_graph(b, "AnwendenE"), K_ANWENDEN)
    schreiben(BT.get_graph(b, "WackelnE"), K_WACKELN)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, K_EG)
    kompilieren(P_EINSTK)
    pcb = unreal.load_asset(P_PC)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = sds.k2_gather_subobject_data_for_blueprint(pcb)
    namen = [str(unreal.SubobjectDataBlueprintFunctionLibrary.get_variable_name(sds.k2_find_subobject_data_from_handle(h))) for h in handles]
    if "AshEinstellungen" not in namen:
        p = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=b.generated_class(), blueprint_context=pcb)
        h, fail = sds.add_new_subobject(p)
        sds.rename_subobject(h, unreal.Text("AshEinstellungen"))
        print(TAG, "Komponente am Controller", fail)
    meine.append(P_PC)
    kompilieren(P_PC)
    speichern()


# ===================== Nacharbeit Schritt 7: Lager vor dem Aufbruch (Lobby-Szene des Pakets mit Ash-Band), Schilder deutsch =====================
P_INFO = "/Game/Ash/UI/Lobby/W_LobbyInfo"
P_LAGER = f"{MENUS}/WBP_AshLager"
P_LOBC = "/Game/Ash/Core/BP_LobbyController"
INFO_TEXTE = {"READY": "Bereit", "NOT READY": "Wartet"}

if ABSCHNITT == "s7n_info":   # Schild über den Figuren: deutsch, Ash-Schrift und -Farben (Logik bleibt)
    import re
    b = unreal.load_asset(P_INFO)
    for g in BT.list_graphs(b):
        for ni in BT.get_node_infos(BT.find_nodes(g, "")):
            for pin in ni.input_pins:
                v = str(getattr(pin, "value", "") or "")
                m = re.search(r'NSLOCTEXT\("([^"]*)", "([^"]*)", "(.*)"\)$', v)
                if m and m.group(3) in INFO_TEXTE:
                    BT.set_pin_value(pin.pin_id, f'NSLOCTEXT("{m.group(1)}", "{m.group(2)}", "{INFO_TEXTE[m.group(3)]}")')
                    print(TAG, "Text", m.group(3), "->", INFO_TEXTE[m.group(3)])
                if v.startswith("(R=0.102708"):   # bereit: Gold statt Grün
                    BT.set_pin_value(pin.pin_id, lc("#8A6A2A", 0.95))
                if v.startswith("(R=0.250158"):   # wartet: dunkel statt Rot
                    BT.set_pin_value(pin.pin_id, lc("#1A1714", 0.90))
    w_(P_INFO, "PlayerName").set_editor_property("font", font("F_AshSourceSans", "Regular", 15))
    w_(P_INFO, "PlayerName").set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=lin("#ECE4D2")))
    rt = w_(P_INFO, "Ready_Text")
    rt.set_editor_property("font", font("F_AshOswald", "Regular", 12, 80))
    rt.set_editor_property("text_transform_policy", unreal.TextTransformPolicy.TO_UPPER)
    rt.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=HELL))
    rt.set_editor_property("text", unreal.Text("Wartet"))
    meine.append(P_INFO)
    kompilieren(P_INFO)
    speichern()

LAGER_EINTRAEGE = [("Aufbrechen", "Enter"), ("Bereit", "R"), ("Freunde einladen", "Tab"), ("Welt-Einstellungen", ""), ("Zurück", "Esc")]
VL = "Variables|WBP_AshLager|Get"
LC_KOMP = "(Class|BFLLobby|GetLobbyComponent (Game|GetPlayerController 0))"
L_ZEIGEN = f"""(fn Zeigen ()
  (bind liste ({VL}Liste))
  (for i (range 5)
    (bind it (Utilities|Casting|CastToWBP_AshMenuItem :Object (Widget|Panel|GetChildAt liste i))
      (:then
        (Class|WBPAshMenuItem|Zustand :self it :Wahl (== i (Variables|Default|GetAuswahl)) :Dimm (Utilities|Array|Get(acopy) (Variables|Default|GetDimm) i)))
      (:CastFailed))))"""
L_SCHRITT = """(fn Schritt (Richtung)
  (bind roh (+ (Variables|Default|GetAuswahl) Richtung))
  (Variables|Default|SetAuswahl (select (< roh 0) 4 (select (> roh 4) 0 roh)))
  (if (Utilities|Array|Get(acopy) (Variables|Default|GetDimm) (Variables|Default|GetAuswahl))
    (bind roh2 (+ (Variables|Default|GetAuswahl) Richtung))
    (Variables|Default|SetAuswahl (select (< roh2 0) 4 (select (> roh2 4) 0 roh2))))
  (CallFunction|Zeigen))"""
L_MENUE = """(fn MenueZeigen (An)
  (bind lob (Variables|Default|GetLobby))
  (Utilities|IsValid lob
    (:"Is Valid"
      (if An
        (Widget|SetVisibility (Class|WLobbyMenu|GetAshMain :self lob) "SelfHitTestInvisible")
        (Widget|SetVisibility (Class|WLobbyMenu|GetAshSzene :self lob) "SelfHitTestInvisible")
        (else
          (Widget|SetVisibility (Class|WLobbyMenu|GetAshMain :self lob) "Collapsed")
          (Widget|SetVisibility (Class|WLobbyMenu|GetAshSzene :self lob) "Collapsed"))))
    (:"Is Not Valid")))"""
L_BEST = f"""(fn Bestaetigen ()
  (switch int (Variables|Default|GetAuswahl)
    (:0
      (if (Variables|Default|GetIstHost)
        (if (Class|BPCLobbyComponent|GetIsReady {LC_KOMP})   ; Paket-Countdown startet nur, wenn der Host selbst nicht „bereit“ ist
          (Class|BPCLobbyComponent|ToggleReady {LC_KOMP}))
        (bind m (Class|WLobbyMenu|GetAshMain :self (Variables|Default|GetLobby)))   ; Hauptmenü ist kein Top-Level-Widget
        (if (Class|WBPAshMainMenu|GetHatStand :self m)
          (Class|WBPAshMainMenu|Weiterspielen :self m)
          (else
            (Class|WBPAshMainMenu|NeuesSpiel :self m)))))
    (:1 (Class|BPCLobbyComponent|ToggleReady {LC_KOMP}))
    (:2 (Online|AdvancedExternalUI|ShowInviteUI (Game|GetPlayerController 0) (:OnSuccess) (:OnFailure)))
    (:3
      (if (Variables|Default|GetIstHost)
        (bind w (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshCoop.WBP_AshCoop_C" (Widget|GetOwningPlayer)))
        (bind sl (Widget|AddChildtoOverlay (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)) w))
        (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
        (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill")))
    (:4
      (if (Variables|Default|GetIstHost)
        (Widget|RemovefromParent self)
        (else
          (Development|ExecuteConsoleCommand "disconnect" (Game|GetPlayerController 0)))))))"""
L_KEY = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (if (Widget|Panel|HasAnyChildren (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)))
    {U}
    (else
      (bind name (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))))
      (if (Utilities|String|EqualExactly(String) name "R")
        (Variables|Default|SetAuswahl 1)
        (CallFunction|Bestaetigen)
        {H}
        (elif (Utilities|String|EqualExactly(String) name "Tab")
          (Variables|Default|SetAuswahl 2)
          (CallFunction|Bestaetigen)
          {H}
          (else
            (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
              (:Accept (CallFunction|Bestaetigen) {H})
              (:Back (Variables|Default|SetAuswahl 4) (CallFunction|Bestaetigen) {H})
              (:Invalid
                (switch Utilities|FlowControl|Switch|SwitchonEUINavigation (Input|KeyEvent|GetKeyEventNavigationDirection InKeyEvent)
                  (:Up (CallFunction|Schritt :Richtung -1) {H})
                  (:Down (CallFunction|Schritt :Richtung 1) {H})
                  (:Invalid {U}))))))))))"""
L_MAUS = f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if (Widget|IsHovered (Widget|Panel|GetChildAt ({VL}Liste) (Variables|Default|GetAuswahl)))
    (CallFunction|Bestaetigen)
    {H}
    (else
      {U})))"""
L_EG = f"""(event UserInterface|EventConstruct
  (Variables|Default|SetLobby (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Lobby/W_LobbyMenu.W_LobbyMenu_C") 0))
  (Variables|Default|SetIstHost (Networking|HasAuthority (Game|GetPlayerController 0)))
  (bind gast (not (Variables|Default|GetIstHost)))
  (Utilities|Array|Clear (Variables|Default|GetDimm))
  (for i (range 5)
    (Utilities|Array|Add (Variables|Default|GetDimm) (and gast (or (== i 0) (== i 3)))))
  (if gast
    (Class|WBPAshMenuItem|ZusatzSetzen :self ({VL}L0) :Neu "nur der Host")
    (Class|WBPAshMenuItem|ZusatzSetzen :self ({VL}L3) :Neu "nur der Host")
    (Widget|SetText(Text) ({VL}ChipText) "Lager des Gastgebers")
    (else
      (bind (code gef) (Utilities|Map|Find (Class|SAVOptions|GetAshTexte {LOCAL}) "coop_code"))
      (Widget|SetText(Text) ({VL}ChipText) (Utilities|Text|ToText(String) (select gef (Utilities|String|Append "Code " code) "Eigene Welt")))))
  (CallFunction|MenueZeigen :An false)
  (Variables|Default|SetAuswahl (select gast 1 0))
  (CallFunction|Zeigen)
  (Widget|SetKeyboardFocus self))

(event UserInterface|EventDestruct
  (CallFunction|MenueZeigen :An true))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (bind lob (Variables|Default|GetLobby))
  (if (not (Widget|Panel|HasAnyChildren (Class|WLobbyMenu|GetSecondaryMenu :self lob)))
    (if (not (Widget|HasAnyUserFocusedDescendants self))
      (Widget|SetKeyboardFocus self)))
  (bind bereit (Class|BPCLobbyComponent|GetIsReady {LC_KOMP}))
  (Class|WBPAshMenuItem|ZusatzSetzen :self ({VL}L1) :Neu (Utilities|Text|ToText(String) (select bereit "du bist bereit" "noch nicht bereit")))
  (bind cd (Class|WLobbyMenu|GettxtCountdown :self lob))
  (if (Widget|IsVisible cd)
    (Widget|SetVisibility ({VL}Countdown) "HitTestInvisible")
    (Widget|SetText(Text) ({VL}Countdown) (Utilities|Text|ToText(String) (Utilities|String|Append "Aufbruch in " (Utilities|String|ToString(Text) (Widget|GetText(Text) cd)))))
    (else
      (Widget|SetVisibility ({VL}Countdown) "Collapsed")))
  (bind liste ({VL}Liste))
  (for i (range 5)
    (if (and (Widget|IsHovered (Widget|Panel|GetChildAt liste i)) (!= i (Variables|Default|GetAuswahl)))
      (if (not (Utilities|Array|Get(acopy) (Variables|Default|GetDimm) i))
        (Variables|Default|SetAuswahl i)
        (CallFunction|Zeigen)))))"""

if ABSCHNITT == "s7n_lager":
    sv = unreal.load_asset(SAV_OPT)
    if "AshTexte" not in BT.list_variables(sv):   # Texte zum Koop (Code, Weltname, Passwort) neben AshWerte
        BT.add_variable(sv, "AshTexte", "string", container_type=CT.MAP)
        meine.append(SAV_OPT)
        kompilieren(SAV_OPT)
    bp = P_LAGER
    neues_wbp(bp)
    add(bp, C["Overlay"], "Wurzel")
    band = add(bp, f"{bp_pfad(P_BAND)}_C", "Band", "Wurzel")
    slot(band, h="LEFT", v="FILL")
    band.set_editor_property("Kompakt", True)
    band.set_editor_property("Titel", unreal.Text("Lager vor dem Aufbruch"))
    if not w_(bp, "Liste"):
        reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.Band"),
            slotName="Liste", widgetClass=ref(C["VerticalBox"]), widgetName="Liste")
    for i, (lbl, ts) in enumerate(LAGER_EINTRAEGE):
        e = add(bp, f"{bp_pfad(P_ITEM)}_C", f"L{i}", "Liste")
        e.set_editor_property("Label", unreal.Text(lbl))
        e.set_editor_property("TasteZeichen", unreal.Text(ts))
        slot(e, pad=(0, 0, 0, 30 if i == 3 else 8), h="LEFT")
    ch = add(bp, C["Border"], "Chip", "Wurzel")
    ch.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#08080A", 0.80), outline=(1, lin("#C9963E", 0.45))))
    ch.set_editor_property("padding", unreal.Margin(14, 6, 14, 6))
    slot(ch, pad=(0, 43, 58, 0), h="RIGHT", v="TOP")
    ct = add(bp, C["TextBlock"], "ChipText", "Chip")
    text(ct, "Eigene Welt", font("F_AshOswald", "Regular", 15, 120), HELL, upper=True)
    cd = add(bp, C["TextBlock"], "Countdown", "Wurzel")
    text(cd, "", font("F_AshCinzel", "SemiBold", 34, 160), lin("#F0CF7A"), upper=True, shadow=SCHATTEN)
    slot(cd, pad=(0, 120, 0, 0), h="CENTER", v="TOP")
    vis(cd, "COLLAPSED")
    un = add(bp, C["HorizontalBox"], "Unten", "Wurzel")
    slot(un, pad=(0, 0, 50, 28), h="RIGHT", v="BOTTOM")
    for nm, z, t, padl in (("TasteE", "Enter", "Wählen", 0), ("TasteR", "R", "Bereit", 24), ("TasteEsc", "Esc", "Zurück", 24)):
        k, _ = taste_box(bp, nm, "Unten", z)
        slot(k, pad=(padl, 0, 0, 0), v="CENTER")
        tt = add(bp, C["TextBlock"], nm + "Wort", "Unten")
        text(tt, t, font("F_AshSourceSans", "Regular", 12), lin("#B5AB97"))
        slot(tt, pad=(6, 0, 0, 0), v="CENTER")
    for n in ("Liste", "ChipText", "Countdown") + tuple(f"L{i}" for i in range(5)):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    for n, typ in (("Auswahl", "int"), ("IstHost", "bool")):
        variable(bp, n, typ)
    b = unreal.load_asset(bp)
    if "Dimm" not in BT.list_variables(b):
        BT.add_variable(b, "Dimm", "bool", container_type=CT.ARRAY)
    if "Lobby" not in BT.list_variables(b):
        BT.add_object_variable(b, "Lobby", unreal.load_asset(LOBBY).generated_class())
    leeren(BT.get_graph(b, "EventGraph"))
    for gn, params in (("Zeigen", []), ("Schritt", [("Richtung", "int", True)]), ("MenueZeigen", [("An", "bool", True)]), ("Bestaetigen", [])):
        graph_neu(b, gn, params)
    BT.compile_blueprint(b, True)
    for gn, code in (("Zeigen", L_ZEIGEN), ("Schritt", L_SCHRITT), ("MenueZeigen", L_MENUE), ("Bestaetigen", L_BEST)):
        schreiben(BT.get_graph(b, gn), code)
    BT.compile_blueprint(b, True)
    for gn, code in (("OnKeyDown", L_KEY), ("OnMouseButtonDown", L_MAUS)):
        schreiben(graph_neu(b, gn), code)
    schreiben(BT.get_graph(b, "EventGraph"), L_EG)
    kompilieren(bp)
    unreal.get_default_object(b.generated_class()).set_editor_property("is_focusable", True)
    kompilieren(bp)
    speichern()


# --- Nacharbeit Schritt 7: Gast in der Lobby sieht sofort das Lager (Komponente auch am Lobby-Controller) ---
K_LAGER = """(fn LagerPruefen ()
  (if (and (not (Variables|Default|GetLagerOffen)) (not (Networking|HasAuthority (Game|GetPlayerController 0))))
    (if (Utilities|String|EqualExactly(String) (Game|GetCurrentLevelName true) "L_AshLobby")
      (bind lobs (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Lobby/W_LobbyMenu.W_LobbyMenu_C"))
      (if (> (Utilities|Array|Length lobs) 0)
        (Variables|Default|SetLagerOffen true)
        (bind w (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshLager.WBP_AshLager_C" (Game|GetPlayerController 0)))
        (UserInterface|Viewport|AddtoViewport w 20)))))"""
K_EG2 = K_EG.replace("""    (CallFunction|WackelnE)))""", """    (CallFunction|WackelnE)
    (CallFunction|LagerPruefen)))""")
assert K_EG2 != K_EG

if ABSCHNITT == "s7n_komp":
    b = unreal.load_asset(P_EINSTK)
    meine.append(P_EINSTK)
    variable(P_EINSTK, "LagerOffen", "bool")
    graph_neu(b, "LagerPruefen")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "LagerPruefen"), K_LAGER)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, K_EG2)
    kompilieren(P_EINSTK)
    lob = unreal.load_asset(P_LOBC)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = sds.k2_gather_subobject_data_for_blueprint(lob)
    namen = [str(unreal.SubobjectDataBlueprintFunctionLibrary.get_variable_name(sds.k2_find_subobject_data_from_handle(h))) for h in handles]
    if "AshEinstellungen" not in namen:
        p = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=b.generated_class(), blueprint_context=lob)
        h, fail = sds.add_new_subobject(p)
        sds.rename_subobject(h, unreal.Text("AshEinstellungen"))
        print(TAG, "Komponente am Lobby-Controller", fail)
    meine.append(P_LOBC)
    kompilieren(P_LOBC)
    speichern()


# ===================== Nacharbeit Schritt 7 (Teil 2): Koop-Fenster – Freundesliste, Code, Eigene Welt mit Feldern, Start ins Lager =====================
P_FROW = f"{MENUS}/WBP_AshFriendRow"
VF = "Variables|WBP_AshFriendRow|Get"
TEXTE = f"(Class|SAVOptions|GetAshTexte {LOCAL})"
F_SETZEN = f"""(fn Setzen (Neu)
  (Variables|Default|SetInfo Neu)
  (bind (dn rn os uid same pres) (Utilities|Struct|BreakBPFriendInfo Neu))
  (bind (online spielt hier offen voice ps status) (Utilities|Struct|BreakBPFriendPresenceInfo pres))
  (Widget|SetText(Text) ({VF}Name) (Utilities|Text|ToText(String) dn))
  (Variables|Default|SetBeitreten (and hier offen))
  (if (and hier offen)
    (Widget|SetText(Text) ({VF}Status) "spielt Ash · Welt offen")
    (Widget|SetText(Text) ({VF}KnopfText) "Beitreten")
    (elif hier
      (Widget|SetText(Text) ({VF}Status) "spielt Ash · voll oder privat")
      (Widget|SetVisibility ({VF}Knopf) "Collapsed")
      (elif online
        (Widget|SetText(Text) ({VF}Status) "online")
        (Widget|SetText(Text) ({VF}KnopfText) "Einladen")
        (else
          (Widget|SetText(Text) ({VF}Status) "offline")
          (Widget|SetVisibility ({VF}Knopf) "Collapsed")
          (Widget|SetRenderOpacity ({VF}Texte) 0.5))))))"""
F_EG = f"""(event Custom|Klick
  (bind (dn rn os uid same pres) (Utilities|Struct|BreakBPFriendInfo (Variables|Default|GetInfo)))
  (if (Variables|Default|GetBeitreten)
    (Online|AdvancedFriends|FindFriendSession (Game|GetPlayerController 0) uid
      (:OnSuccess
        (if (> (Utilities|Array|Length _sessioninfo) 0)
          (Class|BPCLobbyComponent|JoinToSession (Class|BFLLobby|GetLobbyComponent (Game|GetPlayerController 0)) (Utilities|Array|Get(acopy) _sessioninfo 0))))
      (:OnFailure))
    (else
      (Online|AdvancedFriends|FriendsList|SendSessionInviteToFriend (Game|GetPlayerController 0) uid
        (:OnSuccess
          (Widget|SetText(Text) ({VF}Status) "eingeladen"))
        (:OnFailure)))))

(event UserInterface|EventConstruct
  (Button|Event|BindEventtoOnClicked :self ({VF}Knopf)))"""

if ABSCHNITT == "s7n_freundzeile":
    bp = P_FROW
    neues_wbp(bp)
    ab = add(bp, C["Border"], "Abstand")
    ab.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#121216", 0.5), outline=(1, lin("#FFFFFF", 0.08))))
    ab.set_editor_property("padding", unreal.Margin(14, 8, 10, 8))
    z = add(bp, C["HorizontalBox"], "Zeile", "Abstand")
    tx = add(bp, C["VerticalBox"], "Texte", "Zeile")
    slot(tx, fill=True, v="CENTER")
    n = add(bp, C["TextBlock"], "Name", "Texte")
    text(n, "", font("F_AshSourceSans", "Regular", 15), lin("#ECE4D2"))
    s = add(bp, C["TextBlock"], "Status", "Texte")
    text(s, "", font("F_AshSourceSans", "Regular", 12), lin("#A9A294"))
    k = add(bp, C["Button"], "Knopf", "Zeile")
    k.set_editor_property("widget_style", knopf_stil(False))
    slot(k, v="CENTER")
    kt = add(bp, C["TextBlock"], "KnopfText", "Knopf")
    text(kt, "Einladen", font("F_AshOswald", "Regular", 13, 60), HELL, upper=True)
    slot(kt, pad=(11, 7, 11, 7), h="CENTER", v="CENTER")
    knopf_schein(bp, "Knopf")
    for nm in ("Texte", "Name", "Status", "Knopf", "KnopfText"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{nm}"), bIsVariable=True)
    variable(bp, "Beitreten", "bool")
    b = unreal.load_asset(bp)
    fi = unreal.load_object(None, "/Script/AdvancedSessions.BPFriendInfo")
    if "Info" not in BT.list_variables(b):
        BT.add_struct_variable(b, "Info", fi)
    g = graph_neu(b, "Setzen")
    if "Neu" not in str(BT.read_graph_dsl(g)):
        BT.add_struct_function_param(g, "Neu", fi, True)
    leeren(BT.get_graph(b, "EventGraph"))
    BT.compile_blueprint(b, True)
    schreiben(g, F_SETZEN)
    eg = BT.get_graph(b, "EventGraph")
    try:
        schreiben(eg, F_EG)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopf": "Klick"})
    kompilieren(bp)
    speichern()


def eingabe(bp, name, parent, hinweis, passwort=False):
    """Eingabefeld im Ash-Stil (Oswald, dunkler Grund, Rand wie Knopf)."""
    e = add(bp, "/Script/UMG.EditableTextBox", name, parent)
    st = e.get_editor_property("widget_style")
    for k in ("background_image_normal", "background_image_hovered", "background_image_focused", "background_image_read_only"):
        st.set_editor_property(k, brush(draw="ROUNDED_BOX", tint=lin("#0A0908", 0.8), outline=(1, KNOPF_RAND)))
    fs = st.get_editor_property("text_style")
    fs.set_editor_property("font", font("F_AshOswald", "Regular", 18, 120))
    fs.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=lin("#ECE4D2")))
    st.set_editor_property("text_style", fs)
    st.set_editor_property("padding", unreal.Margin(12, 8, 12, 8))
    e.set_editor_property("widget_style", st)
    e.set_editor_property("hint_text", unreal.Text(hinweis))
    e.set_editor_property("is_password", passwort)
    return e


C_FREUNDE_N = f"""(event Custom|FreundeLaden
  (Widget|Panel|ClearChildren ({VC}FreundeListe))
  (Widget|SetText(Text) ({VC}FreundeInfo) "Freunde werden geladen …")
  (Online|AdvancedFriends|GetAndStoreFriendsList (Game|GetPlayerController 0)
    (:OnSuccess
      (for f _results
        (bind row (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshFriendRow.WBP_AshFriendRow_C" (Widget|GetOwningPlayer)))
        (Class|WBPAshFriendRow|Setzen :self row :Neu f)
        (Widget|Panel|AddChild ({VC}FreundeListe) row))
      (Widget|SetText(Text) ({VC}FreundeInfo) (select (> (Utilities|Array|Length _results) 0) "Freunde, die Ash spielen, stehen oben. Offline gedimmt." "Keine Steam-Freunde gefunden.")))
    (:OnFailure
      (Widget|SetText(Text) ({VC}FreundeInfo) "Steam nicht verbunden. Deine Freunde erscheinen hier, sobald Steam läuft."))))

(event Custom|CodeSuchen
  (Widget|SetText(Text) ({VC}CodeStatus) "Suche …")
  (Variables|Default|SetGefunden false)
  (Online|AdvancedSessions|FindSessionsAdvanced (Game|GetPlayerController 0) 50 false "AllServers"
    (:OnSuccess
      (for r _results
        (bind (es) (Online|AdvancedSessions|SessionInfo|GetExtraSettings r))
        (Online|AdvancedSessions|SessionInfo|GetSessionPropertyString es "AshCode"
          (:Found
            (if (Utilities|String|EqualExactly(String) _settingvalue (Utilities|String|ToUpper (Utilities|String|TrimTrailing (Widget|GetText(TextBox) ({VC}CodeEingabe)))))
              (Variables|Default|SetGefunden true)
              (Class|BPCLobbyComponent|JoinToSession (Class|BFLLobby|GetLobbyComponent (Game|GetPlayerController 0)) r)))
          (:NotFound)
          (:WrongType)))
      (if (not (Variables|Default|GetGefunden))
        (Widget|SetText(Text) ({VC}CodeStatus) "Keine Welt mit diesem Code gefunden.")))
    (:OnFailure
      (Widget|SetText(Text) ({VC}CodeStatus) "Suche nicht möglich (Steam nicht verbunden)."))))"""
C_LAGER = f"""(fn LagerAuf ()
  (bind texte {TEXTE})
  (bind (alt gef) (Utilities|Map|Find texte "coop_code"))
  (if (not gef)
    (Variables|Default|SetCode "ASH-")
    (for i (range 9)
      (if (== i 4)
        (Variables|Default|SetCode (Utilities|String|Append (Variables|Default|GetCode) "-"))
        (else
          (Variables|Default|SetCode (Utilities|String|Append (Variables|Default|GetCode) (Utilities|String|GetSubstring "ABCDEFGHJKLMNPQRSTUVWXYZ23456789" (Math|Random|RandomIntegerinRange 0 31) 1))))))
    (Utilities|Map|Add texte "coop_code" (Variables|Default|GetCode)))
  (bind (code gc) (Utilities|Map|Find texte "coop_code"))
  (bind welt (Utilities|String|TrimTrailing (Widget|GetText(TextBox) ({VC}Weltname))))
  (bind pw (Widget|GetText(TextBox) ({VC}Passwort)))
  (Utilities|Map|Add texte "coop_welt" welt)
  (Utilities|Map|Add texte "coop_passwort" pw)
  (Class|BPIGameInstance|BPIGameInstanceRequestLocalSave(Message) (Game|GetGameInstance))
  (bind werte (Class|SAVOptions|GetAshWerte {LOCAL}))
  (bind (sp sf) (Utilities|Map|Find werte "coop_spieler"))
  (bind (fr ff) (Utilities|Map|Find werte "coop_freunde"))
  (Utilities|Array|Clear (Variables|Default|GetExtra))
  (Utilities|Array|Add (Variables|Default|GetExtra) (Online|AdvancedSessions|SessionInfo|Literals|MakeLiteralSessionPropertyString "AshCode" code))
  (Utilities|Array|Add (Variables|Default|GetExtra) (Online|AdvancedSessions|SessionInfo|Literals|MakeLiteralSessionPropertyString "AshWelt" welt))
  (Utilities|Array|Add (Variables|Default|GetExtra) (Online|AdvancedSessions|SessionInfo|Literals|MakeLiteralSessionPropertyString "AshPasswort" pw))
  (Variables|Default|SetFreundeNur (and ff (== fr 1)))
  (Variables|Default|SetPlaetze (select sf (+ sp 2) 4))
  (CallFunction|SitzungAendern)
  (bind w (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshLager.WBP_AshLager_C" (Widget|GetOwningPlayer)))
  (UserInterface|Viewport|AddtoViewport w 20)
  (Widget|RemovefromParent self))"""
C_SITZUNG = f"""(event Custom|SitzungAendern
  (Online|AdvancedSessions|UpdateSession :ExtraSettings (Variables|Default|GetExtra) :PublicConnections (Variables|Default|GetPlaetze) :PrivateConnections 0 :bUseLAN false :bAllowInvites true :bAllowJoinInProgress true :bRefreshOnlineData true :bIsDedicatedServer false :bShouldAdvertise (not (Variables|Default|GetFreundeNur)) :bAllowJoinViaPresence true :bAllowJoinViaPresenceFriendsOnly (Variables|Default|GetFreundeNur)
    (:OnSuccess)
    (:OnFailure)))"""
C_ZEILEN = f"""(fn ZeilenAnlegen ()
  (Widget|Panel|ClearChildren ({VC}EigeneZeilen))
  (for j (range 3)
    (bind row (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshSettingRow.WBP_AshSettingRow_C" (Widget|GetOwningPlayer)))
    (if (== j 0)
      (Class|WBPAshSettingRow|Setzen :self row :NeuKey "coop_spieler" :NeuLabel "Spieler" :NeuWerte "2|3|4" :NeuStd 2 :NeuText "Wie viele Spieler die Welt höchstens hat.")
      (elif (== j 1)
        (Class|WBPAshSettingRow|Setzen :self row :NeuKey "coop_freunde" :NeuLabel "Nur Freunde" :NeuWerte "Aus|An" :NeuStd 0 :NeuText "An: nur Steam-Freunde sehen und betreten die Welt.")
        (else
          (Class|WBPAshSettingRow|Setzen :self row :NeuKey "coop_tag" :NeuLabel "Tageslänge" :NeuWerte "30 min|60 min|90 min" :NeuStd 1 :NeuText "Wie lange ein Tag in der Welt dauert."))))
    (Widget|Panel|AddChild ({VC}EigeneZeilen) row))
  (bind texte {TEXTE})
  (bind (w wg) (Utilities|Map|Find texte "coop_welt"))
  (if wg
    (Widget|SetText(TextBox) ({VC}Weltname) (Utilities|Text|ToText(String) w)))
  (bind (c cg) (Utilities|Map|Find texte "coop_code"))
  (Widget|SetText(Text) ({VC}CodeAnzeige) (Utilities|Text|ToText(String) (select cg (Utilities|String|Append "Dein Code: " c) "Der Code entsteht beim ersten Start."))))"""

if ABSCHNITT == "s7n_coop":
    bp = P_COOP
    b = unreal.load_asset(bp)
    meine.append(bp)
    # Freunde: Liste im Fenster + Einladungen an dich
    if w_(bp, "FreundeText"):
        reg("RemoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.FreundeText"))
    if not w_(bp, "FreundeListe"):
        absatz(bp, "FreundeInfo", "TafelFreunde", "", 13, "#A9A294")
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.FreundeInfo"),
            newParent=ref(f"{bp_pfad(bp)}:WidgetTree.TafelFreunde"), childIndex=0)
        fl = add(bp, C["ScrollBox"], "FreundeListe", "TafelFreunde", 1)
        slot(fl, fill=True, h="FILL")
        ek = add(bp, C["TextBlock"], "EinladungenKopf", "TafelFreunde", 2)
        text(ek, "Einladungen an dich", font("F_AshOswald", "Regular", 13, 80), lin("#D9A84A"), upper=True)
        slot(ek, pad=(0, 12, 0, 6))
        el = add(bp, C["VerticalBox"], "Einladungen", "TafelFreunde", 3)
        absatz(bp, "EinladungenLeer", "Einladungen", "Keine offene Einladung. Einladungen über Steam erscheinen hier.", 13, "#A9A294")
    # Code: Eingabe + Passwort + Beitreten
    for alt in ("CodeFeld", "CodeHinweis"):
        if w_(bp, alt):
            reg("RemoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{alt}"))
    if not w_(bp, "CodeEingabe"):
        slot(eingabe(bp, "CodeEingabe", "TafelCode", "ASH-____-____"), pad=(0, 0, 0, 8), h="FILL")
        slot(eingabe(bp, "CodePasswort", "TafelCode", "Passwort, falls die Welt eins hat", True), pad=(0, 0, 0, 10), h="FILL")
        slot(knopf(bp, "KnopfCode", "TafelCode", "Beitreten", "Enter", True), h="LEFT")
        absatz(bp, "CodeStatus", "TafelCode", "Den Code nennt dir der Gastgeber; er steht in seinem Lager oben rechts.", 13, "#A9A294")
    # Eigene Welt: Weltname, Zeilen, Passwort, Code
    if w_(bp, "EigeneText"):
        reg("RemoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.EigeneText"))
    if not w_(bp, "Weltname"):
        wn = eingabe(bp, "Weltname", "EigeneInhalt", "Name der Welt")
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.Weltname"),
            newParent=ref(f"{bp_pfad(bp)}:WidgetTree.EigeneInhalt"), childIndex=0)
        slot(wn, pad=(0, 0, 0, 10), h="FILL")
        ez = add(bp, C["VerticalBox"], "EigeneZeilen", "EigeneInhalt", 3)
        slot(ez, pad=(0, 8, 0, 8), h="FILL")
        pw = eingabe(bp, "Passwort", "EigeneInhalt", "Passwort (leer = ohne)", True)
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.Passwort"),
            newParent=ref(f"{bp_pfad(bp)}:WidgetTree.EigeneInhalt"), childIndex=4)
        slot(pw, pad=(0, 0, 0, 8), h="FILL")
        ca = add(bp, C["TextBlock"], "CodeAnzeige", "EigeneInhalt", 5)
        text(ca, "", font("F_AshOswald", "Regular", 15, 100), HELL)
    for n in ("FreundeListe", "FreundeInfo", "Einladungen", "CodeEingabe", "CodePasswort", "KnopfCode", "CodeStatus", "Weltname",
              "EigeneZeilen", "Passwort", "CodeAnzeige"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    for n, t in (("Code", "string"), ("Gefunden", "bool"), ("FreundeNur", "bool"), ("Plaetze", "int")):
        variable(bp, n, t)
    if "Extra" not in BT.list_variables(b):
        BT.add_struct_variable(b, "Extra", unreal.load_object(None, "/Script/AdvancedSessions.SessionPropertyKeyPair"), container_type=CT.ARRAY)
    for gn, params in (("LagerAuf", []), ("ZeilenAnlegen", [])):
        graph_neu(b, gn, params)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    BT.compile_blueprint(b, True)
    reiter = C_REITER.replace("""  (if (== Nr 1)
    (CallFunction|Suchen)))""", """  (if (== Nr 1)
    (CallFunction|Suchen)
    (elif (== Nr 0)
      (CallFunction|FreundeLaden))))""")
    assert reiter != C_REITER
    eg_code = C_EG.replace("""(event Custom|KlickStart
  (CallFunction|Starten))""", """(event Custom|KlickStart
  (CallFunction|LagerAuf))

(event Custom|KlickCode
  (CallFunction|CodeSuchen))""").replace("""  (Button|Event|BindEventtoOnClicked :self ({VC}KnopfZurueck))""".replace("{VC}", VC), """  (Button|Event|BindEventtoOnClicked :self ({VC}KnopfZurueck))
  (Button|Event|BindEventtoOnClicked :self ({VC}KnopfCode))
  (CallFunction|ZeilenAnlegen)""".replace("{VC}", VC))
    assert "KlickCode" in eg_code and "ZeilenAnlegen" in eg_code
    try:
        schreiben(eg, C_SUCHEN + chr(10) + chr(10) + C_FREUNDE_N + chr(10) + chr(10) + C_SITZUNG + chr(10) + chr(10) + eg_code)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopfFreunde": "KlickFreunde", "GetKnopfAktualisieren": "KlickAktualisieren", "GetKnopfEinladen": "KlickEinladen",
                         "GetKnopfStand": "KlickStand", "GetKnopfStart": "KlickStart", "GetKnopfZurueck": "KlickZurueck", "GetKnopfCode": "KlickCode"})
    BT.compile_blueprint(b, True)
    for gn, code in (("LagerAuf", C_LAGER), ("ZeilenAnlegen", C_ZEILEN), ("ReiterZeigen", reiter)):
        schreiben(BT.get_graph(b, gn), code)
    schreiben(graph_neu(b, "OnKeyDown"), C_KEY.replace("(:Accept (CallFunction|Starten) {H})".replace("{H}", H), "(:Accept (CallFunction|LagerAuf) {H})".replace("{H}", H)))
    kompilieren(bp)
    speichern()


# --- Nacharbeit Schritt 7: Einladungen an dich (GameInstance merkt sich Steam-Einladungen, Koop-Fenster zeigt sie) ---
P_GI = "/Game/Ash/Core/BP_AshGameInstance"
GI_MERKEN = """(fn AshEinladungMerken (Sitzung)
  (Utilities|Array|Add (Variables|Default|GetAshEinladungen) Sitzung))"""
C_EINL = f"""(fn EinladungenZeigen ()
  (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance))
    (:then
      (bind liste (Class|BPAshGameInstance|GetAshEinladungen :self gi))
      (Widget|SetVisibility ({VC}EinladungenLeer) "Visible")
      (for s liste
        (Widget|SetVisibility ({VC}EinladungenLeer) "Collapsed")
        (bind row (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshWorldRow.WBP_AshWorldRow_C" (Widget|GetOwningPlayer)))
        (Class|WBPAshWorldRow|Setzen :self row :Neu s)
        (Widget|Panel|AddChild ({VC}Einladungen) row)))
    (:CastFailed)))"""

if ABSCHNITT == "s7n_einladung":
    gi = unreal.load_asset(P_GI)
    sbr = unreal.load_object(None, SBR)
    if "AshEinladungen" not in BT.list_variables(gi):
        BT.add_struct_variable(gi, "AshEinladungen", sbr, container_type=CT.ARRAY)
    if "AshEinladungMerken" not in [g.get_name() for g in BT.list_graphs(gi)]:
        BT.add_function_graph(gi, "AshEinladungMerken")
        BT.add_struct_function_param(BT.get_graph(gi, "AshEinladungMerken"), "Sitzung", sbr, True)
    BT.compile_blueprint(gi, True)
    schreiben(BT.get_graph(gi, "AshEinladungMerken"), GI_MERKEN)
    eg = BT.get_graph(gi, "EventGraph")
    schon = [n for n in BT.find_nodes(eg, "") if "OnSessionInviteReceived" in str(BT.get_node_infos([n])[0].type_id)]
    if not schon:
        ev = BT.create_node(eg, "AddEvent|AdvancedFriends|EventOnSessionInviteReceived", unreal.IntPoint(-1600, 2600))
        ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(eg, "AshEinladungMerken")]
        ruf = BT.create_node(eg, [i for i in ids if i.endswith("|AshEinladungMerken")][0], unreal.IntPoint(-1200, 2600))
        ei, ri = BT.get_node_infos([ev, ruf])
        BT.connect_pins(next(p for p in ei.output_pins if str(p.name) == "then").pin_id, next(p for p in ri.input_pins if str(p.name) == "execute").pin_id)
        BT.connect_pins(next(p for p in ei.output_pins if str(p.name) == "SessionToJoin").pin_id, next(p for p in ri.input_pins if str(p.name) == "Sitzung").pin_id)
        print(TAG, "Einladungs-Ereignis angelegt")
    meine.append(P_GI)
    kompilieren(P_GI)
    # Koop-Fenster: Einladungen beim Öffnen zeigen
    b = unreal.load_asset(P_COOP)
    meine.append(P_COOP)
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(P_COOP)), widget=ref(f"{bp_pfad(P_COOP)}:WidgetTree.EinladungenLeer"), bIsVariable=True)
    graph_neu(b, "EinladungenZeigen")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "EinladungenZeigen"), C_EINL)
    z = C_ZEILEN.replace("(fn ZeilenAnlegen ()", "(fn ZeilenAnlegen ()\n  (CallFunction|EinladungenZeigen)")
    schreiben(BT.get_graph(b, "ZeilenAnlegen"), z)
    kompilieren(P_COOP)
    speichern()


# --- Nacharbeit Schritt 7: Offene Welten mit Weltnamen, Welten mit Passwort nur über den Code ---
W_EIGENSCHAFT = """(fn EigenschaftW (Sitzung Schluessel)
  (bind (es) (Online|AdvancedSessions|SessionInfo|GetExtraSettings Sitzung))
  (Online|AdvancedSessions|SessionInfo|GetSessionPropertyString es Schluessel
    (:Found
      (return _settingvalue))
    (:NotFound
      (return ""))
    (:WrongType
      (return ""))))"""
W_SETZEN_N = W_SETZEN.replace("""  (Widget|SetText(Text) ({VW}Name) (Utilities|Text|ToText(String) (Online|Session|GetServerName Neu)))""".replace("{VW}", VW), """  (bind welt (CallFunction|EigenschaftW :Sitzung Neu :Schluessel "AshWelt"))
  (bind pw (CallFunction|EigenschaftW :Sitzung Neu :Schluessel "AshPasswort"))
  (Widget|SetText(Text) ({VW}Name) (Utilities|Text|ToText(String) (select (Utilities|String|IsEmpty welt) (Online|Session|GetServerName Neu) welt)))
  (if (not (Utilities|String|IsEmpty pw))
    (Widget|SetVisibility self "Collapsed"))""".replace("{VW}", VW))
assert W_SETZEN_N != W_SETZEN

if ABSCHNITT == "s7n_weltzeile":
    b = unreal.load_asset(P_WROW)
    meine.append(P_WROW)
    sbr = unreal.load_object(None, SBR)
    if "EigenschaftW" not in [g.get_name() for g in BT.list_graphs(b)]:
        BT.add_function_graph(b, "EigenschaftW")
        g = BT.get_graph(b, "EigenschaftW")
        BT.add_struct_function_param(g, "Sitzung", sbr, True)
        BT.add_function_param(g, "Schluessel", "name", True)
        BT.add_function_param(g, "Wert", "string", False)
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "EigenschaftW"), W_EIGENSCHAFT)
    schreiben(BT.get_graph(b, "Setzen"), W_SETZEN_N)
    kompilieren(P_WROW)
    speichern()


if ABSCHNITT == "s7n_bereit":   # Paket-Fehler: ReadyL blieb nach einem „nicht bereit“ für immer falsch -> am Anfang zurücksetzen
    b = unreal.load_asset(LOBBY)
    schreiben(BT.get_graph(b, "Is Everybody Ready"), """(fn IsEverybodyReady (Players)
  (Variables|Default|SetReadyL true)
  (bind _array_element (Utilities|Array|ForEachLoopwithBreak Players)
    (:LoopBody
      (if (!= _array_element (Game|GetPlayerController 0))
        (if (not (Class|BPCLobbyComponent|GetIsReady (Class|BFLLobby|GetLobbyComponent _array_element)))
          (Variables|Default|SetReadyL false))))
    (:Completed
      (return (Variables|Default|GetReadyL)))))""")
    meine.append(LOBBY)
    kompilieren(LOBBY)
    speichern()


if ABSCHNITT == "s7n_laden":   # Laden aus der Pause (Welt ohne Lobby): Server-Reise
    b = unreal.load_asset(P_SAVE)
    meine.append(P_SAVE)
    schreiben(BT.get_graph(b, "Laden"), S_LADEN)
    kompilieren(P_SAVE)
    speichern()


if ABSCHNITT == "s5n_hilfetext":   # Hilfe-Texte neu auf den CDO (Q/E an der Rucksack-Seite)
    b = unreal.load_asset(P_HELP)
    cdo = unreal.get_default_object(b.generated_class())
    cdo.set_editor_property("Textliste", [s[2] for s in HILFE_SEITEN])
    meine.append(P_HELP)
    kompilieren(P_HELP)
    print(TAG, "Rucksack-Seite", cdo.get_editor_property("Textliste")[6][:40])
    speichern()


# ===================== Nacharbeit Schritt 8: Siegel folgt der Deckkraft des schwarzen Grunds (W_Black, W_FadeFromBlack) =====================
P_BLACK = "/Game/Ash/UI/Lobby/W_Black"
P_FADE = "/Game/Ash/UI/W_FadeFromBlack"


def siegel_folgen(bp, grund):
    """Funktion SiegelFolgen + Tick-Ereignis als einzelne Knoten (der Ereignisgraph des Pakets bleibt sonst unberührt)."""
    b = unreal.load_asset(bp)
    vk = "Variables|" + bp.rsplit("/", 1)[1] + "|Get"
    code = f"""(fn SiegelFolgen ()
  (bind (r g bl a) (Utilities|Struct|BreakLinearColor (Class|Image|GetColorandOpacity :self ({vk}{grund}))))
  (Widget|SetRenderOpacity ({vk}AshSiegel) (* (Widget|GetRenderOpacity ({vk}{grund})) a)))"""
    eg0 = BT.get_graph(b, "EventGraph")
    for n in BT.find_nodes(eg0, ""):   # alte Aufrufe (ggf. auf die Funktion eines anderen Widgets aufgelöst) weg
        if str(BT.get_node_infos([n])[0].type_id).endswith("|SiegelFolgen"):
            BT.delete_node(n)
    for n in (grund, "AshSiegel"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    graph_neu(b, "SiegelFolgen")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "SiegelFolgen"), code)
    eg = BT.get_graph(b, "EventGraph")
    ticks = [n for n in BT.find_nodes(eg, "") if "EventTick" in str(BT.get_node_infos([n])[0].type_id)]
    if ticks:
        tick = ticks[0]
    else:
        tick = BT.create_node(eg, "AddEvent|UserInterface|EventTick", unreal.IntPoint(-800, 1400))
    ti = BT.get_node_infos([tick])[0]
    aus = next(p for p in ti.output_pins if str(p.name) == "then")
    if not list(aus.connected_pins):
        ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(eg, "SiegelFolgen")]
        ruf = BT.create_node(eg, [i for i in ids if i.endswith("|SiegelFolgen")][0], unreal.IntPoint(-400, 1400), b.generated_class())
        ri = BT.get_node_infos([ruf])[0]
        BT.connect_pins(aus.pin_id, next(p for p in ri.input_pins if str(p.name) == "execute").pin_id)
    meine.append(bp)
    kompilieren(bp)


if ABSCHNITT == "s8n_siegel":
    siegel_folgen(P_BLACK, "Background")
    # W_FadeFromBlack: Siegel mittig wie in W_Black, folgt dem schwarzen Bild
    bp = P_FADE
    if not w_(bp, "AshSiegel"):
        s = add(bp, C["Image"], "AshSiegel", "CanvasPanel_0")
        image(s, brush(res=f"{MENUS}/T_AshMenuLogo", size=(96, 96)))
        cs = s.get_editor_property("slot")
        cs.set_anchors(unreal.Anchors(minimum=unreal.Vector2D(0.5, 0.5), maximum=unreal.Vector2D(0.5, 0.5)))
        cs.set_alignment(unreal.Vector2D(0.5, 0.5))
        cs.set_position(unreal.Vector2D(0, 0))
        cs.set_size(unreal.Vector2D(96, 96))
        vis(s, "HIT_TEST_INVISIBLE")
    # Ereignisgraph klein und vollständig lesbar -> neu schreiben, Tick ruft SiegelFolgen
    b = unreal.load_asset(bp)
    for n in ("Image_28", "AshSiegel"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    graph_neu(b, "SiegelFolgen")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "SiegelFolgen"), """(fn SiegelFolgen ()
  (bind (r g bl a) (Utilities|Struct|BreakLinearColor (Class|Image|GetColorandOpacity :self (Variables|W_FadeFromBlack|GetImage_28))))
  (Widget|SetRenderOpacity (Variables|W_FadeFromBlack|GetAshSiegel) (* (Widget|GetRenderOpacity (Variables|W_FadeFromBlack|GetImage_28)) a)))""")
    schreiben(eg, """(event UserInterface|EventConstruct
  (bind _hud (PlayerController|Player|BPIGetMainUI(Message) (Game|GetPlayerController 0)))
  (Widget|SetVisibility _hud "Collapsed")
  (UserInterface|Animation|PlayAnimation :InAnimation (Variables|Animations|GetAnim_Blend) :StartAtTime 0.0 :NumLoopsToPlay 1 :PlaybackSpeed 0.5)
  (Utilities|FlowControl|Delay 5.000000)
  (Widget|RemoveFromParent)
  (Utilities|FlowControl|Delay 3.000000)
  (bind _hud_1 (PlayerController|Player|BPIGetMainUI(Message) (Game|GetPlayerController 0)))
  (Widget|SetVisibility _hud_1 "SelfHitTestInvisible"))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (CallFunction|SiegelFolgen))""")
    meine.append(bp)
    kompilieren(bp)
    speichern()


# ===================== Nacharbeit Schritt 7 Teil 2: Menüs nur Klicken (S7even 08.11.) =====================
# Tasten-Kästchen an Einträgen und Knöpfen sowie die Tastenzeile unten aus; Tastatur bleibt bedienbar.
if ABSCHNITT == "s7v_tasten":
    for bp in (f"{MENUS}/WBP_AshMainMenu", f"{MENUS}/WBP_AshPauseMenu", P_LAGER,   # Menü-Fenster: nur die Knopf-Kästchen
               P_COOP, f"{MENUS}/WBP_AshSaveWindow", f"{MENUS}/WBP_AshSettings"):
        for name, klasse, eltern, sicht in baum(bp):
            w = w_(bp, name)
            if klasse == "WBP_AshMenuItem_C":
                if str(w.get_editor_property("TasteZeichen")):
                    w.set_editor_property("TasteZeichen", unreal.Text(""))
                    print(TAG, bp.rsplit("/", 1)[1], "Zeichen leer", name)
            elif (name.startswith("Taste") and eltern == "Unten") or name.endswith("Taste") or (name == "Waehlen") or (name.endswith("Wort") and eltern == "Unten"):
                if sicht != "COLLAPSED":
                    vis(w, "COLLAPSED")
                    print(TAG, bp.rsplit("/", 1)[1], "aus", name, eltern)
        meine.append(bp)
        kompilieren(bp)
    speichern()


# Rote Fehlertexte nie im Bild: Minikarte/Großkarte melden „No Map Data Actor“ nur noch ins Log (L_AshLobby hat keine Kartendaten).
if ABSCHNITT == "s7v_minimap":
    for bp in ("/Game/Ash/UI/W_Minimap", "/Game/Ash/UI/W_Bigmap"):
        b = unreal.load_asset(bp)
        for g in BT.list_graphs(b):
            for ni in BT.get_node_infos(BT.find_nodes(g, "")):
                if "PrintString" not in str(ni.type_id):
                    continue
                pins = {str(p.name): p for p in ni.input_pins}
                if "No Map Data" in str(getattr(pins.get("InString"), "value", "")):
                    BT.set_pin_value(pins["bPrintToScreen"].pin_id, "false")
                    print(TAG, bp.rsplit("/", 1)[1], g.get_name(), "PrintString nur Log")
        meine.append(bp)
        kompilieren(bp)
    speichern()


# Online-Bibliothek: Name und Bild waren Platzhalter („Player“, Paket-Bild). Jetzt Steam-Name/-Bild, sonst Rechner-Name und Ash-Siegel.
P_ONL = "/Game/Ash/Core/Libraries/BFL_OnlineSystem"
ONL_NAME = """(fn GetPlayerName (Controller)
  (bind st (Class|Controller|GetPlayerState :self Controller))
  (Utilities|IsValid st
    (:"Is Valid"
      (bind roh (PlayerState|GetPlayerName st))
      (bind i (Utilities|String|FindSubstring roh "-" false true -1))
      (if (and (> i 0) (>= (- (Utilities|String|Len roh) i) 12))   ; ohne Steam: Rechner-Name mit Kennungs-Anhang
        (if (Pawn|IsLocalController :self Controller)
          (return (Utilities|Platform|GetPlatformUserName))
          (else
            (return (Utilities|String|Left roh i))))
        (else
          (return roh))))
    (:"Is Not Valid"
      (return "Spieler"))))"""
ONL_NAME_S = """(fn GetPlayerNameFromString ()
  (bind n (Online|AdvancedFriends|SteamAPI|GetSteamPersonaName (Online|AdvancedFriends|SteamAPI|CreateSteamIDFromString "")))
  (return (select (Utilities|String|IsEmpty n) "Spieler" n)))"""
ONL_ICON = f"""(fn GetPlayerIcon ()
  (bind ps0 (Utilities|Array|Get(acopy) (Class|GameStateBase|GetPlayerArray (Game|GetGameState)) 0))   ; Gastgeber hat Kennung „demo“: sein Spielerzustand steht zuerst
  (bind id (select (Utilities|String|EqualExactly(String) "§UID§" "demo") (Online|AdvancedSessions|PlayerInfo|PlayerID|GetUniqueNetIDFromPlayerState ps0) (Online|AdvancedFriends|SteamAPI|CreateSteamIDFromString "§UID§")))
  (Online|AdvancedFriends|SteamAPI|GetSteamFriendAvatar id
    (:OnSuccess
      (return _returnvalue))
    (:AsyncLoading   ; Steam lädt das Bild noch: Siegel, W_LobbyInfo fragt später erneut
      (return "{MENUS}/T_AshMenuLogo.T_AshMenuLogo"))
    (:OnFailure
      (return "{MENUS}/T_AshMenuLogo.T_AshMenuLogo"))))"""

# Kennung war fest „demo“ für alle: Lobby-Plätze fanden immer den ersten Platz (Bereit-Schild beim falschen Spieler),
# Rauswerfen und Spielerdaten trafen alle. Gastgeber bleibt „demo“ (alte Spielstände laden weiter), Gäste bekommen ihre Netz-Kennung.
ONL_UID = """(fn GetPlayerUniqueID (Controller)
  (if (and (Networking|HasAuthority Controller) (Pawn|IsLocalController :self Controller))
    (return "demo")
    (else
      (bind st (Class|Controller|GetPlayerState :self Controller))
      (Utilities|IsValid st
        (:"Is Valid"
          (bind s (Online|AdvancedSessions|UniqueNetId|UniqueNetIdtoString (Online|AdvancedSessions|PlayerInfo|PlayerID|GetUniqueNetIDFromPlayerState st)))
          (return (select (Utilities|String|IsEmpty s) (PlayerState|GetPlayerName st) s)))
        (:"Is Not Valid"
          (return ""))))))"""

if ABSCHNITT == "s7v_online":
    b = unreal.load_asset(P_ONL)
    for gn, code in (("Get Player Name", ONL_NAME), ("Get Player Name From String", ONL_NAME_S), ("Get Player Icon", ONL_ICON), ("Get Player Unique ID", ONL_UID)):
        g = BT.get_graph(b, gn)
        leeren(g)
        schreiben(g, code)
        if gn not in ("Get Player Name", "Get Player Unique ID"):   # Parameter mit Leerzeichen lässt sich in der DSL nicht nennen: Pin von Hand verbinden
            ns = BT.get_node_infos(BT.find_nodes(g, ""))
            ein = next(p for n in ns if str(n.type_id).startswith("|Get") for p in n.output_pins if str(p.name) == "Unique ID")
            ziele = [p for n in ns for p in n.input_pins if str(getattr(p, "value", "")) == "§UID§"]
            if not ziele:   # alte Form ohne Platzhalter
                ziele = [next(p for n in ns if "CreateSteamIDFromString" in str(n.type_id) for p in n.input_pins if str(p.type_id) == "String")]
            for z in ziele:
                BT.connect_pins(ein.pin_id, z.pin_id)
            print(TAG, gn, "Kennung verbunden", len(ziele))
        print(TAG, "zurück", str(BT.read_graph_dsl(BT.get_graph(b, gn))).replace("\n", " ")[:900])
    meine.append(P_ONL)
    kompilieren(P_ONL)
    speichern()


# Schild über den Figuren: Steam-Bild groß und nachladen (Steam liefert das Bild oft erst nach einem Moment).
INFO_BILD = """(fn BildNach ()
  (bind tex (Class|BFLOnlineSystem|GetPlayerIcon (Variables|Default|GetUniqueID)))   ; Bild setzen: Knoten von Hand (Name doppelt bei Border/Image)
  (if (< (Variables|Default|GetBildVersuche) 5)
    (Variables|Default|SetBildVersuche (+ (Variables|Default|GetBildVersuche) 1))
    (Utilities|Time|SetTimerbyFunctionName self "BildNach" 1.0 false)))"""

if ABSCHNITT == "s7v_lobbyinfo":
    b = unreal.load_asset(P_ONL)
    g = BT.get_graph(b, "Get Player Icon")
    for n in BT.get_node_infos(BT.find_nodes(g, "")):
        for p in n.input_pins:
            if str(p.name) == "AvatarSize":
                BT.set_pin_value(p.pin_id, "SteamAvatar_Large")
    meine.append(P_ONL)
    kompilieren(P_ONL)
    w = unreal.load_asset(P_INFO)
    variable(P_INFO, "BildVersuche", "int")
    if "BildNach" not in [x.get_name() for x in BT.list_graphs(w)]:
        BT.add_function_graph(w, "BildNach")
    BT.compile_blueprint(w, True)
    gb = BT.get_graph(w, "BildNach")
    leeren(gb)
    schreiben(gb, INFO_BILD)
    ns = BT.get_node_infos(BT.find_nodes(gb, ""))
    n1 = next(n for n in ns if str(n.type_id).endswith("|GetPlayerIcon"))   # reine Funktion
    then1 = next(p for n in ns if str(n.type_id) == "|BildNach" for p in n.output_pins if str(p.name) == "then")
    weiter = list(then1.connected_pins)[0]
    ret = next(p for p in n1.output_pins if str(p.type_id).startswith("Texture"))
    sb = BT.get_node_infos([BT.create_node(gb, "Appearance|SetBrushfromTexture", unreal.IntPoint(400, 200), unreal.Image.static_class())])[0]
    gv = BT.get_node_infos([BT.create_node(gb, "Variables|W_LobbyInfo|GetPlayerIcon", unreal.IntPoint(200, 300))])[0]
    sp = {str(p.name): p for p in sb.input_pins}
    print(TAG, "Pins", list(sp), [str(p.name) for p in gv.output_pins])
    BT.connect_pins(then1.pin_id, sp["execute"].pin_id)
    BT.connect_pins(next(p for p in sb.output_pins if str(p.name) == "then").pin_id, weiter)
    BT.connect_pins(gv.output_pins[0].pin_id, sp["self"].pin_id)
    BT.connect_pins(ret.pin_id, sp["Texture"].pin_id)
    eg = BT.get_graph(w, "EventGraph")
    setz = [n for n in BT.get_node_infos(BT.find_nodes(eg, "")) if "SetBrushFromTexture" in str(n.type_id)][0]
    aus = next(p for p in setz.output_pins if str(p.name) == "then")
    if not list(aus.connected_pins):
        ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(eg, "BildNach")]
        print(TAG, "Typen", ids)
        ruf = BT.create_node(eg, [i for i in ids if i.endswith("|BildNach")][0], unreal.IntPoint(1400, 0))
        ri = BT.get_node_infos([ruf])[0]
        BT.connect_pins(aus.pin_id, next(p for p in ri.input_pins if str(p.name) == "execute").pin_id)
    meine.append(P_INFO)
    kompilieren(P_INFO)
    print(TAG, "EG", str(BT.read_graph_dsl(eg)).replace("\n", " ")[:600])
    speichern()


# Freie Plätze: weißes „+“ wird Ash-Knopf mit „+“ (Cinzel, Gold) und „Freund einladen“ (Oswald); Logik bleibt.
P_PLUS = "/Game/Ash/UI/Lobby/W_InvitePlusButton"
if ABSCHNITT == "s7v_plus":
    bp = P_PLUS
    btn = w_(bp, "btnInvite")
    btn.set_editor_property("widget_style", knopf_stil(False))
    if not w_(bp, "Inhalt"):
        btn.clear_children()   # alter Text „+“ raus (Knopf nimmt nur ein Kind)
    vb = add(bp, C["VerticalBox"], "Inhalt", "btnInvite")
    slot(vb, pad=(18, 8, 18, 10), h="CENTER", v="CENTER")
    pl = add(bp, C["TextBlock"], "Plus", "Inhalt")
    text(pl, "+", font("F_AshCinzel", "SemiBold", 34), HELL, shadow=SCHATTEN)
    slot(pl, h="CENTER")
    sb = w_(bp, "SizeBox_0")   # war 50 x 50: Text lief heraus
    sb.set_editor_property("width_override", 190.0)
    sb.set_editor_property("height_override", 96.0)
    fe = add(bp, C["TextBlock"], "FreundText", "Inhalt")
    text(fe, "Freund einladen", font("F_AshOswald", "Regular", 13, 60), lin("#ECE4D2"), upper=True, shadow=SCHATTEN)
    slot(fe, h="CENTER")
    for e in baum(bp):
        print(TAG, e)
    meine.append(bp)
    kompilieren(bp)
    # Lobby-Platz: Einladungs-Widget in natürlicher Größe zeichnen (war fest 50 x 50)
    pod = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    for h in sds.k2_gather_subobject_data_for_blueprint(pod):
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(sds.k2_find_subobject_data_from_handle(h))
        if isinstance(o, unreal.WidgetComponent) and o.get_name().startswith("Invite"):
            o.set_editor_property("draw_at_desired_size", True)
    meine.append("/Game/Ash/Core/BP_LobbyPod")
    kompilieren("/Game/Ash/Core/BP_LobbyPod")
    speichern()


# L_AshLobby: neuzeitliche Requisiten (Waffen, Munition, Militärkisten, Autowracks, Strommasten, Müll, Buggy) ausblenden.
# Nur ausgeblendet und in den Ordner „Ausgeblendet_Neuzeit“ gelegt, nichts gelöscht; Lagerfeuer, Häuser, Holz und Werkzeug bleiben.
NEUZEIT = ("SM_AK47", "SM_AmmoCrate", "SM_CarRuin", "SM_Dumpster", "SM_ElectricColumn", "SM_FuelTank", "SM_GasCanister",
           "SM_GreaseGun", "SM_LootCrate", "SM_MilitaryTent", "SM_OilBarrel", "SM_Parachute", "SM_PistolBullet",
           "SM_PistolMagazine", "SM_RustyTransformator", "SM_Scope_4X", "SM_TrashCan", "SM_TrashPile", "SM_WoodenMilitaryBox",
           "SM_Bandage")
NEUZEIT_LABEL = ("SK_Buggy", "SK_Scar", "SK_Colt", "SK_Glock", "SM_MagazineItem", "SM_RifleAmmo", "SM_SniperAmmo",
                 "P_ExhaustSmoke", "Engine_Speed")
if ABSCHNITT == "s7v_requisiten":
    unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshLobby")
    n = 0
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        m = ""
        for comp in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = comp.get_editor_property("static_mesh")
            if sm:
                m = sm.get_name()
        if any(m.startswith(k) for k in NEUZEIT) or any(a.get_actor_label().startswith(k) for k in NEUZEIT_LABEL):
            a.set_actor_hidden_in_game(True)
            a.set_actor_enable_collision(False)
            a.set_folder_path("Ausgeblendet_Neuzeit")
            for comp in a.get_components_by_class(unreal.ActorComponent):
                if isinstance(comp, (unreal.AudioComponent, unreal.ParticleSystemComponent)):
                    comp.set_editor_property("auto_activate", False)
            n += 1
            print(TAG, "aus", a.get_actor_label(), m)
    print(TAG, "ausgeblendet", n)
    unreal.EditorLoadingAndSavingUtils.save_current_level()
    unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshTests")


# Band-Breite je Verwendung (S7even 08.11.: „Freunde einladen“ und „Welt-Einstellungen“ liefen über die Bandlinie).
# Linien hängen jetzt rechts (gleicher Abstand zur Kante wie vorher bei 518 px), Breite ist eine Eigenschaft (Standard 518), das Lager nimmt 620.
BAND_EG_B = BAND_EG.replace("""(event UserInterface|EventPreConstruct (IsDesignTime)
""", """(event UserInterface|EventPreConstruct (IsDesignTime)
  (Layout|SizeBox|SetWidthOverride (Variables|WBP_AshMenuBand|GetBandBreite) (Variables|Default|GetBreite))
""")
assert BAND_EG_B != BAND_EG
if ABSCHNITT == "s7v_band":
    bp = P_BAND
    for n, rechts in (("Linie1", 72), ("Linie2", 67)):
        slot(w_(bp, n), pad=(0, 76, rechts, 76), h="RIGHT")
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.BandBreite"), bIsVariable=True)
    variable(bp, "Breite", "float", editierbar=True)
    b = unreal.load_asset(bp)
    BT.compile_blueprint(b, True)
    unreal.get_default_object(b.generated_class()).set_editor_property("Breite", 518.0)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, BAND_EG_B)
    meine.append(bp)
    kompilieren(bp)
    for nutzer in (P_MAIN, f"{MENUS}/WBP_AshPauseMenu", P_LAGER):
        bw = w_(nutzer, "Band")
        if bw:
            bw.set_editor_property("Breite", 620.0 if nutzer == P_LAGER else 518.0)
            meine.append(nutzer)
            kompilieren(nutzer)
            print(TAG, "Band", nutzer.rsplit("/", 1)[1], bw.get_editor_property("Breite"))
    speichern()


if ABSCHNITT == "s7v_takt":   # Orte je Karte (Testkarte schrieb ihren Ort in DefaultServerSave, L_AshWorld versetzte die Figur dorthin -> Sturz)
    b = unreal.load_asset(P_WELT)
    g = BT.get_graph(b, "Takt")
    leeren(g)
    schreiben(g, eigen(W_TAKT, "W"))
    meine.append(P_WELT)
    kompilieren(P_WELT)
    d = str(BT.read_graph_dsl(g))
    print(TAG, "Takt", d[d.find("(for _index"):][:700].replace(chr(10), " "))
    speichern()


if ABSCHNITT == "s7v_abdunklung":   # Koop-Fenster: Abdunklung wie Fenstergrund (Überwacher Schritt 7: 0,55 -> 0,94)
    image(w_(P_COOP, "Abdunklung"), brush(tint=lin("#08080A", 0.94)))
    meine.append(P_COOP)
    kompilieren(P_COOP)
    speichern()



if ABSCHNITT == "s7v_countdown":   # große weiße Paket-Zahl unsichtbar; Sichtbarkeit bleibt, das Lager liest sie für „Aufbruch in N“
    w = w_(LOBBY, "txtCountdown")
    w.set_editor_property("render_opacity", 0.0)
    meine.append(LOBBY)
    kompilieren(LOBBY)
    speichern()


# L_AshLobby: vier Plätze ganz im Bild rechts vom Band (Kamera „CameraActor“, Sichtfeld 40°; Band endet bei −7°, rechter Rand +20°).
# Vorher drei Plätze, der dritte bei +17° halb abgeschnitten, Platz für Spieler 4 fehlte. Winkel relativ zur Kamera, Abstand in cm.
POD_ZIELE = {"BP_LobbyPod5": (-4.5, 820, -100.0), "BP_LobbyPod3": (1.8, 800, -87.0), "BP_LobbyPod4": (15.0, 760, -65.0)}
if ABSCHNITT == "s7v_pods":
    import math
    unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshLobby")
    akt = {a.get_actor_label(): a for a in unreal.EditorLevelLibrary.get_all_level_actors()}
    cam = akt["CameraActor"]
    cl, cy = cam.get_actor_location(), cam.get_actor_rotation().yaw
    if "BP_LobbyPod5" not in akt:
        neu = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).duplicate_actor(akt["BP_LobbyPod3"])
        neu.set_actor_label("BP_LobbyPod5")
        akt["BP_LobbyPod5"] = neu
    z = akt["BP_LobbyPod3"].get_actor_location().z
    for name, (rel, dist, yaw) in POD_ZIELE.items():
        d = math.radians(cy + rel)
        a = akt[name]
        a.set_actor_location(unreal.Vector(cl.x + math.cos(d) * dist, cl.y + math.sin(d) * dist, z), False, False)
        a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False)
        print(TAG, name, a.get_actor_location())
    unreal.EditorLoadingAndSavingUtils.save_current_level()


# Rauswerfen im Ash-Stil: Knopf am Gast-Schild gold „×“, Rückfrage im Fensterkasten des Lagers (vorher rotes Paket-× ohne Rückfrage).
L_RAUS_FN = f"""(fn RauswurfFragen (Id Name)
  (Variables|Default|SetRausId Id)
  (Widget|SetText(Text) ({VL}RausText) (Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|Append "„" Name) "“ aus dem Lager entfernen?")))
  (Widget|SetVisibility ({VL}RausFrage) "Visible"))"""
L_RAUS_EV = f"""

(event Custom|RausJa
  (Class|BPCLobbyComponent|IssueKickPlayer {LC_KOMP} (Variables|Default|GetRausId))
  (Widget|SetVisibility ({VL}RausFrage) "Collapsed"))

(event Custom|RausNein
  (Widget|SetVisibility ({VL}RausFrage) "Collapsed"))"""
L_EG_R = L_EG.replace("""  (CallFunction|MenueZeigen :An false)
""", f"""  (Button|Event|BindEventtoOnClicked :self ({VL}RausJa))
  (Button|Event|BindEventtoOnClicked :self ({VL}RausNein))
  (CallFunction|MenueZeigen :An false)
""", 1) + L_RAUS_EV
assert L_EG_R.count("BindEventtoOnClicked") == 2
L_OFFEN = f'(Widget|IsVisible ({VL}RausFrage))'
L_KEY_R = L_KEY.replace(f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (if (Widget|Panel|HasAnyChildren""", f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (if {L_OFFEN}
    (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
      (:Accept (Class|BPCLobbyComponent|IssueKickPlayer {LC_KOMP} (Variables|Default|GetRausId)) (Widget|SetVisibility ({VL}RausFrage) "Collapsed") {H})
      (:Back (Widget|SetVisibility ({VL}RausFrage) "Collapsed") {H})
      (:Invalid {H}))
    (elif (Widget|Panel|HasAnyChildren""", 1)
L_KEY_R = L_KEY_R[:-1] + "))"   # elif-Zweig schließen
L_MAUS_R = L_MAUS.replace(f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if (Widget|IsHovered""", f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if {L_OFFEN}
    {H}
    (elif (Widget|IsHovered""", 1)
L_MAUS_R = L_MAUS_R[:-1] + "))"
I_KICK = """(fn KickFragen ()
  (bind l (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Menus/WBP_AshLager.WBP_AshLager_C") 0))
  (Utilities|IsValid l
    (:"Is Valid"
      (Class|WBPAshLager|RauswurfFragen :self l :Id (Variables|Default|GetUniqueID) :Name (Utilities|String|ToString(Text) (Widget|GetText(Text) (Variables|W_LobbyInfo|GetPlayerName)))))
    (:"Is Not Valid")))"""

if ABSCHNITT == "s7v_raus":
    bp = P_LAGER
    if not w_(bp, "RausFrage"):
        rf = add(bp, C["Border"], "RausFrage", "Wurzel")
        rf.set_editor_property("background", brush(tint=lin("#08080A", 0.70)))
        rf.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        rf.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
        slot(rf, h="FILL", v="FILL")
        rb = add(bp, C["SizeBox"], "RausBreite", "RausFrage")
        rb.set_width_override(460)
        add(bp, f"{bp_pfad(P_FRAME)}_C", "RausRahmen", "RausBreite")
        reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.RausRahmen"),
            slotName="Inhalt", widgetClass=ref(C["VerticalBox"]), widgetName="RausInhalt")
        t = add(bp, C["TextBlock"], "RausText", "RausInhalt")
        text(t, "", font("F_AshSourceSans", "Regular", 15), lin("#ECE4D2"), wrap=True)
        kb = add(bp, C["HorizontalBox"], "RausKnoepfe", "RausInhalt")
        slot(kb, pad=(0, 17, 0, 0), h="RIGHT")
        knopf(bp, "RausNein", "RausKnoepfe", "Zurück", None)
        knopf(bp, "RausJa", "RausKnoepfe", "Entfernen", None, haupt=True)
        slot(w_(bp, "RausJa"), pad=(10, 0, 0, 0))
    w_(bp, "RausRahmen").set_editor_property("Titel", unreal.Text("Spieler entfernen"))
    vis(w_(bp, "RausFrage"), "COLLAPSED")
    for n in ("RausFrage", "RausText", "RausJa", "RausNein"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    variable(bp, "RausId", "string")
    b = unreal.load_asset(bp)
    leeren(BT.get_graph(b, "EventGraph"))   # halbe Bind-Knoten aus einem abgebrochenen Lauf weg
    graph_neu(b, "RauswurfFragen", [("Id", "string", True), ("Name", "string", True)])
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "RauswurfFragen"), L_RAUS_FN)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    try:
        schreiben(eg, L_EG_R)
    except RuntimeError as e:   # Delegat-Pins werden gleich danach verbunden
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    print(TAG, "EG", str(BT.read_graph_dsl(eg))[-400:].replace(chr(10), " "))
    knopf_delegaten(eg, {"GetRausJa": "CustomEvent", "GetRausNein": "CustomEvent_0"})   # Typ-Kennung der Ereignisse in Code-Reihenfolge
    BT.compile_blueprint(b, True)
    schreiben(graph_neu(b, "OnKeyDown"), L_KEY_R)
    schreiben(graph_neu(b, "OnMouseButtonDown"), L_MAUS_R)
    meine.append(bp)
    kompilieren(bp)
    # Schild: Knopf gold „×“, Klick fragt im Lager nach
    ip = P_INFO
    k = w_(ip, "btnKick")
    k.set_editor_property("widget_style", knopf_stil(False))
    if not w_(ip, "KickText"):
        kt = add(ip, C["TextBlock"], "KickText", "btnKick")
        text(kt, "×", font("F_AshCinzel", "SemiBold", 15), HELL)
        slot(kt, pad=(6, 0, 6, 1), h="CENTER", v="CENTER")
    wi = unreal.load_asset(ip)
    graph_neu(wi, "KickFragen")
    BT.compile_blueprint(wi, True)
    schreiben(BT.get_graph(wi, "KickFragen"), I_KICK)
    ieg = BT.get_graph(wi, "EventGraph")
    knoten = BT.find_nodes(ieg, "")
    infos = BT.get_node_infos(knoten)
    ev = next(i for i, n in enumerate(infos) if "btnKick" in str(n.type_id) and "OnClicked" in str(n.type_id))
    then = next(p for p in infos[ev].output_pins if str(p.name) == "then")
    besucht, warte = {}, [knoten[ev]]   # alte Kette (direktes Rauswerfen) hinter dem Klick-Ereignis entfernen
    while warte:
        c = warte.pop()
        if c.get_path_name() in besucht:
            continue
        besucht[c.get_path_name()] = c
        for pin in c.list_all_pins():
            for cp in pin.list_connected_pins():
                warte.append(cp.get_owning_node())
    for pfad, n in besucht.items():
        if n != knoten[ev]:
            BT.delete_node(n)
    ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(ieg, "KickFragen")]
    ruf = BT.get_node_infos([BT.create_node(ieg, [i for i in ids if i.endswith("|KickFragen")][0], unreal.IntPoint(600, 1200))])[0]
    BT.connect_pins(then.pin_id, next(p for p in ruf.input_pins if str(p.name) == "execute").pin_id)
    meine.append(ip)
    kompilieren(ip)
    d = str(BT.read_graph_dsl(ieg))
    print(TAG, "Kick", d[d.find("OnClicked(btnKick)") - 8:][:300].replace(chr(10), " "))
    speichern()


# Steam: Aufbruch scheiterte im echten Spiel („Already have a listen socket on P2P vport 7777“, zurück ins Hauptmenü).
# Nahtlose Reise behält die Netz-Verbindung beim Kartenwechsel; gilt für Lobby -> Welt und Laden in der Welt.
if ABSCHNITT == "s8v_reise":
    for p in ("/Game/Ash/Core/GM_Lobby", P_SGM):
        b = unreal.load_asset(p)
        unreal.get_default_object(b.generated_class()).set_editor_property("use_seamless_travel", True)
        meine.append(p)
        kompilieren(p)
        print(TAG, p, unreal.get_default_object(b.generated_class()).get_editor_property("use_seamless_travel"))
    speichern()


# Allein kein 5-s-Countdown (das Paket reist bei Countdown 0 sofort, mit Schwarzblende); mit Mitspielern bleibt er 5 s.
# Die große weiße Paket-Zahl: Farbe unsichtbar (Deckkraft allein reichte nicht, die Animation setzt sie).
ALLEIN = '(Class|BPCLobbyComponent|SetHostCountdownTime (select (> (Utilities|Array|Length (Class|GameStateBase|GetPlayerArray (Game|GetGameState))) 1) 5 0) :self (Class|BFLLobby|GetLobbyComponent (Game|GetPlayerController 0)))'
M_NEU_A = M_NEU.replace('  (Class|WLobbyMenu|StartGame :self (Variables|Default|GetLobby) :Level "L_AshWorld"))', f'  {ALLEIN}\n  (Class|WLobbyMenu|StartGame :self (Variables|Default|GetLobby) :Level "L_AshWorld"))')
M_WEITER_A = M_WEITER.replace("    (Class|WLobbyMenu|StartGame :self (Variables|Default|GetLobby) :Level lv)))", f"    {ALLEIN}\n    (Class|WLobbyMenu|StartGame :self (Variables|Default|GetLobby) :Level lv)))")
assert M_NEU_A != M_NEU and M_WEITER_A != M_WEITER
if ABSCHNITT == "s8v_allein":
    b = unreal.load_asset(P_MAIN)
    for gn, code in (("NeuesSpiel", M_NEU_A), ("Weiterspielen", M_WEITER_A)):
        g = BT.get_graph(b, gn)
        leeren(g)
        schreiben(g, code)
    meine.append(P_MAIN)
    kompilieren(P_MAIN)
    t = w_(LOBBY, "txtCountdown")
    t.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=lin("#FFFFFF", 0.0)))
    t.set_editor_property("shadow_color_and_opacity", lin("#000000", 0.0))
    meine.append(LOBBY)
    kompilieren(LOBBY)
    speichern()


# ===================== Nacharbeit Schritt 9: Karte (Fassung „Karte groß, Legende mit Häkchen“) =====================
# Eigene Kartenpunkte statt der Paket-Marker: sechs Arten mit Häkchen in der Legende, Auswahl per Klick, F Ziel, Leertaste Marker,
# Maßstab, deutsche Reiter. Grab = letzter Tod (am Spieler-Controller mitgeführt), eigener Marker übersteht Speichern und Laden.
P_BIG = "/Game/Ash/UI/W_Bigmap"
P_PIN = f"{MENUS}/WBP_AshKartenPin"
VB = "Variables|W_Bigmap|Get"
VP = "Variables|WBP_AshKartenPin|Get"
KARTE_ARTEN = [   # Name, Zeichen, Farbe, Kurztext
    ("Orte", "T_AshUI_Mark_Place", "#D9A84A", "Ein Ort mit Wappen. Hier gibt es Schutz, Handel oder Gefahr."),
    ("Lager", "T_AshUI_Mark_Flag", "#C9963E", "Ein Bett: Hier wachst du nach dem Tod wieder auf."),
    ("Mitspieler", "T_AshUI_Mark_Player", "#6FBF5A", "Ein Mitspieler aus deiner Gruppe."),
    ("Grab", "T_AshUI_Mark_Grave", "#B5AB97", "Hier bist du zuletzt gestorben. Deine Sachen liegen noch dort."),
    ("Questziel", "T_AshUI_Mark_Quest", "#F0CF7A", "Das Ziel deiner aktuellen Aufgabe."),
    ("Eigene Marker", "T_AshUI_Mark_Place", "#ECE4D2", "Dein eigener Marker. Er bleibt nach dem Speichern erhalten."),
]
BRUSHES = f"{STYLE}/Brushes"
PIN_ZEIGEN = "(fn ZeigenK ()\n" + "\n".join(
    f'  (Widget|SetRenderOpacity ({VP}I{i}) (select (== (Variables|Default|GetArt) {i}) 1.0 0.0))' for i in range(6)) + f"""
  (Widget|SetRenderOpacity ({VP}Name) (select (Utilities|Text|TextIsEmpty (Widget|GetText(Text) ({VP}Name))) 0.0 1.0)))"""

if ABSCHNITT == "s9n_pin":
    bp = P_PIN
    neues_wbp(bp)
    add(bp, C["VerticalBox"], "Wurzel")
    g = add(bp, C["SizeBox"], "Groesse", "Wurzel")
    g.set_width_override(30)
    g.set_height_override(30)
    slot(g, h="CENTER")
    add(bp, C["Overlay"], "Bilder", "Groesse")
    for i, (name, tex, farbe, _) in enumerate(KARTE_ARTEN):
        im = add(bp, C["Image"], f"I{i}", "Bilder")
        image(im, brush(res=f"{BRUSHES}/{tex}", size=(30, 30)), lin(farbe))
        slot(im, h="FILL", v="FILL")
    n = add(bp, C["TextBlock"], "Name", "Wurzel")
    text(n, "", font("F_AshSourceSans", "SemiBold", 13), lin("#ECE4D2"), shadow=SCHATTEN)
    slot(n, pad=(0, 2, 0, 0), h="CENTER")
    for x in ["Name"] + [f"I{i}" for i in range(6)]:
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{x}"), bIsVariable=True)
    variable(bp, "Art", "int")
    b = unreal.load_asset(bp)
    graph_neu(b, "ZeigenK")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "ZeigenK"), PIN_ZEIGEN)
    meine.append(bp)
    kompilieren(bp)
    speichern()


def feld(bp, name, parent, label, taste, haupt=False):
    """Klickfeld im Knopf-Stil (Border statt Button: Klicks wertet die Karte zentral aus, kein Delegat nötig)."""
    b = add(bp, C["Border"], name, parent)
    if haupt:
        b.set_editor_property("background", brush(res=f"{STYLE}/M_AshKnopfGold", draw="ROUNDED_BOX", tint=lin("#FFFFFF"), outline=(0, lin("#000000", 0))))
    else:
        b.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=KNOPF_GRUND, outline=(1, KNOPF_RAND)))
    b.set_editor_property("padding", unreal.Margin(11, 7, 11, 7))
    h = add(bp, C["HorizontalBox"], name + "Inhalt", name)
    t = add(bp, C["TextBlock"], name + "Text", name + "Inhalt")
    text(t, label, font("F_AshCinzel" if haupt else "F_AshOswald", "SemiBold" if haupt else "Regular", 13, 60), lin("#1A130A") if haupt else HELL, upper=True)
    slot(t, v="CENTER")
    if taste:
        k, _ = taste_box(bp, name + "Taste", name + "Inhalt", taste)
        slot(k, pad=(8, 0, 0, 0), v="CENTER")
    return b


if ABSCHNITT == "s9n_layout":
    bp = P_BIG
    unreal.load_asset(bp)
    # Karte nach links: rechts 25 % für die Seite
    slot(w_(bp, "CanvasPanel_0"), pad=(0, 0, 470, 0))
    vis(w_(bp, "AshTasten"), "COLLAPSED")
    vis(w_(bp, "MarkerOverlay"), "COLLAPSED")      # Paket-Marker: ersetzt durch eigene Kartenpunkte
    if not w_(bp, "AshPins"):
        po = add(bp, C["Overlay"], "AshPins", "Overlay_0")
        slot(po, h="FILL", v="FILL")
        vis(po, "SELF_HIT_TEST_INVISIBLE")
    # Ash-Rahmen um die Karte
    if not w_(bp, "AshKartenRahmen"):
        r = add(bp, C["Border"], "AshKartenRahmen", "Overlay_1")
        r.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#000000", 0.0), outline=(1, lin("#C9963E", 0.55))))
        slot(r, pad=(20, 20, 490, 20), h="FILL", v="FILL")
        vis(r, "HIT_TEST_INVISIBLE")
    # Seite rechts
    if not w_(bp, "AshSeite"):
        sb = add(bp, C["SizeBox"], "AshSeiteBreite", "Overlay_1")
        sb.set_width_override(440)
        slot(sb, pad=(0, 20, 24, 20), h="RIGHT", v="FILL")
        s = add(bp, C["Border"], "AshSeite", "AshSeiteBreite")
        s.set_editor_property("background", kasten_brush())
        s.set_editor_property("padding", unreal.Margin(22, 18, 22, 18))
        sp = add(bp, C["VerticalBox"], "AshSeiteSpalte", "AshSeite")
        t = add(bp, C["TextBlock"], "LegendeTitel", "AshSeiteSpalte")
        text(t, "Legende", font("F_AshOswald", "Regular", 15, 120), HELL, upper=True)
        slot(t, pad=(0, 0, 0, 10))
        for i, (name, tex, farbe, _) in enumerate(KARTE_ARTEN):
            z = add(bp, C["Border"], f"L{i}", "AshSeiteSpalte")
            z.set_editor_property("background", brush(tint=lin("#000000", 0.0)))
            z.set_editor_property("padding", unreal.Margin(0, 4, 0, 4))
            h = add(bp, C["HorizontalBox"], f"L{i}Zeile", f"L{i}")
            kb = add(bp, C["Border"], f"L{i}Box", f"L{i}Zeile")
            kb.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#0A0908", 0.6), outline=(1, KNOPF_RAND)))
            kb.set_editor_property("padding", unreal.Margin(4, 0, 4, 0))
            slot(kb, v="CENTER")
            hk = add(bp, C["TextBlock"], f"L{i}Haken", f"L{i}Box")
            text(hk, "✓", font("F_AshSourceSans", "SemiBold", 13), HELL)
            ic = add(bp, C["Image"], f"L{i}Bild", f"L{i}Zeile")
            image(ic, brush(res=f"{BRUSHES}/{tex}", size=(22, 22)), lin(farbe))
            slot(ic, pad=(12, 0, 8, 0), v="CENTER")
            lt = add(bp, C["TextBlock"], f"L{i}Text", f"L{i}Zeile")
            text(lt, name, font("F_AshSourceSans", "Regular", 15), lin("#ECE4D2"))
            slot(lt, v="CENTER")
        li = add(bp, C["Image"], "AshTrenner", "AshSeiteSpalte")
        image(li, brush(size=(1, 1)), lin("#C9963E", 0.45))
        slot(li, pad=(0, 16, 0, 16), h="FILL")
        gt = add(bp, C["TextBlock"], "GewTitel", "AshSeiteSpalte")
        text(gt, "Nichts gewählt", font("F_AshCinzel", "SemiBold", 20, 40), lin("#F0CF7A"))
        ga = add(bp, C["TextBlock"], "GewArt", "AshSeiteSpalte")
        text(ga, "Klicke auf einen Punkt der Karte.", font("F_AshOswald", "Regular", 13, 80), lin("#B5AB97"), upper=True)
        slot(ga, pad=(0, 4, 0, 8))
        gx = add(bp, C["TextBlock"], "GewText", "AshSeiteSpalte")
        text(gx, "", font("F_AshSourceSans", "Regular", 15), lin("#ECE4D2"), wrap=True)
        kz = add(bp, C["HorizontalBox"], "AshKnoepfe", "AshSeiteSpalte")
        slot(kz, pad=(0, 16, 0, 0))
        feld(bp, "ZielKnopf", "AshKnoepfe", "Ziel setzen", "F", haupt=True)
        feld(bp, "MarkerKnopf", "AshKnoepfe", "Marker setzen", "Leertaste")
        slot(w_(bp, "MarkerKnopf"), pad=(10, 0, 0, 0))
        fu = add(bp, C["Overlay"], "AshFuellung", "AshSeiteSpalte")
        slot(fu, fill=True)
        hi = add(bp, C["TextBlock"], "AshHinweis", "AshSeiteSpalte")
        text(hi, "Rad: zoomen · Ziehen: verschieben · Doppelklick: Marker", font("F_AshSourceSans", "Regular", 12), lin("#8D887E"), wrap=True)
        slot(hi, pad=(0, 0, 0, 10))
        mz = add(bp, C["HorizontalBox"], "AshMassstab", "AshSeiteSpalte")
        mb = add(bp, C["Image"], "MassBalken", "AshMassstab")
        image(mb, brush(size=(120, 3)), lin("#D9A84A"))
        slot(mb, v="CENTER")
        mt = add(bp, C["TextBlock"], "MassText", "AshMassstab")
        text(mt, "– m", font("F_AshOswald", "Regular", 13, 80), HELL)
        slot(mt, pad=(10, 0, 0, 0), v="CENTER")
    names = ["AshPins", "AshSeite", "GewTitel", "GewArt", "GewText", "ZielKnopf", "MarkerKnopf", "MassText"] + [f"L{i}" for i in range(6)] + [f"L{i}Haken" for i in range(6)]
    for x in names:
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{x}"), bIsVariable=True)
    meine.append(bp)
    kompilieren(bp)
    speichern()


# Grab = letzter Tod: am Spieler-Controller (BPC_AshEinstellungen, läuft auf dem eigenen Rechner) jede Sekunde mitgeführt.
# Neue Figur oder Sprung über 100 m in einer Sekunde auf derselben Karte = Tod und Wiederbelebung; der letzte Ort davor wird das Grab.
K_GRAB = """(fn GrabPruefenE ()
  (bind pc (Utilities|Casting|CastToPlayerController :Object (Components|GetOwner))
    (:then
      (if (Pawn|IsLocalController :self pc)
        (bind p (Pawn|GetControlledPawn :self pc))
        (bind karte (Game|GetCurrentLevelName true))
        (Utilities|IsValid p
          (:"Is Valid"
            (if (and (or (!= p (Variables|Default|GetLetztePawn)) (> (Math|Vector|Distance(Vector) (Transformation|GetActorLocation p) (Variables|Default|GetLetzterOrt)) 10000.0)) (Utilities|String|EqualExactly(String) karte (Variables|Default|GetLetzteKarte)))   ; neue Figur oder Wiederbelebung (Paket versetzt dieselbe Figur, Sprung über 100 m)
              (if (Variables|Default|GetHatOrt)
                (Variables|Default|SetGrabOrt (Variables|Default|GetLetzterOrt))
                (Variables|Default|SetHatGrab true)))
            (Variables|Default|SetLetztePawn p)
            (Variables|Default|SetLetzteKarte karte)
            (Variables|Default|SetLetzterOrt (Transformation|GetActorLocation p))
            (Variables|Default|SetHatOrt true))
          (:"Is Not Valid"))))
    (:CastFailed)))"""
K_EG3 = K_EG2.replace("""    (CallFunction|LagerPruefen)))""", """    (CallFunction|LagerPruefen)
    (CallFunction|GrabPruefenE)))""")
assert K_EG3 != K_EG2

if ABSCHNITT == "s9n_einst":
    b = unreal.load_asset(P_EINSTK)
    for n, t in (("LetzterOrt", "vector"), ("GrabOrt", "vector"), ("HatGrab", "bool"), ("HatOrt", "bool"), ("LetzteKarte", "string")):
        variable(P_EINSTK, n, t)
    if "LetztePawn" not in BT.list_variables(b):
        BT.add_object_variable(b, "LetztePawn", unreal.Pawn.static_class())
    graph_neu(b, "GrabPruefenE")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "GrabPruefenE"), K_GRAB)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, K_EG3)
    meine.append(P_EINSTK)
    kompilieren(P_EINSTK)
    speichern()



ART_NAMEN = '(Utilities|String|ParseIntoArray "Ort|Lager|Mitspieler|Grab|Questziel|Eigener Marker" "|" true)'
ART_TEXTE = '(Utilities|String|ParseIntoArray "' + "|".join(t[3] for t in KARTE_ARTEN) + '" "|" true)'
CP = '"/Game/Ash/World/Actors/BP_Checkpoint.BP_Checkpoint_C"'
MC_K = "(Class|BFLShortcuts|GetMissionComponent (Widget|GetOwningPlayer))"
K_POS = f"""(fn PosK (Ort)
  (bind (fx fy) (Math|Vector2D|BreakVector2D (Layout|CanvasSlot|GetSize (Slot|SlotAsCanvasSlot ({VB}FrameBorder)))))
  (bind s (/ (Class|BPMapData|GetWorldSize :self (Variables|Default|GetMapData)) (/ (+ fx fy) 2.0)))
  (bind (ox oy oz) (Math|Vector|BreakVector Ort))
  (bind (mx my) (Math|Vector2D|BreakVector2D (Class|BPMapData|GetWorldMiddleCoordinations :self (Variables|Default|GetMapData))))
  (return (Math|Vector2D|MakeVector2D (/ (- oy my) s) (/ (- mx ox) s))))"""   # wie der Paket-Pfeil: Welt-X nach oben, Welt-Y nach rechts
K_PINNEU = f"""(fn PinNeuK (Art Ziel Ort Name)
  (if (Utilities|Array|Get(acopy) (Variables|Default|GetSichtbar) Art)
    (if (>= (Variables|Default|GetZaehler) (Utilities|Array|Length (Variables|Default|GetPinListe)))
      (bind w (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshKartenPin.WBP_AshKartenPin_C" (Widget|GetOwningPlayer)))
      (bind sl (Widget|AddChildtoOverlay ({VB}AshPins) w))
      (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Center")
      (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Center")
      (Utilities|Array|Add (Variables|Default|GetPinListe) w))
    (bind p (Utilities|Array|Get(acopy) (Variables|Default|GetPinListe) (Variables|Default|GetZaehler)))
    (Class|WBPAshKartenPin|SetArt Art :self p)
    (Widget|SetText(Text) (Class|WBPAshKartenPin|GetName :self p) (Utilities|Text|ToText(String) (select (== Art 2) Name "")))
    (Class|WBPAshKartenPin|ZeigenK :self p)
    (Widget|SetVisibility p "Visible")
    (Variables|Default|SetZaehler (+ (Variables|Default|GetZaehler) 1))
    (Utilities|Array|Add (Variables|Default|GetPinZiele) Ziel)
    (Utilities|Array|Add (Variables|Default|GetPinOrte) Ort)
    (Utilities|Array|Add (Variables|Default|GetPinArten) Art)
    (Utilities|Array|Add (Variables|Default|GetPinNamen) Name)))"""
K_ORTE = [("/Game/Ash/World/Actors/BP_Safezone.BP_Safezone_C", 0, "Sicherer Ort"), ("/Game/Ash/World/Actors/BP_EnemyCamp.BP_EnemyCamp_C", 0, "Lager der Feinde"),
          ("/Game/Ash/Buildings/Blueprints/Final/BP_Bed.BP_Bed_C", 1, "Bett"),
          ("/Game/Ash/World/Actors/BP_CheckpointObjective.BP_CheckpointObjective_C", 4, "Questziel"), ("/Game/Ash/World/Actors/BP_Checkpoint.BP_Checkpoint_C", 5, "Eigener Marker")]
K_BAUEN = "(fn PinsBauenK ()\n" + f"""  (Variables|Default|SetZaehler 0)
  (Utilities|Array|Clear (Variables|Default|GetPinZiele))
  (Utilities|Array|Clear (Variables|Default|GetPinOrte))
  (Utilities|Array|Clear (Variables|Default|GetPinArten))
  (Utilities|Array|Clear (Variables|Default|GetPinNamen))
""" + "\n".join(f"""  (for a (Actor|GetAllActorsOfClass "{k}")
    (CallFunction|PinNeuK :Art {art} :Ziel a :Ort (Transformation|GetActorLocation a) :Name "{n}"))""" for k, art, n in K_ORTE) + f"""
  (bind k (Actor|GetComponentbyClass (Widget|GetOwningPlayer) "/Game/Ash/Core/Components/BPC_AshEinstellungen.BPC_AshEinstellungen_C"))
  (if (Class|BPCAshEinstellungen|GetHatGrab :self k)
    (CallFunction|PinNeuK :Art 3 :Ort (Class|BPCAshEinstellungen|GetGrabOrt :self k) :Name "Grab")
    (if (Utilities|Array|Get(acopy) (Variables|Default|GetSichtbar) 3)   ; Grab ist wichtiger: zuoberst über Markern und Orten
      (bind gp (Utilities|Array|Get(acopy) (Variables|Default|GetPinListe) (- (Variables|Default|GetZaehler) 1)))
      (bind gs (Widget|AddChildtoOverlay ({VB}AshPins) gp))
      (Layout|OverlaySlot|SetHorizontalAlignment gs "HAlign_Center")
      (Layout|OverlaySlot|SetVerticalAlignment gs "VAlign_Center")))
  (bind ps (Class|GameStateBase|GetPlayerArray (Game|GetGameState)))
  (for i (range (Utilities|Array|Length ps))
    (bind st (Utilities|Array|Get(acopy) ps i))
    (bind p (PlayerState|GetPawn st))
    (Utilities|IsValid p
      (:"Is Valid"
        (if (!= p (Player|GetOwningPlayerPawn))
          (CallFunction|PinNeuK :Art 2 :Ziel p :Ort (Transformation|GetActorLocation p) :Name (Class|BFLOnlineSystem|GetPlayerName (Utilities|Casting|CastToPlayerController :Object (Pawn|GetController p))))))
      (:"Is Not Valid")))
  (bind pl (Variables|Default|GetPinListe))
  (for i (range (Utilities|Array|Length pl))
    (if (>= i (Variables|Default|GetZaehler))
      (Widget|SetVisibility (Utilities|Array|Get(acopy) pl i) "Collapsed"))))"""
K_GEWORT = f"""(fn GewOrtK ()
  (bind z (Variables|Default|GetGewZiel))
  (Utilities|IsValid z
    (:"Is Valid"
      (Variables|Default|SetGewOrt (Transformation|GetActorLocation z)))
    (:"Is Not Valid")))"""
K_SEITE = f"""(fn SeiteK ()
  (if (Variables|Default|GetHatGew)
    (CallFunction|GewOrtK)
    (bind d (/ (Math|Vector|Distance(Vector) (Transformation|GetActorLocation (Player|GetOwningPlayerPawn)) (Variables|Default|GetGewOrt)) 100.0))
    (Widget|SetText(Text) ({VB}GewTitel) (Utilities|Text|ToText(String) (Variables|Default|GetGewName)))
    (Widget|SetText(Text) ({VB}GewArt) (Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|Append (Utilities|Array|Get(acopy) {ART_NAMEN} (Variables|Default|GetGewArtNr)) " · ") (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round d)) " m"))))
    (Widget|SetText(Text) ({VB}GewText) (Utilities|Text|ToText(String) (Utilities|Array|Get(acopy) {ART_TEXTE} (Variables|Default|GetGewArtNr))))))"""
K_WAEHLEN = """(fn WaehlenK (Index)
  (Variables|Default|SetHatGew true)
  (Variables|Default|SetGewArtNr (Utilities|Array|Get(acopy) (Variables|Default|GetPinArten) Index))
  (Variables|Default|SetGewZiel (Utilities|Array|Get(acopy) (Variables|Default|GetPinZiele) Index))
  (Variables|Default|SetGewOrt (Utilities|Array|Get(acopy) (Variables|Default|GetPinOrte) Index))
  (Variables|Default|SetGewName (Utilities|Array|Get(acopy) (Variables|Default|GetPinNamen) Index))
  (CallFunction|SeiteK))"""
K_HAKEN = "(fn HakenK ()\n" + "\n".join(
    f'  (Widget|SetRenderOpacity ({VB}L{i}Haken) (select (Utilities|Array|Get(acopy) (Variables|Default|GetSichtbar) {i}) 1.0 0.0))' for i in range(6)) + ")"
K_UMSCH = """(fn UmschaltenK (Art)
  (Utilities|Array|SetArrayElem (Variables|Default|GetSichtbar) Art (not (Utilities|Array|Get(acopy) (Variables|Default|GetSichtbar) Art)) false)
  (CallFunction|HakenK)
  (CallFunction|PinsBauenK))"""
K_ZIEL = f"""(fn ZielSetzenK ()
  (if (Variables|Default|GetHatGew)
    (CallFunction|GewOrtK)
    (bind (x y z) (Math|Vector|BreakVector (Variables|Default|GetGewOrt)))
    (if (> (Utilities|Array|Length (Actor|GetAllActorsOfClass {CP})) 0)
      (Class|BPCMissionComponent|ToggleCheckpointMarker {MC_K} (Math|Vector2D|MakeVector2D x y)))
    (Class|BPCMissionComponent|ToggleCheckpointMarker {MC_K} (Math|Vector2D|MakeVector2D x y))))"""
K_HIER = f"""(fn MarkerHierK ()
  (bind (x y z) (Math|Vector|BreakVector (Transformation|GetActorLocation (Player|GetOwningPlayerPawn))))
  (Class|BPCMissionComponent|ToggleCheckpointMarker {MC_K} (Math|Vector2D|MakeVector2D x y)))"""
K_KLICK = "(fn KlickK ()\n" + "\n".join(f"""  (if (Widget|IsHovered ({VB}L{i}))
    (CallFunction|UmschaltenK :Art {i}))""" for i in range(6)) + f"""
  (if (Widget|IsHovered ({VB}ZielKnopf))
    (CallFunction|ZielSetzenK))
  (if (Widget|IsHovered ({VB}MarkerKnopf))
    (CallFunction|MarkerHierK))
  (bind pl (Variables|Default|GetPinListe))
  (for i (range (Variables|Default|GetZaehler))
    (if (Widget|IsHovered (Utilities|Array|Get(acopy) pl i))
      (CallFunction|WaehlenK :Index i))))"""
K_TICK = f"""(fn TickK (Dt)
  (if (< (Utilities|Array|Length (Variables|Default|GetSichtbar)) 6)
    (for i (range 6)
      (Utilities|Array|Add (Variables|Default|GetSichtbar) true))
    (CallFunction|HakenK))
  (Variables|Default|SetAkku (+ (Variables|Default|GetAkku) Dt))
  (if (>= (Variables|Default|GetAkku) 0.5)
    (Variables|Default|SetAkku 0.0)
    (CallFunction|PinsBauenK)
    (CallFunction|SeiteK))
  (bind (fx fy) (Math|Vector2D|BreakVector2D (Layout|CanvasSlot|GetSize (Slot|SlotAsCanvasSlot ({VB}FrameBorder)))))
  (bind m (/ (* 120.0 (/ (Class|BPMapData|GetWorldSize :self (Variables|Default|GetMapData)) (/ (+ fx fy) 2.0))) (* 100.0 (Variables|Default|GetZoom))))
  (Widget|SetText(Text) ({VB}MassText) (Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round m)) " m")))
  (bind pl (Variables|Default|GetPinListe))
  (for i (range (Variables|Default|GetZaehler))
    (bind w (Utilities|Array|Get(acopy) pl i))
    (bind z (Utilities|Array|Get(acopy) (Variables|Default|GetPinZiele) i))
    (bind gw (and (Variables|Default|GetHatGew) (and (== (Utilities|Array|Get(acopy) (Variables|Default|GetPinArten) i) (Variables|Default|GetGewArtNr)) (== z (Variables|Default|GetGewZiel)))))
    (Widget|Transform|SetRenderScale w (Math|Vector2D|MakeVector2D (select gw 1.4 1.0) (select gw 1.4 1.0)))
    (Utilities|IsValid z
      (:"Is Valid"
        (Widget|Transform|SetRenderTranslation w (CallFunction|PosK :Ort (Transformation|GetActorLocation z))))
      (:"Is Not Valid"
        (Widget|Transform|SetRenderTranslation w (CallFunction|PosK :Ort (Utilities|Array|Get(acopy) (Variables|Default|GetPinOrte) i)))))))"""
K_DOWN = f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (Variables|Default|SetDruckPos (Input|PointerEvent|GetScreenSpacePosition MouseEvent))
  (Variables|Default|SetDraggingMap (not (Widget|IsHovered ({VB}AshSeite))))
  {H})"""
K_UP = f"""(fn OnMouseButtonUp (MyGeometry MouseEvent)
  (Variables|Default|SetDraggingMap false)
  (if (< (Math|Vector2D|Distance2D (Input|PointerEvent|GetScreenSpacePosition MouseEvent) (Variables|Default|GetDruckPos)) 6.0)
    (CallFunction|KlickK))
  {H})"""
FB_POS = f"(Layout|CanvasSlot|GetPosition (Slot|SlotAsCanvasSlot ({VB}FrameBorder)))"


def _schieb(dx, dy):   # Karte um (dx, dy) verschieben; px/py = aktuelle Lage
    return f"(Layout|CanvasSlot|SetPosition (Slot|SlotAsCanvasSlot ({VB}FrameBorder)) (Math|Vector2D|MakeVector2D (+ px {dx}) (+ py {dy})))"


K_KEY = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (bind name (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))))
  (bind s (* 50.0 (Variables|Default|GetZoom)))
  (bind ms (* s -1.0))
  (bind (px py) (Math|Vector2D|BreakVector2D {FB_POS}))
  (if (Utilities|String|EqualExactly(String) name "F")
    (CallFunction|ZielSetzenK)
    {H}
    (elif (or (Utilities|String|EqualExactly(String) name "Space Bar") (Utilities|String|EqualExactly(String) name "Leertaste"))
      (CallFunction|ToggleMarker)
      {H}
      (else
        (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
          (:Accept (CallFunction|ToggleMarker) {H})
          (:Invalid
            (switch Utilities|FlowControl|Switch|SwitchonEUINavigation (Input|KeyEvent|GetKeyEventNavigationDirection InKeyEvent)
              (:Left {_schieb("s", "0.0")} {H})
              (:Right {_schieb("ms", "0.0")} {H})
              (:Up {_schieb("0.0", "s")} {H})
              (:Down {_schieb("0.0", "ms")} {H})
              (:Invalid {U}))))))))"""

if ABSCHNITT == "s9n_logik":
    bp = P_BIG
    b = unreal.load_asset(bp)
    pin = unreal.load_asset(P_PIN).generated_class()
    for n, t in (("Akku", "float"), ("Zaehler", "int"), ("GewOrt", "vector"), ("GewArtNr", "int"), ("GewName", "string"), ("HatGew", "bool"), ("DruckPos", "vector2d")):
        variable(bp, n, t)
    vs = BT.list_variables(b)
    for n, t in (("Sichtbar", "bool"), ("PinOrte", "vector"), ("PinArten", "int"), ("PinNamen", "string")):
        if n not in vs:
            BT.add_variable(b, n, t, container_type=CT.ARRAY)
    if "PinListe" not in vs:
        BT.add_object_variable(b, "PinListe", pin, container_type=CT.ARRAY)
    if "PinZiele" not in vs:
        BT.add_object_variable(b, "PinZiele", unreal.Actor.static_class(), container_type=CT.ARRAY)
    if "GewZiel" not in vs:
        BT.add_object_variable(b, "GewZiel", unreal.Actor.static_class())
    graph_neu(b, "PosK", [("Ort", "vector", True), ("Pos", "vector2d", False)])
    g = graph_neu(b, "PinNeuK", [("Art", "int", True), ("Ort", "vector", True), ("Name", "string", True)])
    if "Ziel" not in str(BT.read_graph_dsl(g)):
        BT.add_object_function_param(g, "Ziel", unreal.Actor.static_class(), True)
    for gn, params in (("PinsBauenK", []), ("GewOrtK", []), ("SeiteK", []), ("WaehlenK", [("Index", "int", True)]), ("HakenK", []),
                       ("UmschaltenK", [("Art", "int", True)]), ("ZielSetzenK", []), ("MarkerHierK", []), ("KlickK", []), ("TickK", [("Dt", "float", True)])):
        graph_neu(b, gn, params)
    BT.compile_blueprint(b, True)
    for gn, code in (("PosK", K_POS), ("PinNeuK", K_PINNEU), ("PinsBauenK", K_BAUEN), ("GewOrtK", K_GEWORT), ("SeiteK", K_SEITE), ("WaehlenK", K_WAEHLEN),
                     ("HakenK", K_HAKEN), ("UmschaltenK", K_UMSCH), ("ZielSetzenK", K_ZIEL), ("MarkerHierK", K_HIER), ("KlickK", K_KLICK), ("TickK", K_TICK)):
        schreiben(BT.get_graph(b, gn), code)
    BT.compile_blueprint(b, True)
    for gn, code in (("OnMouseButtonDown", K_DOWN), ("OnMouseButtonUp", K_UP), ("OnKeyDown", K_KEY)):
        g = BT.get_graph(b, gn)
        leeren(g)
        schreiben(g, code)
    # TickK am Anfang der Tick-Kette einhängen
    eg = BT.get_graph(b, "EventGraph")
    infos = BT.get_node_infos(BT.find_nodes(eg, ""))
    if not any(str(n.type_id).endswith("|TickK") for n in infos):
        tick = next(n for n in infos if "EventTick" in str(n.type_id))
        then = next(p for p in tick.output_pins if str(p.name) == "then")
        alt = list(then.connected_pins)
        ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(eg, "TickK")]
        ruf = BT.get_node_infos([BT.create_node(eg, [i for i in ids if i.endswith("|TickK")][0], unreal.IntPoint(-600, 900))])[0]
        dt = next(p for p in tick.output_pins if str(p.name) == "InDeltaTime")
        BT.connect_pins(then.pin_id, next(p for p in ruf.input_pins if str(p.name) == "execute").pin_id)
        BT.connect_pins(dt.pin_id, next(p for p in ruf.input_pins if str(p.name) == "Dt").pin_id)
        if alt:
            BT.connect_pins(next(p for p in ruf.output_pins if str(p.name) == "then").pin_id, alt[0])
    # Zoomzeile deutsch
    import re
    for gg in BT.list_graphs(b):
        for ni in BT.get_node_infos(BT.find_nodes(gg, "")):
            for pin_ in ni.input_pins:
                v = str(getattr(pin_, "value", "") or "")
                m = re.search(r'NSLOCTEXT\("([^"]*)", "([^"]*)", "Zoom: \{amount\}"\)$', v)
                if m:
                    BT.set_pin_value(pin_.pin_id, f'NSLOCTEXT("{m.group(1)}", "{m.group(2)}", "Zoom {{amount}}×")')
                    print(TAG, "Zoomzeile deutsch")
    meine.append(bp)
    kompilieren(bp)
    speichern()



# Eigener Marker übersteht Speichern und Laden: der Weltdaten-Takt (Server) merkt sich je Spieler und Karte den Ort des
# Paket-Ziel-Markers (BP_Checkpoint) und setzt ihn nach dem Laden einmal neu.
W_TAKT_M = W_TAKT.replace("""                (Utilities|Map|Add ({SV}GetAshOrte :self sv) n (Transformation|GetActorTransform p))""".replace("{SV}", SV), """                (Utilities|Map|Add ({SV}GetAshOrte :self sv) n (Transformation|GetActorTransform p))
                (bind cp (Class|BPCMissionComponent|GetCheckpointReference :self (Class|BFLShortcuts|GetMissionComponent (Utilities|Casting|CastToPlayerController :Object (Pawn|GetController p)))))
                (Utilities|IsValid cp
                  (:"Is Valid"
                    (Utilities|Map|Add ({SV}GetAshMarker :self sv) n (Transformation|GetActorLocation cp)))
                  (:"Is Not Valid"
                    (Utilities|Map|Remove ({SV}GetAshMarker :self sv) n)))""".replace("{SV}", SV)).replace("""                  (if gef
                    (Transformation|SetActorTransform :self p :NewTransform t)))))""", """                  (if gef
                    (Transformation|SetActorTransform :self p :NewTransform t))
                  (bind (mk mg) (Utilities|Map|Find ({SV}GetAshMarker :self sv) n))
                  (if mg
                    (Class|BPCMissionComponent|SERVERToggleCheckpointMarker (Class|BFLShortcuts|GetMissionComponent (Utilities|Casting|CastToPlayerController :Object (Pawn|GetController p))) mk true)))))""".replace("{SV}", SV))
assert W_TAKT_M.count("AshMarker") == 3, W_TAKT_M.count("AshMarker")

if ABSCHNITT == "s9n_takt":
    sv = unreal.load_asset(P_SAVSV)
    if "AshMarker" not in BT.list_variables(sv):
        BT.add_variable(sv, "AshMarker", "vector", container_type=CT.MAP)
        meine.append(P_SAVSV)
        kompilieren(P_SAVSV)
    b = unreal.load_asset(P_WELT)
    g = BT.get_graph(b, "Takt")
    leeren(g)
    schreiben(g, eigen(W_TAKT_M, "W"))
    meine.append(P_WELT)
    kompilieren(P_WELT)
    speichern()

# Reiter der Ring-Fenster deutsch (S7even: Spiel deutsch). Gilt für alle Menü-Umschaltknöpfe in den Fenstern.
REITER = {"Inventory": "Inventar", "Crafting": "Herstellen", "Skills": "Fertigkeiten", "Journal": "Tagebuch", "Map": "Karte",
          "Social": "Gruppe", "Building": "Bauen", "Storage": "Lager", "Character": "Figur", "Settings": "Einstellungen"}

if ABSCHNITT == "s9n_reiter":
    sw = "W_MenuSwitchButton_C"
    for a in ar.get_assets_by_path("/Game/Ash/UI", recursive=True):
        if str(a.asset_class_path.asset_name) != "WidgetBlueprint":
            continue
        p = str(a.package_name)
        geaendert = False
        for name, klasse, eltern, sicht in baum(p):
            if klasse != sw:
                continue
            w = w_(p, name)
            alt = str(w.get_editor_property("Text"))
            if alt in REITER:
                w.set_editor_property("Text", unreal.Text(REITER[alt]))
                print(TAG, p.rsplit("/", 1)[1], name, alt, "->", REITER[alt])
                geaendert = True
            elif alt and alt not in REITER.values():
                print(TAG, "unbekannt", p.rsplit("/", 1)[1], name, alt)
        if geaendert:
            meine.append(p)
            kompilieren(p)
    speichern()


if ABSCHNITT == "s9n_pos":   # nur die Lage der Kartenpunkte neu schreiben
    b = unreal.load_asset(P_BIG)
    g = BT.get_graph(b, "PosK")
    leeren(g)
    schreiben(g, K_POS)
    meine.append(P_BIG)
    kompilieren(P_BIG)
    speichern()



# ===================== Nacharbeit Schritt 10: Händler „Handeln mit Korb“ =====================
# Klick auf einen Eintrag legt ihn in den Korb (statt sofort zu handeln). „Handel abschließen“ (Enter) ruft je Posten die
# Paket-Ereignisse SERVER Purchase Item / SERVER Sell Item, vorher Münzprüfung; „Leeren“ (Entf). Klick auf einen Posten nimmt ihn heraus.
P_SHOP, P_SHOPI = "/Game/Ash/UI/W_Shop", "/Game/Ash/UI/W_Shop_Item"
P_TRADER = "/Game/Ash/Characters/Enemies/AI/Characters/NPC/BP_NPC_Trader"
VS = "Variables|W_Shop|Get"
VI = "Variables|W_Shop_Item|Get"
HAENDLER_NAME = "Bertold"
I_HANDELN = """(fn HandelnK ()
  (bind inv (Class|BFLShortcuts|GetInventoryComponent (Game|GetPlayerController 0)))
  (if (Variables|Default|GetPurchase)
    (Class|BPCPlayerInventoryComponent|SERVERPurchaseItem inv (Variables|Default|GetItemID) (Class|WShop|GetAsDataTable :self (Variables|Default|GetShopWidgetReference)))
    (else
      (Class|BPCPlayerInventoryComponent|SERVERSellItem inv (Variables|Default|GetItemID)))))"""
I_SELECT_NEU = """(event Custom|Select
  (UserInterface|Animation|PlayAnimation :InAnimation (Variables|Animations|GetAnim_Clicked))
  (Audio|PlaySound2D "/Game/Ash/Shared/BaseAssets/Audio/Sounds/Effects/WAV_UI_Click_01.WAV_UI_Click_01" 1.0 0.5)
  (if (Variables|Default|GetImKorb)
    (Class|WShop|AusKorbK :self (Variables|Default|GetShopWidgetReference) :Posten self)
    (else
      (Class|WShop|InKorbK :self (Variables|Default|GetShopWidgetReference) :Eintrag self))))"""
S_INKORB = f"""(fn InKorbK (Eintrag)
  (bind w (UserInterface|CreateWidget "/Game/Ash/UI/W_Shop_Item.W_Shop_Item_C" (Widget|GetOwningPlayer)))
  (Class|WShopItem|SetItemID (Class|WShopItem|GetItemID :self Eintrag) :self w)
  (Class|WShopItem|SetAmount 1 :self w)
  (Class|WShopItem|SetPrice (Class|WShopItem|GetPrice :self Eintrag) :self w)
  (Class|WShopItem|SetPurchase (Class|WShopItem|GetPurchase :self Eintrag) :self w)
  (Class|WShopItem|SetShopWidgetReference self :self w)
  (Class|WShopItem|SetImKorb true :self w)
  (Widget|Panel|AddChild ({VS}KorbListe) w)
  (if (Class|WShopItem|GetPurchase :self Eintrag)
    (Class|Text|SetColorandOpacity :self (Class|WShopItem|GetTextPrice :self w) :ColorAndOpacity "{sc('#D46A5C')}")
    (else
      (Class|Text|SetColorandOpacity :self (Class|WShopItem|GetTextPrice :self w) :ColorAndOpacity "{sc('#8FB36A')}")))
  (CallFunction|KorbZeigenK))"""
S_AUSKORB = """(fn AusKorbK (Posten)
  (Widget|RemovefromParent Posten)
  (CallFunction|KorbZeigenK))"""
S_MUENZEN = '(Default|FindItemAmount (Class|BFLShortcuts|GetInventoryComponent (Game|GetPlayerController 0)) "Cash")'
S_ZEIGEN = f"""(fn KorbZeigenK ()
  (Variables|Default|SetSumme 0)
  (bind kl ({VS}KorbListe))
  (for i (range (Widget|Panel|GetChildrenCount kl))
    (bind p (Utilities|Casting|CastToW_Shop_Item :Object (Widget|Panel|GetChildAt kl i))
      (:then
        (Variables|Default|SetSumme (+ (Variables|Default|GetSumme) (select (Class|WShopItem|GetPurchase :self p) (* (Class|WShopItem|GetPrice :self p) -1) (Class|WShopItem|GetPrice :self p)))))
      (:CastFailed)))
  (Widget|SetText(Text) ({VS}KorbSumme) (Utilities|Text|ToText(String) (Utilities|String|Append "Summe: " (Utilities|String|Append (select (>= (Variables|Default|GetSumme) 0) "+" "") (Utilities|String|Append (Utilities|String|ToString(Integer) (Variables|Default|GetSumme)) " Münzen")))))
  (Widget|SetText(Text) ({VS}KorbDanach) (Utilities|Text|ToText(String) (Utilities|String|Append "Deine Münzen danach: " (Utilities|String|ToString(Integer) (+ {S_MUENZEN} (Variables|Default|GetSumme))))))
  (Widget|SetText(Text) ({VS}KorbGrund) (Utilities|Text|ToText(String) "")))"""
S_ABSCHLUSS = f"""(fn AbschliessenK ()
  (CallFunction|KorbZeigenK)
  (if (< (+ {S_MUENZEN} (Variables|Default|GetSumme)) 0)
    (Widget|SetText(Text) ({VS}KorbGrund) (Utilities|Text|ToText(String) "Dafür reichen deine Münzen nicht."))
    (else
      (bind kl ({VS}KorbListe))
      (for i (range (Widget|Panel|GetChildrenCount kl))
        (bind p (Utilities|Casting|CastToW_Shop_Item :Object (Widget|Panel|GetChildAt kl i))
          (:then
            (Class|WShopItem|HandelnK :self p))
          (:CastFailed)))
      (Widget|Panel|ClearChildren kl)
      (CallFunction|KorbZeigenK))))"""
S_LEEREN = f"""(fn LeerenK ()
  (Widget|Panel|ClearChildren ({VS}KorbListe))
  (CallFunction|KorbZeigenK))"""
S_MAUS = f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if (Widget|IsHovered ({VS}KorbAbschluss))
    (CallFunction|AbschliessenK)
    {H}
    (elif (Widget|IsHovered ({VS}KorbLeeren))
      (CallFunction|LeerenK)
      {H}
      (else
        {U}))))"""
S_KEY = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (bind name (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))))
  (if (Utilities|String|EqualExactly(String) name "Enter")
    (CallFunction|AbschliessenK)
    {H}
    (elif (or (Utilities|String|EqualExactly(String) name "Delete") (Utilities|String|EqualExactly(String) name "Entf"))
      (CallFunction|LeerenK)
      {H}
      (else
        (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
          (:Back (Class|BPCSharedActions|CloseInventoryMenu (Class|BFLShortcuts|GetSharedActionsComponent (Game|GetPlayerController 0))) {H})
          (:Invalid {U}))))))"""
# Kopf: Händlername und Ort des nächsten Händlers (der Laden kennt nur seine Warenliste)
S_KOPF = f"""(fn KopfK ()
  (bind hs (Actor|GetAllActorsOfClass "/Game/Ash/Characters/Enemies/AI/Characters/NPC/BP_NPC_Trader.BP_NPC_Trader_C"))
  (Variables|Default|SetBestAbstand 1000000000.0)
  (for i (range (Utilities|Array|Length hs))
    (bind h (Utilities|Array|Get(acopy) hs i))
    (bind d (Math|Vector|Distance(Vector) (Transformation|GetActorLocation h) (Transformation|GetActorLocation (Player|GetOwningPlayerPawn))))
    (if (< d (Variables|Default|GetBestAbstand))
      (Variables|Default|SetBestAbstand d)
      (Widget|SetText(Text) ({VS}TextBlock_155) (Utilities|Text|ToText(Name) (Class|BPNPCBase|GetNPCName :self h)))
      (Widget|SetText(Text) ({VS}HaendlerOrt) (Utilities|Text|ToText(String) (Utilities|String|Append (Class|BPNPCTrader|GetAshOrt :self h) " · kauft und verkauft"))))))"""
# Händler dreht sich zum Spieler, der handelt (Server; Bewegung wird repliziert)
T_INTERACT = """(event InteractionSystem|EventBPI_Interaction_Interact (Instigator Flag)
  (bind pc (Utilities|Casting|CastToPlayerController :Object Instigator)
    (:then   ; zur Kamera des Spielers drehen (S7even: Händler schaut in die Kamera), Instigator ist die Spieler-Steuerung
      (bind (r p y) (Math|Rotator|BreakRotator (Math|Rotator|FindLookAtRotation (Transformation|GetActorLocation self) (Camera|GetCameraLocation (Class|PlayerController|GetPlayerCameraManager :self pc)))))
      (Transformation|SetActorRotation self (Math|Rotator|MakeRotator 0.0 0.0 y) false)
      (Class|BPCAshDialoguePlayer|OpenShop (Class|BFLShortcuts|GetPlayerDialogueComponent Instigator) self))
    (:CastFailed
      (Class|BPCAshDialoguePlayer|OpenShop (Class|BFLShortcuts|GetPlayerDialogueComponent Instigator) self))))"""
T_FLAGS = """(fn BPI_Interaction_GetFlagsData ()
  (return (Utilities|Array|MakeArray (Utilities|Struct|MakeSInteractionSystemInteractionData (Utilities|String|Append "Handeln mit " (Utilities|String|ToString(Name) (Variables|Configuration|GetNPCName))) 0.5 false))))"""

if ABSCHNITT == "s10n_haendler":
    # Händler: Ash-Name, Ort, Ausrichtung, deutscher Hinweis
    t = unreal.load_asset(P_TRADER)
    variable(P_TRADER, "AshOrt", "string", editierbar=True)
    BT.compile_blueprint(t, True)
    cdo = unreal.get_default_object(t.generated_class())
    cdo.set_editor_property("NPC Name", HAENDLER_NAME)
    cdo.set_editor_property("AshOrt", "Wegstation")
    eg = BT.get_graph(t, "EventGraph")
    leeren(eg)
    schreiben(eg, T_INTERACT)
    g = BT.get_graph(t, "BPI_Interaction_GetFlagsData")
    leeren(g)
    schreiben(g, T_FLAGS)
    meine.append(P_TRADER)
    kompilieren(P_TRADER)
    speichern()



if ABSCHNITT == "s10n_korb":
    # Eintrag: Handeln in eigene Funktion, Klick legt in den Korb bzw. nimmt heraus
    bi = unreal.load_asset(P_SHOPI)
    variable(P_SHOPI, "ImKorb", "bool")
    ist_sel = lambda t: (t.endswith("Custom|Select") or t == "|Select")   # das Klick-Ereignis, nicht der Rechenknoten Utilities|Select
    if not any(ist_sel(str(n.type_id)) for n in BT.get_node_infos(BT.find_nodes(BT.get_graph(bi, "EventGraph"), ""))):
        schreiben(BT.get_graph(bi, "EventGraph"), I_SELECT_NEU)   # nach abgebrochenem Lauf fehlt das Ereignis
    graph_neu(bi, "HandelnK")
    BT.compile_blueprint(bi, True)
    schreiben(BT.get_graph(bi, "HandelnK"), I_HANDELN)
    meine.append(P_SHOPI)
    # Laden: Korb-Spalte rechts (22 %), Kopf mit Ort
    bp = P_SHOP
    unreal.load_asset(bp)
    if not w_(bp, "KorbSpalte"):
        ks = add(bp, C["VerticalBox"], "KorbSpalte", "HorizontalBox_0")
        sl = ks.get_editor_property("slot")
        sz = sl.get_editor_property("size")
        sz.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
        sz.set_editor_property("value", 0.56)   # zwei Listen je 1,0 -> Korb etwa 22 %
        sl.set_editor_property("size", sz)
        slot(ks, pad=(16, 0, 0, 0))
        kh = add(bp, C["Border"], "KorbKopf", "KorbSpalte")
        kh.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#0E0C0B", 0.88), outline=(1, KNOPF_RAND)))
        kh.set_editor_property("padding", unreal.Margin(12, 8, 12, 8))
        kt = add(bp, C["TextBlock"], "KorbTitel", "KorbKopf")
        text(kt, "Korb", font("F_AshCinzel", "Medium", 18, 120), lin("#E6C784"), upper=True)
        kb = add(bp, C["Border"], "KorbKasten", "KorbSpalte")
        kb.set_editor_property("background", kasten_brush())
        kb.set_editor_property("padding", unreal.Margin(10, 10, 10, 10))
        slot(kb, pad=(0, 6, 0, 0), fill=True)
        kv = add(bp, C["VerticalBox"], "KorbInnen", "KorbKasten")
        kl = add(bp, C["ScrollBox"], "KorbListe", "KorbInnen")
        slot(kl, fill=True)
        for n, t, f in (("KorbSumme", "Summe: 0 Münzen", 15), ("KorbDanach", "Deine Münzen danach: –", 14), ("KorbGrund", "", 13)):
            tb = add(bp, C["TextBlock"], n, "KorbInnen")
            text(tb, t, font("F_AshSourceSans", "SemiBold" if n == "KorbSumme" else "Regular", f), lin("#D46A5C") if n == "KorbGrund" else lin("#ECE4D2"), wrap=True)
            slot(tb, pad=(0, 6, 0, 0))
        kk = add(bp, C["VerticalBox"], "KorbKnoepfe", "KorbInnen")
        slot(kk, pad=(0, 10, 0, 0))
        feld(bp, "KorbAbschluss", "KorbKnoepfe", "Handel abschließen", "Enter", haupt=True)
        feld(bp, "KorbLeeren", "KorbKnoepfe", "Leeren", "Entf")
        slot(w_(bp, "KorbLeeren"), pad=(0, 8, 0, 0))
        hinw = add(bp, C["TextBlock"], "KorbHinweis", "KorbInnen")
        text(hinw, "Klick auf eine Ware legt sie in den Korb, Klick im Korb nimmt sie heraus.", font("F_AshSourceSans", "Regular", 12), lin("#8D887E"), wrap=True)
        slot(hinw, pad=(0, 10, 0, 0))
    if not w_(bp, "HaendlerOrt"):
        ho = add(bp, C["TextBlock"], "HaendlerOrt", "CanvasPanel_0")
        text(ho, "Wegstation · kauft und verkauft", font("F_AshOswald", "Regular", 14, 80), lin("#B5AB97"), upper=True)
    lay = w_(bp, "TextBlock_155").get_editor_property("slot").get_layout()   # Ort unter dem Händlernamen
    off = lay.get_editor_property("offsets")
    lay.set_editor_property("offsets", unreal.Margin(off.left, off.top + 40, 600, 24))
    cs = w_(bp, "HaendlerOrt").get_editor_property("slot")
    cs.set_layout(lay)
    cs.set_auto_size(True)
    for n in ("KorbListe", "KorbSumme", "KorbDanach", "KorbGrund", "KorbAbschluss", "KorbLeeren", "HaendlerOrt", "TextBlock_155"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    b = unreal.load_asset(bp)
    variable(bp, "Summe", "int")
    variable(bp, "BestAbstand", "float")
    graph_neu(b, "AusKorbK")
    g = BT.get_graph(b, "AusKorbK")
    if "Posten" not in str(BT.read_graph_dsl(g)):
        BT.add_object_function_param(g, "Posten", unreal.load_asset(P_SHOPI).generated_class(), True)
    graph_neu(b, "InKorbK")
    g = BT.get_graph(b, "InKorbK")
    if "Eintrag" not in str(BT.read_graph_dsl(g)):
        BT.add_object_function_param(g, "Eintrag", unreal.load_asset(P_SHOPI).generated_class(), True)
    for gn in ("KorbZeigenK", "AbschliessenK", "LeerenK", "KopfK"):
        graph_neu(b, gn)
    BT.compile_blueprint(b, True)
    for gn, code in (("KorbZeigenK", S_ZEIGEN), ("AusKorbK", S_AUSKORB), ("InKorbK", S_INKORB), ("AbschliessenK", S_ABSCHLUSS), ("LeerenK", S_LEEREN), ("KopfK", S_KOPF)):
        schreiben(BT.get_graph(b, gn), code)
    for gn, code in (("OnMouseButtonDown", S_MAUS), ("OnKeyDown", S_KEY)):
        schreiben(graph_neu(b, gn), code)
    # Verkaufszeilen bekamen keinen Verweis auf den Laden (Paket übergab 0): self anschließen
    g = BT.get_graph(b, "Update Sell List")
    for n in BT.get_node_infos(BT.find_nodes(g, "")):
        if "CreateWidget" in str(n.type_id) or "Create" in str(n.type_id):
            for p_ in n.input_pins:
                if "Shop Widget Reference" in str(p_.name) and not list(p_.connected_pins):
                    selfn = BT.get_node_infos([BT.create_node(g, "Variables|Getareferencetoself", unreal.IntPoint(0, 600))])[0]
                    BT.connect_pins(selfn.output_pins[0].pin_id, p_.pin_id)
                    print(TAG, "Verkaufszeilen kennen jetzt den Laden")
    # KopfK und KorbZeigenK beim Aktualisieren des Ladens
    eg = BT.get_graph(b, "EventGraph")
    infos = BT.get_node_infos(BT.find_nodes(eg, ""))
    if not any(str(n.type_id).endswith("|KopfK") for n in infos):
        ev = next(n for n in infos if "UpdateShop" in str(n.type_id) and any(str(p.name) == "then" for p in n.output_pins) and "Custom" in str(n.type_id) or str(n.type_id).endswith("|UpdateShop") and not any(str(p.name) == "execute" for p in n.input_pins))
        then = next(p for p in ev.output_pins if str(p.name) == "then")
        alt = list(then.connected_pins)
        ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(eg, "KopfK")]
        r1 = BT.get_node_infos([BT.create_node(eg, [i for i in ids if i.endswith("|KopfK")][0], unreal.IntPoint(-400, 700))])[0]
        ids2 = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(eg, "KorbZeigenK")]
        r2 = BT.get_node_infos([BT.create_node(eg, [i for i in ids2 if i.endswith("|KorbZeigenK")][0], unreal.IntPoint(-200, 700))])[0]
        BT.connect_pins(then.pin_id, next(p for p in r1.input_pins if str(p.name) == "execute").pin_id)
        BT.connect_pins(next(p for p in r1.output_pins if str(p.name) == "then").pin_id, next(p for p in r2.input_pins if str(p.name) == "execute").pin_id)
        if alt:
            BT.connect_pins(next(p for p in r2.output_pins if str(p.name) == "then").pin_id, alt[0])
    meine.append(bp)
    kompilieren(bp)
    # Eintrag: Select neu (braucht die Korb-Funktionen des Ladens)
    eg = BT.get_graph(bi, "EventGraph")
    knoten = BT.find_nodes(eg, "")
    infos = BT.get_node_infos(knoten)
    sel = [i for i, n in enumerate(infos) if ist_sel(str(n.type_id)) and not any(str(p.name) == "execute" for p in n.input_pins)]
    print(TAG, "Select-Ereignis", [str(infos[i].type_id) for i in sel])
    besucht, warte = {}, [knoten[i] for i in sel]
    while warte:
        c = warte.pop()
        if c.get_path_name() in besucht:
            continue
        besucht[c.get_path_name()] = c
        for pin in c.list_all_pins():
            for cp in pin.list_connected_pins():
                warte.append(cp.get_owning_node())
    fremd = [str(x.type_id) for x in BT.get_node_infos(list(besucht.values())) if str(x.type_id).startswith("AddEvent") and not ist_sel(str(x.type_id))]
    assert not fremd, f"Select-Kette beruehrt fremde Ereignisse: {fremd}"   # Schutz vor dem Schaden vom 08.11.
    print(TAG, "Select-Kette", len(besucht), "Knoten")
    for n in besucht.values():
        BT.delete_node(n)
    try:
        schreiben(eg, I_SELECT_NEU)
    except RuntimeError as e:
        print(TAG, "Select", str(e)[-300:])
        raise
    kompilieren(P_SHOPI)
    speichern()

# Laden-Kamera auf die Blickachse des Händlers (S7even: Händler schaut gerade in die Kamera). Vorher (137, 35, 62) mit -150°,
# also schräg von der Seite. Gleicher Abstand, Händler bleibt etwa 16° links der Bildmitte (Platz für die Laden-Fenster rechts).
if ABSCHNITT == "s10n_kamera":
    t = unreal.load_asset(P_TRADER)
    sds, SL = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem), unreal.SubobjectDataBlueprintFunctionLibrary
    kam = [o for o in (SL.get_object_for_blueprint(SL.get_data(h), t) for h in sds.k2_gather_subobject_data_for_blueprint(t)) if o and o.get_class().get_name() == "CameraComponent"]
    assert len(kam) == 1 and "BP_NPC_Trader" in kam[0].get_path_name(), [k.get_path_name() for k in kam]
    kam[0].modify()
    kam[0].set_editor_property("relative_location", unreal.Vector(141.4, 0.0, 62.5))
    kam[0].set_editor_property("relative_rotation", unreal.Rotator(roll=0.0, pitch=0.0, yaw=-159.3))   # 08.11.: weiter links, Kopf frei neben dem Laden
    print(TAG, "Laden-Kamera", kam[0].get_editor_property("relative_location"), kam[0].get_editor_property("relative_rotation"))
    meine.append(P_TRADER)
    kompilieren(P_TRADER)
    speichern()

# S7even 08.11.: „Korb in der Mitte!“ – Reihenfolge Kaufen | Korb | Verkaufen (Verkaufen-Spalte ans Ende umhängen, Abstände gleich)
if ABSCHNITT == "s10n_mitte":
    unreal.load_asset(P_SHOP)
    hb = w_(P_SHOP, "HorizontalBox_0")
    hb.modify()
    vk = w_(P_SHOP, "VerticalBox_0")
    if hb.get_child_index(vk) != 2:
        hb.remove_child(vk)
        sl = hb.add_child_to_horizontal_box(vk)
        gr = sl.get_editor_property("size")
        gr.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
        gr.set_editor_property("value", 1.0)
        sl.set_editor_property("size", gr)
    ks = w_(P_SHOP, "KorbSpalte").get_editor_property("slot")
    ks.set_editor_property("padding", unreal.Margin(0, 0, 50, 0))
    gr = ks.get_editor_property("size")
    gr.set_editor_property("value", 0.8)   # 0,56 war zu schmal für „Handel abschließen“ mit Taste
    ks.set_editor_property("size", gr)
    print(TAG, "Spalten", [hb.get_child_at(i).get_name() for i in range(hb.get_children_count())])
    meine.append(P_SHOP)
    kompilieren(P_SHOP)
    speichern()

# Überwacher-Liste Händler: Kaufen kostet -> rot mit „−“, Verkaufen bringt -> grün mit „+“ (Paket hatte es umgekehrt).
# Tauscht in allen Auswahl-Knoten von W_Shop_Item die beiden Paketfarben und setzt „−“ vor den Kaufpreis.
if ABSCHNITT == "s10n_farben":
    GRUEN_P, ROT_P = "(R=0.099711,G=0.500000,B=0.094285,A=1.000000)", "(R=1.000000,G=0.300015,B=0.270164,A=1.000000)"
    b = unreal.load_asset(P_SHOPI)
    g = BT.get_graph(b, "EventGraph")
    n_tausch = 0
    tauschen = f'(select (Variables|Default|GetPurchase) "{GRUEN_P}"' in str(BT.read_graph_dsl(g))   # noch Paket-Reihenfolge?
    for ni in BT.get_node_infos(BT.find_nodes(g, "")):
        for p_ in ni.input_pins:
            v = str(getattr(p_, "value", ""))
            if v.endswith('"{price} Münzen")'):
                BT.set_pin_value(p_.pin_id, v.replace('"{price} Münzen")', '"−{price} Münzen")'))
                print(TAG, "Kaufpreis mit Minus")
        if str(ni.type_id) != "Utilities|Select":
            continue
        opt = [p_ for p_ in ni.input_pins if str(p_.name).startswith("Option")]
        werte = [str(getattr(p_, "value", "")) for p_ in opt]
        if tauschen and len(opt) == 2 and sorted(werte) == sorted([GRUEN_P, ROT_P]):
            BT.set_pin_value(opt[0].pin_id, werte[1])
            BT.set_pin_value(opt[1].pin_id, werte[0])
            n_tausch += 1
        for p_ in opt:
            v = str(getattr(p_, "value", ""))
            if v.endswith('"{price} Münzen")'):
                BT.set_pin_value(p_.pin_id, v.replace('"{price} Münzen")', '"−{price} Münzen")'))
                print(TAG, "Kaufpreis mit Minus")
    print(TAG, "Farben getauscht", n_tausch)
    assert n_tausch >= 1 or not tauschen
    meine.append(P_SHOPI)
    kompilieren(P_SHOPI)
    speichern()


# Überwacher 08.11.: Grab lag unter dem eigenen Marker -> Grab-Punkt beim Aufbau ans Ende der Punkt-Ebene (zuoberst)
if ABSCHNITT == "s9n_grab_oben":
    b = unreal.load_asset(P_BIG)
    schreiben(graph_neu(b, "PinsBauenK"), K_BAUEN)
    meine.append(P_BIG)
    kompilieren(P_BIG)
    speichern()


# ===================== Nacharbeit Schritt 10b: Raster mit Rucksack-Fächern, Ash-Rahmen, Münz-Symbol, Gewicht =====================
# Vorlage „Handeln mit Korb“ (S7even 05.11.), Reihenfolge nach S7even 08.11. „Korb in der Mitte“: Kaufen | Korb | Verkaufen.
# Die Paket-Listen BuyList/SellList bleiben (unsichtbar) und werden vom Paket gefüllt; RasterK hängt ihre Einträge im Takt
# in die 5er-Raster um und schaltet sie auf Fach-Ansicht (FachK). Paket-Logik bleibt unberührt. Korb-Posten bleiben Zeilen.
FACH = 92                                  # Rucksack-Fach W_ItemSlot (SizeBox_34)
RASTER_B = 5 * (FACH + 4) + 16             # 5 Spalten + Rand + Rollbalken
MUENZE = "/Game/Ash/UI/Icons/T_AshIcon_UI_Muenze"
UGP = "/Script/UMG.UniformGridPanel"
F_ROT, F_GRUEN = "(R=1.000000,G=0.300015,B=0.270164,A=1.000000)", "(R=0.099711,G=0.500000,B=0.094285,A=1.000000)"
I_FACH = f"""(fn FachK ()
  (Widget|SetVisibility ({VI}HorizontalBox_46) "Collapsed")
  (Widget|RemovefromParent ({VI}TextBlock_194))
  (Widget|SetVisibility ({VI}Fach) "HitTestInvisible")
  (bind (gueltig daten) (InventorySystem|GetItemDatafromID (Variables|Default|GetItemID)))
  (bind (dn dd dm dt ikon) (Utilities|Struct|BreakSInventoryItemData daten))
  (Appearance|SetBrushFromSoftTexture ({VI}FachBild) ikon)
  (Widget|SetText(Text) ({VI}FachPreis) (Utilities|Text|ToText(String) (Utilities|String|Append (select (Variables|Default|GetPurchase) "−" "+") (Utilities|String|ToString(Integer) (Variables|Default|GetPrice)))))
  (if (Variables|Default|GetPurchase)
    (Class|Text|SetColorandOpacity :self ({VI}FachPreis) :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor "{F_ROT}" :ColorUseRule "UseColor_Specified"))
    (else
      (Class|Text|SetColorandOpacity :self ({VI}FachPreis) :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor "{F_GRUEN}" :ColorUseRule "UseColor_Specified"))))
  (if (> (Variables|Default|GetAmount) 1)
    (Widget|SetText(Text) ({VI}FachMenge) (Utilities|Text|ToText(String) (Utilities|String|Append "×" (Utilities|String|ToString(Integer) (Variables|Default|GetAmount)))))
    (else
      (Widget|SetText(Text) ({VI}FachMenge) (Utilities|Text|ToText(String) "")))))"""


def _umhaengen(liste, raster, nvar):
    return f"""  (bind {liste} ({VS}{liste}))
  (if (> (Widget|Panel|GetChildrenCount {liste}) 0)
    (Widget|Panel|ClearChildren ({VS}{raster}))
    (Variables|Default|Set{nvar} (Widget|Panel|GetChildrenCount {liste}))
    (for k (range (Variables|Default|Get{nvar}))
      (bind w (Utilities|Casting|CastToW_Shop_Item :Object (Widget|Panel|GetChildAt {liste} 0))
        (:then
          (Widget|AddChildtoUniformGrid ({VS}{raster}) w (/ k 5) (- k (* (/ k 5) 5)))
          (Class|WShopItem|FachK :self w))
        (:CastFailed
          (Widget|RemovefromParent (Widget|Panel|GetChildAt {liste} 0))))))"""


S_RASTER = "(fn RasterK ()\n" + _umhaengen("BuyList", "KaufRaster", "KaufN") + "\n" + _umhaengen("SellList", "VerkaufRaster", "VerkaufN") + ")"
S_TICK = """(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (CallFunction|RasterK))"""
S_INV = "(Class|BFLShortcuts|GetInventoryComponent (Game|GetPlayerController 0))"
S_GEWICHT = f"""
  (Widget|SetText(Text) ({VS}VerkaufInfo) (Utilities|Text|ToText(String) (Utilities|String|Append "Gewicht " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round (Class|BPCMasterInventoryComponent|GetWeight :self {S_INV}))) (Utilities|String|Append " / " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round (Class|BPCMasterInventoryComponent|GetMaximumWeight :self {S_INV}))) " kg"))))))
  (Widget|SetText(Text) ({VS}VerkaufMuenzen) (Utilities|Text|ToText(String) (Utilities|String|ToString(Integer) {S_MUENZEN}))))"""
S_ZEIGEN2 = S_ZEIGEN[:-1] + S_GEWICHT

if ABSCHNITT == "s10n_raster":
    # Eintrag: Fach-Ansicht (Rucksack-Fach mit Bild, Menge, Preis und Münz-Symbol)
    bi = P_SHOPI
    unreal.load_asset(bi)
    if not w_(bi, "Fach"):
        fa = add(bi, C["SizeBox"], "Fach", "VerticalBox_0", 0)
        fa.set_width_override(FACH)
        fa.set_height_override(FACH)
        fa.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
        ov = add(bi, C["Overlay"], "FachFlaeche", "Fach")
        fb = add(bi, C["Image"], "FachBild", "FachFlaeche")
        fb.set_editor_property("brush", brush(size=(58, 58)))
        slot(fb, h="CENTER", v="CENTER")
        fm = add(bi, C["TextBlock"], "FachMenge", "FachFlaeche")
        text(fm, "", font("F_AshSourceSans", "SemiBold", 12), lin("#ECE4D2"))
        slot(fm, pad=(6, 4, 0, 0), h="LEFT", v="TOP")
        fz = add(bi, C["HorizontalBox"], "FachPreisZeile", "FachFlaeche")
        slot(fz, pad=(0, 0, 6, 4), h="RIGHT", v="BOTTOM")
        fp = add(bi, C["TextBlock"], "FachPreis", "FachPreisZeile")
        text(fp, "", font("F_AshOswald", "Regular", 14), lin("#ECE4D2"))
        slot(fp, v="CENTER")
        fmz = add(bi, C["Image"], "FachMuenze", "FachPreisZeile")
        fmz.set_editor_property("brush", brush(MUENZE, (14, 14)))
        slot(fmz, pad=(3, 0, 0, 0), v="CENTER")
    w_(bi, "FachMuenze").set_editor_property("brush", brush(MUENZE, (14, 14)))
    for n in ("Fach", "FachBild", "FachMenge", "FachPreis", "HorizontalBox_46", "TextBlock_194"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bi)), widget=ref(f"{bp_pfad(bi)}:WidgetTree.{n}"), bIsVariable=True)
    b_i = unreal.load_asset(bi)
    graph_neu(b_i, "FachK")
    BT.compile_blueprint(b_i, True)
    schreiben(BT.get_graph(b_i, "FachK"), I_FACH)
    meine.append(bi)
    kompilieren(bi)
    # Laden: je Spalte ein Ash-Fensterrahmen, Raster statt Listen
    bp = P_SHOP
    unreal.load_asset(bp)
    for spalte, sb, liste, box, scroll, raster in (("VerticalBox", "SizeBox_0", "BuyList", "KaufBox", "KaufScroll", "KaufRaster"),
                                                  ("VerticalBox_0", "SizeBox_1", "SellList", "VerkaufBox", "VerkaufScroll", "VerkaufRaster")):
        w_(bp, sb).set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)   # Paket-Liste bleibt als Quelle
        if not w_(bp, raster):
            bx = add(bp, C["SizeBox"], box, spalte)
            sc = add(bp, C["ScrollBox"], scroll, box)
            add(bp, UGP, raster, scroll)
        bx = w_(bp, box)
        bx.set_width_override(RASTER_B)
        bx.set_height_override(640)
        rg = w_(bp, raster)
        rg.set_editor_property("slot_padding", unreal.Margin(2, 2, 2, 2))
        rg.set_editor_property("min_desired_slot_width", FACH + 4)
        rg.set_editor_property("min_desired_slot_height", FACH + 4)
        slot(rg, h="LEFT")   # sonst verteilt das Raster wenige Fächer über die ganze Breite
    if not w_(bp, "VerkaufFuss"):
        vf = add(bp, C["HorizontalBox"], "VerkaufFuss", "VerticalBox_0")
        slot(vf, pad=(4, 8, 4, 0))
        vi = add(bp, C["TextBlock"], "VerkaufInfo", "VerkaufFuss")
        text(vi, "Gewicht – / – kg", font("F_AshSourceSans", "Regular", 14), lin("#B5AB97"))
        slot(vi, v="CENTER", fill=True)
        vm = add(bp, C["TextBlock"], "VerkaufMuenzen", "VerkaufFuss")
        text(vm, "0", font("F_AshOswald", "Regular", 15), lin("#E6C784"))
        slot(vm, v="CENTER")
        mz = add(bp, C["Image"], "VerkaufMuenze", "VerkaufFuss")
        mz.set_editor_property("brush", brush(MUENZE, (16, 16)))
        slot(mz, pad=(4, 0, 0, 0), v="CENTER")
    for spalte, rahmen, titel in (("VerticalBox", "KaufRahmen", "Kaufen"), ("KorbSpalte", "KorbRahmen", "Korb"), ("VerticalBox_0", "VerkaufRahmen", "Verkaufen")):
        if not w_(bp, rahmen):
            add(bp, f"{bp_pfad(P_FRAME)}_C", rahmen, "HorizontalBox_0")
            hülle = "SizeBox" if rahmen == "KorbRahmen" else "VerticalBox"
            reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.{rahmen}"),
                slotName="Inhalt", widgetClass=ref(C[hülle]), widgetName=rahmen + "Inhalt")
            reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{spalte}"),
                newParent=ref(f"{bp_pfad(bp)}:WidgetTree.{rahmen}Inhalt"), childIndex=0)
        r = w_(bp, rahmen)
        r.set_editor_property("Titel", unreal.Text(titel))
        slot(r, pad=(0, 0, 0 if rahmen == "VerkaufRahmen" else 16, 0), v="FILL", fill=False)
    w_(bp, "KorbRahmenInhalt").set_width_override(340)
    w_(bp, "VerkaufMuenze").set_editor_property("brush", brush(MUENZE, (16, 16)))
    w_(bp, "KorbKasten").set_editor_property("background", brush(draw="NO_DRAW_TYPE"))   # Rahmen kommt vom Fenster, kein Doppelrand
    w_(bp, "KorbKasten").set_editor_property("padding", unreal.Margin(0, 0, 0, 0))
    w_(bp, "Border_368").set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)   # Münzen stehen unter dem Rucksack; Schnellleiste frei
    w_(bp, "HaendlerOrt").set_editor_property("wrap_text_at", 140)   # Ortszeile bricht um statt in den Kaufen-Rahmen zu laufen
    for n in ("SellHeader", "SellHeader_1", "KorbKopf"):     # Titel steht jetzt im Rahmen
        w_(bp, n).set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    for n in ("KaufRaster", "VerkaufRaster", "VerkaufInfo", "VerkaufMuenzen", "BuyList", "SellList"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    b = unreal.load_asset(bp)
    variable(bp, "KaufN", "int")
    variable(bp, "VerkaufN", "int")
    graph_neu(b, "RasterK")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "RasterK"), S_RASTER)
    schreiben(graph_neu(b, "KorbZeigenK"), S_ZEIGEN2)
    eg = BT.get_graph(b, "EventGraph")
    if "EventTick" not in str(BT.read_graph_dsl(eg)):
        schreiben(eg, S_TICK)
    meine.append(bp)
    kompilieren(bp)
    speichern()


# ===================== Nacharbeit Schritt 10c: „Wie viele?“ bei Stapeln =====================
# Klick auf ein Fach: liegt mehr als eins (Verkauf: im Rucksack; Kauf: so oft die Münzen reichen), fragt ein Schieber oben im Korb
# „Wie viele?“. Ein Posten trägt Anzahl und Gesamtpreis; „Handel abschließen“ handelt jeden Posten Anzahl-mal (Paket-Ereignisse).
SL = "Class|Slider|"
S_INKORB2 = f"""(fn InKorbK (Eintrag)
  (bind inv {S_INV})
  (if (Class|WShopItem|GetPurchase :self Eintrag)
    (Variables|Default|SetWahlMax (/ {S_MUENZEN} (Class|WShopItem|GetPrice :self Eintrag)))
    (else
      (Variables|Default|SetWahlMax (Default|FindItemAmount inv (Class|WShopItem|GetItemID :self Eintrag)))))
  (if (> (Variables|Default|GetWahlMax) 1)
    (Variables|Default|SetWahlEintrag Eintrag)
    ({SL}SetMinValue :self ({VS}WieVieleSchieber) :MinValue 1.0)
    ({SL}SetMaxValue :self ({VS}WieVieleSchieber) :MaxValue (Math|Conversions|ToFloat(Integer) (Variables|Default|GetWahlMax)))
    ({SL}SetStepSize :self ({VS}WieVieleSchieber) :StepSize 1.0)
    ({SL}SetValue :self ({VS}WieVieleSchieber) :Value 1.0)
    (Widget|SetVisibility ({VS}WieViele) "Visible")
    (else
      (CallFunction|PostenNeuK :Eintrag Eintrag :Anzahl 1))))"""
S_POSTEN = f"""(fn PostenNeuK (Eintrag Anzahl)
  (bind w (UserInterface|CreateWidget "/Game/Ash/UI/W_Shop_Item.W_Shop_Item_C" (Widget|GetOwningPlayer)))
  (Class|WShopItem|SetItemID (Class|WShopItem|GetItemID :self Eintrag) :self w)
  (Class|WShopItem|SetAmount (Class|WShopItem|GetAmount :self Eintrag) :self w)
  (Class|WShopItem|SetPrice (* (Class|WShopItem|GetPrice :self Eintrag) Anzahl) :self w)
  (Class|WShopItem|SetPurchase (Class|WShopItem|GetPurchase :self Eintrag) :self w)
  (Class|WShopItem|SetShopWidgetReference self :self w)
  (Class|WShopItem|SetImKorb true :self w)
  (Class|WShopItem|SetAnzahl Anzahl :self w)
  (Widget|Panel|AddChild ({VS}KorbListe) w)
  (CallFunction|KorbZeigenK))"""
S_WAHL_OK = """(fn WahlOkK ()
  (Widget|SetVisibility ({VS}WieViele) "Collapsed")
  (CallFunction|PostenNeuK :Eintrag (Variables|Default|GetWahlEintrag) :Anzahl (Math|Float|Round (Class|Slider|GetValue :self ({VS}WieVieleSchieber)))))""".replace("{VS}", VS)
S_WAHL_ZAHL = f"""
  (if (Widget|IsVisible ({VS}WieViele))
    (Widget|SetText(Text) ({VS}WieVieleZahl) (Utilities|Text|ToText(String) (Utilities|String|Append "× " (Utilities|String|ToString(Integer) (Math|Float|Round ({SL}GetValue :self ({VS}WieVieleSchieber))))))))"""
S_RASTER2 = S_RASTER[:-1] + S_WAHL_ZAHL + ")"
S_ABSCHLUSS2 = S_ABSCHLUSS.replace("""            (Class|WShopItem|HandelnK :self p))""", """            (for j (range (Class|WShopItem|GetAnzahl :self p))
              (Class|WShopItem|HandelnK :self p)))""")
assert S_ABSCHLUSS2 != S_ABSCHLUSS
S_MAUS2 = S_MAUS.replace("""      (else
        {U}))))""".replace("{U}", U), """      (elif (Widget|IsHovered ({VS}WieVieleOk))
        (CallFunction|WahlOkK)
        {H}
        (elif (Widget|IsHovered ({VS}WieVieleNein))
          (Widget|SetVisibility ({VS}WieViele) "Collapsed")
          {H}
          (else
            {U}))))))""".replace("{VS}", VS).replace("{H}", H).replace("{U}", U))
assert S_MAUS2 != S_MAUS
# Posten zeigt die Gesamtmenge hinter dem Namen (der Paket-Aufbau setzt den Namen beim Erzeugen, daher im Takt)
I_TICK = """(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (if (Variables|Default|GetImKorb)
    (bind st (* (Variables|Default|GetAmount) (Variables|Default|GetAnzahl)))
    (if (> st 1)
      (bind (gueltig daten) (InventorySystem|GetItemDatafromID (Variables|Default|GetItemID)))
      (bind dn (Utilities|Struct|BreakSInventoryItemData daten))
      (Widget|SetText(Text) (Variables|W_Shop_Item|GetItemName) (Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|ToString(Name) dn) (Utilities|String|Append " ×" (Utilities|String|ToString(Integer) st))))))))"""

if ABSCHNITT == "s10n_wieviele":
    bi = P_SHOPI
    variable(bi, "Anzahl", "int")
    b_i = unreal.load_asset(bi)
    eg = BT.get_graph(b_i, "EventGraph")
    if "EventTick" not in str(BT.read_graph_dsl(eg)):
        schreiben(eg, I_TICK)
    meine.append(bi)
    kompilieren(bi)
    bp = P_SHOP
    unreal.load_asset(bp)
    if not w_(bp, "WieViele"):
        wv = add(bp, C["Border"], "WieViele", "KorbSpalte", 0)
        wv.set_editor_property("background", kasten_brush())
        wv.set_editor_property("padding", unreal.Margin(10, 8, 10, 10))
        wv.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
        slot(wv, pad=(0, 0, 0, 8))
        wi = add(bp, C["VerticalBox"], "WieVieleInnen", "WieViele")
        wt = add(bp, C["TextBlock"], "WieVieleTitel", "WieVieleInnen")
        text(wt, "Wie viele?", font("F_AshCinzel", "Medium", 15, 80), lin("#E6C784"), upper=True)
        wz = add(bp, C["HorizontalBox"], "WieVieleZeile", "WieVieleInnen")
        slot(wz, pad=(0, 6, 0, 0))
        ws = add(bp, "/Script/UMG.Slider", "WieVieleSchieber", "WieVieleZeile")
        slot(ws, v="CENTER", fill=True)
        wn = add(bp, C["TextBlock"], "WieVieleZahl", "WieVieleZeile")
        text(wn, "× 1", font("F_AshOswald", "Regular", 16), lin("#ECE4D2"))
        slot(wn, pad=(10, 0, 0, 0), v="CENTER")
        wk = add(bp, C["HorizontalBox"], "WieVieleKnoepfe", "WieVieleInnen")
        slot(wk, pad=(0, 8, 0, 0))
        feld(bp, "WieVieleOk", "WieVieleKnoepfe", "In den Korb", "", haupt=True)
        feld(bp, "WieVieleNein", "WieVieleKnoepfe", "Abbrechen", "")
        slot(w_(bp, "WieVieleNein"), pad=(8, 0, 0, 0))
    ws = w_(bp, "WieVieleSchieber")
    ws.set_editor_property("slider_bar_color", lin("#5A5144"))
    ws.set_editor_property("slider_handle_color", lin("#E6C784"))
    for n in ("WieViele", "WieVieleSchieber", "WieVieleZahl", "WieVieleOk", "WieVieleNein"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    b = unreal.load_asset(bp)
    variable(bp, "WahlMax", "int")
    if "WahlEintrag" not in BT.list_variables(b):
        BT.add_object_variable(b, "WahlEintrag", unreal.load_asset(P_SHOPI).generated_class())
    g = graph_neu(b, "PostenNeuK")
    if "Eintrag" not in str(BT.read_graph_dsl(g)):
        BT.add_object_function_param(g, "Eintrag", unreal.load_asset(P_SHOPI).generated_class(), True)
        BT.add_function_param(g, "Anzahl", "int", True)
    graph_neu(b, "WahlOkK")
    BT.compile_blueprint(b, True)
    for gn, code in (("PostenNeuK", S_POSTEN), ("WahlOkK", S_WAHL_OK), ("InKorbK", S_INKORB2), ("AbschliessenK", S_ABSCHLUSS2), ("RasterK", S_RASTER2), ("OnMouseButtonDown", S_MAUS2)):
        schreiben(graph_neu(b, gn), code)
    meine.append(bp)
    kompilieren(bp)
    speichern()


# ===================== Nacharbeit Schritt 10d: Beträge an einer Stelle, eindeutige Posten, Kopfzeile, Schnellleiste =====================
# BetragK ist die einzige Stelle, die Münzbeträge als Text formt (S7even plant zwei Münzarten, 100 kleine = 1 große: Umbau nur hier).
# Posten zeigen „Apple ×3 (je 4)  −18 Münzen“: ×3 = so oft gekauft (wie „Wie viele?“), je 4 = Stück pro Kauf laut Händler-Tabelle.
S_BETRAG = """(fn BetragK (Wert Plus Kurz)
  (bind z (Utilities|String|ToString(Integer) (select (< Wert 0) (* Wert -1) Wert)))
  (bind v (select (< Wert 0) "−" (select (> Wert 0) (select Plus "+" "") "")))
  (return (Utilities|String|Append (Utilities|String|Append v z) (select Kurz "" " Münzen"))))"""
S_ZEIGEN3 = f"""(fn KorbZeigenK ()
  (Variables|Default|SetSumme 0)
  (bind kl ({VS}KorbListe))
  (for i (range (Widget|Panel|GetChildrenCount kl))
    (bind p (Utilities|Casting|CastToW_Shop_Item :Object (Widget|Panel|GetChildAt kl i))
      (:then
        (Variables|Default|SetSumme (+ (Variables|Default|GetSumme) (select (Class|WShopItem|GetPurchase :self p) (* (Class|WShopItem|GetPrice :self p) -1) (Class|WShopItem|GetPrice :self p)))))
      (:CastFailed)))
  (Widget|SetText(Text) ({VS}KorbSumme) (Utilities|Text|ToText(String) (Utilities|String|Append "Summe: " (CallFunction|BetragK :Wert (Variables|Default|GetSumme) :Plus true :Kurz false))))
  (Widget|SetText(Text) ({VS}KorbDanach) (Utilities|Text|ToText(String) (Utilities|String|Append "Deine Münzen danach: " (CallFunction|BetragK :Wert (+ {S_MUENZEN} (Variables|Default|GetSumme)) :Plus false :Kurz false))))
  (Widget|SetText(Text) ({VS}KorbGrund) (Utilities|Text|ToText(String) ""))
  (Widget|SetText(Text) ({VS}VerkaufInfo) (Utilities|Text|ToText(String) (Utilities|String|Append "Gewicht " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round (Class|BPCMasterInventoryComponent|GetWeight :self {S_INV}))) (Utilities|String|Append " / " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round (Class|BPCMasterInventoryComponent|GetMaximumWeight :self {S_INV}))) " kg"))))))
  (Widget|SetText(Text) ({VS}VerkaufMuenzen) (Utilities|Text|ToText(String) (CallFunction|BetragK :Wert {S_MUENZEN} :Plus false :Kurz true))))"""
I_BETRAG = "(Class|WShop|BetragK :self (Variables|Default|GetShopWidgetReference) :Wert (select (Variables|Default|GetPurchase) (* (Variables|Default|GetPrice) -1) (Variables|Default|GetPrice)) :Plus true :Kurz {kurz})"
I_FACH2 = I_FACH.replace(
    """(Utilities|Text|ToText(String) (Utilities|String|Append (select (Variables|Default|GetPurchase) "−" "+") (Utilities|String|ToString(Integer) (Variables|Default|GetPrice))))""",
    "(Utilities|Text|ToText(String) " + I_BETRAG.replace("{kurz}", "true") + ")")
assert I_FACH2 != I_FACH
I_POSTEN = f"""(fn PostenAnzeigeK ()
  (bind (gueltig daten) (InventorySystem|GetItemDatafromID (Variables|Default|GetItemID)))
  (bind dn (Utilities|Struct|BreakSInventoryItemData daten))
  (bind n (Utilities|String|Append (Utilities|String|ToString(Name) dn) (Utilities|String|Append " ×" (Utilities|String|ToString(Integer) (Variables|Default|GetAnzahl)))))
  (if (> (Variables|Default|GetAmount) 1)
    (Widget|SetText(Text) ({VI}ItemName) (Utilities|Text|ToText(String) (Utilities|String|Append n (Utilities|String|Append " (je " (Utilities|String|Append (Utilities|String|ToString(Integer) (Variables|Default|GetAmount)) ")")))))
    (else
      (Widget|SetText(Text) ({VI}ItemName) (Utilities|Text|ToText(String) n))))
  (Widget|SetText(Text) ({VI}TextPrice) (Utilities|Text|ToText(String) {I_BETRAG.replace("{kurz}", "true")})))"""
I_TICK2 = """(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (if (Variables|Default|GetImKorb)
    (CallFunction|PostenAnzeigeK)))"""


def ereignis_loeschen(g, endung):
    """Löscht die Kette eines Ereignisses (Knoten, die nur an ihm hängen); bricht ab, wenn ein anderes Ereignis berührt würde."""
    knoten = BT.find_nodes(g, "")
    infos = BT.get_node_infos(knoten)
    start = [k for k, i in zip(knoten, infos) if str(i.type_id).endswith(endung)]
    besucht, warte = {}, list(start)
    while warte:
        c = warte.pop()
        if c.get_path_name() in besucht:
            continue
        besucht[c.get_path_name()] = c
        for pin in c.list_all_pins():
            for cp in pin.list_connected_pins():
                warte.append(cp.get_owning_node())
    fremd = [str(x.type_id) for x in BT.get_node_infos(list(besucht.values())) if str(x.type_id).startswith("AddEvent") and not str(x.type_id).endswith(endung)]
    assert not fremd, f"Kette berührt fremde Ereignisse: {fremd}"
    for n in besucht.values():
        BT.delete_node(n)
    print(TAG, "gelöscht", endung, len(besucht), "Knoten")


if ABSCHNITT == "s10n_betrag":
    bp = P_SHOP
    b = unreal.load_asset(bp)
    graph_neu(b, "BetragK", [("Wert", "int", True), ("Plus", "bool", True), ("Kurz", "bool", True), ("Text", "string", False)])
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "BetragK"), S_BETRAG)
    schreiben(graph_neu(b, "KorbZeigenK"), S_ZEIGEN3)
    # Kopf als eigene Zeile über den drei Kästen (Vorlage), nicht mehr frei auf der Fläche
    unreal.load_asset(bp)
    if not w_(bp, "KopfZeile"):
        kz = add(bp, C["VerticalBox"], "KopfZeile", "VerticalBox_1", 0)
        for i, n in enumerate(("TextBlock_155", "HaendlerOrt")):
            reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"),
                newParent=ref(f"{bp_pfad(bp)}:WidgetTree.KopfZeile"), childIndex=i)
    slot(w_(bp, "KopfZeile"), pad=(4, 0, 0, 12))
    w_(bp, "HaendlerOrt").set_editor_property("wrap_text_at", 0)
    slot(w_(bp, "HaendlerOrt"), pad=(0, 2, 0, 0))
    meine.append(bp)
    kompilieren(bp)
    # Eintrag: Fach-Preis und Posten über BetragK, Posten-Anzeige im Takt
    bi = P_SHOPI
    b_i = unreal.load_asset(bi)
    graph_neu(b_i, "PostenAnzeigeK")
    BT.compile_blueprint(b_i, True)
    schreiben(BT.get_graph(b_i, "PostenAnzeigeK"), I_POSTEN)
    schreiben(graph_neu(b_i, "FachK"), I_FACH2)
    eg = BT.get_graph(b_i, "EventGraph")
    if "PostenAnzeigeK" not in str(BT.read_graph_dsl(eg)):
        ereignis_loeschen(eg, "EventTick")
        schreiben(eg, I_TICK2)
    meine.append(bi)
    kompilieren(bi)
    speichern()

# Schnellleiste: hinter dem Laden war sie nur ein leerer Umriss -> solange der Laden offen ist, ganz ausblenden (Überwacher 08.11.)
P_STATS = "/Game/Ash/UI/W_PlayerStats"
S_LEISTE = """(fn SchnellleisteK (Zeigen)
  (bind h (Utilities|Casting|CastToW_HUD :Object (PlayerController|Player|BPIGetMainUI(Message) (Widget|GetOwningPlayer)))
    (:then
      (bind ps (Class|WHUD|GetW_PlayerStats :self h))
      (if Zeigen
        (Widget|SetVisibility (Class|WPlayerStats|GetHotbar :self ps) "SelfHitTestInvisible")
        (Widget|SetVisibility (Class|WPlayerStats|GetAshLightBox :self ps) "SelfHitTestInvisible")
        (else
          (Widget|SetVisibility (Class|WPlayerStats|GetHotbar :self ps) "Hidden")
          (Widget|SetVisibility (Class|WPlayerStats|GetAshLightBox :self ps) "Hidden"))))
    (:CastFailed)))"""
S_KOPF2 = S_KOPF.replace("(fn KopfK ()\n", "(fn KopfK ()\n  (CallFunction|SchnellleisteK :Zeigen false)\n", 1)
assert S_KOPF2 != S_KOPF
S_ZU = """(event UserInterface|EventDestruct
  (CallFunction|SchnellleisteK :Zeigen true))"""

if ABSCHNITT == "s10n_leiste":
    unreal.load_asset(P_STATS)
    for n in ("Hotbar", "AshLightBox"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(P_STATS)), widget=ref(f"{bp_pfad(P_STATS)}:WidgetTree.{n}"), bIsVariable=True)
    meine.append(P_STATS)
    kompilieren(P_STATS)
    b = unreal.load_asset(P_SHOP)
    graph_neu(b, "SchnellleisteK", [("Zeigen", "bool", True)])
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "SchnellleisteK"), S_LEISTE)
    schreiben(graph_neu(b, "KopfK"), S_KOPF2)
    eg = BT.get_graph(b, "EventGraph")
    if "EventDestruct" not in str(BT.read_graph_dsl(eg)):
        schreiben(eg, S_ZU)
    meine.append(P_SHOP)
    kompilieren(P_SHOP)
    speichern()


# Korb-Posten: Betrag kurz mit Münzbild statt „Münzen“ (Platz in der Korb-Spalte)
if ABSCHNITT == "s10n_zeile":
    bi = P_SHOPI
    unreal.load_asset(bi)
    if not w_(bi, "ZeileMuenze"):
        zm = add(bi, C["Image"], "ZeileMuenze", "HorizontalBox_46")
        slot(zm, pad=(4, 0, 0, 0), v="CENTER")
    w_(bi, "ZeileMuenze").set_editor_property("brush", brush(MUENZE, (14, 14)))
    b_i = unreal.load_asset(bi)
    schreiben(graph_neu(b_i, "PostenAnzeigeK"), I_POSTEN)
    meine.append(bi)
    kompilieren(bi)
    b = unreal.load_asset(P_SHOP)
    schreiben(graph_neu(b, "BetragK"), S_BETRAG)
    meine.append(P_SHOP)
    kompilieren(P_SHOP)
    speichern()

# Paket-Marker ohne Namen (z. B. Bodengegenstände der Testkarte) zeigten oben links „None“ und „3 m“ (Überwacher 08.11.):
# leerer Name heißt nichts anzeigen. AshNameK blendet Text und Entfernung aus und hängt direkt hinter dem Setzen des Namens.
P_MARKER = "/Game/Ash/UI/W_Marker"
M_NAME = """(fn AshNameK ()
  (bind (m1 m2 m3 m4 m5 kopf) (Utilities|Struct|BreakSMarker (Variables|Default|GetMarkerData)))
  (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) kopf) "None")
    (Widget|SetVisibility (Variables|W_Marker|GetText) "Collapsed")
    (Widget|SetVisibility (Variables|W_Marker|GetSideDistance) "Collapsed")))"""

if ABSCHNITT == "s10n_marker":
    b = unreal.load_asset(P_MARKER)
    graph_neu(b, "AshNameK")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "AshNameK"), M_NAME)
    BT.compile_blueprint(b, True)
    g = BT.get_graph(b, "Construct Marker")
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    if not any(str(n.type_id).endswith("|AshNameK") for n in infos):
        st = [n for n in infos if str(n.type_id) == "Widget|SetText(Text)"]
        assert len(st) == 1, len(st)
        then = next(p for p in st[0].output_pins if str(p.name) == "then")
        alt = list(then.connected_pins)
        ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, "AshNameK")]
        neu = BT.get_node_infos([BT.create_node(g, [i for i in ids if i.endswith("|AshNameK")][0], unreal.IntPoint(600, 300))])[0]
        if alt:
            BT.disconnect_pins(then.pin_id, alt[0]) if hasattr(BT, "disconnect_pins") else None
        BT.connect_pins(then.pin_id, next(p for p in neu.input_pins if str(p.name) == "execute").pin_id)
        if alt:
            BT.connect_pins(next(p for p in neu.output_pins if str(p.name) == "then").pin_id, alt[0])
        print(TAG, "AshNameK eingehängt, danach", len(alt))
    meine.append(P_MARKER)
    kompilieren(P_MARKER)
    speichern()


# ===================== Nacharbeit Schritt 10e: Kategorien und Suche über Kaufen und Verkaufen (S7even 08.11.) =====================
# „Bei den trade Fenstern auch suchfunktion sowie Kategorien.“ Gleiche Filterzeile wie im Rucksack (W_Inventory.AshFilterRow):
# 7 Arten mit denselben Symbolen und Tooltips, Suchfeld; Kategorie über W_Inventory.AshCatOfID (keine zweite Zuordnung).
# Nicht passende Fächer 25 % (wie AshFilterTick). Klicks zentral in OnMouseButtonDown (Border statt Button, wie die Korb-Knöpfe).
P_INV = "/Game/Ash/UI/W_Inventory"
F_GOLD, F_WEISS = "(R=0.693872,G=0.391573,B=0.068478,A=1.000000)", "(R=1.000000,G=1.000000,B=1.000000,A=1.000000)"
FILTER_SEITEN = (("Kauf", "VerticalBox", "KaufRaster"), ("Verkauf", "VerticalBox_0", "VerkaufRaster"))


def _filter_dunkeln(seite, raster):
    return f"""  (bind r{seite} ({VS}{raster}))
  (Variables|Default|Set{seite}Text (Utilities|String|ToString(Text) (Widget|GetText(TextBox) ({VS}{seite}Suche))))
  (for i (range (Widget|Panel|GetChildrenCount r{seite}))
    (bind w (Widget|Panel|GetChildAt r{seite} i))
    (bind e (Utilities|Casting|CastToW_Shop_Item :Object w)
      (:then
        (bind (c n) (Class|WInventory|AshCatOfID :self (Variables|Default|GetInvRef) :ID (Class|WShopItem|GetItemID :self e)))
        (bind f (Variables|Default|Get{seite}Filter))
        (bind q (Variables|Default|Get{seite}Text))
        (Widget|SetRenderOpacity w (select (and (or (== f 0) (== c f)) (or (Utilities|String|IsEmpty q) (Utilities|String|Contains n q))) 1.0 0.25)))
      (:CastFailed)))"""


S_FILTER = "(fn FilterK ()\n  (Utilities|IsValid (Variables|Default|GetInvRef)\n    (:\"Is Valid\"\n" + \
    "\n".join("  " + z for s_, _, r_ in FILTER_SEITEN for z in _filter_dunkeln(s_, r_).split("\n")) + ")\n    (:\"Is Not Valid\")))"
S_INVREF = """(fn InvRefK ()
  (bind h (Utilities|Casting|CastToW_HUD :Object (PlayerController|Player|BPIGetMainUI(Message) (Widget|GetOwningPlayer)))
    (:then
      (Variables|Default|SetInvRef (Class|WInventoryHUD|GetW_Inventory :self (Class|WHUD|GetW_InventoryHUD :self h))))
    (:CastFailed)))"""


def _setze(seite):
    zeilen = [f"(fn {seite}SetzenK (I)", f"  (Variables|Default|Set{seite}Filter I)"]
    for i in range(7):
        zeilen.append(f"""  (if (== I {i})
    (Appearance|SetBrushColor ({VS}{seite}F{i}) "{F_GOLD}")
    (else
      (Appearance|SetBrushColor ({VS}{seite}F{i}) "{F_WEISS}")))""")
    return "\n".join(zeilen) + ")"


S_KAUFSETZEN, S_VERKAUFSETZEN = _setze("Kauf"), _setze("Verkauf")
# Klicks: vor dem letzten „sonst“ der Maus-Auswertung je Knopf ein Zweig
_zweige = "".join(f"""
          (elif (Widget|IsHovered ({VS}{s_}F{i}))
            (CallFunction|{s_}SetzenK :I {i})
            {H}""" for s_, _, _ in FILTER_SEITEN for i in range(7))
S_MAUS3 = S_MAUS2.replace("""          (else
            {U}))))))""".replace("{U}", U), _zweige.replace("\n          ", "\n          ") + """
          (else
            {U}""".replace("{U}", U) + ")" * (14 + 6))
S_RASTER3 = S_RASTER2[:-1] + "\n  (CallFunction|FilterK))"
S_KOPF3 = S_KOPF2.replace("(fn KopfK ()\n", "(fn KopfK ()\n  (CallFunction|InvRefK)\n", 1)

if ABSCHNITT == "s10n_filter":
    bp = P_SHOP
    unreal.load_asset(P_INV)
    vorlage = w_(P_INV, "AshFilter0")
    fach_brush = vorlage.get_editor_property("widget_style").get_editor_property("normal")
    such_stil = w_(P_INV, "AshSearch").get_editor_property("widget_style")
    unreal.load_asset(bp)
    for seite, spalte, _ in FILTER_SEITEN:
        if not w_(bp, f"{seite}Filter"):
            add(bp, C["HorizontalBox"], f"{seite}Filter", spalte, 0)
            for i in range(7):
                k = add(bp, C["Border"], f"{seite}F{i}", f"{seite}Filter")
                sb = add(bp, C["SizeBox"], f"{seite}F{i}_S", f"{seite}F{i}")
                add(bp, C["Image"], f"{seite}F{i}_I", f"{seite}F{i}_S")
            add(bp, "/Script/UMG.EditableTextBox", f"{seite}Suche", f"{seite}Filter")
        slot(w_(bp, f"{seite}Filter"), pad=(0, 0, 0, 8))
        for i in range(7):
            k = w_(bp, f"{seite}F{i}")
            k.set_editor_property("background", fach_brush)
            k.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))
            k.set_editor_property("brush_color", lin("#B1640F") if i == 0 else lin("#FFFFFF"))
            k.set_editor_property("tool_tip_text", w_(P_INV, f"AshFilter{i}").get_editor_property("tool_tip_text"))
            slot(k, pad=(0, 0, 4, 0), v="CENTER")
            sb = w_(bp, f"{seite}F{i}_S")
            sb.set_width_override(38)
            sb.set_height_override(38)
            im = w_(bp, f"{seite}F{i}_I")
            im.set_editor_property("brush", w_(P_INV, f"AshFilter{i}_I").get_editor_property("brush"))
            im.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
            slot(im, h="CENTER", v="CENTER")
        su = w_(bp, f"{seite}Suche")
        su.set_editor_property("widget_style", such_stil)
        su.set_editor_property("hint_text", w_(P_INV, "AshSearch").get_editor_property("hint_text"))
        slot(su, pad=(4, 0, 0, 0), v="CENTER", fill=True)
    names = [f"{s_}F{i}" for s_, _, _ in FILTER_SEITEN for i in range(7)] + ["KaufSuche", "VerkaufSuche"]
    for n in names:
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    b = unreal.load_asset(bp)
    for n, t in (("KaufFilter", "int"), ("VerkaufFilter", "int"), ("KaufText", "string"), ("VerkaufText", "string")):
        variable(bp, n, t)
    if "InvRef" not in BT.list_variables(b):
        BT.add_object_variable(b, "InvRef", unreal.load_asset(P_INV).generated_class())
    for gn, params in (("FilterK", []), ("InvRefK", []), ("KaufSetzenK", [("I", "int", True)]), ("VerkaufSetzenK", [("I", "int", True)])):
        graph_neu(b, gn, params)
    BT.compile_blueprint(b, True)
    for gn, code in (("InvRefK", S_INVREF), ("FilterK", S_FILTER), ("KaufSetzenK", S_KAUFSETZEN), ("VerkaufSetzenK", S_VERKAUFSETZEN),
                     ("RasterK", S_RASTER3), ("KopfK", S_KOPF3), ("OnMouseButtonDown", S_MAUS3)):
        schreiben(graph_neu(b, gn), code)
    meine.append(bp)
    kompilieren(bp)
    speichern()


# Überwacher 08.11.: zwei Rauten (Hunger, Durst) standen im Laden oben links neben dem Namen -> wie die Schnellleiste ausblenden
S_LEISTE2 = S_LEISTE.replace("""        (Widget|SetVisibility (Class|WPlayerStats|GetAshLightBox :self ps) "SelfHitTestInvisible")""", """        (Widget|SetVisibility (Class|WPlayerStats|GetAshLightBox :self ps) "SelfHitTestInvisible")
        (Widget|SetVisibility (Class|WPlayerStats|GetAshDiamonds :self ps) "SelfHitTestInvisible")""").replace("""          (Widget|SetVisibility (Class|WPlayerStats|GetAshLightBox :self ps) "Hidden")""", """          (Widget|SetVisibility (Class|WPlayerStats|GetAshLightBox :self ps) "Hidden")
          (Widget|SetVisibility (Class|WPlayerStats|GetAshDiamonds :self ps) "Hidden")""")
assert S_LEISTE2.count("AshDiamonds") == 2

if ABSCHNITT == "s10n_rauten":
    unreal.load_asset(P_STATS)
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(P_STATS)), widget=ref(f"{bp_pfad(P_STATS)}:WidgetTree.AshDiamonds"), bIsVariable=True)
    meine.append(P_STATS)
    kompilieren(P_STATS)
    b = unreal.load_asset(P_SHOP)
    schreiben(graph_neu(b, "SchnellleisteK"), S_LEISTE2)
    meine.append(P_SHOP)
    kompilieren(P_SHOP)
    speichern()


# ===================== QA-Nachtrag: Tasten ohne Wirkung (Übergabe U4b, Überwacher: vorerst umkehrbar) =====================
# O = Emote (es gibt keine Emotes), T und Steuerkreuz unten = Aufwertmodus, Steuerkreuz unten = Begleiter rufen (keine Begleiter):
# aus IMC_Default nehmen. Die vollständigen Einträge stehen vorher in u4b_tasten_entfernt.json; „qa_tasten_zurueck“ setzt sie wieder ein.
# Bleiben: L = Nahbereichs-Chat (seit Schritt 5), K = Fertigkeiten, Gamepad-Erkennung auf dem Steuerkreuz.
P_IMC = "/Game/Ash/Core/Input/IMC_Default"
TASTEN_RAUS = {("O", "IA_Emote"), ("T", "IA_UpgradeMode"), ("Gamepad_DPad_Down", "IA_UpgradeMode"), ("Gamepad_DPad_Down", "IA_CompanionCall")}
TASTEN_DATEI = "G:/Game/Tools/ash_tables/u4b_tasten_entfernt.json"

if ABSCHNITT in ("qa_tasten", "qa_tasten_zurueck"):
    import json as _json
    ar_ = unreal.AssetRegistryHelpers.get_asset_registry()
    imc_pfad = [str(a.package_name) for a in ar_.get_assets_by_path("/Game/Ash", recursive=True)
                if str(a.asset_class_path.asset_name) == "InputMappingContext" and str(a.asset_name) == "IMC_Default"][0]
    imc = unreal.load_asset(imc_pfad)
    km = imc.get_editor_property("default_key_mappings")
    liste = list(km.get_editor_property("mappings"))
    if ABSCHNITT == "qa_tasten":
        raus = [m for m in liste if (str(m.get_editor_property("key").get_editor_property("key_name")), m.get_editor_property("action").get_name() if m.get_editor_property("action") else "") in TASTEN_RAUS]
        if raus:
            _json.dump([{"key": str(m.get_editor_property("key").get_editor_property("key_name")), "action": m.get_editor_property("action").get_path_name(),
                         "text": m.export_text()} for m in raus], open(TASTEN_DATEI, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        km.set_editor_property("mappings", [m for m in liste if m not in raus])
        print(TAG, "Tasten entfernt", [(str(m.get_editor_property("key").get_editor_property("key_name")), m.get_editor_property("action").get_name()) for m in raus])
    else:
        alt = _json.load(open(TASTEN_DATEI, encoding="utf-8"))
        for e in alt:
            m = unreal.EnhancedActionKeyMapping()
            assert m.import_text(e["text"])
            liste.append(m)
        km.set_editor_property("mappings", liste)
        print(TAG, "Tasten zurück", [e["key"] for e in alt])
    imc.set_editor_property("default_key_mappings", km)
    unreal.EditorAssetLibrary.save_loaded_asset(imc, False)
    print(TAG, "gespeichert", imc_pfad)


# Fensterprüfung 08.11.: Leertaste (Marker) und F (Ziel) kamen auf der Karte nie an. Der Fenster-Ring wertet Tasten vorab aus
# (OnPreviewKeyDown -> AshInvKey) und behält den Fokus; AshInvKey reicht sie bisher nur an Rucksack/Herstellen weiter.
# Neu: auf dem Reiter Karte (AshTab 4) gehen sie an W_Bigmap.AshKartenTasteK. (Ein erster Versuch mit Fokuswechsel ließ den Fokus
# ins Leere laufen; „s9n_kartentasten“ nimmt ihn zurück.)
K_TASTE = """(fn AshKartenTasteK (Name)
  (if (Utilities|String|EqualExactly(String) Name "F")
    (CallFunction|ZielSetzenK)
    (return true)
    (elif (or (Utilities|String|EqualExactly(String) Name "Space Bar") (Utilities|String|EqualExactly(String) Name "Leertaste"))
      (CallFunction|MarkerHierK)
      (return true)
      (else
        (return false)))))"""
R_INVKEY = """(fn AshInvKey (K Shift)
  (bind h (Class|WInventory|AshOptKey (Variables|W_InventoryHUD|GetW_Inventory) K))
  (if h
    (return true)
    (elif (<= (Variables|Default|GetAshTab) 1)
      (bind h1 (Class|WInventory|AshKey (Variables|W_InventoryHUD|GetW_Inventory) K Shift))
      (return h1)
      (elif (== (Variables|Default|GetAshTab) 4)
        (bind h2 (Class|WBigmap|AshKartenTasteK :self (Variables|W_InventoryHUD|GetW_Bigmap) :Name K))
        (return h2)
        (else
          (return false))))))"""
P_RING = "/Game/Ash/UI/W_InventoryHUD"

if ABSCHNITT == "s9n_kartentasten":
    b = unreal.load_asset(P_BIG)
    if "FokusK" in [g.get_name() for g in BT.list_graphs(b)]:
        unreal.BlueprintEditorLibrary.remove_function_graph(b, "FokusK")
    unreal.get_default_object(b.generated_class()).set_editor_property("is_focusable", False)
    schreiben(graph_neu(b, "TickK"), K_TICK)
    graph_neu(b, "AshKartenTasteK", [("Name", "string", True), ("Erledigt", "bool", False)])
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "AshKartenTasteK"), K_TASTE)
    meine.append(P_BIG)
    kompilieren(P_BIG)
    r = unreal.load_asset(P_RING)
    schreiben(graph_neu(r, "AshInvKey"), R_INVKEY)
    meine.append(P_RING)
    kompilieren(P_RING)
    speichern()


# Leertaste auf der Karte = Knopf „Marker setzen (Leertaste)“ (MarkerHierK), nicht die Paket-Funktion ToggleMarker
K_KEY2 = K_KEY.replace("(CallFunction|ToggleMarker)", "(CallFunction|MarkerHierK)")
assert K_KEY2.count("MarkerHierK") == 2

if ABSCHNITT == "s9n_taste":
    b = unreal.load_asset(P_BIG)
    schreiben(graph_neu(b, "OnKeyDown"), K_KEY2)
    meine.append(P_BIG)
    kompilieren(P_BIG)
    speichern()


# ===================== Währung Kupfer · Silber · Gold (S7even 08.11. abends) =====================
# „Ich will die alte Währung nicht, muss auf Gold und Silber geändert werden“, Stufen Kupfer, Silber, Gold (100 Kupfer = 1 Silber,
# 100 Silber = 1 Gold). Intern bleibt ein Wert in Kupfer (Gegenstand „Cash“, Preise in Kupfer). WBP_AshBetrag ist die einzige Stelle,
# die den Wert in Stufen zerlegt und zeigt; die Münze ist das Ash-Liniensymbol, je Stufe eingefärbt.
P_BETRAG = f"{MENUS}/WBP_AshBetrag"
MUENZ_FARBE = {"G": "#E2B54A", "S": "#C9CDD3", "K": "#C27A4A"}
VBT = "Variables|WBP_AshBetrag|Get"
TOENE = {1: "(R=1.000000,G=0.300015,B=0.270164,A=1.000000)", 2: "(R=0.099711,G=0.500000,B=0.094285,A=1.000000)",
         3: "(R=0.791298,G=0.571125,B=0.226966,A=1.000000)", 0: "(R=0.838799,G=0.775822,B=0.644480,A=1.000000)"}


def _farbe_setzen(ton):
    return "\n".join(f"""      (Class|Text|SetColorandOpacity :self ({VBT}{t}) :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor "{TOENE[ton]}" :ColorUseRule "UseColor_Specified"))"""
                     for t in ("Zeichen", "G_T", "S_T", "K_T"))


B_FARBE = "(fn FarbeK (Ton)\n" + "".join(f"""  (if (== Ton {t})
{_farbe_setzen(t)})
""" for t in (0, 1, 2, 3)) + ")"
B_SETZE = f"""(fn SetzeK (Wert Plus Ton)
  (bind a (select (< Wert 0) (* Wert -1) Wert))
  (bind g (/ a 10000))
  (bind s (- (/ a 100) (* g 100)))
  (bind k (- a (* (/ a 100) 100)))
  (Widget|SetText(Text) ({VBT}Zeichen) (Utilities|Text|ToText(String) (select (< Wert 0) "−" (select (> Wert 0) (select Plus "+" "") ""))))
  (Widget|SetText(Text) ({VBT}G_T) (Utilities|Text|ToText(String) (Utilities|String|ToString(Integer) g)))
  (Widget|SetText(Text) ({VBT}S_T) (Utilities|Text|ToText(String) (Utilities|String|ToString(Integer) s)))
  (Widget|SetText(Text) ({VBT}K_T) (Utilities|Text|ToText(String) (Utilities|String|ToString(Integer) k)))
  (if (> g 0)
    (Widget|SetVisibility ({VBT}G) "SelfHitTestInvisible")
    (else
      (Widget|SetVisibility ({VBT}G) "Collapsed")))
  (if (> s 0)
    (Widget|SetVisibility ({VBT}S) "SelfHitTestInvisible")
    (else
      (Widget|SetVisibility ({VBT}S) "Collapsed")))
  (if (or (> k 0) (== a 0))
    (Widget|SetVisibility ({VBT}K) "SelfHitTestInvisible")
    (else
      (Widget|SetVisibility ({VBT}K) "Collapsed")))
  (CallFunction|FarbeK :Ton Ton))"""
B_PRE = """(event UserInterface|EventPreConstruct (IsDesignTime)
  (CallFunction|SetzeK :Wert 12345 :Plus false :Ton 0))"""


def betrag_setzen(ziel, wert, plus, ton):
    return f"(Class|WBPAshBetrag|SetzeK :self {ziel} :Wert {wert} :Plus {plus} :Ton {ton})"


I_FACH3 = f"""(fn FachK ()
  (Widget|SetVisibility ({VI}HorizontalBox_46) "Collapsed")
  (Widget|RemovefromParent ({VI}TextBlock_194))
  (Widget|SetVisibility ({VI}Fach) "HitTestInvisible")
  (bind (gueltig daten) (InventorySystem|GetItemDatafromID (Variables|Default|GetItemID)))
  (bind (dn dd dm dt ikon) (Utilities|Struct|BreakSInventoryItemData daten))
  (Appearance|SetBrushFromSoftTexture ({VI}FachBild) ikon)
  {betrag_setzen(f"({VI}FachBetrag)", "(select (Variables|Default|GetPurchase) (* (Variables|Default|GetPrice) -1) (Variables|Default|GetPrice))", "true", "(select (Variables|Default|GetPurchase) 1 2)")}
  (if (> (Variables|Default|GetAmount) 1)
    (Widget|SetText(Text) ({VI}FachMenge) (Utilities|Text|ToText(String) (Utilities|String|Append "×" (Utilities|String|ToString(Integer) (Variables|Default|GetAmount)))))
    (else
      (Widget|SetText(Text) ({VI}FachMenge) (Utilities|Text|ToText(String) "")))))"""
I_POSTEN3 = f"""(fn PostenAnzeigeK ()
  (bind (gueltig daten) (InventorySystem|GetItemDatafromID (Variables|Default|GetItemID)))
  (bind dn (Utilities|Struct|BreakSInventoryItemData daten))
  (bind n (Utilities|String|Append (Utilities|String|ToString(Name) dn) (Utilities|String|Append " ×" (Utilities|String|ToString(Integer) (Variables|Default|GetAnzahl)))))
  (if (> (Variables|Default|GetAmount) 1)
    (Widget|SetText(Text) ({VI}ItemName) (Utilities|Text|ToText(String) (Utilities|String|Append n (Utilities|String|Append " (je " (Utilities|String|Append (Utilities|String|ToString(Integer) (Variables|Default|GetAmount)) ")")))))
    (else
      (Widget|SetText(Text) ({VI}ItemName) (Utilities|Text|ToText(String) n))))
  {betrag_setzen(f"({VI}ZeileBetrag)", "(select (Variables|Default|GetPurchase) (* (Variables|Default|GetPrice) -1) (Variables|Default|GetPrice))", "true", "(select (Variables|Default|GetPurchase) 1 2)")})"""
S_ZEIGEN5 = f"""(fn KorbZeigenK ()
  (Variables|Default|SetSumme 0)
  (bind kl ({VS}KorbListe))
  (for i (range (Widget|Panel|GetChildrenCount kl))
    (bind p (Utilities|Casting|CastToW_Shop_Item :Object (Widget|Panel|GetChildAt kl i))
      (:then
        (Variables|Default|SetSumme (+ (Variables|Default|GetSumme) (select (Class|WShopItem|GetPurchase :self p) (* (Class|WShopItem|GetPrice :self p) -1) (Class|WShopItem|GetPrice :self p)))))
      (:CastFailed)))
  (bind su (Variables|Default|GetSumme))
  {betrag_setzen(f"({VS}SummeBetrag)", "su", "true", "(select (< su 0) 1 (select (> su 0) 2 0))")}
  {betrag_setzen(f"({VS}DanachBetrag)", f"(+ {S_MUENZEN} su)", "false", "0")}
  (Widget|SetText(Text) ({VS}KorbGrund) (Utilities|Text|ToText(String) ""))
  (Widget|SetText(Text) ({VS}VerkaufInfo) (Utilities|Text|ToText(String) (Utilities|String|Append "Gewicht " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round (Class|BPCMasterInventoryComponent|GetWeight :self {S_INV}))) (Utilities|String|Append " / " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round (Class|BPCMasterInventoryComponent|GetMaximumWeight :self {S_INV}))) " kg"))))))
  {betrag_setzen(f"({VS}VerkaufBetrag)", S_MUENZEN, "false", "3")})"""
INV_BETRAG = f"""(fn AshBetragK ()
  {betrag_setzen("(Variables|W_Inventory|GetAshBetrag)", '(Default|FindItemAmount (Class|BFLShortcuts|GetInventoryComponent (Game|GetPlayerController 0)) "Cash")', "false", "3")})"""


def betrag_einsetzen(bp, name, parent, idx=-1):
    if not w_(bp, name):
        add(bp, f"{bp_pfad(P_BETRAG)}_C", name, parent, idx)
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{name}"), bIsVariable=True)
    return w_(bp, name)


def kette_einhaengen(g, nach_typ, nach_ziel, fn):
    """Ruft fn direkt nach dem Knoten nach_typ auf, dessen Ziel-Pin am Getter nach_ziel hängt (Kette wird umgesteckt)."""
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    if any(str(n.type_id).endswith("|" + fn) for n in infos):
        return "schon da"
    pfad = {str(n.node): n for n in infos}
    treffer = []
    for n in infos:
        if str(n.type_id) != nach_typ:
            continue
        for p_ in n.input_pins:
            for c in p_.connected_pins:
                q = pfad.get(str(c.node))
                if q is not None and str(q.type_id).endswith(nach_ziel):
                    treffer.append(n)
    assert len(treffer) == 1, len(treffer)
    then = next(p_ for p_ in treffer[0].output_pins if str(p_.name) == "then")
    alt = list(then.connected_pins)
    ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, fn)]
    neu = BT.get_node_infos([BT.create_node(g, [i for i in ids if i.endswith("|" + fn)][0], unreal.IntPoint(0, 900))])[0]
    BT.connect_pins(then.pin_id, next(p_ for p_ in neu.input_pins if str(p_.name) == "execute").pin_id)
    if alt:
        BT.connect_pins(next(p_ for p_ in neu.output_pins if str(p_.name) == "then").pin_id, alt[0])
    return "eingehängt"


if ABSCHNITT == "w_betrag":
    bp = P_BETRAG
    if not unreal.EditorAssetLibrary.does_asset_exist(bp):
        neues_wbp(bp)
    unreal.load_asset(bp)
    if not w_(bp, "Wurzel"):
        add(bp, C["HorizontalBox"], "Wurzel")
        z = add(bp, C["TextBlock"], "Zeichen", "Wurzel")
        slot(z, v="CENTER")
        for st in ("G", "S", "K"):
            hb = add(bp, C["HorizontalBox"], st, "Wurzel")
            slot(hb, pad=(0, 0, 6, 0), v="CENTER")
            t = add(bp, C["TextBlock"], f"{st}_T", st)
            slot(t, v="CENTER")
            im = add(bp, C["Image"], f"{st}_I", st)
            slot(im, pad=(3, 0, 0, 0), v="CENTER")
    for t in ("Zeichen", "G_T", "S_T", "K_T"):
        text(w_(bp, t), "", font("F_AshOswald", "Regular", 15), lin("#ECE4D2"))
    for st in ("G", "S", "K"):
        image(w_(bp, f"{st}_I"), brush(MUENZE, (14, 14)), lin(MUENZ_FARBE[st]))
    for n in ("Zeichen", "G", "S", "K", "G_T", "S_T", "K_T"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    b = unreal.load_asset(bp)
    graph_neu(b, "FarbeK", [("Ton", "int", True)])
    graph_neu(b, "SetzeK", [("Wert", "int", True), ("Plus", "bool", True), ("Ton", "int", True)])
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "FarbeK"), B_FARBE)
    schreiben(BT.get_graph(b, "SetzeK"), B_SETZE)
    eg = BT.get_graph(b, "EventGraph")
    if "SetzeK" not in str(BT.read_graph_dsl(eg)):
        schreiben(eg, B_PRE)
    meine.append(bp)
    kompilieren(bp)
    speichern()

if ABSCHNITT == "w_einbau":
    # Händler-Eintrag: Fach und Korb-Posten
    bi = P_SHOPI
    unreal.load_asset(bi)
    betrag_einsetzen(bi, "FachBetrag", "FachPreisZeile", 0)
    betrag_einsetzen(bi, "ZeileBetrag", "HorizontalBox_46")
    for n in ("FachPreis", "FachMuenze", "TextPrice", "ZeileMuenze"):
        w_(bi, n).set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    b_i = unreal.load_asset(bi)
    schreiben(graph_neu(b_i, "FachK"), I_FACH3)
    schreiben(graph_neu(b_i, "PostenAnzeigeK"), I_POSTEN3)
    meine.append(bi)
    kompilieren(bi)
    # Laden: Summe, danach, Münzen unter dem Rucksack
    bp = P_SHOP
    unreal.load_asset(bp)
    for zeile, label, txt, bname in (("SummeZeile", "KorbSumme", "Summe:", "SummeBetrag"), ("DanachZeile", "KorbDanach", "Deine Münzen danach:", "DanachBetrag")):
        if not w_(bp, zeile):
            idx = [x[0] for x in baum(bp) if x[2] == "KorbInnen"].index(label) if False else -1
            add(bp, C["HorizontalBox"], zeile, "KorbInnen", 1 if zeile == "SummeZeile" else 2)
            reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{label}"),
                newParent=ref(f"{bp_pfad(bp)}:WidgetTree.{zeile}"), childIndex=0)
        slot(w_(bp, zeile), pad=(0, 6, 0, 0))
        w_(bp, label).set_editor_property("text", unreal.Text(txt))
        slot(w_(bp, label), pad=(0, 0, 8, 0), v="CENTER")
        betrag_einsetzen(bp, bname, zeile)
        slot(w_(bp, bname), v="CENTER")
    betrag_einsetzen(bp, "VerkaufBetrag", "VerkaufFuss")
    slot(w_(bp, "VerkaufBetrag"), v="CENTER")
    for n in ("VerkaufMuenzen", "VerkaufMuenze"):
        w_(bp, n).set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    b = unreal.load_asset(bp)
    schreiben(graph_neu(b, "KorbZeigenK"), S_ZEIGEN5)
    if "BetragK" in [g.get_name() for g in BT.list_graphs(b)]:
        unreal.BlueprintEditorLibrary.remove_function_graph(b, "BetragK")   # Anzeige läuft jetzt nur über WBP_AshBetrag
    meine.append(bp)
    kompilieren(bp)
    # Rucksack-Fenster: Münzzeile
    pi = "/Game/Ash/UI/W_Inventory"
    unreal.load_asset(pi)
    betrag_einsetzen(pi, "AshBetrag", "AshWeightRow")
    slot(w_(pi, "AshBetrag"), pad=(8, 0, 0, 0), v="CENTER")
    for n in ("AshCoins", "AshCoinIcon"):
        w_(pi, n).set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    bi2 = unreal.load_asset(pi)
    graph_neu(bi2, "AshBetragK")
    BT.compile_blueprint(bi2, True)
    schreiben(BT.get_graph(bi2, "AshBetragK"), INV_BETRAG)
    BT.compile_blueprint(bi2, True)
    print(TAG, "Rucksack", kette_einhaengen(BT.get_graph(bi2, "AshIngTick"), "Widget|SetText(Text)", "|GetAshCoins", "AshBetragK"))
    meine.append(pi)
    kompilieren(pi)
    speichern()


# S7even 08.11. (Fragen-Seite): „Ash World“ lädt die Testinsel. Neues Spiel legt die Welt jetzt auf L_AshTests an (vorher L_AshWorld,
# M0-Entscheidung). Koop und Weiterspielen starten weiter die Karte des gewählten Spielstands.
NEU_KARTE = "L_AshTests"
M_NEU_T = M_NEU_A.replace('"L_AshWorld"', f'"{NEU_KARTE}"')
assert M_NEU_T.count(NEU_KARTE) == 2

if ABSCHNITT == "aw_testinsel":
    b = unreal.load_asset(P_MAIN)
    g = BT.get_graph(b, "NeuesSpiel")
    leeren(g)
    schreiben(g, M_NEU_T)
    meine.append(P_MAIN)
    kompilieren(P_MAIN)
    speichern()


# ===================== Feuer-Fenster nach Herstellen-Fassung 3 (QA C7, S7even 08.11.: „jetzt“) =====================
# Lagerfeuer und Ofen: neben dem Rucksack das Feuer mit Brennstoffleiste, Brennstoff- und Kochfächern. Die Fächer kommen aus den
# Listen der Feuerstelle (Fuel Types, Final Refined Items); ein Klick legt ein Stück über den Paket-Weg SERVER Add Refinery Item
# hinein (als Brennstoff bzw. zum Garen). „Im Feuer“ und „Fertig“ bleiben die Paket-Zeilen (Fortschritt, Klick nimmt Fertiges).
P_FACH = f"{MENUS}/WBP_AshFeuerFach"
P_REF = "/Game/Ash/UI/W_Refinery"
VF = "Variables|WBP_AshFeuerFach|Get"
VR = "Variables|W_Refinery|Get"
F_INV = "(Class|BFLShortcuts|GetInventoryComponent (Widget|GetOwningPlayer))"
F_ZAEHLEN = f"""(fn ZaehlenK ()
  (bind n (Default|FindItemAmount {F_INV} (Variables|Default|GetItemID)))
  (Widget|SetText(Text) ({VF}Zahl) (Utilities|Text|ToText(String) (Utilities|String|ToString(Integer) n)))
  (Widget|SetRenderOpacity self (select (> n 0) 1.0 0.35)))"""
F_LEGEN = f"""(fn LegenK ()
  (bind inv {F_INV})
  (bind liste (Class|BPCMasterInventoryComponent|GetInventory :self inv))
  (bind gesucht (Utilities|String|ToString(Name) (Variables|Default|GetItemID)))
  (Variables|Default|SetIndex -1)
  (for i (range (Utilities|Array|Length liste))
    (bind (id menge) (Utilities|Struct|BreakSInventoryItem (Utilities|Array|Get(acopy) liste i)))
    (if (and (< (Variables|Default|GetIndex) 0) (and (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) id) gesucht) (> menge 0)))
      (Variables|Default|SetIndex i)))
  (if (>= (Variables|Default|GetIndex) 0)
    (Class|BPCPlayerInventoryComponent|SERVERAddRefineryItem inv (Variables|Default|GetIndex) inv (Variables|Default|GetRC) (Variables|Default|GetBrennstoff) 1)))"""
F_EG = f"""(event UserInterface|EventConstruct
  (bind (gueltig daten) (InventorySystem|GetItemDatafromID (Variables|Default|GetItemID)))
  (bind (dn dd dm dt ikon) (Utilities|Struct|BreakSInventoryItemData daten))
  (Appearance|SetBrushFromSoftTexture ({VF}Bild) ikon)
  (CallFunction|ZaehlenK))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (CallFunction|ZaehlenK))"""
F_MAUS = f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (CallFunction|LegenK)
  {H})"""


def _faecher(keys, raster, brenn, z):
    return f"""        (bind {z}k {keys})
        (for {z} (range (Utilities|Array|Length {z}k))
          (bind w (UserInterface|CreateWidget "{P_FACH}.WBP_AshFeuerFach_C" (Widget|GetOwningPlayer)))
          (Class|WBPAshFeuerFach|SetItemID (Utilities|Array|Get(acopy) {z}k {z}) :self w)
          (Class|WBPAshFeuerFach|SetBrennstoff {brenn} :self w)
          (Class|WBPAshFeuerFach|SetRC rc :self w)
          (Widget|AddChildtoUniformGrid ({VR}{raster}) w (/ {z} 4) (- {z} (* (/ {z} 4) 4))))"""


R_FAECHER = f"""(fn AshFaecherK ()
  (bind rc (Variables|Default|GetRefineryComponentReference))
  (Utilities|IsValid rc
    (:"Is Valid"
      (if (== (Widget|Panel|GetChildrenCount ({VR}BrennFaecher)) 0)
{_faecher("(Utilities|Map|Keys (Class|BPCItemRefinery|GetFuelTypes :self rc))", "BrennFaecher", "true", "i")}
{_faecher("(Utilities|Map|Keys (Class|BPCItemRefinery|GetFinalRefinedItems :self rc))", "KochFaecher", "false", "j")}))
    (:"Is Not Valid")))"""
R_FUEL = f"""(fn UpdateFuel ()
  (bind cf (Variables|Default|GetCurrentFuel))
  (bind mf (Variables|Default|GetMaxFuel))
  (Progress|SetPercent ({VR}Progress_Fuel) (/ cf mf))
  (bind sek (Math|Float|Truncate cf))
  (bind mi (/ sek 60))
  (bind se (- sek (* mi 60)))
  (Widget|SetText(Text) ({VR}Text_Fuel) (Utilities|Text|ToText(String) (Utilities|String|Append "Brennstoff · brennt noch " (Utilities|String|Append (Utilities|String|ToString(Integer) mi) (Utilities|String|Append (select (< se 10) ":0" ":") (Utilities|String|ToString(Integer) se))))))
  (return))"""
FEUER_TEXTE = {"TextBlock_8": "Feuer", "Text_Fuel_3": "Klick auf Brennstoff legt ein Stück nach, Klick auf Kochgut legt es ins Feuer. Fertiges nimmt ein Klick heraus.",
               "Text_Fuel_2": "Brennstoff", "Text_Fuel_5": "Kochen", "Text_Fuel_1": "Im Feuer", "Text_Fuel_4": "Fertig"}   # Text_Fuel_1 ist die Überschrift, Text_Fuel_3 der Hinweis


def nach_ereignis_einhaengen(g, endung, fn):
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    if any(str(n.type_id).endswith("|" + fn) for n in infos):
        return "schon da"
    ev = [n for n in infos if str(n.type_id).endswith(endung) and str(n.type_id).startswith("AddEvent")]
    assert len(ev) == 1, [str(n.type_id) for n in ev]
    then = next(p_ for p_ in ev[0].output_pins if str(p_.name) == "then")
    alt = list(then.connected_pins)
    ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, fn)]
    neu = BT.get_node_infos([BT.create_node(g, [i for i in ids if i.endswith("|" + fn)][0], unreal.IntPoint(0, -300))])[0]
    BT.connect_pins(then.pin_id, next(p_ for p_ in neu.input_pins if str(p_.name) == "execute").pin_id)
    if alt:
        BT.connect_pins(next(p_ for p_ in neu.output_pins if str(p_.name) == "then").pin_id, alt[0])
    return "eingehängt"


if ABSCHNITT == "feuer_fach":
    bp = P_FACH
    if not unreal.EditorAssetLibrary.does_asset_exist(bp):
        neues_wbp(bp)
    unreal.load_asset(bp)
    if not w_(bp, "Rahmen"):
        add(bp, C["Border"], "Rahmen")
        sb = add(bp, C["SizeBox"], "Groesse", "Rahmen")
        ov = add(bp, C["Overlay"], "Flaeche", "Groesse")
        add(bp, C["Image"], "Bild", "Flaeche")
        add(bp, C["TextBlock"], "Zahl", "Flaeche")
    r = w_(bp, "Rahmen")
    r.set_editor_property("background", kasten_brush())
    r.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))
    w_(bp, "Groesse").set_width_override(72)
    w_(bp, "Groesse").set_height_override(72)
    w_(bp, "Bild").set_editor_property("brush", brush(size=(46, 46)))
    slot(w_(bp, "Bild"), h="CENTER", v="CENTER")
    text(w_(bp, "Zahl"), "0", font("F_AshOswald", "Regular", 14), lin("#ECE4D2"), shadow=SCHATTEN)
    slot(w_(bp, "Zahl"), pad=(0, 0, 6, 3), h="RIGHT", v="BOTTOM")
    for n in ("Bild", "Zahl"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    b = unreal.load_asset(bp)
    variable(bp, "ItemID", "name")
    variable(bp, "Brennstoff", "bool")
    variable(bp, "Index", "int")
    if "RC" not in BT.list_variables(b):
        BT.add_object_variable(b, "RC", unreal.load_asset("/Game/Ash/Core/Components/BPC_ItemRefinery").generated_class())
    graph_neu(b, "ZaehlenK")
    graph_neu(b, "LegenK")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "ZaehlenK"), F_ZAEHLEN)
    schreiben(BT.get_graph(b, "LegenK"), F_LEGEN)
    schreiben(graph_neu(b, "OnMouseButtonDown"), F_MAUS)
    eg = BT.get_graph(b, "EventGraph")
    if "ZaehlenK" not in str(BT.read_graph_dsl(eg)):
        schreiben(eg, F_EG)
    meine.append(bp)
    kompilieren(bp)
    speichern()

if ABSCHNITT == "feuer_fenster":
    bp = P_REF
    unreal.load_asset(bp)
    for raster, spalte, alt in (("BrennFaecher", "VerticalBox_0", "fuelscrollbox"), ("KochFaecher", "VerticalBox", "SupportedItemsScrollbox")):
        if not w_(bp, raster):
            add(bp, UGP, raster, spalte)
        rg = w_(bp, raster)
        rg.set_editor_property("slot_padding", unreal.Margin(3, 3, 3, 3))
        rg.set_editor_property("min_desired_slot_width", 78)
        rg.set_editor_property("min_desired_slot_height", 78)
        slot(rg, pad=(0, 6, 0, 0), h="LEFT")
        w_(bp, alt).set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{raster}"), bIsVariable=True)
    for n, t in FEUER_TEXTE.items():
        w_(bp, n).set_editor_property("text", unreal.Text(t))
    w_(bp, "Text_Fuel_3").set_editor_property("auto_wrap_text", True)
    # Fächer direkt unter die Brennstoffleiste (Vorlage), Hinweis darunter, dann Im Feuer und Fertig
    reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.HorizontalBox_0"),
        newParent=ref(f"{bp_pfad(bp)}:WidgetTree.VerticalBox_1"), childIndex=2)
    pf = w_(bp, "Progress_Fuel")
    pf.set_editor_property("fill_color_and_opacity", lin("#D9822B", 0.85))
    w_(bp, "Text_Fuel").set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=lin("#ECE4D2")))
    b = unreal.load_asset(bp)
    graph_neu(b, "AshFaecherK")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "AshFaecherK"), R_FAECHER)
    schreiben(graph_neu(b, "Update Fuel"), R_FUEL)
    BT.compile_blueprint(b, True)
    print(TAG, "Takt", nach_ereignis_einhaengen(BT.get_graph(b, "EventGraph"), "EventTick", "AshFaecherK"))
    meine.append(bp)
    kompilieren(bp)
    speichern()


# ===================== Händler: Ziehen in den Korb und Stückzahl je Posten (S7even 08.11. abends) =====================
# „Ziehen zusätzlich bauen. Und man soll auch die Stückzahl ändern können.“ Ziehen wie im Rucksack ohne Paket-Drag: Maus drücken
# merkt sich das Fach, ab 8 px folgt ein Bild dem Zeiger, Loslassen über dem Korb legt hinein, ein Posten außerhalb des Korbs fliegt
# raus; ohne Bewegung bleibt es ein Klick. Posten haben − und + (Verkauf höchstens so viele, wie im Rucksack liegen).
ZIEH_ICON = "(bind (gueltig daten) (InventorySystem|GetItemDatafromID (Class|WShopItem|GetItemID :self e)))"
S_ZSTART = f"""(fn ZiehStartK (Eintrag)
  (Variables|Default|SetZiehEintrag Eintrag)
  (Variables|Default|SetGedrueckt true)
  (Variables|Default|SetZieht false)
  (Variables|Default|SetZiehStart (Viewport|GetMousePositiononPlatform)))"""
S_ZTICK = f"""(fn ZiehTickK ()
  (if (Variables|Default|GetGedrueckt)
    (bind pos (Viewport|GetMousePositiononPlatform))
    (if (and (not (Variables|Default|GetZieht)) (> (Math|Vector2D|Distance2D pos (Variables|Default|GetZiehStart)) 8.0))
      (Variables|Default|SetZieht true)
      (bind e (Variables|Default|GetZiehEintrag))
      {ZIEH_ICON}
      (bind (dn dd dm dt ikon) (Utilities|Struct|BreakSInventoryItemData daten))
      (Appearance|SetBrushFromSoftTexture ({VS}ZiehBild) ikon)
      (Widget|SetVisibility ({VS}ZiehBild) "HitTestInvisible"))
    (if (Variables|Default|GetZieht)
      (bind (lx ly) (Math|Vector2D|BreakVector2D (UserInterface|Geometry|AbsolutetoLocal(Vector) (Widget|GetCachedGeometry ({VS}CanvasPanel_0)) pos)))
      (Layout|CanvasSlot|SetPosition (Slot|SlotasCanvasSlot ({VS}ZiehBild)) (Math|Vector2D|MakeVector2D (- lx 28.0) (- ly 28.0))))))"""
S_ZENDE = f"""(fn ZiehEndeK ()
  (Variables|Default|SetGedrueckt false)
  (Variables|Default|SetZieht false)
  (Widget|SetVisibility ({VS}ZiehBild) "Collapsed"))"""
KLICK_TON = '(Audio|PlaySound2D "/Game/Ash/Shared/BaseAssets/Audio/Sounds/Effects/WAV_UI_Click_01.WAV_UI_Click_01" 1.0 0.5)'
S_ZUP = f"""(fn OnMouseButtonUp (MyGeometry MouseEvent)
  (if (Variables|Default|GetGedrueckt)
    (bind e (Variables|Default|GetZiehEintrag))
    (bind ueber (UserInterface|Geometry|IsUnderLocation (Widget|GetCachedGeometry ({VS}KorbKasten)) (Input|PointerEvent|GetScreenSpacePosition MouseEvent)))
    (bind drin (Class|WShopItem|GetImKorb :self e))
    (if (or (Variables|Default|GetZieht) (> (Math|Vector2D|Distance2D (Input|PointerEvent|GetScreenSpacePosition MouseEvent) (Variables|Default|GetZiehStart)) 8.0))   ; schnelles Ziehen ohne Takt dazwischen
      (if (and (not drin) ueber)
        (CallFunction|InKorbK :Eintrag e)
        (CallFunction|ZiehEndeK)
        {H}
        (elif (and drin (not ueber))
          (CallFunction|AusKorbK :Posten e)
          (CallFunction|ZiehEndeK)
          {H}
          (else
            (CallFunction|ZiehEndeK)
            {H})))
      (else
        {KLICK_TON}
        (if drin
          (CallFunction|AusKorbK :Posten e)
          (CallFunction|ZiehEndeK)
          {H}
          (else
            (CallFunction|InKorbK :Eintrag e)
            (CallFunction|ZiehEndeK)
            {H}))))
    (else
      {U})))"""
S_RASTER4 = S_RASTER3[:-1] + "\n  (CallFunction|ZiehTickK))"
S_POSTEN2 = S_POSTEN.replace("  (Class|WShopItem|SetImKorb true :self w)\n", "  (Class|WShopItem|SetImKorb true :self w)\n  (Class|WShopItem|SetEinzelpreis (Class|WShopItem|GetPrice :self Eintrag) :self w)\n")
assert S_POSTEN2 != S_POSTEN
I_DOWN = f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if (and (Variables|Default|GetImKorb) (UserInterface|Geometry|IsUnderLocation (Widget|GetCachedGeometry ({VI}Minus)) (Input|PointerEvent|GetScreenSpacePosition MouseEvent)))
    (CallFunction|MengeK :D -1)
    {H}
    (elif (and (Variables|Default|GetImKorb) (UserInterface|Geometry|IsUnderLocation (Widget|GetCachedGeometry ({VI}Plus)) (Input|PointerEvent|GetScreenSpacePosition MouseEvent)))
      (CallFunction|MengeK :D 1)
      {H}
      (elif (Input|PointerEvent|IsMouseButtonDown MouseEvent "LeftMouseButton")
        (Class|WShop|ZiehStartK :self (Variables|Default|GetShopWidgetReference) :Eintrag self)
        {H}
        (else
          {U})))))"""
I_MENGE = f"""(fn MengeK (D)
  (bind neu (+ (Variables|Default|GetAnzahl) D))
  (bind hoechst (select (Variables|Default|GetPurchase) 9999 (Default|FindItemAmount (Class|BFLShortcuts|GetInventoryComponent (Widget|GetOwningPlayer)) (Variables|Default|GetItemID))))
  (if (and (>= neu 1) (<= neu hoechst))
    (Variables|Default|SetPrice (* (Variables|Default|GetEinzelpreis) neu))   ; erst Preis: neu ist ein reiner Knoten und läse nach SetAnzahl die neue Anzahl
    (Variables|Default|SetAnzahl neu)
    (Class|WShop|KorbZeigenK :self (Variables|Default|GetShopWidgetReference))))"""
I_POSTEN4 = I_POSTEN3[:-1] + f"""
  (Widget|SetVisibility ({VI}Minus) "Visible")
  (Widget|SetVisibility ({VI}Plus) "Visible")
  (Widget|SetVisibility ({VI}TextBlock_194) "Collapsed")
  (Widget|SetVisibility ({VI}TextBlock_274) "Collapsed"))"""   # Paket-Hover blendet im Korb sonst Beschreibung und „Klick: kaufen“ ein

I_POSTEN5 = I_POSTEN4.replace('" (je "', '"\n(je "')   # zweite Zeile statt Umbruch mitten im Wort
assert I_POSTEN5 != I_POSTEN4
# Paket färbt Zeile bei Maus/Fokus rot und den Namen schwarz (alte Listenansicht); im Takt danach Ash-Farben setzen.
I_FARBE = """(fn AshFarbeK ()
  (if (and (Variables|Default|GetImKorb) (Widget|IsHovered self))
    (Appearance|SetBrushColor (Variables|W_Shop_Item|GetBackground) "(R=0.850000,G=0.620000,B=0.250000,A=0.120000)")
    (else
      (Appearance|SetBrushColor (Variables|W_Shop_Item|GetBackground) "(R=0.000000,G=0.000000,B=0.000000,A=0.100000)")))
  (Class|Text|SetColorandOpacity :self (Variables|W_Shop_Item|GetItemName) :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor "(R=0.930000,G=0.890000,B=0.820000,A=1.000000)" :ColorUseRule "UseColor_Specified")))"""

# Gleiche Ware ein zweites Mal in den Korb: Anzahl am vorhandenen Posten erhöhen statt eines zweiten Postens.
_P_KOPF = "(fn PostenNeuK (Eintrag Anzahl)\n"
assert S_POSTEN2.startswith(_P_KOPF)
S_POSTEN3 = _P_KOPF + f"""  (Variables|Default|SetGefunden false)
  (bind kl ({VS}KorbListe))
  (for i (range (Widget|Panel|GetChildrenCount kl))
    (bind p (Utilities|Casting|CastToW_Shop_Item :Object (Widget|Panel|GetChildAt kl i))
      (:then
        (if (and (not (Variables|Default|GetGefunden)) (and (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) (Class|WShopItem|GetItemID :self p)) (Utilities|String|ToString(Name) (Class|WShopItem|GetItemID :self Eintrag))) (== (select (Class|WShopItem|GetPurchase :self p) 1 0) (select (Class|WShopItem|GetPurchase :self Eintrag) 1 0))))
          (Variables|Default|SetGefunden true)
          (Class|WShopItem|MengeK :self p :D Anzahl)))
      (:CastFailed)))
  (if (not (Variables|Default|GetGefunden))
""" + S_POSTEN2[len(_P_KOPF):-1] + "))"

if ABSCHNITT == "h_ziehen":
    bi = P_SHOPI
    unreal.load_asset(bi)
    for n, zeichen in (("Minus", "−"), ("Plus", "+")):
        if not w_(bi, n):
            k = add(bi, C["Border"], n, "HorizontalBox_46")
            t = add(bi, C["TextBlock"], n + "Text", n)
        k = w_(bi, n)
        k.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=KNOPF_GRUND, outline=(1, KNOPF_RAND)))
        k.set_editor_property("padding", unreal.Margin(7, 0, 7, 1))
        k.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
        slot(k, pad=(6 if n == "Minus" else 3, 0, 0, 0), v="CENTER")
        text(w_(bi, n + "Text"), zeichen, font("F_AshOswald", "Regular", 15), HELL)
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bi)), widget=ref(f"{bp_pfad(bi)}:WidgetTree.{n}"), bIsVariable=True)
    variable(bi, "Einzelpreis", "int")
    slot(w_(bi, "ItemName"), fill=True)   # Name nimmt den freien Platz, Betrag und − + stehen rechts
    w_(bi, "ItemName").set_editor_property("auto_wrap_text", True)   # „Apple ×3 (je 4)“ bricht um statt in den Preis zu laufen
    slot(w_(bi, "ZeileBetrag"), pad=(6, 0, 0, 0), v="CENTER")
    b_i = unreal.load_asset(bi)
    graph_neu(b_i, "MengeK", [("D", "int", True)])
    BT.compile_blueprint(b_i, True)
    schreiben(BT.get_graph(b_i, "MengeK"), I_MENGE)
    schreiben(graph_neu(b_i, "PostenAnzeigeK"), I_POSTEN5)
    schreiben(graph_neu(b_i, "AshFarbeK"), I_FARBE)
    BT.compile_blueprint(b_i, True)
    print(TAG, "Farbe", nach_ereignis_einhaengen(BT.get_graph(b_i, "EventGraph"), "EventTick", "AshFarbeK"))
    meine.append(bi)
    kompilieren(bi)
    bp = P_SHOP
    unreal.load_asset(bp)
    if not w_(bp, "ZiehBild"):
        add(bp, C["Image"], "ZiehBild", "CanvasPanel_0")
    w_(bp, "KorbHinweis").set_editor_property("text", unreal.Text("Klick oder Ziehen legt eine Ware in den Korb, Ziehen aus dem Korb nimmt sie heraus. − und + ändern die Anzahl."))
    zb = w_(bp, "ZiehBild")
    zb.set_editor_property("brush", brush(size=(56, 56)))
    zb.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    zs = zb.get_editor_property("slot")
    zs.set_auto_size(True)
    for n in ("ZiehBild", "CanvasPanel_0", "KorbKasten"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    b = unreal.load_asset(bp)
    for n, t in (("Gedrueckt", "bool"), ("Zieht", "bool"), ("ZiehStart", "vector2d"), ("Gefunden", "bool")):
        variable(bp, n, t)
    if "ZiehEintrag" not in BT.list_variables(b):
        BT.add_object_variable(b, "ZiehEintrag", unreal.load_asset(P_SHOPI).generated_class())
    graph_neu(b, "ZiehStartK")
    g = BT.get_graph(b, "ZiehStartK")
    if "Eintrag" not in str(BT.read_graph_dsl(g)):
        BT.add_object_function_param(g, "Eintrag", unreal.load_asset(P_SHOPI).generated_class(), True)
    for gn in ("ZiehTickK", "ZiehEndeK"):
        graph_neu(b, gn)
    BT.compile_blueprint(b, True)
    for gn, code in (("ZiehStartK", S_ZSTART), ("ZiehTickK", S_ZTICK), ("ZiehEndeK", S_ZENDE), ("OnMouseButtonUp", S_ZUP),
                     ("RasterK", S_RASTER4), ("PostenNeuK", S_POSTEN3)):
        schreiben(graph_neu(b, gn), code)
    meine.append(bp)
    kompilieren(bp)
    b_i = unreal.load_asset(bi)
    schreiben(graph_neu(b_i, "OnMouseButtonDown"), I_DOWN)   # vorher Paket: Klick = Select sofort beim Drücken
    meine.append(bi)
    kompilieren(bi)
    speichern()



# ===================== Münzbilder Gold, Silber, Kupfer und Fach-Symbol Münzstapel (Überwacher 08.11.) =====================
# „Die drei Münzen sind nicht zu unterscheiden“: je Stufe ein eigenes Bild (Tools/ash_muenzen_bilder.py, Quelle
# docs/concept-art/muenzen), etwa so hoch wie die Ziffern; das Rucksack-Fach zeigt einen Münzstapel statt des weißen Kreises.
MUENZ_BILD = {"G": "T_AshMuenze_Gold", "S": "T_AshMuenze_Silber", "K": "T_AshMuenze_Kupfer"}
ICONS = "/Game/Ash/UI/Icons"


def ui_bild(datei, ziel, name):
    if not eal.does_asset_exist(f"{ziel}/{name}"):
        t = unreal.AssetImportTask()
        for k, v in dict(filename=datei, destination_path=ziel, destination_name=name, automated=True, replace_existing=True, save=False).items():
            t.set_editor_property(k, v)
        tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{ziel}/{name}")
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    meine.append(f"{ziel}/{name}")
    return tex


if ABSCHNITT == "w_muenzbilder":
    q = "G:/Game/docs/concept-art/muenzen"
    for n in list(MUENZ_BILD.values()) + ["T_AshIcon_UI_Muenzen"]:
        ui_bild(f"{q}/{n}.png", ICONS, n)
    bp = P_BETRAG
    unreal.load_asset(bp)
    for st in ("G", "S", "K"):
        image(w_(bp, f"{st}_I"), brush(f"{ICONS}/{MUENZ_BILD[st]}", (17, 17)), lin("#FFFFFF"))
        slot(w_(bp, f"{st}_I"), pad=(3, 0, 0, 1), v="CENTER")
        slot(w_(bp, st), pad=(0, 0, 9, 0), v="CENTER")
    meine.append(bp)
    kompilieren(bp)
    # Gegenstandstabelle: Cash-Symbol = Münzstapel
    import csv, io, re
    LIB = unreal.DataTableFunctionLibrary
    dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
    alt = LIB.export_data_table_to_csv_string(dt)
    r = list(csv.reader(io.StringIO(alt)))
    sp = r[0].index("Item Icon")
    for z in r[1:]:
        if z[0] == "Cash":
            z[sp] = f"{ICONS}/T_AshIcon_UI_Muenzen.T_AshIcon_UI_Muenzen"
    fix = lambda c: re.sub(r"Hide Mesh=\(([^)\"]+)\)", lambda m: "Hide Mesh=(" + ",".join(f'"{x.strip()}"' for x in m[1].split(",")) + ")", c)
    o = io.StringIO(); csv.writer(o, lineterminator="\n").writerows([[fix(c) for c in z] for z in r])
    ok = LIB.fill_data_table_from_csv_string(dt, o.getvalue())
    nach = {z[0]: z for z in csv.reader(io.StringIO(LIB.export_data_table_to_csv_string(dt)))}
    abw = [z[0] for z in r[1:] if nach.get(z[0]) != z]
    if ok and not abw:
        meine.append("/Game/Ash/Core/Data/Inventory/DT_ItemData")
        print(TAG, "Tabelle: Cash-Symbol Münzstapel")
    else:
        LIB.fill_data_table_from_csv_string(dt, alt)
        print(TAG, "Tabelle ZURÜCK", abw[:5])
    speichern()



# ===================== Rucksack: eigener Name wie im Hauptmenü (Überwacher 08.11.: „Alpha-719536AB418AD4“) =====================
INV_NAME = """(fn EigenerNameK ()
  (bind id (Online|AdvancedFriends|SteamAPI|GetLocalSteamIDFromSteam))
  (if (Online|AdvancedSessions|PlayerInfo|PlayerID|IsValidUniqueNetID id)
    (bind n (Online|AdvancedFriends|SteamAPI|GetSteamPersonaName id))
    (return n)
    (else
      (bind r (Utilities|Platform|GetPlatformUserName))
      (return r))))"""
INV_ROH = "(PlayerState|GetPlayerName (Game|GetPlayerState 0))"

if ABSCHNITT == "inv_name":
    bp = "/Game/Ash/UI/W_Inventory"
    b = unreal.load_asset(bp)
    graph_neu(b, "EigenerNameK", [("Name", "string", False)])
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "EigenerNameK"), INV_NAME)
    BT.compile_blueprint(b, True)
    # Quelle ist die gesicherte Fassung: Zurückschreiben des gelesenen Texts scheitert sonst, weil das Lesen
    # GetMaximumHealth der gleichnamigen Funktion in BP_Environmental zuordnet (richtig: BPC_PlayerStatsComponent).
    alt = open("G:/Game/Tools/ash_tables/backup/W_Inventory_AshValues_vor_name.txt", encoding="utf-8").read()
    assert alt.count(INV_ROH) == 1 and alt.startswith("(fn AshValues ()\n"), alt[:80]
    neu = (alt.replace("(fn AshValues ()\n", "(fn AshValues ()\n  (bind eigname (CallFunction|EigenerNameK))\n", 1)
              .replace(INV_ROH, "eigname").replace("(Class|BPEnvironmental|GetMaximumHealth", "(Class|BPCPlayerStatsComponent|GetMaximumHealth")
              .replace("(PlayerStatSystem|BPI_PlayerStats_GetPlayerStats ", "(PlayerStatSystem|BPIPlayerStatsGetPlayerStats(Message) "))
    schreiben(graph_neu(b, "AshValues"), neu)
    if "AshProbe" in [g.get_name() for g in BT.list_graphs(b)]:
        unreal.BlueprintEditorLibrary.remove_function_graph(b, "AshProbe")
    print(TAG, "AshValues", "EigenerNameK" in str(BT.read_graph_dsl(BT.get_graph(b, "AshValues"))))
    meine.append(bp)
    kompilieren(bp)
    speichern()



# ===================== Rucksack-Fach der Münzen ohne Zahl (Überwacher 08.11.: „12.345“ im Fach verwirrt, der Wert steht unten) =====================
# Update Data lässt sich nicht als Text zurückschreiben; darum hinter jedes SetText der Mengenzahl ein Aufruf von AshMuenzFachK.
FM_CODE = """(fn AshMuenzFachK ()
  (bind (id menge) (Utilities|Struct|BreakSInventoryItem (Variables|Default|GetItemData)))
  (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) id) "Cash")
    (Widget|SetText(Text) (Variables|W_ItemSlot|GetAmountText) (Utilities|Text|ToText(String) ""))))"""


def nach_knoten_einhaengen(g, ist_ziel, fn):
    """Hinter jeden Knoten, für den ist_ziel(info, quellen) gilt, einen Aufruf von fn setzen (then -> fn -> alter Nachfolger)."""
    import re
    k = lambda pid: re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(pid))
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    von = {k(p.pin_id): ni for ni in infos for p in ni.output_pins}
    ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, fn)]
    typ = [i for i in ids if i.endswith("|" + fn)][0]
    n = 0
    for ni in infos:
        quellen = {str(p.name): [von.get(k(c)) for c in p.connected_pins] for p in ni.input_pins}
        if not ist_ziel(ni, quellen):
            continue
        then = next(p for p in ni.output_pins if str(p.name) == "then")
        alt = list(then.connected_pins)
        nachfolger = [x for x in infos if any(k(p.pin_id) in [k(c) for c in alt] for p in x.input_pins)]
        if any(str(x.type_id).endswith("|" + fn) for x in nachfolger):
            continue   # schon eingehängt
        neu = BT.get_node_infos([BT.create_node(g, typ, unreal.IntPoint(0, 0))])[0]
        if alt:
            BT.break_pins(then.pin_id, alt[0])
        BT.connect_pins(then.pin_id, next(p for p in neu.input_pins if str(p.name) == "execute").pin_id)
        if alt:
            BT.connect_pins(next(p for p in neu.output_pins if str(p.name) == "then").pin_id, alt[0])
        n += 1
    return n


if ABSCHNITT == "fach_muenzen":
    bp = "/Game/Ash/UI/W_ItemSlot"
    b = unreal.load_asset(bp)
    graph_neu(b, "AshMuenzFachK")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "AshMuenzFachK"), FM_CODE)
    BT.compile_blueprint(b, True)
    ziel = lambda ni, q: (str(ni.type_id).endswith("SetText(Text)")
                          and any(s is not None and str(s.type_id).endswith("GetAmountText") for s in q.get("self", [])))
    print(TAG, "eingehängt", nach_knoten_einhaengen(BT.get_graph(b, "Update Data"), ziel, "AshMuenzFachK"))
    meine.append(bp)
    kompilieren(bp)
    speichern()



# ===================== Korb-Posten zweizeilig (Überwacher 08.11.) =====================
# Zeile 1 der Name, darunter klein „×3 · je 4“; Betrag rechtsbündig in eigener Spalte, Betrag und − + auf Höhe der ersten Zeile.
_NAME_ALT = I_POSTEN3[I_POSTEN3.index("  (if (> (Variables|Default|GetAmount) 1)"):I_POSTEN3.index("(Utilities|Text|ToText(String) n))))") + len("(Utilities|Text|ToText(String) n))))") + 1]
assert _NAME_ALT.count("ItemName") == 2, _NAME_ALT
_NAME_NEU = f"""  (Widget|SetText(Text) ({VI}ItemName) (Utilities|Text|ToText(String) (Utilities|String|ToString(Name) dn)))
  (bind anz (Utilities|String|Append "×" (Utilities|String|ToString(Integer) (Variables|Default|GetAnzahl))))
  (if (> (Variables|Default|GetAmount) 1)
    (Widget|SetText(Text) ({VI}PostenUnter) (Utilities|Text|ToText(String) (Utilities|String|Append anz (Utilities|String|Append " · je " (Utilities|String|ToString(Integer) (Variables|Default|GetAmount))))))
    (else
      (Widget|SetText(Text) ({VI}PostenUnter) (Utilities|Text|ToText(String) anz))))
"""
I_POSTEN6 = I_POSTEN4.replace(_NAME_ALT, _NAME_NEU)
assert I_POSTEN6 != I_POSTEN4

if ABSCHNITT == "korb_zeile":
    bi = P_SHOPI
    unreal.load_asset(bi)
    if not w_(bi, "PostenText"):
        reg("WrapWidgets", widgetBlueprint=ref(bp_pfad(bi)), widgets=[ref(f"{bp_pfad(bi)}:WidgetTree.ItemName")], wrapperClass=ref(C["VerticalBox"]))
        vb = [e[0] for e in baum(bi) if e[1] == "VerticalBox" and e[2] == "HorizontalBox_46"][0]
        reg("RenameWidget", widgetBlueprint=ref(bp_pfad(bi)), widget=ref(f"{bp_pfad(bi)}:WidgetTree.{vb}"), newDisplayName="PostenText")
        add(bi, C["TextBlock"], "PostenUnter", "PostenText")
    if not w_(bi, "BetragSpalte"):
        reg("WrapWidgets", widgetBlueprint=ref(bp_pfad(bi)), widgets=[ref(f"{bp_pfad(bi)}:WidgetTree.ZeileBetrag")], wrapperClass=ref(C["SizeBox"]))
        sb = [e[0] for e in baum(bi) if e[1] == "SizeBox" and e[2] == "HorizontalBox_46"][0]
        reg("RenameWidget", widgetBlueprint=ref(bp_pfad(bi)), widget=ref(f"{bp_pfad(bi)}:WidgetTree.{sb}"), newDisplayName="BetragSpalte")
    slot(w_(bi, "PostenText"), pad=(8, 0, 0, 0), fill=True, v="TOP")
    w_(bi, "ItemName").set_editor_property("auto_wrap_text", False)
    w_(bi, "ItemName").set_editor_property("clipping", unreal.WidgetClipping.CLIP_TO_BOUNDS)
    slot(w_(bi, "ItemName"), pad=(0, 0, 0, 0))
    text(w_(bi, "PostenUnter"), "", font("F_AshSourceSans", "Regular", 12), lin("#9B9284"))
    w_(bi, "BetragSpalte").set_width_override(64)
    slot(w_(bi, "BetragSpalte"), pad=(6, 1, 0, 0), v="TOP")
    slot(w_(bi, "ZeileBetrag"), h="RIGHT", v="TOP")
    for n in ("Minus", "Plus"):
        slot(w_(bi, n), pad=(6 if n == "Minus" else 3, 0, 0, 0), v="TOP")
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bi)), widget=ref(f"{bp_pfad(bi)}:WidgetTree.PostenUnter"), bIsVariable=True)
    b_i = unreal.load_asset(bi)
    BT.compile_blueprint(b_i, True)
    schreiben(graph_neu(b_i, "PostenAnzeigeK"), I_POSTEN6)
    meine.append(bi)
    kompilieren(bi)
    speichern()



# ===================== Inventar-Meldungen deutsch und kurz (Überwacher 08.11.: „−1 Wood“ statt „Removed 1x Wood from your Inventory“) =====================
# Nur die Text-Pins der Paket-Meldungen in BPC_PlayerInventoryComponent (Add Item, Remove Item, Add Or Drop Item); Spielnamen bleiben englisch.
MELDUNG_TEXTE = {"Item Removed": "Rucksack", "Item Obtained": "Rucksack", "Removed ": "−", "Added ": "+", "x ": " ", "x of ": " ",
                 " from your Inventory": "", " to your inventory": "", "Inventory Full (Items Partially Added)": "Rucksack voll, nur ein Teil aufgenommen",
                 "Inventory Full!": "Rucksack voll", "No items were added to your inventory": "Nichts aufgenommen",
                 "Crafting Failed": "Herstellen nicht möglich", "You need at least 1 free slot for your new crafted item": "Der Rucksack braucht einen freien Platz.",
                 "Purchase Failed": "Handel nicht möglich", "You need at least 1 free slot to purchase this item": "Der Rucksack braucht einen freien Platz.",
                 "You need at least 1 free slot to sell this item": "Der Rucksack braucht einen freien Platz.", "Cannot remove armor": "Ablegen nicht möglich",
                 "There are items in the armor slots or no space for removal,": "Im Rüstungsteil liegt noch etwas, oder der Rucksack ist voll."}

if ABSCHNITT == "meldungen":
    bp = "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent"
    b = unreal.load_asset(bp)
    n = 0
    for gn in ("Add Item", "Remove Item", "Add Or Drop Item", "Craft Item", "Purchase Item", "Sell Item", "EventGraph"):
        g = BT.get_graph(b, gn)
        for ni in BT.get_node_infos(BT.find_nodes(g, "")):
            t = str(ni.type_id)
            if not ("Append" in t or "AddNotification" in t):
                continue
            for p in ni.input_pins:
                if p.connected_pins:
                    continue
                v = BT.get_pin_value(p.pin_id)
                if v in MELDUNG_TEXTE:
                    BT.set_pin_value(p.pin_id, MELDUNG_TEXTE[v])
                    n += 1
    print(TAG, "Meldungstexte ersetzt", n)
    meine.append(bp)
    kompilieren(bp)
    speichern()



# ===================== Tastenhinweis „Back“ → „Zurück“ (Überwacher 08.11., Feuer-Fenster; Hinweise gelten für den ganzen Fenster-Ring) =====================
if ABSCHNITT == "hinweis_zurueck":
    bp = "/Game/Ash/UI/W_Inventory"
    unreal.load_asset(bp)
    w = w_(bp, "W_InputHelp_3")
    assert str(w.get_editor_property("Info")) in ("Back", "Zurück"), w.get_editor_property("Info")
    w.set_editor_property("Info", unreal.Text("Zurück"))
    meine.append(bp)
    kompilieren(bp)
    speichern()
    print(TAG, "Hinweis", w_(bp, "W_InputHelp_3").get_editor_property("Info"))



# ===================== Steinpilz vorläufig mit Hallimasch-Modell (Überwacher 08.11.: NaN-Grenze von SM_AshPilz_Porcini_v1 legt den Editor lahm) =====================
# Umkehrbar: Sicherung der Tabelle in Tools/ash_tables/backup, zurück mit PILZ_ALT. Der kaputte Pilz wird danach nirgends mehr geladen.
PILZ_ALT = "/Game/Ash/Items/Resources/SM_AshPilz_Porcini_v1.SM_AshPilz_Porcini_v1"
PILZ_NEU = "/Game/Ash/Items/Resources/SM_AshPilz_Honey_v1.SM_AshPilz_Honey_v1"

if ABSCHNITT == "pilz_ersatz":
    import csv, io, re, time
    LIB = unreal.DataTableFunctionLibrary
    dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
    alt = LIB.export_data_table_to_csv_string(dt)
    open(f"G:/Game/Tools/ash_tables/backup/DT_ItemData_vor_pilz_{time.strftime('%Y%m%d_%H%M%S')}.csv", "w", encoding="utf-8").write(alt)
    r = list(csv.reader(io.StringIO(alt)))
    n = 0
    for z in r[1:]:
        for i, c in enumerate(z):
            if PILZ_ALT in c:
                z[i] = c.replace(PILZ_ALT, PILZ_NEU)
                n += 1
    fix = lambda c: re.sub(r"Hide Mesh=\(([^)\"]+)\)", lambda m: "Hide Mesh=(" + ",".join(f'"{x.strip()}"' for x in m[1].split(",")) + ")", c)
    o = io.StringIO(); csv.writer(o, lineterminator="\n").writerows([[fix(c) for c in z] for z in r])
    ok = LIB.fill_data_table_from_csv_string(dt, o.getvalue())
    nach = {z[0]: z for z in csv.reader(io.StringIO(LIB.export_data_table_to_csv_string(dt)))}
    abw = [z[0] for z in r[1:] if nach.get(z[0]) != z]
    if ok and not abw and n:
        meine.append("/Game/Ash/Core/Data/Inventory/DT_ItemData")
        print(TAG, "Pilz ersetzt in", n, "Zellen")
    else:
        LIB.fill_data_table_from_csv_string(dt, alt)
        print(TAG, "Tabelle ZURÜCK", n, abw[:5])
    speichern()



# ===================== Feuer „Im Feuer“/„Fertig“: Bild aus der Gegenstandstabelle (Überwacher 08.11.: weißes Kästchen bei Cooked Meat) =====================
RB_CODE = """(fn AshBildK ()
  (bind (gueltig daten) (InventorySystem|GetItemDatafromID (Variables|Default|GetItemID)))
  (bind (dn dd dm dt ikon) (Utilities|Struct|BreakSInventoryItemData daten))
  (if gueltig
    (Appearance|SetBrushFromSoftTexture (Variables|W_Refinery_Item|GetItemIcon) ikon)))"""

if ABSCHNITT == "feuer_bild":
    bp = "/Game/Ash/UI/W_Refinery_Item"
    b = unreal.load_asset(bp)
    graph_neu(b, "AshBildK")
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "AshBildK"), RB_CODE)
    BT.compile_blueprint(b, True)
    ziel = lambda ni, q: (str(ni.type_id).endswith("SetBrushFromTexture")
                          and any(s is not None and str(s.type_id).endswith("GetItemIcon") for s in q.get("self", [])))
    print(TAG, "eingehängt", nach_knoten_einhaengen(BT.get_graph(b, "EventGraph"), ziel, "AshBildK"))
    meine.append(bp)
    kompilieren(bp)
    speichern()



# ===================== Sieben Menü-Klänge (S7even 08.11., Übergabe U4b-Rest Punkt 2; Assets /Game/Ash/Audio/UI, Klasse SC_Effects) =====================
# Klick/Überfahren: Klang im Button-Stil (Slate spielt ihn selbst) für alle Knöpfe unter /Game/Ash/UI; Menüeinträge und Einstellungszeilen
# beim Wechsel der Wahl; Öffnen/Schließen am Fenster-Ring (W_HUD ToggleInventoryHUD), an Pause-/Lobby-Unterfenstern und am Fensterkasten;
# Reiter bei Q/E und ReiterZeigen; Kauf/Fehler beim Handel abschließen; Fehler auch beim Bestätigen eines gedimmten Menüeintrags.
TON = {k: f"/Game/Ash/Audio/UI/SFX_AshUI_{k}.SFX_AshUI_{k}" for k in ("Open", "Close", "Click", "Hover", "Buy", "Error", "Tab")}


def SPIEL(k):
    return f'(Audio|PlaySound2D "{TON[k]}" 1.0 1.0)'


def ton_fn(b, name, code, params=()):
    g = graph_neu(b, name, params)
    BT.compile_blueprint(b, True)
    schreiben(g, code)


def ton_einhaengen(g, ist_ziel, fn, pins=()):
    """Wie nach_knoten_einhaengen für genau einen Zielknoten; verbindet zusätzlich Ausgänge des Ziels mit Eingängen von fn (pins)."""
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    for n in infos:   # falscher Aufruf aus einem früheren Lauf (Funktion eines anderen Bausteins) -> weg
        if str(n.type_id).startswith("Class|") and str(n.type_id).endswith("|" + fn):
            BT.delete_node(n.node)
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    if any(str(n.type_id).endswith("|" + fn) for n in infos):
        return "schon da"
    ziel = [n for n in infos if ist_ziel(n)]
    assert len(ziel) == 1, (fn, [str(n.type_id) for n in ziel])
    ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, fn)]
    ids = [i for i in ids if i.endswith("|" + fn) and not i.startswith("Class|")]   # eigene Funktion, nicht die gleichnamige eines anderen Bausteins
    assert len(ids) == 1, ids
    neu = BT.get_node_infos([BT.create_node(g, ids[0], unreal.IntPoint(0, -400))])[0]
    then = next(p for p in ziel[0].output_pins if str(p.name) == "then")
    alt = list(then.connected_pins)
    if alt:
        BT.break_pins(then.pin_id, alt[0])
    BT.connect_pins(then.pin_id, next(p for p in neu.input_pins if str(p.name) == "execute").pin_id)
    if alt:
        BT.connect_pins(next(p for p in neu.output_pins if str(p.name) == "then").pin_id, alt[0])
    for von, nach in pins:
        BT.connect_pins(next(p for p in ziel[0].output_pins if str(p.name) == von).pin_id,
                        next(p for p in neu.input_pins if str(p.name) == nach).pin_id)
    return "eingehängt"


def eintrag(gname):   # Funktionseintrag: Typ „|<Graph ohne Leerzeichen>“, kein execute-Eingang
    return lambda n: str(n.type_id) == "|" + gname and not any(str(p.name) == "execute" for p in n.input_pins)


def ereignis(endung):
    return lambda n: str(n.type_id).startswith("AddEvent") and str(n.type_id).endswith(endung)


def knopf_klang(st, druck="Click"):
    for feld, k in (("pressed_slate_sound", druck), ("hovered_slate_sound", "Hover")):
        s = unreal.SlateSound()
        s.set_editor_property("resource_object", unreal.load_asset(TON[k].split(".")[0]))
        st.set_editor_property(feld, s)
    return st


if ABSCHNITT == "klaenge":
    for k, p in TON.items():
        assert eal.does_asset_exist(p.split(".")[0]), p
    # 1) Knöpfe: Klick und Überfahren im Stil (Testfenster ausgenommen)
    nk = 0
    wbps = [str(a.package_name) for a in ar.get_assets_by_path("/Game/Ash/UI", recursive=True)
            if str(a.asset_class_path.asset_name) == "WidgetBlueprint" and str(a.asset_name) != "W_Testing_ItemInfo"]
    trees = {}
    for p in wbps:
        unreal.load_asset(p)
        wt = unreal.find_object(None, f"{bp_pfad(p)}:WidgetTree")
        if wt:
            trees[wt] = p
    for btn in unreal.ObjectIterator(unreal.Button):
        p = trees.get(btn.get_outer())
        if not p:
            continue
        btn.set_editor_property("widget_style", knopf_klang(btn.get_editor_property("widget_style")))
        meine.append(p)
        nk += 1
    print(TAG, "Knöpfe mit Klang", nk, "in", len(set(meine)), "Blueprints")
    # 2) Menüeinträge und Einstellungszeilen: Überfahren, wenn die Wahl neu kommt
    for bp in (P_ITEM, f"{MENUS}/WBP_AshSettingRow"):
        b = unreal.load_asset(bp)
        e = [n for n in BT.get_node_infos(BT.find_nodes(BT.get_graph(b, "Zustand"), "")) if eintrag("Zustand")(n)][0]
        wahl = [str(p.name) for p in e.output_pins if str(p.name) != "then"][0]
        mv = "AshTonWahl" + bp.rsplit("_", 1)[1]   # eigener Name je Baustein: Gewaehlt gibt es in mehreren, die DSL nimmt dann den falschen
        if mv not in BT.list_variables(b):
            variable(bp, mv, "bool")
        ton_fn(b, "AshTonWahlK", f"""(fn AshTonWahlK (Wahl)
  (if (and Wahl (not (Variables|Default|Get{mv})))
    {SPIEL("Hover")})
  (Variables|Default|Set{mv} Wahl))""", [("Wahl", "bool", True)])
        print(TAG, bp.rsplit("/", 1)[1], "Wahl", wahl, ton_einhaengen(BT.get_graph(b, "Zustand"), eintrag("Zustand"), "AshTonWahlK", [(wahl, "Wahl")]))
        meine.append(bp)
    b = unreal.load_asset(f"{MENUS}/WBP_AshSettingRow")
    ton_fn(b, "AshTonKlickK", f"(fn AshTonKlickK ()\n  {SPIEL('Click')})")
    print(TAG, "SettingRow Aendern", ton_einhaengen(BT.get_graph(b, "Aendern"), eintrag("Aendern"), "AshTonKlickK"))
    # 3) Bestätigen in den Menüs: Klick, bei gedimmtem Eintrag Fehler
    for bp in (P_MAIN, f"{MENUS}/WBP_AshPauseMenu", f"{MENUS}/WBP_AshLager"):
        b = unreal.load_asset(bp)
        n = bp.rsplit("/", 1)[1]
        if w_(bp, "Liste"):
            code = f"""(bind it (Utilities|Casting|CastToWBP_AshMenuItem :Object (Widget|Panel|GetChildAt (Variables|{n}|GetListe) (Variables|Default|GetAuswahl)))
    (:then
      (if (Class|WBPAshMenuItem|GetGedimmt :self it)
        {SPIEL("Error")}
        (else
          {SPIEL("Click")})))
    (:CastFailed
      {SPIEL("Click")}))"""
        else:
            code = SPIEL("Click")
        ton_fn(b, "AshTonBestK", f"(fn AshTonBestK ()\n  {code})")
        print(TAG, n, "Bestätigen", bool(w_(bp, "Liste")), ton_einhaengen(BT.get_graph(b, "Bestaetigen"), eintrag("Bestaetigen"), "AshTonBestK"))
        meine.append(bp)
    # 4) Reiter: Einstellungen und Koop (nur bei echtem Wechsel), Fenster-Ring Q/E (nur wenn geblättert wird)
    for bp in (f"{MENUS}/WBP_AshSettings", f"{MENUS}/WBP_AshCoop"):
        b = unreal.load_asset(bp)
        ton_fn(b, "AshTonReiterK", f"""(fn AshTonReiterK (Nr)
  (if (!= Nr (Variables|Default|GetTab))
    {SPIEL("Tab")}))""", [("Nr", "int", True)])
        print(TAG, bp.rsplit("/", 1)[1], "Reiter", ton_einhaengen(BT.get_graph(b, "ReiterZeigen"), eintrag("ReiterZeigen"), "AshTonReiterK", [("Nr", "Nr")]))
        meine.append(bp)
    bp = "/Game/Ash/UI/W_InventoryHUD"
    b = unreal.load_asset(bp)
    ton_fn(b, "AshTonReiterK", f"(fn AshTonReiterK ()\n  {SPIEL('Tab')})")
    print(TAG, "Fenster-Ring Q/E", ton_einhaengen(BT.get_graph(b, "AshTabStep"), lambda n: str(n.type_id).endswith("FlowControl|Branch"), "AshTonReiterK"))
    meine.append(bp)
    # 5) Öffnen/Schließen: Fenster-Ring, Pause- und Lobby-Unterfenster, Fensterkasten
    bp = "/Game/Ash/UI/W_HUD"
    b = unreal.load_asset(bp)
    ton_fn(b, "AshTonFensterK", f"""(fn AshTonFensterK (Offen)
  (if Offen
    {SPIEL("Open")}
    (else
      {SPIEL("Close")})))""", [("Offen", "bool", True)])
    print(TAG, "Fenster-Ring", ton_einhaengen(BT.get_graph(b, "EventGraph"), ereignis("|ToggleInventoryHUD"), "AshTonFensterK", [("Toggle", "Offen")]))
    meine.append(bp)
    for bp, gn, k in (("/Game/Ash/UI/Mission/W_PauseMenu", "Open Window", "Open"), ("/Game/Ash/UI/Mission/W_PauseMenu", "Close Window", "Close"),
                      ("/Game/Ash/UI/Lobby/W_LobbyMenu", "Open Window", "Open"), ("/Game/Ash/UI/Lobby/W_LobbyMenu", "Close Window", "Close"),
                      (f"{MENUS}/WBP_AshWindowFrame", "Oeffnen", "Open")):
        b = unreal.load_asset(bp)
        fn = f"AshTon{k}K"
        if fn not in [g.get_name() for g in BT.list_graphs(b)]:
            ton_fn(b, fn, f"(fn {fn} ()\n  {SPIEL(k)})")
        print(TAG, bp.rsplit("/", 1)[1], gn, ton_einhaengen(BT.get_graph(b, gn), eintrag(gn.replace(" ", "")), fn))
        meine.append(bp)
    # 6) Handel abschließen: Kauf nach dem Leeren des Korbs, Fehler bei zu wenig Münzen
    bp = "/Game/Ash/UI/W_Shop"
    b = unreal.load_asset(bp)
    ton_fn(b, "AshTonKaufK", f"(fn AshTonKaufK ()\n  {SPIEL('Buy')})")
    ton_fn(b, "AshTonFehlerK", f"(fn AshTonFehlerK ()\n  {SPIEL('Error')})")
    g = BT.get_graph(b, "AbschliessenK")
    print(TAG, "Kauf", ton_einhaengen(g, lambda n: str(n.type_id).endswith("ClearChildren"), "AshTonKaufK"))
    print(TAG, "Fehler", ton_einhaengen(g, lambda n: str(n.type_id).endswith("SetText(Text)"), "AshTonFehlerK"))
    meine.append(bp)
    for p in dict.fromkeys(meine):
        kompilieren(p)
    speichern()


# ===================== Editor-Hänger: Rucksack-Name nur einmal von Steam holen (Abbild 09.11. 08:11) =====================
# Der Haupt-Thread hing in steamclient64 (SleepConditionVariableSRW), gerufen aus AdvancedSteamSessions über EigenerNameK, das
# AshValues bei jeder Aktualisierung des offenen Rucksacks aufruft. Jetzt fragt EigenerNameK Steam einmal und merkt sich den Namen.
INV_NAME2 = """(fn EigenerNameK ()
  (if (== (Utilities|String|Len (Variables|Default|GetAshEigenerName)) 0)
    (bind id (Online|AdvancedFriends|SteamAPI|GetLocalSteamIDFromSteam))
    (if (Online|AdvancedSessions|PlayerInfo|PlayerID|IsValidUniqueNetID id)
      (Variables|Default|SetAshEigenerName (Online|AdvancedFriends|SteamAPI|GetSteamPersonaName id))
      (else
        (Variables|Default|SetAshEigenerName (Utilities|Platform|GetPlatformUserName)))))
  (bind e (Variables|Default|GetAshEigenerName))
  (return e))"""

if ABSCHNITT == "inv_name_einmal":
    bp = "/Game/Ash/UI/W_Inventory"
    variable(bp, "AshEigenerName", "string")
    b = unreal.load_asset(bp)
    BT.compile_blueprint(b, True)
    leeren(BT.get_graph(b, "EigenerNameK"))
    schreiben(BT.get_graph(b, "EigenerNameK"), INV_NAME2)
    print(TAG, "EigenerNameK", BT.read_graph_dsl(BT.get_graph(b, "EigenerNameK")))
    meine.append(bp)
    kompilieren(bp)
    speichern()


# ===================== Überfahren-Rand war dauerhaft an (Leitung 09.11.) =====================
# Ein Image mit DrawAs RoundedBox zeichnet seinen Outline-Rand in UE 5.8 auch bei RenderOpacity 0 (Probe im Play: Rand ausgeblendet
# -> grelle Ränder an Fächern und Knöpfen weg). Darum schaltet der Hover-Baustein den Rand zusätzlich über die Sichtbarkeit.
HOVER_EG2 = """(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (bind knopf (Widget|GetParent (Widget|GetParent self)))
  (bind ziel (select (or (Widget|IsHovered knopf) (Widget|HasKeyboardFocus knopf)) 1.0 0.0))
  (if (!= (Variables|Default|GetAlpha) ziel)
    (Variables|Default|SetAlpha (Math|Interpolation|FInterptoConstant (Variables|Default|GetAlpha) ziel InDeltaTime 6.666667))
    (Widget|SetRenderOpacity (Variables|WBP_AshButtonHover|GetSchein) (Variables|Default|GetAlpha))
    (Widget|SetRenderOpacity (Variables|WBP_AshButtonHover|GetRand) (Variables|Default|GetAlpha))
    (if (> (Variables|Default|GetAlpha) 0.5)
      (Widget|SetVisibility (Variables|WBP_AshButtonHover|GetRand) "HitTestInvisible")
      (else
        (Widget|SetVisibility (Variables|WBP_AshButtonHover|GetRand) "Collapsed")))))"""

if ABSCHNITT == "hover_sicht":
    b = unreal.load_asset(P_HOVER)
    vis(w_(P_HOVER, "Rand"), "COLLAPSED")
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, HOVER_EG2)
    meine.append(P_HOVER)
    kompilieren(P_HOVER)
    speichern()


# ===================== Sprache: Zeile „Sprache“ (English|Deutsch) wirkt sofort (Leitung 09.11., S7even: erst Englisch, Deutsch über die Einstellung) =====================
if ABSCHNITT == "sprache_zeile":
    bp = P_SROW
    b = unreal.load_asset(bp)
    for gn, code in (("SonderLesen", sonder_lesen()), ("SonderSchreiben", sonder_schreiben())):
        leeren(BT.get_graph(b, gn))
        schreiben(BT.get_graph(b, gn), code)
    meine.append(bp)
    kompilieren(bp)
    b = unreal.load_asset(P_SET)
    cdo = unreal.get_default_object(b.generated_class())
    for n, i in (("DTab", 0), ("DKey", 1), ("DLabel", 2), ("DWerte", 3), ("DStd", 4), ("DText", 5)):
        cdo.set_editor_property(n, [e[i] for e in EINST_N])
    meine.append(P_SET)
    kompilieren(P_SET)
    print(TAG, "Zeilen", len(cdo.get_editor_property("DKey")), "Sprache bei", list(cdo.get_editor_property("DKey")).index("s:sprache"))
    speichern()


# ===================== Sprache L2b: Einstellungszeilen englisch als Quelle, Anzeige über ST_AshUI (Leitung 09.11.) =====================
# Name, Werte und Erklärung kommen als Zeichenketten aus den Daten (DLabel/DWerte/DText). Sie werden englisch (Quelle); die Zeile zeigt sie
# über AshTxK: „src:<Englisch>“ in ST_AshUI, sonst den Text selbst (Zahlen, Auflösungen). „Default: {0}“ wird aus übersetzten Teilen gebaut.
ST_REF = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"
ASH_TXK = f"""(fn AshTxK (S)
  (bind k (Utilities|String|Append "src:" S))
  (if (Utilities|StringTable|IsStringTableEntryRegistered "{ST_REF}" k)
    (bind t (Utilities|Text|MakeTextfromStringTable(Advanced) "{ST_REF}" k))
    (return t)
    (else
      (bind t2 (Utilities|Text|ToText(String) S))
      (return t2))))"""
_SR = "Variables|WBP_AshSettingRow|Get"
_SS = "Variables|WBP_AshSettings|Get"


def _ersetze(code, alt, neu):
    assert code.count(alt) >= 1, alt[:80]
    return code.replace(alt, neu)


R_SETZEN_L = _ersetze(_ersetze(_ersetze(R_SETZEN_N,
    f"  (Widget|SetText(Text) ({_SR}Name) (Utilities|Text|ToText(String) NeuLabel))",
    f"  (bind tl (CallFunction|AshTxK :S NeuLabel))\n  (Widget|SetText(Text) ({_SR}Name) tl)"),
    f"    (Widget|SetText(Text) ({_SR}Kopf) (Utilities|Text|ToText(String) NeuLabel))",
    f"    (Widget|SetText(Text) ({_SR}Kopf) tl)"),
    f"        (Widget|SetText(Text) ({_SR}Info) (Utilities|Text|ToText(String) NeuText))",
    f"        (bind ti (CallFunction|AshTxK :S NeuText))\n        (Widget|SetText(Text) ({_SR}Info) ti)")
R_ANZEIGEN_L = _ersetze(R_ANZEIGEN,
    f"    (Widget|SetText(Text) ({_SR}WertText) (Utilities|Text|ToText(String) (Utilities|Array|Get(acopy) w (Variables|Default|GetIndex))))",
    f"    (bind tw (CallFunction|AshTxK :S (Utilities|Array|Get(acopy) w (Variables|Default|GetIndex))))\n    (Widget|SetText(Text) ({_SR}WertText) tw)")
E_ZEIGEN_L = _ersetze(_ersetze(_ersetze(E_ZEIGEN_N,
    f"      (Widget|SetText(Text) ({_SS}ETitel) (Utilities|Text|ToText(String) (Class|WBPAshSettingRow|GetLabel :self a)))",
    f"      (bind ta (Class|WBPAshSettingRow|AshTxK :self a :S (Class|WBPAshSettingRow|GetLabel :self a)))\n      (Widget|SetText(Text) ({_SS}ETitel) ta)"),
    f"      (Widget|SetText(Text) ({_SS}EText) (Utilities|Text|ToText(String) (Class|WBPAshSettingRow|GetErklaerung :self a)))",
    f"      (bind te (Class|WBPAshSettingRow|AshTxK :self a :S (Class|WBPAshSettingRow|GetErklaerung :self a)))\n      (Widget|SetText(Text) ({_SS}EText) te)"),
    f"""        (Widget|SetText(Text) ({_SS}EStd) (Utilities|Text|ToText(String) (Utilities|String|Append "Standard: " (Utilities|Array|Get(acopy) w (Class|WBPAshSettingRow|GetStd :self a)))))""",
    f"""        (bind tstd (Class|WBPAshSettingRow|AshTxK :self a :S "Default: {{0}}"))
        (bind twert (Class|WBPAshSettingRow|AshTxK :self a :S (Utilities|Array|Get(acopy) w (Class|WBPAshSettingRow|GetStd :self a))))
        (Widget|SetText(Text) ({_SS}EStd) (Utilities|Text|ToText(String) (Utilities|String|Replace (Utilities|String|ToString(Text) tstd) "{{0}}" (Utilities|String|ToString(Text) twert))))""")


def _en_texte():
    import csv as _c
    m = {}
    for z in _c.DictReader(open("G:/Game/Tools/ash_tables/ash_st_texte.csv", encoding="utf-8")):
        if z["de"].strip() and z["SourceString"].strip():
            m.setdefault(z["de"].strip(), z["SourceString"].strip())
    return m


def _nach_en(s, m):
    if "|" in s:
        return "|".join(_nach_en(x, m) for x in s.split("|"))
    return m.get(s.strip(), s)


if ABSCHNITT == "sprache_einstellungen":
    b = unreal.load_asset(P_SROW)
    g = graph_neu(b, "AshTxK", [("S", "string", True), ("T", "text", False)])
    BT.compile_blueprint(b, True)
    schreiben(g, ASH_TXK)
    BT.compile_blueprint(b, True)
    for gn, code in (("Setzen", R_SETZEN_L), ("Anzeigen", R_ANZEIGEN_L)):
        leeren(BT.get_graph(b, gn))
        schreiben(BT.get_graph(b, gn), code)
    meine.append(P_SROW)
    kompilieren(P_SROW)
    bs = unreal.load_asset(P_SET)
    leeren(BT.get_graph(bs, "Zeigen"))
    schreiben(BT.get_graph(bs, "Zeigen"), E_ZEIGEN_L)
    m = _en_texte()
    cdo = unreal.get_default_object(bs.generated_class())
    fehlt = set()
    for feld, i in (("DLabel", 2), ("DWerte", 3), ("DText", 5)):
        neu = [_nach_en(e[i], m) for e in EINST_N]
        fehlt |= {x for e, n in zip(EINST_N, neu) for x in [n] if n == e[i] and e[i] and any(ch in e[i] for ch in "äöüßÄÖÜ")}
        cdo.set_editor_property(feld, neu)
    meine.append(P_SET)
    kompilieren(P_SET)
    print(TAG, "Einstellungen englisch;", len(fehlt), "deutsche Texte ohne Englisch:", ascii(sorted(fehlt)[:20]))
    speichern()


# ===================== ed62 (14.11.): Knopf Apply in den Einstellungen, wirkungslose Zeilen anschließen =====================
# Plan docs/superpowers/plans/2026-11-14-einstellungen-uebernehmen.md. Änderung in der Zeile merkt sich nur (Settings.Offen), Apply schreibt über Row.Uebernehmen.
# Reihenfolge: ed62_vor (Knopf, Variablen, leere Funktionen) -> ed62_zeile (Row) -> ed62_fenster (Settings, Zeilenliste) -> ed62_start (Komponente am Controller)
ED62_ST = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"
ED62_VR = "Variables|WBP_AshSettingRow|Get"
ED62_VS = "Variables|WBP_AshSettings|Get"   # VS wird weiter oben im Skript später umbelegt (W_Shop)
ED62_ENTFALLEN = ("hud", "lebensanzeige", "schaden", "textgroesse", "untertitelgroesse", "hinweise", "autosave")   # kein Gegenstück im HUD / kein Leser: bis zum HUD-Umbau aus der Liste
if ABSCHNITT.startswith("ed62"):
    import bt_dsl   # liegt in Tools (ue_remote setzt den Pfad)
    bs_ = unreal.load_asset(P_SET)
    br_ = unreal.load_asset(P_SROW)

if ABSCHNITT == "ed62_vor":
    meine.extend([P_SET, P_SROW])
    kn = knopf(P_SET, "KnopfUebernehmen", "Knoepfe", "Apply", "", True)
    slot(kn, pad=(8, 0, 0, 0))
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(P_SET)), widget=ref(f"{bp_pfad(P_SET)}:WidgetTree.KnopfUebernehmen"), bIsVariable=True)
    kn.set_editor_property("is_enabled", False)
    kn.set_editor_property("render_opacity", 0.45)
    w_(P_SET, "KnopfUebernehmenText").set_editor_property("text", unreal.TextLibrary.text_from_string_table(ED62_ST.split(".")[0], "settings.apply"))
    bt_dsl.ensure_vars(bs_, [("Offen", "int", {"container": "MAP"})])
    bt_dsl.ensure_vars(br_, [("Owner", bs_.generated_class()), ("Geladen", "int")])
    bt_dsl.ensure_fn(bs_, "OffenEintragen", [("Key", "string"), ("Idx", "int"), ("Ist", "int")])
    bt_dsl.ensure_fn(bs_, "OffenIndex", [("Key", "string"), ("Idx", "int", "out")])
    bt_dsl.ensure_fn(bs_, "AllesUebernehmen", [])
    bt_dsl.ensure_fn(br_, "OwnerSetzen", [("O", bs_.generated_class())])
    bt_dsl.ensure_fn(br_, "Faerben", [])
    bt_dsl.ensure_fn(br_, "VermerkenZ", [])
    bt_dsl.ensure_fn(br_, "OffenLesen", [("Idx", "int", "out")])
    bt_dsl.ensure_fn(br_, "Anwenden", [("Idx", "int")])
    kompilieren(P_SROW)
    kompilieren(P_SET)
    speichern()

ED62_FAERBEN = f"""(fn Faerben ()
  (bind o (CallFunction|OffenLesen))
  (if (>= o 0)
    (Class|Text|SetColorandOpacity :self ({ED62_VR}WertText) :ColorAndOpacity "{sc('#F0CF7A')}")
    (else
      (Class|Text|SetColorandOpacity :self ({ED62_VR}WertText) :ColorAndOpacity "{sc('#ECE4D2')}"))))"""
ED62_OFFENLESEN = f"""(fn OffenLesen ()
  (bind o (Variables|Default|GetOwner))
  (Utilities|IsValid o
    (:"Is Valid"
      (bind r (Class|WBPAshSettings|OffenIndex :self o :Key (Variables|Default|GetKey)))
      (return r))
    (:"Is Not Valid"
      (return -1))))"""
ED62_VERMERKEN = """(fn VermerkenZ ()
  (bind o (Variables|Default|GetOwner))
  (Utilities|IsValid o
    (:"Is Valid"
      (Class|WBPAshSettings|OffenEintragen :self o :Key (Variables|Default|GetKey) :Idx (Variables|Default|GetIndex) :Ist (Variables|Default|GetGeladen))
      (CallFunction|Faerben))
    (:"Is Not Valid"
      (CallFunction|Uebernehmen))))"""
ED62_AENDERN = """(fn Aendern (Schritt)
  (bind n (Utilities|Array|Length (Variables|Default|GetWerte)))
  (CallFunction|AshTonKlickK)
  (if (and (> n 1) (not (Utilities|String|EqualExactly(String) (Variables|Default|GetKey) "#")))
    (bind roh (+ (Variables|Default|GetIndex) Schritt))
    (Variables|Default|SetIndex (select (< roh 0) (- n 1) (select (>= roh n) 0 roh)))
    (CallFunction|Anzeigen)
    (CallFunction|VermerkenZ)))"""
ED62_SETZEN = _ersetze(R_SETZEN_L, """(Variables|Default|SetIndex (select (>= sonder 0) sonder (select gef gespeichert NeuStd)))
          (CallFunction|Anzeigen)""", """(bind real (select (>= sonder 0) sonder (select gef gespeichert NeuStd)))
          (Variables|Default|SetGeladen real)
          (bind off (CallFunction|OffenLesen))
          (Variables|Default|SetIndex (select (>= off 0) off real))
          (CallFunction|Anzeigen)
          (CallFunction|Faerben)""")


def ed62_schreiben(bp, name, params, code, muss=()):
    """Funktion neu schreiben mit echten Fehlern (schreiben() wirft; bt_dsl.write_fn schluckt Schreibfehler still), Kompilierfehler zählen, Knoten prüfen."""
    g = bt_dsl.ensure_fn(bp, name, params)
    leeren(g)
    _, n0 = bt_dsl.compile_errors(bp.get_name())
    schreiben(g, code)
    BT.compile_blueprint(bp)
    fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
    n = len(BT.find_nodes(g, ""))
    print(TAG, "ed62", name, "Knoten", n, "Kompilierfehler", len(fehler))
    if fehler or n < max(2, code.count("(") // 6):
        raise RuntimeError(f"ed62 {name}: Knoten {n}, Fehler {fehler[:3]} - NICHT speichern")


if ABSCHNITT == "ed62_zeile":
    meine.append(P_SROW)
    ed62_schreiben(br_, "OwnerSetzen", [("O", bs_.generated_class())], "(fn OwnerSetzen (O)\n  (Variables|Default|SetOwner O))")
    ed62_schreiben(br_, "OffenLesen", [("Idx", "int", "out")], ED62_OFFENLESEN)
    ed62_schreiben(br_, "Faerben", [], ED62_FAERBEN)
    ed62_schreiben(br_, "VermerkenZ", [], ED62_VERMERKEN)
    ed62_schreiben(br_, "Anwenden", [("Idx", "int")], "(fn Anwenden (Idx)\n  (Variables|Default|SetIndex Idx)\n  (CallFunction|Uebernehmen))")
    ed62_schreiben(br_, "Aendern", [("Schritt", "int")], ED62_AENDERN)
    ed62_schreiben(br_, "Setzen", [("NeuKey", "string"), ("NeuLabel", "string"), ("NeuWerte", "string"), ("NeuStd", "int"), ("NeuText", "string")], ED62_SETZEN)
    ed62_schreiben(br_, "SonderLesen", [("Key", "string"), ("Index", "int", "out")], sonder_lesen())
    ed62_schreiben(br_, "SonderSchreiben", [("Key", "string"), ("i", "int"), ("Wert", "string")], sonder_schreiben())
    ed62_schreiben(br_, "TonAlle", [], R_TONALLE)
    kompilieren(P_SROW)
    speichern()

ED62_OFFENEINTRAGEN = f"""(fn OffenEintragen (Key Idx Ist)
  (if (== Idx Ist)
    (Utilities|Map|Remove (Variables|Default|GetOffen) Key)
    (else
      (Utilities|Map|Add (Variables|Default|GetOffen) Key Idx)))
  (bind an (> (Utilities|Array|Length (Utilities|Map|Keys (Variables|Default|GetOffen))) 0))
  (Widget|SetIsEnabled ({ED62_VS}KnopfUebernehmen) an)
  (Widget|SetRenderOpacity ({ED62_VS}KnopfUebernehmen) (select an 1.0 0.45)))"""
ED62_OFFENINDEX = """(fn OffenIndex (Key)
  (bind (v f) (Utilities|Map|Find (Variables|Default|GetOffen) Key))
  (return (select f v -1)))"""
ED62_ALLES = f"""(fn AllesUebernehmen ()
  (for k (Utilities|Map|Keys (Variables|Default|GetOffen))
    (bind (idx gef) (Utilities|Map|Find (Variables|Default|GetOffen) k))
    (for j (range (Utilities|Array|Length (Variables|Default|GetDKey)))
      (if (Utilities|String|EqualExactly(String) (Utilities|Array|Get(acopy) (Variables|Default|GetDKey) j) k)
        (bind row (UserInterface|CreateWidget {S_ROWC} (Widget|GetOwningPlayer)))
        (Class|WBPAshSettingRow|Setzen :self row :NeuKey k :NeuLabel (Utilities|Array|Get(acopy) (Variables|Default|GetDLabel) j) :NeuWerte (Utilities|Array|Get(acopy) (Variables|Default|GetDWerte) j) :NeuStd (Utilities|Array|Get(acopy) (Variables|Default|GetDStd) j) :NeuText (Utilities|Array|Get(acopy) (Variables|Default|GetDText) j))
        (Class|WBPAshSettingRow|Anwenden :self row :Idx idx))))
  (Utilities|Map|Clear (Variables|Default|GetOffen))
  (Widget|SetIsEnabled ({ED62_VS}KnopfUebernehmen) false)
  (Widget|SetRenderOpacity ({ED62_VS}KnopfUebernehmen) 0.45)
  (CallFunction|ReiterZeigen :Nr (Variables|Default|GetTab)))"""
ED62_STANDARD = f"""(fn Standard ()
  (for i (range (Widget|Panel|GetChildrenCount ({ED62_VS}Seite)))
    (bind r (CallFunction|ZeileAt :Nr i))
    (Utilities|IsValid r
      (:"Is Valid"
        (if (> (Utilities|Array|Length (Class|WBPAshSettingRow|GetWerte :self r)) 0)
          (Class|WBPAshSettingRow|SetIndex :self r :Index (Class|WBPAshSettingRow|GetStd :self r))
          (Class|WBPAshSettingRow|Anzeigen :self r)
          (Class|WBPAshSettingRow|VermerkenZ :self r)))
      (:"Is Not Valid")))
  (CallFunction|Zeigen))"""
ED62_ZEILEN = _ersetze(E_ZEILEN_N, "      (Class|WBPAshSettingRow|Setzen :self row :NeuKey",
                       "      (Class|WBPAshSettingRow|OwnerSetzen :self row :O self)\n      (Class|WBPAshSettingRow|Setzen :self row :NeuKey")
ED62_EG = _ersetze(_ersetze(E_EG_N,
    "(event Custom|KlickZurueck", "(event Custom|KlickUebernehmen\n  (CallFunction|AllesUebernehmen))\n\n(event Custom|KlickZurueck"),
    f"  (Button|Event|BindEventtoOnClicked :self ({ED62_VS}KnopfZurueck))\n", f"  (Button|Event|BindEventtoOnClicked :self ({ED62_VS}KnopfZurueck))\n  (Button|Event|BindEventtoOnClicked :self ({ED62_VS}KnopfUebernehmen))\n")

if ABSCHNITT == "ed62_fenster":
    meine.append(P_SET)
    ed62_schreiben(bs_, "OffenEintragen", [("Key", "string"), ("Idx", "int"), ("Ist", "int")], ED62_OFFENEINTRAGEN)
    ed62_schreiben(bs_, "OffenIndex", [("Key", "string"), ("Idx", "int", "out")], ED62_OFFENINDEX)
    ed62_schreiben(bs_, "AllesUebernehmen", [], ED62_ALLES)
    ed62_schreiben(bs_, "Standard", [], ED62_STANDARD)
    ed62_schreiben(bs_, "ZeilenBauen", [("Nr", "int")], ED62_ZEILEN)
    eg = BT.get_graph(bs_, "EventGraph")
    leeren(eg)
    try:
        schreiben(eg, ED62_EG)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"GetKnopfStandard": "KlickStandard", "GetKnopfZurueck": "KlickZurueck", "GetKnopfUebernehmen": "KlickUebernehmen"})
    kompilieren(P_SET)
    # Zeilenliste: Zeilen ohne Gegenstück entfernen, „Wirkt sofort“ -> „Wirkt nach Apply“ (Texte aus ST_AshUI über Tools/ed62_texte.py)
    cdo = unreal.get_default_object(bs_.generated_class())
    feld = ("DTab", "DKey", "DLabel", "DWerte", "DStd", "DText")
    daten = [list(cdo.get_editor_property(n)) for n in feld]
    zu = json.load(open("H:/ASH/Saved/qa/einstellungen/texte_map.json", encoding="utf-8"))
    behalten = [i for i, k in enumerate(daten[1]) if k not in ED62_ENTFALLEN]
    ok = []   # leere Gruppenköpfe (Kopf ohne folgende Zeile desselben Reiters) fallen mit weg
    for pos, i in enumerate(behalten):
        if daten[1][i] == "#":
            nxt = behalten[pos + 1] if pos + 1 < len(behalten) else None
            if nxt is None or daten[0][nxt] != daten[0][i] or daten[1][nxt] == "#":
                continue
        ok.append(i)
    print(TAG, "ed62 Zeilen vorher", len(daten[1]), "nachher", len(ok), "entfallen", [daten[1][i] for i in range(len(daten[1])) if i not in ok and daten[1][i] != "#"])
    for n, d in zip(feld, daten):
        neu = [d[i] for i in ok]
        if n == "DText":
            neu = [t.replace(" Saved; takes effect in game with the HUD rework.", "") for t in neu]   # Kompass, Zahlen: jetzt angeschlossen
            neu = [zu.get(t, t) for t in neu]
        cdo.set_editor_property(n, neu)
    kompilieren(P_SET)
    speichern()


ED62_HUDE = f"""(fn HudE ()
  (bind (kp kpf) (Utilities|Map|Find {ASHW} "kompass"))
  (bind (za zaf) (Utilities|Map|Find {ASHW} "zahlen"))
  (bind huds (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/W_HUD.W_HUD_C"))
  (if (> (Utilities|Array|Length huds) 0)
    (bind hud (Utilities|Array|Get(acopy) huds 0))
    (if (and kpf (== kp 1))
      (Widget|SetVisibility (Class|WHUD|GetCompassImage :self hud) "Collapsed")
      (else
        (Widget|SetVisibility (Class|WHUD|GetCompassImage :self hud) "Visible"))))
  (if (> (Utilities|Array|Length huds) 0)
    (bind hud2 (Utilities|Array|Get(acopy) huds 0))
    (bind ps (Class|WHUD|GetW_PlayerStats :self hud2))
    (if (and zaf (== za 1))
      (Widget|SetRenderOpacity (Class|WPlayerStats|GetAshLifeNum :self ps) 0.0)
      (else
        (Widget|SetRenderOpacity (Class|WPlayerStats|GetAshLifeNum :self ps) 1.0)))))"""

if ABSCHNITT == "ed62_start":   # Komponente am Controller: Kompass/Zahlen aus den Einstellungen (jede Sekunde, mit dem Takt von WackelnE), Lautstärke-Mix aktiv schalten
    bc_ = unreal.load_asset(P_EINSTK)
    meine.append(P_EINSTK)
    for gn in ("HudE",):
        bt_dsl.ensure_fn(bc_, gn, [])
    BT.compile_blueprint(bc_, False)
    unreal.load_asset("/Game/Ash/UI/W_HUD")
    unreal.load_asset("/Game/Ash/UI/W_PlayerStats")
    ed62_schreiben(bc_, "HudE", [], ED62_HUDE)
    ed62_schreiben(bc_, "TonAlleE", [], R_TONALLE.replace("(fn TonAlle ()", "(fn TonAlleE ()"))
    ed62_schreiben(bc_, "WackelnE", [], K_WACKELN.replace("(fn WackelnE ()\n", "(fn WackelnE ()\n  (CallFunction|HudE)\n"))
    kompilieren(P_EINSTK)
    speichern()


if ABSCHNITT == "ed62_knopf":   # Apply im Stil von „Standardwerte“ (Rand), nicht fokussierbar wie die anderen Knöpfe (sonst schluckt der Fokus-Wechsel in Tick den Klick); lesbar auch gesperrt
    meine.append(P_SET)
    kn = w_(P_SET, "KnopfUebernehmen")
    st = knopf_stil(False)
    st.set_editor_property("hovered", st.get_editor_property("normal"))
    st.set_editor_property("pressed", st.get_editor_property("normal"))
    kn.set_editor_property("widget_style", st)
    kn.set_editor_property("is_focusable", False)
    ref_t = w_(P_SET, "KnopfStandardText")
    t = w_(P_SET, "KnopfUebernehmenText")
    t.set_editor_property("font", ref_t.get_editor_property("font"))
    t.set_editor_property("color_and_opacity", ref_t.get_editor_property("color_and_opacity"))
    for e in baum(P_SET):
        if e[0] == "KnopfUebernehmenInhalt":
            slot(w_(P_SET, e[0]), pad=(11, 7, 11, 7), h="CENTER", v="CENTER")
    kompilieren(P_SET)
    speichern()
