# Prüfung Interface Task 5 (Paket 13), Fenster Teil 2 – Phase A (eigenständige Widgets). Urteil: ASH-WINDOWS2 PASSED / FAILED (A).
# Aufruf (Editor offen, kein Play, Git Bash im Repo):  bash Tools/run_check.sh Tools/check_windows2.py ASH-WINDOWS2
# Phase A läuft mit 1 Spieler (stellt die Play-Einstellung selbst um und zurück; zählt nicht zur 2-Spieler-Kappe), Lumen aus/zurück,
# speichert nichts, wechselt die Karte nicht, keine Geometrie-Aufrufe aus Python. Die Widgets werden im Play erzeugt
# (WidgetBlueprintLibrary.create) und in den Viewport gehängt – die Verdrahtung im HUD ist Phase B (Datei hud-frei).
# Geprüft:
#   statisch: DefaultInput.ini AshSkills = K; WBP_AshSleepFade.SleepText Cormorant 29; ST_AshSpellInfo 1 bekannt + 5 unbekannt
#   Fertigkeiten: 6 Zeilen, Fertigkeiten gedimmt „kommt mit Paket 9“, Berufe mit Namen/Stufe aus AC_AshProfessions, Karte gefüllt
#   Abstimmung: ShowVote zeigt Kasten, Zeile je Spieler mit Status, Restzeit „noch 4x s“, Mauszeiger frei; HideVote schließt
#   Vision: Show(3 Fragmente, 9 s): schwarz am Anfang, Fragment 1 nach 2 s voll, nach Ablauf weg
#   Tod: WBP_AshDeathMenu (Kind UI_DeathMenu) blendet die ESRPG-Elemente aus, Bildschirm „GEFALLEN“, Knopf nach 3 s, Entsättigung
#        (PostProcess am Kameramanager) an, nach dem Schließen weg (kein Respawn im Test)
#   Am Boden: ohne AC_AshDowned nie sichtbar (auch nach ShowDowned nach 1 s wieder aus)
#   Setz-Hinweis: ohne Platzierung aus; SetInfo setzt Stapelzeile; Hammer-Menü: „gibt zurück: 8 Holz“, 4 Tastenzeilen
#   Kiste/Grab: Setup mit Grab + Restzeit, „Alles einlagern“/Tausch aus, „Alles nehmen“ da; Handel: „Albrecht · Händler“, 4 Tasten
#   Zauberbuch: 6 Zeilen, Heilung bekannt (volle Deckkraft), 5 unbekannt gedimmt, Karte „0,3“
#   HUD (Phase B Anfang): ke * AshTestVote / AshTestVision, DeathMenuWidgetClass = WBP_AshDeathMenu
#   Fix-Runde 1: Fertigkeiten über die Fenstertaste auf/zu, Zauberbuch in FrameInv/P1Right, Canvas-Teile, Hammer-Mausfelder,
#   kein „[Dorf]“; Entsättigung: nur Aufbau, die Bildwirkung ist NICHT geprüft
#   Log ohne neue Fehler aus den eigenen Widgets
import json
import os
import re
import unreal

TAG = "ASH-WINDOWS2"
LOG = max(("G:/Game/Ash/Saved/Logs/Ash.log", "G:/Game/Ash/Saved/Logs/Ash_2.log"), key=lambda f: os.path.getmtime(f) if os.path.exists(f) else 0)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon – erst beenden")
WIN = "/Game/Ash/UI/Windows"
MINE = ["WBP_AshSkillsWindow", "WBP_AshDialogueFrame", "WBP_AshVote", "WBP_AshVisionText", "WBP_AshDeathScreen", "WBP_AshDeathMenu",
        "WBP_AshDowned", "WBP_AshPlaceHint", "WBP_AshMalletMenu", "WBP_AshLootFrame", "WBP_AshTradeFrame", "WBP_AshSpellCard", "WBP_AshSpellList"]
