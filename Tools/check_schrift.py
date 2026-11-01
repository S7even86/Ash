# Prüfung alte Schrift (28.10., Auftrag S7even „Schrift prüfen“): zählt zu festen Zeitpunkten ALLE Textfelder der Play-Welt (Fenster, HUD,
# Anzeigen an Figuren und Gebäuden in der Welt) und meldet je Widget-Klasse, wie viele noch die ESRPG-Schrift (F_ESRPG__RU_EN__Font) oder
# die Engine-Grundschrift (Roboto) tragen – getrennt nach „sichtbar“ (Widget und alle Eltern sichtbar, im Viewport oder an einer sichtbaren
# Widget-Komponente) und „versteckt“ (angelegt, aber zu; Fenster färbt der HUD-Sweep beim Öffnen um, das prüft check_windows.py).
# Auslöser (AUSLOESER): jede umgestellte Vorlage einmal unsichtbar anlegen, Treffer auf Kampf_Puppe_A (Schadenszahl, Namensschild), Pausemenü › Speichern, Rückfrage Beenden; danach je eine Zählung.
# Fehler: sichtbare alte Schrift, und in den am 28.10. umgestellten Vorlagen (TARGETS) alte Schrift auch versteckt.
# Urteil: ASH-SCHRIFT PASSED (keine sichtbare alte Schrift) / FAILED (Liste). Bericht: docs/analysis/2026-10-28-text-schrift-pruefung.md
# Aufruf (Editor offen, kein Play, Git Bash im Repo): bash Tools/run_check.sh Tools/check_schrift.py ASH-SCHRIFT
# 1 Spieler (stellt die Play-Einstellung selbst um und zurück), Lumen während des Laufs aus, speichert nichts, wechselt die Karte nicht.
# Keine Geometrie-Aufrufe aus Python auf Welt-Widgets (Regel aus check_hud.py).
import collections
import json
import os
import unreal

TAG = "ASH-SCHRIFT"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon – erst beenden")
ESRPG_FONT = "F_ESRPG__RU_EN__Font"
ASH_FONTS = ("F_AshOswald", "F_AshSourceSans", "F_AshCormorant")
TEXT_KINDS = (unreal.TextBlock, unreal.EditableTextBox, unreal.EditableText, unreal.MultiLineEditableTextBox)
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
play_before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
CVARS = {"r.Lumen.DiffuseIndirect.Allow": "0", "r.Lumen.Reflections.Allow": "0"}
restore = [(n, unreal.SystemLibrary.get_console_variable_string_value(n)) for n in CVARS]
st = {"step": 0, "started": False, "done": False, "errs": [], "wait": 0.0, "seen": collections.Counter()}


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


def note(key, value):
    print(f"{TAG} {key}: {value}")


def world():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def pawn():
    return unreal.GameplayStatics.get_player_pawn(world(), 0)


def vis_ok(w):
    return str(w.get_visibility()).split(".")[-1].split(":")[0].replace(">", "") not in ("COLLAPSED", "HIDDEN")


def font_name(t):
    try:
        if isinstance(t, unreal.TextBlock):
            fo = t.get_editor_property("font").font_object
        elif isinstance(t, unreal.EditableText):
            fo = t.get_editor_property("widget_style").get_editor_property("font").font_object
        else:
            fo = t.get_editor_property("widget_style").get_editor_property("text_style").get_editor_property("font").font_object
    except Exception as e:
        return f"? {type(t).__name__} {str(e)[:60]}"
    return fo.get_name() if fo else "Roboto"


def owner_chain(w):
    """(äußerstes UserWidget, alle Widgets sichtbar?, Klassen der UserWidgets von innen nach außen)."""
    shown, classes, root = True, [], None
    while w is not None:
        shown = shown and vis_ok(w)
        p = w.get_parent()
        if p is None:
            tree = w.get_outer()
            owner = tree.get_outer() if tree is not None else None
            if isinstance(owner, unreal.UserWidget) and owner != w:
                classes.append(owner.get_class().get_name())
                root, w = owner, owner
                continue
            break
        w = p
    return root, shown, classes


