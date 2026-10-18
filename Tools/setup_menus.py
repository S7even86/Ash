# Interface Task 6 (Paket 13), Menüs: legt an, was Tools/add_menus.mjs füllt, setzt Klassen-Standardwerte und speichert die eigenen
# Assets. Mehrfach ausführbar (vorhandene Assets, Variablen und Funktionen bleiben, es wird nur ergänzt).
#   /Game/Ash/UI/Menus/WBP_Ash*        Menü-Widgets (WBP_AshMainMenu = Kind UI_MainMenu, WBP_AshPauseMenu = Kind UI_PauseMenu,
#                                      WBP_AshLoadingScreen = Kind UI_LoadingScreen, Rest eigene UserWidgets; Weg A, Entscheidung 0008)
#   /Game/Ash/Core/BP_AshGameInstance  Kind BP_GameInstance (Ladebildschirm, Verbindungsfehler, Welt-Werte); Standardwerte
#                                      MainMenuLevel = L_AshMainMenu, PlayerCharacterClasses = [Mann, Frau] am KIND (ESRPG-Asset bleibt)
#   /Game/Ash/Core/BP_AshGameMode_MainMenu, BP_AshHUD_MainMenu   Kinder der ESRPG-Hauptmenü-Klassen
#   /Game/Ash/Characters/Player/BP_AshPlayerCharacter_F          Kind BP_AshPlayerCharacter (MH_Ash_F ist noch nicht zusammengesetzt:
#                                                                gleiches Mesh, Kachel „Frau“ mit Hinweis „Figur folgt“)
#   /Game/Ash/World/Maps/L_AshMainMenu  Kopie von Demo_Menu (Kameras und Vorschau-Platz der Figurwahl), GameMode = BP_AshGameMode_MainMenu
#   BP_AshHUD.PauseMenuWidgetClass = WBP_AshPauseMenu (nur Klassenwert), BP_AshSettingsSave-Felder, BFL_AshSettings-Signaturen,
#   BP_AshGameState (SliceFeedbackUrl, SliceEndStart), Texte ST_Ash_UI (Tools/ash_tables/ash_ui_strings.csv, nur angehängt),
#   Ash/Config/DefaultEngine.ini (GameInstanceClass, GameDefaultMap; wirkt nach dem nächsten Editor-Start).
# Aufruf: "<Engine-Python>" Tools/ue_remote.py G:/Game/Tools/setup_menus.py --project Ash --timeout 300
import csv
import io
import os
import unreal

TAG = "ASH-MENUSETUP"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
LOCK = "G:/Game/Ash/Saved/ash_pie.lock"   # Play-Schloss eines anderen Tasks (parallel-regeln.md): dann keine setup-Läufe
if os.path.isfile(LOCK) and __import__("time").time() - os.path.getmtime(LOCK) < 900 and not open(LOCK).read().startswith("ASH-MENUS"):
    raise RuntimeError(f"{TAG}: Play-Schloss belegt ({open(LOCK).read().strip()}) – später noch einmal")
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
CORE, MENUS = "/Game/Ash/Core", "/Game/Ash/UI/Menus"
E_UI = "/Game/EasySurvivalRPG/Blueprints/UserInterface"
E_GAME = "/Game/EasySurvivalRPG/Blueprints/Game"
SAVE = []


def touched(path):
    if path not in SAVE:
        SAVE.append(path)


def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


obj = lambda cls: f'(PinCategory="object",PinSubCategoryObject="{cls}")'
array = lambda t: t[:-1] + ",ContainerType=Array)"
BOOL, INT, FLOAT = '(PinCategory="bool")', '(PinCategory="int")', '(PinCategory="real",PinSubCategory="double")'
NAME, TEXT, STRING = '(PinCategory="name")', '(PinCategory="text")', '(PinCategory="string")'
UW = obj("/Script/UMG.UserWidget")
MINE = lambda n: obj(f"{MENUS}/{n}.{n}_C")


def blueprint(path, parent_path, widget=False):
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    folder, name = path.rsplit("/", 1)
    parent = unreal.load_asset(parent_path).generated_class() if parent_path else unreal.UserWidget.static_class()
    fac = unreal.WidgetBlueprintFactory() if widget else unreal.BlueprintFactory()
    fac.set_editor_property("parent_class", parent)
    bp = tools.create_asset(name, folder, unreal.WidgetBlueprint if widget else unreal.Blueprint, fac)
    print(f"{TAG} angelegt {path}")
    touched(path)
    return bp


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
        print(f"{TAG} Funktion {bp.get_name()}.{name}")
        touched(path)


