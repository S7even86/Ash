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
    return st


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
    slot(ns, pad=(0, 17, 0, 0), h="FILL")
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
      (Variables|Default|SetGrund "{lc('#C9BFA9')}"))))"""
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
    (Class|WLobbyMenu|StartGame :self (Variables|Default|GetLobby) :Level lv)
    (Widget|RemovefromParent self)))"""
S_LOESCHEN = f"""(fn Loeschen ()
  (Widget|SetVisibility ({V}Rueckfrage) "Collapsed")
  (if (> (Utilities|Array|Length (Variables|Default|GetKeys)) 0)
    (Class|BPIGameInstance|BPIGameInstanceRemoveSavebyName(Message) (Game|GetGameInstance) (Utilities|Array|Get(acopy) (Variables|Default|GetKeys) (Variables|Default|GetAuswahl)))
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
  (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self (Variables|Default|GetLobby)) "Visible"))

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