CLS = {n: unreal.load_asset(f"{WIN}/{n}").generated_class() for n in MINE}
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
play_before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
CVARS = {"r.Lumen.DiffuseIndirect.Allow": "0", "r.Lumen.Reflections.Allow": "0"}
restore = [(n, unreal.SystemLibrary.get_console_variable_string_value(n)) for n in CVARS]
log_start = sum(1 for _ in open(LOG, encoding="utf-8", errors="replace"))
st = {"step": 0, "started": False, "done": False, "errs": [], "wait": 0.0, "w": {}}


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


def ok(cond, label, detail=""):
    print(f"{TAG} {'ok' if cond else 'NEIN'} {label} {detail}".rstrip())
    if not cond:
        err(f"{label} {detail}".strip())


# ---------- statisch ----------
ini = open("G:/Game/Ash/Config/DefaultInput.ini", encoding="utf-8").read()
ok('ActionName="AshSkills"' in ini and re.search(r'ActionName="AshSkills".*Key=K\)', ini) is not None, "DefaultInput.ini AshSkills = K")
from editor_toolset.toolsets.object import ObjectTools as OT
umg = unreal.UMGToolSet.get_default_object()
for w in umg.call_method("GetWidgets", (unreal.load_asset("/Game/Ash/UI/WBP_AshSleepFade"),)).widgets:
    if str(w.get_editor_property("widget_name")) == "SleepText":
        font = json.loads(OT.get_properties(w.get_editor_property("widget"), ["Font"]))["Font"]
        ok("Cormorant" in font["fontObject"]["refPath"] and font["size"] == 29, "WBP_AshSleepFade Schrift Cormorant 29", font["fontObject"]["refPath"])
SP = "/Game/Ash/Core/Localization/ST_AshSpellInfo.ST_AshSpellInfo"
ids = unreal.StringTableLibrary.get_table_entry_source_string(SP, "_ids").split(",")
known = [i for i in ids if unreal.StringTableLibrary.get_table_entry_source_string(SP, f"{i}.Known") == "true"]
ok(len(ids) == 6 and known == ["Heilung"], "ST_AshSpellInfo 1 bekannt + 5 unbekannt", f"{ids} bekannt {known}")
ok(unreal.StringTableLibrary.get_table_entry_source_string(SP, "Heilung.WorldMana") == "10", "Heilung: Welt-Mana = ESRPG-Manakosten 10")


# ---------- Zugriff im Play ----------
def world():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def pc():
    return unreal.GameplayStatics.get_player_controller(world(), 0)


def make(name):
    w = unreal.get_default_object(unreal.WidgetLibrary).call_method("Create", (world(), CLS[name], pc()))
    w.add_to_viewport(80)
    st["w"][name] = w
    return w


def get(name, var):
    return st["w"][name].get_editor_property(var)


def text(name, var):
    return str(get(name, var).get_text())


def vis(w):
    return str(w.get_visibility()).split(".")[-1].split(":")[0].replace(">", "")


def drop(name):
    w = st["w"].pop(name, None)
    if w:
        w.remove_from_parent()


def T(s):
    return unreal.Text(s)


# ---------- Schritte ----------
def s_skills():
    make("WBP_AshSkillsWindow")


def s_skills_check():
    n = "WBP_AshSkillsWindow"
    rows = [vis(get(n, f"RowBtn{i}")) for i in range(6)]
    ok(all(r == "VISIBLE" for r in rows), "Fertigkeiten: 6 Zeilen sichtbar", rows)
    ok([round(get(n, f"RowBtn{i}").get_render_opacity(), 2) for i in range(3)] == [0.5] * 3 and text(n, "Next0") == "kommt mit Paket 9",
       "Fertigkeiten: 3 Fertigkeiten gedimmt „kommt mit Paket 9“", text(n, "Next0"))
    prof = [text(n, f"Name{i}") for i in range(3, 6)]
    ok(all(p and not p.startswith("prof_") for p in prof), "Fertigkeiten: 3 Berufe mit Namen", prof)
    ok(text(n, "GroupText") == "BERUFE" and text(n, "CardTitle") == prof[0] and "von 10" in text(n, "CardLine"),
       "Fertigkeiten: Gruppenkopf + Karte des ersten Berufs", f"{text(n, 'CardTitle')} · {text(n, 'CardLine')}")
    ok(get(n, "Footer").get_children_count() >= 1, "Fertigkeiten: Fußzeile Esc Zurück")
    drop(n)


