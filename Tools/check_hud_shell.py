# Prüfung Interface Task 2 (Paket 13), HUD-Gerüst und Umbauweg (Schritte 1–6).
# ABGELÖST (10.10.): Fenster-Lage, Tasten (Q/E-Reiter, J/I/Tab/Esc), Ziehen und Schrift prüft seit dem Fenster-Umbau (Task 4)
# Tools/check_windows.py (grün). Diese Prüfung bleibt als Archiv; Stand 10.10.: Gerüst, Schrift, Sweep, Mitspieler grün, rot nur
# der alte Tastenablauf nach dem Ziehen (Fenster schon zu vor Q/E) und Messung Schritt 6b (NamedSlot, SizeBox statt CanvasSlot).
# Aufruf: Tools/run_check.sh Tools/check_hud_shell.py ASH-HUDSHELL   (Editor offen, kein Play, Play-Einstellung 2 Spieler;
#   die Prüfung startet Play selbst; mit 1 Spieler läuft sie als Entwicklungslauf ohne Mitspieler-Teil und endet FAILED)
# Während des Laufs ist Lumen über Konsolenvariablen aus (Grafikspeicher bei 2 Fenstern, Absturz 07.10.); danach zurück.
# Geprüft:
#   1) Gerüst: beide Spieler haben BP_AshHUD mit WBP_AshHUD, AshBuild lief („Ash: HUD-Gerüst“ je Spieler im Log).
#   2) Probe Weg A: Inventar (58,128) 576×820 links oben, Figur am Mittelanker (768,128 bei 1920) 690×820, Minikarte Collapsed;
#      0 Textblöcke mit ESRPG-Schrift unter Inventar und Figur (auch in den ESRPG-Fächern darin), keine Magenta-Texte,
#      Schnellleiste ohne ESRPG-Rahmentexturen.
#   3) Sweep: ein neu erzeugter UI_ItemToolTip ist nach 0,3 s in Ash-Schrift; der Sweep-Zeitgeber läuft nur bei offenem Fenster.
#   4) Tasten (echte Slate-Tasten über SlateInspector): ohne Fenster öffnet Tab das Inventar (ESRPG ToggleHUD) und Q das
#      Emote-Menü (ESRPG, gezählt über OnVisibilityChanged des Emote-Menüs, das ESRPG per SetVisibility zeigt); HandleKey behandelt
#      ohne Fenster keine Taste. Bei offenem Inventar hat WBP_AshHUD den Tastaturfokus; HandleKey(Q/E) behandelt beide (Reiter);
#      echtes Q und E lassen das Fenster offen und lösen kein Emote-Menü aus; J wechselt ins Tagebuch, I zurück, I schließt;
#      Tab schließt; Esc schließt. Messung: Enter bei offenem Fenster (öffnet ESRPG den Chat? dann fängt HandleKey nichts ab).
#      Danach: Enter ohne Fenster öffnet den Chat, Pos1 das Pausenmenü (ESRPG unverändert).
#   5) Mitspieler: der Client öffnet sein Inventar (Fokus, Umbau wirkt), sieht sein Test-Item (nur er hat es), der Host bleibt zu.
#   6) ESRPG unverändert: Stapel per ESRPG SetItem verschoben -> Fach-Anzeige folgt; echtes Ziehen (Slate-Drag) verschiebt;
#      Behälter-Fenster öffnet/schließt (Beute); Todesmenü entsteht.
#   Messungen Schritt 6: (a) Spaltenzahl eines Fachrasters zur Laufzeit (SetSlotColumns + ResizeInventory), (b) Inventar in einen
#      NamedSlot umgehängt: Variable, Sichtbarkeits-Bindung, ESRPG-Fach-Aktualisierung und Ziehen danach.
#   Log: keine neuen Fehler/Warnungen aus HUD, UMG, Blueprint-Laufzeit („Accessed None“, „does not support focus“ …).
# Die Prüfung speichert nichts und wechselt die Karte nicht.
import json
import re
import unreal

