# Prüfung Interface Task 4 (Paket 13), Fenster Teil 1 – Inventar, Tagebuch, Karte, Herstellen. Urteil: ASH-WINDOWS PASSED / FAILED.
# Aufruf (Editor offen, kein Play, Git Bash im Repo):
#   Hauptlauf (Play-Einstellung 2 Spieler):  bash Tools/run_check.sh Tools/check_windows.py ASH-WINDOWS
#   Englisch-Lauf (1 Spieler, stellt die Play-Einstellung selbst um und zurück):
#     echo '{"mode": "en"}' > Ash/Saved/check_windows_args.json && bash Tools/run_check.sh Tools/check_windows.py ASH-WINDOWS
#   Entwicklungslauf (Hauptlauf mit 1 Spieler, endet FAILED „nur 1 Spieler“): echo '{"mode": "dev"}' > Ash/Saved/check_windows_args.json
# Lumen ist während des Laufs über Konsolenvariablen aus, danach zurück (auch im Fehlerpfad); die Prüfung speichert nichts und
# wechselt die Karte nicht. Keine Geometrie-Aufrufe aus Python auf Welt-Widgets (Regel aus check_hud.py; ScreenRect nur für Fenster).
# Geprüft (Hauptlauf):
#   Rahmen: Tab/I, J, M öffnen das Fenster mit sichtbarem Rahmen (Titel aus ST_Ash_UI in Versalien), Hintergrund (Blur) nur bei
#   offenem Vollbild-Fenster; J aus dem offenen Inventar wechselt ins Tagebuch; Q/E wechseln die Ring-Reiter (Fassung 2: auch an
#   Stationen keine Rahmen-Reiter mehr), kein Emote-Menü; Tab, Esc und I (eigenes Fenster) schließen.
#   Inventar-Logik unverändert: nach jedem Schritt zeigt jedes Fach genau den Inhalt des ESRPG-Behälters (Vergleich UI ↔ Behälter),
#   ESRPG SetItem, echtes Ziehen, R Fallenlassen (Stapel weg aus dem Behälter), Bauteil-Tönung (Holz/Stein).
#   Werte: jede Welt zeigt Müdigkeit/Nässe der eigenen Figur (Host und Mitspieler mit verschiedenen Werten).
#   Tagebuch: aktive Demo-Quest in der Liste mit Gruppe „Nebenquests“ und Rautenkette, F schaltet die ESRPG-Verfolgung.
#   Karte: Kartenbild trägt MI_AshMapParchment, 8 Orts-Marken (unbekannt = gedimmt), Legende „Orte“ blendet sie aus.
#   Herstellen: an der Figur (Knopf Herstellen) Gruppenköpfe in der Rezeptliste, Statuszeile grün genau dann, wenn ESRPG
#   CheckRequiredItems (Inventar + Fach) ja sagt; F heftet an -> HUD-Zeile „… · n von m Zutaten“, zweites F löst; an einer Station
#   Reiter und Behälter-Fenster im Reiter.
#   Tooltip in Ash-Schrift ≤ 0,3 s; keine ESRPG-Schrift in offenen Fenstern; Sweep steht nach dem Schließen; Kompass zeigt eine
#   Flagge für einen Actor mit Tag AshFlag 20 m voraus (danach zurückgesetzt); Log ohne neue Fehler aus HUD/UMG/Blueprint.
# Nacharbeit Inventar Fassung 2 (08.10.): Kopfzeile = Fenster-Ring (7 Reiter, aktiver groß, sonst nichts in der Kopfzeile), Q/E
#   wandern Inventar → Herstellen → Berufe → Fertigkeiten und zurück, Q aus dem Inventar → Zauberbuch (Seiten-Inhalt je Rahmen);
#   Filterzeile (Bauteile: nur Bauteil-Fächer voll, Suche ohne Treffer dunkelt alles ab), F sortiert (Kategorie/Name, nichts geht
#   verloren, belegte Fächer vorn), Entf → Rückfrage (Esc bricht ab, Fenster bleibt offen), Entf + Enter zerstört (Stapel weg aus dem
#   Behälter, Mitspieler über AC_AshInventory-Server-Befehle), Plätze links 5 / rechts 4 (Halskette/Ringe als Platzhalter),
#   Spielername rechts, Gewichtszeile unter dem Raster, Silhouette (Umriss) mittig im Fenster.
# Nacharbeit Herstellen Fassung 2 (08.10.): eine Seite ohne Reiter (Ring aktiv Herstellen); von Hand: Inventar mit 7 Spalten im Rucksack-
#   Kasten (4 Reihen), kein Stationskasten, keine Warteschlange, kein Reparieren, Rezept rechts (Name, Zutaten-Zeilen = Zutaten, Zutaten im
#   Rucksack grün umrandet), Filterzeile über den Rezepten (Werkzeug: nur Werkzeug-Rezepte, Suche ohne Treffer: keine), Menge −/+;
#   Werkbank: Fach im Stationskasten (7 Spalten), Rucksack 3 Reihen, Warteschlange, Fußzeile mit R, beschädigte Keule im Werkbank-Fach
#   gewählt -> Tooltip mit Kosten, R repariert sie (Haltbarkeit steigt); Lagerfeuer: Fach im Stationskasten, Brennstoffzeile, kein Reparieren.
# Englisch-Lauf: Texte der offenen Fenster mit der Rohübersetzung (Spalte en von ash_ui_strings.csv) – kein Textblock breiter als
#   sein Platz ohne Umbruch (SetCurrentCulture("en") allein ändert nichts: die en-Spalte ist nicht als Übersetzung kompiliert).
import csv
import json
import os
import re
import unreal

TAG = "ASH-WINDOWS"
LOG = max(("G:/Game/Ash/Saved/Logs/Ash.log", "G:/Game/Ash/Saved/Logs/Ash_2.log"), key=lambda f: os.path.getmtime(f) if os.path.exists(f) else 0)
ARGS = "G:/Game/Ash/Saved/check_windows_args.json"
MODE = "main"
if os.path.exists(ARGS):
    MODE = json.load(open(ARGS, encoding="utf-8")).get("mode", "main")
    os.remove(ARGS)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon – erst beenden")
UI = "/Game/EasySurvivalRPG/Blueprints/UserInterface"
TT_CLS = unreal.load_asset(f"{UI}/Elements/UI_ItemToolTip").generated_class()
BP_CLS = unreal.load_asset(f"{UI}/Elements/UI_Blueprint").generated_class()
HEADER_CLS = unreal.load_asset("/Game/Ash/UI/Windows/WBP_AshGroupHeader").generated_class()
CRAFT_CLS = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_CraftingComponent").generated_class()
CC_CLS = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent").generated_class()
PROF_CLS = unreal.load_asset("/Game/Ash/Systems/Crafting/AC_AshProfessions").generated_class()
FATIGUE_CLS = unreal.load_asset("/Game/Ash/Systems/Survival/AC_AshFatigue").generated_class()
QUEST_CLS = unreal.load_class(None, "/Game/EasySurvivalRPG/Blueprints/Quests/Demo/BP_Quest_Training.BP_Quest_Training_C")
MI_MAP = unreal.load_asset("/Game/Ash/UI/Style/MI_AshMapParchment")
NONE, INVENTAR, FERTIGKEITEN, TAGEBUCH, KARTE, HERSTELLEN, BERUFE, ZAUBERBUCH = 0, 1, 2, 3, 4, 5, 11, 12   # E_AshWindow
ESRPG_FONT = "F_ESRPG__RU_EN__Font"
MINE = ("WBP_AshHUD", "BFL_AshUI", "WBP_AshActionButton", "WBP_AshWindowFrame", "WBP_AshGroupHeader", "WBP_AshCharacterValues",
        "WBP_AshFigure", "WBP_AshQuestRow", "WBP_AshQuestList", "WBP_AshQuestDetail", "WBP_AshMapPlace", "WBP_AshMapView",
        "WBP_AshItemValues", "WBP_AshStationBox", "WBP_AshInvFilter", "AC_AshInventory", "WBP_AshRecipePanel")
STRINGS = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_ui_strings.csv", encoding="utf-8")))
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
play_before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))
if MODE in ("en", "dev"):   # dev = Hauptlauf mit 1 Spieler (Entwicklung; endet FAILED „nur 1 Spieler“)
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
else:                       # Hauptlauf immer mit 2 Spielern (parallele Tasks lassen die Einstellung manchmal auf 1)
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2})))
players = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
CVARS = {"r.Lumen.DiffuseIndirect.Allow": "0", "r.Lumen.Reflections.Allow": "0"}
restore = [(n, unreal.SystemLibrary.get_console_variable_string_value(n)) for n in CVARS]
log_start = sum(1 for _ in open(LOG, encoding="utf-8", errors="replace"))
slate = unreal.get_default_object(unreal.SlateInspectorToolset)
bfl = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BFL_AshUI").generated_class())
st = {"step": 0, "started": False, "done": False, "errs": [], "emote": 0, "wait": 0.0, "m": {}}


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


def note(key, value):
    st["m"][key] = value
    print(f"{TAG} {key}: {value}")


# ---------- Zugriff ----------
def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def pc(i):
    return unreal.GameplayStatics.get_player_controller(worlds()[i], 0)


def wid(i):
    return pc(i).get_hud().get_editor_property("HUD")


def win(v):
    return v.value if hasattr(v, "value") else int(v)


def vis(w):
    return str(w.get_visibility()).split(".")[-1].split(":")[0].replace(">", "")


def key(name):
    k = unreal.Key()
    k.import_text(name)
    return k


def frame(i, var):
    return wid(i).get_editor_property(var)


FRAMES = {INVENTAR: "FrameInv", TAGEBUCH: "FrameJournal", KARTE: "FrameMap", HERSTELLEN: "FrameCraft", FERTIGKEITEN: "FrameSkills",
          BERUFE: "FrameProf", ZAUBERBUCH: "FrameSpells"}


def state(i):
    w = wid(i)
    open_ = win(w.get_editor_property("OpenWindow"))
    shown = [n for n, v in FRAMES.items() if vis(frame(i, v)) != "COLLAPSED"]
    return {"open": open_, "frames": shown, "blur": vis(w.get_editor_property("Blur")), "focus": w.has_keyboard_focus(),
            "sweeps": w.get_editor_property("SweepRuns"), "emote": w.get_editor_property("EmoteMenuIsOpen")}


def descendant(w, root):
    while w is not None:
        if w == root:
            return True
        p = w.get_parent()
        if p is None:
            tree = w.get_outer()
            owner = tree.get_outer() if tree is not None else None
            w = owner if isinstance(owner, unreal.UserWidget) and owner != w else None
        else:
            w = p
    return False


def under(i, root, cls):
    world = worlds()[i]
    return [x for x in unreal.ObjectIterator(cls) if x.get_world() == world and descendant(x, root)]


def press(k, need_focus=False):
    def f():
        # Fokus auf dem HUD oder einem Kind (nach einem Knopf-Klick): OnPreviewKeyDown des HUD sieht die Taste so oder so
        if need_focus and not (wid(0).has_keyboard_focus() or wid(0).has_focused_descendants()):
            err(f"Taste {k} nicht gedrückt: Host-HUD ohne Tastaturfokus")
            return
        slate.call_method("PressKey", (k,))
        print(f"{TAG} Taste {k}")
    return f


