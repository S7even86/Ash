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
#   offenem Vollbild-Fenster; J aus dem offenen Inventar wechselt ins Tagebuch; Q/E wechseln Reiter im Inventar (Rucksack ↔
#   Zauberbuch) und an der Station (Herstellen ↔ Reparieren/Lager), kein Emote-Menü; Tab, Esc und I (eigenes Fenster) schließen.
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
NONE, INVENTAR, TAGEBUCH, KARTE, HERSTELLEN = 0, 1, 3, 4, 5   # E_AshWindow
ESRPG_FONT = "F_ESRPG__RU_EN__Font"
MINE = ("WBP_AshHUD", "BFL_AshUI", "WBP_AshActionButton", "WBP_AshWindowFrame", "WBP_AshGroupHeader", "WBP_AshCharacterValues",
        "WBP_AshFigure", "WBP_AshQuestRow", "WBP_AshQuestList", "WBP_AshQuestDetail", "WBP_AshMapPlace", "WBP_AshMapView",
        "WBP_AshItemValues", "WBP_AshStationBox")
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


FRAMES = {INVENTAR: "FrameInv", TAGEBUCH: "FrameJournal", KARTE: "FrameMap", HERSTELLEN: "FrameCraft"}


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
        if need_focus and not wid(0).has_keyboard_focus():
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
    bad = [t.get_name() for t in texts if (t.get_editor_property("font").font_object or t).get_name() == ESRPG_FONT]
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
    # L_AshTests hat kein ESRPG-Kartenvolumen: Karte für die Prüfung lokal freischalten (sonst öffnet ESRPG sie nicht)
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
    prof.call_method("DebugQueueOpenBench", (benches[0],))
    st["bench"] = benches[0].get_name()
    print(f"{TAG} Werkbank {benches[0].get_name()} geöffnet (TryInteract)")


def s_station_check():
    s = state(0)
    f = frame(0, "FrameCraft")
    tabs = f.get_editor_property("TabPages")
    w = wid(0)
    cont = w.get_editor_property("LootContainerWidget")
    note("Werkbank", {**s, "Reiter-Seiten": list(tabs), "Fach-Fenster": cont.get_class().get_name() if cont else None,
                      "Eltern": cont.get_parent().get_name() if cont else None})
    if s["open"] != HERSTELLEN or list(tabs) != [0, 1] or cont is None or cont.get_parent() != f.get_editor_property("P1Right"):
        err(f"Werkbank: {s}, Reiter {list(tabs)}, Fach {cont and cont.get_parent()}")


def s_station_tab_check():
    f = frame(0, "FrameCraft")
    note("Werkbank nach E", {"Reiter": f.get_editor_property("Tab"), "Inventar-Eltern": inv(0).get_parent().get_name()})
    if f.get_editor_property("Tab") != 1 or inv(0).get_parent() != f.get_editor_property("P1Left"):
        err(f"E an der Werkbank: Reiter {f.get_editor_property('Tab')}, Inventar in {inv(0).get_parent().get_name()}")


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
    s = state(0)
    f = frame(0, "FrameCraft")
    cont = wid(0).get_editor_property("LootContainerWidget")
    fuel = vis(wid(0).get_editor_property("StationBox").get_editor_property("FuelRow"))
    note("Lagerfeuer", {"open": s["open"], "Reiter-Seiten": list(f.get_editor_property("TabPages")), "Fach-Fenster": cont.get_class().get_name() if cont else None,
                        "Eltern": cont.get_parent().get_name() if cont and cont.get_parent() else None, "Brennstoffleiste": fuel})
    if s["open"] != HERSTELLEN or list(f.get_editor_property("TabPages")) != [0, 2] or cont is None or cont.get_parent() != f.get_editor_property("P2Right") or fuel == "COLLAPSED":
        err(f"Lagerfeuer: Reiter/Fach/Brennstoff falsch ({s}, {list(f.get_editor_property('TabPages'))}, {cont and cont.get_parent()}, {fuel})")


