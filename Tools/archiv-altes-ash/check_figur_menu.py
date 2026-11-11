"""Play-Prüfung Figur-Erstellung im Hauptmenü (Plan Teil 1, Aufgabe 5). Lädt L_AshMainMenu, Play (1 Spieler), öffnet „Neues Spiel“ ->
WBP_AshCharacterPick mit acht Zeilen, prüft: Siegelbild aus, Sicht auf CamFigur, Vorschau-Figur (BP_AshPlayerCharacter) vorhanden,
Werte-Texte gefüllt; Zeile Haar ‹›: UI_MainMenu.HairTypeIndex ändert sich und die Vorschau-Figur trägt die neue Frisur; Zufall ändert
mindestens drei Felder; Gesicht-Knopf fährt die Kamera; Zurück schließt und zeigt das Siegelbild wieder. Danach Karte zurück (ungespeichert).
Aufruf: bash Tools/run_check.sh Tools/check_figur_menu.py ASH-FIGURMENU   (Editor offen, kein Play)
Letzte Zeile: ASH-FIGURMENU PASSED | FAILED (n Fehler)"""
import unreal

TAG = "ASH-FIGURMENU"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ED = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
KARTE = "/Game/Ash/World/Maps/L_AshMainMenu"
map_before = ED.get_editor_world().get_path_name().split(".")[0]
MAIN_CLS = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshMainMenu").generated_class()
st = {"t": 0.0, "i": 0, "errs": [], "main": None, "pick": None, "hair0": None, "wahl0": None}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def pc():
    return unreal.GameplayStatics.get_player_controller(world(), 0)


def text(tb):
    return str(tb.get_text())


def vorschau():
    return st["main"].get_editor_property("CharacterReference") if st["main"] else None


