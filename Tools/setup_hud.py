# Interface Task 3 (Paket 13), HUD „Hexer-Grundriss“: legt an, was Tools/add_hud.mjs füllt, und speichert die eigenen Assets.
#   /Game/Ash/UI/HUD/WBP_Ash*   neue HUD-Widgets (Kinder von UserWidget; WBP_AshWorldCharacterState = Kind von ESRPG
#                               UI_WorldCharacterState), Variablen und Funktions-Signaturen (Körper und Elemente: add_hud.mjs)
#   WBP_AshHUD                  Variablen der HUD-Teile, neue Funktionen, Overrides der UI_HUD-Funktionen AddStatusEffect,
#                               AddEventMessage, OnItemPicked, UpdateActiveQuests, UpdateSelectedItem, HotbarSlotSelected
#                               (add_function_override legt den Eltern-Aufruf an, add_hud.mjs hängt den eigenen Aufruf dahinter)
#   BP_AshSettingsSave.AshHudDensity (E_AshHudDensity, Standard Voll), BFL_AshSettings Get/Set/ApplyHudDensity,
#   BFL_AshUI GetCompassMarkers/GetKeyHints, AC_AshTemperature.GetWarmth01
#   BP_AshPlayerCharacter: Schnellleiste 10 Plätze (9 + Lichtplatz, Vorlage der geerbten HotbarContainer-Komponente)
#   BP_AshEnemy_Bandit_Base: StateWidget-Klasse = WBP_AshWorldCharacterState (Vorlage der geerbten Widget-Komponente)
#   Symbol T_AshIcon_UI_Fackel (Tools/render_ui_brushes.py -> J:/Lager/_Sicherung/AshLager_alt/UI/icons), neue Texte in ST_Ash_UI
#   (Tools/ash_tables/ash_ui_strings.csv), Eingabe-Actions Hotbar7/8/9 und AshLight für diese Editor-Sitzung (dauerhaft stehen sie
#   in Ash/Config/DefaultInput.ini, wirken dort aber erst nach einem Editor-Neustart)
# Ablauf (Editor offen, kein Play): dieses Skript -> MSYS_NO_PATHCONV=1 node Tools/add_hud.mjs (ruft am Ende dieses Skript erneut
# zum Speichern). Mehrfach ausführbar: vorhandene Assets, Variablen und Funktionen bleiben, es wird nur ergänzt.
# Aufruf: "<Engine-Python>" Tools/ue_remote.py G:/Game/Tools/setup_hud.py --project Ash --timeout 300
# Speichert nur eigene Assets (Liste SAVE unten) und nur, wenn sie geändert wurden.
import csv
import io
import os
import unreal

TAG = "ASH-HUDSETUP"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
CORE, UI, HUD = "/Game/Ash/Core", "/Game/Ash/UI", "/Game/Ash/UI/HUD"
ICONS = "/Game/Ash/UI/Icons"
CONTENT = "G:/Game/Ash/Content"
LAGER = "J:/Lager/_Sicherung/AshLager_alt"
ESRPG_UI = "/Game/EasySurvivalRPG/Blueprints/UserInterface"
STR = "/Game/EasySurvivalRPG/Blueprints/Structures"
SAVE = []          # geänderte eigene Assets (Pfade), werden am Ende gespeichert


def touched(path):
    if path not in SAVE:
        SAVE.append(path)


def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


def enum(path):
    return f'(PinCategory="byte",PinSubCategoryObject="{path}")'


def obj(cls):
    return f'(PinCategory="object",PinSubCategoryObject="{cls}")'


def struct(path):
    return f'(PinCategory="struct",PinSubCategoryObject="{path}")'


def array(t):
    return t[:-1] + ",ContainerType=Array)"


BOOL, INT, FLOAT = '(PinCategory="bool")', '(PinCategory="int")', '(PinCategory="real",PinSubCategory="double")'
NAME, TEXT, STRING = '(PinCategory="name")', '(PinCategory="text")', '(PinCategory="string")'
DENSITY = enum(f"{CORE}/E_AshHudDensity.E_AshHudDensity")
COLOR = struct("/Script/CoreUObject.LinearColor")
TEX = obj("/Script/Engine.Texture2D")
MID = obj("/Script/Engine.MaterialInstanceDynamic")
W = lambda c: obj(f"/Script/UMG.{c}")
MINE = lambda n: obj(f"{HUD}/{n}.{n}_C")
PLAYERSTATE, PC = obj("/Script/Engine.PlayerState"), obj("/Script/Engine.PlayerController")
ITEM = struct(f"{STR}/Items/STR_Item.STR_Item")
TRANSFER = struct(f"{STR}/Items/STR_ItemTransferData.STR_ItemTransferData")
MARKERS = array(struct(f"{CORE}/S_AshCompassMarker.S_AshCompassMarker"))
HOTBAR = obj(f"{ESRPG_UI}/HUD/UI_Hotbar.UI_Hotbar_C")


