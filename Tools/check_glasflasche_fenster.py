# Prüfung Glasflasche in den Fenstern (02.11.): Inventarfenster, Schnellleiste, Kistenfenster (Kiste Wasser) und Tooltip zeigen das Symbol passend zur Ladung. Eine Play-Sitzung, rund 20 s.
# Je Fach mit Usable_WaterJar: ab 1 Ladung Voll-Symbol, bei 0 Leer-Symbol. Der Tooltip wird wie im Spiel aus dem Fach gebaut (Bind_ToolTip, UpdateIcon).
# Aufruf: Tools/run_check.sh Tools/check_glasflasche_fenster.py ASH-FLASCHEFENSTER   (Editor offen, kein Play)
import math
import re
import unreal

TAG = "ASH-FLASCHEFENSTER"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
LEER, VOLL = "T_AshIcon_Usable_WaterJar", "T_AshIcon_Usable_WaterJar_Voll"
SLOT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/UI_ItemSlot").generated_class()
errs, st = [], {"t": 0.0, "i": 0}


def pruef(ok, text):
    print(f"{TAG} {'ok ' if ok else 'FEHLER'} {text}")
    if not ok:
        errs.append(text)


def welt():
    return list(unreal.EditorLevelLibrary.get_pie_worlds(False))[0]


def pc():
    return unreal.GameplayStatics.get_player_controller(welt(), 0)


def wasser():
    return next(c for c in pc().get_controlled_pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater")


def bildname(image):
    r = image.get_editor_property("brush").get_editor_property("resource_object")
    return r.get_name() if r else ""


def flaschen():
    # sichtbare Fächer mit Glasflasche: (Fach, Ladungen, Symbol, Behälter)
    r = []
    for s in unreal.WidgetLibrary.get_all_widgets_of_class(welt(), SLOT, False):
        t = s.get_editor_property("ItemData").export_text()
        if 'RowName="Usable_WaterJar"' not in t or not s.is_visible():
            continue
        m = re.search(r"Charges_[^=]*=(-?\d+)", t)
        behaelter = s.get_editor_property("Container")
        r.append((s, int(m.group(1)) if m else None, bildname(s.get_editor_property("Icon")), behaelter.get_owner().get_name() if behaelter else ""))
    return r


def bewerten(ort, nur=None):
    f = [x for x in flaschen() if nur is None or nur in x[3]]
    print(f"{TAG} {ort}: {[(c, b, o) for _, c, b, o in f]}")
    pruef(bool(f), f"{ort}: Flaschen im Fenster gefunden")
    for _, c, b, _o in f:
        pruef(b == (VOLL if c else LEER), f"{ort}: {c} Ladungen -> {b}")
    return f


def geben():
    w = wasser()
    w.call_method("DebugGiveCharged", ("Usable_WaterJar", 1, False))   # liegt zuerst im Inventar, daraus trinkt der Schritt trinken
    w.call_method("DebugGiveCharged", ("Usable_WaterJar", -1, False))
    w.call_method("DebugGiveCharged", ("Usable_WaterJar", 0, False))
    w.call_method("DebugGiveCharged", ("Usable_WaterJar", -1, True))


def inv_auf():
    pc().get_hud().get_editor_property("HUD").call_method("AshOpenWindow", ("Inventar",))


def inv_pruefen():
    f = bewerten("Inventar")
    for s, c, _b, _o in f:
        tip = s.call_method("Bind_ToolTip")
        tip.call_method("UpdateItemData")   # sonst erst beim Anzeigen
        tip.call_method("UpdateIcon")
        b = bildname(tip.get_editor_property("ItemIcon"))
        pruef(b == (VOLL if c else LEER), f"Tooltip: {c} Ladungen -> {b}")


def trinken():
    pruef(wasser().call_method("DebugPrepareUse", ("Usable_WaterJar",)), "trinken: Flasche zum Benutzen gefunden")
    pc().get_controlled_pawn().call_method("ItemUsed_Server")


def nach_trinken():
    f = bewerten("Nach echtem Schluck, Fenster offen")
    pruef(sorted(c for _, c, _, _ in f) == [0, 0, 8, 8], "trinken: die Flasche mit 1 Schluck ist jetzt leer")


def inv_zu():
    pc().get_hud().get_editor_property("HUD").call_method("AshOpenWindow", ("Zu",))


def kiste():
    return next(a for a in unreal.GameplayStatics.get_all_actors_of_class(welt(), unreal.Actor) if a.get_actor_label() == "Ash_Test_Kiste_Wasser")


def hin():
    k = kiste()
    mitte, ext = k.get_actor_bounds(False)
    r = math.radians(k.get_actor_rotation().yaw)
    ort = unreal.Vector(mitte.x + math.cos(r) * (max(ext.x, ext.y) + 130), mitte.y + math.sin(r) * (max(ext.x, ext.y) + 130), mitte.z - ext.z + 95)
    pc().get_controlled_pawn().set_actor_location(ort, False, True)
    pc().set_control_rotation(unreal.MathLibrary.find_look_at_rotation(ort + unreal.Vector(0, 0, 65), mitte))


def kiste_auf():
    kiste().call_method("TryInteract_BPI", (True, pc()))


def kiste_lesen():
    print(f"{TAG} Kiste offen: {[o for _, _, _, o in flaschen()]}")
    bewerten("Kiste aus der Beuteliste", "Container")


def kiste_fuellen():
    cont = next(c for c in kiste().get_components_by_class(unreal.ActorComponent) if c.get_name() == "ContainerComponent")
    wasser().call_method("DebugGiveChargedTo", (cont, "Usable_WaterJar", 0))
    wasser().call_method("DebugGiveChargedTo", (cont, "Usable_WaterJar", 3))


def kiste_pruefen():
    f = bewerten("Kiste mit leerer und teilvoller Flasche", "Container")
    pruef(any(c == 0 for _, c, _, _ in f) and any(c == 3 for _, c, _, _ in f), "Kiste: Flasche mit 0 und mit 3 Ladungen im Fenster")


STEPS = [(6, geben), (6.3, inv_auf), (8.5, inv_pruefen), (8.7, trinken), (10.7, nach_trinken), (11, inv_zu), (11.5, hin), (12.5, kiste_auf), (15, kiste_lesen), (15.2, kiste_fuellen), (17.5, kiste_pruefen), (18, None)]


def tick(dt):
    if not les.is_in_play_in_editor():
        if st["i"] >= len(STEPS):
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
        return
    st["t"] += dt
    if st["i"] >= len(STEPS):
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as ex:
        errs.append(f"Ausnahme in {fn.__name__ if fn else 'Ende'}: {ex}")
        print(f"{TAG} FEHLER Ausnahme {fn.__name__ if fn else 'Ende'}: {ex}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