def ensure_overrides(bp, path, names):
    for name in names:
        if not bel.find_graph(bp, name):
            if not bel.add_function_override(bp, name):
                raise RuntimeError(f"{TAG}: Override {name} an {bp.get_name()} nicht angelegt")
            print(f"{TAG} Override {bp.get_name()}.{name}")
            touched(path)


def cdo_set(path, values):
    """Klassen-Standardwerte setzen; nur bei Änderung speichern (BP_AshHUD gehört Task 5 – nicht unnötig mitspeichern)"""
    cdo = unreal.get_default_object(unreal.load_asset(path).generated_class())
    for k, v in values.items():
        if str(cdo.get_editor_property(k)) != str(v):
            cdo.set_editor_property(k, v)
            touched(path)


# ---------- 1) Assets ----------
W = {n: f"{MENUS}/{n}" for n in ["WBP_AshMenuItem", "WBP_AshMenuBand", "WBP_AshCharacterPick", "WBP_AshSessions", "WBP_AshHostWorld",
                                  "WBP_AshSettings", "WBP_AshSettingRow", "WBP_AshSliceEnd"]}
for n, p in W.items():
    blueprint(p, None, widget=True)
MAIN = blueprint(f"{MENUS}/WBP_AshMainMenu", f"{E_UI}/Menus/UI_MainMenu", widget=True)
PAUSE = blueprint(f"{MENUS}/WBP_AshPauseMenu", f"{E_UI}/Menus/UI_PauseMenu", widget=True)
LOAD = blueprint(f"{MENUS}/WBP_AshLoadingScreen", f"{E_UI}/HUD/UI_LoadingScreen", widget=True)
GI = blueprint(f"{CORE}/BP_AshGameInstance", f"{E_GAME}/GameInstance/BP_GameInstance")
GM = blueprint(f"{CORE}/BP_AshGameMode_MainMenu", f"{E_GAME}/GameModes/BP_GameMode_MainMenu")
HUDM = blueprint(f"{CORE}/BP_AshHUD_MainMenu", f"{E_GAME}/HUDs/BP_HUD_MainMenu")
FEM = blueprint("/Game/Ash/Characters/Player/BP_AshPlayerCharacter_F", "/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
for bp in [MAIN, PAUSE, LOAD, GI, GM, HUDM, FEM]:
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)

L = lambda n: unreal.load_asset(W[n])
# ---------- 2) Variablen und Signaturen (Körper: add_menus.mjs) ----------
ensure_vars(L("WBP_AshMenuItem"), W["WBP_AshMenuItem"], [("Id", NAME), ("Band", MINE("WBP_AshMenuBand")), ("Dim", BOOL)])
ensure_functions(L("WBP_AshMenuItem"), W["WBP_AshMenuItem"], [
    ("Setup", False, [("NewId", NAME), ("Label", TEXT), ("Sub", TEXT), ("NewBand", MINE("WBP_AshMenuBand")), ("NewDim", BOOL)], []),
    ("SetHot", False, [("On", BOOL)], []), ("Clicked", False, [], []), ("Hover", False, [], []), ("Unhover", False, [], [])])
ensure_vars(L("WBP_AshMenuBand"), W["WBP_AshMenuBand"], [("Menu", UW), ("T", FLOAT), ("Hot", INT)])
ensure_functions(L("WBP_AshMenuBand"), W["WBP_AshMenuBand"], [
    ("Setup", False, [("NewMenu", UW), ("Pause", BOOL)], []),
    ("AddItem", False, [("NewId", NAME), ("Label", TEXT), ("Sub", TEXT), ("NewDim", BOOL)], [("Item", MINE("WBP_AshMenuItem"))]),
    ("AddGap", False, [], []), ("Chosen", False, [("ItemId", NAME)], []), ("Drift", False, [], []),
    ("SetGroup", False, [("Rows", array(TEXT)), ("Title", TEXT)], []),
    ("Nav", False, [("Dir", INT)], []), ("ChooseHot", False, [], [])])
