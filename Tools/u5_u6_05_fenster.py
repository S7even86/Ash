# U5 u6.5 (10.11. nachts): Creator-Band WBP_AshCharacterPick (/Game/Ash/UI/Lobby) im A3-Stil über das UMG-Toolset im Editor
# (gleicher Weg wie die Probe 5a über den MCP-Server, nur mit den U4b-Bau-Helfern für Schrift und Farben). Entwurf docs/superpowers/specs/
# 2026-11-09-u6-creator-entwurf.md §1: Kasten rechts 518 px, Titel „Appearance“, Steam-Name, drei Reiter Body · Hair · Marks, je Zeile
# Beschriftung (150 px) ‹ Wert › (Wert gold, zentriert), unten Random · Face/Full · Done · Back. Texte nur über ST_AshUI (fig.*, figv.*).
# Logik (DSL, Regeln aus u6.2b): Code = Arbeitskopie der Zahlenliste, CodeAlt = Stand beim Öffnen; ‹ › wechselt mit Umlauf über AnzahlVon,
# wendet über AC_AshFigur am eigenen BP_LobbyPod an (Verbinden mit den Pod-Bauteilen, Anwenden) und zeigt die Namen (figv.<zeile>).
# Offen (u6.4/u6.6): Senden/Speichern bei Done (braucht Feld AshFigurCode, STAND Frage 13), Kamera-Fahrt, Rückfrage bei Back.
# Abschnitte: designer | logik | alles       Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u6_05_fenster.py alles" --project Ash --timeout 600
import sys
import unreal

ABSCHNITT_U6 = sys.argv[1] if len(sys.argv) > 1 else "alles"
sys.argv = [sys.argv[0], "-"]   # u4b_menue.py nur als Helfer laden (Muster u4a_a3.py)
exec(open("G:/Game/Tools/u4b_menue.py", encoding="utf-8").read())
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)
TAG = "ASH-U6-05"
ST_ID = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"
P_PICK = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"
AC_PFAD = "/Game/Ash/Characters/Player/Figur/AC_AshFigur"
AC_C = f"{AC_PFAD}.AC_AshFigur_C"
POD_C = "/Game/Ash/Core/BP_LobbyPod.BP_LobbyPod_C"
FELDER = ["Kopf", "Hautton", "Haar", "Haarfarbe", "Bart", "Bartfarbe", "Brauen", "Augenfarbe", "Narbe", "Taetowierung", "Taetowierung2", "Taetowierung3",
          "Tattoofarbe", "Tattoofarbe2", "Tattoofarbe3", "Sommersprossen", "Alter", "Schmutz"]   # Reihenfolge wie u5_u6_02b_logik.py
ART = {"Kopf": "Kopf", "Hautton": "Hautton", "Haar": "Haar", "Haarfarbe": "Haarfarbe", "Bart": "Bart", "Bartfarbe": "Haarfarbe", "Brauen": "Brauen",
       "Augenfarbe": "Augenfarbe", "Narbe": "Narbe", "Taetowierung": "Taetowierung", "Taetowierung2": "Taetowierung", "Taetowierung3": "Taetowierung",
       "Tattoofarbe": "Tattoofarbe", "Tattoofarbe2": "Tattoofarbe", "Tattoofarbe3": "Tattoofarbe", "Sommersprossen": "Sommersprossen", "Alter": "Alter", "Schmutz": "Schmutz"}
FARB_ARTEN = ("Hautton", "Haarfarbe", "Augenfarbe", "Tattoofarbe")
LABEL = ["fig.head", "fig.skin", "fig.hair", "fig.hair_color", "fig.beard", "fig.beard_color", "fig.brows", "fig.eyes", "fig.scar", "fig.tattoo1", "fig.tattoo2",
         "fig.tattoo3", "fig.color", "fig.color", "fig.color", "fig.freckles", "fig.age", "fig.grime"]