def s_fire_tab_check():
    f = frame(0, "FrameCraft")
    note("Lagerfeuer nach E", {"Reiter": f.get_editor_property("Tab"), "Inventar-Eltern": inv(0).get_parent().get_name()})
    if f.get_editor_property("Tab") != 1 or inv(0).get_parent() != f.get_editor_property("P2Left"):
        err(f"E am Lagerfeuer: Reiter {f.get_editor_property('Tab')}, Inventar in {inv(0).get_parent().get_name()}")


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
    (14.5, s_esrpg_move),
    (15.1, compare_ui("SetItem")),
    (15.2, s_drag),
    (16.2, s_drag_check),
    (16.3, compare_ui("Ziehen")),
    (16.4, s_drop),
    (17.4, s_drop_check),
    (17.5, compare_ui("Fallenlassen")),
    (17.6, emote_mark),
    (17.7, press("E", need_focus=True)),
    (18.2, tab_is("FrameInv", 1, "Inventar nach E (Zauberbuch)")),
    (18.3, press("Q", need_focus=True)),
    (18.8, tab_is("FrameInv", 0, "Inventar nach Q (Rucksack)")),
    (18.9, emote_check("Q/E im Inventar")),
    (19.0, press("J", need_focus=True)),
    (20.4, s_journal),
    (20.5, press("F", need_focus=True)),
    (21.6, s_track_check),
    (21.7, press("M", need_focus=True)),
    (23.0, s_map),
    (23.4, s_zoom),
    (23.6, s_map_legend),
    (23.7, s_zoom_check),
    (23.8, press("Escape", need_focus=True)),
    (24.8, expect("nach Esc (Karte)", open=NONE, frames=[], blur="COLLAPSED")),
    (24.9, s_sweep_mark),
    (25.8, s_sweep_check),
    (25.9, open_window("Inventar")),
    (27.0, press("I", need_focus=True)),
    (28.0, expect("nach I (eigenes Fenster)", open=NONE, frames=[])),
    (28.1, open_window("Tagebuch")),
    (29.3, press("Tab", need_focus=True)),
    (30.3, expect("nach Tab (Tagebuch)", open=NONE, frames=[])),
    (30.4, open_window("Inventar")),
    (31.6, s_craft_open),
    (32.6, s_craft_check),
    (32.7, s_no_missing),
    (32.8, press("F", need_focus=True)),
    (33.8, s_pin_check),
    (33.9, press("F", need_focus=True)),
    (34.9, s_unpin_check),
    (35.0, press("Escape", need_focus=True)),
    (36.0, expect("nach Esc (Herstellen)", open=NONE, frames=[])),
    (36.2, s_station_open),
    (37.8, s_station_check),
    (37.9, emote_mark),
    (38.0, press("E", need_focus=True)),
    (38.6, s_station_tab_check),
    (38.7, press("Q", need_focus=True)),
    (39.2, tab_is("FrameCraft", 0, "Werkbank nach Q")),
    (39.3, emote_check("Q/E an der Werkbank")),
    (39.4, press("Escape", need_focus=True)),
    (40.4, expect("nach Esc (Werkbank)", open=NONE, frames=[])),
    (40.45, s_unpause),
    (40.5, s_loot_open),
    (41.5, s_loot_check),
    (42.6, s_fire_open),
    (44.2, s_fire_check),
    (44.3, press("E", need_focus=True)),
    (44.9, s_fire_tab_check),
    (45.0, press("Escape", need_focus=True)),
    (46.0, expect("nach Esc (Lagerfeuer)", open=NONE, frames=[])),
    (46.2, open_window("Inventar", 1), MATE),
    (47.6, s_client_values, MATE),
    (47.8, s_flag),
    (54.0, s_flag_check),
    (54.2, None),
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
les.editor_request_begin_play()
handle = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet ({MODE}, {players} Spieler, Lumen aus)")
