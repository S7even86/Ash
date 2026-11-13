# Interface Task 4 (Paket 13), Fenster Teil 1 – Inventar, Tagebuch, Karte, Herstellen: legt an, was Tools/add_windows.mjs füllt,
# und speichert die eigenen Assets.
#   /Game/Ash/UI/Windows/WBP_Ash*   neue Fenster-Widgets (Kinder von UserWidget): Rahmen mit Reitern, Knopf, Gruppenkopf, Werte,
#                                   Figur, Questliste/-zeile/-detail, Karte und Ort, Gegenstandswerte, Stationskasten
#                                   (Variablen und Funktions-Signaturen; Elemente und Körper: add_windows.mjs)
#   WBP_AshHUD                      Variablen und Funktionen der Fensterebene, Tastentabelle (Enter/R/F/C in Fenstern)
#   BFL_AshUI.StyleSlot             Platz-Tönung für Bauteile (Holz/Stein)
#   MI_AshMapParchment              Pergament-Karte (M_AshMapParchment, MapRT = ESRPG RT_Map)
#   T_AshUI_Silhouette              Figur im Inventar (Tools/render_ui_brushes.py -> J:/Lager/_Sicherung/AshLager_alt/UI/brushes)
#   ST_Ash_UI                       neue Texte aus Tools/ash_tables/ash_ui_strings.csv
# Ablauf (Editor offen, kein Play): dieses Skript -> MSYS_NO_PATHCONV=1 node Tools/add_windows.mjs (ruft am Ende dieses Skript
# erneut zum Speichern). Mehrfach ausführbar: vorhandene Assets, Variablen und Funktionen bleiben, es wird nur ergänzt.
# Aufruf: "<Engine-Python>" Tools/ue_remote.py G:/Game/Tools/setup_windows.py --project Ash --timeout 300
# Nacharbeit Inventar Fassung 2 (08.10.): Fenster-Ring (Rahmen-Seiten Fertigkeiten/Berufe/Zauberbuch), Filterzeile (WBP_AshInvFilter),
# Zerstören (AC_AshInventory an der Spielfigur, Server-Befehle über einen Platz-Zähler), Sortieren, neue Symbole + Silhouette-Umriss
# (Tools/render_ui_brushes.py --nacharbeit), Taste Entf; die Glieder Berufe/Zauberbuch von E_AshWindow legt add_windows.mjs enum an.
# Nacharbeit Herstellen Fassung 2 (08.10.): WBP_AshRecipePanel (Rezept rechts), Stationskasten mit Fach-Platz, Filterzeile auch über
# den Rezepten (WBP_AshInvFilter.SetCraftMode/MatchesCat), HUD-Variablen und -Funktionen dazu (Logik: add_windows.mjs craft2).
import csv
import io
import os
import unreal

TAG = "ASH-WINSETUP"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
CORE, UI, WIN, STYLE = "/Game/Ash/Core", "/Game/Ash/UI", "/Game/Ash/UI/Windows", "/Game/Ash/UI/Style"
CONTENT = "G:/Game/Ash/Content"
ESRPG_UI = "/Game/EasySurvivalRPG/Blueprints/UserInterface"
SAVE = []


def touched(path):
    if path not in SAVE:
        SAVE.append(path)


def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


def obj(cls):
    return f'(PinCategory="object",PinSubCategoryObject="{cls}")'


def struct(path):
    return f'(PinCategory="struct",PinSubCategoryObject="{path}")'


def array(t):
    return t[:-1] + ",ContainerType=Array)"