def comp_map():
    """UserWidget -> Widget-Komponente (Anzeigen in der Welt)."""
    out = {}
    for c in unreal.ObjectIterator(unreal.WidgetComponent):
        try:
            if c.get_world() == world() and c.get_user_widget_object():
                out[c.get_user_widget_object()] = c
        except Exception:
            pass
    return out


def scan(label):
    """Zählt alle Textfelder der Play-Welt; meldet alte Schrift je Widget-Klasse (innerste Klasse = die Vorlage, die das Textfeld besitzt)."""
    def f():
        comps, p = comp_map(), pawn()
        res = collections.defaultdict(collections.Counter)
        total = 0
        for kind in TEXT_KINDS:
            for t in unreal.ObjectIterator(kind):
                try:
                    if t.get_world() != world():
                        continue
                except Exception:
                    continue
                total += 1
                fn = font_name(t)
                if fn in ASH_FONTS:
                    continue
                root, shown, classes = owner_chain(t)
                where = "Viewport"
                if root in comps:
                    c = comps[root]
                    shown = shown and c.is_visible()
                    a = c.get_owner()
                    dist = int(a.get_distance_to(p) / 100) if a and p else -1
                    where = f"Welt {a.get_class().get_name() if a else '?'} {dist} m"
                elif root is None or not root.is_in_viewport():
                    shown = False
                    where = "nicht im Viewport"
                cls = classes[0] if classes else "?"
                kind_ = "ESRPG" if fn == ESRPG_FONT else fn
                if len(classes) > 1:
                    where += f" in {classes[1]}"
                if cls.startswith("WBP_Ash"):   # Ash-eigene Fenster: Textfeld nennen
                    where += f" {t.get_name()}"
                res[(cls, kind_, "sichtbar" if shown else "versteckt")][where] += 1
        note(f"Zählung {label}", f"{total} Textfelder")
        for (cls, kind_, s), wh in sorted(res.items(), key=lambda kv: (kv[0][2], kv[0][0])):
            n = sum(wh.values())
            note(f"  {label} {s}", f"{cls}: {n}× {kind_} ({', '.join(f'{w} {c}' for w, c in wh.most_common(3))})")
            if s == "sichtbar" or cls in TARGETS:
                st["seen"][(cls, kind_)] += n
    return f


# Vorlagen, die restyle_esrpg_templates.mjs am 28.10. fest umgestellt hat: alte Schrift ist hier auch versteckt ein Fehler
UI = "/Game/EasySurvivalRPG/Blueprints/UserInterface"
VORLAGEN = ["World/UI_FloatingText", "World/UI_WorldCharacterState", "World/UI_WorldProgressState", "HUD/UI_EmoteMenu",
            "HUD/UI_InteractionSwitcher", "HUD/UI_Codelock", "HUD/UI_MalletMenu", "HUD/UI_Chat", "Elements/UI_ChatMessage",
            "Elements/UI_QueueBlueprint", "Elements/UI_Value", "Elements/UI_RequiredItem", "Elements/UI_Session", "Menus/UI_SessionsMenu",
            "HUD/UI_Dialogue", "Elements/UI_DialogueReply", "Elements/UI_Button"]
TARGETS = {f"{v.split('/')[1]}_C" for v in VORLAGEN}


DL = "/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_DamageSystemLibrary"


def treffer():
    # echter Treffer auf die Testpuppe A (Muster check_wolf.hit): Schadenszahl (nur bei ESRPG-Einstellung ShowFloatingText) und
    # Namens-/Lebensanzeige über der Figur (UI_WorldCharacterState); ohne Puppe (andere Karte) nur ein Hinweis
    puppen = [a for a in unreal.GameplayStatics.get_all_actors_with_tag(world(), "AshKampfPuppe") if a.get_actor_label() == "Kampf_Puppe_A"]
    if not puppen:
        note("Auslöser", "keine Kampf_Puppe_A auf dieser Karte – Treffer übersprungen")
        return
    lib = unreal.get_default_object(unreal.load_asset(DL).generated_class())
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee").generated_class()
    r = lib.call_method("MakeCommonDamageData", (5.0, dt, False, world()))
    data = r[-1] if isinstance(r, tuple) else r
    p = pawn()
    lib.call_method("ApplyAdvancedPointDamage", (puppen[0], data, p.get_actor_location(), unreal.HitResult(), p.get_controller(), p, world()))
    note("Auslöser", f"Treffer auf Kampf_Puppe_A ({int(puppen[0].get_distance_to(p) / 100)} m)")