REITER = [[0, 1, 7, 16, 17], [2, 3, 4, 5, 6], [8, 9, 12, 10, 13, 11, 14, 15]]   # Body · Hair · Marks (Tattoo je mit Farbe darunter)
REITER_KEY = ["fig.tab_body", "fig.tab_hair", "fig.tab_marks"]
KNOEPFE = [("KnopfZufall", "fig.random", False), ("KnopfGesicht", "fig.face", False), ("KnopfFertig", "fig.done", True), ("KnopfZurueck", "fig.back", False)]
GOLD, NEBEN_T, FLIESS = lin("#F0CF7A"), lin("#B5AB97"), lin("#ECE4D2")


def st(key):
    if key not in [str(k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)]:
        raise RuntimeError(f"{TAG}: ST_AshUI ohne {key} (u4a_a3.py st)")
    return unreal.TextLibrary.text_from_string_table(ST_ID, key)


def st_marke(bp, was):
    """ae erledigt, wenn KnopfWeiter vor KnopfVerwerfen steht (Reihenfolge im FrageKnoepfe)."""
    if was != "ae":
        return False
    fk = w_(bp, "FrageKnoepfe")
    if not fk:
        return False
    kinder = [fk.get_child_at(i).get_name() for i in range(fk.get_children_count())]
    return kinder[:1] == ["KnopfWeiter"]


def pfeil(bp, name, parent, zeichen):
    b = add(bp, C["Button"], name, parent)
    b.set_editor_property("widget_style", knopf_stil(False))
    slot(b, v="CENTER")
    t = add(bp, C["TextBlock"], name + "Text", name)
    text(t, zeichen, font("F_AshCinzel", "SemiBold", 20), NEBEN_T)
    slot(t, pad=(9, 0, 9, 1))
    vis(t, "HIT_TEST_INVISIBLE")
    return b


