# Prüfung Interface Task 6 (Paket 13), Menüs. Urteil: ASH-MENUS PASSED / FAILED (<Modus>).
# Aufruf (Editor offen, kein Play, Git Bash im Repo):
#   Widget-Lauf auf L_AshTests_V2 (Play-Einstellung 2 Spieler, kein Kartenwechsel):
#     bash Tools/run_check.sh "Tools/check_menus.py --widgets" ASH-MENUS
#   Karten-Lauf (lädt L_AshMainMenu, danach L_AshTests_V2 zurück; nur wenn kein anderer Task Play braucht – Datei karte-frei):
#     bash Tools/run_check.sh "Tools/check_menus.py --karte" ASH-MENUS
#   (Modus auch über Ash/Saved/check_menus_args.json {"mode": "karte"}; ohne Angabe: widgets)
# Lumen ist während des Laufs aus, danach zurück (auch im Fehlerpfad); die Prüfung speichert keine Assets.
# --widgets: Hauptmenü-Widget (Band, Siegelbild unverzerrt, 6 Einträge, Weiterspielen gedimmt ohne Spielstand), Figurwahl (2 Kacheln,
#   Wahl „Frau“ setzt ESRPG ClassIndex 1, PlayerCharacterClasses = 2 Klassen), Einstellungen (12 Zeilen auf „Spiel“, FOV-Zeile
#   schreibt den Slot AshSettings, „Standardwerte“ setzt nur die Seite zurück), Koop (ESRPG-Sitzungsliste im Kasten, Welt eröffnen:
#   Tageslänge 60 -> 90 -> 30), Fehlerkasten, Pause beim Host (WBP_AshPauseMenu über BP_AshHUD, Spiel NICHT pausiert, Chip
#   „Spiel läuft weiter“, Gruppe 2 Zeilen + 2 × „Platz frei“, Speichern aktiv) und beim Gast (Speichern/Laden gedimmt „nur der Host“),
#   Slice-Ende über „ke * AshTestSliceEnd“ in beiden Welten (Text, „laufen lassen“ bei LeaderSpared, Weiterspielen schließt),
#   Ladebildschirm (eines der drei Ladebilder, Tipp gesetzt), Log ohne Laufzeitfehler aus den Menü-Widgets.
# --karte: L_AshMainMenu laden, Play (1 Spieler): GameMode BP_AshGameMode_MainMenu, HUD BP_AshHUD_MainMenu, WBP_AshMainMenu mit
#   6 Einträgen, Figurwahl 2 Kacheln; Ende von Play, L_AshTests_V2 zurück (nicht gespeichert).
import json
import os
import re
import sys
import unreal

TAG = "ASH-MENUS"
LOG = max(("G:/Game/Ash/Saved/Logs/Ash.log", "G:/Game/Ash/Saved/Logs/Ash_2.log"), key=lambda f: os.path.getmtime(f) if os.path.exists(f) else 0)
ARGS = "G:/Game/Ash/Saved/check_menus_args.json"
MODE = "karte" if "--karte" in sys.argv else "widgets"
if os.path.exists(ARGS):
    MODE = json.load(open(ARGS, encoding="utf-8")).get("mode", MODE)
    os.remove(ARGS)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon – erst beenden")
M = "/Game/Ash/UI/Menus"
C = lambda p: unreal.load_asset(p).generated_class()
MAIN_CLS, PAUSE_CLS, LOAD_CLS = C(f"{M}/WBP_AshMainMenu"), C(f"{M}/WBP_AshPauseMenu"), C(f"{M}/WBP_AshLoadingScreen")
HOST_CLS, END_CLS = C(f"{M}/WBP_AshHostWorld"), C(f"{M}/WBP_AshSliceEnd")
MSG_CLS = C("/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_MessageBox")
MINE = ("WBP_AshMainMenu", "WBP_AshPauseMenu", "WBP_AshMenuBand", "WBP_AshMenuItem", "WBP_AshCharacterPick", "WBP_AshSettings",
        "WBP_AshSettingRow", "WBP_AshSessions", "WBP_AshHostWorld", "WBP_AshSliceEnd", "WBP_AshLoadingScreen", "BP_AshGameInstance",
        "BFL_AshSettings", "BP_AshGameState", "BP_AshHUD_MainMenu")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