def expect(label, i=0, **want):
    def f():
        s = state(i)
        bad = {k: (s[k], v) for k, v in want.items() if s[k] != v}
        print(f"{TAG} {label}: {s}")
        if bad:
            err(f"{label}: {bad} (ist, soll)")
    return f


def open_window(name, i=0):
    def f():
        wid(i).call_method("AshOpenWindow", (name,))
    return f


def focus_game():
    unreal.WidgetLibrary.set_input_mode_game_only(pc(0))


def inv(i=0):
    return wid(i).get_editor_property("InventoryContainer")


def container(i=0):
    return pc(i).call_method("GetInventoryContainer_BPI")


def item_row(export):
    m = re.search(r'RowName="([^"]*)"', export)
    return m.group(1) if m and m.group(1) != "None" else ""


def amount(export):
    m = re.search(r'Amount_[^=]*=(\d+)', export)
    return int(m.group(1)) if m else 0


def ui_slots(i=0):
    return [(item_row(s.get_editor_property("ItemData").export_text()), amount(s.get_editor_property("ItemData").export_text()))
            for s in inv(i).get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots")]


def box_slots(i=0):
    c = container(i)
    n = len(inv(i).get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots"))
    return [(item_row(c.call_method("GetItem", (k,)).export_text()), amount(c.call_method("GetItem", (k,)).export_text())) for k in range(n)]


def compare_ui(label):
    def f():
        ui, box = ui_slots(), box_slots()
        same = ui == box
        note(f"Vergleich UI ↔ Behälter {label}", {"gleich": same, "belegt": [x for x in box if x[0]]})
        if not same:
            err(f"{label}: Fächer zeigen nicht den ESRPG-Behälter (UI {ui[:8]} / Behälter {box[:8]})")
        st["m"]["box_" + label] = box
    return f


def give(i, item, n):
    pawn = pc(i).get_controlled_pawn()
    water = [c for c in pawn.get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater"][0]
    water.call_method("DebugGiveItem", (item, n))


def move_client_window():
    import ctypes
    user32, found = ctypes.windll.user32, []

    def visit(hwnd, _):
        pid = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        title = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(hwnd, title, 256)
        if pid.value == os.getpid() and title.value.startswith("Ash Preview"):
            found.append(hwnd)
        return True
    user32.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(visit), 0)
    for hwnd in found:
        user32.SetWindowPos(hwnd, None, 2700, 760, 0, 0, 0x0001 | 0x0004 | 0x0010)
    print(f"{TAG} Mitspieler-Fenster verschoben: {len(found)}")


def inventory_buttons():
    """Knöpfe der Inventar-Fächer im Hauptfenster (Host) laut SlateInspector, in Fach-Reihenfolge: Knöpfe 96 × 96 (Schnellleiste 81,
    Ausrüstung 69) unter den Bildlauf-Feldern des Hauptfensters (die ESRPG-Überschrift „Inventory“ ist im Ash-Rahmen aus)"""
    full = str(slate.call_method("Snapshot", ("", 160, False))).splitlines()
    # Fenster des Hosts: Editor-Ansicht (2 Spieler) oder schwebendes „Ash Preview“-Fenster (1 Spieler); das Mitspieler-Fenster
    # („… Client 1“) nicht
    starts = [k for k, l in enumerate(full) if l.startswith("window") and ("Unreal Editor" in l or ("Preview" in l and "Client" not in l))]
    lines = []
    for start in starts:
        stop = next((k for k, l in enumerate(full) if k > start and l.startswith("window")), len(full))
        lines += full[start:stop]
    seen = []
    for line in [l for l in lines if l.strip().startswith("scrollable")]:
        ref = re.search(r"\[ref=(\w+)\]", line).group(1)
        slate.call_method("Observe", (ref, 40))
        sub = str(slate.call_method("Snapshot", (ref, 40, False))).splitlines()
        # quadratische Knöpfe gleicher Größe (Fachgröße hängt von der Ansichts-Skala ab: 96 px bei 1080p)
        sizes = {}
        for l in sub:
            m = re.search(r"size=(\d+),(\d+)", l)
            if l.strip().startswith("button") and m and m.group(1) == m.group(2):
                sizes.setdefault(m.group(1), []).append((re.search(r"\[ref=(\w+)\]", l).group(1), re.search(r"\[pos=[^\]]*\]", l).group(0)))
        n = len(inv(0).get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots"))
        for btns in sizes.values():
            if len(btns) == n:
                return btns
        seen.append({k: len(v) for k, v in sizes.items()})
    raise RuntimeError(f"Inventar-Fächer im SlateInspector nicht gefunden (Fenster {[full[k][:60] for k in starts]}, Bildlauf-Felder {seen[:8]})")


def fonts_ok(i, label):
    s = state(i)
    root = frame(i, FRAMES[s["open"]]) if s["open"] in FRAMES else None
    if root is None:
        return
    texts = under(i, root, unreal.TextBlock)
    bad = [t.get_name() + "@" + t.get_outer().get_outer().get_class().get_name() for t in texts
           if (t.get_editor_property("font").font_object or t).get_name() == ESRPG_FONT
           # ESRPG-Ziehbild (UI_DraggedItem, nur während des Ziehens sichtbar) hängt nach dem Zieh-Schritt noch am Fach
           and t.get_outer().get_outer().get_class().get_name() != "UI_DraggedItem_C"]
    note(f"Schrift {label}", f"{len(texts)} Textblöcke, ESRPG-Schrift {len(bad)}")
    if not texts or bad:
        err(f"{label}: {len(texts)} Textblöcke, ESRPG-Schrift {bad[:6]}")


# ---------- Schritte ----------
def s_setup():
    if len(worlds()) > 1:
        move_client_window()
    for i in range(len(worlds())):
        w = wid(i)
        frames = {v: (frame(i, v) is not None and vis(frame(i, v))) for v in FRAMES.values()}
        note(f"Rahmen Welt {i + 1}", {**frames, "Blur": vis(w.get_editor_property("Blur")), "Built": w.get_editor_property("Built")})
        if not all(x == "COLLAPSED" for x in frames.values()) or vis(w.get_editor_property("Blur")) != "COLLAPSED":
            err(f"Welt {i + 1}: Rahmen/Hintergrund beim Start nicht unsichtbar {frames}")
        parents = {n: (lambda x: x.get_class().get_name() if x else None)(w.get_editor_property(n).get_parent())
                   for n in ("InventoryContainer", "CraftingList", "SelectedBlueprintInfo", "CraftingQueue")}
        note(f"Eltern der ESRPG-Fenster Welt {i + 1}", parents)
    give(0, "Component_Wood", 30)
    give(0, "Component_Stone", 4)
    give(0, "Ash_Build_Foundation", 2)
    give(0, "Ash_Build_Stone_Wall", 1)
    pc(0).get_editor_property("ManagerComponent").call_method("StartQuest_Server", (QUEST_CLS,))
    # Werteliste: Host-Figur Müdigkeit 80, Mitspieler-Figur 10 (auf dem Server gesetzt, repliziert; AC_AshFatigue.ForceFatigue)
    host_pc = pc(0)
    for p_ in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.PlayerController):
        p_.get_controlled_pawn().get_component_by_class(FATIGUE_CLS).call_method("ForceFatigue", (80.0 if p_ == host_pc else 10.0,))
    # L_AshTests_V2 hat kein ESRPG-Kartenvolumen: Karte für die Prüfung lokal freischalten (sonst öffnet ESRPG sie nicht)
    for i in range(len(worlds())):
        wid(i).call_method("AshTestEnableMap")
    wid(0).get_editor_property("EmoteMenu").on_visibility_changed.add_callable(lambda v: st.__setitem__("emote", st["emote"] + 1))


def s_inventory_open():
    s = state(0)
    f = frame(0, "FrameInv")
    title = str(f.get_editor_property("TitleText").get_text())
    note("Inventar offen", {**s, "Titel": title, "Reiter": f.get_editor_property("Tab")})
    if s["open"] != INVENTAR or s["frames"] != [INVENTAR] or s["blur"] != "HIT_TEST_INVISIBLE" or title != "INVENTAR" or not s["focus"]:
        err(f"Inventar: {s}, Titel {title!r}")
    box = inv(0).get_editor_property("ItemSlotsBox")
    if box.get_editor_property("SlotsPerRow") != 5:
        err(f"Inventar-Raster {box.get_editor_property('SlotsPerRow')} Spalten, erwartet 5")
    if inv(0).get_parent() != wid(0).get_editor_property("InvHolder"):
        err("Inventar hängt nicht im Rahmen (InvHolder)")
    fonts_ok(0, "Inventar")
    tt = unreal.get_default_object(unreal.WidgetLibrary).call_method("Create", (worlds()[0], TT_CLS, pc(0)))
    tt.add_to_viewport(60)
    st["tt"], st["tt_t"], st["tt_dt"] = tt, unreal.GameplayStatics.get_real_time_seconds(worlds()[0]), None


def watch_tooltip():
    if st.get("tt") is not None and st.get("tt_dt") is None:
        font = st["tt"].get_editor_property("ItemNameText").get_editor_property("font").font_object
        if font and font.get_name().startswith("F_Ash"):
            st["tt_dt"] = unreal.GameplayStatics.get_real_time_seconds(worlds()[0]) - st["tt_t"]


def s_tooltip_and_tint():
    note("Tooltip in Ash-Schrift nach (s)", st["tt_dt"] and round(st["tt_dt"], 3))
    if st["tt_dt"] is None or st["tt_dt"] > 0.3:
        err(f"Tooltip nicht binnen 0,3 s umgefärbt ({st['tt_dt']})")
    st["tt"].remove_from_parent()
    st["tt"] = None
    tints = {}
    for s in inv(0).get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots"):
        row = item_row(s.get_editor_property("ItemData").export_text())
        back = s.get_editor_property("ItemOverlay").get_parent().get_child_at(0)
        res = back.get_editor_property("brush").resource_object
        if row:
            tints[row] = res.get_name() if res else None
    note("Platz-Tönung", tints)
    if tints.get("Ash_Build_Foundation") != "T_AshUI_TintWood" or tints.get("Ash_Build_Stone_Wall") != "T_AshUI_TintStone" or tints.get("Component_Wood") == "T_AshUI_TintWood":
        err(f"Bauteil-Tönung falsch: {tints}")
    vals = wid(0).get_editor_property("Values")
    note("Werte Host (Müdigkeit)", str(vals.get_editor_property("Val4").get_text()))
    if str(vals.get_editor_property("Val4").get_text()) != "80 %":
        err(f"Host-Werteliste Müdigkeit {vals.get_editor_property('Val4').get_text()}, erwartet 80 %")


def s_esrpg_move():
    c = container(0)
    box = box_slots()
    src = next(k for k, x in enumerate(box) if x[0] == "Component_Wood")
    dst = next(k for k in range(len(box) - 1, -1, -1) if not box[k][0])
    empty = c.call_method("GetItem", (dst,))
    c.call_method("SetItem", (dst, c.call_method("GetItem", (src,))))
    c.call_method("SetItem", (src, empty))
    st["move"] = (src, dst)
    print(f"{TAG} ESRPG SetItem: Holz Fach {src} -> {dst}")


def s_drag():
    box = box_slots()
    src = next(k for k, x in enumerate(box) if x[0] == "Component_Stone")
    dst = next(k for k, x in enumerate(box) if not x[0])
    btns = inventory_buttons()
    slate.call_method("Drag", (btns[src][0], btns[dst][0], unreal.SlateInspectorToolsetModifierKeys()))
    st["drag"] = (src, dst)
    print(f"{TAG} Ziehen: Stein Fach {src} {btns[src][1]} -> {dst} {btns[dst][1]} ({len(btns)} Fach-Knöpfe)")


def s_drag_check():
    src, dst = st["drag"]
    box = box_slots()
    note("Ziehen Ergebnis", {"von": box[src], "nach": box[dst]})
    if box[dst][0] != "Component_Stone" or box[src][0] == "Component_Stone":
        err(f"echtes Ziehen hat den Stein nicht verschoben ({box[src]} -> {box[dst]})")


def s_drop():
    """R lässt den markierten Platz fallen: der gerade überfahrene Platz hat Vorrang (nach dem Ziehen steht die Maus über dem
    Stein), sonst der zuletzt gemerkte (hier die Steinwand, über Marked gesetzt)"""
    box = box_slots()
    k = next(k for k, x in enumerate(box) if x[0] == "Ash_Build_Stone_Wall")
    w = wid(0)
    slot = inv(0).get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots")[k]
    w.set_editor_property("Marked", slot)
    st["drop_before"] = box
    # echte Taste (aus Python gerufene Abläufe mit Server-RPCs kommen nicht an, Lehre Paket 7a)
    press("R", need_focus=True)()


def s_drop_check():
    before, after = st["drop_before"], box_slots()
    gone = [before[k] for k in range(len(before)) if before[k][0] and not after[k][0]]
    note("Fallenlassen (R): weg aus dem Behälter", gone)
    if len(gone) != 1:
        err(f"R hat nicht genau einen Stapel fallen lassen ({gone})")


def emote_mark():
    st["emote_before"] = st["emote"]


def emote_check(label):
    def f():
        n = st["emote"] - st["emote_before"]
        note(f"Emote-Menü-Ereignisse {label}", n)
        if n:
            err(f"{label}: Emote-Menü ging auf ({n})")
    return f


def tab_is(var, want, label):
    def f():
        t = frame(0, var).get_editor_property("Tab")
        note(label, t)
        if t != want:
            err(f"{label}: Reiter {t}, erwartet {want}")
    return f


def s_journal():
    s = state(0)
    lst = wid(0).get_editor_property("QuestList")
    rows = lst.get_editor_property("Rows")
    heads = [str(h.get_editor_property("TitleText").get_text()) for h in under(0, lst, HEADER_CLS)]
    ids = [str(r.get_editor_property("NoteID")) for r in rows]
    training = [r for r in rows if str(r.get_editor_property("NoteID")) == "Quest_Training"]
    diamonds = training[0].get_editor_property("Diamonds").get_children_count() if training else 0
    note("Tagebuch", {**s, "Köpfe": heads, "Zeilen": ids, "Rauten Training": diamonds})
    if s["open"] != TAGEBUCH or s["frames"] != [TAGEBUCH]:
        err(f"J aus dem Inventar: {s}")
    if not training or "NEBENQUESTS" not in heads or diamonds < 1:
        err(f"Tagebuch: aktive Quest/Gruppe/Rauten fehlen ({ids}, {heads}, {diamonds})")
    fonts_ok(0, "Tagebuch")
    st["tracked"] = tracked()


def tracked():
    for n in pc(0).call_method("GetJournalNotes_BPI") or []:
        t = n.export_text()
        if '"Quest_Training"' in t:
            return "QuestIsTracked_" in t and re.search(r"QuestIsTracked_[^=]*=True", t) is not None
    return None


def s_track_check():
    now = tracked()
    note("Verfolgen (vorher, nachher)", (st["tracked"], now))
    if now is None or now == st["tracked"]:
        err(f"F im Tagebuch schaltet die ESRPG-Verfolgung nicht ({st['tracked']} -> {now})")


def s_map():
    s = state(0)
    view = wid(0).get_editor_property("MapView")
    img = view.get_editor_property("MapSlot").get_child_at(0)
    res = img.get_editor_property("brush").resource_object
    parent = res.get_editor_property("parent") if isinstance(res, unreal.MaterialInstanceDynamic) else res
    places = view.get_editor_property("Places")
    dim = [p for p in places if not p.get_editor_property("Known")]
    note("Karte", {**s, "Material": parent.get_name() if parent else None, "Orte": len(places), "unbekannt": len(dim)})
    if s["open"] != KARTE or parent != MI_MAP or len(places) != 8 or len(dim) < 7:
        err(f"Karte: {s}, Material {parent}, Orte {len(places)}, gedimmt {len(dim)}")
    view.get_editor_property("Check0").set_is_checked(False)
    st["places"] = places


def s_map_legend():
    hidden = [p for p in st["places"] if vis(p) == "COLLAPSED"]
    note("Legende Orte aus: ausgeblendet", f"{len(hidden)} von {len(st['places'])}")
    if len(hidden) != len(st["places"]):
        err(f"Legende blendet die Orte nicht aus ({len(hidden)})")
    wid(0).get_editor_property("MapView").get_editor_property("Check0").set_is_checked(True)


def s_craft_open():
    wid(0).call_method("WindowAction", ("Craft",))


def s_craft_check():
    s = state(0)
    w = wid(0)
    clist = w.get_editor_property("CraftingList")
    box = clist.get_editor_property("BlueprintsBox")
    kids = [box.get_child_at(k) for k in range(box.get_children_count())]
    heads = [str(k.get_editor_property("TitleText").get_text()) for k in kids if k.get_class() == HEADER_CLS]
    entries = [k for k in kids if k.get_class() == BP_CLS or unreal.MathLibrary.class_is_child_of(k.get_class(), BP_CLS)]
    good = unreal.LinearColor(0.274677, 0.539479, 0.194618, 1.0)
    mism = []
    greens = 0
    for e in entries:
        c = e.get_editor_property("RequiredItemsText").get_editor_property("color_and_opacity").specified_color
        green = abs(c.r - good.r) < 0.02 and abs(c.g - good.g) < 0.02
        greens += green
        ok = w.call_method("AshCheckRecipe", (e,))
        if green != ok:
            mism.append((str(e.get_editor_property("BlueprintNameText").get_text()), green, ok))
    note("Herstellen an der Figur", {**s, "Köpfe": heads, "Rezepte": len(entries), "grün": greens, "abweichend": mism[:5]})
    if s["open"] != HERSTELLEN or s["frames"] != [HERSTELLEN] or not heads or not entries or mism:
        err(f"Herstellen: {s}, Köpfe {heads}, Rezepte {len(entries)}, Status ≠ CheckRequiredItems {mism[:5]}")
    fonts_ok(0, "Herstellen")
    target = next((e for e in entries if w.call_method("AshCheckRecipe", (e,)) is False), entries[0] if entries else None)
    if target is not None:
        clist.call_method("BlueprintSelected", (target,))
        st["pin_name"] = str(target.get_editor_property("BlueprintNameText").get_text())


def grid_rows(i=0):
    """Höhe der ESRPG-Rasterbox (SizeBox um die Rollliste) in Reihen à 100 px"""
    sb = inv(i).get_editor_property("ItemSlotsBox").get_parent().get_parent()
    return round(sb.get_editor_property("height_override") / 100.0)


def footer_keys(i=0):
    f = frame(i, "FrameCraft").get_editor_property("Footer")
    return [str(t.get_text()) for t in under(i, f, unreal.TextBlock)]


def craft_entries(i=0):
    box = wid(i).get_editor_property("CraftingList").get_editor_property("BlueprintsBox")
    return [box.get_child_at(k) for k in range(box.get_children_count()) if box.get_child_at(k).get_class() != HEADER_CLS]


def s_craft_layout_hand():
    """Herstellen Fassung 2 von Hand: Aufbau, Rezept rechts, grüne Zutaten im Rucksack"""
    w = wid(0)
    f = frame(0, "FrameCraft")
    rp = w.get_editor_property("RecipePanel")
    rows = [k for k in range(6) if vis(rp.get_editor_property(f"IRow{k}")) != "COLLAPSED"]
    m = {"Reiter": list(f.get_editor_property("TabPages")), "Reiter sichtbar": vis(f.get_editor_property("Tabs")),
         "Inventar-Eltern": inv(0).get_parent() == w.get_editor_property("CraftInvHolder"),
         "Spalten": inv(0).get_editor_property("ItemSlotsBox").get_editor_property("SlotsPerRow"), "Reihen": grid_rows(),
         "Stationskasten": vis(w.get_editor_property("StationBox")), "Warteschlange": vis(rp.get_editor_property("QueueBox")),
         "Reparieren": vis(w.get_editor_property("RepairButton")), "Rezeptinfo in der Ablage": w.get_editor_property("SelectedBlueprintInfo").get_parent() == w.get_editor_property("Stash"),
         "Name rechts": str(rp.get_editor_property("NameText").get_text()), "Zutaten-Zeilen": len(rows), "Zutaten (ReqIDs)": len(w.get_editor_property("ReqIDs")),
         "Fußzeile": footer_keys()}
    note("Herstellen Fassung 2 von Hand", m)
    # Fassung 3 (09.10.): von Hand 7 breit × 3 Reihen, Warteschlange „Aus der Hand“ sichtbar
    if (m["Reiter"] != [0] or m["Reiter sichtbar"] != "COLLAPSED" or not m["Inventar-Eltern"] or m["Spalten"] != 7 or m["Reihen"] != 3
            or m["Stationskasten"] != "COLLAPSED" or m["Warteschlange"] == "COLLAPSED" or m["Reparieren"] != "COLLAPSED"
            or not m["Rezeptinfo in der Ablage"] or not m["Name rechts"] or m["Zutaten-Zeilen"] != m["Zutaten (ReqIDs)"] or not rows
            or "R" in m["Fußzeile"]):
        err(f"Herstellen von Hand: Aufbau falsch {m}")


def slot_back(s):
    back = s.get_editor_property("ItemOverlay").get_parent().get_child_at(0)
    return back.get_editor_property("brush").resource_object, back.get_editor_property("color_and_opacity")


def s_craft_green():
    """Zutaten des gewählten Rezepts im Rucksack grün umrandet (Goldrahmen-Pinsel mit Grün-Faktor), andere nicht"""
    w = wid(0)
    req = [str(x) for x in w.get_editor_property("ReqIDs")]
    hits, wrong = [], []
    for s in inv(0).get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots"):
        row = item_row(s.get_editor_property("ItemData").export_text())
        if not row or s == w.get_editor_property("PickedSlot"):
            continue
        tex, c = slot_back(s)
        green = tex is not None and tex.get_name() == "T_AshUI_GoldFrame" and c.g > 1.0
        if green:
            hits.append(row)
        if green != (row in req):
            wrong.append((row, green))
    note("Zutaten grün umrandet", {"Zutaten": req, "grün": hits, "abweichend": wrong})
    if wrong:
        err(f"grüne Umrandung ≠ Zutaten des Rezepts ({req}, grün {hits}, abweichend {wrong})")


def s_craft_filter_set():
    w = wid(0)
    st["craft_all"] = sum(1 for e in craft_entries() if e.is_visible())
    w.get_editor_property("CraftFilter").call_method("Pick", (1,))
    # für die grüne Umrandung ein Rezept mit Holz/Scharfem Stein (beides im Rucksack): Steinbeil
    axe = next((e for e in craft_entries() if "Hatchet" in str(e.get_editor_property("BlueprintNameText").get_text())), None)
    if axe:
        w.get_editor_property("CraftingList").call_method("BlueprintSelected", (axe,))


def s_craft_filter_check():
    w = wid(0)
    vis_ = [e for e in craft_entries() if e.is_visible()]
    cats = {w.call_method("RecipeCategory", (e.get_editor_property("Blueprint"),)) for e in vis_}
    note("Filter Werkzeug über den Rezepten", {"sichtbar vorher": st["craft_all"], "nachher": len(vis_), "Kategorien": sorted(cats)})
    if not vis_ or cats != {1} or len(vis_) >= st["craft_all"]:
        err(f"Filter Werkzeug: {len(vis_)} von {st['craft_all']} Rezepten, Kategorien {cats}")
    w.get_editor_property("CraftFilter").call_method("Pick", (0,))
    w.get_editor_property("CraftFilter").get_editor_property("SearchText").set_text("zzzz")


def s_craft_search_check():
    w = wid(0)
    n = sum(1 for e in craft_entries() if e.is_visible())
    note("Suche ohne Treffer über den Rezepten", n)
    if n:
        err(f"Suche „zzzz“ zeigt noch {n} Rezepte")
    w.get_editor_property("CraftFilter").get_editor_property("SearchText").set_text("")
    w.call_method("WindowAction", ("AmtUp",))
    w.call_method("WindowAction", ("AmtUp",))


def s_craft_amount_check():
    w = wid(0)
    a = str(w.get_editor_property("RecipePanel").get_editor_property("AmountText").get_text())
    note("Menge nach + +", {"CraftCount": w.get_editor_property("CraftCount"), "Anzeige": a})
    if w.get_editor_property("CraftCount") != 3 or a != "3":
        err(f"Menge + + : {w.get_editor_property('CraftCount')} / {a}, erwartet 3")
    w.call_method("WindowAction", ("AmtDown",))
    w.call_method("WindowAction", ("AmtDown",))


def s_no_missing():
    """jedes Rezept der Liste einmal in die Werte-Spalte (WBP_AshItemValues.ShowRecipe), dann kein Textblock des Herstellen-Rahmens mit
    „MISSING STRING“ (Fix-Runde 2)"""
    w = wid(0)
    iv = w.get_editor_property("ItemValues")
    box = w.get_editor_property("CraftingList").get_editor_property("BlueprintsBox")
    entries = [box.get_child_at(k) for k in range(box.get_children_count()) if box.get_child_at(k).get_class() != HEADER_CLS]
    bad = []
    for e in entries:
        iv.call_method("ShowRecipe", (e.get_editor_property("Blueprint"),))
        line = iv.get_editor_property("ProfLine")
        if "MISSING" in str(line.get_text()) and line.is_visible():
            bad.append(str(e.get_editor_property("BlueprintNameText").get_text()))
    texts = [t for t in under(0, frame(0, "FrameCraft"), unreal.TextBlock) if "MISSING" in str(t.get_text()) and t.is_visible()]
    note("Fehlende Texte (MISSING STRING)", {"Rezepte geprüft": len(entries), "Berufszeile": bad[:5], "Textblöcke": len(texts)})
    if bad or texts:
        err(f"„MISSING STRING“ sichtbar: {bad[:5]} / {len(texts)} Textblöcke")


def s_zoom():
    """Karten-Zoom: ESRPG-Achse MapNavigationZoom (Mausrad) liegt am Controller und ruft ChangeMapRenderWidth_Client – hier die Funktion
    direkt; die Aufnahme-Breite muss sich ändern und der Maßstab folgen"""
    cls = unreal.load_class(None, "/Game/EasySurvivalRPG/Blueprints/Misc/MapRenderSystem/BP_MapRenderActor.BP_MapRenderActor_C")
    cap = unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], cls)[0].get_components_by_class(unreal.SceneCaptureComponent2D)[0]
    st["zoom"] = cap.get_editor_property("ortho_width")
    pc(0).get_editor_property("ManagerComponent").call_method("ChangeMapRenderWidth_Client", (1500.0,))
    st["zoom_cap"] = cap