if ABSCHNITT_U6 in ("designer", "alles"):
    bp = P_PICK
    neues_wbp(bp)
    root = w_(bp, "Root")
    if root and root.get_class().get_name() == "VerticalBox":                     # nur die alte Probe 5a aufräumen (Titel/FRow0 hingen an Root)
        for alt_name in ("Titel", "FRow0"):
            if w_(bp, alt_name):
                reg("RemoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{alt_name}"))
        reg("RemoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.Root"))
    add(bp, C["Overlay"], "Wurzel")
    kasten = add(bp, C["Border"], "Kasten", "Wurzel")
    kasten.set_editor_property("background", kasten_brush())
    kasten.set_editor_property("padding", unreal.Margin(36, 34, 36, 30))
    slot(kasten, pad=(0, 60, 48, 60), h="RIGHT", v="FILL")
    bb = add(bp, C["SizeBox"], "Breite", "Kasten")
    bb.set_width_override(518)
    ih = add(bp, C["VerticalBox"], "Inhalt", "Breite")
    ti = add(bp, C["TextBlock"], "Titel", "Inhalt")
    text(ti, "Appearance", font("F_AshCinzel", "SemiBold", 30, 160), GOLD, upper=True, shadow=SCHATTEN)
    ti.set_editor_property("text", st("fig.appearance"))
    slot(ti, pad=(0, 0, 0, 4))
    sn = add(bp, C["TextBlock"], "SpielerName", "Inhalt")
    text(sn, "", font("F_AshSourceSans", "Regular", 15), FLIESS)
    slot(sn, pad=(0, 0, 0, 18))
    rz = add(bp, C["HorizontalBox"], "Reiter", "Inhalt")
    slot(rz, pad=(0, 0, 0, 16))
    for k, key in enumerate(REITER_KEY):
        v = add(bp, C["Button"], f"Reiter{k}", "Reiter")
        v.set_editor_property("widget_style", knopf_stil(False))
        slot(v, pad=(0 if k == 0 else 10, 0, 0, 0), v="CENTER")
        t = add(bp, C["TextBlock"], f"Reiter{k}Text", f"Reiter{k}")
        text(t, "", font("F_AshCinzel", "SemiBold", 15, 120), lin("#8D887E"), upper=True)
        t.set_editor_property("text", st(key))
        slot(t, pad=(14, 6, 14, 6))
        vis(t, "HIT_TEST_INVISIBLE")
    zeilen = add(bp, C["VerticalBox"], "Zeilen", "Inhalt")
    for i, key in enumerate(LABEL):
        r = add(bp, C["HorizontalBox"], f"FRow{i}", "Zeilen")
        slot(r, pad=(0, 3, 0, 3))
        lb = add(bp, C["SizeBox"], f"FLabelBox{i}", f"FRow{i}")
        lb.set_width_override(150)
        slot(lb, v="CENTER")
        l = add(bp, C["TextBlock"], f"FLabel{i}", f"FLabelBox{i}")
        text(l, "", font("F_AshSourceSans", "Regular", 16), FLIESS)
        l.set_editor_property("text", st(key))
        vis(l, "HIT_TEST_INVISIBLE")
        pfeil(bp, f"FPrev{i}", f"FRow{i}", "‹")
        val = add(bp, C["TextBlock"], f"FVal{i}", f"FRow{i}")
        text(val, "", font("F_AshOswald", "Regular", 18, 40), GOLD)
        val.set_editor_property("justification", unreal.TextJustify.CENTER)
        slot(val, pad=(8, 0, 8, 0), v="CENTER", fill=True)
        vis(val, "HIT_TEST_INVISIBLE")
        pfeil(bp, f"FNext{i}", f"FRow{i}", "›")
    fu = add(bp, C["Overlay"], "Fueller", "Inhalt")
    slot(fu, fill=True)
    kn = add(bp, C["HorizontalBox"], "Knoepfe", "Inhalt")
    slot(kn, pad=(0, 16, 0, 0), h="RIGHT")
    for j, (n, key, haupt) in enumerate(KNOEPFE):
        k = knopf(bp, n, "Knoepfe", "", "", haupt)
        w_(bp, n + "Text").set_editor_property("text", st(key))
        slot(k, pad=(0 if j == 0 else 8, 0, 0, 0))
    fr = add(bp, C["Border"], "Frage", "Wurzel")                                  # Rückfrage Back nach Änderungen (u6.7)
    fr.set_editor_property("background", kasten_brush())
    fr.set_editor_property("padding", unreal.Margin(28, 22, 28, 22))
    slot(fr, h="CENTER", v="CENTER")
    vis(fr, "COLLAPSED")
    fi = add(bp, C["VerticalBox"], "FrageInhalt", "Frage")
    ft = add(bp, C["TextBlock"], "FrageText", "FrageInhalt")
    text(ft, "", font("F_AshCinzel", "SemiBold", 20, 80), GOLD, upper=True)
    ft.set_editor_property("text", st("fig.discard"))
    slot(ft, pad=(0, 0, 0, 16), h="CENTER")
    fk = add(bp, C["HorizontalBox"], "FrageKnoepfe", "FrageInhalt")
    slot(fk, h="CENTER")
    for n in ("KnopfVerwerfen", "KnopfWeiter"):                                    # ae) Vorgabe = Keep editing: Knoepfe neu mit getauschter Betonung
        if w_(bp, n) and not st_marke(bp, "ae"):
            reg("RemoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"))
    for j, (n, key, haupt) in enumerate((("KnopfWeiter", "fig.discard_no", True), ("KnopfVerwerfen", "fig.discard_yes", False))):
        k = knopf(bp, n, "FrageKnoepfe", "", "", haupt)
        w_(bp, n + "Text").set_editor_property("text", st(key))
        slot(k, pad=(0 if j == 0 else 10, 0, 0, 0))
    alle_var = ["Titel", "SpielerName", "Zeilen", "Knoepfe", "Frage", "KnopfVerwerfen", "KnopfWeiter"] + [f"Reiter{k}" for k in range(3)] + [f"Reiter{k}Text" for k in range(3)] + \
        [f"FRow{i}" for i in range(18)] + [f"FVal{i}" for i in range(18)] + [f"FPrev{i}" for i in range(18)] + [f"FNext{i}" for i in range(18)] + \
        [n for n, _, _ in KNOEPFE] + [n + "Text" for n, _, _ in KNOEPFE]
    # Reihenfolge sichern (ein früherer Lauf hängte Titel und Head-Zeile ans Ende): Titel oben im Inhalt, FRow0 oben in den Zeilen
    for kind, eltern in (("Titel", "Inhalt"), ("FRow0", "Zeilen")):
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{kind}"), newParent=ref(f"{bp_pfad(bp)}:WidgetTree.{eltern}"), childIndex=0)
    antwort = reg("GetWidgets", widgetBlueprint=ref(bp_pfad(bp)))
    if isinstance(antwort, dict):
        antwort = antwort.get("widgets") or antwort.get("returnValue", {}).get("widgets") or []
    ist_var = {w.get("widgetName"): bool(w.get("bIsVariable")) for w in antwort}
    if not ist_var:
        raise RuntimeError(f"{TAG}: GetWidgets lieferte keine Liste: {str(reg('GetWidgets', widgetBlueprint=ref(bp_pfad(bp))))[:200]}")
    for n in alle_var:
        if not ist_var.get(n, False):                      # „Toggle“ schaltet um: bei schon gesetzten Variablen NICHT erneut rufen (Lauf 02:29 schaltete alle aus)
            reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)
    print(TAG, "Widget-Variablen gesetzt:", sum(1 for n in alle_var if not ist_var.get(n, False)), "von", len(alle_var))
    b = unreal.load_asset(bp)
    bt_dsl.ensure_vars(b, [("Code", "int", {"container": "ARRAY"}), ("CodeAlt", "int", {"container": "ARRAY"}), ("Reiter", "int", {}), ("GesichtAn", "bool", {}),
                           ("Lobby", unreal.load_asset(LOBBY).generated_class(), {}), ("Pod", unreal.load_asset("/Game/Ash/Core/BP_LobbyPod").generated_class(), {}),
                           ("Figur", unreal.load_asset(AC_PFAD).generated_class(), {}), ("Geaendert", "bool", {})])
    kompilieren(bp)
    print(TAG, "Designer:", len(baum(bp)), "Elemente")
    speichern()