BOOL, INT, FLOAT = '(PinCategory="bool")', '(PinCategory="int")', '(PinCategory="real",PinSubCategory="double")'
NAME, TEXT, STRING = '(PinCategory="name")', '(PinCategory="text")', '(PinCategory="string")'
COLOR = struct("/Script/CoreUObject.LinearColor")
VEC2 = struct("/Script/CoreUObject.Vector2D")
TEX = obj("/Script/Engine.Texture2D")
MID = obj("/Script/Engine.MaterialInstanceDynamic")
W = lambda c: obj(f"/Script/UMG.{c}")
MINE = lambda n: obj(f"{WIN}/{n}.{n}_C")
ITEM_SLOT = obj(f"{ESRPG_UI}/Elements/UI_ItemSlot.UI_ItemSlot_C")
BLUEPRINT_W = obj(f"{ESRPG_UI}/Elements/UI_Blueprint.UI_Blueprint_C")
STR_BLUEPRINT = struct("/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_Blueprint.STR_Blueprint")
ITEM_MAP = '(PinCategory="name",ContainerType=Map,PinValueType=(TerminalCategory="int"))'
ITEM_DATA = struct("/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_ItemData.STR_ItemData")
WINDOW_E = f'(PinCategory="byte",PinSubCategoryObject="{CORE}/E_AshWindow.E_AshWindow")'
STR_NOTE = struct("/Game/EasySurvivalRPG/Blueprints/Structures/DialogueSystem/STR_JournalNote.STR_JournalNote")


def ensure_vars(bp, path, items):
    have = [str(n) for n in bel.list_member_variable_names(bp)]
    for name, t in items:
        if name not in have:
            if not bel.add_member_variable(bp, name, pin(t)):
                raise RuntimeError(f"{TAG}: Variable {bp.get_name()}.{name} nicht angelegt")
            print(f"{TAG} Variable {bp.get_name()}.{name}")
            touched(path)


def ensure_functions(bp, path, funcs):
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


def widget_bp(name):
    path = f"{WIN}/{name}"
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    fac = unreal.WidgetBlueprintFactory()
    fac.set_editor_property("parent_class", unreal.UserWidget.static_class())
    bp = tools.create_asset(name, WIN, unreal.WidgetBlueprint, fac)
    print(f"{TAG} angelegt {path}")
    touched(path)
    return bp


# ---------- 1) Texte ----------
ST_PATH = f"{CORE}/Localization/ST_Ash_UI"
ST_ID = f"{ST_PATH}.ST_Ash_UI"
rows = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_ui_strings.csv", encoding="utf-8")))
missing = [r["Key"] for r in rows if not r["de"].strip() or not r["en"].strip()]
if missing:
    raise RuntimeError(f"{TAG}: ash_ui_strings.csv ohne de/en: {missing}")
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

# ---------- 2) Pinsel Silhouette, Symbole der Nacharbeit und Pergament-Karte ----------
IMPORTS = [("J:/Lager/_Sicherung/AshLager_alt/UI/brushes", f"{STYLE}/Brushes", "T_AshUI_Silhouette")] + [
    ("J:/Lager/_Sicherung/AshLager_alt/UI/icons", "/Game/Ash/UI/Icons", f"T_AshIcon_UI_{n}") for n in ("Kat_Werkzeug", "Kat_Bauteile", "Suche", "Person", "Halskette", "Ring")]
