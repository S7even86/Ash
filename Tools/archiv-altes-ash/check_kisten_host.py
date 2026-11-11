# Prüft als Host (wie im Paket): drei Kisten nacheinander öffnen. Welche Kiste zielt/öffnet das Spiel, was steht im Fenster, was in der Kiste?
# Weg: Play auf der offenen Karte, per „open“ ins Hauptmenü, Neues Spiel, Los; das Spiel muss auf L_AshTests_V2 landen. Die Karte im Editor wechselt nicht.
# Speichert nichts, stellt die Play-Einstellung zurück. Urteil: ASH-HOSTKISTE PASSED / FAILED (n Fehler).
# Aufruf: bash Tools/run_check_tasten.sh Tools/check_kisten_host.py ASH-HOSTKISTE "*Unreal Editor*"
import json, math, re
import unreal

TAG = "ASH-HOSTKISTE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(TAG + ": Play läuft")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
B = "/Game/EasySurvivalRPG/Blueprints/"
KISTE = unreal.load_asset(B + "InteractionObjects/Containers/Base/BP_Container_Base").generated_class()
PMC = unreal.load_asset(B + "Components/BP_PlayerManagerComponent").generated_class()
ICC = unreal.load_asset(B + "Components/BP_InteractionComponent").generated_class()
SCHLEIF = unreal.load_class(None, "/Game/Ash/Items/Grindstone/BP_AshGrindstone.BP_AshGrindstone_C")
st = {"t": 0.0, "i": 0, "bereit": None, "kisten": []}
fehler = []


def soll(ok, text):
    print(TAG, "OK" if ok else "FEHLER", text)
    if not ok:
        fehler.append(text)


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def pc():
    return next(p for p in unreal.GameplayStatics.get_all_actors_of_class(welt(), unreal.PlayerController) if p.is_local_controller())


def zeilen(items):
    r = []
    for t_ in (it.export_text() for it in items):
        n = re.search(r'RowName="([^"]*)"', t_)
        m = re.search(r"Amount_[^=]*=(\d+)", t_)
        if n and n.group(1) not in ("", "None"):
            r.append(n.group(1) + "x" + (m.group(1) if m else "?"))
    return r


def akteur(name):
    return next(a for a in unreal.GameplayStatics.get_all_actors_of_class(welt(), KISTE) if a.get_name() == name)


def inhalt(k):
    return zeilen(next(c for c in k.get_components_by_class(unreal.ActorComponent) if c.get_name() == "ContainerComponent").get_editor_property("Items"))


def stelle(k, abstand=130):
    mitte, ext = k.get_actor_bounds(False)
    boden = mitte.z - ext.z
    for grad in range(0, 360, 45):
        r = math.radians(grad + k.get_actor_rotation().yaw)
        ort = unreal.Vector(mitte.x + math.cos(r) * (max(ext.x, ext.y) + abstand), mitte.y + math.sin(r) * (max(ext.x, ext.y) + abstand), boden + 95)
        auge = ort + unreal.Vector(0, 0, 65)
        hit = unreal.SystemLibrary.line_trace_single(welt(), auge, mitte, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        if hit and any(isinstance(v, unreal.Actor) and v.get_name() == k.get_name() for v in hit.to_tuple()):
            break
    p = pc()
    p.get_controlled_pawn().set_actor_location(ort, False, True)
    p.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(auge, mitte))


def auswahl():
    r = [a for a in unreal.GameplayStatics.get_all_actors_of_class(welt(), KISTE) if str(a.get_editor_property("LootHandle").row_name) != "None" and not a.get_editor_property("LootWasAdded")]
    r.sort(key=lambda a: (0 if "loth" in str(a.get_editor_property("LootHandle").row_name) or "leid" in str(a.get_editor_property("LootHandle").row_name) else 1, a.get_actor_label()))
    st["kisten"] = [a.get_name() for a in r[:2]]
    soll(len(r) >= 2, f"mindestens zwei ungeöffnete Kisten ({len(r)})")
    print(TAG, "Auswahl", [(a.get_actor_label(), str(a.get_editor_property("LootHandle").row_name)) for a in r[:2]], "von", len(r))


def ziel(i):
    def f():
        stelle(akteur(st["kisten"][i]))
    return f


def oeffnen(i):
    def f():
        ic = pc().get_components_by_class(ICC)[0]
        z = ic.get_editor_property("TargetActor")
        print(TAG, f"Kiste {i}: soll {akteur(st['kisten'][i]).get_actor_label()}, Ziel {z.get_actor_label() if z else None}")
        print(TAG, "TASTE E")
    return f