# ---------------- Logik ----------------
VP = "Variables|WBP_AshCharacterPick|Get"
VD = "Variables|Default|"
STK = lambda expr: f'(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "{ST_ID}" :Key {expr})'
VIS = lambda v: f'(Utilities|Enum|LiteralenumESlateVisibility "{v}")'
AC = f"(Variables|Default|GetFigur)"
POD = f"(Variables|Default|GetPod)"
OK = lambda x: f'(Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName {x}) "None")'


def ZEILE(i):
    f = FELDER[i]
    fn = "FarbZeileVon" if ART[f] in FARB_ARTEN else "TeilZeileVon"
    return f'(Class|ACAshFigur|{fn} :self {AC} :Art "{ART[f]}" :Index (Class|ACAshFigur|CodeFeld :self {AC} :I {i}))'


F_POD = f"""(fn FensterPod ()
  ; eigener Lobby-Platz: Pod mit der eigenen Spieler-Kennung (BFL_OnlineSystem.GetPlayerUniqueID(Controller), Host = "demo"); Rückfall erster Pod
  (bind pods (Actor|GetAllActorsOfClass "{POD_C}"))
  (bind meine (Class|BFLOnlineSystem|GetPlayerUniqueID :Controller (Game|GetPlayerController 0)))
  (for p pods
    (if (Utilities|String|EqualExactly(String) (Class|BPLobbyPod|GetPlayerUniqueID :self p) meine)
      ({VD}SetPod p)
      (return)))
  (if (> (Utilities|Array|Length pods) 0)
    ({VD}SetPod (Utilities|Array|Get(acopy) pods 0))))"""