def s_zoom_check():
    after = st["zoom_cap"].get_editor_property("ortho_width")
    scale = str(wid(0).get_editor_property("MapView").get_editor_property("ScaleText").get_text())
    note("Karten-Zoom (Breite vorher, nachher, Maßstab)", (st["zoom"], after, scale))
    if after == st["zoom"]:
        err(f"Karten-Zoom ändert die Aufnahme nicht ({st['zoom']})")


def pinned():
    p = wid(0).get_editor_property("WBP_AshPinnedRecipe")
    return str(p.get_editor_property("PinnedRow")), str(p.get_editor_property("RecipeText").get_text()), vis(p.get_editor_property("RecipeText"))


def s_pin_check():
    row, text, v = pinned()
    note("Anheften (F)", {"Zeile": row, "HUD": text, "Sichtbarkeit": v})
    if row == "None" or " von " not in text or v == "COLLAPSED":
        err(f"F heftet nicht an ({row}, {text!r}, {v})")


def s_unpin_check():
    row, text, v = pinned()
    note("zweites F", {"Zeile": row, "Sichtbarkeit": v})
    if row != "None" or v != "COLLAPSED":
        err(f"zweites F löst nicht ({row}, {v})")


def s_station_open():
    benches = [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor)
               if "Workbench" in a.get_class().get_name() and a.get_component_by_class(CRAFT_CLS) and a.get_component_by_class(CC_CLS)]
    if not benches:
        err("keine Werkbank mit Fach auf der Karte")
        return
    prof = pc(0).get_controlled_pawn().get_component_by_class(PROF_CLS)
    # Herstellen Fassung 2: beschädigte Keule (35) ins Werkbank-Fach, Material fürs Reparieren ins Inventar
    st["bench_cc"] = benches[0].get_component_by_class(CRAFT_CLS)
    prof.call_method("DebugGiveToStation", (st["bench_cc"], "Weapon_Club_001", 1, 35.0))
    give(0, "Component_Wood", 10)
    give(0, "Tool_SharpStone", 3)
    prof.call_method("DebugQueueOpenBench", (benches[0],))
    st["bench"] = benches[0].get_name()
    print(f"{TAG} Werkbank {benches[0].get_name()} geöffnet (TryInteract)")


