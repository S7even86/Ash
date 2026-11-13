"""ed57: Code im Editor (Play läuft): Rand- und Textprüfung aller sichtbaren Widgets. Nur lesen.
Aufruf aus ed57_lib.ed(...): E.pruef(w) -> dict. Geometrie über BFL_AshMenuDaten.ScreenRect (FGeometry ist aus Python nicht lesbar):
liefert Lage und Größe in Pixeln der Ansicht (inkl. DPI-Skala)."""
import json
import unreal

V = unreal.SlateVisibility
SICHTBAR = (V.VISIBLE, V.SELF_HIT_TEST_INVISIBLE, V.HIT_TEST_INVISIBLE)
KLICK = ("Button", "CheckBox", "Slider", "SpinBox", "EditableTextBox", "EditableText", "ComboBoxString", "MultiLineEditableTextBox")
KLIPP_KLASSEN = ("ScrollBox", "ListView", "TileView", "TreeView")
_cdo = None


def welt():
    ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False) if x.get_name().startswith("L_Ash")]
    return ws[-1]


def rect(w, x):
    global _cdo
    if _cdo is None:
        _cdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/UI/Menus/BFL_AshMenuDaten").generated_class())
    pos, size = _cdo.call_method("ScreenRect", (x, w))
    return (pos.x, pos.y, size.x, size.y)


def skala(w):
    return float(unreal.WidgetLayoutLibrary.get_viewport_scale(w))


def ansicht(w):
    v = unreal.WidgetLayoutLibrary.get_viewport_size(w)
    return (float(v.x), float(v.y))


def lebende(w):
    """Alle Widgets in Widget-Bäumen von UserWidgets dieser Welt."""
    out = []
    for x in unreal.ObjectIterator(unreal.Widget):
        t = x.get_outer()
        u = t.get_outer() if t is not None else None
        if isinstance(u, unreal.UserWidget) and u.get_world() == w:
            out.append(x)
    return out


class Kette:
    """Wirksame Sichtbarkeit/Deckkraft/Klipp-Vorfahren eines Widgets (mit Zwischenspeicher je Pfadname)."""

    def __init__(self, w):
        self.w = w
        self.cache = {}

    def eltern(self, x):
        """Gibt das Eltern-Widget zurück (Panel, sonst der besitzende UserWidget; None am Viewport-Wurzel oder wenn nicht angezeigt)."""
        p = x.get_parent()
        if p is not None:
            return p
        t = x.get_outer()
        u = t.get_outer() if t is not None else None
        if isinstance(u, unreal.UserWidget) and u is not x:
            return u
        return None

    def info(self, x):
        k = x.get_path_name()
        r = self.cache.get(k)
        if r is not None:
            return r
        vis = x.get_visibility()
        op = float(x.get_render_opacity())
        klipp = x.get_class().get_name() in KLIPP_KLASSEN
        try:
            klipp = klipp or x.get_editor_property("clipping") != unreal.WidgetClipping.INHERIT
        except Exception:
            pass
        uw = isinstance(x, unreal.UserWidget)
        wurzel = uw and x.is_in_viewport()
        e = None if wurzel else self.eltern(x)
        if wurzel:
            pi = {"ok": True, "deck": 1.0, "treff": True, "klipp": [], "seite": None, "wurzel": None}
        elif e is None:
            pi = None
        else:
            pi = self.info(e)
        if pi is None or not pi["ok"]:
            r = {"ok": False, "deck": 0.0, "treff": False, "klick": False, "klipp": [], "seite": None, "wurzel": None}
        else:
            kl = list(pi["klipp"]) + ([x] if klipp else [])
            r = {"ok": vis in SICHTBAR, "deck": pi["deck"] * op, "treff": pi["treff"] and vis != V.HIT_TEST_INVISIBLE,
                 "klick": pi["treff"] and vis == V.VISIBLE, "klipp": kl,
                 "seite": x.get_class().get_name() if uw else pi["seite"],
                 "wurzel": x.get_class().get_name() if (wurzel and pi["wurzel"] is None) else pi["wurzel"]}
        self.cache[k] = r
        return r


def schnitt(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3])
    return (x0, y0, max(0.0, x1 - x0), max(0.0, y1 - y0))


def schrift(x):
    """(Text, Schriftgröße) für TextBlock/RichTextBlock, sonst None."""
    n = x.get_class().get_name()
    try:
        if isinstance(x, unreal.TextBlock):
            return str(x.get_text()), float(x.get_editor_property("font").size), bool(x.get_editor_property("auto_wrap_text")), float(x.get_editor_property("wrap_text_at"))
        if isinstance(x, unreal.RichTextBlock):
            st = x.get_editor_property("default_text_style_override")
            return str(x.get_text()), float(st.font.size), bool(x.get_editor_property("auto_wrap_text")), float(x.get_editor_property("wrap_text_at"))
    except Exception:
        return None
    return None


def kurz(x):
    p = x.get_path_name()
    teile = p.split(".")
    return ".".join(teile[-3:])[-110:]