TAG = "ASH-HUDSHELL"
LOG = "G:/Game/Ash/Saved/Logs/Ash.log"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon – erst beenden")
UI = "/Game/EasySurvivalRPG/Blueprints/UserInterface"
HUD_CLS = unreal.load_asset("/Game/Ash/Core/BP_AshHUD").generated_class()
WBP_CLS = unreal.load_asset("/Game/Ash/UI/WBP_AshHUD").generated_class()
TT_CLS = unreal.load_asset(f"{UI}/Elements/UI_ItemToolTip").generated_class()
CC_CLS = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent").generated_class()
NONE, INVENTAR, TAGEBUCH, BEUTE = 0, 1, 3, 8   # E_AshWindow
ESRPG_FONT = "F_ESRPG__RU_EN__Font"
ESRPG_FRAMES = ("T_UI_Button_001", "T_UI_Button_002", "T_UI_Button_LongFrame_001")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
players = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
CVARS = {"r.Lumen.DiffuseIndirect.Allow": "0", "r.Lumen.Reflections.Allow": "0"}
restore = [(n, unreal.SystemLibrary.get_console_variable_string_value(n)) for n in CVARS]
log_start = sum(1 for _ in open(LOG, encoding="utf-8", errors="replace"))
slate = unreal.get_default_object(unreal.SlateInspectorToolset)
st = {"step": 0, "started": False, "done": False, "errs": [], "m": {}, "vis": 0, "emote": 0, "wait": 0.0}
START_TIMEOUT = 90.0   # s Echtzeit bis Play laufen muss, sonst Urteil FAILED (Lumen und Callback werden trotzdem zurückgesetzt)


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


def hud(i):
    return pc(i).get_hud()


def wid(i):
    return hud(i).get_editor_property("HUD")


def part(actor, name):
    for c in actor.get_components_by_class(unreal.ActorComponent):
        if c.get_name() == name:
            return c
    return None


def inv(i):
    return wid(i).get_editor_property("InventoryContainer")


def slot_ids(i):
    box = inv(i).get_editor_property("ItemSlotsBox")
    out = []
    for s in box.get_editor_property("ItemSlots"):
        m = re.search(r'RowName="([^"]*)"', s.get_editor_property("ItemData").export_text())
        out.append(m.group(1) if m and m.group(1) != "None" else "")
    return out


def win(value):
    """E_AshWindow aus Python (UserDefinedEnum-Wert) als Zahl"""
    return value.value if hasattr(value, "value") else int(value)


def state(i):
    w = wid(i)
    return {"open": win(w.get_editor_property("OpenWindow")), "inv": w.get_editor_property("InventoryIsOpen"),
            "journal": w.get_editor_property("JournalIsOpen"), "emote": w.get_editor_property("EmoteMenuIsOpen"),
            "focus": w.has_keyboard_focus(), "sweeps": w.get_editor_property("SweepRuns")}


def descendant(w, root):
    """liegt w (Slot-Kette, über UserWidget-Grenzen hinweg) unter root?"""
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


def under(world, root, cls):
    return [x for x in unreal.ObjectIterator(cls) if x.get_world() == world and descendant(x, root)]


def res_name(brush):
    return brush.resource_object.get_name() if brush.resource_object else None


def shown(w):
    # sichtbar, wenn weder der Block noch ein Elternteil (auch über Widget-Grenzen) eingeklappt/versteckt ist – 10.10.: seit dem
    # Fenster-Umbau ist ESRPGs CharacterInformation „verstaut“ (nur die Ausrüstungsfächer wandern in WBP_AshFigure)
    while w is not None:
        if w.get_visibility() in (unreal.SlateVisibility.COLLAPSED, unreal.SlateVisibility.HIDDEN):
            return False
        p = w.get_parent()
        if p is None:
            tree = w.get_outer()
            p = tree.get_outer() if tree else None
            p = p if isinstance(p, unreal.Widget) else None
        w = p
    return True


def check_fonts(i, label):
    world = worlds()[i]
    for name in ("InventoryContainer", "CharacterInformation"):
        texts = [t for t in under(world, wid(i).get_editor_property(name), unreal.TextBlock) if shown(t)]
        esrpg = [t.get_name() for t in texts if (t.get_editor_property("font").font_object or t).get_name() == ESRPG_FONT]
        magenta = [t.get_name() for t in texts if t.get_editor_property("color_and_opacity").color_use_rule == unreal.SlateColorStylingMode.USE_COLOR_SPECIFIED
                   and (lambda c: c.r > 0.9 and c.g < 0.1 and c.b > 0.9)(t.get_editor_property("color_and_opacity").specified_color)]
        print(f"{TAG} Schrift {label} Welt {i + 1} {name}: {len(texts)} Textblöcke, ESRPG-Schrift {len(esrpg)}, Magenta {len(magenta)}")
        if (not texts and name == "InventoryContainer" and "offen" in label) or esrpg or magenta:
            err(f"Welt {i + 1} {name} ({label}): {len(texts)} Textblöcke, ESRPG-Schrift {esrpg[:5]}, Magenta {magenta[:5]}")