def ensure_vars(bp, path, items):
    have = [str(n) for n in bel.list_member_variable_names(bp)]
    for name, t in items:
        if name not in have:
            if not bel.add_member_variable(bp, name, pin(t)):
                raise RuntimeError(f"{TAG}: Variable {bp.get_name()}.{name} nicht angelegt")
            print(f"{TAG} Variable {bp.get_name()}.{name}")
            touched(path)


def ensure_functions(bp, path, funcs):
    """Funktionen mit Parametern anlegen, die fehlen (vorhandene Graphen bleiben, wie sie sind)."""
    for name, pure, ins, outs in funcs:
        if bel.find_graph(bp, name):
            continue
        ed = unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(bp, name))
        ed.set_is_pure_function(pure)
        for n, t in ins:
            ed.add_graph_input_parameter(n, pin(t))
        for n, t in outs:
            ed.add_graph_output_parameter(n, pin(t))
        print(f"{TAG} Funktion {bp.get_name()}.{name}", [n for n, _ in ins], "->", [n for n, _ in outs])
        touched(path)


def ensure_overrides(bp, path, names):
    for name in names:
        if not bel.find_graph(bp, name):
            if not bel.add_function_override(bp, name):
                raise RuntimeError(f"{TAG}: Override {name} an {bp.get_name()} nicht angelegt")
            print(f"{TAG} Override {bp.get_name()}.{name}")
            touched(path)


def widget_bp(name, parent_path):
    path = f"{HUD}/{name}"
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    fac = unreal.WidgetBlueprintFactory()
    parent = unreal.load_asset(parent_path).generated_class() if parent_path else unreal.UserWidget.static_class()
    fac.set_editor_property("parent_class", parent)
    bp = tools.create_asset(name, HUD, unreal.WidgetBlueprint, fac)
    print(f"{TAG} angelegt {path}")
    touched(path)
    return bp