# Fix-Runde 1: Tasten (↑↓ Enter/E Esc, in den Einstellungen Esc/F/Q/E) über OnKeyDown der beiden Menüs
ensure_overrides(MAIN, f"{MENUS}/WBP_AshMainMenu", ["OnKeyDown"])
ensure_overrides(PAUSE, f"{MENUS}/WBP_AshPauseMenu", ["OnKeyDown"])
ensure_vars(MAIN, MAIN.get_path_name().split(".")[0], [("Band", MINE("WBP_AshMenuBand")), ("Pick", MINE("WBP_AshCharacterPick")),
                                                       ("Coop", MINE("WBP_AshSessions")), ("SettingsWin", MINE("WBP_AshSettings"))])
ensure_functions(MAIN, f"{MENUS}/WBP_AshMainMenu", [
    ("MenuChosen", False, [("ItemId", NAME)], []), ("AshWatch", False, [], []), ("AshQuit", False, [], []),
    ("ShowError", False, [("Msg", TEXT)], []), ("ShowSub", False, [("Sub", UW)], []), ("CloseSub", False, [], []),
    ("PickClass", False, [("Index", INT)], []), ("StartGame", False, [], []), ("HostWorld", False, [], [])])
ensure_vars(L("WBP_AshCharacterPick"), W["WBP_AshCharacterPick"], [("Menu", MINE("WBP_AshMainMenu")), ("Sel", INT), ("Host", BOOL)])
ensure_functions(L("WBP_AshCharacterPick"), W["WBP_AshCharacterPick"], [
    ("Setup", False, [("NewMenu", MINE("WBP_AshMainMenu")), ("NewHost", BOOL)], []), ("Choose", False, [("Index", INT)], []),
    ("ClickM", False, [], []), ("ClickF", False, [], []), ("ClickBack", False, [], []), ("ClickGo", False, [], [])])
ensure_vars(PAUSE, f"{MENUS}/WBP_AshPauseMenu", [("Band", MINE("WBP_AshMenuBand")), ("SettingsWin", MINE("WBP_AshSettings"))])
ensure_functions(PAUSE, f"{MENUS}/WBP_AshPauseMenu", [
    ("MenuChosen", False, [("ItemId", NAME)], []), ("AshQuitGame", False, [], []), ("AshToMainMenu", False, [], []),
    ("RefreshGroup", False, [], []), ("Ask", False, [("Msg", TEXT), ("Event", NAME)], [])])
ensure_vars(L("WBP_AshSessions"), W["WBP_AshSessions"], [("Menu", MINE("WBP_AshMainMenu"))])
ensure_functions(L("WBP_AshSessions"), W["WBP_AshSessions"], [
    ("Setup", False, [("NewMenu", MINE("WBP_AshMainMenu"))], []), ("ClickBack", False, [], []), ("ClickHost", False, [], [])])
ensure_vars(L("WBP_AshHostWorld"), W["WBP_AshHostWorld"], [("Menu", MINE("WBP_AshMainMenu")), ("Players", INT), ("DayLen", INT),
                                                           ("Weather", INT), ("Storm", BOOL)])
ensure_functions(L("WBP_AshHostWorld"), W["WBP_AshHostWorld"], [
    ("Setup", False, [("NewMenu", MINE("WBP_AshMainMenu"))], []), ("Refresh", False, [], []), ("ClickBack", False, [], []),
    ("ClickStart", False, [], []), ("ClickPlayers", False, [], []), ("ClickDay", False, [], []), ("ClickWeather", False, [], []),
    ("ClickStorm", False, [], [])])
ensure_vars(L("WBP_AshSettings"), W["WBP_AshSettings"], [("Rows", array(MINE("WBP_AshSettingRow"))), ("Page", INT)])
ensure_functions(L("WBP_AshSettings"), W["WBP_AshSettings"], [
    ("Build", False, [], []), ("ShowHelp", False, [("Key", NAME), ("Label", TEXT)], []), ("ClickBack", False, [], []),
    ("ResetPage", False, [], []), ("AddRow", False, [("Key", NAME), ("Options", array(TEXT)), ("Values", array(FLOAT))], [])])
ensure_vars(L("WBP_AshSettingRow"), W["WBP_AshSettingRow"], [("Key", NAME), ("Owner", MINE("WBP_AshSettings")), ("Options", array(TEXT)),
                                                             ("Values", array(FLOAT)), ("Index", INT)])