def press(key, need_focus=False):
    def f():
        if need_focus and not state(0)["focus"]:
            err(f"Taste {key} nicht gedrückt: Host-HUD ohne Tastaturfokus (Esc ginge an den Editor und beendete Play)")
            return
        slate.call_method("PressKey", (key,))
        print(f"{TAG} Taste {key}")
    return f


def expect(i, label, **want):
    def f():
        s = state(i)
        bad = {k: (s[k], v) for k, v in want.items() if s[k] != v}
        print(f"{TAG} {label}: {s}")
        if bad:
            err(f"{label}: {bad} (ist, soll)")
        st["m"][label] = s
    return f


def open_window(i, name):
    def f():
        wid(i).call_method("AshOpenWindow", (name,))
    return f


# 10.10.: aus check_windows.py übernommen – die ESRPG-Überschrift „INVENTORY“ ist im Ash-Fenster aus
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


def drag(src, dst, label):
    def f():
        btns = inventory_buttons()
        st["m"][label + "_vorher"] = slot_ids(0)
        slate.call_method("Drag", (btns[src][0], btns[dst][0], unreal.SlateInspectorToolsetModifierKeys()))
        print(f"{TAG} {label}: Fach {src} {btns[src][1]} -> {dst} {btns[dst][1]} gezogen ({len(btns)} Fach-Knöpfe)")
    return f


def drag_check(src, dst, item, label):
    def f():
        ids = slot_ids(0)
        print(f"{TAG} {label}: Fächer {ids[:10]}")
        if ids[dst] != item or ids[src] == item:
            err(f"{label}: Fach {dst} = {ids[dst]!r}, Fach {src} = {ids[src]!r}, erwartet {item} in {dst}")
    return f


def move_client_window():
    """Mitspieler-Fenster (640×480 bei 0,0) liegt sonst über dem Host-Inventar: simulierte Maus (Ziehen) und Fokus landeten im
    Mitspieler-Fenster (gemessen 07.10.) – nach rechts unten schieben, ohne es zu aktivieren"""
    import ctypes
    import os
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
        user32.SetWindowPos(hwnd, None, 2700, 760, 0, 0, 0x0001 | 0x0004 | 0x0010)   # NOSIZE | NOZORDER | NOACTIVATE
    print(f"{TAG} Mitspieler-Fenster verschoben: {len(found)}")