F_FIGUR = f"""(fn FensterFigur ()
  ; AC_AshFigur am Pod (ggf. zur Laufzeit anhängen) und mit den Pod-Bauteilen verbinden
  (if {OK(POD)}
    (bind ac (Utilities|Casting|CastToAC_AshFigur :Object (Actor|GetComponentbyClass :self {POD} :ComponentClass "{AC_C}")))
    (if (not {OK("ac")})
      (bind neu (Game|AddComponentbyClass :self {POD} :Class "{AC_C}"))
      (bind ac2 (Utilities|Casting|CastToAC_AshFigur :Object neu))
      ({VD}SetFigur ac2)
      (else
        ({VD}SetFigur ac)))
    (Class|ACAshFigur|FigurVerbinden :self {AC} :Body (Utilities|Casting|CastToSkeletalMeshComponent :Object (Class|BPLobbyPod|GetRetargetBody :self {POD})) :Face (Utilities|Casting|CastToSkeletalMeshComponent :Object (Class|BPLobbyPod|GetFaceComponent :self {POD})) :Hair (Utilities|Casting|CastToGroomComponent :Object (Class|BPLobbyPod|GetHairComponent :self {POD})) :Beard (Utilities|Casting|CastToGroomComponent :Object (Class|BPLobbyPod|GetBeardComponent :self {POD})) :Brows (Utilities|Casting|CastToGroomComponent :Object (Class|BPLobbyPod|GetEyebrowsComponent :self {POD}))))
  (return))"""

F_ANZEIGEN = f"""(fn FensterAnzeigen ()
  ; Namen je Zeile aus ST_AshUI: figv.<zeilenname klein>
  (if {OK(AC)}
    {" ".join(f'(Widget|SetText(Text) ({VP}FVal{i}) {STK(f"(Utilities|String|Append figv. (Utilities|String|ToLower (Utilities|String|ToString(Name) {ZEILE(i)})))")})' for i in range(18))}))"""
F_ANZEIGEN = F_ANZEIGEN.replace("Append figv. ", 'Append "figv." ')

F_ANWENDEN = f"""(fn FensterAnwenden ()
  (if {OK(AC)}
    (Class|ACAshFigur|FigurAnwenden :self {AC} :Code ({VD}GetCode))
    (Class|ACAshFigur|FigurSpeichern :self {AC}))
  ; u6.4: Done schreibt den Code in den UMPS-Spielstand SAV_Customization (u5_u6_06_spielstand.py), im Spiel liest FigurLaden ihn
  (CallFunction|FensterAnzeigen))"""

F_WECHSEL = f"""(fn FensterWechsel (Feld Art Richtung)
  ; ‹ › : Index im Feld mit Umlauf über die Zeilenzahl der Art
  ({VD}SetGeaendert true)
  (if {OK(AC)}
    (bind n (Class|ACAshFigur|AnzahlVon :self {AC} :Art Art))
    (if (> n 0)
      (bind i (Class|ACAshFigur|CodeFeld :self {AC} :I Feld))
      (bind j (+ i Richtung))
      (bind k (select (< j 0) (- n 1) (select (>= j n) 0 j)))
      (Utilities|Array|SetArrayElem :TargetArray ({VD}GetCode) :Index Feld :Item k :bSizeToFit true)
      (CallFunction|FensterAnwenden))))"""

F_REITER = f"""(fn FensterReiter (Index)
  ({VD}SetReiter Index)
  {" ".join(f'(if (== Index {k}) (Class|Text|SetColorandOpacity :self ({VP}Reiter{k}Text) :ColorAndOpacity "{sc("#F0CF7A")}") (else (Class|Text|SetColorandOpacity :self ({VP}Reiter{k}Text) :ColorAndOpacity "{sc("#8D887E")}")))' for k in range(3))}
  {" ".join(f'(Widget|SetVisibility ({VP}FRow{i}) (select (== Index {k}) {VIS("SelfHitTestInvisible")} {VIS("Collapsed")}))' for k, rows in enumerate(REITER) for i in rows)})"""

F_ZUFALL = f"""(fn FensterZufall ()
  ({VD}SetGeaendert true)
  (if {OK(AC)}
    (bind c (Class|ACAshFigur|FigurZufall :self {AC}))
    ({VD}SetCode c)
    (CallFunction|FensterAnwenden)))"""

