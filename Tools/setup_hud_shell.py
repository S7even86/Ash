# Interface Task 2 (Paket 13), HUD-Gerüst: legt die eigene HUD-Klasse und das HUD-Widget an und verdrahtet sie mit dem GameMode.
#   /Game/Ash/Core/BP_AshHUD   Kind von ESRPG BP_HUD_Game; Standardwert HUDWidgetClass = WBP_AshHUD; Overrides CreateHUD und
#                              InitPlayerContainers (Eltern-Aufruf kommt von add_function_override, add_hud_shell.mjs hängt den
#                              eigenen Aufruf dahinter)
#   /Game/Ash/UI/WBP_AshHUD    Kind von ESRPG UI_HUD; Variablen und Funktions-Signaturen (Körper: add_hud_shell.mjs)
#   BP_AshGameMode.HUDClass = BP_AshHUD (Klassen-Standardwert unseres eigenen GameMode; keine ESRPG-Änderung)
# Ablauf (Editor offen, kein Play): dieses Skript -> MSYS_NO_PATHCONV=1 node Tools/add_hud_shell.mjs (ruft am Ende dieses Skript
# erneut zum Speichern). Mehrfach ausführbar: vorhandene Assets, Variablen und Funktionen bleiben, es wird nur ergänzt.
# Aufruf: "<Engine-Python>" Tools/ue_remote.py G:/Game/Tools/setup_hud_shell.py --project Ash --timeout 300
# Speichert nur die eigenen Assets (BP_AshHUD, WBP_AshHUD, BP_AshGameMode).
import unreal

TAG = "ASH-HUDSETUP"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
CORE, UI = "/Game/Ash/Core", "/Game/Ash/UI"
HUD_BP, HUD_WBP, GAMEMODE = f"{CORE}/BP_AshHUD", f"{UI}/WBP_AshHUD", f"{CORE}/BP_AshGameMode"
ESRPG_HUD = "/Game/EasySurvivalRPG/Blueprints/Game/HUDs/BP_HUD_Game"
ESRPG_UI = "/Game/EasySurvivalRPG/Blueprints/UserInterface/HUD/UI_HUD"
SLOTS_BOX = "/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/UI_ItemSlotsBox.UI_ItemSlotsBox_C"


def create(path, factory, cls, parent):
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    factory.set_editor_property("parent_class", unreal.load_asset(parent).generated_class())
    folder, name = path.rsplit("/", 1)
    asset = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, cls, factory)
    print(f"{TAG} angelegt {path}")
    return asset


def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


def enum(name):
    return f'(PinCategory="byte",PinSubCategoryObject="{CORE}/{name}.{name}")'


def obj(cls):
    return f'(PinCategory="object",PinSubCategoryObject="{cls}")'


def array(t):
    return t[:-1] + ",ContainerType=Array)"


WIDGET, BOOL, INT = obj("/Script/UMG.Widget"), '(PinCategory="bool")', '(PinCategory="int")'
KEY = '(PinCategory="struct",PinSubCategoryObject="/Script/InputCore.Key")'
WINDOW = enum("E_AshWindow")
# Tasten bei offenem Fenster (S7even 07.10.) -> Aktionsnummer für WBP_AshHUD.HandleKey: 0 schließen, 1 Reiter zurück, 2 Reiter vor,
# 3 Inventar, 4 Fertigkeiten, 5 Tagebuch, 6 Karte, 7 schlucken. Tab = schließen wie ESRPG ToggleHUD bei offenem HUD: ein
# fokussierbares UserWidget macht aus Tab und Pfeiltasten Slate-Navigation (SWidget::OnKeyDown), sie kämen nie bei ESRPG an und
# nähmen dem HUD den Fokus (gemessen 07.10.) – darum schließt Tab hier selbst und die Pfeiltasten werden geschluckt.
KEY_ACTIONS = {"Escape": 0, "Tab": 0, "Q": 1, "E": 2, "I": 3, "K": 4, "J": 5, "M": 6, "Left": 7, "Right": 7, "Up": 7, "Down": 7,
               "Enter": 8, "R": 9, "F": 10, "Delete": 12, "SpaceBar": 13}   # 8–10, 12 Fenster-Tasten (Tools/setup_windows.py; C entfällt seit Inventar-Fassung 2)


def ensure_functions(bp, funcs):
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


def ensure_overrides(bp, names):
    for name in names:
        if not bel.find_graph(bp, name):
            if not bel.add_function_override(bp, name):
                raise RuntimeError(f"{TAG}: Override {name} an {bp.get_name()} nicht angelegt")
            print(f"{TAG} Override {bp.get_name()}.{name}")