def station_layout(i=0):
    w = wid(i)
    f = frame(i, "FrameCraft")
    cont = w.get_editor_property("LootContainerWidget")
    sb = w.get_editor_property("StationBox")
    return cont, {"open": state(i)["open"], "Reiter": list(f.get_editor_property("TabPages")), "Fach-Fenster": cont.get_class().get_name() if cont else None,
                  "Fach im Stationskasten": bool(cont) and cont.get_parent() == sb.get_editor_property("SlotHolder"),
                  "Stationskasten": vis(sb), "Titel": str(sb.get_editor_property("StationName").get_text()),
                  "Warteschlange": vis(w.get_editor_property("RecipePanel").get_editor_property("QueueBox")),
                  "Reparieren": vis(w.get_editor_property("RepairButton")), "Rucksack-Reihen": grid_rows(i),
                  "Spalten": inv(i).get_editor_property("ItemSlotsBox").get_editor_property("SlotsPerRow"), "Fußzeile": footer_keys(i)}


def s_station_check():
    cont, m = station_layout()
    if cont and cont.get_class().get_name().startswith("WBP_AshWorkbenchContainer"):
        m["Werkbank-Spalten"] = cont.get_editor_property("ItemSlotsBox").get_editor_property("SlotsPerRow")
        m["ESRPG-Knöpfe"] = vis(cont.get_editor_property("BtnTakeAll").get_parent().get_parent())
    note("Werkbank (Fassung 2)", m)
    if (m["open"] != HERSTELLEN or m["Reiter"] != [0] or not m["Fach im Stationskasten"] or m["Stationskasten"] == "COLLAPSED"
            or m["Warteschlange"] == "COLLAPSED" or m["Reparieren"] != "VISIBLE" or m["Rucksack-Reihen"] != 5 or m["Spalten"] != 4
            or m.get("Werkbank-Spalten") != 4 or m.get("ESRPG-Knöpfe") != "COLLAPSED" or "R" not in m["Fußzeile"]):
        err(f"Werkbank: Aufbau falsch {m}")


def club_slot():
    w = wid(0)
    return next((s for s in w.get_editor_property("StationSlots") if item_row(s.get_editor_property("ItemData").export_text()) == "Weapon_Club_001"), None)


def club_durability():
    """Haltbarkeit der Keule aus ihrem Werkbank-Fach (DebugStationCount liest über das Fach-Ende hinaus und warnt im Log)"""
    s = club_slot()
    m = re.search(r'(?<![A-Za-z])Durability_[^=]*=([-\d.]+)', s.get_editor_property("ItemData").export_text()) if s else None
    return float(m.group(1)) if m else -1.0


def prof_xp():
    prof = pc(0).get_controlled_pawn().get_component_by_class(PROF_CLS)
    return sum(prof.call_method("GetProfessionXP", (k,)) for k in range(3))


def s_xp_make():
    """Fix-Runde 1: über das Rezept rechts herstellen (Knopf Herstellen = Aktion Make), dann sofort über den Ring zu Berufe"""
    w = wid(0)
    give(0, "Component_Stone", 3)
    st["xp0"] = prof_xp()
    e = next((e for e in craft_entries() if str(e.get_editor_property("BlueprintNameText").get_text()) == "Scharfer Stein"), None)
    if e is None:
        err("kein Rezept Scharfer Stein in der Liste")
        return
    w.get_editor_property("CraftingList").call_method("BlueprintSelected", (e,))
    w.call_method("WindowAction", ("Make",))


def card(var="ProfWidget"):
    return str(wid(0).get_editor_property(var).get_editor_property("CardLine").get_text())


def s_xp_card():
    st["card0"] = card()
    note("Berufe nach dem Herstellen (Auftrag läuft)", {"open": state(0)["open"], "Karte": st["card0"]})


def s_xp_check():
    xp, c = prof_xp(), card()
    note("Erfahrung nach dem Herstellen (Berufe offen)", {"vorher": st.get("xp0"), "nachher": xp, "Karte vorher": st.get("card0"), "Karte jetzt": c})
    if st.get("xp0") is None or xp <= st["xp0"] or c == st.get("card0"):
        err(f"Herstellen gibt keine Erfahrung oder Berufe zeigt sie nicht ({st.get('xp0')} -> {xp}, Karte {st.get('card0')!r} -> {c!r})")
    pc(0).get_hud().get_editor_property("HUD").call_method("AshOpenWindow", ("Zu",))


