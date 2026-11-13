# ED52 Helfer (per exec nach hm_menue.py geladen): Aufruf hinter ein Ereignis haengen, Aufruf im Ereignis ersetzen, Meldung (W_Notification).
def e52_knoten(g, tail):
    ns = BT.find_nodes(g, "")
    return [(n, i) for n, i in zip(ns, BT.get_node_infos(ns)) if str(i.type_id).endswith(tail)]


def e52_hinter(g, ereignis_tail, fn, pos=(0, 3000)):
    """Neuer Aufruf CallFunction|fn direkt hinter dem Ereignis (vor seinen bisherigen Folgeknoten). Idempotent."""
    if [x for x in e52_knoten(g, "|" + fn) if "AddEvent" not in str(x[1].type_id)]:
        return "schon da"
    ev = e52_knoten(g, ereignis_tail)
    if not ev:
        return "Ereignis fehlt " + ereignis_tail
    then = next(p for p in ev[0][1].output_pins if str(p.name) == "then")
    ziele = list(then.connected_pins)
    nk = BT.get_node_infos([BT.create_node(g, f"CallFunction|{fn}", unreal.IntPoint(*pos))])[0]
    ein = next(p for p in nk.input_pins if str(p.name) in ("execute", "exec"))
    aus = next(p for p in nk.output_pins if str(p.name) == "then")
    for c in ziele:
        BT.break_pins(then.pin_id, c)
        BT.connect_pins(aus.pin_id, c)
    BT.connect_pins(then.pin_id, ein.pin_id)
    return "eingehaengt"


def e52_ersetze(g, ereignis_tail, alt, neu, pos=(-1200, 3300)):
    """Der Aufruf alt hinter dem Ereignis wird durch neu ersetzt (nur wenn alt noch da ist)."""
    ev = e52_knoten(g, ereignis_tail)
    alte = [x for x in e52_knoten(g, "|" + alt) if "AddEvent" not in str(x[1].type_id)]
    if not ev or not alte:
        return f"nichts zu tun (Ereignis {bool(ev)}, Aufruf {bool(alte)})"
    then = next(p for p in ev[0][1].output_pins if str(p.name) == "then")
    for n, _ in alte:
        BT.delete_node(n)
    nk = BT.get_node_infos([BT.create_node(g, f"CallFunction|{neu}", unreal.IntPoint(*pos))])[0]
    BT.connect_pins(then.pin_id, next(p for p in nk.input_pins if str(p.name) in ("execute", "exec")).pin_id)
    return "ersetzt"


def e52_meldung(fn, titel_key, text_ausdruck, log):
    """Funktion fn: Log-Zeile und kurze Meldung wie HmKeinChar (W_Notification), nichts sonst."""
    return f"""(fn {fn} ()
  (Development|PrintString "{log}" false true)
  (bind w (UserInterface|CreateWidget "/Game/Ash/UI/W_Notification.W_Notification_C" (Widget|GetOwningPlayer)))
  (Widget|SetText(Text) (Class|WNotification|GetNotificationName :self w) {FMT(titel_key)})
  (Widget|SetText(Text) (Class|WNotification|GetNotification :self w) {text_ausdruck})
  (UserInterface|Viewport|AddToViewport w 60)
  (UserInterface|Viewport|SetAnchorsInViewport w (Utilities|Struct|MakeAnchors (Math|Vector2D|MakeVector2D 0.45 0.07) (Math|Vector2D|MakeVector2D 0.45 0.07))))"""