# ---------- Schritte ----------
def s_shell():
    if len(worlds()) > 1:
        move_client_window()
    for i in range(len(worlds())):
        h, w = hud(i), wid(i)
        if not h or h.get_class() != HUD_CLS or not w or w.get_class() != WBP_CLS:
            err(f"Welt {i + 1}: HUD {h and h.get_class().get_name()}, Widget {w and w.get_class().get_name()}")
            continue
        # 10.10.: Lage/Größe von Inventar und Figur prüft seit dem Fenster-Umbau (Interface Task 4) check_windows.py – das Inventar
        # sitzt jetzt in einer SizeBox des Inventar-Fensters (Probe Weg A von Task 2 ist abgelöst); hier nur noch die Minikarte
        got = {"minimap": str(w.get_editor_property("Minimap").get_visibility())}
        print(f"{TAG} Anordnung Welt {i + 1}: {got}")
        if "COLLAPSED" not in got["minimap"]:
            err(f"Welt {i + 1}: Anordnung {got}")
        check_fonts(i, "nach dem Erzeugen")
        frames = [res_name(x.get_editor_property("brush")) for x in under(worlds()[i], w.get_editor_property("HotBar"), unreal.Image)]
        esrpg = [f for f in frames if f in ESRPG_FRAMES]
        print(f"{TAG} Schnellleiste Welt {i + 1}: {len(frames)} Bilder, ESRPG-Rahmen {len(esrpg)}, Ash-Kasten {frames.count('T_AshUI_Box')}")
        if esrpg or not frames.count("T_AshUI_Box"):
            err(f"Welt {i + 1}: Schnellleiste nicht umgefärbt ({len(esrpg)} ESRPG-Rahmen)")
        if win(w.get_editor_property("OpenWindow")) != NONE:
            err(f"Welt {i + 1}: OpenWindow beim Start {w.get_editor_property('OpenWindow')}")
    built = sum(1 for l in open(LOG, encoding="utf-8", errors="replace").readlines()[log_start:] if "Ash: HUD-Gerüst" in l)
    note("AshBuild im Log", built)
    if built < len(worlds()):
        err(f"„Ash: HUD-Gerüst“ {built}× im Log, erwartet {len(worlds())}")
    # ohne offenes Fenster behandelt das HUD keine Taste (Q/E Emote/Interact, Tab ToggleHUD, I/J/M bleiben bei ESRPG)
    handled = [n for n in ("Q", "E", "Tab", "I", "J", "K", "M", "Escape", "Left") if wid(0).call_method("HandleKey", (key(n),))]
    note("HandleKey ohne Fenster behandelt", handled)
    if handled:
        err(f"ohne Fenster behandelt HandleKey {handled}")
    # Test-Items: Host Holz, Mitspieler (Server-Figur) Keule – das Item hat nur er
    host_pc = pc(0)
    part(host_pc.get_controlled_pawn(), "AshWater").call_method("DebugGiveItem", ("Component_Wood", 5))
    mates = [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.PlayerController) if p != host_pc]
    if mates:
        part(mates[0].get_controlled_pawn(), "AshWater").call_method("DebugGiveItem", ("Weapon_Club_001", 1))
    inv(0).on_visibility_changed.add_callable(lambda v: st.__setitem__("vis", st["vis"] + 1))
    # ESRPG zeigt das Emote-Menü per SetVisibility -> OnVisibilityChanged zählt Öffnen/Schließen (Q drückt und löst im selben Bild)
    wid(0).get_editor_property("EmoteMenu").on_visibility_changed.add_callable(lambda v: st.__setitem__("emote", st["emote"] + 1))


def key(name):
    k = unreal.Key()
    k.import_text(name)
    return k


def focus_host_game():
    """Tastaturfokus auf die Spielansicht des Hosts (wie nach dem Schließen eines Fensters)"""
    unreal.WidgetLibrary.set_input_mode_game_only(pc(0))


def emote_mark():
    st["emote_before"] = st["emote"]


def emote_check(label, want_event):
    def f():
        n = st["emote"] - st["emote_before"]
        note(f"Emote-Menü-Ereignisse {label}", n)
        if (n > 0) != want_event:
            err(f"{label}: {n} Emote-Menü-Ereignisse, erwartet {'mindestens 1' if want_event else '0'}")
        if wid(0).get_editor_property("EmoteMenuIsOpen"):
            wid(0).call_method("HideEmoteMenu")
    return f


def s_chat_over_window():
    """Messung: öffnet Enter (ESRPG ToggleChat) den Chat über einem offenen Fenster? Gemessen 07.10.: nein – Enter geht am HUD
    vorbei an ESRPG, das bei offenem HUD CloseChat_Client ruft und damit CloseHUD_Client: das Fenster schließt (ESRPG-Verhalten).
    Öffnet sich der Chat doch einmal, darf HandleKey keine Fenstertaste abfangen (Texteingabe)."""
    w = wid(0)
    chat = w.get_editor_property("ChatIsOpen")
    note("Enter bei offenem Fenster", {"Chat offen": chat, "Fenster danach": win(w.get_editor_property("OpenWindow"))})
    if chat:
        if w.call_method("HandleKey", (key("I"),)):
            err("bei offenem Chat fängt HandleKey die Taste I ab")
        pc(0).get_editor_property("ManagerComponent").call_method("CloseChat_Client")