ensure_functions(L("WBP_AshSettingRow"), W["WBP_AshSettingRow"], [
    ("Setup", False, [("NewKey", NAME), ("NewOwner", MINE("WBP_AshSettings")), ("Label", TEXT), ("NewOptions", array(TEXT)),
                      ("NewValues", array(FLOAT))], []),
    ("Step", False, [("Dir", INT)], []), ("ClickPrev", False, [], []), ("ClickNext", False, [], []), ("Hover", False, [], []),
    ("Refresh", False, [], [])])
ensure_vars(L("WBP_AshSliceEnd"), W["WBP_AshSliceEnd"], [("T", FLOAT), ("Url", STRING)])
ensure_functions(L("WBP_AshSliceEnd"), W["WBP_AshSliceEnd"], [
    ("Reveal", False, [], []), ("ClickFeedback", False, [], []), ("ClickContinue", False, [], []), ("ClickMainMenu", False, [], [])])

# Spielinstanz, Einstellungs-Slot, Einstellungs-Bibliothek, Spielzustand
ensure_vars(GI, f"{CORE}/BP_AshGameInstance", [("LastNetError", TEXT), ("HostDayLength", INT), ("HostMaxPlayers", INT),
                                               ("HostWeather", INT), ("HostStorm", BOOL)])
ensure_overrides(GI, f"{CORE}/BP_AshGameInstance", ["AddLoadingScreen"])
SETFIELDS = [("AshFovFP", FLOAT, 90.0), ("AshFovTP", FLOAT, 90.0), ("AshCompass", BOOL, True), ("AshNumbers", BOOL, True),
             ("AshTextSize", INT, 1), ("AshSubtitles", BOOL, True), ("AshHints", BOOL, True), ("AshAutosaveMin", INT, 10),
             ("AshLanguage", STRING, "de"), ("AshDamageNumbers", BOOL, False), ("AshWeatherFx", INT, 1), ("AshScreenDrops", BOOL, True),
             ("AshRenderScale", INT, 0)]   # 19.10.: Render-Auflösung, Stufe 0..3 = 100/85/70/50 %
SS = unreal.load_asset(f"{CORE}/BP_AshSettingsSave")
ensure_vars(SS, f"{CORE}/BP_AshSettingsSave", [(n, t) for n, t, _ in SETFIELDS])
BFLS = unreal.load_asset(f"{CORE}/BFL_AshSettings")
ensure_functions(BFLS, f"{CORE}/BFL_AshSettings", [
    ("GetAshValue", False, [("Key", NAME)], [("Value", FLOAT)]), ("SetAshValue", False, [("Key", NAME), ("Value", FLOAT)], []),
    ("ApplyAshValues", False, [], []), ("TextScale", False, [], [("Scale", FLOAT)])])
GS = unreal.load_asset(f"{CORE}/BP_AshGameState")
ensure_vars(GS, f"{CORE}/BP_AshGameState", [("SliceFeedbackUrl", STRING), ("LeaderSpared", BOOL), ("LeaderKilled", BOOL),
                                             ("AshMaxPlayers", INT)])   # 10.10.: Spielerzahl der Welt (Host setzt, repliziert; add_menus core)
for bp in [MAIN, PAUSE, GI, SS, BFLS, GS] + [L(n) for n in W]:
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
cdo_set(f"{CORE}/BP_AshSettingsSave", {n: v for n, _, v in SETFIELDS})
cdo_set(f"{CORE}/BP_AshGameState", {"SliceFeedbackUrl": "https://claude.ai/artifact/Xxy1ikHe6T7MgbFBzULCLX"})   # Handtest-Seite „Ash Testlauf Interface“