def vorlagen_anlegen():
    # jede umgestellte Vorlage einmal anlegen und aufbauen (Viewport unsichtbar, damit PreConstruct die Schrift-Variablen setzt)
    pc = unreal.GameplayStatics.get_player_controller(world(), 0)
    for v in VORLAGEN:
        w = unreal.get_default_object(unreal.WidgetLibrary).call_method("Create", (world(), unreal.load_class(None, f"{UI}/{v}.{v.split('/')[1]}_C"), pc))
        w.add_to_viewport(-100)
        w.set_visibility(unreal.SlateVisibility.HIDDEN)
        st.setdefault("probe", []).append(w)
    note("Auslöser", f"{len(VORLAGEN)} umgestellte Vorlagen angelegt")


def vorlagen_weg():
    for w in st.pop("probe", []):
        w.remove_from_parent()


def hud():
    return unreal.GameplayStatics.get_player_controller(world(), 0).get_hud()


def pause():
    hud().call_method("OpenPauseMenu")
    note("Auslöser", "Pausemenü")


def choose(item):
    def f():
        hud().get_editor_property("PauseMenu").call_method("MenuChosen", (item,))
        note("Auslöser", f"Pausemenü › {item}")
    return f


def ask_quit():
    hud().get_editor_property("PauseMenu").call_method("AshAskQuit")   # Rückfrage nur öffnen, nie bestätigen
    note("Auslöser", "Rückfrage Beenden (nicht bestätigt)")


AUSLOESER = [(5.0, vorlagen_anlegen), (5.5, scan("Vorlagen")), (6.0, vorlagen_weg), (6.5, treffer), (7.0, scan("Treffer")),
             (8.0, pause), (9.0, choose("Save")), (10.5, scan("Speichern")), (11.5, pause), (12.0, ask_quit), (13.0, scan("Rückfrage"))]

STEPS = [(4.0, scan("Start"))] + AUSLOESER + [(max([t for t, _ in AUSLOESER], default=4.0) + 3.0, scan("Ende")), (None, None)]


def finish():
    if st["done"]:
        return
    st["done"] = True
    for n, v in restore:
        unreal.SystemLibrary.execute_console_command(None, f"{n} {v}")
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps(play_before)))
    for (cls, kind_), n in st["seen"].items():
        err(f"{'umgestellte Vorlage' if cls in TARGETS else 'sichtbar'} alte Schrift: {cls} ({kind_}, {n} Textfelder über alle Zählungen)")
    print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))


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
        if t is not None and unreal.GameplayStatics.get_real_time_seconds(world()) < t:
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


# Vor dem Play: einfache Tooltips zeigen immer Roboto und sind kein Textfeld, das die Zählung sieht -> im Ash-UI darf SetToolTipText nicht vorkommen (nur BFL_AshUI.SetAshTip);
# das Namensfeld erscheint in keinem Testlauf, seine Schrift steht im Designer
for wurzel, _, dateien in os.walk("G:/Game/Ash/Content/Ash/UI"):
    for d in dateien:
        if d.endswith(".uasset") and b"SetToolTipText" in open(os.path.join(wurzel, d), "rb").read():
            err(f"{d}: SetToolTipText (Roboto), statt dessen BFL_AshUI.SetAshTip")
nf = font_name(unreal.load_object(None, "/Game/Ash/UI/Menus/WBP_AshCharacterPick.WBP_AshCharacterPick:WidgetTree.NameFeld"))
print(f"{TAG} Namensfeld: {nf}")
if nf not in ASH_FONTS:
    err(f"Namensfeld in {nf}, erwartet Ash-Schrift")
for n, v in CVARS.items():
    unreal.SystemLibrary.execute_console_command(None, f"{n} {v}")
les.editor_request_begin_play()
handle = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet (1 Spieler, Lumen aus)")