for src_dir, folder, name in IMPORTS:
    src, dst = f"{src_dir}/{name}.png", f"{folder}/{name}"
    if not os.path.exists(src):
        raise RuntimeError(f"{TAG}: {src} fehlt – erst Tools/render_ui_brushes.py --nacharbeit")
    uasset = CONTENT + dst[len("/Game"):] + ".uasset"
    if not (eal.does_asset_exist(dst) and os.path.exists(uasset) and os.path.getmtime(src) <= os.path.getmtime(uasset)):
        task = unreal.AssetImportTask()
        for k, v in (("filename", src), ("destination_path", folder), ("destination_name", name),
                     ("automated", True), ("replace_existing", True), ("save", False)):
            task.set_editor_property(k, v)
        tools.import_asset_tasks([task])
        print(f"{TAG} importiert {dst}")
        touched(dst)
    tex = unreal.load_asset(dst)
    for prop, value in (("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI), ("srgb", True),
                        ("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS),
                        ("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)):
        if tex.get_editor_property(prop) != value:
            tex.set_editor_property(prop, value)
            touched(dst)

MI = f"{STYLE}/MI_AshMapParchment"
mel = unreal.MaterialEditingLibrary
if not eal.does_asset_exist(MI):
    tools.create_asset("MI_AshMapParchment", STYLE, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    print(f"{TAG} angelegt {MI}")
    touched(MI)
mi = unreal.load_asset(MI)
parent = unreal.load_asset(f"{STYLE}/M_AshMapParchment")
rt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/MapRenderSystem/RT_Map")
if mi.get_editor_property("parent") != parent:
    mel.set_material_instance_parent(mi, parent)
    touched(MI)
if mel.get_material_instance_texture_parameter_value(mi, "MapRT") != rt:
    mel.set_material_instance_texture_parameter_value(mi, "MapRT", rt)
    mel.update_material_instance(mi)
    touched(MI)

# ---------- 3) neue Fenster-Widgets ----------
WIDGETS = ["WBP_AshActionButton", "WBP_AshWindowFrame", "WBP_AshGroupHeader", "WBP_AshCharacterValues", "WBP_AshFigure",
           "WBP_AshQuestRow", "WBP_AshQuestList", "WBP_AshQuestDetail", "WBP_AshMapPlace", "WBP_AshMapView", "WBP_AshItemValues",
           "WBP_AshStationBox", "WBP_AshInvFilter", "WBP_AshConfirm", "WBP_AshRecipePanel"]
bps = {n: widget_bp(n) for n in WIDGETS}
SPEC = {   # [Variablen], [(Funktion, rein?, Eingänge, Ausgänge)]
    "WBP_AshActionButton": ([("Action", NAME), ("Flat", BOOL), ("Selected", BOOL)],
                            [("Setup", False, [("NewAction", NAME), ("Label", TEXT), ("NewFlat", BOOL)], []),
                             ("SetSelected", False, [("On", BOOL)], []), ("Clicked", False, [], [])]),
    "WBP_AshWindowFrame": ([("Tab", INT), ("TabPages", array(INT)), ("TabButtons", array(MINE("WBP_AshActionButton"))),
                            ("Shared", W("Widget")), ("XPMID", MID), ("RingButtons", array(MINE("WBP_AshActionButton")))],
                           [("Setup", False, [("Title", TEXT), ("Tabs", array(TEXT)), ("Pages", array(INT)), ("LeftW", FLOAT), ("RightW", FLOAT)], []),
                            ("SetFooter", False, [("Keys", array(TEXT)), ("Verbs", array(TEXT))], []),
                            ("SetTab", False, [("Index", INT)], []),
                            ("NextTab", False, [("Dir", INT)], [("Handled", BOOL)]),
                            ("SetHeader", False, [("Weight", TEXT), ("Coins", TEXT), ("ProfName", TEXT), ("Level", INT), ("Fraction", FLOAT), ("Extra", TEXT)], []),
                            ("CloseClicked", False, [], []),
                            ("SetRing", False, [("Active", INT)], [])]),
    "WBP_AshGroupHeader": ([("Group", INT)], [("Setup", False, [("Title", TEXT)], []), ("SetOpen", False, [("On", BOOL)], []),
                                               ("Clicked", False, [], [])]),
    "WBP_AshCharacterValues": ([("HealthMID", MID), ("StaminaMID", MID)], [("Refresh", False, [], []), ("RefreshArmor", False, [], []),
                                                                          ("RefreshProfession", False, [], [])]),
    "WBP_AshFigure": ([], []),
    # Filterzeile über dem Inventar-Raster (Nacharbeit 08.10.): 8 Symbol-Knöpfe + Suchfeld; Matches dunkelt nicht passende Fächer ab
    # Zerstören-Rückfrage (Fix-Runde 2): hält den Tastaturfokus, Leer bestätigt, Esc bricht ab, alles andere wird verbraucht
    "WBP_AshConfirm": ([], [("SetMessage", False, [("Message", TEXT)], []), ("Answer", False, [("Yes", BOOL)], []),
                            ("ForwardKey", False, [("Key", struct("/Script/InputCore.Key"))], [])]),
    "WBP_AshInvFilter": ([("Filter", INT)],
                         [("Pick", False, [("Index", INT)], []), ("Matches", False, [("Item", ITEM_DATA)], [("Ok", BOOL)]),
                          ("SetCraftMode", False, [], []), ("MatchesCat", False, [("Cat", INT), ("Name", STRING)], [("Ok", BOOL)])]
                         + [(f"Pick{i}", False, [], []) for i in range(8)]),
    "WBP_AshQuestRow": ([("NoteID", NAME)],
                        [("Setup", False, [("ID", NAME), ("Title", TEXT), ("Place", TEXT), ("Steps", INT), ("Done", INT), ("Finished", BOOL)], []),
                         ("SetSelected", False, [("On", BOOL)], []), ("Clicked", False, [], [])]),
    "WBP_AshQuestList": ([("Sig", STRING), ("Last", STRING), ("Selected", NAME), ("Rows", array(MINE("WBP_AshQuestRow"))),
                          ("TmpSteps", INT), ("TmpDone", INT), ("TmpCount", INT), ("TmpFlag", BOOL)],
                         [("Refresh", False, [], []), ("GroupOf", False, [("ID", NAME)], [("Group", TEXT)]),
                          ("AddHeader", False, [("Title", TEXT)], []), ("AddRow", False, [("Note", STR_NOTE)], []),
                          ("CountSteps", False, [("Progress", TEXT)], [("Steps", INT), ("Done", INT)])]),
    "WBP_AshQuestDetail": ([], [("SetQuest", False, [("Kind", TEXT), ("Reward", TEXT), ("Tracked", BOOL), ("Valid", BOOL)], [])]),
    "WBP_AshMapPlace": ([("Known", BOOL), ("PlaceID", NAME), ("Services", TEXT), ("Label", TEXT)],
                        [("Show", False, [("Brush", NAME), ("Icon", TEX), ("NewLabel", TEXT), ("Tint", COLOR), ("Dim", BOOL)], [])]),
    "WBP_AshMapView": ([("Places", array(MINE("WBP_AshMapPlace"))), ("Mates", array(MINE("WBP_AshMapPlace"))),
                        ("Graves", array(MINE("WBP_AshMapPlace"))), ("KnownPlaces", array(NAME)), ("Built", BOOL),
                        ("Center", struct("/Script/CoreUObject.Vector")), ("Extent", FLOAT), ("QuestRing", W("Image")),
                        ("MateCount", INT), ("GraveCount", INT)],
                       [("Build", False, [], []), ("Refresh", False, [], []), ("UpdateKnown", False, [], []),
                        ("Project", False, [("World", struct("/Script/CoreUObject.Vector"))], [("Pos", VEC2), ("Inside", BOOL)]),
                        ("PlaceMark", False, [("Mark", MINE("WBP_AshMapPlace")), ("World", struct("/Script/CoreUObject.Vector")), ("Show", BOOL)], [])]),
    "WBP_AshItemValues": ([("ProfMID", MID)], [("ShowRecipe", False, [("Recipe", STR_BLUEPRINT)], [])]),
    "WBP_AshStationBox": ([("FuelMID", MID), ("StationTitle", TEXT)],
                          [("Refresh", False, [], []), ("ShowWorker", False, [("Station", obj("/Script/Engine.Actor"))], []),
                           ("ShowFuel", False, [("Station", obj("/Script/Engine.Actor"))], []),
                           ("SetTitles", False, [("Title", TEXT), ("Right", TEXT)], []), ("SetFuelText", False, [("Label", TEXT)], [])]),
    # Herstellen Fassung 2: Rezept rechts (Bild, Name, Art · Qualität, Beschreibung, Zutaten-Zeilen, Menge/Dauer, Knöpfe, Warteschlange, Werte)
    "WBP_AshRecipePanel": ([], [("SetRow", False, [("Index", INT), ("Icon", TEX), ("Name", TEXT), ("Value", TEXT), ("Ok", BOOL), ("Show", BOOL)], [])]),
}
for n, (vars_, funcs) in SPEC.items():
    ensure_vars(bps[n], f"{WIN}/{n}", vars_)
    ensure_functions(bps[n], f"{WIN}/{n}", funcs)

# ---------- 4) WBP_AshHUD: Fensterebene ----------
HUD_WBP = f"{UI}/WBP_AshHUD"
hud = unreal.load_asset(HUD_WBP)
ensure_vars(hud, HUD_WBP, [
    ("Built", BOOL), ("CraftView", BOOL), ("ValuesHidden", BOOL), ("WindowSig", STRING),
    ("Stash", W("Overlay")), ("Blur", W("BackgroundBlur")), ("Dim", W("Image")),
    ("LeftCol", W("VerticalBox")), ("SpellText", W("TextBlock")), ("CraftHolder", W("CanvasPanel")), ("CraftMid", W("VerticalBox")),
    ("CraftSide", W("VerticalBox")), ("InBagText", W("TextBlock")), ("PinButton", MINE("WBP_AshActionButton")),
    ("TrackButton", MINE("WBP_AshActionButton")),
    ("Figure", MINE("WBP_AshFigure")), ("Values", MINE("WBP_AshCharacterValues")), ("QuestList", MINE("WBP_AshQuestList")),
    ("QuestDetail", MINE("WBP_AshQuestDetail")), ("MapView", MINE("WBP_AshMapView")), ("ItemValues", MINE("WBP_AshItemValues")),
    ("StationBox", MINE("WBP_AshStationBox")), ("Marked", ITEM_SLOT), ("RecipeCount", INT), ("Groups", array(TEXT)),
    ("Sorted", array(W("Widget"))), ("Keys", array(TEXT)), ("Verbs", array(TEXT)), ("TabTexts", array(TEXT)), ("Pages", array(INT)),
    ("InvHolder", W("SizeBox")), ("TmpFlag", BOOL), ("TmpFlag2", BOOL), ("TmpInt", INT), ("TmpCount", INT), ("TmpText", TEXT), ("TmpHeader", W("Widget")),
    ("InvItems", ITEM_MAP), ("StationItems", ITEM_MAP),
    ("NoFrame", MINE("WBP_AshWindowFrame")), ("NoWidget", W("Widget")),   # nie gesetzt: „kein Rahmen/Widget“ als Rückgabe
    ("FrameInv", MINE("WBP_AshWindowFrame")), ("FrameJournal", MINE("WBP_AshWindowFrame")), ("FrameMap", MINE("WBP_AshWindowFrame")),
    ("FrameCraft", MINE("WBP_AshWindowFrame")),
    ("InvLayout", struct("/Script/UMG.AnchorData")), ("InvZ", INT),   # ESRPG-Platz des Inventars (Fenster ohne Ash-Rahmen)
    # Nacharbeit Inventar Fassung 2 (08.10.): Ring-Seiten, Filter, Gewichtszeile, Zerstören-Rückfrage, Sortieren
    ("FrameSkills", MINE("WBP_AshWindowFrame")), ("FrameProf", MINE("WBP_AshWindowFrame")), ("FrameSpells", MINE("WBP_AshWindowFrame")),
    ("ProfWidget", W("UserWidget")), ("InvFilter", MINE("WBP_AshInvFilter")), ("WeightLine", W("TextBlock")), ("WeightMID", MID),
    ("CoinLine", W("TextBlock")), ("ConfirmBox", W("Widget")), ("ConfirmText", W("TextBlock")), ("ConfirmSlot", ITEM_SLOT),
    ("SortKeys", array(FLOAT)), ("SortAmounts", array(INT)), ("AshPage", WINDOW_E), ("RingTest", INT), ("TestSlot", INT), ("PickedSlot", ITEM_SLOT),
    # Herstellen Fassung 2 (08.10.)
    ("CraftFilter", MINE("WBP_AshInvFilter")), ("RecipePanel", MINE("WBP_AshRecipePanel")), ("BagBox", MINE("WBP_AshStationBox")),
    ("CraftInvHolder", W("SizeBox")), ("CraftCount", INT), ("LastRecipe", NAME), ("ReqIDs", array(NAME)), ("StationSlots", array(ITEM_SLOT)),
    ("RepairButton", MINE("WBP_AshActionButton")), ("AtBench", BOOL), ("CollapsedGroups", array(INT)),   # 09.10.: zugeklappte Rezeptgruppen
    ("LastStation", obj("/Script/Engine.Actor")), ("StationRing", BOOL), ("RingBack", BOOL),   # Fix-Runde 1: Rückweg Ring -> Herstellen an der Station
])
ensure_functions(hud, HUD_WBP, [
    ("EnsureFrames", False, [], []),
    ("MakeFrame", False, [("Window", f'(PinCategory="byte",PinSubCategoryObject="{CORE}/E_AshWindow.E_AshWindow")')], [("Frame", MINE("WBP_AshWindowFrame"))]),
    ("FrameOf", False, [("Window", f'(PinCategory="byte",PinSubCategoryObject="{CORE}/E_AshWindow.E_AshWindow")')], [("Frame", MINE("WBP_AshWindowFrame"))]),
    ("LayoutWindow", False, [("Window", f'(PinCategory="byte",PinSubCategoryObject="{CORE}/E_AshWindow.E_AshWindow")')], []),
    ("AddButton", False, [("Panel", W("PanelWidget")), ("Action", NAME), ("Label", TEXT)], [("Button", MINE("WBP_AshActionButton"))]),
    ("MakeText", False, [("Text", TEXT), ("SizePx", FLOAT)], [("Block", W("TextBlock"))]),
    ("Stashed", False, [("Widget", W("Widget"))], []),
    ("Fill", False, [("Holder", W("PanelWidget")), ("Content", W("Widget"))], []),
    ("WindowAction", False, [("Action", NAME)], []),
    ("WindowKey", False, [("Action", INT)], [("Handled", BOOL)]),
    ("SelectQuest", False, [("ID", NAME)], []),
    ("PinRecipe", False, [("Row", NAME)], []),
    ("SweepWindow", False, [], []),
    ("RefreshHeader", False, [], []),
    ("StyleInventorySlots", False, [], []),
    ("RegroupRecipes", False, [], []),
    ("ToggleGroup", False, [("Index", INT)], []),
    ("GroupOf", False, [("Recipe", STR_BLUEPRINT)], [("Group", INT)]),
    ("StyleRecipe", False, [("Entry", BLUEPRINT_W)], []),
    ("RecipeStatus", False, [("Recipe", STR_BLUEPRINT)], [("Status", TEXT), ("Ok", BOOL), ("Locked", BOOL)]),
    ("SelectedRecipe", False, [], [("Recipe", STR_BLUEPRINT), ("Valid", BOOL)]),
    ("StationContainer", False, [], [("Container", obj("/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent.BP_ContainerComponent_C"))]),
    ("InvAction", False, [("Drop", BOOL)], []),
    ("MarkedSlot", False, [], [("Slot", ITEM_SLOT)]),
    ("AshTestQuest", False, [], []),
    ("AshTestQuestNow", False, [], []),
    ("CraftAmount", False, [("Limit", INT)], []),
    ("ClockOf", True, [("Hours", FLOAT)], [("Clock", STRING)]),
    ("HeaderProfession", False, [("Frame", MINE("WBP_AshWindowFrame")), ("Extra", TEXT)], []),
    ("TintIcon", False, [("Tint", W("Widget")), ("Kind", INT)], []),
    ("ContainerTitle", False, [("Container", W("UserWidget"))], []),
    ("AshCheckRecipe", False, [("Entry", BLUEPRINT_W)], [("Ok", BOOL)]),
    ("InvHome", False, [], []),
    ("OpenRing", False, [("Index", INT)], []),
    ("AshPages", False, [("Window", WINDOW_E)], []),
    ("PrepSkills", False, [("Widget", W("UserWidget")), ("Prof", BOOL)], []),
    ("FilterSlots", False, [("On", BOOL)], []),
    ("SortKey", False, [("Slot", ITEM_SLOT)], [("Key", FLOAT)]),
    ("SortInventory", False, [], []),
    ("AskDestroy", False, [], []),
    ("ConfirmDestroy", False, [("Yes", BOOL)], []),
    ("AshTestRing", False, [("Index", INT)], []),
    ("AshTestRingNow", False, [], []),
    ("AshTestDestroy", False, [("Slot", INT)], []),
    ("ConfirmKey", False, [("Key", struct("/Script/InputCore.Key"))], []),
    ("AshTestDestroyNow", False, [], []),
    # Herstellen Fassung 2 (08.10.)
    ("PlaceWeight", False, [("Holder", W("VerticalBox"))], []),
    ("RefreshWeight", False, [], []),
    ("FitCraftInventory", False, [("Rows", INT)], []),
    ("FitStation", False, [("Container", W("UserWidget"))], []),
    ("HideFirstRow", False, [("Root", W("Widget"))], []),
    ("SizeRoot", False, [("Root", W("Widget")), ("Width", FLOAT)], []),
    ("StyleSlotList", False, [("Slots", array(ITEM_SLOT)), ("Green", BOOL)], []),
    ("CollectStationSlots", False, [], []),
    ("RepairInfo", False, [], [("Info", TEXT), ("Ok", BOOL)]),
    ("RepairPicked", False, [], []),
    ("StationFuel", False, [], [("Label", TEXT)]),
    ("RecipeCategory", False, [("Recipe", STR_BLUEPRINT)], [("Cat", INT)]),
    ("FuelCycle", False, [("ItemID", NAME)], [("Seconds", FLOAT)]),
])
# Tastentabelle: gleiche Liste wie Tools/setup_hud_shell.py KEY_ACTIONS (8 Enter, 9 R, 10 F, 12 Entf: Fenster-Tasten aus den Fußzeilen;
# 11 C „Werte“ entfällt seit der Inventar-Fassung 2)
KEY_ACTIONS = {"Escape": 0, "Tab": 0, "Q": 1, "E": 2, "I": 3, "K": 4, "J": 5, "M": 6, "Left": 7, "Right": 7, "Up": 7, "Down": 7,
               "Enter": 8, "R": 9, "F": 10, "Delete": 12, "SpaceBar": 13}
cdo = unreal.get_default_object(hud.generated_class())
keys = {str(k.get_editor_property("key_name")): int(v) for k, v in cdo.get_editor_property("KeyActions").items()}
if keys != KEY_ACTIONS:
    def key(name):
        k = unreal.Key()
        k.import_text(name)
        return k
    cdo.set_editor_property("KeyActions", {key(k): v for k, v in KEY_ACTIONS.items()})
    print(f"{TAG} WBP_AshHUD.KeyActions = {KEY_ACTIONS}")
    touched(HUD_WBP)

# Fix-Runde 2: Rückfrage-Widget fängt Tasten selbst (vor ESRPG und dem HUD)
confirm = unreal.load_asset(f"{WIN}/WBP_AshConfirm")
for ov in ("OnPreviewKeyDown", "OnKeyDown"):
    if not bel.find_graph(confirm, ov):
        if not bel.add_function_override(confirm, ov):
            raise RuntimeError(f"{TAG}: Override {ov} an WBP_AshConfirm nicht angelegt")
        print(f"{TAG} Override WBP_AshConfirm.{ov}")
        touched(f"{WIN}/WBP_AshConfirm")

# Fix-Runde 1 (08.10.): Klick auf ein Inventar-Fach wählt es (OnPreviewMouseButtonDown, vor ESRPG; Ziehen bleibt ESRPG)
if not bel.find_graph(hud, "OnPreviewMouseButtonDown"):
    if not bel.add_function_override(hud, "OnPreviewMouseButtonDown"):
        raise RuntimeError(f"{TAG}: Override OnPreviewMouseButtonDown nicht angelegt")
    print(f"{TAG} Override WBP_AshHUD.OnPreviewMouseButtonDown")
    touched(HUD_WBP)

# ---------- 5) BFL_AshUI.StyleSlot ----------
BFL = f"{CORE}/BFL_AshUI"
ensure_functions(unreal.load_asset(BFL), BFL, [("StyleSlot", False, [("Slot", ITEM_SLOT)], []),
                                               ("BuildTint", False, [("ItemRow", NAME)], [("Kind", INT)]),
                                               ("ItemCategory", True, [("Item", ITEM_DATA)], [("Category", INT)]),
                                               # Herstellen Fassung 2: SizeBox-Größe freigeben (Knoten in add_windows.mjs mit declaring_class)
                                               ("ClearWidth", False, [("Box", W("SizeBox"))], []),
                                               ("ClearHeight", False, [("Box", W("SizeBox"))], []),
                                               # Tooltip in Ash-Schrift statt SetToolTipText (Inhalt: add_windows.mjs tip)
                                               ("SetAshTip", False, [("Target", W("Widget")), ("Tip", TEXT)], [])])

# ---------- 5b) reine Funktionen (ohne Ablauf, in Ausdrücken aufrufbar) ----------
for path, fn in ((f"{WIN}/WBP_AshQuestList", "GroupOf"), (BFL, "BuildTint"), (HUD_WBP, "ClockOf"), (BFL, "ItemCategory")):
    g = bel.find_graph(unreal.load_asset(path), fn)
    if g:
        unreal.BlueprintGraphEditor.get_graph_editor(g).set_is_pure_function(True)
g = bel.find_graph(unreal.load_asset(HUD_WBP), "FrameOf")   # früher rein angelegt; mit Schalter und Rückgabe je Fall nicht rein
if g:
    unreal.BlueprintGraphEditor.get_graph_editor(g).set_is_pure_function(False)

# ---------- 5c) AC_AshInventory an der Spielfigur (Zerstören über den Server; Nacharbeit 08.10.) ----------
# Server-Befehle ohne Angaben (die DSL legt keine Ereignis-Parameter an): ServerPickReset/ServerPickInc zählen den Platz hoch,
# ServerDestroyPick entfernt den Stapel dieses Platzes aus dem Inventar. Logik: add_windows.mjs inventory, Kennzeichen „Run on
# Server“: node Tools/ash_rpc.mjs /Game/Ash/Items/AC_AshInventory <Ereignis> (Editor-Oberfläche).
INVC = "/Game/Ash/Items/AC_AshInventory"
if not eal.does_asset_exist(INVC):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.ActorComponent)
    tools.create_asset("AC_AshInventory", "/Game/Ash/Items", None, f)
    print(f"{TAG} angelegt {INVC}")
    touched(INVC)
invc = unreal.load_asset(INVC)
ensure_vars(invc, INVC, [("Pick", INT)])
ensure_functions(invc, INVC, [("RequestDestroy", False, [("Slot", INT)], []), ("PickReset", False, [], []), ("PickInc", False, [], []),
                              ("DestroyPicked", False, [], [])])
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
player = unreal.load_asset(PLAYER)
handles = sds.k2_gather_subobject_data_for_blueprint(player)
names = [sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h)).get_name().replace("_GEN_VARIABLE", "")
         for h in handles if sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))]