F_GESICHT = f"""(fn FensterGesicht (An)
  ; Bühne (u6.6): eigene Kamera vor dem eigenen Pod – ganze Figur (420 cm, FOV 50, Figur links der Mitte) oder Gesicht (150 cm vor dem Kopfknochen, FOV 30);
  ; Werte aus dem alten Creator, relativ zum Pod. Erste Nutzung legt die Kamera an und merkt sich die alte Sicht (Lobby-CameraActor).
  ({VD}SetGesichtAn An)
  (Widget|SetText(Text) ({VP}KnopfGesichtText) (select An {STK('"fig.full"')} {STK('"fig.face"')}))
  (if {OK(POD)}
    (if (not {OK("(Variables|Default|GetKamera)")})
      ({VD}SetAlteSicht (Pawn|GetViewTarget :self (Game|GetPlayerController 0)))
      (bind k (Game|SpawnActorfromClass :Class "/Script/Engine.CameraActor" :SpawnTransform (Transformation|GetActorTransform {POD})))
      ({VD}SetKamera (Utilities|Casting|CastToCameraActor :Object k)))
    (bind p (Transformation|GetActorLocation {POD}))
    ; Blickrichtung = vom Pod zur Lobby-Kamera (die Pods zeigen mit „vorn“ von ihr weg); Höhe aus dem Pod, nicht aus der Kamera
    (bind d (Math|Vector|Normalize2D(Vector) (- (Transformation|GetActorLocation (Variables|Default|GetAlteSicht)) p) 0.0001))
    (bind kopf (Transformation|GetSocketLocation (Utilities|Casting|CastToSceneComponent :Object (Class|BPLobbyPod|GetRetargetBody :self {POD})) "head"))
    (bind mitte (+ p (Math|Vector|MakeVector 0.0 0.0 90.0)))
    (bind zielR (select An (+ kopf (Math|Vector|MakeVector 0.0 0.0 (- 0.0 15.0))) mitte))   ; Gesicht: Kopfknochen des Trägers liegt ~15 cm über dem MetaHuman-Gesicht (Bild 03:07)
    (bind dist (select An 150.0 420.0))
    (bind seit (select An 12.0 60.0))
    (bind dv (* d (Math|Vector|MakeVector dist dist dist)))             ; Vektor × Zahl als Vektor × Vektor (ein vector*float-Knoten fehlt der DSL)
    (bind ort0 (+ zielR dv))
    (bind r (Math|Vector|GetRightVector (Math|Rotator|FindLookatRotation ort0 zielR)))
    (bind ziel (+ zielR (* r (Math|Vector|MakeVector seit seit seit))))
    (bind ort (+ ziel dv))
    (Transformation|SetActorLocationAndRotation (Variables|Default|GetKamera) ort (Math|Rotator|FindLookatRotation ort ziel) false false)
    (Class|CameraComponent|SetFieldOfView :self (Class|CameraActor|GetCameraComponent :self (Variables|Default|GetKamera)) :FieldOfView (select An 30.0 50.0))
    (Game|Player|SetViewTargetwithBlend :self (Game|GetPlayerController 0) :NewViewTarget (Variables|Default|GetKamera) :BlendTime 0.6 :BlendFunc "VTBlend_Cubic" :BlendExp 2.0 :bLockOutgoing false)))"""

F_SCHLIESSEN = f"""(fn FensterSchliessen ()
  ; Sicht zurück auf die Lobby-Kamera, eigene Kamera weg, Band schließen
  (if {OK("(Variables|Default|GetKamera)")}
    (Game|Player|SetViewTargetwithBlend :self (Game|GetPlayerController 0) :NewViewTarget (Variables|Default|GetAlteSicht) :BlendTime 0.6 :BlendFunc "VTBlend_Cubic" :BlendExp 2.0 :bLockOutgoing false)
    (Actor|DestroyActor (Variables|Default|GetKamera)))
  (CallFunction|FensterLager :An true)
  (Widget|RemoveFromParent self))"""

F_FERTIG = f"""(fn FensterFertig ()
  ; u6.4: Senden über SERVER Set Customization Data und Save Customization, sobald S_PlayerCustomization das Feld AshFigurCode hat (STAND Frage 13)
  (CallFunction|FensterSchliessen))"""

F_ZURUECK = f"""(fn FensterZurueck ()
  ; Back/Esc: ohne Änderung sofort zu; mit Änderung Rückfrage „Discard changes?“ (Entwurf §1)
  (if ({VD}GetGeaendert)
    (Widget|SetVisibility ({VP}Frage) {VIS("Visible")})
    (else
      (CallFunction|FensterVerwerfen))))"""

