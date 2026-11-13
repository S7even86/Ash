# ed40: läuft im Play-Abbild (hm_play Schritt py): Spur-Aufzeichnung alle 0.25 s nach dem Klick: laufende Audio-Komponenten (Ton), Lager-Anzeigen, Ladebild, Karte, Zähler-Text.
# Zeilen "ED50SPUR ..." im Log (Zeit = Log-Zeitstempel). Hängt sich in den Slate-Tick, solange der Editor läuft; endet nach DAUER Sekunden.
import time
_s = {"t0": time.time(), "last": -1.0, "n": 0}
def _spur(dt):
    t = time.time() - _s["t0"]
    if t > DAUER:
        unreal.unregister_slate_post_tick_callback(_h)
        unreal.log("ED50SPUR ende")
        return
    if t - _s["last"] < 0.1:
        return
    _s["last"] = t
    ton = []
    for c in unreal.ObjectIterator(unreal.AudioComponent):
        try:
            if c.is_playing():
                ton.append(f"{c.get_name()}<{c.get_editor_property('sound').get_name() if c.get_editor_property('sound') else None}>@{c.get_outer().get_name()[:28]}")
        except Exception:  # noqa: BLE001
            pass
    ls, zaehler, mp = [], "-", "?"
    try:
        ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)]
        mp = ",".join(x.get_name() for x in ws)
        for u in unreal.ObjectIterator(unreal.UserWidget):
            n = u.get_name()
            if n.startswith(("Default__", "REINST", "SKEL")) or u.get_outer() is None or not u.is_in_viewport():
                continue
            if any(k in n for k in ("Loading", "Countdown", "LobbyMenu", "Lager")):
                ls.append(n)
            if n.startswith("W_LobbyMenu"):
                zaehler = u.get_editor_property("txtCountdown").get_text()
    except Exception as e:  # noqa: BLE001
        zaehler = "Fehler " + str(e)[:50]
    uls = "?"
    try:
        sub = unreal.ULSLoadingScreenSubsystem.get(ws[-1])
        uls = f"aktiv={sub.is_loading_screen_active()} an={sub.is_loading_screen_enabled()}"
    except Exception as e:  # noqa: BLE001
        uls = "Fehler " + str(e)[:40]
    unreal.log(f"ED50SPUR t={t:.2f} karte={mp} widgets={ls} zaehler={zaehler} uls=[{uls}] ton={[t.split('@')[0] for t in ton if 'Boar' not in t and 'Night' not in t and 'Wind' not in t and 'Rain' not in t]}")
_h = unreal.register_slate_post_tick_callback(_spur)
unreal.log("ED50SPUR start")