def s_vote():
    w = make("WBP_AshVote")
    now = unreal.GameplayStatics.get_game_state(world()).get_server_world_time_seconds()
    w.call_method("ShowVote", (T("Weiterziehen zum Fort?"), [T("Ja"), T("Nein")], now + 42.0, [0]))


def s_vote_check():
    n = "WBP_AshVote"
    w = st["w"][n]
    ok(vis(w) != "COLLAPSED" and text(n, "Question") == "Weiterziehen zum Fort?", "Abstimmung: Kasten mit Frage sichtbar", vis(w))
    ok(text(n, "Row0").endswith(" · dafür") and vis(get(n, "Row1")) == "COLLAPSED", "Abstimmung: Zeile je Spieler mit Status", text(n, "Row0"))
    ok(re.fullmatch(r"noch 4[0-2] s", text(n, "TimeText")) is not None, "Abstimmung: Restzeit", text(n, "TimeText"))
    ok(text(n, "BtnAText") == "Ja" and text(n, "BtnBText") == "Nein", "Abstimmung: zwei Knöpfe aus den Optionen")
    ok(pc().get_editor_property("show_mouse_cursor"), "Abstimmung: Mauszeiger frei")
    w.call_method("HideVote")
    ok(vis(w) == "COLLAPSED" and not pc().get_editor_property("show_mouse_cursor"), "Abstimmung: HideVote schließt, Mauszeiger wieder aus")
    drop(n)


def s_vision():
    make("WBP_AshVisionText").call_method("Show", ([T("Asche fällt wie Schnee."), T("Ein Siegel bricht."), T("Jemand ruft deinen Namen.")], 9.0))


def s_vision_early():
    n = "WBP_AshVisionText"
    ok(vis(st["w"][n]) != "COLLAPSED" and get(n, "Black").get_render_opacity() > 0.2, "Vision: schwarz eingeblendet am Anfang",
       round(get(n, "Black").get_render_opacity(), 2))


def s_vision_mid():
    n = "WBP_AshVisionText"
    ok(text(n, "Frag") == "Asche fällt wie Schnee." and get(n, "Frag").get_render_opacity() > 0.5, "Vision: Fragment 1 nach 2 s",
       f"{text(n, 'Frag')} {round(get(n, 'Frag').get_render_opacity(), 2)}")


def s_vision_end():
    n = "WBP_AshVisionText"
    ok(vis(st["w"][n]) == "COLLAPSED" and not get(n, "Playing"), "Vision: nach Ablauf weg")
    drop(n)


def pp_count():
    cm = unreal.GameplayStatics.get_player_camera_manager(world(), 0)
    return len([c for c in cm.get_components_by_class(unreal.PostProcessComponent) if unreal.SystemLibrary.is_valid(c)])


def s_death():
    st["pp_before"] = pp_count()
    make("WBP_AshDeathMenu")