def pruef(w, bild="", seitenfilter=None):
    s = skala(w)
    vb, vh = ansicht(w)
    ket = Kette(w)
    alle = lebende(w)
    sicht = []
    for x in alle:
        i = ket.info(x)
        if not i["ok"] or i["deck"] < 0.05:
            continue
        try:
            r = rect(w, x)
        except Exception:
            continue
        if r[2] < 1 or r[3] < 1:
            continue
        vis = r
        for k in i["klipp"]:
            if k is x:
                continue
            try:
                vis = schnitt(vis, rect(w, k))
            except Exception:
                pass
        if vis[2] < 1 or vis[3] < 1:
            continue
        sicht.append((x, i, r, vis))
    res = {"bild": bild, "ansicht": [vb, vh], "dpi": s, "sichtbar": len(sicht), "lebend": len(alle),
           "ueberstand": [], "text_eng": [], "text_klein": [], "ueberdeckt": []}
    # 1) Überstand über den Rand: nur oberste betroffene Widgets
    ueber = {}
    for x, i, r, vis in sicht:
        l, o, rr, u = vis[0], vis[1], vis[0] + vis[2], vis[1] + vis[3]
        d = {}
        if l < -1.0:
            d["links"] = round(-l, 1)
        if o < -1.0:
            d["oben"] = round(-o, 1)
        if rr > vb + 1.0:
            d["rechts"] = round(rr - vb, 1)
        if u > vh + 1.0:
            d["unten"] = round(u - vh, 1)
        if d:
            ueber[x.get_path_name()] = (x, i, r, d)
    for k, (x, i, r, d) in ueber.items():
        e = ket.eltern(x)
        if e is not None and e.get_path_name() in ueber:
            continue
        res["ueberstand"].append({"widget": kurz(x), "klasse": x.get_class().get_name(), "seite": i["seite"], "rand": d,
                                  "lage": [round(v, 1) for v in r]})
    # 2) Texte
    for x, i, r, vis in sicht:
        t = schrift(x)
        if t is None or not t[0].strip():
            continue
        text, fs, wrap, wat = t
        try:
            ds = x.get_desired_size()
        except Exception:
            continue
        dpx, dpy = ds.x * s, ds.y * s
        info = {"widget": kurz(x), "seite": i["seite"], "text": text[:60], "schrift": fs, "px": round(fs * s, 1),
                "zugeteilt": [round(r[2], 1), round(r[3], 1)], "gewuenscht": [round(dpx, 1), round(dpy, 1)]}
        gek = vis[2] < r[2] - 1.5 or vis[3] < r[3] - 1.5   # von einem Klipp-Vorfahren beschnitten
        if dpx > r[2] + 1.5 or dpy > r[3] + 1.5:
            info["art"] = "zu schmal/zu niedrig" + (" (beschnitten)" if gek else "")
            res["text_eng"].append(info)
        elif (wrap or wat > 0) and "\n" not in text and r[3] > 1.7 * fs * 1.2 * s:
            info["art"] = "umgebrochen (Näherung)"
            res["text_eng"].append(info)
        if fs * s < 14.0:
            res["text_klein"].append(info)
    # 3) Überdeckung anklickbarer Widgets
    kl = [(x, i, r, vis) for x, i, r, vis in sicht if i["klick"] and x.get_class().get_name() in KLICK]
    for a in range(len(kl)):
        xa, ia, ra, va = kl[a]
        pa = xa.get_path_name()
        for b in range(a + 1, len(kl)):
            xb, ib, rb, vb_ = kl[b]
            pb = xb.get_path_name()
            if pb.startswith(pa + ".") or pa.startswith(pb + "."):
                continue
            sc = schnitt(va, vb_)
            fl = sc[2] * sc[3]
            if fl < 16:
                continue
            kleiner = min(va[2] * va[3], vb_[2] * vb_[3])
            if fl < 0.1 * kleiner:
                continue
            res["ueberdeckt"].append({"a": kurz(xa), "b": kurz(xb), "seite": ia["seite"], "flaeche_px": round(fl)})
    return res


def speichere(res, pfad):
    import os
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    daten = []
    if os.path.exists(pfad):
        try:
            daten = json.load(open(pfad, encoding="utf-8"))
        except Exception:
            daten = []
    daten = [d for d in daten if d.get("bild") != res["bild"]]
    daten.append(res)
    json.dump(daten, open(pfad, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


# ---------------------------------------------------------------- Hauptmenü-Welt
def lob(w):
    L = unreal.load_asset("/Game/Ash/UI/Lobby/W_LobbyMenu").generated_class()
    r = unreal.WidgetLibrary.get_all_widgets_of_class(w, L, False)
    return r[0] if r else None


def main(w):
    return lob(w).get_editor_property("AshMain")


def seite(w, pfad, nur_sichtbar=False):
    c = unreal.load_asset("/Game/Ash/UI/Menus/" + pfad).generated_class() if not pfad.startswith("/") else unreal.load_asset(pfad).generated_class()
    r = [x for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, c, False) if x.get_parent() is not None or x.is_in_viewport()]
    return r[0] if r else None


PAGES = ["WBP_AshNewWorld", "WBP_AshBackups", "WBP_AshWorlds", "WBP_AshCharacters", "WBP_AshCoop", "WBP_AshSettings", "WBP_AshSaveWindow"]


def zu(w):
    """Alle Seiten über dem Hauptmenü schließen (jeweils die oberste, bis nichts mehr da ist)."""
    for _ in range(8):
        sec = lob(w).get_editor_property("SecondaryMenu")
        n = sec.get_children_count()
        if n == 0:
            break
        top = sec.get_child_at(n - 1)
        try:
            top.call_method("HmZurueck")
        except Exception:
            pass
        if sec.get_children_count() >= n:
            top.remove_from_parent()
    for c in ("WBP_AshLanding", "WBP_AshCharacterPick"):
        try:
            p = "/Game/Ash/UI/Lobby/" + c if c == "WBP_AshCharacterPick" else "/Game/Ash/UI/Menus/" + c
            for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.load_asset(p).generated_class(), False):
                x.remove_from_parent()
        except Exception:
            pass