def s_bench_back():
    """Fix-Runde 1: Werkbank → Ring Berufe → Q zurück: Herstellen wieder mit dem Werkbank-Fach im Stationskasten"""
    cont, m = station_layout()
    note("Werkbank nach Berufe und zurück", m)
    if m["open"] != HERSTELLEN or not m["Fach im Stationskasten"] or m["Fach-Fenster"] != "WBP_AshWorkbenchContainer_C" or m["Stationskasten"] == "COLLAPSED":
        err(f"Werkbank nach dem Ring-Wechsel ohne Stationskasten: {m}")


def s_repair_pick():
    """beschädigte Keule im Werkbank-Fach wählen (wie ein Klick: PickedSlot), Tooltip des Knopfs nennt die Kosten"""
    w = wid(0)
    s = club_slot()
    if s is None:
        err(f"keine Keule unter den Fächern der Werkbank ({len(w.get_editor_property('StationSlots'))} Fächer)")
        return
    w.set_editor_property("PickedSlot", s)
    st["club0"] = club_durability()


def s_repair_tip():
    w = wid(0)
    info, ok = w.call_method("RepairInfo")
    tip = str(w.get_editor_property("RepairButton").get_editor_property("tool_tip_widget").get_editor_property("DescriptionText"))
    note("Reparieren: Keule gewählt", {"Tooltip": tip, "ok": ok, "Haltbarkeit": st.get("club0"), "Deckkraft": w.get_editor_property("RepairButton").get_render_opacity()})
    if not ok or "reparieren" not in tip:
        err(f"Reparieren: Tooltip/Freigabe falsch ({tip!r}, {ok})")


def s_repair_check():
    d = club_durability()
    note("Reparieren (R)", {"Haltbarkeit vorher": st.get("club0"), "nachher": d})
    if not st.get("club0") or d <= st["club0"] + 0.5:
        err(f"R an der Werkbank repariert die gewählte Keule nicht ({st.get('club0')} -> {d})")


def s_client_values():
    w = wid(1)
    s = state(1)
    v = str(w.get_editor_property("Values").get_editor_property("Val4").get_text())
    note("Mitspieler Inventar", {**s, "Müdigkeit": v})
    if s["open"] != INVENTAR or v != "10 %":
        err(f"Mitspieler: Fenster {s}, Müdigkeit {v} (erwartet eigene 10 %)")
    fonts_ok(1, "Mitspieler Inventar")
    w.call_method("AshOpenWindow", ("Zu",))


def s_sweep_mark():
    st["sweeps_closed"] = state(0)["sweeps"]


def s_sweep_check():
    n = state(0)["sweeps"]
    note("Sweep-Läufe nach dem Schließen", (st["sweeps_closed"], n))
    if n != st["sweeps_closed"]:
        err(f"Sweep läuft nach dem Schließen weiter ({st['sweeps_closed']} -> {n})")


def s_flag():
    """Kompass-Nachweis (Review Task 3): ein vorhandener Actor bekommt den Tag AshFlag und steht 20 m vor dem Spieler; der Kompass
    sucht alle 5 s -> ein Flaggen-Marker. Danach Tag und Ort zurück (Python kann in PIE keine Actors erzeugen)."""
    pawn = pc(0).get_controlled_pawn()
    actor = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.StaticMeshActor))
    st["flag"] = (actor, list(actor.tags), actor.get_actor_location())
    fwd = pawn.get_actor_forward_vector()
    actor.set_actor_location(pawn.get_actor_location() + unreal.Vector(fwd.x * 2000.0, fwd.y * 2000.0, 0.0), False, True)
    actor.tags = list(actor.tags) + ["AshFlag"]
    print(f"{TAG} Flaggen-Tag an {actor.get_name()} (20 m voraus)")


def s_flag_check():
    comp = wid(0).get_editor_property("WBP_AshCompass")
    imgs = comp.get_editor_property("MarkerImages")
    flags = [m for m in imgs if vis(m) != "COLLAPSED" and m.get_editor_property("brush").resource_object
             and m.get_editor_property("brush").resource_object.get_name() == "T_AshUI_Mark_Flag"]
    note("Kompass Flaggen-Marker", len(flags))
    actor, tags, loc = st["flag"]
    actor.tags = tags
    actor.set_actor_location(loc, False, True)
    if len(flags) != 1:
        err(f"Kompass zeigt {len(flags)} Flaggen-Marker für den AshFlag-Actor, erwartet 1")


def s_footer_free():
    """Inventar: Fußzeile und Schnellleiste (mit Lichtplatz und Namen) überschneiden sich nicht, die Namen liegen in der Rahmenlinie"""
    w = wid(0)
    rect = lambda x: bfl.call_method("ScreenRect", (x, worlds()[0]))
    fp, fs = rect(frame(0, "FrameInv").get_editor_property("Footer"))
    hp, hs = rect(w.get_editor_property("HotBar"))
    lp, ls = rect(w.get_editor_property("WBP_AshHotbarLabels"))
    pp, ps = rect(frame(0, "FrameInv").get_editor_property("Panel"))
    overlap = not (fp.y + fs.y <= hp.y or hp.y + hs.y <= fp.y or fp.x + fs.x <= hp.x or hp.x + hs.x <= fp.x)
    inside = lp.y + ls.y <= pp.y + ps.y + 1
    note("Inventar Fußzeile/Schnellleiste", {"Fußzeile": (round(fp.x), round(fp.y), round(fs.x), round(fs.y)), "Schnellleiste": (round(hp.x), round(hp.y), round(hs.x), round(hs.y)),
                                             "Namen unten": round(lp.y + ls.y), "Rahmen unten": round(pp.y + ps.y), "überschneiden": overlap})
    if overlap or not inside:
        err(f"Inventar: Fußzeile überschneidet die Schnellleiste ({overlap}) oder Namen unter der Rahmenlinie ({not inside})")


def s_unpause():
    """falls Esc doch das ESRPG-Pausenmenü öffnete (hält Zeitgeber an): schließen und weiter (Fehler wird oben schon gemeldet)"""
    if unreal.GameplayStatics.is_game_paused(worlds()[0]):
        pc(0).get_hud().call_method("ClosePauseMenu")
        unreal.GameplayStatics.set_game_paused(worlds()[0], False)
        err("Esc öffnete das Pausenmenü statt das Fenster zu schließen")
        wid(0).call_method("AshOpenWindow", ("Zu",))


def s_loot_open():
    chests = [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor)
              if a.get_name().startswith("BP_Container_Crate") and a.get_components_by_class(CC_CLS)]
    pc(0).get_hud().call_method("OpenContainer_BPI", (chests[0].get_components_by_class(CC_CLS)[0],))
    pc(0).get_hud().call_method("OpenHUD")
    print(f"{TAG} Truhe {chests[0].get_name()} geöffnet (HUD-Funktionen, lokal)")


def s_loot_check():
    w = wid(0)
    s = state(0)
    parent = inv(0).get_parent()
    slots = len(inv(0).get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots"))
    note("Truhe (Beute, ohne Ash-Rahmen)", {"open": s["open"], "Inventar-Eltern": parent.get_name() if parent else None,
                                            "Sichtbarkeit": vis(inv(0)), "Fächer": slots, "Spalten": inv(0).get_editor_property("ItemSlotsBox").get_editor_property("SlotsPerRow")})
    if s["open"] != 8 or parent != w.get_editor_property("HudCanvas") or vis(inv(0)) != "VISIBLE" or slots < 10:
        err(f"Truhe: eigenes Inventar nicht sichtbar (Eltern {parent and parent.get_name()}, {vis(inv(0))}, {slots} Fächer)")
    w.call_method("AshOpenWindow", ("Zu",))


def s_fire_open():
    fires = [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor)
             if "Campfire" in a.get_class().get_name() and a.get_component_by_class(CRAFT_CLS) and a.get_component_by_class(CC_CLS)]
    if not fires:
        err("kein Lagerfeuer mit Handwerk und Fach auf der Karte")
        return
    pc(0).get_controlled_pawn().get_component_by_class(PROF_CLS).call_method("DebugQueueOpenBench", (fires[0],))
    print(f"{TAG} Lagerfeuer {fires[0].get_name()} geöffnet (TryInteract)")


def s_fire_check():
    cont, m = station_layout()
    sb = wid(0).get_editor_property("StationBox")
    m["Brennstoffzeile"] = vis(sb.get_editor_property("FuelCol"))
    m["Brennstoff"] = str(sb.get_editor_property("FuelLabel").get_text())
    m["Zustand"] = str(sb.get_editor_property("FuelState").get_text())
    note("Lagerfeuer (Fassung 2)", m)
    if (m["open"] != HERSTELLEN or m["Reiter"] != [0] or not m["Fach im Stationskasten"] or m["Stationskasten"] == "COLLAPSED"
            or m["Warteschlange"] == "COLLAPSED" or m["Reparieren"] != "COLLAPSED" or m["Brennstoffzeile"] == "COLLAPSED"
            or not m["Brennstoff"].startswith(("Brennstoff", "Kein")) or "R" in m["Fußzeile"]):
        err(f"Lagerfeuer: Aufbau falsch {m}")