F_VERWERFEN = f"""(fn FensterVerwerfen ()
  ; Stand beim Öffnen zurück auf die Figur, dann schließen
  ({VD}SetCode ({VD}GetCodeAlt))
  (CallFunction|FensterAnwenden)
  (CallFunction|FensterSchliessen))"""

LAGER_C = '"/Game/Ash/UI/Menus/WBP_AshLager.WBP_AshLager_C"'
F_LAGER = f"""(fn FensterLager (An)
  ; Lager-Band, „ESC Back“ (W_LobbyMenu.BackWidget) und die Pod-Schilder (Invite Widget, Player Info) während des Creators ausblenden (Mängel aa, ac)
  (bind lager (Widget|GetAllWidgetsOfClass {LAGER_C}))
  (for l lager
    (Widget|SetVisibility l (select An {VIS("SelfHitTestInvisible")} {VIS("Collapsed")})))
  (if {OK("(Variables|Default|GetLobby)")}
    (Widget|SetVisibility (Class|WLobbyMenu|GetBackWidget :self (Variables|Default|GetLobby)) (select An {VIS("SelfHitTestInvisible")} {VIS("Collapsed")})))
  (bind pods (Actor|GetAllActorsOfClass "{POD_C}"))
  (for p pods
    (Rendering|SetVisibility (Class|BPLobbyPod|GetInviteWidget :self p) An false)
    (Rendering|SetVisibility (Class|BPLobbyPod|GetPlayerInfo :self p) An false)))"""

F_KEY = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
    (:Back
      (if (Widget|IsVisible ({VP}Frage))
        (Widget|SetVisibility ({VP}Frage) {VIS("Collapsed")})
        (else
          (CallFunction|FensterZurueck)))
      (return (Widget|EventReply|Handled)))
    (:Accept (return (Widget|EventReply|Unhandled)))
    (:Invalid (return (Widget|EventReply|Unhandled)))))"""

EVENTS = []
for i in range(18):
    EVENTS.append((f"GetFPrev{i}", f"KlickPrev{i}", f'(CallFunction|FensterWechsel :Feld {i} :Art "{ART[FELDER[i]]}" :Richtung (- 0 1))'))
    EVENTS.append((f"GetFNext{i}", f"KlickNext{i}", f'(CallFunction|FensterWechsel :Feld {i} :Art "{ART[FELDER[i]]}" :Richtung 1)'))
for k in range(3):
    EVENTS.append((f"GetReiter{k}", f"KlickReiter{k}", f"(CallFunction|FensterReiter :Index {k})"))
EVENTS += [("GetKnopfZufall", "KlickZufall", "(CallFunction|FensterZufall)"), ("GetKnopfGesicht", "KlickGesicht", f"(CallFunction|FensterGesicht :An (not ({VD}GetGesichtAn)))"),
           ("GetKnopfFertig", "KlickFertig", "(CallFunction|FensterFertig)"), ("GetKnopfZurueck", "KlickZurueck", "(CallFunction|FensterZurueck)"),
           ("GetKnopfVerwerfen", "KlickVerwerfen", "(CallFunction|FensterVerwerfen)"), ("GetKnopfWeiter", "KlickWeiter", f'(Widget|SetVisibility ({VP}Frage) {VIS("Collapsed")})')]

EG = f"""(event UserInterface|EventConstruct
  ({VD}SetLobby (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass "{LOBBY}.W_LobbyMenu_C") 0))
  (CallFunction|FensterPod)
  (CallFunction|FensterFigur)
  (if {OK(AC)}
    ({VD}SetCodeAlt (Class|ACAshFigur|GetAshFigurCode :self {AC}))
    ({VD}SetCode (Class|ACAshFigur|GetAshFigurCode :self {AC})))
  (Widget|SetText(Text) ({VP}SpielerName) (Utilities|Text|ToText(String) (Class|BPLobbyPod|GetPlayerName :self {POD})))
  (CallFunction|FensterAnwenden)
  (CallFunction|HmNameSetzen)   ; Hauptmenü Aufgabe 8: Namensfeld füllen (Funktion in hm_aussehen.py, vorher anlegen)
  (CallFunction|FensterReiter :Index 0)
  (CallFunction|FensterGesicht :An false)
  (CallFunction|FensterLager :An false)
  ({VD}SetGeaendert false)
  {" ".join(f"(Button|Event|BindEventtoOnClicked :self ({VP}{g[3:]}))" for g, _, _ in EVENTS)}
  (Widget|SetKeyboardFocus self))