def s_keys_in_window():
    """bei offenem Fenster behandelt das HUD Q und E selbst (Reiter, NextTab) – sie erreichen ESRPG nicht. Chat-Sicherung direkt:
    ChatIsOpen kurz auf True (ohne PostEditChange), HandleKey(I) muss dann False liefern (Texteingabe), danach zurück."""
    w = wid(0)
    got = {n: w.call_method("HandleKey", (key(n),)) for n in ("Q", "E")}
    note("HandleKey bei offenem Fenster", got)
    if not all(got.values()):
        err(f"HandleKey bei offenem Fenster: {got}")
    # ChatIsOpen ist nicht instanz-editierbar (set_editor_property scheitert, Lauf 07.10.) -> ESRPG UI_HUD.OpenChat/CloseChat (lokal,
    # setzen nur ChatIsOpen + Chat-Zeile, kein CloseHUD); der Chat nimmt den Fokus -> danach zurück aufs HUD
    w.call_method("OpenChat")
    try:
        guard = {"ChatIsOpen": w.get_editor_property("ChatIsOpen"), "I bei ChatIsOpen": w.call_method("HandleKey", (key("I"),))}
    finally:
        w.call_method("CloseChat")
        w.set_keyboard_focus()
    if not guard["ChatIsOpen"]:
        err("OpenChat setzt ChatIsOpen nicht – Chat-Sicherung ungeprüft")
    # Gegenprobe ohne Nebenwirkung: Pfeiltaste (wird bei offenem Fenster geschluckt, schließt nichts)
    guard["Left ohne Chat (Gegenprobe)"] = w.call_method("HandleKey", (key("Left"),))
    note("Chat-Sicherung HandleKey", guard)
    if guard["I bei ChatIsOpen"] or not guard["Left ohne Chat (Gegenprobe)"]:
        err(f"Chat-Sicherung: {guard} (erwartet I bei ChatIsOpen False, Left ohne Chat True)")


def s_client_check():
    if state(1)["open"] != INVENTAR or not state(1)["inv"] or not state(1)["focus"]:
        err(f"Mitspieler: Inventar offen/Fokus {state(1)}")
    if state(0)["inv"]:
        err("Host-Inventar ging mit dem des Mitspielers auf")
    mine, host = slot_ids(1), slot_ids(0)
    note("Mitspieler-Fächer", [x for x in mine if x])
    note("Host-Fächer", [x for x in host if x])
    if "Weapon_Club_001" not in mine or "Component_Wood" in mine or "Weapon_Club_001" in host:
        err(f"Mitspieler sieht nicht sein Inventar: Mitspieler {mine[:6]}, Host {host[:6]}")
    check_fonts(1, "Mitspieler offen")
    wid(1).call_method("AshOpenWindow", ("Zu",))


def s_host_open_check():
    s = state(0)
    vis = str(inv(0).get_visibility())
    print(f"{TAG} Host offen: {s}, Sichtbarkeit {vis}")
    if s["open"] != INVENTAR or not s["focus"] or "VISIBLE" not in vis or s["sweeps"] < 1:
        err(f"Host: Inventar offen/Fokus/Sichtbar/Sweep {s} {vis}")
    note("OnVisibilityChanged beim Öffnen (Bindung)", st["vis"])
    check_fonts(0, "Host offen")
    tt = unreal.get_default_object(unreal.WidgetLibrary).call_method("Create", (worlds()[0], TT_CLS, pc(0)))
    tt.add_to_viewport(60)
    st["tt"], st["tt_t"], st["tt_dt"] = tt, unreal.GameplayStatics.get_real_time_seconds(worlds()[0]), None


def watch_tooltip():
    """jedes Bild: wann ist der neue Tooltip in Ash-Schrift?"""
    if st.get("tt") is not None and st.get("tt_dt") is None:
        font = st["tt"].get_editor_property("ItemNameText").get_editor_property("font").font_object
        if font and font.get_name().startswith("F_Ash"):
            st["tt_dt"] = unreal.GameplayStatics.get_real_time_seconds(worlds()[0]) - st["tt_t"]


def s_tooltip_check():
    note("Tooltip in Ash-Schrift nach (s)", st["tt_dt"] and round(st["tt_dt"], 3))
    if st["tt_dt"] is None or st["tt_dt"] > 0.3:
        err(f"Tooltip nicht binnen 0,3 s umgefärbt ({st['tt_dt']})")
    st["tt"].remove_from_parent()
    st["tt"] = None


def host_container():
    return pc(0).call_method("GetInventoryContainer_BPI")


def esrpg_move(src_item, dst):
    def f():
        c = host_container()
        ids = slot_ids(0)
        src = ids.index(src_item)
        item = c.call_method("GetItem", (src,))
        empty = c.call_method("GetItem", (len(ids) - 1 - ids[::-1].index(""),))   # leeres Fach = leerer Gegenstand
        c.call_method("SetItem", (dst, item))
        c.call_method("SetItem", (src, empty))
        st["move"] = (src, dst)
        print(f"{TAG} ESRPG SetItem: {src_item} Fach {src} -> {dst}")
    return f