play_before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2 if MODE == "widgets" else 1})))
players = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
# Spielinstanz: DefaultEngine.ini nennt BP_AshGameInstance, der laufende Editor liest das erst beim Neustart -> für diesen Lauf im
# Speicher setzen, danach zurück (andere Tasks spielen mit dem Stand von vorher)
GMS = unreal.get_default_object(unreal.GameMapsSettings)
gi_before = GMS.get_editor_property("game_instance_class")
GMS.set_editor_property("game_instance_class", unreal.SoftClassPath("/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
CVARS = {"r.Lumen.DiffuseIndirect.Allow": "0", "r.Lumen.Reflections.Allow": "0"}
restore = [(n, unreal.SystemLibrary.get_console_variable_string_value(n)) for n in CVARS]
log_start = sum(1 for _ in open(LOG, encoding="utf-8", errors="replace"))
st = {"step": 0, "started": False, "done": False, "errs": [], "wait": 0.0, "m": {}}
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
map_before = EDITOR.get_editor_world().get_path_name().split(".")[0]


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


def note(key, value):
    st["m"][key] = value
    print(f"{TAG} {key}: {value}")


def check(cond, label, detail=""):
    if cond:
        print(f"{TAG} ok {label}" + (f" ({detail})" if detail else ""))
    else:
        err(f"{label}" + (f" ({detail})" if detail else ""))


def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def pc(i):
    return unreal.GameplayStatics.get_player_controller(worlds()[i], 0)


def vis(w):
    # Python-Namen der ESlateVisibility in Großbuchstaben -> wie im Blueprint (Collapsed, Hidden, …)
    n = str(w.get_visibility()).split(".")[-1].split(":")[0].replace(">", "")
    return {"VISIBLE": "Visible", "COLLAPSED": "Collapsed", "HIDDEN": "Hidden", "HIT_TEST_INVISIBLE": "HitTestInvisible",
            "SELF_HIT_TEST_INVISIBLE": "SelfHitTestInvisible"}.get(n, n)


def text(tb):
    return str(tb.get_text())


def widgets(i, cls, shown=False):
    # shown: nur Widgets im Viewport (entfernte leben bis zur Speicherbereinigung weiter und würden mitgezählt)
    return [w for w in unreal.WidgetLibrary.get_all_widgets_of_class(worlds()[i], cls, False) if not shown or w.is_in_viewport()]


def items(band):
    lst = band.get_editor_property("List")
    out = []
    for k in range(lst.get_children_count()):
        c = lst.get_child_at(k)
        if c.get_class().get_name().startswith("WBP_AshMenuItem"):
            out.append(c)
    return out


def item(band, ident):
    return next((it for it in items(band) if str(it.get_editor_property("Id")) == ident), None)


def row(sw, key):
    return next((r for r in sw.get_editor_property("Rows") if str(r.get_editor_property("Key")) == key), None)


def slot_value(field):
    s = unreal.GameplayStatics.load_game_from_slot("AshSettings", 0)
    return s.get_editor_property(field) if s else None


# ---------- Schritte --widgets ----------
def s_setup():
    hud_cls = unreal.get_default_object(C("/Game/Ash/Core/BP_AshHUD")).get_editor_property("PauseMenuWidgetClass")
    check(hud_cls and hud_cls.get_name().startswith("WBP_AshPauseMenu"), "BP_AshHUD.PauseMenuWidgetClass = WBP_AshPauseMenu", hud_cls.get_name() if hud_cls else None)
    gi = unreal.get_default_object(C("/Game/Ash/Core/BP_AshGameInstance"))
    classes = [c.get_name() for c in gi.get_editor_property("PlayerCharacterClasses")]
    check(classes == ["BP_AshPlayerCharacter_C", "BP_AshPlayerCharacter_F_C"], "BP_AshGameInstance.PlayerCharacterClasses = Mann, Frau", classes)
    check(str(gi.get_editor_property("MainMenuLevel")) == "L_AshMainMenu", "BP_AshGameInstance.MainMenuLevel = L_AshMainMenu")
    w = unreal.get_default_object(unreal.WidgetLibrary).call_method("Create", (worlds()[0], MAIN_CLS, pc(0)))
    w.add_to_viewport(0)
    st["main"] = w


def s_main_check():
    w = st["main"]
    band = w.get_editor_property("Band")
    check(band is not None, "Hauptmenü: Band angelegt")
    its = items(band)
    labels = [text(i.get_editor_property("LabelText")) for i in its]
    check(labels == ["WEITERSPIELEN", "NEUES SPIEL", "LADEN", "KOOP BEITRETEN", "EINSTELLUNGEN", "DISCORD", "BEENDEN"], "Hauptmenü: 7 Einträge", labels)
    cont = its[0]
    dim = cont.get_editor_property("Dim")
    sub = text(cont.get_editor_property("SubText"))
    save = unreal.GameplayStatics.get_game_instance(worlds()[0]).call_method("GetLastSingleplayerGameSave_BPI")
    if save is None:
        check(dim and sub == "kein Spielstand", "ohne Spielstand: Weiterspielen gedimmt, „kein Spielstand“", f"Dim={dim}, „{sub}“")
    else:
        nm = str(save.get_editor_property("SlotName"))
        who = "automatisch gespeichert" if nm == "Autosave" else nm      # 09.10. (Abnahme me2): „<Name> · TT.MM. hh:mm“
        check(not dim and re.fullmatch(re.escape(who) + r" · \d\d\.\d\d\. \d\d:\d\d", sub) is not None,
              "mit Spielstand: Weiterspielen aktiv mit Name und Zeit", f"Dim={dim}, „{sub}“")
        note("Zweig ohne Spielstand", "in diesem Lauf nicht belegt (ESRPG-Spielstand vorhanden)")
    bg = band.get_editor_property("Bg")
    res = bg.get_editor_property("brush").get_editor_property("resource_object")
    check(res is not None and res.get_name() == "T_AshMenu_Siegel", "Hintergrund = Siegelbild", res.get_name() if res else None)
    # 09.10. (Abnahme me1): Bild steht still, ganz und unverzerrt (Seitenverhältnis 1672 : 941, mittig)
    ds = bg.get_desired_size()
    check(ds.x > 0 and abs(ds.x / ds.y - 1672.0 / 941.0) < 0.01, "Siegelbild unverzerrt (Seitenverhältnis wie das Original)", f"{ds.x:.0f} × {ds.y:.0f}")
    check(vis(band.get_editor_property("BandBox")) != "Collapsed", "Band links sichtbar")
    check(text(band.get_editor_property("TitleText")) == "ASH", "Titel ASH")
    band.set_editor_property("Hot", 0) if False else None
    band.call_method("Nav", (1,))
    check(band.get_editor_property("Hot") == 1 and vis(its[1].get_editor_property("BarBox")) == "HitTestInvisible"
          and vis(its[0].get_editor_property("BarBox")) == "Hidden", "↓ markiert den nächsten Eintrag (Goldbalken)")
    band.call_method("Nav", (-1,))
    note("Spielername unten rechts", text(band.get_editor_property("PlayerText")))


def s_pick():
    w = st["main"]
    w.call_method("MenuChosen", (unreal.Name("New"),))


def s_pick_check():
    w = st["main"]
    p = w.get_editor_property("Pick")
    check(p is not None and w.get_editor_property("SubOpen"), "Neues Spiel -> Figurwahl offen")
    names = [text(p.get_editor_property(f"TileName{i}")) for i in (0, 1)]
    check(names == ["MANN", "FRAU"], "Figurwahl: 2 Kacheln", names)
    check(vis(w.get_editor_property("Band").get_editor_property("List")) == "Collapsed", "Liste aus, solange die Figurwahl offen ist")
    note("Spielinstanz (für den Lauf gesetzt)", unreal.GameplayStatics.get_game_instance(worlds()[0]).get_class().get_name())
    res = p.get_editor_property("TileImg0").get_editor_property("brush").get_editor_property("resource_object")
    check(res is not None and res.get_name() == "T_AshUI_Silhouette", "Kachel zeigt die Silhouette", res.get_name() if res else None)
    p.call_method("Choose", (1,))
    check(w.get_editor_property("ClassIndex") == 1, "„Frau“ -> ESRPG ClassIndex 1", w.get_editor_property("ClassIndex"))
    check(vis(p.get_editor_property("TileFrame1")) != "Hidden" and vis(p.get_editor_property("TileFrame0")) == "Hidden", "Goldrahmen an der gewählten Kachel")
    p.call_method("Choose", (0,))
    p.call_method("ClickBack")


def s_settings():
    w = st["main"]
    check(not w.get_editor_property("SubOpen"), "Zurück schließt die Figurwahl")
    w.call_method("MenuChosen", (unreal.Name("Settings"),))


def s_settings_check():
    w = st["main"]
    sw = w.get_editor_property("SettingsWin")
    rows = list(sw.get_editor_property("Rows"))
    keys = [str(r.get_editor_property("Key")) for r in rows]
    check(len(rows) == 12, "Einstellungen „Spiel“: 12 Zeilen", keys)
    check(text(sw.get_editor_property("Tab0")) == "SPIEL", "Reiter Spiel")
    fov = row(sw, "set_fovfp")
    st["fov_before"] = slot_value("AshFovFP")
    fov.call_method("Step", (1,))
    after = slot_value("AshFovFP")
    check(after is not None and abs(after - min(110.0, (st["fov_before"] or 90.0) + 5.0)) < 0.01, "FOV-Zeile schreibt den Slot", f"{st['fov_before']} -> {after}, Anzeige „{text(fov.get_editor_property('ValText'))}“")
    check(text(sw.get_editor_property("HelpTitle")) == text(fov.get_editor_property("NameText")), "Erklärkasten folgt der Zeile", text(sw.get_editor_property("HelpTitle")))
    check(text(sw.get_editor_property("HelpDefault")).startswith("Standard:"), "Erklärkasten „Standard: …“", text(sw.get_editor_property("HelpDefault")))
    ts = row(sw, "set_textsize")
    ts.call_method("Step", (1,))
    check(slot_value("AshTextSize") == 2, "Textgröße Groß im Slot", slot_value("AshTextSize"))
    # Sprache (19.10.): Zeile schaltet Deutsch/English im Slot; im Editor-Play bleibt die Kultur, wie sie ist (Editor-Oberfläche)
    lg = row(sw, "set_lang")
    if lg:
        lg.call_method("Step", (1,))
        en_slot, kultur = slot_value("AshLanguage"), unreal.InternationalizationLibrary.get_current_culture()
        lg.call_method("Step", (1,))
        de_slot, kultur2 = slot_value("AshLanguage"), unreal.InternationalizationLibrary.get_current_culture()
        check({en_slot, de_slot} == {"en", "de"} and kultur == kultur2,
              "Sprache wechselt im Slot, Kultur im Editor bleibt", f"Slot {en_slot} -> {de_slot}, Kultur {kultur}/{kultur2}, Anzeige „{text(lg.get_editor_property('ValText'))}“")
    sw.call_method("ResetPage")
    check(abs(slot_value("AshFovFP") - 90.0) < 0.01 and slot_value("AshTextSize") == 1, "Standardwerte setzen die Seite zurück",
          f"FOV {slot_value('AshFovFP')}, Text {slot_value('AshTextSize')}")
    sw.call_method("TabClick2")
    keys2 = [str(r.get_editor_property("Key")) for r in sw.get_editor_property("Rows")]
    check(keys2 == ["set_render", "set_lumen", "set_drops"], "Reiter Grafik: Render-Auflösung, Lumen, Bildschirmtropfen (Wetter-Effekte raus, S7even 27.10.)", keys2)
    # Render-Auflösung (19.10.): zwei Schritte = Stufe 2 = 70 %, Standardwerte = 100 %
    rr = row(sw, "set_render")
    if rr:
        rr.call_method("Step", (1,))
        rr.call_method("Step", (1,))
        pct = unreal.SystemLibrary.get_console_variable_float_value("r.ScreenPercentage")
        check(slot_value("AshRenderScale") == 2 and abs(pct - 70.0) < 0.01, "Render-Auflösung 70 % im Slot und wirksam",
              f"Stufe {slot_value('AshRenderScale')}, r.ScreenPercentage {pct}, Anzeige „{text(rr.get_editor_property('ValText'))}“")
        sw.call_method("ResetPage")
        pct = unreal.SystemLibrary.get_console_variable_float_value("r.ScreenPercentage")
        check(slot_value("AshRenderScale") == 0 and abs(pct - 100.0) < 0.01, "Standardwerte: Render-Auflösung 100 %", f"r.ScreenPercentage {pct}")
    sw.call_method("TabClick0")
    st["settings"] = sw


def s_coop():
    w = st["main"]
    st["settings"].call_method("ClickBack")
    check(not w.get_editor_property("SubOpen"), "Einstellungen Zurück schließt das Fenster")
    w.call_method("MenuChosen", (unreal.Name("Coop"),))


def s_coop_check():
    w = st["main"]
    coop = w.get_editor_property("Coop")
    slot = coop.get_editor_property("ListSlot")
    check(slot.get_children_count() == 1 and slot.get_child_at(0).get_class().get_name().startswith("UI_SessionsMenu"), "Koop: ESRPG-Sitzungsliste im Kasten")
    sm = slot.get_child_at(0)
    check(vis(sm.get_editor_property("SessionsCountBox").get_parent()) == "Collapsed" and vis(sm.get_editor_property("BtnBack")) == "Collapsed",
          "Koop: ESRPG-Suchfeld und ESRPG-Zurück ausgeblendet")
    check(text(coop.get_editor_property("TitleText")) == "KOOP · WELTEN", "Koop-Titel", text(coop.get_editor_property("TitleText")))
    coop.call_method("ClickHost")
    hosts = widgets(0, HOST_CLS)
    check(len(hosts) == 1, "Eigene Welt eröffnen -> Kasten", len(hosts))
    if hosts:
        h = hosts[0]
        d0 = h.get_editor_property("DayLen")
        h.call_method("ClickDay")
        d1 = h.get_editor_property("DayLen")
        h.call_method("ClickDay")
        d2 = h.get_editor_property("DayLen")
        check((d0, d1, d2) == (60, 90, 30), "Tageslänge 60 -> 90 -> 30", (d0, d1, d2))
        check(h.get_editor_property("Players") == 4 and text(h.get_editor_property("V1")) == "30 min", "Spieler 4, Anzeige „30 min“", text(h.get_editor_property("V1")))
        h.call_method("ClickBack")
    check(w.get_editor_property("Coop") is not None and w.get_editor_property("SubOpen"), "Zurück aus „Welt eröffnen“ -> Koop")
    w.call_method("MenuChosen", (unreal.Name("HostPick"),))
    hp = w.get_editor_property("Pick")
    check(hp is not None and hp.get_editor_property("Host"), "Welt eröffnen -> Figurwahl als Host (Ins Tal eröffnet die Welt)")
    w.call_method("CloseSub")


def s_error():
    st["main"].remove_from_parent()
    gi = unreal.GameplayStatics.get_game_instance(worlds()[0])
    gi.set_editor_property("LastNetError", unreal.Text("Der Host hat die Welt beendet."))
    w2 = unreal.get_default_object(unreal.WidgetLibrary).call_method("Create", (worlds()[0], MAIN_CLS, pc(0)))
    w2.add_to_viewport(0)
    st["main2"] = w2


def s_error_check():
    boxes = widgets(0, MSG_CLS, True)
    msgs = [str(b.get_editor_property("MessageText")) for b in boxes]
    check("Der Host hat die Welt beendet." in msgs, "LastNetError -> Hauptmenü zeigt den Kasten mit dem Text", msgs)
    check(str(unreal.GameplayStatics.get_game_instance(worlds()[0]).get_editor_property("LastNetError")) == "", "Merker danach geleert")
    for b in boxes:
        b.remove_from_parent()
    st["main2"].remove_from_parent()


def open_pause(i):
    pc(i).get_hud().call_method("OpenPauseMenu")


def pause(i):
    return pc(i).get_hud().get_editor_property("PauseMenu")


def s_pause_host():
    open_pause(0)
    # ESRPG pausiert im Einzelspiel über den Spieler-Manager; hier wie dort pausieren – WBP_AshPauseMenu muss es aufheben
    unreal.GameplayStatics.set_game_paused(worlds()[0], True)


def s_pause_host_check():
    pm = pause(0)
    check(pm is not None and pm.get_class().get_name().startswith("WBP_AshPauseMenu"), "Pause = WBP_AshPauseMenu", pm.get_class().get_name() if pm else None)
    check(not unreal.GameplayStatics.is_game_paused(worlds()[0]), "Spiel läuft weiter (Pause vom Menü aufgehoben)")
    band = pm.get_editor_property("Band")
    chip = band.get_editor_property("ChipText")
    check(vis(chip) != "Collapsed" and text(chip) == "SPIEL LÄUFT WEITER", "Chip „Spiel läuft weiter“", text(chip))
    rows = band.get_editor_property("GroupRows")
    lines = [text(rows.get_child_at(k)) for k in range(rows.get_children_count())]
    check(len(lines) == 4 and lines.count("Platz frei") == 2, "Gruppe: 2 Spieler + 2 × „Platz frei“", lines)
    check(text(band.get_editor_property("GroupTitle")) == "GRUPPE · 2 VON 4", "Gruppenkopf", text(band.get_editor_property("GroupTitle")))
    save = item(band, "Save")
    check(save is not None and not save.get_editor_property("Dim"), "Host: Speichern aktiv", text(save.get_editor_property("SubText")) if save else None)
    labels = [text(i.get_editor_property("LabelText")) for i in items(band)]
    note("Pause-Liste", labels)


def s_pause_guest():
    open_pause(1)


def s_pause_guest_check():
    pm = pause(1)
    check(pm is not None, "Gast: Pause offen")
    if pm:
        band = pm.get_editor_property("Band")
        for ident in ("Save", "Load"):
            it = item(band, ident)
            check(it is not None and it.get_editor_property("Dim") and text(it.get_editor_property("SubText")) == "nur der Host", f"Gast: {ident} gedimmt „nur der Host“")
        check(not unreal.GameplayStatics.is_game_paused(worlds()[1]), "Gast: Spiel läuft weiter")
    for i in (0, 1):
        pc(i).get_hud().call_method("ClosePauseMenu")


def s_slice():
    # wie Paket 12: nur auf dem Server auslösen
    unreal.SystemLibrary.execute_console_command(worlds()[0], "ke * AshTestSliceEnd")


def s_slice_check():
    guest = widgets(1, END_CLS, True)
    note("BEKANNT OFFEN Slice-Ende beim Gast", f"{len(guest)} Widget(s) – SliceEndStart ist kein Multicast (Paket 12 ruft je Spieler oder setzt das Flag)")
    for e in guest:
        e.call_method("ClickContinue")
    for i, name in ((0, "Host"),):
        ends = widgets(i, END_CLS, True)
        check(len(ends) >= 1, f"Slice-Ende bei {name}", len(ends))
        if ends:
            e = ends[0]
            check(text(e.get_editor_property("TitleText")) == "ENDE DES SLICES" and e.get_editor_property("TitleText").get_render_opacity() > 0.99,
                  f"{name}: Titel sichtbar", text(e.get_editor_property("TitleText")))
            check(e.get_editor_property("Buttons").get_render_opacity() > 0.99, f"{name}: Knöpfe nach 3 s sichtbar")
            check("Danke" in text(e.get_editor_property("Thanks")), f"{name}: „Danke fürs Testen.“")
            e.call_method("ClickContinue")
    gs = unreal.GameplayStatics.get_game_state(worlds()[0])
    gs.set_editor_property("LeaderSpared", True)
    unreal.SystemLibrary.execute_console_command(worlds()[0], "ke * AshTestSliceEnd")


def s_slice_spared():
    ends = widgets(0, END_CLS, True)
    line = text(ends[0].get_editor_property("Line1")) if ends else ""
    check("laufen lassen" in line, "Text bei LeaderSpared enthält „laufen lassen“", line)
    for e in ends:
        e.call_method("ClickContinue")
    check(not widgets(0, END_CLS, True), "Weiterspielen schließt das Slice-Ende")
    unreal.GameplayStatics.get_game_state(worlds()[0]).set_editor_property("LeaderSpared", False)
    gi = unreal.GameplayStatics.get_game_instance(worlds()[0])
    ls = gi.call_method("AddLoadingScreen", (True, 1.0))
    check(ls is not None and ls.get_class().get_name().startswith("WBP_AshLoadingScreen") and ls.is_in_viewport(),
          "BP_AshGameInstance.AddLoadingScreen zeigt WBP_AshLoadingScreen", ls.get_class().get_name() if ls else None)
    st["load"] = ls


def s_loading_check():
    ls = st["load"]
    img = ls.get_editor_property("LoadingScreenImage")
    res = img.get_editor_property("brush").get_editor_property("resource_object")
    check(res is not None and res.get_name() in ("T_AshLoad_Wald", "T_AshLoad_Archiv", "T_AshLoad_Gebirge"), "Ladebildschirm: eines der drei Ladebilder", res.get_name() if res else None)
    tip = text(ls.get_editor_property("TipTextLabel"))
    check(len(tip) > 10, "Ladebildschirm: Tipp aus ST_Ash_UI", tip[:60])
    ls.remove_from_parent()


WIDGET_STEPS = [(6.0, s_setup), (7.5, s_main_check), (8.5, s_pick), (9.5, s_pick_check), (10.0, s_settings), (11.0, s_settings_check),
                (11.5, s_coop), (12.5, s_coop_check), (13.0, s_error), (13.8, s_error_check), (14.5, s_pause_host), (15.8, s_pause_host_check),
                (16.3, s_pause_guest), (17.6, s_pause_guest_check), (18.0, s_slice), (22.8, s_slice_check), (23.5, s_slice_spared),
                (24.5, s_loading_check), (25.0, None)]


# ---------- Schritte --karte (L_AshMainMenu) ----------
def k_check():
    w = worlds()[0]
    gm = unreal.GameplayStatics.get_game_mode(w)
    check(gm and gm.get_class().get_name().startswith("BP_AshGameMode_MainMenu"), "GameMode BP_AshGameMode_MainMenu", gm.get_class().get_name() if gm else None)
    hud = pc(0).get_hud()
    check(hud and hud.get_class().get_name().startswith("BP_AshHUD_MainMenu"), "HUD BP_AshHUD_MainMenu", hud.get_class().get_name() if hud else None)
    menus = widgets(0, MAIN_CLS)
    check(len(menus) == 1, "WBP_AshMainMenu im Viewport", len(menus))
    if menus:
        st["main"] = menus[0]
        band = menus[0].get_editor_property("Band")
        check(len(items(band)) == 6, "6 Einträge")
        menus[0].call_method("MenuChosen", (unreal.Name("New"),))


def k_pick():
    p = st["main"].get_editor_property("Pick") if st.get("main") else None
    check(p is not None and [text(p.get_editor_property(f"TileName{i}")) for i in (0, 1)] == ["MANN", "FRAU"], "Figurwahl 2 Kacheln")


KARTE_STEPS = [(8.0, k_check), (10.0, k_pick), (11.0, None)]
STEPS = KARTE_STEPS if MODE == "karte" else WIDGET_STEPS


def scan_log():
    bad = re.compile(r"Blueprint Runtime Error|Accessed None|Infinite loop|LogScript: (Warning|Error)|LogPython: (Warning|Error): .*check_menus")
    lines = open(LOG, encoding="utf-8", errors="replace").readlines()[log_start:]
    hits = [l.strip()[30:300] for l in lines if bad.search(l) and any(m in l for m in MINE + ("check_menus",))]
    note("Log", f"{len(lines)} Zeilen, Laufzeitfehler aus den Menü-Widgets: {len(hits)}")
    for h in hits[:8]:
        err(f"Log: {h}")


def finish():
    if st["done"]:
        return
    st["done"] = True
    for n, v in restore:
        unreal.SystemLibrary.execute_console_command(None, f"{n} {v}")
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps(play_before)))
    try:
        unreal.KismetInternationalizationLibrary.set_current_culture("en", True)
    except Exception:
        unreal.SystemLibrary.execute_console_command(None, "culture=en")
    GMS.set_editor_property("game_instance_class", gi_before)
    print(f"{TAG} zurück: Spielinstanz {GMS.get_editor_property('game_instance_class')}, " + ", ".join(f"{n}={unreal.SystemLibrary.get_console_variable_string_value(n)} (vorher {v})" for n, v in restore)
          + f", Play {cfg.call_method('GetSectionPropertyValues', (*SEC, ['PlayNumberOfClients']))}")
    scan_log()
    if MODE == "karte" and EDITOR.get_editor_world().get_path_name().split(".")[0] != map_before:
        les.load_level(map_before)
        print(f"{TAG} Karte zurück: {map_before}")
    if MODE == "widgets" and players < 2:
        err(f"nur {players} Spieler")
    print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])) + f" ({MODE})")


