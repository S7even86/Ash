# ED53 Punkt 3: Landing-Bildschirm WBP_AshLanding (Ordner Menus) + Aufruf HmLanding in W_LobbyMenu (EventConstruct).
# Texte vorher: hm_menue.py st. Play darf nicht laufen. Merker "nur beim ersten Oeffnen": Frame-Zaehler der Engine (Prozess-weit) < 4000 (siehe HmLanding).
import sys
import unreal
sys.argv = [sys.argv[0], "-"]
exec(open("G:/Game/Tools/hm_menue.py", encoding="utf-8").read())
exec(open("G:/Game/Tools/ed52_lib.py", encoding="utf-8").read())
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
TAG = "ED53-C"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
P_LAND = f"{MENUS}/WBP_AshLanding"
bp = P_LAND
b = neues_wbp(bp)
if not w_(bp, "Wurzel"):
    o = add(bp, C["Overlay"], "Wurzel")
    vis(o, "VISIBLE")
    g = add(bp, C["Image"], "Bild", "Wurzel")
    image(g, brush(res=f"{MENUS}/T_AshMenu_Siegelbild"), lin("#999999"))
    slot(g, h="FILL", v="FILL")
    v = add(bp, C["Image"], "Vignette", "Wurzel")
    image(v, brush(res=f"{STYLE}/M_AshMenuVignette"))
    slot(v, h="FILL", v="FILL")
    ih = add(bp, C["VerticalBox"], "Inhalt", "Wurzel")
    slot(ih, h="CENTER", v="CENTER")
    sg = add(bp, C["Image"], "Siegel", "Inhalt")
    image(sg, brush(res=f"{MENUS}/T_AshMenuLogo", size=(140, 140)))
    slot(sg, h="CENTER")
    sz = add(bp, C["TextBlock"], "Schriftzug", "Inhalt")
    text(sz, st("hm.landing.title"), font("F_AshCinzel", "Medium", 120, 300, mat=f"{STYLE}/M_AshTextGold"), lin("#FFFFFF"), shadow=SCHATTEN)
    slot(sz, pad=(0, 10, 0, 0), h="CENTER")
    hw = add(bp, C["TextBlock"], "Hinweis", "Inhalt")
    text(hw, st("hm.landing.continue"), font("F_AshCinzel", "Regular", 20, 220), lin("#E6C784"), upper=True)
    slot(hw, pad=(0, 90, 0, 0), h="CENTER")
    for n in ("Hinweis",):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    kompilieren(bp)
variable(bp, "Zeit", "float")
variable(bp, "Aus", "float")
variable(bp, "Weg", "bool")
kompilieren(bp)
b = unreal.load_asset(bp)
V = "Variables|WBP_AshLanding|Get"
WEITER = f"""(fn HmWeiter ()
  (if (not (Variables|Default|GetWeg))
    (Variables|Default|SetWeg true)
    {SPIEL("Click")}))"""
bt_dsl.write_fn(b, "HmWeiter", [], WEITER, muss=("SetWeg", "PlaySound2D"))
KEY = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (CallFunction|HmWeiter)
  {H})"""
MAUS = f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (CallFunction|HmWeiter)
  {H})"""
for gn, code in (("OnKeyDown", KEY), ("OnMouseButtonDown", MAUS)):
    g = graph_neu(b, gn)
    leeren(g)
    schreiben(g, code)
eg = BT.get_graph(b, "EventGraph")
leeren(eg)
schreiben(eg, f"""(event UserInterface|EventConstruct
  {SPIEL("Open")}
  (Widget|SetKeyboardFocus self))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (Variables|Default|SetZeit (+ (Variables|Default|GetZeit) InDeltaTime))
  (Widget|SetRenderOpacity ({V}Hinweis) (+ 0.55 (* 0.45 (Math|Trig|Sin(Radians) (* (Variables|Default|GetZeit) 2.4)))))
  (if (Variables|Default|GetWeg)
    (Variables|Default|SetAus (+ (Variables|Default|GetAus) InDeltaTime))
    (Widget|SetRenderOpacity self (select (> (Variables|Default|GetAus) 0.9) 0.0 (- 1.0 (/ (Variables|Default|GetAus) 0.9))))
    (if (> (Variables|Default|GetAus) 0.9)
      (Widget|RemoveFromParent self))))""")
kompilieren(bp)
unreal.get_default_object(b.generated_class()).set_editor_property("is_focusable", True)
print(TAG, kompilieren(bp))
meine.append(bp)
# Aufruf in W_LobbyMenu
lb = unreal.load_asset(LOBBY)
LAND = f"""(fn HmLanding (Erzwingen)
  ; Landing-Bildschirm nur beim ersten Oeffnen nach Spielstart: der Frame-Zaehler der Engine laeuft pro Prozess und startet bei 0; spaeter (Rueckkehr aus dem Spiel) ist er weit ueber der Grenze. Erzwingen = immer (Tests).
  (if (and (or Erzwingen (< (Utilities|GetFrameCount) 4000)) (== (Utilities|Array|Length (Widget|GetAllWidgetsOfClass "{MENUS}/WBP_AshLanding.WBP_AshLanding_C")) 0))
    (bind w (UserInterface|CreateWidget "{MENUS}/WBP_AshLanding.WBP_AshLanding_C" (Widget|GetOwningPlayer)))
    (UserInterface|Viewport|AddToViewport w 200)))"""
bt_dsl.write_fn(lb, "HmLanding", [("Erzwingen", "bool")], LAND, muss=("GetFrameCount", "AddToViewport"))
BT.compile_blueprint(lb, True)
leg = BT.get_graph(lb, "EventGraph")
print(TAG, "Aufruf", e52_hinter(leg, "|EventConstruct", "HmLanding"))
meine.append(LOBBY)
print(TAG, kompilieren(LOBBY))
speichern()
print(TAG, "ungespeichert nachher:", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