def lesen(i):
    def f():
        pm = pc().get_components_by_class(PMC)[0]
        lc = pm.get_editor_property("LootContainer")
        hud = pm.get_editor_property("HUD").get_editor_property("HUD")
        w = hud.get_editor_property("LootContainerWidget")
        off = hud.get_editor_property("ContainerIsOpen")
        fenster = zeilen(s.get_editor_property("ItemData") for s in w.get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots")) if w else None
        print(TAG, f"Kiste {i}: offen {off}, Server-Kiste {lc.get_owner().get_actor_label() if lc else None}, Fenster-Kiste {w.get_editor_property('ContainerComponent').get_owner().get_actor_label() if w and w.get_editor_property('ContainerComponent') else None}")
        print(TAG, f"Kiste {i}: Fenster {fenster}")
        print(TAG, f"Kiste {i}: Inhalt  {inhalt(akteur(st['kisten'][i]))}")
        soll(off and fenster and fenster == inhalt(akteur(st["kisten"][i])), f"Kiste {i}: Fenster zeigt den Inhalt")
    return f


def zu():
    print(TAG, "TASTE TAB")


def bild(name, x, y, z, yaw, pitch):
    def f():
        p = pc()
        p.get_controlled_pawn().set_actor_location(unreal.Vector(x, y, z), False, True)
        p.set_control_rotation(unreal.Rotator(0, pitch, yaw))
    return f


def foto(name):
    def f():
        unreal.SystemLibrary.execute_console_command(welt(), "HighResShot 1600x900")
        print(TAG, "Bild", name)
    return f


def versteckt():   # Akteure, deren Modell im Editor sichtbar wäre, im Spiel aber aus ist
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(welt(), unreal.Actor):
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.get_editor_property("static_mesh") and not c.is_visible() and not c.get_editor_property("hidden_in_game"):
                out.append(f"{a.get_actor_label()}/{c.get_name()}/{a.get_class().get_name()}")
    print(TAG, "Modelle aus im Spiel:", len(out))
    for z in out[:40]:
        print(TAG, "  aus:", z)


def zum_schleifstein():
    versteckt()
    g = unreal.GameplayStatics.get_all_actors_of_class(welt(), SCHLEIF)[0]
    l = g.get_actor_location()
    ms = [c for c in g.get_components_by_class(unreal.StaticMeshComponent)]
    print(TAG, "Schleifstein", l, "Komponenten sichtbar", [(c.get_name(), c.is_visible(), c.get_editor_property("static_mesh").get_name() if c.get_editor_property("static_mesh") else None) for c in ms])
    p = pc()
    ort = l + unreal.Vector(-350, -250, 170)
    p.get_controlled_pawn().set_actor_location(ort, False, True)
    p.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(ort + unreal.Vector(0, 0, 65), l))
    p.get_controlled_pawn().set_actor_hidden_in_game(False)


STEPS = [(0.0, auswahl)]
t = 0.5
for i in range(2):
    STEPS += [(t, ziel(i)), (t + 1.5, oeffnen(i)), (t + 4.0, lesen(i)), (t + 4.3, zu)]
    t += 6.0
STEPS += [(t, None)]
VORHER = cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"]))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1, "PlayNetMode": "PIE_Standalone"})))
MAIN_CLS = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshMainMenu").generated_class()


def menue(dt):   # wie im Paket: Hauptmenü -> Neues Spiel -> Los; True, sobald die Testkarte steht
    w = unreal.EditorLevelLibrary.get_pie_worlds(False)
    if not w:
        return False
    if "open" not in st:
        st["open"] = True
        unreal.SystemLibrary.execute_console_command(w[0], "open L_AshMainMenu")
        return False
    if "MainMenu" in w[0].get_name():
        st["im_menue"] = True
    if not st.get("im_menue"):
        return False
    st["warte"] = st.get("warte", 0.0) + dt
    if "MainMenu" in w[0].get_name():
        if st["warte"] > 8.0 and "main" not in st:
            ws = [x for x in unreal.WidgetLibrary.get_all_widgets_of_class(w[0], MAIN_CLS, False) if x.is_in_viewport()]
            if ws:
                st["main"] = ws[0]
                ws[0].call_method("MenuChosen", (unreal.Name("New"),))
                print(TAG, "Neues Spiel geöffnet")
        if st["warte"] > 14.0 and "main" in st and not st.get("los"):
            st["los"] = True
            st["main"].get_editor_property("Pick").call_method("ClickGo")
            print(TAG, "Los geklickt")
        return False
    if not unreal.GameplayStatics.get_player_pawn(w[0], 0):
        return False
    st["karte"] = st.get("karte", 0.0) + dt
    if st["karte"] > 6.0:
        soll("L_AshTests_V2" in w[0].get_name(), f"Neues Spiel landet auf der Testkarte ({w[0].get_name()})")
        return True
    return False


def takt(dt):
    try:
        if st["i"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(h)
                cfg.call_method("SetSectionProperties", (*SEC, VORHER))
                print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({len(fehler)} Fehler)")
            return
        if st["bereit"] is None:
            if menue(dt):
                st["bereit"] = True
            return
        st["t"] += dt
        t_, fn = STEPS[st["i"]]
        if st["t"] < t_:
            return
        st["i"] += 1
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        soll(False, f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(takt)
print(TAG, "gestartet")