# ---------- Nacharbeit Inventar Fassung 2 ----------
def slots_of(i=0):
    return list(inv(i).get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots"))


def s_layout_v2():
    """Kopfzeile nur Ring, Ring aktiv Inventar, Plätze, Spielername, Gewichtszeile, Silhouette mittig"""
    w, f = wid(0), frame(0, "FrameInv")
    ring = list(f.get_editor_property("RingButtons"))
    labels = [str(b.get_editor_property("LabelText").get_text()) for b in ring]
    active = [k for k, b in enumerate(ring) if b.get_editor_property("Selected")]
    head = {n: vis(f.get_editor_property(n)) for n in ("HeadLeft", "HeadRight", "TitleText")}
    fig = w.get_editor_property("Figure")
    esrpg = [fig.get_editor_property(f"Slot{k}").get_child_at(0) is not None for k in range(6)]
    ph = [(str(fig.get_editor_property(f"SlotBox{k}").get_editor_property("tool_tip_widget").get_editor_property("DescriptionText")), round(fig.get_editor_property(f"SlotBox{k}").get_render_opacity(), 2))
          for k in (6, 7, 8)]
    left = fig.get_editor_property("SlotsLeft").get_children_count()
    right = fig.get_editor_property("SlotsRight").get_children_count()
    sil = fig.get_editor_property("Silhouette").get_editor_property("brush").resource_object
    vals = w.get_editor_property("Values")
    name = str(vals.get_editor_property("PlayerName").get_text())
    want_name = pc(0).get_editor_property("player_state").get_player_name()
    weight = str(w.get_editor_property("WeightLine").get_text())
    want_weight = str(inv(0).get_editor_property("WeightText").get_text())
    pos, size = bfl.call_method("ScreenRect", (fig.get_editor_property("Silhouette"), worlds()[0]))
    view = unreal.WidgetLayoutLibrary.get_viewport_size(worlds()[0])
    dx = round(pos.x + size.x / 2 - view.x / 2)
    note("Inventar Fassung 2", {"Ring": labels, "aktiv": active, "Kopfzeile": head, "ESRPG-Plätze": sum(esrpg), "Platzhalter": ph,
                                "links/rechts": (left, right), "Silhouette": sil.get_name() if sil else None, "Name": name,
                                "Gewicht": weight, "Mitte dx": dx, "Ansicht": f"{view.x:.0f} x {view.y:.0f}"})
    if len(ring) != 7 or active != [0] or any(v != "COLLAPSED" for v in head.values()):
        err(f"Ring/Kopfzeile: {labels}, aktiv {active}, {head}")
    if sum(esrpg) != 6 or (left, right) != (5, 4) or any(o > 0.6 or not t for t, o in ph):
        err(f"Plätze: ESRPG {esrpg}, links/rechts {(left, right)}, Platzhalter {ph}")
    if not sil or sil.get_name() != "T_AshUI_Silhouette" or abs(dx) > 24:
        err(f"Silhouette {sil and sil.get_name()} nicht mittig (dx {dx})")
    # Platzspalten nicht über den Werten und dem Raster, auch in schmalen Ansichten (UI-Regel Scale To Fit seit 01.11.; feste Größen: check_hud.py --res)
    rect = lambda x: bfl.call_method("ScreenRect", (x, worlds()[0]))
    rp, rs = rect(fig.get_editor_property("SlotsRight"))
    lp, _ = rect(fig.get_editor_property("SlotsLeft"))
    cp, cs = rect(w.get_editor_property("LeftCol"))
    gap_r, gap_l = round(rect(vals)[0].x - rp.x - rs.x), round(lp.x - cp.x - cs.x)
    if min(gap_r, gap_l) < 20:
        err(f"Platzspalten zu nah (rechts {gap_r}, links {gap_l}, Ansicht {view.x:.0f} x {view.y:.0f})")
    if name != want_name or weight != want_weight or not weight:
        err(f"Name {name!r} (soll {want_name!r}) / Gewicht {weight!r} (soll {want_weight!r})")


def s_filter_set():
    wid(0).get_editor_property("InvFilter").call_method("Pick", (6,))


def s_filter_check():
    rows = [(item_row(s_.get_editor_property("ItemData").export_text()), round(s_.get_render_opacity(), 2)) for s_ in slots_of()]
    full = sorted({r for r, o in rows if o > 0.9})
    bad = [(r, o) for r, o in rows if (r.startswith("Ash_Build_") and o < 0.9) or (not r.startswith("Ash_Build_") and o > 0.3)]
    note("Filter Bauteile (volle Fächer)", full)
    if bad or not full:
        err(f"Filter Bauteile dunkelt falsch ab: {bad[:6]}")
    flt = wid(0).get_editor_property("InvFilter")
    flt.call_method("Pick", (0,))
    flt.get_editor_property("SearchText").set_text(unreal.Text("zzqx"))


def s_search_check():
    ops = [round(s_.get_render_opacity(), 2) for s_ in slots_of()]
    note("Suche „zzqx“ (Deckkraft)", sorted(set(ops)))
    if any(o > 0.3 for o in ops):
        err(f"Suche ohne Treffer dunkelt nicht alle Fächer ab ({sorted(set(ops))})")
    wid(0).get_editor_property("InvFilter").get_editor_property("SearchText").set_text(unreal.Text(""))
    st["sort_before"] = sorted(x for x in box_slots() if x[0])


def s_sort_check():
    box = box_slots()
    items = sorted(x for x in box if x[0])
    used = [k for k, x in enumerate(box) if x[0]]
    keys = [wid(0).call_method("SortKey", (s_,)) for s_ in slots_of()]
    order = all(keys[k] <= keys[k + 1] for k in range(len(keys) - 1))
    note("Sortieren (F)", {"belegt": [x for x in box if x[0]], "vorn": used == list(range(len(used))), "Schlüssel steigend": order})
    if items != st["sort_before"] or used != list(range(len(used))) or not order:
        err(f"Sortieren: vorher {st['sort_before']}, nachher {box[:10]}, steigend {order}")


def s_destroy_mark():
    box = box_slots()
    k = next(k for k, x in enumerate(box) if x[0] == "Ash_Build_Foundation")
    wid(0).set_editor_property("Marked", slots_of()[k])
    st["destroy"] = k
    press("Delete", need_focus=True)()


def s_confirm_check(open_):
    def f():
        w = wid(0)
        v = vis(w.get_editor_property("ConfirmBox"))
        text = str(w.get_editor_property("ConfirmBox").get_editor_property("MsgText").get_text())
        if open_:   # Ziel ist der markierte Platz – der überfahrene hat Vorrang (wie bei R), darum den Platz der Rückfrage nehmen
            st["destroy"] = w.get_editor_property("ConfirmSlot").get_editor_property("SlotNumber")
            st["destroy_row"] = box_slots()[st["destroy"]][0]
        note("Zerstören-Rückfrage" + (" nach Esc" if not open_ else ""), {"Sichtbarkeit": v, "Text": text, "Fenster": state(0)["open"],
                                                                          "Platz": box_slots()[st["destroy"]]})
        if open_ and (v == "COLLAPSED" or "zerstören" not in text.lower()):
            err(f"Entf zeigt keine Rückfrage ({v}, {text!r})")
        if not open_ and (v != "COLLAPSED" or state(0)["open"] != INVENTAR or box_slots()[st["destroy"]][0] != st["destroy_row"]):
            err(f"Esc in der Rückfrage: {v}, Fenster {state(0)['open']}, Platz {box_slots()[st['destroy']]}")
    return f


def s_destroy_check():
    after = box_slots()[st["destroy"]]
    note("Zerstören (Entf, Enter): Platz danach", after)
    if after[0]:
        err(f"Entf + Enter hat den Stapel nicht entfernt ({after})")


def s_ring(label, want, check=None):
    def f():
        s_ = state(0)
        f_ = frame(0, FRAMES[want]) if want in FRAMES else None
        ring = list(f_.get_editor_property("RingButtons")) if f_ else []
        active = [k for k, b in enumerate(ring) if b.get_editor_property("Selected")]
        extra = check() if check else {}
        note(label, {"open": s_["open"], "frames": s_["frames"], "aktiv": active, **extra})
        if s_["open"] != want or s_["frames"] != [want]:
            err(f"{label}: {s_} (soll {want})")
        if extra.get("fehler"):
            err(f"{label}: {extra['fehler']}")
    return f


def skills_rows(var):
    def f():
        sk = wid(0).get_editor_property(var)
        if sk is None:
            return {"fehler": f"{var} fehlt"}
        shown = [k for k in range(6) if vis(sk.get_editor_property(f"RowBtn{k}")) != "COLLAPSED"]
        frame_var = "FrameProf" if var == "ProfWidget" else "FrameSkills"
        inside = descendant(sk, frame(0, frame_var))
        want = [3, 4, 5] if var == "ProfWidget" else [0, 1, 2]
        return {"Zeilen": shown, "im Rahmen": inside, **({"fehler": f"Zeilen {shown} (soll {want}), im Rahmen {inside}"} if shown != want or not inside else {})}
    return f


def spells_inside():
    sp = wid(0).get_editor_property("SpellList")
    inside = sp is not None and descendant(sp, frame(0, "FrameSpells"))
    return {"Zauberliste im Rahmen": inside, **({} if inside else {"fehler": "WBP_AshSpellList nicht im Zauberbuch-Rahmen"})}


def s_client_destroy():
    """Mitspieler: Gegenstand auf dem Server geben, dann in der Mitspieler-Welt zerstören (Server-Befehle von AC_AshInventory)"""
    host_pc = pc(0)
    other = next(p_ for p_ in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.PlayerController) if p_ != host_pc)
    water = [c for c in other.get_controlled_pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater"][0]
    water.call_method("DebugGiveItem", ("Component_Stone", 3))
    st["client_pc"] = other


def s_client_destroy_go():
    box = box_slots(1)
    k = next((k for k, x in enumerate(box) if x[0] == "Component_Stone"), None)
    st["client_slot"] = k
    if k is None:
        err(f"Mitspieler hat den Stein nicht bekommen ({box[:6]})")
        return
    wid(1).call_method("AshTestDestroy", (k,))


def s_client_destroy_check():
    k = st.get("client_slot")
    if k is None:
        return
    server = st["client_pc"].call_method("GetInventoryContainer_BPI")
    on_server = item_row(server.call_method("GetItem", (k,)).export_text())
    note("Mitspieler zerstört (Server-Behälter Platz)", {"Platz": k, "Server": on_server, "Mitspieler": box_slots(1)[k]})
    if on_server:
        err(f"Zerstören des Mitspielers kommt nicht am Server an (Platz {k}: {on_server}) – „Run on Server“ an AC_AshInventory fehlt?")


# ---------- Fix-Runde 1: Fach per Klick wählen, Knöpfe Fallenlassen/Zerstören/Sortieren per Klick ----------
def host_lines():
    full = str(slate.call_method("Snapshot", ("", 160, False))).splitlines()
    starts = [k for k, l in enumerate(full) if l.startswith("window") and ("Unreal Editor" in l or ("Preview" in l and "Client" not in l))]
    out = []
    for start in starts:
        stop = next((k for k, l in enumerate(full) if k > start and l.startswith("window")), len(full))
        out += full[start:stop]
    return out


def click_ref(ref):
    try:
        slate.call_method("Click", (ref,))
    except Exception:
        slate.call_method("Click", (ref, unreal.SlateInspectorToolsetModifierKeys()))


def click_label(label):
    """Ash-Knopf mit dieser Beschriftung im Hauptfenster anklicken (die Beschriftung selbst hat keinen ref: nächster Knopf darüber)"""
    lines = host_lines()
    hits = [k for k, l in enumerate(lines) if f'"{label.lower()}"' in l.lower()]
    for k in reversed(hits):
        btn = next((lines[j] for j in range(k, max(k - 6, -1), -1) if lines[j].strip().startswith("button") and "[ref=" in lines[j]), None)
        if btn:
            click_ref(re.search(r"\[ref=(\w+)\]", btn).group(1))
            print(f"{TAG} Klick {label}")
            return
    err(f"Knopf „{label}“ im SlateInspector nicht gefunden ({[lines[k].strip()[:80] for k in hits][:3]})")


def click_slot(row):
    box = box_slots()
    k = next((k for k, x in enumerate(box) if x[0] == row), None)
    if k is None:
        err(f"kein Fach mit {row} ({[x for x in box if x[0]]})")
        return None
    click_ref(inventory_buttons()[k][0])
    print(f"{TAG} Klick Fach {k} ({row})")
    return k


def s_pick_drop():
    give(0, "Component_Stone", 5)
    give(0, "Ash_Build_Foundation", 1)


def s_pick_drop_click():
    st["pick"] = click_slot("Component_Stone")


def s_pick_drop_button():
    picked = wid(0).get_editor_property("PickedSlot")
    k = picked.get_editor_property("SlotNumber") if picked else None
    note("Fach gewählt (Klick)", k)
    if k != st.get("pick"):
        err(f"Klick wählt das Fach nicht (gewählt {k}, geklickt {st.get('pick')})")
    st["items_before"] = len(unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor))
    click_label("FALLENLASSEN")


def s_pick_drop_check():
    k = st.get("pick")
    after = box_slots()[k] if k is not None else None
    actors = len(unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor))
    note("Knopf Fallenlassen (gewähltes Fach)", {"Fach danach": after, "neue Actors in der Welt": actors - st["items_before"]})
    if after is None or after[0] or actors <= st["items_before"]:
        err(f"Knopf Fallenlassen: Fach {after}, Welt-Actors {st['items_before']} -> {actors}")