# ---------- 1) WBP_AshHUD (Kind von UI_HUD) ----------
wbp = create(HUD_WBP, unreal.WidgetBlueprintFactory(), unreal.WidgetBlueprint, ESRPG_UI)
have = [str(n) for n in bel.list_member_variable_names(wbp)]
for name, t in (("Density", enum("E_AshHudDensity")),      # HUD-Dichte (Task 3 setzt die Teile je Dichte)
                ("Seen", array(WIDGET)),                   # schon umgefärbte HUD-Teile (bleibt)
                ("SeenWindow", array(WIDGET)),             # schon umgefärbte Fenster-Teile (je Öffnung leer, SetWindow)
                ("OpenWindow", WINDOW),                    # offenes Fenster laut ESRPG-Zuständen (WatchWindows)
                ("PendingWindow", WINDOW),                 # Ziel von AshOpenWindow (über Zeitgeber)
                ("Frames", WINDOW[:-1] + ',ContainerType=Map,PinValueType=(TerminalCategory="object",'
                                         'TerminalSubCategoryObject="/Script/UMG.UserWidget"))'),   # Fenster-Rahmen (Task 4)
                ("SweepRuns", INT),                        # Läufe des Sweeps (Prüfung)
                ("KeyActions", KEY[:-1] + ',ContainerType=Map,PinValueType=(TerminalCategory="int"))')):  # Fenstertasten
    if name not in have:
        if not bel.add_member_variable(wbp, name, pin(t)):
            raise RuntimeError(f"{TAG}: Variable {name} nicht angelegt")
        print(f"{TAG} Variable WBP_AshHUD.{name}")
# [Name, rein?, Eingänge, Ausgänge]
ensure_functions(wbp, [
    ("AshBuild", False, [], []),
    ("AshAfterContainers", False, [], []),
    ("AshStyleHUD", False, [], []),
    ("AshStyleWindows", False, [], []),
    ("Restyle", False, [("Root", WIDGET), ("Scope", enum("E_AshRestyleScope"))], []),
    ("CurrentWindow", True, [], [("Window", WINDOW)]),
    ("WatchWindows", False, [], []),
    ("SetWindow", False, [("Window", WINDOW)], []),
    ("Sweep", False, [], []),
    ("CloseCurrent", False, [], []),
    ("OpenSkills", False, [], []),
    ("OpenWindowByKey", False, [("Window", WINDOW)], []),
    ("NextTab", False, [("Dir", INT)], [("Done", BOOL)]),
    ("SetCinematic", False, [("On", BOOL)], []),
    ("ApplyDensity", False, [("NewDensity", enum("E_AshHudDensity"))], []),
    ("HandleKey", False, [("Key", KEY)], [("Handled", BOOL)]),
    ("AshOpenWindow", False, [("Name", '(PinCategory="string")')], []),
    ("PendWindow", False, [("Window", WINDOW)], []),
    ("AshOpenPending", False, [], []),
    ("SetSlotColumns", False, [("Box", obj(SLOTS_BOX)), ("Columns", INT)], []),
])
ensure_overrides(wbp, ["OnPreviewKeyDown"])
wbp_cdo = unreal.get_default_object(wbp.generated_class())
# Standardwert der Tastentabelle (die Eigenschaft gibt es erst nach dem ersten Kompilieren durch add_hud_shell.mjs)
try:
    keys = {str(k.get_editor_property("key_name")): int(v) for k, v in wbp_cdo.get_editor_property("KeyActions").items()}
except Exception:
    keys = None
if keys is not None and keys != KEY_ACTIONS:
    def key(name):
        k = unreal.Key()
        k.import_text(name)
        return k
    wbp_cdo.set_editor_property("KeyActions", {key(k): v for k, v in KEY_ACTIONS.items()})
    print(f"{TAG} WBP_AshHUD.KeyActions = {KEY_ACTIONS}")

# ---------- 2) BP_AshHUD (Kind von BP_HUD_Game) ----------
bp = create(HUD_BP, unreal.BlueprintFactory(), unreal.Blueprint, ESRPG_HUD)
ensure_functions(bp, [("AshHudCreated", False, [], []), ("AshContainersReady", False, [], [])])
ensure_overrides(bp, ["CreateHUD", "InitPlayerContainers"])
hud_cdo = unreal.get_default_object(bp.generated_class())
wbp_cls = wbp.generated_class()
if hud_cdo.get_editor_property("HUDWidgetClass") != wbp_cls:
    hud_cdo.set_editor_property("HUDWidgetClass", wbp_cls)
    print(f"{TAG} BP_AshHUD.HUDWidgetClass = WBP_AshHUD")

# ---------- 3) BP_AshGameMode.HUDClass ----------
gm = unreal.load_asset(GAMEMODE)
gm_cdo = unreal.get_default_object(gm.generated_class())
before = gm_cdo.get_editor_property("hud_class")
if before != bp.generated_class():
    gm_cdo.set_editor_property("hud_class", bp.generated_class())
    print(f"{TAG} BP_AshGameMode.HUDClass: {before.get_name() if before else None} -> BP_AshHUD")

# ---------- 4) Speichern (nur eigene Assets) ----------
for asset in (wbp, bp, gm):
    asset.modify()
    if not eal.save_loaded_asset(asset, only_if_is_dirty=False):
        raise RuntimeError(f"{TAG}: {asset.get_name()} nicht gespeichert")
print(f"{TAG} gespeichert: WBP_AshHUD, BP_AshHUD, BP_AshGameMode")