# ---------- 3) Texte (ST_Ash_UI aus der gemeinsamen CSV; Zeilen von Task 6 werden nur angehängt) ----------
CSV = "G:/Game/Tools/ash_tables/ash_ui_strings.csv"
MINE_ROWS = """me_continue|Weiterspielen|Continue
me_new|Neues Spiel|New game
me_load|Laden|Load
me_coop|Koop beitreten|Join co-op
me_settings|Einstellungen|Settings
me_quit|Beenden|Quit
me_resume|Weiter|Resume
me_journal|Tagebuch|Journal
me_map|Karte|Map
me_skills|Fertigkeiten und Berufe|Skills and professions
me_save|Speichern|Save
me_mainmenu|Hauptmenü|Main menu
me_title|ASH|ASH
me_subtitle|Arbeitstitel · Slice 0.1|Working title · Slice 0.1
me_version|Slice 0.1 · Unreal Engine 5.8|Slice 0.1 · Unreal Engine 5.8
me_choose|Wählen|Select
me_nosave|kein Spielstand|no saved game
me_lastsave|letzter Spielstand: {0}|last save: {0}
me_quit_ask|Das Spiel beenden?|Quit the game?
me_quit_host|Die Welt endet für alle.|The world ends for everyone.
me_main_ask|Zurück ins Hauptmenü?|Back to the main menu?
me_yes|Ja|Yes
me_cancel|Abbrechen|Cancel
me_running|Spiel läuft weiter|Game keeps running
me_group|Gruppe · {0} von 4|Group · {0} of 4
me_free|Platz frei|Free slot
me_invite|Einladen über die Steam-Freundesliste|Invite via the Steam friends list
me_onlyhost|nur der Host|host only
me_saverule|Speicherregel kommt mit Paket 8|Save rule arrives with package 8
me_host|Host|Host
me_back|Zurück|Back
me_hint_pause|E Wählen · Esc Weiter|E Select · Esc Resume
pick_title|Deine Figur|Your character
pick_m|Mann|Man
pick_f|Frau|Woman
pick_f_hint|Figur folgt – vorerst gleiche Gestalt|Character follows – same body for now
pick_go|Ins Tal|Into the valley
coop_title|Koop · Welten|Co-op · Worlds
coop_host|Eigene Welt eröffnen|Host your own world
coop_later|Freundesliste und Einladungscode folgen nach dem Koop-Test.|Friends list and invite code follow after the co-op test.
host_title|Welt eröffnen|Host a world
host_players|Spieler|Players
host_day|Tageslänge|Day length
host_weather|Wetter-Häufigkeit|Weather frequency
host_storm|Sturm|Storms
host_start|Start|Start
host_min|{0} min|{0} min
opt_rare|Selten|Rare
opt_normal|Normal|Normal
opt_often|Oft|Often
opt_on|An|On
opt_off|Aus|Off
net_host_left|Der Host hat die Welt beendet.|The host has closed the world.
net_lost|Die Verbindung zum Host ist abgerissen.|The connection to the host was lost.
net_left|{0} hat die Welt verlassen.|{0} has left the world.
end_title|Ende des Slices|End of the slice
end_spared|Du hast den Anführer laufen lassen. Das Dorf atmet auf – doch das Siegel ist noch nicht ganz.|You let the leader go. The village breathes again – but the seal is not yet whole.
end_killed|Der Anführer ist gefallen. Das Dorf atmet auf – doch das Siegel ist noch nicht ganz.|The leader has fallen. The village breathes again – but the seal is not yet whole.
end_open|Das Tal ist ruhiger geworden. Das Siegel wartet auf seine übrigen Runen.|The valley has grown quieter. The seal waits for its remaining runes.
end_thanks|Danke fürs Testen.|Thank you for testing.
end_feedback|Rückmeldung geben|Give feedback
end_continue|Weiterspielen|Keep playing
end_hint|Rückmeldung öffnet die Testseite im Browser · Code ASH-07|Feedback opens the test page in the browser · code ASH-07
set_title|Einstellungen|Settings
set_tab_game|Spiel|Game
set_tab_display|Anzeige|Display
set_tab_gfx|Grafik|Graphics
set_tab_audio|Ton|Audio
set_tab_input|Steuerung|Controls
set_tab_access|Barrierefreiheit|Accessibility
set_footer|Esc Zurück · F Standardwerte (nur diese Seite)|Esc Back · F Defaults (this page only)
set_default|Standard: {0}|Default: {0}
set_density|HUD-Dichte|HUD density
set_density_help|Voll zeigt alle Leisten und Hinweise. Schlank lässt nur das Nötigste stehen. Aus blendet das HUD bis auf Meldungen aus.|Full shows all bars and hints. Slim keeps only the essentials. Off hides the HUD except messages.
set_compass|Kompass|Compass
set_compass_help|Der Kompass oben zeigt Mitspieler, Flagge, Grab und Questziel.|The compass at the top shows companions, flag, grave and quest target.
set_numbers|Zahlen an den Leisten|Numbers on bars
set_numbers_help|Zeigt die Werte als Zahl neben Leben, Ausdauer und den Bedürfnissen.|Shows values as numbers next to health, stamina and needs.
set_dmgnum|Schadenszahlen|Damage numbers
set_dmgnum_help|Schwebende Zahlen bei Treffern. Im Slice standardmäßig aus.|Floating numbers on hits. Off by default in the slice.
set_textsize|Textgröße|Text size
set_textsize_help|Klein 0,9 · Mittel 1,0 · Groß 1,15 – gilt für Fenster und HUD beim nächsten Aufbau.|Small 0.9 · Medium 1.0 · Large 1.15 – applies to windows and HUD on next build.
set_fovfp|Sichtfeld Ich-Sicht|Field of view first person
set_fovfp_help|Wie weit die Ich-Sicht reicht (70 bis 110 Grad).|How wide the first-person view is (70 to 110 degrees).
set_fovtp|Sichtfeld Dritte Person|Field of view third person
set_fovtp_help|Wie weit die Schulterkamera reicht (70 bis 110 Grad).|How wide the shoulder camera is (70 to 110 degrees).
set_subtitles|Untertitel|Subtitles
set_subtitles_help|Gesprochene Zeilen erscheinen als Text.|Spoken lines appear as text.
set_hints|Hinweise für Einsteiger|Beginner hints
set_hints_help|Tastenhinweise am unteren Rand.|Key hints along the bottom edge.
set_autosave|Autospeichern|Autosave
set_autosave_help|Nur der Host speichert. Aus schaltet das Speichern nach Zeit ab.|Only the host saves. Off disables timed saving.
set_lang|Sprache|Language
set_lang_help|Die Sprache wechselt sofort; manche Texte erst nach einem Neustart.|The language switches at once; some texts only after a restart.
set_lumen|Lumen-Beleuchtung|Lumen lighting
set_lumen_help|Weiches Umgebungslicht. Aus spart viel Grafikleistung.|Soft ambient light. Off saves a lot of GPU time.
set_weatherfx|Wetter-Effekte|Weather effects
set_weatherfx_help|Niedrig halbiert die Regentropfen in der Luft.|Low halves the rain drops in the air.
set_drops|Bildschirmtropfen|Screen drops
set_drops_help|Regentropfen auf der Kamera.|Rain drops on the camera.
set_render|Render-Auflösung|Render resolution
set_render_help|Die Welt wird kleiner gerechnet und scharf hochgerechnet; HUD und Schrift bleiben scharf. Weniger = mehr Bilder pro Sekunde (100 % ≈ 63, 85 % ≈ 70, 70 % ≈ 78, 50 % ≈ 88 im Editor). Wirkt sofort.|The world is rendered smaller and upscaled sharply; HUD and text stay sharp. Lower = more frames per second (100 % ≈ 63, 85 % ≈ 70, 70 % ≈ 78, 50 % ≈ 88 in the editor). Applies at once.
opt_r100|100 %|100 %
opt_r85|85 %|85 %
opt_r70|70 %|70 %
opt_r50|50 %|50 %
opt_full|Voll|Full
opt_slim|Schlank|Slim
opt_small|Klein|Small
opt_medium|Mittel|Medium
opt_large|Groß|Large
opt_low|Niedrig|Low
opt_high|Hoch|High
opt_de|Deutsch|Deutsch
opt_en|English|English
set_later|Diese Seite folgt mit dem nächsten Schritt; bis dahin gelten die ESRPG-Einstellungen.|This page follows in the next step; until then the ESRPG settings apply.
tip_1|Trink regelmäßig: Wasser aus Fluss und See ist trinkbar – Flasche oder Schlauch füllen spart Wege.|Drink regularly: river and lake water is drinkable – filling a bottle or waterskin saves trips.
tip_2|Ohne Flagge kein Bau: Setz zuerst deine Flagge – Bettrolle und Lagerfeuer gehen überall.|No flag no building: place your flag first – bedroll and campfire work anywhere.
tip_3|Die Schnellleiste liegt auf 1 bis 9 – F nimmt die Fackel in die Hand.|The hotbar sits on 1 to 9 – F takes the torch in hand.
tip_4|Tab öffnet das Inventar, J das Tagebuch, M die Karte und K die Fertigkeiten.|Tab opens the inventory, J the journal, M the map and K the skills.
tip_5|Q und E blättern in offenen Fenstern durch die Reiter.|Q and E page through the tabs of open windows.
tip_6|Jeder Baum lässt sich fällen – das Holz brauchst du für Werkbank und Haus.|Every tree can be felled – you need the wood for workbench and house.
tip_7|Nasse Kleidung kühlt: Feuer und Dach halten dich warm.|Wet clothes chill you: fire and a roof keep you warm.
"""
text = open(CSV, encoding="utf-8").read()
HONEST = {   # Fix-Runde 1: nichts versprechen, was noch nicht wirkt
    "set_compass_help": ("Wird gespeichert; das HUD liest die Einstellung ab Paket 14.", "Saved; the HUD reads this setting from package 14."),
    "set_numbers_help": ("Wird gespeichert; das HUD liest die Einstellung ab Paket 14.", "Saved; the HUD reads this setting from package 14."),
    "set_textsize_help": ("Klein · Mittel · Groß. Wird gespeichert; wirkt ab Paket 14 auf Fenster und HUD.", "Small · Medium · Large. Saved; takes effect on windows and HUD from package 14."),
    "set_subtitles_help": ("Wird gespeichert; Untertitel kommen mit den Dialogen (Paket 14).", "Saved; subtitles arrive with dialogues (package 14)."),
    "set_hints_help": ("Wird gespeichert; die Tastenhinweise lesen die Einstellung ab Paket 14.", "Saved; key hints read this setting from package 14."),
    "set_dmgnum_help": ("Schwebende Zahlen bei Treffern. Wird gespeichert; wirkt ab Paket 14.", "Floating numbers on hits. Saved; takes effect from package 14."),
    "set_autosave_help": ("Nur der Host speichert. Wird gespeichert; die Zeitsteuerung kommt mit Paket 8.", "Only the host saves. Saved; timed saving arrives with package 8."),
    "set_lang_help": ("Deutsch oder Englisch. Wirkt im Spiel sofort; offene Fenster wechseln beim nächsten Öffnen.", "German or English. Applies in game at once; open windows switch the next time they open."),
    "set_weatherfx_help": ("Niedrig halbiert die Regentropfen in der Luft. Wird gespeichert; wirkt ab dem Wetter-Umbau.", "Low halves the rain drops. Saved; takes effect with the weather rework."),
    "set_drops_help": ("Regentropfen auf der Kamera. Wird gespeichert; wirkt ab dem Wetter-Umbau.", "Rain drops on the camera. Saved; takes effect with the weather rework."),
    "set_fovfp_help": ("Wie weit die Ich-Sicht reicht (70 bis 110 Grad). Wirkt sofort.", "How wide the first-person view is (70 to 110 degrees). Applies at once."),
    "set_fovtp_help": ("Wie weit die Schulterkamera reicht (70 bis 110 Grad). Wird gespeichert.", "How wide the shoulder camera is (70 to 110 degrees). Saved."),
}
rows_all = list(csv.reader(io.StringIO(text)))
changed = False
for r in rows_all[1:]:
    if r and r[0] in HONEST and (r[1], r[2]) != HONEST[r[0]]:
        r[1], r[2] = HONEST[r[0]]
        changed = True