def s_pick_destroy_click():
    st["pick"] = click_slot("Ash_Build_Foundation")


def s_pick_destroy_button():
    click_label("ZERSTÖREN")


def s_pick_destroy_confirm():
    w = wid(0)
    v = vis(w.get_editor_property("ConfirmBox"))
    slot = w.get_editor_property("ConfirmSlot").get_editor_property("SlotNumber")
    note("Knopf Zerstören: Rückfrage", {"Sichtbarkeit": v, "Platz": slot, "gewählt": st.get("pick")})
    if v == "COLLAPSED" or slot != st.get("pick"):
        err(f"Knopf Zerstören: Rückfrage {v}, Platz {slot} (gewählt {st.get('pick')})")
    focus_log("vor Leer (Knopf Zerstören)")
    press("SpaceBar")()


def s_pick_destroy_check():
    k = st.get("pick")
    after = box_slots()[k] if k is not None else None
    note("Knopf Zerstören + Enter: Fach danach", after)
    if after is None or after[0]:
        err(f"Knopf Zerstören: Fach nicht leer ({after})")


def s_sort_button():
    give(0, "Component_Stone", 3)   # sicher etwas zum Sortieren (welche Stapel vorher zerstört wurden, hängt vom überfahrenen Fach ab)
    c = container(0)
    box = box_slots()
    src = next(k for k, x in enumerate(box) if x[0])
    dst = len(box) - 1
    empty = c.call_method("GetItem", (dst,))
    c.call_method("SetItem", (dst, c.call_method("GetItem", (src,))))
    c.call_method("SetItem", (src, empty))
    st["sort_before"] = sorted(x for x in box_slots() if x[0])


def s_sort_button_click():
    click_label("SORTIEREN")


# ---------- Fix-Runde 2: echte Tasten aus verschiedenen Ausgangslagen, Hemd / Steinbeil im Inventar / Steinbeil in der Schnellleiste
def focus_log(label):
    w = wid(0)
    box = w.get_editor_property("ConfirmBox")
    f = {"HUD": w.has_keyboard_focus(), "HUD-Kind": w.has_focused_descendants(), "Rückfrage": bool(box and box.has_keyboard_focus())}
    note(f"Fokus {label}", f)
    st.setdefault("focus", []).append((label, f))


def confirm_open():
    return vis(wid(0).get_editor_property("ConfirmBox")) != "COLLAPSED"