""" + "\n\n".join(f"(event Custom|{ev}\n  {code})" for _, ev, code in EVENTS)

if ABSCHNITT_U6 in ("logik", "alles"):
    b = unreal.load_asset(P_PICK)
    bt_dsl.ensure_vars(b, [("Kamera", unreal.CameraActor.static_class(), {}), ("AlteSicht", unreal.Actor.static_class(), {})])   # Bühne u6.6
    for g_alt in BT.list_graphs(b):                      # erst alle Fenster-Graphen UND den EventGraph leeren: ein kaputter Rest (Spawn ohne Transform, verwaiste
        if g_alt.get_name().startswith("Fenster") or g_alt.get_name() in ("EventGraph", "OnKeyDown"):   # Bind-Event-Knoten) lässt sonst jede Kompilierung scheitern
            leeren(g_alt)
    BT.compile_blueprint(b, True)
    for alt_g in ("PodFinden", "FigurHolen", "Anzeigen", "Anwenden", "Wechsel", "ReiterZeigen", "Zufall", "Gesicht", "Fertig", "Zurueck"):   # Namen vor 02:10 (Kollisionen)
        if alt_g in bt_dsl.graphs(b):
            BT.remove_function_graph(b, alt_g)
            print(TAG, "alter Graph entfernt:", alt_g)
    SKC, GRC = unreal.SkeletalMeshComponent.static_class(), unreal.GroomComponent.static_class()
    for name, params, code, muss in (
            ("FensterPod", [], F_POD, ("GetAllActorsOfClass", "SetPod")),
            ("FensterFigur", [], F_FIGUR, ("FigurVerbinden", "SetFigur")),
            ("FensterAnzeigen", [], F_ANZEIGEN, ("FVal17", "figv.")),
            ("FensterAnwenden", [], F_ANWENDEN, ("FigurAnwenden",)),
            ("FensterWechsel", [("Feld", "int"), ("Art", "name"), ("Richtung", "int")], F_WECHSEL, ("AnzahlVon", "SetArrayElem")),
            ("FensterReiter", [("Index", "int")], F_REITER, ("FRow15", "Reiter2Text")),
            ("FensterZufall", [], F_ZUFALL, ("FigurZufall",)),
            ("FensterGesicht", [("An", "bool")], F_GESICHT, ("fig.full", "SetViewTarget", "FindLook")),
            ("FensterLager", [("An", "bool")], F_LAGER, ("WBP_AshLager", "BackWidget", "InviteWidget")),
            ("FensterSchliessen", [], F_SCHLIESSEN, ("RemoveFromParent", "DestroyActor")),
            ("FensterVerwerfen", [], F_VERWERFEN, ("GetCodeAlt",)),
            ("FensterFertig", [], F_FERTIG, ("FensterSchliessen",)),
            ("FensterZurueck", [], F_ZURUECK, ("GetGeaendert",))):
        bt_dsl.write_fn(b, name, params, code, muss=muss)
        print(TAG, "Funktion", name)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    try:
        schreiben(eg, EG)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {g: ev for g, ev, _ in EVENTS})
    BT.compile_blueprint(b, True)
    _, n0 = bt_dsl.compile_errors(b.get_name())
    schreiben(graph_neu(b, "OnKeyDown"), F_KEY)
    kompilieren(P_PICK)
    unreal.get_default_object(b.generated_class()).set_editor_property("is_focusable", True)
    st_k = kompilieren(P_PICK)
    fehler, _ = bt_dsl.compile_errors(b.get_name(), 0)
    print(TAG, "EventGraph:", len(EVENTS), "Knopf-Ereignisse; Status", st_k, "| Kompilierfehler im Log:", fehler)
    meine.append(P_PICK)
    speichern()
print(TAG, "fertig", ABSCHNITT_U6)