if changed:
    buf = io.StringIO()
    csv.writer(buf, lineterminator=chr(10)).writerows(rows_all)
    text = buf.getvalue()
    open(CSV, "w", encoding="utf-8", newline="").write(text)
    print(f"{TAG} CSV: Erklärtexte ehrlich gemacht")
have_keys = {r["Key"] for r in csv.DictReader(io.StringIO(text))}
new_rows = [r for r in csv.reader(io.StringIO(MINE_ROWS), delimiter="|") if r and r[0] not in have_keys]
if new_rows:
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(new_rows)
    with open(CSV, "a", encoding="utf-8") as f:
        f.write(("" if text.endswith("\n") else "\n") + buf.getvalue())
    print(f"{TAG} CSV: {len(new_rows)} Zeilen angehängt")
ST_ID = f"{CORE}/Localization/ST_Ash_UI.ST_Ash_UI"
rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
buf = io.StringIO()
w = csv.writer(buf, lineterminator="\n")
w.writerow(["Key", "SourceString"])
for r in rows:
    w.writerow([r["Key"], r["de"]])
have = {k: unreal.StringTableLibrary.get_table_entry_source_string(ST_ID, k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)}
if have != {r["Key"]: r["de"] for r in rows}:
    unreal.load_asset(ST_ID.split(".")[0]).modify()
    if not unreal.StringTableLibrary.import_table_from_csv_string(ST_ID, buf.getvalue()):
        raise RuntimeError(f"{TAG}: String Table nicht eingelesen")
    print(f"{TAG} ST_Ash_UI: {len(rows)} Einträge")
    touched(ST_ID.split(".")[0])