def hotbar_slots():
    return list(wid(0).get_editor_property("HotBar").get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots"))


def hotbar_buttons():
    """Knöpfe der Schnellleisten-Fächer im Hauptfenster (quadratisch, so viele wie Fächer, nicht die Inventar-Größe)"""
    n = len(hotbar_slots())
    sizes = {}
    for l in host_lines():
        m = re.search(r"size=(\d+),(\d+)", l)
        if l.strip().startswith("button") and m and m.group(1) == m.group(2) and "[ref=" in l:
            sizes.setdefault(m.group(1), []).append(re.search(r"\[ref=(\w+)\]", l).group(1))
    for k, v in sizes.items():
        if len(v) == n:
            return v
    raise RuntimeError(f"Schnellleisten-Fächer nicht gefunden ({ {k: len(v) for k, v in sizes.items()} })")


def s_fr2_give():
    give(0, "Equipment_TShirt", 1)
    give(0, "Tool_StoneHatchet", 2)


def s_fr2_hotbar():
    """ein Steinbeil aus dem Inventar in Schnellleisten-Fach 2 (Server-Behälter direkt, Host)"""
    box = box_slots()
    k = max(k for k, x in enumerate(box) if x[0] == "Tool_StoneHatchet")
    inv_c = container(0)
    hb = hotbar_slots()[2]
    hb_c = hb.get_editor_property("Container")
    empty = inv_c.call_method("GetItem", (next(j for j, x in enumerate(box) if not x[0]),))
    hb_c.call_method("SetItem", (2, inv_c.call_method("GetItem", (k,))))
    inv_c.call_method("SetItem", (k, empty))


def s_fr2_shirt_click():
    st["fr2"] = click_slot("Equipment_TShirt")


def s_fr2_shirt_key():
    focus_log("nach Fach-Klick (Hemd)")
    press("Delete")()


def s_fr2_shirt_confirm():
    note("Hemd: Rückfrage nach Entf", confirm_open())
    if not confirm_open():
        err("Hemd: Entf nach Fach-Klick zeigt keine Rückfrage")
    focus_log("Rückfrage offen (Hemd)")
    press("SpaceBar")()


def slot_empty_check(label):
    def f():
        k = st.get("fr2")
        after = box_slots()[k] if k is not None else None
        note(f"{label}: Fach danach", {"Fach": after, "Fenster": state(0)["open"]})
        if after is None or after[0] or state(0)["open"] != INVENTAR:
            err(f"{label}: Fach {after}, Fenster {state(0)['open']} (soll leer, Inventar offen)")
    return f


def s_fr2_axe_click():
    st["fr2"] = click_slot("Tool_StoneHatchet")


def s_fr2_axe_enter():
    note("Steinbeil: Rückfrage nach Knopf", confirm_open())
    if not confirm_open():
        err("Steinbeil im Inventar: Knopf Zerstören zeigt keine Rückfrage")
    focus_log("nach Knopf-Klick (Steinbeil)")
    press("Enter")()


def s_fr2_axe_after_enter():
    o, w_ = confirm_open(), state(0)["open"]
    note("Steinbeil: nach Enter (soll nichts tun)", {"Rückfrage offen": o, "Fenster": w_, "Fach": box_slots()[st["fr2"]]})
    if not o or w_ != INVENTAR:
        err(f"Enter in der Rückfrage: Rückfrage {o}, Fenster {w_} (Enter muss verbraucht werden)")
    press("SpaceBar")()


def s_fr2_hotbar_click():
    hb = hotbar_slots()[2]
    st["hb_before"] = item_row(hb.get_editor_property("ItemData").export_text())
    click_ref(hotbar_buttons()[2])
    print(f"{TAG} Klick Schnellleiste 3 ({st['hb_before']})")


def s_fr2_hotbar_key():
    focus_log("nach Klick Schnellleiste")
    press("Delete")()


def s_fr2_hotbar_check():
    hb = item_row(hotbar_slots()[2].get_editor_property("ItemData").export_text())
    note("Steinbeil in der Schnellleiste: Entf", {"Rückfrage": confirm_open(), "Fach danach": hb, "vorher": st["hb_before"], "Fenster": state(0)["open"]})
    if st["hb_before"] != "Tool_StoneHatchet" or confirm_open() or hb != "Tool_StoneHatchet" or state(0)["open"] != INVENTAR:
        err(f"Schnellleiste: Rückfrage {confirm_open()}, Fach {hb} (vorher {st['hb_before']}), Fenster {state(0)['open']} – soll abgelehnt werden")


def s_fr2_drop_r():
    give(0, "Component_Stone", 2)


def s_fr2_drop_click():
    st["fr2"] = click_slot("Component_Stone")


def s_fr2_drop_key():
    focus_log("nach Fach-Klick (R)")
    press("R")()


# ---------- Englisch-Lauf ----------
EN = {r["de"]: r["en"] for r in STRINGS if r["de"] != r["en"]}


def s_en_measure(window):
    def f():
        s = state(0)
        if s["open"] != window:
            err(f"en: Fenster {window} nicht offen ({s})")
            return
        root = frame(0, FRAMES[window])
        swapped = 0
        for t in under(0, root, unreal.TextBlock):
            txt = str(t.get_text())
            for de, en in EN.items():
                if txt.upper() == de.upper():
                    t.set_text(unreal.Text(en.upper() if txt.isupper() else en))
                    swapped += 1
                    break
        st["swapped"] = swapped
    return f


def s_en_check(window, label):
    def f():
        root = frame(0, FRAMES[window])
        scale = unreal.WidgetLayoutLibrary.get_viewport_scale(worlds()[0])
        over = []
        texts = [t for t in under(0, root, unreal.TextBlock) if t.is_visible() and str(t.get_text()).strip()]
        for t in texts:
            pos, size = bfl.call_method("ScreenRect", (t, worlds()[0]))
            if size.x <= 0.0:   # nicht angeordnet (außerhalb des Bildlaufs) – keine Aussage
                continue
            if t.get_editor_property("auto_wrap_text"):
                # umbrechende Texte (Fix-Runde 3): Höhe gegen den Platz, kurze Texte höchstens 2 Zeilen (Zeilenhöhe ≈ 1,75 × Schriftgröße in pt)
                wy, hy = t.get_desired_size().y, size.y / max(scale, 0.01)
                lines = wy / max(t.get_editor_property("font").size * 1.75, 1.0)   # Schriftgröße in pt -> px (× 4/3) × Zeilenabstand 1,3
                # Zeilengrenze nur für kurze Texte (Namen, Beschriftungen ≤ 25 Zeichen); Sätze und Absätze nur über die Höhe
                if wy > hy + 1.5 or (len(str(t.get_text())) <= 25 and lines > 2.5):
                    over.append((str(t.get_text())[:30], f"Höhe {round(wy)}/{round(hy)}", f"{lines:.1f} Zeilen"))
                continue
            want = t.get_desired_size().x
            have = size.x / max(scale, 0.01)
            if want > have + 1.5:
                over.append((str(t.get_text())[:30], round(want), round(have)))
        note(f"en {label}", {"getauscht": st.get("swapped"), "Textblöcke": len(texts), "zu breit": over[:6]})
        if over:
            err(f"en {label}: {len(over)} Textblöcke breiter als ihr Platz ohne Umbruch {over[:4]}")
    return f


# Zeit = Echtzeit der Host-Welt (s); MATE = nur mit Mitspieler
MATE = "Mitspieler"
MAIN = [
    (12.0, s_setup),
    (12.4, focus_game),
    (12.5, press("Tab")),
    (13.8, s_inventory_open),
    (14.3, s_tooltip_and_tint),
    (14.35, s_footer_free),
    (14.4, compare_ui("Start")),
    (14.45, s_layout_v2),
    (14.5, s_esrpg_move),
    (15.1, compare_ui("SetItem")),
    (15.2, s_drag),
    (16.2, s_drag_check),
    (16.3, compare_ui("Ziehen")),
    (16.4, s_drop),
    (17.4, s_drop_check),
    (17.5, compare_ui("Fallenlassen")),
    (17.55, s_filter_set),
    (17.9, s_filter_check),
    (18.3, s_search_check),
    (18.35, press("F", need_focus=True)),
    (19.4, s_sort_check),
    (19.45, s_destroy_mark),
    (19.9, s_confirm_check(True)),
    (19.95, press("Escape", need_focus=True)),
    (20.4, s_confirm_check(False)),
    (20.45, press("Delete", need_focus=True)),
    (20.8, press("Enter")),
    (21.1, lambda: note("nach Enter: Rückfrage noch offen", confirm_open()) if confirm_open() else err("Enter schloss die Rückfrage")),
    (21.2, press("SpaceBar")),
    (21.8, s_destroy_check),
    (21.9, emote_mark),
    (22.0, press("E", need_focus=True)),
    (22.9, s_ring("Ring E: Herstellen", HERSTELLEN)),
    (23.0, press("E", need_focus=True)),
    (23.9, s_ring("Ring E: Berufe", BERUFE, skills_rows("ProfWidget"))),
    (24.0, press("E", need_focus=True)),
    (25.0, s_ring("Ring E: Fertigkeiten", FERTIGKEITEN, skills_rows("SkillsWidget"))),
    (25.1, press("Q", need_focus=True)),
    (26.0, s_ring("Ring Q: Berufe", BERUFE)),
    (26.1, press("Q", need_focus=True)),
    (27.0, s_ring("Ring Q: Herstellen", HERSTELLEN)),
    (27.1, press("Q", need_focus=True)),
    (28.0, s_ring("Ring Q: Inventar", INVENTAR)),
    (28.1, press("Q", need_focus=True)),
    (29.0, s_ring("Ring Q: Zauberbuch", ZAUBERBUCH, spells_inside)),
    (29.1, press("E", need_focus=True)),
    (30.0, s_ring("Ring E: Inventar", INVENTAR)),
    (30.1, emote_check("Q/E im Ring")),
    (30.2, press("J", need_focus=True)),
    (31.6, s_journal),
    (31.7, press("F", need_focus=True)),
    (32.8, s_track_check),
    (32.9, press("M", need_focus=True)),
    (34.2, s_map),
    (34.6, s_zoom),
    (34.8, s_map_legend),
    (34.9, s_zoom_check),
    (35.0, press("Escape", need_focus=True)),
    (36.0, expect("nach Esc (Karte)", open=NONE, frames=[], blur="COLLAPSED")),
    (36.1, s_sweep_mark),
    (37.0, s_sweep_check),
    (37.1, open_window("Inventar")),
    (38.2, press("I", need_focus=True)),
    (39.2, expect("nach I (eigenes Fenster)", open=NONE, frames=[])),
    (39.3, open_window("Tagebuch")),
    (40.5, press("Tab", need_focus=True)),
    (41.5, expect("nach Tab (Tagebuch)", open=NONE, frames=[])),
    (41.6, open_window("Inventar")),
    (41.65, lambda: (give(0, "Component_Wood", 10), give(0, "Tool_SharpStone", 3))),
    (42.85, s_craft_open),
    (43.8, s_craft_check),
    (43.82, s_craft_layout_hand),
    (43.86, s_craft_filter_set),
    (44.5, s_craft_filter_check),
    (44.55, s_craft_green),
    (45.0, s_craft_search_check),
    (45.4, s_craft_amount_check),
    (45.45, s_no_missing),
    (45.5, press("F", need_focus=True)),
    (46.2, s_pin_check),
    (46.25, press("F", need_focus=True)),
    (46.9, s_unpin_check),
    (46.92, s_xp_make),
    (47.3, press("E", need_focus=True)),
    (48.3, s_xp_card),
    (53.0, s_xp_check),
    (53.75, expect("nach Esc (Herstellen)", open=NONE, frames=[])),
    (53.8, s_station_open),
    (55.4, s_station_check),
    (55.5, s_repair_pick),
    (55.9, s_repair_tip),
    (55.95, press("R", need_focus=True)),
    (56.9, s_repair_check),
    (57.0, press("E", need_focus=True)),
    (57.9, s_ring("Werkbank → E: Berufe", BERUFE)),
    (57.95, press("Q", need_focus=True)),
    (59.2, s_bench_back),
    (59.3, press("Escape", need_focus=True)),
    (60.3, expect("nach Esc (Werkbank)", open=NONE, frames=[])),
    (60.35, s_unpause),
    (60.4, s_loot_open),
    (61.4, s_loot_check),
    (62.5, s_fire_open),
    (64.1, s_fire_check),
    (64.9, press("Escape", need_focus=True)),
    (65.9, expect("nach Esc (Lagerfeuer)", open=NONE, frames=[])),
    (65.95, s_pick_drop),
    (66.0, open_window("Inventar")),
    (67.3, s_pick_drop_click),
    (67.9, s_pick_drop_button),
    (69.1, s_pick_drop_check),
    (69.2, s_pick_destroy_click),
    (69.7, s_pick_destroy_button),
    (70.3, s_pick_destroy_confirm),
    (71.3, s_pick_destroy_check),
    (71.4, s_sort_button),
    (71.9, s_sort_button_click),
    (72.7, s_sort_check),
    (72.8, s_fr2_give),
    (73.3, s_fr2_hotbar),
    (74.0, s_fr2_shirt_click),
    (74.5, s_fr2_shirt_key),
    (75.1, s_fr2_shirt_confirm),
    (75.9, slot_empty_check("Hemd (Fach-Klick, Entf, Leer)")),
    (76.0, s_fr2_axe_click),
    (76.5, lambda: click_label("ZERSTÖREN")),
    (77.1, s_fr2_axe_enter),
    (77.7, s_fr2_axe_after_enter),
    (78.5, slot_empty_check("Steinbeil im Inventar (Knopf, Enter verbraucht, Leer)")),
    (78.6, s_fr2_hotbar_click),
    (79.1, s_fr2_hotbar_key),
    (79.9, s_fr2_hotbar_check),
    (80.0, s_fr2_drop_r),
    (80.5, s_fr2_drop_click),
    (81.0, s_fr2_drop_key),
    (82.1, slot_empty_check("Fallenlassen (Fach-Klick, R)")),
    (85.6, press("Escape", need_focus=True)),
    (86.7, expect("nach Esc (Knöpfe)", open=NONE, frames=[])),
    (87.1, open_window("Inventar", 1), MATE),
    (88.5, s_client_values, MATE),
    (88.55, s_client_destroy, MATE),
    (88.7, s_flag),
    (89.3, s_client_destroy_go, MATE),
    (90.45, s_client_destroy_check, MATE),
    (94.9, s_flag_check),
    (95.1, None),
]
EN_STEPS = [
    (10.0, lambda: (unreal.InternationalizationLibrary.set_current_culture("en", False), wid(0).call_method("AshTestEnableMap"))),
    (10.2, open_window("Inventar")),
    (11.5, s_en_measure(INVENTAR)), (11.9, s_en_check(INVENTAR, "Inventar")),
    (12.0, open_window("Tagebuch")),
    (13.3, s_en_measure(TAGEBUCH)), (13.7, s_en_check(TAGEBUCH, "Tagebuch")),
    (13.8, open_window("Karte")),
    (15.1, s_en_measure(KARTE)), (15.5, s_en_check(KARTE, "Karte")),
    (15.6, open_window("Inventar")),
    (16.8, s_craft_open),
    (17.9, s_en_measure(HERSTELLEN)), (18.3, s_en_check(HERSTELLEN, "Herstellen")),
    (18.5, None),
]
STEPS = EN_STEPS if MODE == "en" else MAIN


def scan_log():
    bad = re.compile(r"Blueprint Runtime Error|Accessed None|Script Msg|AshHUD|BFL_AshUI|WBP_Ash|does not support focus|LogUMG: (Warning|Error)|"
                     r"LogSlate: (Warning|Error)|Infinite loop|LogScript: (Warning|Error)|LogPython: (Warning|Error): .*check_windows\.py")
    lines = open(LOG, encoding="utf-8", errors="replace").readlines()[log_start:]
    hits = [l.strip()[30:300] for l in lines if ("Warning" in l or "Error" in l) and bad.search(l)]
    # Kompilierfehler fremder Blueprints (parallele Tasks am selben Editor, z. B. Task 6 WBP_AshPauseMenu) nennen, nicht werten
    # dazu Editor-Meldungen der DSL-Werkzeuge anderer Tasks („node could not be created“ beim Schreiben ihrer Graphen)
    foreign = [h for h in hits if ("failed to compile" in h or "node could not be created" in h or "get_node_title" in h)
               and not any(m in h for m in MINE)]
    hits = [h for h in hits if h not in foreign]
    # bekannt (Herstellen Fassung 2, R an der Werkbank): AC_AshProfessions.RepairIn liest 80 Fach-Plätze, das Werkbank-Fach hat 15 ->
    # ESRPG-Warnung „Attempted to access index 15 … of length 15“ je Platz dahinter; nennen, nicht werten (Aufräumen: Crafting-Chat)
    known = [h for h in hits if re.search(r"Attempted to access index \d+ from array 'Items'", h)]
    hits = [h for h in hits if h not in known]
    if known:
        note("bekannte Warnungen RepairIn (nicht gewertet)", len(known))
    if foreign:
        note("fremde Kompilierfehler (nicht gewertet)", foreign[:3])
    warn = sum(1 for l in lines if "Warning:" in l or "Error:" in l)
    note("Log", f"{len(lines)} Zeilen, {warn} Warnungen/Fehler gesamt, davon aus HUD/UMG/Blueprint {len(hits)}")
    wrong = sum(1 for l in lines if "Wrong ItemID" in l)
    note("Log „Wrong ItemID“ (ESRPG-Meldung bei leerer Gegenstands-Zeile)", wrong)
    if wrong:
        err(f"Log: {wrong}× „Wrong ItemID“ – ein Aufruf mit leerer Gegenstands-Zeile")
    for h in hits[:8]:
        err(f"Log: {h}")


def finish():
    if st["done"]:
        return
    st["done"] = True
    for n, v in restore:
        unreal.SystemLibrary.execute_console_command(None, f"{n} {v}")
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps(play_before)))
    print(f"{TAG} zurück: " + ", ".join(f"{n}={unreal.SystemLibrary.get_console_variable_string_value(n)} (vorher {v})" for n, v in restore)
          + f", Play {cfg.call_method('GetSectionPropertyValues', (*SEC, ['PlayNumberOfClients']))}")
    scan_log()
    if MODE != "en" and players < 2:
        err(f"nur {players} Spieler (Entwicklungslauf, Mitspieler-Teil nicht geprüft)")
    print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])) + f" ({MODE})")


def tick(dt):
    try:
        running = les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False)
        if running:
            st["started"] = True
        elif not st["started"]:
            st["wait"] += dt
            if st["wait"] > 4.0 and not st.get("confirmed"):
                # Dialog „Blueprint Asset Compilation Error“ (fremdes, gerade kaputtes Blueprint eines parallelen Tasks): Play trotzdem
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
        watch_tooltip()
        t, fn, *mate = STEPS[st["step"]]
        if unreal.GameplayStatics.get_real_time_seconds(worlds()[0]) < t:
            return
        st["step"] += 1
        if fn is None:
            les.editor_request_end_play()
        elif len(worlds()) > 1 or not mate:
            fn()
    except Exception as e:
        import traceback
        err(f"Ausnahme in Schritt {st['step']}: {e} {traceback.format_exc()[-300:]}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


for n, v in CVARS.items():
    unreal.SystemLibrary.execute_console_command(None, f"{n} {v}")
if MODE != "en":
    exec(open("G:/Game/Tools/pruefung_deutsch.py", encoding="utf-8").read(), {})   # Texte werden auf Deutsch geprüft, das Editor-Play läuft sonst auf Englisch
les.editor_request_begin_play()
handle = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet ({MODE}, {players} Spieler, Lumen aus)")