def import_icon(name):
    """Symbol aus J:/Lager/_Sicherung/AshLager_alt/UI/icons importieren (wie setup_ui_style.py: UI-Gruppe, sRGB, keine Mipmaps), wenn neu oder neuer"""
    src, path = f"{LAGER}/UI/icons/{name}.png", f"{ICONS}/{name}"
    uasset = CONTENT + path[len("/Game"):] + ".uasset"
    if not os.path.exists(src):
        raise RuntimeError(f"{TAG}: {src} fehlt – erst Tools/render_ui_brushes.py")
    if not (eal.does_asset_exist(path) and os.path.exists(uasset) and os.path.getmtime(src) <= os.path.getmtime(uasset)):
        task = unreal.AssetImportTask()
        for k, v in (("filename", src), ("destination_path", ICONS), ("destination_name", name), ("automated", True),
                     ("replace_existing", True), ("save", False)):
            task.set_editor_property(k, v)
        tools.import_asset_tasks([task])
        print(f"{TAG} importiert {path}")
        touched(path)
    tex = unreal.load_asset(path)
    for prop, value in (("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI), ("srgb", True),
                        ("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS),
                        ("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)):
        if tex.get_editor_property(prop) != value:
            tex.set_editor_property(prop, value)
            touched(path)


# ---------- 1) Symbol Fackel (Lichtplatz der Schnellleiste) und Texte ----------
import_icon("T_AshIcon_UI_Fackel")
ST_PATH = f"{CORE}/Localization/ST_Ash_UI"
ST_ID = f"{ST_PATH}.ST_Ash_UI"
rows = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_ui_strings.csv", encoding="utf-8")))
have = {k: unreal.StringTableLibrary.get_table_entry_source_string(ST_ID, k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)}
if have != {r["Key"]: r["de"] for r in rows}:
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["Key", "SourceString"])
    for r in rows:
        w.writerow([r["Key"], r["de"]])
    unreal.load_asset(ST_PATH).modify()
    if not unreal.StringTableLibrary.import_table_from_csv_string(ST_ID, out.getvalue()):
        raise RuntimeError(f"{TAG}: String Table nicht eingelesen")
    print(f"{TAG} ST_Ash_UI: {len(rows)} Einträge")
    touched(ST_PATH)

# ---------- 2) neue Widgets ----------
WIDGETS = ["WBP_AshVitals", "WBP_AshStatusRing", "WBP_AshStatusRings", "WBP_AshPartyRow", "WBP_AshParty", "WBP_AshCompass",
           "WBP_AshPinnedRecipe", "WBP_AshHotbarLabels", "WBP_AshLogLine", "WBP_AshToolBox", "WBP_AshKeyHints", "WBP_AshReticle",
           "WBP_AshHint", "WBP_AshSleepHint", "WBP_AshManaFrame"]
bps = {n: widget_bp(n, None) for n in WIDGETS}
bps["WBP_AshWorldCharacterState"] = widget_bp("WBP_AshWorldCharacterState", f"{ESRPG_UI}/World/UI_WorldCharacterState")
# [Name, rein?, Eingänge, Ausgänge]
SPEC = {
    "WBP_AshVitals": ([("HealthMID", MID), ("StaminaMID", MID), ("AirMID", MID)], [("Refresh", False, [], [])]),
    "WBP_AshStatusRing": ([("MID", MID), ("Fill", FLOAT), ("Critical", BOOL), ("RefFill", FLOAT), ("ChangedAt", FLOAT)],
                          [("Setup", False, [("Color", COLOR), ("Icon", TEX)], []), ("SetValue", False, [("NewFill", FLOAT)], [])]),
    "WBP_AshStatusRings": ([("Slim", BOOL)], [("Refresh", False, [], []), ("ShowRing", False, [("Ring", MINE("WBP_AshStatusRing"))], [])]),
    "WBP_AshPartyRow": ([("MID", MID)], [("SetMate", False, [("Mate", PLAYERSTATE)], [])]),
    "WBP_AshParty": ([], [("Refresh", False, [], [])]),
    "WBP_AshCompass": ([("MarkerImages", array(W("Image"))), ("MarkerLabels", array(W("TextBlock"))), ("Yaw", FLOAT),
                        ("Tagged", array(obj("/Script/Engine.Actor"))), ("TaggedAt", FLOAT)],   # Actors mit Marker-Tag, alle 5 s neu
                       [("Refresh", False, [], []), ("PlaceMarker", False, [("Index", INT), ("Marker", struct(f"{CORE}/S_AshCompassMarker.S_AshCompassMarker"))], [])]),
    "WBP_AshPinnedRecipe": ([("PinnedRow", NAME)], [("Refresh", False, [], [])]),
    "WBP_AshHotbarLabels": ([("Numbers", array(W("TextBlock"))), ("Names", array(W("TextBlock"))), ("Signature", STRING), ("LightIcon", W("Image"))],
                            [("Refresh", False, [("Bar", HOTBAR)], []), ("Build", False, [], [])]),
    "WBP_AshLogLine": ([], [("Setup", False, [("Icon", TEX), ("Line", TEXT)], []), ("Expire", False, [], [])]),
    "WBP_AshToolBox": ([], [("SetItem", False, [("ItemTransfer", TRANSFER)], [])]),
    "WBP_AshKeyHints": ([("Last", STRING)], [("Refresh", False, [], [])]),
    "WBP_AshReticle": ([], []),
    "WBP_AshHint": ([], [("ShowFrom", False, [("Source", W("TextBlock"))], [])]),
    "WBP_AshSleepHint": ([], [("Refresh", False, [], [])]),
    "WBP_AshManaFrame": ([], [("Refresh", False, [], [])]),
    "WBP_AshWorldCharacterState": ([("Styled", BOOL), ("Named", BOOL), ("BarSize", struct("/Script/CoreUObject.Vector2D"))], [("AshStyle", False, [], []), ("AshName", False, [], [])]),
}
for n, (vars_, funcs) in SPEC.items():
    ensure_vars(bps[n], f"{HUD}/{n}", vars_)
    ensure_functions(bps[n], f"{HUD}/{n}", funcs)

# ---------- 3) WBP_AshHUD ----------
HUD_WBP = f"{UI}/WBP_AshHUD"
hud = unreal.load_asset(HUD_WBP)
ensure_vars(hud, HUD_WBP, [(n, MINE(n)) for n in ("WBP_AshVitals", "WBP_AshStatusRings", "WBP_AshParty", "WBP_AshCompass",
                                                    "WBP_AshPinnedRecipe", "WBP_AshHotbarLabels", "WBP_AshToolBox", "WBP_AshKeyHints",
                                                    "WBP_AshReticle", "WBP_AshHint", "WBP_AshSleepHint", "WBP_AshManaFrame")]
           + [("HudCanvas", W("CanvasPanel")), ("SleepFade", W("UserWidget")), ("PrevSlot", INT), ("AshHudOn", BOOL), ("Cinematic", BOOL),
              ("FadeOn", BOOL)])   # FadeOn: letzte Flanke der Schlafblende (SyncSleepFade)
ensure_functions(hud, HUD_WBP, [
    ("AshBuildHud", False, [], []),
    ("AshStyleParts", False, [], []),
    ("ArrangeHotbar", False, [], []),
    ("HudTick", False, [], []),
    ("CompassTick", False, [], []),
    ("SlowTick", False, [], []),
    ("AshHud", False, [("On", BOOL)], []),
    ("AddLogLine", False, [("Icon", TEX), ("Line", TEXT)], []),
    ("AshAfterStatusEffect", False, [], []),
    ("AshAfterEventMessage", False, [("Text", TEXT), ("TextColor", COLOR)], []),
    ("AshItemPicked", False, [("Item", ITEM)], []),
    ("AshAfterQuests", False, [], []),
    ("AshAfterSelectedItem", False, [("ItemTransfer", TRANSFER)], []),
    ("AshAfterHotbarSelected", False, [], []),
    ("SelectHotbar", False, [("Index", INT)], []),
    ("OnHotbar7", False, [], []),
    ("OnHotbar8", False, [], []),
    ("OnHotbar9", False, [], []),
    ("OnLight", False, [], []),
    ("SelectedSlot", True, [], [("Index", INT)]),
    # Prüf- und Konsolen-Einstiege (ke * …; Python kann keine UserDefinedEnum-Werte und keine BP-Strukturen übergeben)
    ("AshSetDensity", False, [("Index", INT)], []),
    ("AshPreviewDensity", False, [("Index", INT)], []),
    ("AshTestPickup", False, [("ID", NAME), ("Amount", INT)], []),
    ("AshTestXP", False, [], []),
    ("AshTestXPNow", False, [], []),
])
# Gegner-Leiste: ESRPG UpdateCharacterName (Eltern-Aufruf, dann Named = false -> nächster Tick setzt „Name · Stufe“)
ensure_overrides(bps["WBP_AshWorldCharacterState"], f"{HUD}/WBP_AshWorldCharacterState", ["UpdateCharacterName"])
ensure_overrides(hud, HUD_WBP, ["AddStatusEffect", "AddEventMessage", "OnItemPicked", "UpdateActiveQuests", "UpdateSelectedItem",
                                "HotbarSlotSelected"])

# ---------- 4) Einstellungen, Bibliotheken, Ash-Komponenten ----------
SETTINGS = f"{CORE}/BP_AshSettingsSave"
ensure_vars(unreal.load_asset(SETTINGS), SETTINGS, [("AshHudDensity", DENSITY)])
BFL_S = f"{CORE}/BFL_AshSettings"
ensure_functions(unreal.load_asset(BFL_S), BFL_S, [
    ("GetHudDensity", False, [], [("Density", DENSITY)]),
    ("SetHudDensity", False, [("Density", DENSITY)], []),
    ("ApplyHudDensity", False, [("Density", DENSITY)], []),
])
BFL_UI = f"{CORE}/BFL_AshUI"
ensure_functions(unreal.load_asset(BFL_UI), BFL_UI, [
    ("GetCompassMarkers", False, [("Player", PC)], [("Markers", MARKERS)]),
    ("GetKeyHints", False, [("Player", PC)], [("Keys", array(TEXT)), ("Verbs", array(TEXT))]),
    # Bild/Material-Helfer: die DSL-Knoten dafür sind mehrdeutig (Image/Border, MID/Parameter-Sammlung) – add_hud.mjs baut
    # diese vier Funktionen von Hand (create_node mit declaring_class)
    ("SetImageMaterial", False, [("Image", W("Image")), ("Material", obj("/Script/Engine.MaterialInterface"))], [("MID", MID)]),
    ("SetMaterialScalar", False, [("MID", MID), ("Param", NAME), ("Value", FLOAT)], []),
    ("SetMaterialColor", False, [("MID", MID), ("Param", NAME), ("Color", COLOR)], []),
    ("SetImageTexture", False, [("Image", W("Image")), ("Texture", TEX)], []),
    # Bildschirm-Rechteck eines Widgets (Prüfung check_hud.py; FGeometry ist aus Python nicht lesbar)
    ("ScreenRect", False, [("Widget", W("Widget"))], [("Pos", struct("/Script/CoreUObject.Vector2D")), ("Size", struct("/Script/CoreUObject.Vector2D"))]),
])
TEMP = "/Game/Ash/Systems/Survival/AC_AshTemperature"
ensure_functions(unreal.load_asset(TEMP), TEMP, [("GetWarmth01", True, [], [("Warmth", FLOAT)])])

# ---------- 5) Komponenten-Vorlagen der Ash-Figuren (geerbte Komponenten: Vorlage des Kindes, nie die des Elternteils) ----------
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
L = unreal.SubobjectDataBlueprintFunctionLibrary


def child_template(bp_path, comp_name):
    bp = unreal.load_asset(bp_path)
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = L.get_data(h)
        o = L.get_object_for_blueprint(d, bp)
        if o is not None and o.get_name().startswith(comp_name):
            if o.get_outer() != bp.generated_class():
                raise RuntimeError(f"{TAG}: Vorlage {o.get_path_name()} gehört nicht {bp.get_name()} – nichts geändert")
            return o
    raise RuntimeError(f"{TAG}: {comp_name} an {bp_path} nicht gefunden")


PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
hotbar = child_template(PLAYER, "HotbarContainer")
if hotbar.get_editor_property("Slots") != 10:       # 9 Plätze (Tasten 1–9) + Lichtplatz (Taste F), S7even 07.10.
    hotbar.modify()
    hotbar.set_editor_property("Slots", 10)
    print(f"{TAG} BP_AshPlayerCharacter.HotbarContainer.Slots = 10")
    touched(PLAYER)
BANDIT = "/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base"
state = child_template(BANDIT, "StateWidget")
want = bps["WBP_AshWorldCharacterState"].generated_class()
if state.get_editor_property("widget_class") != want:
    state.modify()
    state.set_editor_property("widget_class", want)
    print(f"{TAG} BP_AshEnemy_Bandit_Base.StateWidget = WBP_AshWorldCharacterState")
    touched(BANDIT)

# ---------- 6) Eingabe-Actions für diese Editor-Sitzung (dauerhaft: Ash/Config/DefaultInput.ini) ----------
inp = unreal.InputSettings.get_input_settings()
known = {str(n) for n in inp.get_action_names()}
for action, key_name in (("Hotbar7", "Seven"), ("Hotbar8", "Eight"), ("Hotbar9", "Nine"), ("AshLight", "F")):
    if action not in known:
        k = unreal.Key()
        k.import_text(key_name)
        m = unreal.InputActionKeyMapping()
        m.set_editor_property("action_name", action)
        m.set_editor_property("key", k)
        inp.add_action_mapping(m, True)
        print(f"{TAG} Action {action} = {key_name} (nur diese Sitzung)")

# ---------- 7) Speichern (nur eigene, geänderte Assets; add_hud.mjs legt seine Liste in Ash/Saved/ash_hud_save.txt ab) ----------
extra = []
try:
    extra = [p.strip() for p in open("G:/Game/Ash/Saved/ash_hud_save.txt", encoding="utf-8").read().split(";") if p.strip()]
    os.remove("G:/Game/Ash/Saved/ash_hud_save.txt")
except FileNotFoundError:
    pass
for path in SAVE + [p for p in extra if p not in SAVE]:
    asset = unreal.load_asset(path)
    asset.modify()
    if not eal.save_loaded_asset(asset, only_if_is_dirty=False):
        raise RuntimeError(f"{TAG}: {path} nicht gespeichert")
print(f"{TAG} gespeichert: {', '.join(p.rsplit('/', 1)[1] for p in SAVE + extra) or 'nichts'}")