def s_death_check():
    n = "WBP_AshDeathMenu"
    scr = get(n, "Screen")
    ok(scr is not None, "Tod: Ash-Bildschirm im Kind von UI_DeathMenu")
    if scr is None:
        return
    top = st["w"][n].get_editor_property("BtnRespawn")
    while top.get_parent() is not None and not isinstance(top.get_parent(), unreal.CanvasPanel):
        top = top.get_parent()
    ok(vis(top) == "COLLAPSED" or vis(st["w"][n]) == "COLLAPSED", "Tod: ESRPG-Elemente ausgeblendet, nicht klickbar (Knöpfe bleiben im Baum)",
       f"{top.get_name()} {vis(top)} / Menü {vis(st['w'][n])}")
    ok(str(scr.get_editor_property("Title").get_text()) == "GEFALLEN", "Tod: Titel GEFALLEN")
    ok(scr.get_editor_property("Below").get_render_opacity() > 0.9 and "Aufwachen" in str(scr.get_editor_property("WakeText").get_text()),
       "Tod: Knopf „Aufwachen“ nach 3 s", str(scr.get_editor_property("WakeText").get_text()))
    ok(re.fullmatch(r"in ([1-9]|10) s", str(scr.get_editor_property("CountText").get_text())) is not None, "Tod: Zähler",
       str(scr.get_editor_property("CountText").get_text()))
    ok("[" not in str(scr.get_editor_property("WakeLine").get_text()) and "[" not in str(scr.get_editor_property("WakeText").get_text()),
       "Tod: kein Platzhalter „[Dorf]“ im Aufwachtext", str(scr.get_editor_property("WakeLine").get_text()))
    ok(str(scr.get_editor_property("GraveLine").get_text()).startswith("Dein Grab liegt"), "Tod: Grabzeile mit Ort",
       str(scr.get_editor_property("GraveLine").get_text()))
    pp = scr.get_editor_property("PP")
    ok(pp is not None and pp.get_editor_property("unbound") and len(pp.get_editor_property("settings").get_editor_property("weighted_blendables").get_editor_property("array")) == 1,
       "Tod: Entsättigungs-Aufbau (PostProcess, Blendable) – Wirkung im Bild NICHT geprüft (gefallen.png farbig)")
    st["pp"] = pp
    scr.call_method("Cleanup")
    drop(n)
    scr.remove_from_parent()


def s_death_gone():
    pp = st.get("pp")
    bl = pp.get_editor_property("settings").get_editor_property("weighted_blendables").get_editor_property("array") if pp else []
    ok(pp_count() <= 1 and all(b.get_editor_property("weight") == 0.0 for b in bl), "Tod: Entsättigung nach dem Schließen weg (Gewicht 0, ein PostProcess)",
       f"PostProcess am Kameramanager vorher {st['pp_before']}, jetzt {pp_count()}, Gewichte {[round(b.get_editor_property('weight'), 2) for b in bl]}")


def s_downed():
    make("WBP_AshDowned").call_method("ShowDowned", (24.0, 0.4))


def s_downed_check():
    ok(vis(st["w"]["WBP_AshDowned"]) == "COLLAPSED", "Am Boden: ohne AC_AshDowned nie sichtbar")
    drop("WBP_AshDowned")


def s_build():
    make("WBP_AshPlaceHint")
    m = make("WBP_AshMalletMenu")
    m.call_method("SetTarget", (T("Holzfundament"), T("8 Holz")))


def s_build_check():
    h = st["w"]["WBP_AshPlaceHint"]
    ok(vis(h) == "COLLAPSED", "Setz-Hinweis: ohne Platzierung aus")
    h.call_method("SetInfo", (T("Holzfundament"), 5, False))
    ok(text("WBP_AshPlaceHint", "StackText") == "noch 5 im Stapel" and text("WBP_AshPlaceHint", "NameText") == "HOLZFUNDAMENT"
       and get("WBP_AshPlaceHint", "Keys").get_children_count() == 3, "Setz-Hinweis: Name, Stapel, 3 Tasten")
    ok(text("WBP_AshMalletMenu", "RefundText") == "gibt zurück: 8 Holz" and all(get("WBP_AshMalletMenu", f"Act{i}").get_children_count() == 1 for i in range(4)),
       "Hammer-Menü: Rückgabe + 4 Tastenzeilen", text("WBP_AshMalletMenu", "RefundText"))
    drop("WBP_AshPlaceHint")
    drop("WBP_AshMalletMenu")


def s_loot_trade():
    make("WBP_AshLootFrame").call_method("Setup", (T("Dein Grab · im Tal"), True, 600.0))
    make("WBP_AshTradeFrame").call_method("Setup", (T("Albrecht"), 120))


