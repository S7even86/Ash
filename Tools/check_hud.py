"""Prüfung Interface Task 3 (Paket 13), HUD „Hexer-Grundriss“. Urteil: ASH-HUD PASSED / ASH-HUD FAILED: <Gründe>.

Zwei Arten des Aufrufs (Editor offen, kein Play; Lumen ist während jedes Laufs über Konsolenvariablen aus, danach zurück):
1) Hauptlauf mit 2 Spielern (Play-Einstellung 2 Spieler; Host im Editor-Fenster, Mitspieler 640 × 480), im Editor:
     bash Tools/run_check.sh Tools/check_hud.py ASH-HUD
   Funktionen: HUD-Aufbau in beiden Welten (12 Ash-Widgets, Slot-Werte = HUD-Tabelle), CharacterStateBar/Minimap Collapsed,
   Fadenkreuz aus; Hunger 20 % -> Hunger-Ring Fill 0,2 + Critical; Gier 0° -> 90° -> Kompass-Streifen −512 px; Gruppe: Host
   1 Zeile mit dem Namen des Mitspielers, Mitspieler 1 Zeile mit dem Namen des Hosts; Dichte: AshSetDensity(Schlank) ->
   Meldung, Rezeptzeile, Platznamen Collapsed, Slot „AshSettings“ AshHudDensity = 1; AshPreviewDensity(Aus) -> nur Zielpunkt,
   Hinweis, Gegner, Slot unverändert, zurück auf Schlank, dann Voll; Log „+ 3× <Name>“ nach dem Aufheben (AshTestPickup ->
   OnItemPicked); „+2 Erfahrung Holz“ (AshTestXP -> AC_AshProfessions.AddProfessionXP -> AddEventMessage(Client) -> Log);
   Lichtplatz: echte Taste T (seit 19.10., F ist Nahkampf) wählt Platz 10, zweites T zurück, Hotbar 10 Plätze, Platz 10 abgesetzt; vor einer Kiste zeigt
   WBP_AshHint „[E] …“ mit Taste im Kästchen (ESRPG-Tick-Arbeit im HudTick); Lock-on auf einen
   Kampfecke-Banditen -> dessen Leiste (WBP_AshWorldCharacterState) sichtbar, bei einem anderen nicht; Schlafhinweis
   „1 von 2“, dann Schlafblende -> SetCinematic an, 8 s später HUD wieder sichtbar in der eingestellten Dichte; keine
   ESRPG-Schrift in den HUD-Teilen, kleinste Schrift ≥ 15; Log ohne neue Fehler aus HUD/UMG/Blueprint. Fix-Runde 1: echte Tasten
   7/8/9/1 (Actions aus DefaultInput.ini, nach Editor-Neustart), SetCinematic(true) von außen bleibt stehen, Gegner-Leiste 115 × 9 mit
   „Name · Stufe“, Bildrate je 30 s mit/ohne Ash-HUD ungedeckelt (t.MaxFPS 0, VSync aus, danach zurück).
   Die Tab-Taste ist seit dem 07.10. die Inventar-Taste (Tasten-Entscheidung S7even) – „Aus“ wird darum über
   AshPreviewDensity geprüft, nicht über Tab.
2) Geometrie mit 1 Spieler in einem eigenen Fenster der Auflösung (von außen, Engine-Python):
     "<Engine-Python>" Tools/check_hud.py --res 1920x1080 --full   ·   --res 3440x1440   ·   --res 1280x720   ·   --res 1680x1050   ·   --res 1205x822
   je Element Lage/Größe aus get_cached_geometry gegen die HUD-Tabelle (± 4 px × Skala; Skala = DPI-Skala des Fensters),
   Randabstände, keine Überschneidung zwischen Ash-Widgets (außer Hinweis/Zielpunkt), kleinste Schrift ≥ 15, keine
   ESRPG-Schrift; --full zusätzlich Bildrate über je 30 s mit und ohne Ash-HUD (AshHud 0/1, Differenz ≤ 2) und die Dichte
   nach einem Neustart von Play (Schlank bleibt; danach zurück auf Voll).
Die Prüfung speichert nichts außer dem Einstellungs-Slot (am Ende wieder Voll) und wechselt die Karte nicht.
REGEL (Absturz 07.10., 22:09): auf Widgets von Widget-Komponenten (Welt-Widgets, z. B. StateWidget der Gegner) aus Python nie
BFL_AshUI.ScreenRect, LocalToViewport, get_cached_geometry oder get_viewport_scale aufrufen – der Editor stürzte dabei in
PythonScriptPlugin ab (Nullzeiger). Maße solcher Widgets misst das Widget selbst und legt sie in eine Variable (BarSize); Python liest
nur die Variable. ScreenRect nur für Widgets im Spieler-Viewport (HUD).
"""
import json
import os
import re
import sys

TAG = "ASH-HUD"
ARGS = "G:/Game/Ash/Saved/check_hud_args.json"
# aktives Log (Ash_2.log, wenn Ash.log beim Editor-Start von einem anderen Programm gehalten wurde)
LOG = max(("G:/Game/Ash/Saved/Logs/Ash.log", "G:/Game/Ash/Saved/Logs/Ash_2.log"), key=lambda f: os.path.getmtime(f) if os.path.exists(f) else 0)

try:
    import unreal
except ImportError:
    unreal = None