if "AshInventory" not in names:
    bel.compile_blueprint(invc)
    handle, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=invc.generated_class(), blueprint_context=player))
    if not sdl.is_handle_valid(handle):
        raise RuntimeError(f"{TAG}: AshInventory nicht an die Spielfigur gehängt: {fail}")
    sds.rename_subobject(handle, unreal.Text("AshInventory"))
    bel.compile_blueprint(player)
    print(f"{TAG} Bauteil AshInventory an BP_AshPlayerCharacter")
    touched(PLAYER)

# ---------- 6) Speichern (nur eigene, geänderte Assets; add_windows.mjs legt seine Liste in Ash/Saved/ash_windows_save.txt ab) ----------
extra = []
try:
    extra = [p.strip() for p in open("G:/Game/Ash/Saved/ash_windows_save.txt", encoding="utf-8").read().split(";") if p.strip()]
    os.remove("G:/Game/Ash/Saved/ash_windows_save.txt")
except FileNotFoundError:
    pass
for path in SAVE + [p for p in extra if p not in SAVE]:
    asset = unreal.load_asset(path)
    asset.modify()
    if not eal.save_loaded_asset(asset, only_if_is_dirty=False):
        raise RuntimeError(f"{TAG}: {path} nicht gespeichert")
print(f"{TAG} gespeichert: {', '.join(p.rsplit('/', 1)[1] for p in SAVE + extra) or 'nichts'}")