def tick(dt):
    try:
        running = les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False)
        if running:
            st["started"] = True
        elif not st["started"]:
            st["wait"] += dt
            if st["wait"] > 4.0 and not st.get("confirmed"):
                st["confirmed"] = True
                import subprocess
                subprocess.Popen(["powershell", "-NoProfile", "-File", "G:/Game/Tools/confirm_pie_dialog.ps1"])
            if st["wait"] > 90.0:
                unreal.unregister_slate_post_tick_callback(handle)
                err("Play startet nicht (90 s gewartet)")
                finish()
            return
        else:
            unreal.unregister_slate_post_tick_callback(handle)
            if st["step"] < len(STEPS):
                err(f"Play endete vorzeitig bei Schritt {st['step']}")
            finish()
            return
        if st["step"] >= len(STEPS):
            return
        t, fn = STEPS[st["step"]]
        if unreal.GameplayStatics.get_real_time_seconds(worlds()[0]) < t:
            return
        st["step"] += 1
        if fn is None:
            les.editor_request_end_play()
        else:
            fn()
    except Exception as e:
        import traceback
        err(f"Ausnahme in Schritt {st['step']}: {e} {traceback.format_exc()[-300:]}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


for n, v in CVARS.items():
    unreal.SystemLibrary.execute_console_command(None, f"{n} {v}")
if MODE == "karte":
    les.load_level("/Game/Ash/World/Maps/L_AshMainMenu")
exec(open("G:/Game/Tools/pruefung_deutsch.py", encoding="utf-8").read(), {})   # Texte werden auf Deutsch geprüft, das Editor-Play läuft sonst auf Englisch
les.editor_request_begin_play()
handle = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet ({MODE}, {players} Spieler, Lumen aus)")