# =====================================================================================================================
# Teil A: Ablauf von außen (Engine-Python): Fenster-Play mit 1 Spieler starten, Prüfung im Editor laufen lassen, zurücksetzen
# =====================================================================================================================
def driver():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import argparse
    import time
    sys.path.insert(0, "G:/Game/Tools")
    import ui_shot as us
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default="1920x1080")
    ap.add_argument("--full", action="store_true")
    a = ap.parse_args()
    w, h = (int(v) for v in a.res.lower().split("x"))
    before = json.loads(us.editor(f"""import json, unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("{TAG}: Play läuft schon")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
old = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "NewWindowWidth", "NewWindowHeight", "NewWindowPosition"])))
old["cvars"] = {{n: unreal.SystemLibrary.get_console_variable_string_value(n) for n in ("r.Lumen.DiffuseIndirect.Allow", "r.Lumen.Reflections.Allow")}}
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({{"PlayNumberOfClients": 1, "NewWindowWidth": {w}, "NewWindowHeight": {h}, "NewWindowPosition": {{"x": 40, "y": 40}}}})))
for n in old["cvars"]:
    unreal.SystemLibrary.execute_console_command(None, n + " 0")
print(json.dumps(old))
""").strip().splitlines()[-1])
    lines, verdicts, mcp = [], [], None

    def run(mode):
        """Play im Fenster, Prüfung im Editor, warten auf deren Urteil im Log (höchstens 4 min)"""
        nonlocal mcp
        json.dump({"mode": mode, "res": [w, h], "full": a.full}, open(ARGS, "w"))
        start = sum(1 for _ in open(LOG, encoding="utf-8", errors="replace"))
        mcp = mcp or us.Mcp()
        mcp.call("EditorToolset.EditorAppToolset", "StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 6}})
        us.editor("exec(open('G:/Game/Tools/check_hud.py', encoding='utf-8').read())")
        for _ in range(120):
            new = [l for l in open(LOG, encoding="utf-8", errors="replace").readlines()[start:] if f"{TAG} " in l and "LogPython" in l]
            done = [l for l in new if re.search(rf"{TAG} (PASSED|FAILED)", l)]
            if done:
                break
            time.sleep(2)
        else:
            new, done = new, [f"{TAG} FAILED: kein Urteil nach 4 min ({mode})"]
        lines.extend(l.split("LogPython: ", 1)[-1].rstrip() for l in new)
        verdicts.append(done[-1].split("LogPython: ", 1)[-1].rstrip())
        mcp.call("EditorToolset.EditorAppToolset", "StopPIE", {})
        time.sleep(4)

    try:
        run("geo")
        if a.full and "PASSED" in verdicts[-1]:
            run("persist")
    except Exception as e:
        verdicts.append(f"{TAG} FAILED: {e}")
    finally:
        try:
            if mcp is not None:
                mcp.call("EditorToolset.EditorAppToolset", "StopPIE", {})
        except Exception:
            pass
        time.sleep(3)
        restored = us.editor(f"""import json, unreal
old = json.loads(r'''{json.dumps(before)}''')
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
cvars = old.pop("cvars")
cfg.call_method("SetSectionProperties", ("Editor", "LevelEditor", "PlayIn", json.dumps(old)))
for n, v in cvars.items():
    unreal.SystemLibrary.execute_console_command(None, n + " " + v)
print("{TAG} Einstellungen wieder hergestellt:", cfg.call_method("GetSectionPropertyValues", ("Editor", "LevelEditor", "PlayIn", ["PlayNumberOfClients", "NewWindowWidth", "NewWindowHeight"])),
      "Lumen", [unreal.SystemLibrary.get_console_variable_string_value(n) for n in cvars])
""").strip().splitlines()[-1]
        if os.path.exists(ARGS):
            os.remove(ARGS)
    for l in lines:
        if not re.search(rf"{TAG} (PASSED|FAILED)", l):
            print(l[:400])
    print(restored)
    bad = [v for v in verdicts if "PASSED" not in v]
    print(f"{TAG} PASSED ({a.res}{', full' if a.full else ''})" if not bad and verdicts else f"{TAG} FAILED: " + " | ".join(v.split("FAILED:", 1)[-1].strip() for v in bad))
    return 0 if not bad else 1


# =====================================================================================================================
# Teil B: Prüfung im Editor (Slate-Takt; Schritte nach der Echtzeit der Host-Welt)
# =====================================================================================================================
if unreal is not None:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    try:
        cfg_args = json.load(open(ARGS))
    except Exception:
        cfg_args = {"mode": "main"}
    MODE = cfg_args["mode"]
    if MODE == "main" and les.is_in_play_in_editor():
        raise RuntimeError(f"{TAG}: Play läuft schon – erst beenden")
    HUDDIR = "/Game/Ash/UI/HUD"
    load_cls = lambda p: unreal.load_asset(p).generated_class()
    HUD_CLS, WBP_CLS = load_cls("/Game/Ash/Core/BP_AshHUD"), load_cls("/Game/Ash/UI/WBP_AshHUD")
    SURV_CLS, STATE_CLS = load_cls("/Game/Ash/UI/WBP_AshSurvivalInfo"), load_cls(f"{HUDDIR}/WBP_AshWorldCharacterState")
    LOG_CLS = load_cls(f"{HUDDIR}/WBP_AshLogLine")
    FAT_CLS, LOCK_CLS = load_cls("/Game/Ash/Systems/Survival/AC_AshFatigue"), load_cls("/Game/Ash/Systems/Combat/AC_AshLockOn")
    CHAR_CLS = load_cls("/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player")
    BANDIT_CLS = load_cls("/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base")
    ESRPG_FONT = "F_ESRPG__RU_EN__Font"
    ASHW = ["WBP_AshVitals", "WBP_AshStatusRings", "WBP_AshParty", "WBP_AshCompass", "WBP_AshPinnedRecipe", "WBP_AshHotbarLabels",
            "WBP_AshToolBox", "WBP_AshKeyHints", "WBP_AshReticle", "WBP_AshHint", "WBP_AshSleepHint", "WBP_AshManaFrame"]
    # HUD-Tabelle (Brief Task 3): Slot-Werte in UI_HUD: Anker, Ausrichtung, Position, Größe (None = automatisch)
    LAYOUT = {
        "WBP_AshVitals": ((0, 0), (0, 0), (42, 38), None), "WBP_AshStatusRings": ((0, 0), (0, 0), (161, 134), None),
        "WBP_AshParty": ((0, 0), (0, 0), (46, 204), None), "WBP_AshCompass": ((0.5, 0), (0.5, 0), (0, 23), (538, 50)),
        "WBP_AshHotbarLabels": ((0.5, 1), (0.5, 1), (0, -20), (891, 103)), "WBP_AshToolBox": ((1, 1), (1, 1), (-42, -165), None),
        "WBP_AshKeyHints": ((1, 1), (1, 1), (-46, -50), None), "WBP_AshReticle": ((0.5, 0.5), (0.5, 0.5), (0, 0), (9, 9)),
        "WBP_AshHint": ((0.5, 0.5704), (0.5, 0), (0, 0), None), "WBP_AshSleepHint": ((0.5, 0.5704), (0.5, 0), (0, 0), None),
        "ActiveStatusEffectsBox": ((0, 0), (0, 0), (446, 134), None), "EventMessagesBox": ((0.5, 0), (0.5, 0), (0, 88), None),
        "PickedItemsBox": ((0, 1), (0, 1), (42, -50), None), "HotBar": ((0.5, 1), (0.5, 1), (0, -42), None),
        "ActiveQuests": ((1, 0), (1, 0), (-42, 165), None),
    }
    # Geometrie (1080p-Raster): Element -> (Anker, Ausrichtung, Position, Größe oder None)
    GEO = {
        "Medallion": ((0, 0), (0, 0), (42, 38), (108, 108)), "HealthBar": ((0, 0), (0, 0), (142, 69), (346, 27)),
        "StaminaBar": ((0, 0), (0, 0), (177, 108), (192, 13)), "Rings": ((0, 0), (0, 0), (161, 134), (274, 46)),
        "Compass": ((0.5, 0), (0.5, 0), (0, 23), (538, 50)), "Pill": ((1, 0), (1, 0), (-42, 42), None),
        "Hotbar": ((0.5, 1), (0.5, 1), (0, -42), (891, 81)), "Log": ((0, 1), (0, 1), (42, -50), None),
        "ToolBox": ((1, 1), (1, 1), (-42, -165), None), "KeyHints": ((1, 1), (1, 1), (-46, -50), None),
        "Reticle": ((0.5, 0.5), (0.5, 0.5), (0, 0), (9, 9)), "Pinned": ((1, 0), (1, 0), (-42, 173), None),
        "StatusEffects": ((0, 0), (0, 0), (446, 134), None),
    }
    CVARS = {"r.Lumen.DiffuseIndirect.Allow": "0", "r.Lumen.Reflections.Allow": "0"}
    restore = [(n, unreal.SystemLibrary.get_console_variable_string_value(n)) for n in CVARS]
    log_start = sum(1 for _ in open(LOG, encoding="utf-8", errors="replace"))
    slate = unreal.get_default_object(unreal.SlateInspectorToolset)
    cfgset = unreal.get_default_object(unreal.ConfigSettingsToolset)
    players = json.loads(cfgset.call_method("GetSectionPropertyValues", ("Editor", "LevelEditor", "PlayIn", ["PlayNumberOfClients"])))["PlayNumberOfClients"]
    st = {"step": 0, "started": MODE != "main", "done": False, "errs": [], "wait": 0.0, "frames": 0}

    def err(text):
        st["errs"].append(text)
        print(f"{TAG} FEHLER {text}")

    def note(key, value):
        print(f"{TAG} {key}: {value}")

    def worlds():
        return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)

    def pc(i):
        return unreal.GameplayStatics.get_player_controller(worlds()[i], 0)

    def wid(i):
        return pc(i).get_hud().get_editor_property("HUD")

    def key(name):
        k = unreal.Key()
        k.import_text(name)
        return k

    def vis(w):
        return str(w.get_visibility()).split(".")[-1].split(":")[0].replace(">", "")

    def enum_val(v):
        return v.value if hasattr(v, "value") else int(v)

    def text_of(t):
        return str(t.get_text())

    def comp(actor, cls):
        return actor.get_component_by_class(cls)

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

    def hud_roots(i):
        w = wid(i)
        roots = [w.get_editor_property(n) for n in ASHW]
        roots += [w.get_editor_property(n) for n in ("HotBar", "ActiveStatusEffectsBox", "EventMessagesBox", "PickedItemsBox", "ActiveQuests",
                                                     "DurabilityBar", "GrowthBar", "Chat")]
        roots += [x for x in unreal.ObjectIterator(SURV_CLS) if x.get_world() == worlds()[i]]
        return [r for r in roots if r is not None]

    def texts_under(i, roots):
        world = worlds()[i]
        return [t for t in unreal.ObjectIterator(unreal.TextBlock) if t.get_world() == world and any(descendant(t, r) for r in roots)]

    def check_fonts(i):
        texts = texts_under(i, hud_roots(i))
        esrpg = [t.get_name() for t in texts if (t.get_editor_property("font").font_object or t).get_name() == ESRPG_FONT]
        small = [(t.get_name(), t.get_editor_property("font").size) for t in texts if t.get_editor_property("font").size < 14.99]
        note(f"Schrift Welt {i + 1}", f"{len(texts)} Textblöcke in HUD-Teilen, ESRPG-Schrift {len(esrpg)}, kleiner als 15: {len(small)}")
        if not texts or esrpg:
            err(f"Welt {i + 1}: ESRPG-Schrift in HUD-Teilen {esrpg[:6]}")
        if small:
            err(f"Welt {i + 1}: Schrift unter 15 {small[:6]}")

    def slot_values(widget):
        s = widget.get_editor_property("slot")
        a, al, p, sz = s.get_anchors().minimum, s.get_alignment(), s.get_position(), s.get_size()
        return (round(a.x, 4), round(a.y, 4)), (al.x, al.y), (p.x, p.y), (None if s.get_auto_size() else (sz.x, sz.y))

    def check_layout(i):
        w = wid(i)
        bad = {}
        for name, want in LAYOUT.items():
            got = slot_values(w.get_editor_property(name))
            norm = lambda v: tuple(tuple(float(x) for x in t) if t is not None else None for t in v)
            g, wv = norm(got), norm(want)
            if g[:3] != wv[:3] or (wv[3] is not None and g[3] != wv[3]):   # Größe nur, wo die Tabelle eine nennt
                bad[name] = (got, want)
        note(f"Anordnung Welt {i + 1}", f"{len(LAYOUT) - len(bad)} von {len(LAYOUT)} Slots wie die HUD-Tabelle")
        for k, v in bad.items():
            err(f"Welt {i + 1} Slot {k}: ist {v[0]}, soll {v[1]}")

    def hotbar_slots(i):
        return wid(i).get_editor_property("HotBar").get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots")

    def s_build():
        for i in range(len(worlds())):
            h, w = pc(i).get_hud(), wid(i)
            if not h or h.get_class() != HUD_CLS or not w or w.get_class() != WBP_CLS:
                err(f"Welt {i + 1}: HUD {h and h.get_class().get_name()}, Widget {w and w.get_class().get_name()}")
                continue
            missing = [n for n in ASHW if w.get_editor_property(n) is None]
            if missing:
                err(f"Welt {i + 1}: Ash-Widgets fehlen {missing}")
            hidden = {n: vis(w.get_editor_property(n)) for n in ("CharacterStateBar", "Minimap", "CrosshairImage", "SelectedItemLabel")}
            note(f"ausgeblendet Welt {i + 1}", hidden)
            if hidden["CharacterStateBar"] != "COLLAPSED" or hidden["Minimap"] != "COLLAPSED" or hidden["CrosshairImage"] not in ("HIDDEN", "COLLAPSED"):
                err(f"Welt {i + 1}: ESRPG-Teile nicht aus {hidden}")
            check_layout(i)
            slots = hotbar_slots(i)
            cells = [(s.get_editor_property("slot").get_editor_property("row"), s.get_editor_property("slot").get_editor_property("column"),
                      s.get_editor_property("slot").get_editor_property("padding").left) for s in slots]
            note(f"Schnellleiste Welt {i + 1}", f"{len(slots)} Plätze, Platz 10 {cells[-1] if cells else None}")
            if len(slots) != 10 or cells[-1] != (0, 9, 81.0) or any(c[0] != 0 for c in cells):
                err(f"Welt {i + 1}: Schnellleiste {len(slots)} Plätze {cells}")
            check_fonts(i)
        built = sum(1 for l in open(LOG, encoding="utf-8", errors="replace").readlines()[log_start:] if "Ash: HUD-Gerüst" in l)
        note("AshBuild im Log", built)

    def s_hunger_set():
        pawn = pc(0).get_controlled_pawn()
        st["hunger0"] = pawn.get_editor_property("Hunger")
        pawn.call_method("ChangeHunger", (20.0 - st["hunger0"], False))

    def s_hunger_check():
        pawn = pc(0).get_controlled_pawn()
        ring = wid(0).get_editor_property("WBP_AshStatusRings").get_editor_property("RingHunger")
        fill, crit = ring.get_editor_property("Fill"), ring.get_editor_property("Critical")
        note("Hunger 20 %", {"Hunger": round(pawn.get_editor_property("Hunger"), 1), "Ring Fill": round(fill, 3), "Critical": crit})
        if abs(fill - 0.2) > 0.02 or not crit:
            err(f"Hunger-Ring Fill {fill:.3f} (soll 0,2), Critical {crit}")
        pawn.call_method("ChangeHunger", (st["hunger0"] - pawn.get_editor_property("Hunger"), False))

    def set_yaw(yaw):
        def f():
            c = pc(0)
            r = c.get_control_rotation()
            c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=r.pitch, yaw=yaw))
        return f

    def strip_x():
        canvas = wid(0).get_editor_property("WBP_AshCompass").get_editor_property("Canvas")
        return canvas.get_child_at(0).get_editor_property("slot").get_position().x

    def s_compass_0():
        st["x0"] = strip_x()

    def s_compass_90():
        x1 = strip_x()
        yaw = wid(0).get_editor_property("WBP_AshCompass").get_editor_property("Yaw")
        note("Kompass Streifen bei Gier 0°/90°", {"x0": round(st["x0"], 1), "x90": round(x1, 1), "Verschiebung": round(x1 - st["x0"], 1), "Gier": round(yaw, 1)})
        if abs((x1 - st["x0"]) + 512.0) > 3.0:
            err(f"Kompass-Streifen um {x1 - st['x0']:.1f} px verschoben (soll −512)")

    def party_names(i):
        party = wid(i).get_editor_property("WBP_AshParty")
        rows = [party.get_editor_property(f"Row{k}") for k in range(3)]
        return party.get_editor_property("Count"), [text_of(r.get_editor_property("NameText")) for r in rows if vis(r) != "COLLAPSED"]

    def s_party():
        if len(worlds()) < 2:
            return
        names = [pc(i).get_editor_property("player_state").get_player_name() for i in range(2)]
        host, mate = party_names(0), party_names(1)
        note("Gruppe", {"Host sieht": host, "Mitspieler sieht": mate, "Namen": names})
        if host != (1, [names[1]]) or mate != (1, [names[0]]):
            err(f"Gruppe: Host {host}, Mitspieler {mate}, erwartet je 1 Zeile mit dem anderen Namen {names}")

    def saved_density():
        save = unreal.GameplayStatics.load_game_from_slot("AshSettings", 0)
        return enum_val(save.get_editor_property("AshHudDensity")) if save else None

    def density_state(i):
        w = wid(i)
        labels = w.get_editor_property("WBP_AshHotbarLabels").get_editor_property("Names")
        return {"Dichte": enum_val(w.get_editor_property("Density")), "Meldung": vis(w.get_editor_property("EventMessagesBox")),
                "Rezept": vis(w.get_editor_property("WBP_AshPinnedRecipe")), "Namen": vis(labels[0]) if labels else None,
                "Kreise schlank": w.get_editor_property("WBP_AshStatusRings").get_editor_property("Slim"),
                "Vitals": vis(w.get_editor_property("WBP_AshVitals")), "Schnellleiste": vis(w.get_editor_property("HotBar")),
                "Zielpunkt": vis(w.get_editor_property("WBP_AshReticle")), "Hinweis": vis(w.get_editor_property("WBP_AshHint")),
                "Slot": saved_density()}

    def call(i, fn, *a):
        def f():
            wid(i).call_method(fn, tuple(a))
        return f

    def expect_density(label, want):
        def f():
            s = density_state(0)
            note(label, s)
            bad = {k: (s[k], v) for k, v in want.items() if s[k] != v}
            if bad:
                err(f"{label}: {bad} (ist, soll)")
        return f

    def log_lines(i):
        box = wid(i).get_editor_property("PickedItemsBox")
        return [text_of(c.get_editor_property("LineText")) for c in [box.get_child_at(k) for k in range(box.get_children_count())]
                if c.get_class() == LOG_CLS]

    def s_pickup_check():
        lines = log_lines(0)
        note("Log nach dem Aufheben", lines)
        if not lines or not re.match(r"^\+ 3× \S", lines[-1]):
            err(f"Log-Zeile nach dem Aufheben von 3 Steinen: {lines} (soll „+ 3× <Name>“)")

    def s_xp_check():
        lines = log_lines(0)
        note("Log nach Berufs-Erfahrung", lines)
        if not any(l.startswith("+2 Erfahrung Holz") for l in lines):
            err(f"keine Log-Zeile „+2 Erfahrung Holz“: {lines}")
        msgs = [c for c in [wid(0).get_editor_property("EventMessagesBox").get_child_at(k)
                            for k in range(wid(0).get_editor_property("EventMessagesBox").get_children_count())]]
        if any("+2 Erfahrung" in text_of(m.get_editor_property("TextLabel")) for m in msgs if m):
            err("Erfahrungs-Meldung steht zusätzlich oben in der Meldungsliste")

    def focus_game():
        unreal.WidgetLibrary.set_input_mode_game_only(pc(0))

    def press(k):
        def f():
            slate.call_method("PressKey", (k,))
        return f

    def selected():
        return wid(0).call_method("SelectedSlot")

    def s_light_mark():
        st["sel0"] = selected()

    def s_light_1():
        st["sel1"] = selected()
        note("Taste T", {"vorher": st["sel0"], "nach T": st["sel1"]})
        if st["sel1"] != 9:
            err(f"Taste T wählt nicht den Lichtplatz (Platz {st['sel1']})")

    def s_light_2():
        s2 = selected()
        note("zweites T", {"zurück auf": s2, "erwartet": st["sel0"] if st["sel0"] >= 0 else "abgewählt (-1)"})
        if s2 != st["sel0"]:
            err(f"zweites T: Platz {s2}, erwartet {st['sel0']}")

    def s_hint_place():
        """vor die erste Kiste (immer dieselbe, nach Namen), 220 cm westlich, Blick nach Osten (+X) auf den Kistendeckel: ESRPG setzt den
        Interaktionstext, WBP_AshHint zeigt ihn mit Taste im Kästchen. Die Blickrichtung kommt nicht aus der Kamera (die steht im selben
        Bild noch am alten Platz – Fehlschlag 07.10.), sondern fest +X."""
        pawn = pc(0).get_controlled_pawn()
        st.setdefault("home", pawn.get_actor_location())
        chests = sorted([a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor) if a.get_name().startswith("BP_Container_Crate")],
                        key=lambda a: a.get_name())
        # 10.10.: auf dem umgebauten Testgelände stand vor der ersten Kiste ein Objekt (Ziel StaticMeshActor) – jetzt die erste
        # Kiste und Seite, von der aus ein Strahl aus Augenhöhe frei auf die Kiste trifft
        for c in chests:
            t = c.get_actor_location()
            for dx, dy, yaw in ((-220.0, 0.0, 0.0), (220.0, 0.0, 180.0), (0.0, -220.0, 90.0), (0.0, 220.0, -90.0)):
                eye = unreal.Vector(t.x + dx, t.y + dy, t.z + 150.0)
                hit = unreal.SystemLibrary.line_trace_single(worlds()[0], eye, unreal.Vector(t.x, t.y, t.z + 30.0), unreal.TraceTypeQuery.ECC_VISIBILITY,
                                                             False, [pawn], unreal.DrawDebugTrace.NONE, True)
                if hit and hit.to_tuple()[9] == c:
                    st["hint_chest"] = c.get_name()
                    pawn.set_actor_location(unreal.Vector(t.x + dx, t.y + dy, t.z + 90.0), False, True)
                    pc(0).set_control_rotation(unreal.Rotator(roll=0.0, pitch=-25.0, yaw=yaw))
                    return
        st["hint_chest"] = "keine Kiste frei erreichbar"

    def hint_state():
        h, target = wid(0).get_editor_property("WBP_AshHint"), wid(0).get_editor_property("TargetActor")
        return {"Kasten": vis(h.get_editor_property("Frame")), "Taste": text_of(h.get_editor_property("KeyText")), "Text": text_of(h.get_editor_property("HintText")),
                "ESRPG-Text (unsichtbar)": text_of(wid(0).get_editor_property("InteractionTextLabel")), "Ziel": target.get_name() if target else None}

    def s_hint_try():
        """erster Blick nach 1,8 s; hat ESRPG noch kein Ziel, einmal neu ausrichten (die Interaktions-Abfrage läuft im Takt)"""
        if hint_state()["Kasten"] == "COLLAPSED":
            note("Interaktions-Hinweis (1. Versuch, neu ausgerichtet)", hint_state())
            s_hint_place()

    def s_hint_check():
        got = hint_state()
        got["Kiste"] = st.get("hint_chest")
        note("Interaktions-Hinweis vor einer Kiste", got)
        if got["Kasten"] == "COLLAPSED" or got["Taste"] != "E" or not got["Text"]:
            err(f"Interaktions-Hinweis: {got}")
        pc(0).get_controlled_pawn().set_actor_location(st.pop("home"), False, True)

    def kampfecke():
        bandits = [a for a in unreal.GameplayStatics.get_all_actors_with_tag(worlds()[0], "AshKampfecke") if unreal.MathLibrary.class_is_child_of(a.get_class(), BANDIT_CLS)]
        return sorted(bandits, key=lambda a: a.get_name())

    def s_lock_on():
        bandits = kampfecke()
        if len(bandits) < 2:
            err(f"zu wenige Kampfecke-Banditen ({len(bandits)})")
            return
        target, other = bandits[0], bandits[-1]
        pawn = pc(0).get_controlled_pawn()
        t = target.get_actor_location()
        o = other.get_actor_location()
        away = unreal.Vector(t.x - o.x, t.y - o.y, 0.0)
        away = away * (1.0 / max(away.length(), 1.0))
        st["home"] = pawn.get_actor_location()
        # zwischen Ziel und anderem Banditen, Blick zum Ziel: der andere steht im Rücken (nicht im Blickkegel)
        pawn.set_actor_location(unreal.Vector(t.x - away.x * 450.0, t.y - away.y * 450.0, t.z + 60.0), False, True)
        look = unreal.MathLibrary.find_look_at_rotation(pawn.get_actor_location(), t)
        pc(0).set_control_rotation(unreal.Rotator(roll=0.0, pitch=-10.0, yaw=look.yaw))
        st["lock"] = (target, other)

    def s_lock_toggle():
        comp(pc(0).get_controlled_pawn(), LOCK_CLS).call_method("ToggleLockOn")

    def s_lock_check():
        lock = comp(pc(0).get_controlled_pawn(), LOCK_CLS)
        locked = lock.get_editor_property("LockedTarget")
        # die Banditen der Kampfecke bewegen sich (KI): jeder von ihnen darf das Ziel sein; die übrigen dürfen keine Leiste zeigen
        bandits = kampfecke()
        if locked is None or locked not in bandits:
            err(f"Lock-on erfasst keinen Kampfecke-Banditen ({locked and locked.get_name()})")
        else:
            mine = locked.get_editor_property("StateWidget")
            rest = {b.get_name(): b.get_editor_property("StateWidget").is_visible() for b in bandits if b != locked}
            cls = mine.get_widget().get_class().get_name() if mine.get_widget() else None
            note("Lock-on Leisten", {"erfasst": locked.get_name(), "sichtbar": mine.is_visible(), "andere sichtbar": rest})
            if not mine.is_visible() or any(rest.values()) or cls != "WBP_AshWorldCharacterState_C":
                err(f"Lock-on-Leiste: erfasster sichtbar {mine.is_visible()}, andere {rest}, Widget {cls}")
            if mine.get_widget():
                # Größe misst das Widget selbst (BarSize, Widget-Einheiten); kein ScreenRect/LocalToViewport auf Welt-Widgets (Kopf)
                size = mine.get_widget().get_editor_property("BarSize")
                label = text_of(mine.get_widget().get_editor_property("CharacterNameLabel"))
                note("Gegner-Leiste", {"Leiste (Widget-Einheiten)": (round(size.x, 1), round(size.y, 1)), "soll": (115, 9), "Name": label})
                if abs(size.x - 115.0) > 1.0 or abs(size.y - 9.0) > 1.0:
                    err(f"Gegner-Leiste {size.x:.1f}×{size.y:.1f}, soll 115×9")
                if " · Stufe " not in label:
                    err(f"Gegner-Name ohne Stufe: „{label}“")
            lock.call_method("ToggleLockOn")
        # zurück an den Startplatz (sonst greifen die Banditen die schlafende Figur an)
        pc(0).get_controlled_pawn().set_actor_location(st["home"], False, True)

    def s_cine_external():
        """SetCinematic von anderer Stelle (Vision, Tod) darf der Blenden-Abgleich nicht zurücksetzen"""
        wid(0).call_method("SetCinematic", (True,))

    def s_cine_external_check():
        got = cinematic(0)
        note("SetCinematic(true) von außen nach 0,6 s (Cinematic, Deckkraft)", got)
        if not got[0] or got[1] > 0.01:
            err(f"äußeres SetCinematic wurde zurückgesetzt: {got}")
        wid(0).call_method("SetCinematic", (False,))

    def key_check(label, want):
        def f():
            got = selected()
            note(f"Taste {label}", {"Platz": got, "erwartet": want})
            if got != want:
                err(f"Taste {label}: Platz {got}, erwartet {want} (Actions Hotbar7–9 aus DefaultInput.ini wirken erst nach Editor-Neustart)")
        return f

    def cinematic(i):
        w = wid(i)
        return w.get_editor_property("Cinematic"), round(w.get_editor_property("WBP_AshVitals").get_render_opacity(), 2)

    def s_night():
        unreal.SystemLibrary.execute_console_command(worlds()[0], "ke * SetTimeOfDay 22")

    def sleep(which):
        def f():
            chars = [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], CHAR_CLS)]
            host_pawn = pc(0).get_controlled_pawn()
            for c in chars:
                if (which == "host") == (c == host_pawn):
                    comp(c, FAT_CLS).call_method("ToggleSleep", (None, 1.0))
        return f

    def s_sleep_hint():
        h = wid(0).get_editor_property("WBP_AshSleepHint")
        frame, txt = h.get_editor_property("Frame"), text_of(h.get_editor_property("SleepText"))
        note("Schlafhinweis", {"sichtbar": vis(frame), "Text": txt})
        want = f"1 von {len(worlds())}"
        if vis(frame) == "COLLAPSED" or want not in txt:
            err(f"Schlafhinweis {vis(frame)} „{txt}“, erwartet „… {want} …“")

    def s_fade_on():
        got = [cinematic(i) for i in range(len(worlds()))]
        note("während der Schlafblende (Cinematic, Deckkraft)", got)
        if not all(c for c, _ in got):
            err(f"SetCinematic nicht an während der Schlafblende: {got}")

    def s_fade_off():
        got = [cinematic(i) for i in range(len(worlds()))]
        dens = [enum_val(wid(i).get_editor_property("Density")) for i in range(len(worlds()))]
        vit = [vis(wid(i).get_editor_property("WBP_AshVitals")) for i in range(len(worlds()))]
        note("nach der Schlafblende (Cinematic, Deckkraft / Dichte / Vitals)", (got, dens, vit))
        if any(c or o < 0.99 for c, o in got) or any(v == "COLLAPSED" for v in vit):
            err(f"HUD nach der Schlafblende nicht zurück: {got} {vit}")

    # ---------- Geometrie (1-Spieler-Fenster) ----------
    BFL_UI = unreal.get_default_object(load_cls("/Game/Ash/Core/BFL_AshUI"))

    def rect(w):
        """Pixel-Rechteck in der Ansicht (BFL_AshUI.ScreenRect: FGeometry ist aus Python nicht lesbar)"""
        try:   # Welt-Kontext steht je nach Kompilierstand vor oder hinter dem Widget (beides gesehen 07.10.)
            pos, size = BFL_UI.call_method("ScreenRect", (worlds()[0], w))
        except Exception:
            pos, size = BFL_UI.call_method("ScreenRect", (w, worlds()[0]))
        return (pos.x, pos.y, size.x, size.y)

    def leaves():
        w = wid(0)
        v = w.get_editor_property("WBP_AshVitals")
        pill = next(x for x in unreal.ObjectIterator(SURV_CLS) if x.get_world() == worlds()[0] and x.is_in_viewport())
        out = {"Medallion": v.get_editor_property("Medallion"), "HealthBar": v.get_editor_property("HealthBar"),
               "HealthText": v.get_editor_property("HealthText"), "StaminaBar": v.get_editor_property("StaminaBar"),
               "StaminaText": v.get_editor_property("StaminaText"), "Rings": w.get_editor_property("WBP_AshStatusRings"),
               "Compass": w.get_editor_property("WBP_AshCompass"), "Pill": pill.get_editor_property("Pill"),
               "Hotbar": w.get_editor_property("HotBar"), "KeyHints": w.get_editor_property("WBP_AshKeyHints"),
               "Reticle": w.get_editor_property("WBP_AshReticle")}
        if w.get_editor_property("PickedItemsBox").get_children_count():
            out["Log"] = w.get_editor_property("PickedItemsBox")
        if vis(w.get_editor_property("WBP_AshToolBox").get_editor_property("Frame")) != "COLLAPSED":
            out["ToolBox"] = w.get_editor_property("WBP_AshToolBox")
        if vis(w.get_editor_property("WBP_AshPinnedRecipe").get_editor_property("RecipeText")) != "COLLAPSED":
            out["Pinned"] = w.get_editor_property("WBP_AshPinnedRecipe")
        if w.get_editor_property("ActiveStatusEffectsBox").get_children_count():
            out["StatusEffects"] = w.get_editor_property("ActiveStatusEffectsBox")
        return out

    def s_geo_prepare():
        w = wid(0)
        w.call_method("AshTestPickup", ("Component_Stone", 3))
        w.get_editor_property("WBP_AshPinnedRecipe").set_editor_property("PinnedRow", "Character_StoneHatchet", unreal.PropertyAccessChangeNotifyMode.NEVER)

    def s_geometry():
        world = worlds()[0]
        vp = unreal.WidgetLayoutLibrary.get_viewport_size(world)
        s = unreal.WidgetLayoutLibrary.get_viewport_scale(world)
        W, H = vp.x, vp.y
        note("Fenster", {"Ansicht": (round(W), round(H)), "DPI-Skala": round(s, 4), "soll": cfg_args.get("res")})
        want = cfg_args.get("res", [W, H])
        if abs(W - want[0]) > 4 or abs(H - want[1]) > 4:   # das schwebende Play-Fenster hat 0–2 px mehr Ansicht
            err(f"Ansicht {W:.0f}×{H:.0f}, erwartet {want}")
        tol = 4.0 * s
        parts = leaves()
        missing = [k for k, v in parts.items() if not isinstance(v, unreal.Widget)]
        for k in missing:
            err(f"Element {k} fehlt ({parts[k]!r})")
        got = {k: rect(v) for k, v in parts.items() if k not in missing}
        bad = []
        for name, (anc, al, pos, size) in GEO.items():
            if name not in got:
                continue
            x, y, w_, h_ = got[name]
            lw, lh = (size if size else (w_ / s, h_ / s))
            ex = (anc[0] * W / s + pos[0] - al[0] * lw) * s
            ey = (anc[1] * H / s + pos[1] - al[1] * lh) * s
            if name == "Pinned":   # direkt unter dem Quest-Block (Quests unsichtbar: 165 + 8)
                q = wid(0).get_editor_property("ActiveQuests")
                ey += (rect(q)[3] if q.is_visible() else 0.0)
            dev = [abs(x - ex), abs(y - ey)] + ([abs(w_ - size[0] * s), abs(h_ - size[1] * s)] if size else [])
            if max(dev) > tol:
                bad.append(f"{name} ist ({x:.0f},{y:.0f},{w_:.0f}×{h_:.0f}) soll ({ex:.0f},{ey:.0f}{f',{size[0] * s:.0f}×{size[1] * s:.0f}' if size else ''})")
        note("Geometrie", f"{len(GEO) - len(bad)} geprüft ok, Elemente: {sorted(got)}")
        for b in bad:
            err(f"Lage {b} (± {tol:.1f} px)")
        # Randabstände (42 px × Skala; Tasten 46/50, Log 50 laut Tabelle)
        m = 42.0 * s
        margins = {"links Medaillon": got["Medallion"][0], "oben Pille": got["Pill"][1], "rechts Pille": W - got["Pill"][0] - got["Pill"][2],
                   "unten Schnellleiste": H - got["Hotbar"][1] - got["Hotbar"][3]}
        if "ToolBox" in got:
            margins["rechts Werkzeug"] = W - got["ToolBox"][0] - got["ToolBox"][2]
        note("Randabstände (px)", {k: round(v, 1) for k, v in margins.items()})
        for k, v in margins.items():
            if abs(v - m) > tol:
                err(f"Randabstand {k} {v:.1f} px, soll {m:.1f}")
        # keine Überschneidung zwischen Ash-Widgets (außer Hinweis/Zielpunkt); Teile desselben Widgets (WBP_AshVitals: Leiste
        # beginnt laut Tabelle unter dem Medaillon) zählen nicht
        names = [k for k in got if k != "Reticle"]
        same = {"Medallion", "HealthBar", "HealthText", "StaminaBar", "StaminaText"}
        hits = []
        for a_ in range(len(names)):
            for b_ in range(a_ + 1, len(names)):
                ra, rb = got[names[a_]], got[names[b_]]
                ix = min(ra[0] + ra[2], rb[0] + rb[2]) - max(ra[0], rb[0])
                iy = min(ra[1] + ra[3], rb[1] + rb[3]) - max(ra[1], rb[1])
                if ix > 0.5 and iy > 0.5 and not {names[a_], names[b_]} <= same:
                    hits.append(f"{names[a_]}×{names[b_]} ({ix:.0f}×{iy:.0f})")
        note("Überschneidungen", hits or "keine")
        for h_ in hits:
            err(f"Überschneidung {h_}")
        check_fonts(0)

    FPS_CVARS = ("t.MaxFPS", "r.VSync")

    def fps_uncap():
        """Bildraten-Fenster ohne Deckel (Review Task 3: 58,5/59,5 lagen am 60-fps-Deckel): t.MaxFPS 0, VSync aus"""
        st["fps_cv"] = [(n, unreal.SystemLibrary.get_console_variable_string_value(n)) for n in FPS_CVARS]
        for n in FPS_CVARS:
            unreal.SystemLibrary.execute_console_command(None, f"{n} 0")
        note("Bildrate ungedeckelt", {n: unreal.SystemLibrary.get_console_variable_string_value(n) for n in FPS_CVARS})

    def fps_restore():
        """Deckel zurück (auch im Fehlerpfad, aus finish), Rohzeile mit den Werten danach"""
        if "fps_cv" not in st or st.get("fps_restored"):
            return
        st["fps_restored"] = True
        for n, v in st["fps_cv"]:
            unreal.SystemLibrary.execute_console_command(None, f"{n} {v}")
        print(f"{TAG} Bildrate zurück: " + ", ".join(f"{n}={unreal.SystemLibrary.get_console_variable_string_value(n)} (vorher {v})" for n, v in st["fps_cv"]))

    # Bildrate mit/ohne Ash-HUD je 30 s in der Folge A-B-A (15 s mit, 30 s ohne, 15 s mit): gleicht einen Drift aus (z. B. Himmel nach
    # der Schlafblende; 2-Spieler-Lauf 07.10. mit A-B: 41,8 / 44,9). AshHud schaltet das HUD aller Welten (Host und Mitspieler).
    def now_frames():
        return st["frames"], unreal.GameplayStatics.get_real_time_seconds(worlds()[0])

    def ash_hud_all(on):
        for i in range(len(worlds())):
            wid(i).call_method("AshHud", (on,))

    def s_fps_on():
        fps_uncap()
        st["fps_marks"] = [now_frames()]

    def fps_switch(on):
        def f():
            st["fps_marks"].append(now_frames())
            ash_hud_all(on)
        return f

    def s_fps_end():
        st["fps_marks"].append(now_frames())
        ash_hud_all(True)
        fps_restore()
        m = st["fps_marks"]
        rate = lambda k: (m[k + 1][0] - m[k][0]) / (m[k + 1][1] - m[k][1])
        frames_a = (m[1][0] - m[0][0]) + (m[3][0] - m[2][0])
        time_a = (m[1][1] - m[0][1]) + (m[3][1] - m[2][1])
        a_, b_ = frames_a / time_a, rate(1)
        note("Bilder/s (Rohwerte, A-B-A)", {"mit Ash-HUD 1. Hälfte": round(rate(0), 2), "ohne Ash-HUD 30 s": round(b_, 2), "mit Ash-HUD 2. Hälfte": round(rate(2), 2),
                                             "mit Ash-HUD gesamt 30 s": round(a_, 2), "Differenz": round(b_ - a_, 2)})
        if b_ - a_ > 2.0:
            err(f"Ash-HUD kostet {b_ - a_:.1f} Bilder/s (> 2)")

    def s_persist_set():
        wid(0).call_method("AshSetDensity", (1,))

    def s_persist_mark():
        note("Dichte vor dem Neustart", density_state(0))

    def s_persist_check():
        s = density_state(0)
        note("Dichte nach dem Neustart von Play", s)
        if s["Dichte"] != 1 or s["Slot"] != 1 or s["Meldung"] != "COLLAPSED":
            err(f"nach dem Neustart nicht Schlank: {s}")
        wid(0).call_method("AshSetDensity", (0,))

    def s_persist_reset():
        s = density_state(0)
        note("zurück auf Voll", {"Dichte": s["Dichte"], "Slot": s["Slot"]})
        if s["Slot"] != 0:
            err(f"Einstellung nicht zurück auf Voll ({s['Slot']})")

    MATE = "Mitspieler"
    VOLL = {"Dichte": 0, "Meldung": "SELF_HIT_TEST_INVISIBLE", "Vitals": "HIT_TEST_INVISIBLE"}
    STEPS_MAIN = [
        (10.0, s_build),
        (10.5, s_hunger_set), (11.4, s_hunger_check),
        (11.6, set_yaw(0.0)), (12.1, s_compass_0), (12.2, set_yaw(90.0)), (12.8, s_compass_90),
        (13.5, s_party),
        (14.0, call(0, "AshSetDensity", 1)),
        (14.5, expect_density("Schlank", {"Dichte": 1, "Meldung": "COLLAPSED", "Rezept": "COLLAPSED", "Namen": "COLLAPSED", "Kreise schlank": True, "Slot": 1})),
        (14.6, call(0, "AshPreviewDensity", 2)),
        (15.1, expect_density("Aus (ohne zu speichern)", {"Dichte": 2, "Vitals": "COLLAPSED", "Schnellleiste": "COLLAPSED", "Zielpunkt": "HIT_TEST_INVISIBLE",
                                                         "Hinweis": "HIT_TEST_INVISIBLE", "Slot": 1})),
        (15.2, call(0, "AshPreviewDensity", 1)),
        (15.7, expect_density("wieder Schlank", {"Dichte": 1, "Vitals": "HIT_TEST_INVISIBLE", "Slot": 1})),
        (15.8, call(0, "AshSetDensity", 0)),
        (16.3, expect_density("Voll", {"Dichte": 0, "Meldung": "SELF_HIT_TEST_INVISIBLE", "Namen": "HIT_TEST_INVISIBLE", "Kreise schlank": False, "Slot": 0})),
        (16.4, call(0, "AshTestPickup", "Component_Stone", 3)), (16.9, s_pickup_check),
        (17.0, call(0, "AshTestXP")), (17.8, s_xp_check),
        (18.0, focus_game), (18.1, s_light_mark), (18.2, press("T")), (19.0, s_light_1), (19.1, focus_game), (19.2, press("T")), (20.0, s_light_2),
        (20.1, focus_game), (20.2, press("Seven")), (20.8, key_check("7", 6)), (20.9, focus_game), (21.0, press("Eight")), (21.6, key_check("8", 7)),
        (21.7, focus_game), (21.8, press("Nine")), (22.4, key_check("9", 8)), (22.5, focus_game), (22.6, press("One")), (23.2, key_check("1", 0)),
        (23.3, s_cine_external), (23.9, s_cine_external_check),
        (24.0, s_hint_place), (25.8, s_hint_try), (27.6, s_hint_check),
        (27.8, s_lock_on), (28.4, s_lock_toggle), (29.2, s_lock_check),
        (29.6, s_night), (30.6, sleep("host")), (31.6, s_sleep_hint), (31.8, sleep("mate"), MATE),
        (33.6, s_fade_on), (41.6, s_fade_off),
        # Bildrate je 30 s mit und ohne Ash-HUD (Host), ungedeckelt (t.MaxFPS 0, VSync aus)
        (44.0, s_fps_on), (59.0, fps_switch(False)), (89.0, fps_switch(True)), (104.0, s_fps_end),
        (104.5, None),
    ]
    def s_inv_open():
        wid(0).call_method("AshOpenWindow", ("Inventar",))

    def s_inv_breite():
        # Inventar in jeder Fenstergröße: Figur mittig, Platzspalten nicht über Werten und Raster (UI-Regel Scale To Fit seit 01.11.)
        w = wid(0)
        fig = w.get_editor_property("Figure")
        sil, re_, li = rect(fig.get_editor_property("Silhouette")), rect(fig.get_editor_property("SlotsRight")), rect(fig.get_editor_property("SlotsLeft"))
        werte, raster = rect(w.get_editor_property("Values")), rect(w.get_editor_property("LeftCol"))
        dx = round(sil[0] + sil[2] / 2 - unreal.WidgetLayoutLibrary.get_viewport_size(worlds()[0]).x / 2)
        ab_r, ab_l = round(werte[0] - re_[0] - re_[2]), round(li[0] - raster[0] - raster[2])
        note("Inventar", {"Mitte dx": dx, "Abstand rechts": ab_r, "Abstand links": ab_l})
        if abs(dx) > 24 or min(ab_r, ab_l) < 20:
            err(f"Inventar: Mitte dx {dx}, Abstand rechts {ab_r}, links {ab_l}")

    STEPS_GEO = [(1.0, s_geo_prepare), (2.0, s_geometry)]
    if cfg_args.get("full"):
        STEPS_GEO += [(3.0, s_fps_on), (18.0, fps_switch(False)), (48.0, fps_switch(True)), (63.0, s_fps_end), (64.0, s_persist_set), (64.6, s_persist_mark)]
    else:
        STEPS_GEO += [(2.2, s_inv_open), (3.4, s_inv_breite)]
    STEPS_GEO += [(65.0 if cfg_args.get("full") else 3.5, None)]
    STEPS_PERSIST = [(1.0, s_persist_check), (1.6, s_persist_reset), (2.0, None)]
    STEPS = {"main": STEPS_MAIN, "geo": STEPS_GEO, "persist": STEPS_PERSIST}[MODE]

    def scan_log():
        bad = re.compile(r"Blueprint Runtime Error|Accessed None|Script Msg|AshHUD|BFL_AshUI|WBP_Ash|does not support focus|LogUMG: (Warning|Error)|"
                         r"LogSlate: (Warning|Error)|Infinite loop|LogScript: (Warning|Error)|LogPython: (Warning|Error): .*check_hud")
        lines = open(LOG, encoding="utf-8", errors="replace").readlines()[log_start:]
        hits = [l.strip()[30:260] for l in lines if ("Warning" in l or "Error" in l) and bad.search(l)]
        note("Log", f"{len(lines)} Zeilen, {sum(1 for l in lines if 'Warning:' in l or 'Error:' in l)} Warnungen/Fehler gesamt, davon aus HUD/UMG/Blueprint {len(hits)}")
        for h_ in hits[:8]:
            err(f"Log: {h_}")

    def finish():
        if st["done"]:
            return
        st["done"] = True
        fps_restore()
        if MODE == "main":
            for n, v in restore:
                unreal.SystemLibrary.execute_console_command(None, f"{n} {v}")
            print(f"{TAG} Lumen zurück: " + ", ".join(f"{n}={unreal.SystemLibrary.get_console_variable_string_value(n)} (vorher {v})" for n, v in restore))
            if players < 2:
                err(f"nur {players} Spieler (Entwicklungslauf, Mitspieler-Teil nicht geprüft)")
        scan_log()
        print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))

    def tick(dt):
        try:
            running = les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False)
            if running:
                if not st["started"]:
                    st["started"] = True
                if "t0" not in st:
                    st["t0"] = unreal.GameplayStatics.get_real_time_seconds(worlds()[0]) if MODE != "main" else 0.0
            elif not st["started"]:
                st["wait"] += dt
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
            st["frames"] += 1
            if st["step"] >= len(STEPS):
                return
            t, fn, *mate = STEPS[st["step"]]
            if unreal.GameplayStatics.get_real_time_seconds(worlds()[0]) - st["t0"] < t:
                return
            st["step"] += 1
            if fn is None:
                if MODE == "main":
                    les.editor_request_end_play()
                else:
                    unreal.unregister_slate_post_tick_callback(handle)
                    finish()
            elif mate and len(worlds()) < 2:
                pass
            else:
                fn()
        except Exception as e:
            err(f"Ausnahme in Schritt {st['step']}: {e}")
            st["step"] = len(STEPS)
            if MODE == "main":
                les.editor_request_end_play()
            else:
                unreal.unregister_slate_post_tick_callback(handle)
                finish()

    if MODE == "main":
        for n, v in CVARS.items():
            unreal.SystemLibrary.execute_console_command(None, f"{n} {v}")
        les.editor_request_begin_play()
    handle = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet ({MODE}, {players} Spieler{', Lumen aus' if MODE == 'main' else ''})")
elif __name__ == "__main__":
    sys.exit(driver())