st = lambda k: unreal.TextLibrary.text_from_string_table(ST_ID, k)

# ---------- 4) Klassen-Standardwerte ----------
cls = lambda p: unreal.load_asset(p).generated_class()
M_CLS, F_CLS = cls("/Game/Ash/Characters/Player/BP_AshPlayerCharacter"), cls("/Game/Ash/Characters/Player/BP_AshPlayerCharacter_F")
cdo_set(f"{CORE}/BP_AshGameInstance", {"MainMenuLevel": "L_AshMainMenu", "PlayerCharacterClass": M_CLS, "PlayerCharacterClasses": [M_CLS, F_CLS],
                                      "HostDayLength": 60, "HostMaxPlayers": 4, "HostWeather": 1, "HostStorm": True})
cdo_set(f"{CORE}/BP_AshGameMode_MainMenu", {"HUDClass": cls(f"{CORE}/BP_AshHUD_MainMenu")})
TEX = [unreal.load_asset(f"{MENUS}/T_AshLoad_{n}") for n in ("Wald", "Archiv", "Gebirge")]
cdo_set(f"{MENUS}/WBP_AshLoadingScreen", {"RandomImages": TEX, "RandomImagesUW": TEX, "RandomTips": [st(f"tip_{i}") for i in range(1, 8)]})
# BP_AshHUD gehört Task 5 (Graphen); Task 6 setzt nur diesen Klassenwert
cdo_set(f"{CORE}/BP_AshHUD", {"PauseMenuWidgetClass": cls(f"{MENUS}/WBP_AshPauseMenu")})