def esrpg_move_check(item, label):
    def f():
        src, dst = st["move"]
        ids = slot_ids(0)
        print(f"{TAG} {label}: Fächer {ids[:10]}")
        if ids[dst] != item or ids[src] == item:
            err(f"{label}: Fach-Anzeige folgt ESRPG nicht ({ids[:10]})")
    return f


def s_sweep_stopped():
    st["sweeps_closed"] = state(0)["sweeps"]


def s_sweep_stopped_check():
    n = state(0)["sweeps"]
    note("Sweep-Läufe nach dem Schließen", (st["sweeps_closed"], n))
    if n != st["sweeps_closed"]:
        err(f"Sweep läuft nach dem Schließen weiter ({st['sweeps_closed']} -> {n})")


def s_chat_check():
    open_ = wid(0).get_editor_property("ChatIsOpen")
    note("Chat nach Enter", open_)
    if not open_:
        err("Enter öffnet den Chat nicht mehr")
    pc(0).get_editor_property("ManagerComponent").call_method("CloseChat_Client")


def s_pause_check():
    menu = hud(0).get_editor_property("PauseMenu")
    note("Pausenmenü nach Pos1", menu.get_class().get_name() if menu else None)
    if not menu:
        err("Pos1 öffnet das Pausenmenü nicht")
    hud(0).call_method("ClosePauseMenu")
    unreal.GameplayStatics.set_game_paused(worlds()[0], False)   # das ESRPG-Pausenmenü hält das Spiel an; Weiter-Knopf ersetzt


def s_loot_open():
    chests = [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor)
              if a.get_name().startswith("BP_Container_Crate") and a.get_components_by_class(CC_CLS)]
    cc = chests[0].get_components_by_class(CC_CLS)[0]
    hud(0).call_method("OpenContainer_BPI", (cc,))
    hud(0).call_method("OpenHUD")
    print(f"{TAG} Behälter {chests[0].get_name()} geöffnet (HUD-Funktionen, lokal)")


def s_loot_check():
    w = wid(0)
    s = (win(w.get_editor_property("OpenWindow")), w.get_editor_property("ContainerIsOpen"), str(w.get_editor_property("LootContainerWidgetBox").get_visibility()),
         str(w.get_editor_property("LootContainer").get_visibility()))
    note("Behälter-Fenster", s)
    if s[0] != BEUTE or not s[1]:
        err(f"Behälter-Fenster: {s}")
    w.call_method("AshOpenWindow", ("Zu",))


def s_death():
    hud(0).call_method("CreateDeathMenu")
    menu = hud(0).get_editor_property("DeathMenu")
    note("Todesmenü", menu.get_class().get_name() if menu else None)
    if not menu:
        err("CreateDeathMenu legt kein Todesmenü an")