def groom(name):
    ch = vorschau()
    c = next((c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None) if ch else None
    g = c.get_editor_property("groom_asset") if c else None
    return g.get_name() if g else None


def s_open():
    ws = [w for w in unreal.WidgetLibrary.get_all_widgets_of_class(world(), MAIN_CLS, False) if w.is_in_viewport()]
    if not ws:
        err("WBP_AshMainMenu nicht im Viewport"); return
    st["main"] = ws[0]
    ws[0].call_method("MenuChosen", (unreal.Name("New"),))


def s_check_open():
    m = st["main"]
    p = m.get_editor_property("Pick") if m else None
    st["pick"] = p
    if p is None:
        err("Figurwahl nicht offen"); return
    band = m.get_editor_property("Band")
    if band.get_editor_property("Bg").get_visibility() != unreal.SlateVisibility.COLLAPSED:
        err("Siegelbild noch sichtbar")
    vt = pc().get_view_target()
    if not vt or vt.get_actor_label() != "CamFigur":
        err(f"Sicht nicht auf CamFigur, sondern {vt.get_actor_label() if vt else None}")
    ch = vorschau()
    if not ch or not ch.get_class().get_name().startswith("BP_AshPlayerCharacter"):
        err(f"Vorschau-Figur fehlt oder falsche Klasse: {ch.get_class().get_name() if ch else None}")
    # Diagnose: Bauteile der Vorschau-Figur und FigurAC
    if ch:
        print(f"{TAG} Vorschau-Bauteile mit Figur: {[(c.get_name(), c.get_class().get_name()) for c in ch.get_components_by_class(unreal.ActorComponent) if 'Figur' in c.get_name() or 'Figur' in c.get_class().get_name()]}")
        ac = next((c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshFigur"), None)
        gen = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur").generated_class()
        print(f"{TAG} Bauteil-Klasse: {ac.get_class().get_path_name() if ac else None} | Blueprint-Klasse: {gen.get_path_name()} | gleich: {ac.get_class() == gen if ac else None}")
        for prop in ("AshFigur", "MH_Face", "AshKleidung"):
            try:
                v = ch.get_editor_property(prop); print(f"{TAG} Eigenschaft {prop}: {v.get_name() if v else None}")
            except Exception as e:
                print(f"{TAG} Eigenschaft {prop} fehler {str(e)[:120]}")
        try:
            print(f"{TAG} AshFigurBauteil direkt: {ch.call_method('AshFigurBauteil')}")
        except Exception as e:
            print(f"{TAG} AshFigurBauteil fehler {e}")
        try:
            print(f"{TAG} Kodieren direkt: {ac.call_method('Kodieren', ([unreal.Name('Kopf_K1')] * 8,))}")
        except Exception as e:
            print(f"{TAG} Kodieren direkt fehler {e}")
        try:
            print(f"{TAG} FigurAC liefert: {p.call_method('FigurAC')} | Test: {p.call_method('FigurACTest')} | AC2: {p.call_method('FigurAC2')}")
        except Exception as e:
            print(f"{TAG} FigurAC fehler {e}")
    werte = [text(p.get_editor_property(f"FVal{i}")) for i in range(8)]
    if any(not v or v == "–" for v in werte):
        err(f"Werte-Texte unvollständig: {werte}")
    print(f"{TAG} Werte: {werte}")
    st["hair0"] = m.get_editor_property("HairTypeIndex")
    st["groom0"] = groom("MH_Hair")
    st["wahl0"] = [str(x) for x in p.get_editor_property("FigurWahl")]
    if not p.get_editor_property("Tile1").get_is_enabled() is False:
        err("Kachel Frau nicht gesperrt")


def s_next_hair():
    st["pick"].call_method("FigurWechsel", (2, 1))


def s_check_hair():
    m, p = st["main"], st["pick"]
    h = m.get_editor_property("HairTypeIndex")
    if h == st["hair0"]:
        err(f"HairTypeIndex unverändert ({h})")
    g = groom("MH_Hair")
    if g == st["groom0"]:
        err(f"Vorschau-Frisur unverändert ({g})")
    print(f"{TAG} Haar: Index {st['hair0']} -> {h}, Groom {st['groom0']} -> {g}, Wert {text(p.get_editor_property('FVal2'))}")
    if not p.get_editor_property("FigurGesichtAn"):
        err("Haar-Zeile hat nicht aufs Gesicht gezoomt")
    cam = pc().get_view_target()
    if cam and abs(cam.get_actor_location().z - 84.0) > 1.0:
        err(f"Kamera nicht am Gesicht (z {cam.get_actor_location().z:.0f})")


def s_zufall():
    st["pick"].call_method("FigurZufall")


def s_check_zufall():
    p = st["pick"]
    w = [str(x) for x in p.get_editor_property("FigurWahl")]
    diff = sum(1 for a, b in zip(w, st["wahl0"]) if a != b)
    if diff < 3:
        err(f"Zufall änderte nur {diff} Felder: {w}")
    print(f"{TAG} Zufall: {w}")


def s_reiter():
    # Reiter (27.10.): je Reiter genau seine Zeilen sichtbar, Kamera bei HAAR auf dem Gesicht
    p = st["pick"]
    reiter = [["G", 0, 1, 7, 11], [2, 3, 4, 5, 6], [8, 9, 15, 13, 16, 14, 17, 10, 12]]
    for k, zeilen in enumerate(reiter):
        p.call_method("FigurReiter", (k,))
        an = [z for z in ["G"] + list(range(18)) if p.get_editor_property(f"FRow{z}").get_visibility() != unreal.SlateVisibility.COLLAPSED]
        if sorted(map(str, an)) != sorted(map(str, zeilen)):
            err(f"Reiter {k}: sichtbar {an}, erwartet {zeilen}")
        if bool(p.get_editor_property("FigurGesichtAn")) != (k == 1):
            err(f"Reiter {k}: Gesichtskamera {p.get_editor_property('FigurGesichtAn')}")
    p.call_method("FigurReiter", (0,))
    print(f"{TAG} Reiter: drei Reiter geprüft")


def s_back():
    st["pick"].call_method("ClickBack")


def s_name():
    # Namensfeld (26.10.): FigurName kürzt auf 16 Zeichen und nimmt Leerzeichen weg; leer = Steam-Name; Anwenden gibt den Namen ans Bauteil
    p = st["pick"]
    feld = p.get_editor_property("NameFeld")
    feld.set_text(unreal.Text("  Ragnar Lodbrok von Ashfeld  "))
    r = p.call_method("FigurName")
    n = str(r[0] if isinstance(r, tuple) else r)
    if n != "Ragnar Lodbrok v":
        err(f"FigurName gekürzt: {n!r}, erwartet 'Ragnar Lodbrok v'")
    feld.set_text(unreal.Text(""))
    r = p.call_method("FigurName")
    leer = str(r[0] if isinstance(r, tuple) else r)
    if not leer:
        err("FigurName leer: Steam-Name fehlt")
    feld.set_text(unreal.Text("Ragnar"))
    p.call_method("FigurAnwenden")
    ch = st["main"].get_editor_property("CharacterReference")
    ac = next((c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("AC_AshFigur")), None)
    fn = str(ac.get_editor_property("FigurName")) if ac else None
    if fn != "Ragnar":
        err(f"Bauteil FigurName {fn!r}, erwartet 'Ragnar'")
    print(f"{TAG} Name: gekürzt {n!r}, leer -> {leer!r}, Bauteil {fn!r}")


def s_check_back():
    m = st["main"]
    if m.get_editor_property("SubOpen"):
        err("Zurück: Figurwahl noch offen")
    band = m.get_editor_property("Band")
    if band.get_editor_property("Bg").get_visibility() == unreal.SlateVisibility.COLLAPSED:
        err("Zurück: Siegelbild bleibt ausgeblendet")


STEPS = [(8.0, s_open), (11.0, s_check_open), (11.5, s_next_hair), (13.0, s_check_hair), (13.5, s_zufall), (15.0, s_check_zufall),
         (15.3, s_name), (15.5, s_reiter), (15.8, s_back), (16.8, s_check_back), (17.3, None)]


def tick(dt):
    if not les.is_in_play_in_editor() and st["i"] == 0:
        return
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            if ED.get_editor_world().get_path_name().split(".")[0] != map_before:
                les.load_level(map_before)
                print(f"{TAG} Karte zurück: {map_before}")
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    tt, fn = STEPS[st["i"]]
    if st["t"] < tt:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        import traceback
        err(f"Ausnahme in Schritt {st['i']}: {e} {traceback.format_exc()[-200:]}")


if ED.get_editor_world().get_path_name().split(".")[0] != KARTE:
    les.load_level(KARTE)
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