def s_loot_trade_check():
    n = "WBP_AshLootFrame"
    ok(text(n, "RightTitle") == "DEIN GRAB · IM TAL" and vis(get(n, "GraveHead")) != "COLLAPSED" and text(n, "RestText") == "zerfällt in 10 min",
       "Grab: Name, Kopfzeile, Restzeit", text(n, "RestText"))
    ok(vis(get(n, "BtnStoreAll")) == "COLLAPSED" and vis(get(n, "BtnSwap")) == "COLLAPSED" and vis(get(n, "BtnTakeAll")) == "VISIBLE",
       "Kiste: „Alles nehmen“ da, Einlagern/Tausch ohne ESRPG-Funktion aus")
    st["w"][n].call_method("Setup", (T("Truhe"), False, 0.0))
    ok(vis(get(n, "RestText")) == "COLLAPSED" and vis(get(n, "GraveHead")) == "COLLAPSED", "Truhe: ohne Restzeit und Grab-Kopfzeile")
    ok(text("WBP_AshTradeFrame", "NameText") == "Albrecht · Händler" and get("WBP_AshTradeFrame", "Footer").get_children_count() == 4,
       "Handel: Name · Rolle, 4 Tasten", text("WBP_AshTradeFrame", "NameText"))
    drop(n)
    drop("WBP_AshTradeFrame")


def s_spells():
    make("WBP_AshSpellList")


def s_spells_check():
    n = "WBP_AshSpellList"
    op = [round(get(n, f"Row{i}").get_render_opacity(), 2) for i in range(6)]
    names = [text(n, f"Name{i}") for i in range(6)]
    ok(op == [1.0] + [0.5] * 5 and names[0] == "Heilung" and names[1:] == ["unbekannt"] * 5, "Zauberbuch: 1 bekannt + 5 unbekannt gedimmt", f"{names} {op}")
    ok(text(n, "Group0") == "HEILEN UND SCHÜTZEN" and text(n, "Group1") == "ELEMENTAR" and text(n, "Group2") == "NATUR", "Zauberbuch: 3 Gruppen")
    card = get(n, "Card")
    ok(str(card.get_editor_property("VDraw").get_text()) == "0,3" and str(card.get_editor_property("NameText").get_text()) == "Heilung",
       "Zauberbuch: Karte „Zieht aus der Gegend: 0,3“")
    drop(n)


def s_frame():
    make("WBP_AshDialogueFrame").call_method("SetVote", (True,))


def s_frame_check():
    n = "WBP_AshDialogueFrame"
    ok(vis(get(n, "VoteTag")) != "COLLAPSED" and text(n, "VoteText") == "ABSTIMMUNG", "Dialograhmen: Etikett Abstimmung")
    drop(n)


def s_hud():
    # Phase B (Anfang): neue HUD-Funktionen über die Konsolen-Vorführungen
    hud = pc().get_hud().get_editor_property("HUD")
    hud.call_method("AshTestVoteRun")
    hud.call_method("AshTestVisionRun")
    st["hud"] = hud


def s_hud_check():
    hud = st["hud"]
    vote, vision = hud.get_editor_property("VoteWidget"), hud.get_editor_property("VisionWidget")
    ok(vote is not None and vis(vote) != "COLLAPSED" and str(vote.get_editor_property("Row0").get_text()).endswith("· dafür"),
       "HUD: ke * AshTestVote zeigt den Abstimmungskasten")
    ok(vision is not None and vision.get_editor_property("Playing"), "HUD: ke * AshTestVision spielt die Vision")
    cls = unreal.load_asset("/Game/Ash/UI/Windows/WBP_AshDeathMenu").generated_class()
    ok(pc().get_hud().get_editor_property("DeathMenuWidgetClass") == cls, "HUD: DeathMenuWidgetClass = WBP_AshDeathMenu")
    vote.call_method("HideVote")


def s_fix1():
    # Fix-Runde 1: Fertigkeiten über die Fenstertaste (AshOpenWindow = wie K), Zauberbuch im Inventar-Rahmen, Canvas-Teile
    hud = pc().get_hud().get_editor_property("HUD")
    st["hud"] = hud
    ok(all(hud.get_editor_property(v) is not None and hud.get_editor_property(v).get_parent() is not None for v in ("PlaceHint", "DownedWidget", "MalletWidget", "SkillsWidget")),
       "HUD-Leinwand: Setz-Hinweis, Am-Boden, Hammer-Kasten, Fertigkeiten-Fenster eingehängt")
    ok(vis(hud.get_editor_property("DownedWidget")) == "COLLAPSED" and vis(hud.get_editor_property("PlaceHint")) == "COLLAPSED",
       "HUD: Am-Boden und Setz-Hinweis ohne Quelle aus")
    hud.call_method("AshOpenWindow", ("Fertigkeiten",))