def s_columns():
    box = inv(0).get_editor_property("ItemSlotsBox")
    before = box.get_editor_property("SlotsPerRow")
    n = len(box.get_editor_property("ItemSlots"))
    wid(0).call_method("SetSlotColumns", (box, 4))
    grid = box.get_editor_property("ItemSlotsGridBox")
    cells = [(grid.get_child_at(k).get_editor_property("slot").get_editor_property("row"),
              grid.get_child_at(k).get_editor_property("slot").get_editor_property("column")) for k in range(grid.get_children_count())]
    # ESRPG ResizeSlots legt neue Fächer nach SlotsPerRow an: 4 Fächer weg und wieder dazu (innerhalb der Behältergröße, sonst
    # liest UI_ItemSlot über das Ende der Items-Liste)
    container = box.get_editor_property("Container")
    inv(0).call_method("ResizeInventory", (container, n - 4))
    inv(0).call_method("ResizeInventory", (container, n))
    added = [(grid.get_child_at(k).get_editor_property("slot").get_editor_property("row"),
              grid.get_child_at(k).get_editor_property("slot").get_editor_property("column")) for k in range(n - 4, grid.get_children_count())]
    wid(0).call_method("SetSlotColumns", (box, before))
    ok = cells == [(k // 4, k % 4) for k in range(n)] and added == [(k // 4, k % 4) for k in range(n - 4, n)]
    note("Messung 6a Spaltenzahl", {"SlotsPerRow vorher": before, "Fächer": n, "4 Spalten vorhandene": cells[:6], "neu angelegte nach Resize": added,
                                   "ok": ok, "Fächer danach": len(box.get_editor_property("ItemSlots"))})
    if not ok:
        err(f"Messung 6a: Raster folgt SlotsPerRow nicht ({cells[:6]} / {added})")


def s_reparent():
    w = wid(0)
    old = inv(0)
    canvas = old.get_parent()
    z = old.get_editor_property("slot").get_z_order()
    ns = unreal.new_object(unreal.NamedSlot, outer=canvas.get_outer())   # Widget-Baum von WBP_AshHUD
    cs = canvas.add_child_to_canvas(ns)
    cs.set_position(unreal.Vector2D(58.0, 128.0))   # gleiche Stelle wie vorher: nur das Umhängen ändert sich
    cs.set_size(unreal.Vector2D(576.0, 820.0))
    cs.set_z_order(z)   # sonst liegt der Rahmen unter ESRPG UI_ItemDropBorder (Vollbild, nimmt Klicks/Ablegen an)
    old.remove_from_parent()
    ns.add_child(old)
    st["ns"] = ns
    print(f"{TAG} Inventar in NamedSlot umgehängt (Eltern jetzt {old.get_parent().get_name()}, ZOrder {z})")


def s_reparent_check():
    w = wid(0)
    same = w.get_editor_property("InventoryContainer") == st["ns"].get_child_at(0)
    vis = str(inv(0).get_visibility())
    note("Messung 6b nach dem Umhängen", {"Variable zeigt aufs umgehängte Widget": same, "Sichtbarkeit (offen)": vis, "Eltern": inv(0).get_parent().get_class().get_name()})
    if not same or "VISIBLE" not in vis:
        err(f"Messung 6b: Variable {same}, Sichtbarkeit {vis}")


def s_reparent_closed():
    vis = str(inv(0).get_visibility())
    note("Messung 6b Sichtbarkeit nach dem Schließen", vis)
    if "HIDDEN" not in vis:
        err(f"Messung 6b: Bindung hält nach dem Umhängen nicht ({vis})")


# Zeit = Echtzeit der Host-Welt (s; läuft auch im Pausenmenü weiter); MATE = nur mit Mitspieler
MATE = "Mitspieler"
STEPS = [
    (12.0, s_shell),
    # ohne Fenster: echte Tasten gehen an ESRPG (Tab -> Inventar, Q -> Emote-Menü)
    (12.2, focus_host_game),
    (12.3, press("Tab")),
    (13.4, expect(0, "Tab ohne Fenster", open=INVENTAR, inv=True)),
    (13.5, open_window(0, "Zu")),
    (14.6, expect(0, "wieder zu", open=NONE, inv=False)),
    (14.7, focus_host_game),
    (14.8, emote_mark),
    (14.9, press("Q")),
    (15.6, emote_check("Q ohne Fenster", True)),
    # Mitspieler
    (17.0, open_window(1, "Inventar"), MATE),
    (18.5, s_client_check, MATE),
    (19.5, expect(1, "Mitspieler zu", open=NONE, inv=False), MATE),
    # Host: Fenster, Sweep, ESRPG-Logik
    (19.6, open_window(0, "Inventar")),
    (20.8, s_host_open_check),
    (21.4, s_tooltip_check),
    (21.5, esrpg_move("Component_Wood", 7)),
    (22.0, esrpg_move_check("Component_Wood", "ESRPG SetItem")),
    (22.2, drag(7, 8, "Ziehen vor dem Umhängen")),
    (23.0, drag_check(7, 8, "Component_Wood", "Ziehen vor dem Umhängen")),
    # Tasten bei offenem Fenster
    (23.1, s_keys_in_window),
    (23.2, emote_mark),
    (23.3, press("Q")),
    (23.9, expect(0, "nach Q", open=INVENTAR, inv=True, focus=True)),
    (24.0, press("E")),
    (24.6, expect(0, "nach E", open=INVENTAR, inv=True, focus=True)),
    (24.7, emote_check("Q/E bei offenem Fenster", False)),
    (24.8, press("Enter")),
    (25.5, s_chat_over_window),
    (25.7, open_window(0, "Inventar")),
    (26.9, press("J")),
    (28.0, expect(0, "nach J", open=TAGEBUCH, inv=False, journal=True)),
    (28.1, press("I")),
    (29.2, expect(0, "nach I", open=INVENTAR, inv=True, journal=False)),
    (29.3, press("I")),
    (30.4, expect(0, "nach I (eigenes)", open=NONE, inv=False)),
    (30.5, s_sweep_stopped),
    (31.3, s_sweep_stopped_check),
    (31.4, open_window(0, "Inventar")),
    (32.6, press("Tab")),
    (33.5, expect(0, "nach Tab", open=NONE, inv=False)),
    (33.6, open_window(0, "Inventar")),
    (34.8, press("Escape", need_focus=True)),
    (35.7, expect(0, "nach Esc", open=NONE, inv=False)),
    # Schritt 6
    (35.9, s_columns),
    (36.0, open_window(0, "Inventar")),
    (37.2, drag(8, 9, "Ziehen vor dem Umhängen (Gegenprobe)")),
    (38.0, drag_check(8, 9, "Component_Wood", "Ziehen vor dem Umhängen (Gegenprobe)")),
    (38.2, s_reparent),
    (38.6, s_reparent_check),
    (38.8, esrpg_move("Component_Wood", 11)),
    (39.5, esrpg_move_check("Component_Wood", "Messung 6b ESRPG SetItem")),
    (39.7, drag(11, 12, "Messung 6b Ziehen")),
    (40.5, drag_check(11, 12, "Component_Wood", "Messung 6b Ziehen")),
    (40.6, open_window(0, "Zu")),
    (41.7, s_reparent_closed),
    # ESRPG-Menüs (zuletzt: danach ging in der Prüfung kein Slate-Ziehen mehr, Befund 07.10.)
    (42.0, press("Enter")),
    (42.8, s_chat_check),
    (43.1, press("Home")),
    (43.8, s_pause_check),
    (44.1, s_loot_open),
    (45.1, s_loot_check),
    (46.3, expect(0, "Behälter zu", open=NONE)),
    (46.4, s_death),
    (46.6, None),
]


def scan_log():
    # Python-Meldungen nur aus dieser Prüfung zählen: andere Sitzungen schicken während Play eigene Skripte (07.10.: apply_icons.py)
    bad = re.compile(r"Blueprint Runtime Error|Accessed None|Script Msg|AshHUD|BFL_AshUI|does not support focus|LogUMG: (Warning|Error)|"
                     r"LogSlate: (Warning|Error)|Infinite loop|LogScript: (Warning|Error)|LogPython: (Warning|Error): .*check_hud_shell")
    lines = open(LOG, encoding="utf-8", errors="replace").readlines()[log_start:]
    hits = [l.strip()[30:260] for l in lines if ("Warning" in l or "Error" in l) and bad.search(l)]
    warn = sum(1 for l in lines if "Warning:" in l or "Error:" in l)
    note("Log", f"{len(lines)} Zeilen, {warn} Warnungen/Fehler gesamt, davon aus HUD/UMG/Blueprint {len(hits)}")
    for h in hits[:8]:
        err(f"Log: {h}")


def finish():
    if st["done"]:
        return
    st["done"] = True
    for n, v in restore:
        unreal.SystemLibrary.execute_console_command(None, f"{n} {v}")
    print(f"{TAG} Lumen zurück: " + ", ".join(f"{n}={unreal.SystemLibrary.get_console_variable_string_value(n)} (vorher {v})" for n, v in restore))
    scan_log()
    if players < 2:
        err(f"nur {players} Spieler (Entwicklungslauf, Mitspieler-Teil nicht geprüft)")
    print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))


def tick(dt):
    try:
        running = les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False)
        if running:
            st["started"] = True
        elif not st["started"]:
            st["wait"] += dt
            if st["wait"] > START_TIMEOUT:
                unreal.unregister_slate_post_tick_callback(handle)
                err(f"Play startet nicht ({START_TIMEOUT:.0f} s gewartet)")
                finish()
            return
        else:
            unreal.unregister_slate_post_tick_callback(handle)
            if st["step"] < len(STEPS):
                err(f"Play endete vorzeitig bei Schritt {st['step']}")
            finish()
            return
        if not running or st["step"] >= len(STEPS):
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
        err(f"Ausnahme in Schritt {st['step']}: {e!r}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


for n, v in CVARS.items():
    unreal.SystemLibrary.execute_console_command(None, f"{n} {v}")
les.editor_request_begin_play()
handle = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet ({players} Spieler, Lumen aus)")