# ---------- 5) Karte L_AshMainMenu (Kopie von Demo_Menu, wird nicht geöffnet) ----------
MAP = "/Game/Ash/World/Maps/L_AshMainMenu"
if not eal.does_asset_exist(MAP):
    if not eal.duplicate_asset("/Game/EasySurvivalRPG/Maps/Demo_Menu", MAP):
        raise RuntimeError(f"{TAG}: Demo_Menu nicht kopiert")
    print(f"{TAG} angelegt {MAP}")
world = unreal.load_asset(MAP)
ws = world.get_world_settings()
if ws.get_editor_property("default_game_mode") != cls(f"{CORE}/BP_AshGameMode_MainMenu"):
    ws.modify()
    ws.set_editor_property("default_game_mode", cls(f"{CORE}/BP_AshGameMode_MainMenu"))
    touched(MAP)
print(f"{TAG} L_AshMainMenu GameMode:", ws.get_editor_property("default_game_mode").get_name())

# ---------- 6) DefaultEngine.ini (wirkt ab dem nächsten Editor-Start; EditorStartupMap bleibt) ----------
INI = "G:/Game/Ash/Config/DefaultEngine.ini"
ini = open(INI, encoding="utf-8").read()
new = ini.replace("GameDefaultMap=/Game/Ash/World/Maps/L_AshValley.L_AshValley", "GameDefaultMap=/Game/Ash/World/Maps/L_AshMainMenu.L_AshMainMenu")
new = new.replace("GameInstanceClass=/Game/EasySurvivalRPG/Blueprints/Game/GameInstance/BP_GameInstance.BP_GameInstance_C",
                  "GameInstanceClass=/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C")
if new != ini:
    open(INI, "w", encoding="utf-8", newline="").write(new)
    print(f"{TAG} DefaultEngine.ini: GameDefaultMap = L_AshMainMenu, GameInstanceClass = BP_AshGameInstance")

# ---------- 7) Speichern (nur eigene Assets; Liste aus add_menus.mjs kommt über Ash/Saved/ash_menus_save.txt) ----------
try:
    extra = [p.strip() for p in open("G:/Game/Ash/Saved/ash_menus_save.txt", encoding="utf-8").read().split(";") if p.strip()]
    os.remove("G:/Game/Ash/Saved/ash_menus_save.txt")
except FileNotFoundError:
    extra = []
for path in SAVE + [p for p in extra if p not in SAVE]:
    asset = unreal.load_asset(path)
    asset.modify()
    if not eal.save_loaded_asset(asset, only_if_is_dirty=False):
        raise RuntimeError(f"{TAG}: {path} nicht gespeichert")
print(f"{TAG} gespeichert: {', '.join(p.rsplit('/', 1)[1] for p in SAVE + extra) or 'nichts'}")