def s_fix1_open():
    hud = st["hud"]
    ow = hud.get_editor_property("OpenWindow")
    ok((ow.value if hasattr(ow, "value") else int(ow)) == 2 and vis(hud.get_editor_property("SkillsWidget")) == "VISIBLE",
       "K/Fenstertaste: Fertigkeiten offen (OpenWindow 2, Fenster sichtbar)", f"{ow} {vis(hud.get_editor_property('SkillsWidget'))}")
    hud.call_method("AshOpenWindow", ("Fertigkeiten",))


def s_fix1_close():
    hud = st["hud"]
    ow = hud.get_editor_property("OpenWindow")
    ok((ow.value if hasattr(ow, "value") else int(ow)) == 0 and vis(hud.get_editor_property("SkillsWidget")) == "COLLAPSED" and not hud.get_editor_property("AshWindowOpen"),
       "Fertigkeiten: zweiter Druck schließt", f"{ow}")
    ok(hud.get_editor_property("SpellList") is not None and hud.get_editor_property("FrameInv") is not None
       and hud.get_editor_property("SpellList").get_parent() == hud.get_editor_property("FrameInv").get_editor_property("P1Right"),
       "Zauberbuch: WBP_AshSpellList im Inventar-Rahmen, Reiter 2 (P1Right)")
    m = make("WBP_AshMalletMenu")


def s_fix1_mallet():
    m = st["w"]["WBP_AshMalletMenu"]
    labels = [str(m.get_editor_property(f"Act{i}").get_child_at(0).get_text()) for i in range(4)]
    ok(labels == ["Aufheben", "Zerstören", "Drehen", "Aufwerten"], "Hammer-Menü: Mausfelder wie ESRPG, keine eigenen Tasten", labels)
    drop("WBP_AshMalletMenu")


STEPS = [(5.0, s_skills), (6.0, s_skills_check), (6.2, s_vote), (6.6, s_vote_check), (6.8, s_vision), (7.3, s_vision_early),
         (8.9, s_vision_mid), (16.3, s_vision_end), (16.5, s_death), (20.3, s_death_check), (20.9, s_death_gone),
         (21.1, s_downed), (24.0, s_downed_check), (24.2, s_build), (24.6, s_build_check), (24.8, s_loot_trade), (25.2, s_loot_trade_check),
         (25.4, s_spells), (26.0, s_spells_check), (26.2, s_frame), (26.6, s_frame_check), (26.8, s_hud), (28.0, s_hud_check), (28.3, s_fix1), (30.0, s_fix1_open), (31.8, s_fix1_close), (32.6, s_fix1_mallet), (33.0, None)]


def scan_log():
    lines = open(LOG, encoding="utf-8", errors="replace").readlines()[log_start:]
    bad = [l.strip()[30:300] for l in lines if ("Warning" in l or "Error" in l) and any(m in l for m in MINE + ["M_AshDeathDesaturate", "ST_AshSpellInfo"])]
    print(f"{TAG} Log: {len(lines)} Zeilen, {len(bad)} Warnungen/Fehler aus den eigenen Widgets")
    for b in bad[:8]:
        err(f"Log: {b}")


def finish():
    if st["done"]:
        return
    st["done"] = True
    for n, v in restore:
        unreal.SystemLibrary.execute_console_command(None, f"{n} {v}")
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps(play_before)))
    print(f"{TAG} zurück: Lumen und Play-Einstellung {cfg.call_method('GetSectionPropertyValues', (*SEC, ['PlayNumberOfClients']))}")
    scan_log()
    print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])) + " (A)")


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
        if unreal.GameplayStatics.get_real_time_seconds(world()) < t:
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
les.editor_request_begin_play()
handle = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet (A, 1 Spieler, Lumen aus)")
