"""Pinsel und Symbole für das Ash-Interface „Hexer-Grundriss“ (Plan Paket 13, Task 1 Schritt 2), alles eigene Zeichnung mit
Pillow, nichts aus Spielen oder Asset-Paketen. Werte aus HUD-Vorgabe §3 und Fenster-Vorgabe §1.
- Pinsel T_AshUI_<Name>.png (RGBA, 2× der Größe bei 1080p) nach G:/AshLager/UI/brushes/, 9-Slice-Ränder in 2×-Pixeln in
  G:/AshLager/UI/brushes/margins.json (Unreal will den Rand als Anteil: Pixel / Bildbreite). DashedGold mit Zeichenart
  „Border“ verwenden (Kanten gekachelt, sonst werden die Striche gedehnt). CompassStrip deckt 360° auf 2048 px ab
  (N bei x = 0, x = Grad / 360 · 2048), das Kompass-Widget kachelt ihn (U-Versatz = Grad / 360).
- Symbole T_AshIcon_UI_<Name>.png (weiß, 24er-Raster, Linienstärke 2, 96 px) nach G:/AshLager/UI/icons/.
- Kontaktbogen docs/tests/bilder/interface/stil-pinsel.png für S7even.
Braucht die Schriften aus Tools/fetch_ui_fonts.py (G:/AshLager/Fonts/).
Aufruf:  python Tools/render_ui_brushes.py          (alles rendern + Kontaktbogen + Prüfung)
         python Tools/render_ui_brushes.py --check  (nur prüfen)
         python Tools/render_ui_brushes.py --siegel (nur das HUD-Siegel-Medaillon aus docs/concept-art)
         python Tools/render_ui_brushes.py --nacharbeit (nur Silhouette-Umriss + Symbole der Inventar-Fassung 2)"""
import json
import os
import random
import sys
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import fetch_ui_fonts as ff

PINSEL_DIR = "G:/AshLager/UI/brushes"
SIEGEL = "G:/Game/docs/concept-art/ash-hud-siegel-A-v1.png"  # Konzept-Siegel A (S7even 07.10.) ersetzt das gezeichnete Medaillon
SYMBOL_DIR = "G:/AshLager/UI/icons"
BOGEN = "G:/Game/docs/tests/bilder/interface/stil-pinsel.png"
S = 4  # Überabtastung für weiche Kanten


def hexf(h, a=1.0):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (round(a * 255),)


def rgba(r, g, b, a):
    return (r, g, b, round(a * 255))


# Farben (HUD-Vorgabe §3, Fenster-Vorgabe §1, Brief Task 1)
TEXT, TEXTDIM, GOLD = hexf("#EFE9DC"), hexf("#C9C2B4"), hexf("#D9A84A")
HEALTH, STAMINA, THIRST, WARMTH = hexf("#C8382C"), hexf("#D9B24A"), hexf("#4F8FD0"), hexf("#E08A3A")
COLD, XP, GOOD, RED = hexf("#6FB4E8"), hexf("#8FB36A"), hexf("#8FC27A"), hexf("#B8322A")
HUNGER = tuple(round(c * 0.75) for c in STAMINA[:3]) + (255,)
BOX, WINDOW, WINDOW_OPAQUE = rgba(8, 8, 10, .6), rgba(10, 10, 12, .74), rgba(10, 10, 12, .88)
TOOLTIP, LINE, LINESOFT = rgba(6, 6, 8, .92), rgba(255, 255, 255, .35), rgba(255, 255, 255, .14)
BUILD_WOOD, BUILD_STONE = hexf("#4A3A22", .6), hexf("#3A3F46", .6)
EISEN_HELL, EISEN_DUNKEL = hexf("#9A9894"), hexf("#34322F")  # Eisenrand (eigene Wahl, nicht in der Vorgabe)
WEISS, LEER, SCHWARZ = (255, 255, 255, 255), (255, 255, 255, 0), (0, 0, 0, 255)

# 9-Slice-Ränder in 2×-Pixeln
RAENDER = {"Box": 8, "Window": 8, "WindowOpaque": 8, "Tooltip": 8, "Btn": 12, "BtnHover": 12, "BtnPressed": 12,
           "GoldFrame": 12, "DashedGold": 16, "Key": 14, "BarBack": 6, "BarFill": 4, "Band": 56}
SYMBOLE = ["Hunger", "Durst", "Temperatur", "Naesse", "Muedigkeit", "Kalt", "Erfrierend", "Erschoepft", "Blutung", "Mond",
           "Muenze", "Gewicht", "Kat_Alles", "Kat_Waffen", "Kat_Ruestung", "Kat_Nahrung", "Kat_Material", "Kat_Quest",
           "Stoff_Holz", "Stoff_Stein", "Stoff_Lehm", "Stoff_Flagge", "Wetter_Klar", "Wetter_Wolken", "Wetter_Regen",
           "Wetter_Nebel", "Wetter_Schnee", "Pfeil", "Haken", "Schloss", "Sanduhr", "Schliessen", "Pin", "Steam",
           "Fackel", "Kat_Werkzeug", "Kat_Bauteile", "Suche", "Person", "Halskette", "Ring"]
# Nacharbeit Inventar Fassung 2 (08.10.): neue Symbole + Silhouette als Umriss; nur diese schreibt --nacharbeit
NACHARBEIT = ["Kat_Werkzeug", "Kat_Bauteile", "Suche", "Person", "Halskette", "Ring"]


# ---------- Grundwerkzeuge ----------
def neu(w, h, farbe=(0, 0, 0, 0)):
    img = Image.new("RGBA", (w * S, h * S), farbe)
    return img, ImageDraw.Draw(img)


def klein(img, f=S):
    """Verkleinern mit vormultipliziertem Alpha (keine dunklen Säume an weichen Kanten)."""
    return img.convert("RGBa").resize((round(img.width / f), round(img.height / f)), Image.LANCZOS).convert("RGBA")


def ueber(*ebenen):
    out = ebenen[0]
    for e in ebenen[1:]:
        out = Image.alpha_composite(out, e)
    return out


def verlauf(w, h, oben, unten):
    m = Image.linear_gradient("L").resize((w, h))
    return Image.composite(Image.new("RGBA", (w, h), unten), Image.new("RGBA", (w, h), oben), m)


def koernen(img, staerke=1.2, alpha=False):
    """Feines Rauschen gegen Farbstufen in dunklen Verläufen (8 Bit)."""
    n = Image.effect_noise(img.size, staerke)
    r, g, b, a = img.split()
    r, g, b = (ImageChops.add(c, n, 1, -128) for c in (r, g, b))
    if alpha:
        a = ImageChops.add(a, Image.effect_noise(img.size, staerke), 1, -128)
    return Image.merge("RGBA", (r, g, b, a))


def schatten(ebene, radius, deckung=0.7, versatz=(0, 0), wachsen=0):
    """Weicher schwarzer Schatten aus dem Alpha einer Ebene."""
    a = ebene.getchannel("A")
    if wachsen:
        a = a.filter(ImageFilter.MaxFilter(wachsen))
    a = a.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: round(v * deckung))
    s = Image.new("RGBA", ebene.size, (0, 0, 0, 0))
    s.putalpha(ImageChops.offset(a, *versatz))
    return s


def punkte(pts, schritt):
    """Polylinie verdichten (Punkt alle `schritt` Einheiten)."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(hypot(x1 - x0, y1 - y0) / schritt))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return out + pts[-1:]


def zug(d, pts, breite, skala, farbe=WEISS, zu=False):
    """Strich als Kette von Kreisen: runde Enden und Ecken ohne Sonderfälle."""
    pts = list(pts) + (list(pts[:1]) if zu else [])
    r = breite * skala / 2
    for x, y in punkte(pts, breite / 8):
        d.ellipse([x * skala - r, y * skala - r, x * skala + r, y * skala + r], fill=farbe)


def ellipse_pkt(cx, cy, rx, ry=None, a0=0, a1=360, schritt=0.05):
    ry = rx if ry is None else ry
    n = max(8, int(radians(abs(a1 - a0)) * max(rx, ry) / schritt))
    return [(cx + rx * cos(radians(a0 + (a1 - a0) * i / n)), cy + ry * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def bez(p0, p1, p2, p3, n=40):
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * e
                  for a, b, c, e in zip(p0, p1, p2, p3)) for t in (i / n for i in range(n + 1))]


def neun(img, m, w, h, kacheln=False):
    """9-Slice wie Unreal: Ecken fest, Kanten und Mitte gedehnt (kacheln=True: Kanten gekachelt wie Zeichenart Border)."""
    W, H = img.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    spalten = [(0, m, 0, m), (m, W - m, m, w - m), (W - m, W, w - m, w)]
    zeilen = [(0, m, 0, m), (m, H - m, m, h - m), (H - m, H, h - m, h)]
    for sx0, sx1, dx0, dx1 in spalten:
        for sy0, sy1, dy0, dy1 in zeilen:
            teil, gr = img.crop((sx0, sy0, sx1, sy1)), (dx1 - dx0, dy1 - dy0)
            if gr[0] <= 0 or gr[1] <= 0:
                continue
            if kacheln and (sx0 == m) != (sy0 == m):
                kachel = Image.new("RGBA", gr)
                for x in range(0, gr[0], teil.width):
                    for y in range(0, gr[1], teil.height):
                        kachel.paste(teil, (x, y))
                teil = kachel
            else:
                teil = teil.resize(gr, Image.BILINEAR)
            out.paste(teil, (dx0, dy0))
    return out


def kachel_rauschen(n, zellen, seed, streck=(1, 1)):
    """Kachelbares weiches Rauschen: kleines Zufallsbild 3×3 kacheln, hochrechnen, Mitte ausschneiden."""
    rnd = random.Random(seed)
    zx, zy = zellen * streck[0], zellen * streck[1]
    k = Image.new("L", (zx, zy))
    k.putdata([rnd.randint(0, 255) for _ in range(zx * zy)])
    g = Image.new("L", (zx * 3, zy * 3))
    for i in range(3):
        for j in range(3):
            g.paste(k, (i * zx, j * zy))
    return g.resize((n * 3, n * 3), Image.BICUBIC).crop((n, n, 2 * n, 2 * n))


# ---------- Pinsel ----------
def kasten(w, h, fill, linie, hell=5, lw=2):
    oben = tuple(max(0, min(255, c + hell)) for c in fill[:3]) + (fill[3],)
    img = verlauf(w * S, h * S, oben, fill)
    e, d = neu(w, h)
    d.rectangle([0, 0, w * S - 1, h * S - 1], outline=linie, width=lw * S)
    return koernen(klein(ueber(img, e)))


def ecke():
    img, d = neu(46, 46)
    d.rectangle([0, 0, 46 * S - 1, 4 * S - 1], fill=GOLD)
    d.rectangle([0, 0, 4 * S - 1, 46 * S - 1], fill=GOLD)
    d.polygon([(12 * S, 7 * S), (17 * S, 12 * S), (12 * S, 17 * S), (7 * S, 12 * S)], fill=GOLD)
    return klein(img)


def goldrahmen():
    img, d = neu(64, 64)
    for i in range(8):  # weicher Schein nach innen
        d.rectangle([(4 + i) * S, (4 + i) * S, (60 - i) * S - 1, (60 - i) * S - 1], outline=GOLD[:3] + (60 - 7 * i,), width=S)
    d.rectangle([0, 0, 64 * S - 1, 64 * S - 1], outline=GOLD, width=4 * S)
    return klein(img)


def gestrichelt():
    """Kante 16..48 gekachelt (Periode 16: 4 aus, 8 an, 4 aus), Ecken als volle Winkel 0..12."""
    img, d = neu(64, 64)
    an = [(0, 12), (20, 28), (36, 44), (52, 64)]
    for a, b in an:
        for box in ([a, 0, b, 4], [a, 60, b, 64], [0, a, 4, b], [60, a, 64, b]):
            d.rectangle([v * S for v in box[:2]] + [v * S - 1 for v in box[2:]], fill=GOLD)
    return klein(img)


def taste():
    img, d = neu(64, 64)
    d.rounded_rectangle([0, 0, 64 * S - 1, 64 * S - 1], radius=8 * S, fill=BOX)
    e, de = neu(64, 64)  # Rand (unten dicker = Tastenkappe) als eigene Ebene über dem Grund
    de.rounded_rectangle([0, 0, 64 * S - 1, 64 * S - 1], radius=8 * S, fill=LINE)
    de.rounded_rectangle([2 * S, 2 * S, 62 * S - 1, 59 * S - 1], radius=6 * S, fill=(0, 0, 0, 0))
    return koernen(klein(ueber(img, e)))


def leiste_grund():
    img, d = neu(48, 28)
    d.rectangle([0, 0, 48 * S - 1, 28 * S - 1], fill=(0, 0, 0, 235))
    d.rectangle([2 * S, 2 * S, 46 * S - 1, 26 * S - 1], fill=WINDOW_OPAQUE)
    e, de = neu(48, 28)
    de.rectangle([2 * S, 2 * S, 46 * S - 1, 26 * S - 1], outline=LINESOFT, width=2 * S)
    return klein(ueber(img, e))


def leiste_fuellung():
    h = 28
    werte = [255 if y < 0.3 * h else round(228 - 42 * (y - 0.3 * h) / (0.7 * h)) for y in range(h)]
    sp = Image.new("L", (1, h))
    sp.putdata(werte)
    g = sp.resize((48, h), Image.NEAREST)
    return Image.merge("RGBA", (g, g, g, Image.new("L", (48, h), 255)))


def lebensleiste():
    """Rahmen zum Überlegen: schwarzer Außen-, heller Innenrand, Pfeilende rechts, 4 Kerben; Inneres frei für die Füllung."""
    W, H, tip = 692, 54, 27

    def poly(e):
        k = e * sqrt(2)
        return [(e * S, e * S), ((W - tip + e - k) * S, e * S), ((W - 1 - k) * S, H / 2 * S),
                ((W - tip + e - k) * S, (H - 1 - e) * S), (e * S, (H - 1 - e) * S)]
    img, d = neu(W, H)
    d.polygon(poly(0), fill=(0, 0, 0, 235))
    d.polygon(poly(2), fill=LINESOFT)
    d.polygon(poly(4), fill=(0, 0, 0, 0))
    for f in (0.2, 0.4, 0.6, 0.8):
        x = round(f * (W - tip))
        d.rectangle([x * S, 4 * S, (x + 2) * S - 1, (H - 4) * S - 1], fill=(0, 0, 0, 200))
        d.rectangle([(x + 2) * S, 4 * S, (x + 3) * S - 1, (H - 4) * S - 1], fill=LINESOFT)
    return klein(img)


def eisen_ring(img, c, r_aussen, r_innen):
    """Eisenrand: diagonaler Verlauf hell (oben links) → dunkel, als Ring maskiert, mit dunklen Kanten."""
    n = img.width
    g = Image.linear_gradient("L").resize((n, n))
    v = ImageChops.add(g, g.transpose(Image.TRANSPOSE), 2)  # (oben→unten + links→rechts) / 2
    v = v.point(lambda x: max(0, min(255, round((x - 60) * 255 / 135))))
    eisen = Image.composite(Image.new("RGBA", (n, n), EISEN_DUNKEL), Image.new("RGBA", (n, n), EISEN_HELL), v)
    m = Image.new("L", (n, n), 0)
    dm = ImageDraw.Draw(m)
    dm.ellipse([c - r_aussen, c - r_aussen, c + r_aussen, c + r_aussen], fill=255)
    dm.ellipse([c - r_innen, c - r_innen, c + r_innen, c + r_innen], fill=0)
    img.paste(eisen, (0, 0), m)
    d = ImageDraw.Draw(img)
    d.ellipse([c - r_aussen, c - r_aussen, c + r_aussen, c + r_aussen], outline=(0, 0, 0, 220), width=2 * S)
    d.ellipse([c - r_innen, c - r_innen, c + r_innen, c + r_innen], outline=(0, 0, 0, 160), width=S)


def ring():
    img, d = neu(92, 92)
    c = 46 * S
    d.ellipse([c - 40 * S, c - 40 * S, c + 40 * S, c + 40 * S], fill=WINDOW)
    eisen_ring(img, c, 45 * S, 40 * S)
    return klein(img)


def ring_maske():
    img, d = neu(92, 92)
    c = 46 * S
    d.ellipse([c - 40 * S, c - 40 * S, c + 40 * S, c + 40 * S], fill=WEISS)
    return klein(img)


def medaillon():
    """HUD-Siegel: liegt das Konzept-Siegel A vor (docs/concept-art, S7even 07.10.), wird es auf den sichtbaren Kreis
    beschnitten und auf 216 px gebracht – gleicher Pinselname „Medallion“, darum kein Blueprint-Umbau. Sonst das alte
    gezeichnete Eisen-Medaillon (Kreis mit drei Schnitten und Mittel-Rune) als Rückfall."""
    if os.path.isfile(SIEGEL):
        im = Image.open(SIEGEL).convert("RGBA")
        l, t, r, b = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
        cx, cy, h = (l + r) / 2, (t + b) / 2, max(r - l, b - t) / 2 + 4
        return im.crop((round(cx - h), round(cy - h), round(cx + h), round(cy + h))).resize((216, 216), Image.LANCZOS)
    img, d = neu(216, 216)
    c = 108 * S
    d.ellipse([c - 92 * S, c - 92 * S, c + 92 * S, c + 92 * S], fill=rgba(10, 10, 12, .92))
    eisen_ring(img, c, 106 * S, 90 * S)
    for k in range(8):  # Nieten
        a = radians(22.5 + 45 * k)
        x, y = c + 98 * S * cos(a), c + 98 * S * sin(a)
        d.ellipse([x - 4 * S, y - 3 * S, x + 4 * S, y + 5 * S], fill=(0, 0, 0, 150))
        d.ellipse([x - 4 * S, y - 4 * S, x + 4 * S, y + 4 * S], fill=hexf("#B5B2AC"))
    d.ellipse([c - 80 * S, c - 80 * S, c + 80 * S, c + 80 * S], outline=LINESOFT, width=2 * S)
    sig, ds = neu(216, 216)
    for a0 in (270, 30, 150):  # drei Bögen zwischen den Schnitten
        zug(ds, ellipse_pkt(108, 108, 56, a0=a0 + 14, a1=a0 + 120 - 14, schritt=0.5), 7, S, GOLD)
    zug(ds, [(108, 82), (108, 140)], 7, S, GOLD)
    ds.polygon([(108 * S, 58 * S), (118 * S, 70 * S), (108 * S, 82 * S), (98 * S, 70 * S)], fill=GOLD)
    zug(ds, [(108, 100), (124, 114)], 7, S, GOLD)
    zug(ds, [(108, 118), (92, 132)], 7, S, GOLD)
    return klein(ueber(img, schatten(sig, 3 * S, 0.8, (0, 2 * S)), sig))


def kompass():
    """2048 px = 360°, N bei x = 0; 16 Striche (lang alle 45°), Buchstaben in Oswald; über 3 Breiten gezeichnet und
    die Mitte ausgeschnitten, damit Schatten und Buchstaben am Rand nahtlos umlaufen."""
    W, H = 2048, 100
    img = Image.new("RGBA", (3 * W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    gross, klein_ = schrift("Oswald", 500, 40), schrift("Oswald", 500, 28)
    namen = ["N", "NO", "O", "SO", "S", "SW", "W", "NW"]
    for k in (0, 1, 2):
        for i in range(16):
            x = k * W + i * W // 16
            if i % 2 == 0:
                d.rectangle([x - 2, 68, x + 1, 96], fill=TEXT[:3] + (235,))
                n = namen[i // 2]
                d.text((x, 38), n, font=gross if len(n) == 1 else klein_, fill=GOLD if n == "N" else TEXT, anchor="mm")
            else:
                d.rectangle([x - 1, 82, x, 96], fill=TEXT[:3] + (170,))
    return ueber(schatten(img, 3, 0.75, (0, 2)), img).crop((W, 0, 2 * W, H))


def marke(art):
    img, d = neu(64, 64)
    p = lambda pts: [(x * S, y * S) for x, y in pts]
    if art == "Flag":
        d.rounded_rectangle([16 * S, 6 * S, 21 * S, 58 * S], radius=2 * S, fill=WEISS)
        d.polygon(p([(21, 8), (54, 8), (45, 20), (54, 32), (21, 32)]), fill=WEISS)
        d.rounded_rectangle([10 * S, 55 * S, 27 * S, 60 * S], radius=2 * S, fill=WEISS)
    elif art == "Player":
        d.ellipse([21 * S, 21 * S, 43 * S, 43 * S], fill=WEISS)
        d.ellipse([12 * S, 12 * S, 52 * S, 52 * S], outline=WEISS, width=4 * S)
    elif art == "Grave":
        d.rectangle([28 * S, 8 * S, 36 * S, 48 * S], fill=WEISS)
        d.rectangle([18 * S, 18 * S, 46 * S, 26 * S], fill=WEISS)
        d.chord([12 * S, 44 * S, 52 * S, 68 * S], 180, 360, fill=WEISS)
    elif art == "Quest":
        for k in range(12):
            zug(d, ellipse_pkt(32, 32, 22, a0=30 * k, a1=30 * k + 17, schritt=0.3), 5, S)
        d.ellipse([28 * S, 28 * S, 36 * S, 36 * S], fill=WEISS)
    elif art == "Place":
        rechts = [(50, 10), (50, 28)] + bez((50, 28), (50, 42), (41, 50), (32, 57))
        links = [(64 - x, y) for x, y in reversed(rechts)]
        d.polygon(p(rechts + links), fill=WEISS)
    return klein(ueber(schatten(img, 3 * S, 0.75, (0, S), wachsen=9), img))


def zielpunkt():
    img, d = neu(32, 32)
    d.ellipse([7 * S, 7 * S, 25 * S, 25 * S], fill=WEISS)
    return klein(ueber(schatten(img, 2 * S, 0.7, (0, S), wachsen=5), img))


def band():
    W, H, m = 256, 160, 56
    glatt = lambda t: t * t * (3 - 2 * t)
    a = Image.new("L", (W, H))
    a.putdata([round(0.82 * 255 * glatt(min(1, min(x, W - 1 - x) / m)) * glatt(min(1, min(y, H - 1 - y) / m)))
               for y in range(H) for x in range(W)])
    img = Image.new("RGBA", (W, H), TOOLTIP[:3] + (0,))
    img.putalpha(a)
    return koernen(img, 1.0, alpha=True)


def papierkorn(n=1024, tief=206, hoch=250):
    """Kachelbares Papierkorn, neutral hell (zum Multiplizieren)."""
    teile = [kachel_rauschen(n, 6, 1), kachel_rauschen(n, 24, 2), kachel_rauschen(n, 96, 3),
             kachel_rauschen(n, 64, 4, streck=(1, 8)), Image.effect_noise((n, n), 40)]
    m = teile[0]
    for t, w in zip(teile[1:], (0.45, 0.3, 0.25, 0.18)):
        m = Image.blend(m, t, w)
    lo, hi = m.getextrema()
    return m.point(lambda v: round(tief + (v - lo) * (hoch - tief) / max(1, hi - lo)))


def pergament():
    g = papierkorn()
    return Image.merge("RGBA", (g, g, g, Image.new("L", g.size, 255)))


def vignette():
    W, H = 256, 144
    glatt = lambda t: t * t * (3 - 2 * t)
    a = Image.new("L", (W, H))
    a.putdata([round(255 * glatt(max(0, min(1, (hypot((x - W / 2 + .5) / (W / 2), (y - H / 2 + .5) / (H / 2)) / sqrt(2) - .45) / .55))))
               for y in range(H) for x in range(W)])
    img = Image.new("RGBA", (1024, 576), (0, 0, 0, 0))
    img.putalpha(a.resize((1024, 576), Image.BICUBIC))
    return koernen(img, 1.0, alpha=True)


def zettel():
    """Blasser Zettel: Grundfarbe Text #EFE9DC × Papierkorn, Ränder leicht gerissen und zum Rand hin dunkler."""
    W, H, r = 384, 480, random.Random(7)
    rand = []
    for (x0, y0), (x1, y1) in [((16, 18), (366, 14)), ((366, 14), (370, 462)), ((370, 462), (14, 466)), ((14, 466), (16, 18))]:
        for i in range(24):
            t = i / 24
            rand.append(((x0 + (x1 - x0) * t + r.uniform(-2.5, 2.5)) * S, (y0 + (y1 - y0) * t + r.uniform(-2.5, 2.5)) * S))
    m = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(m).polygon(rand, fill=255)
    m = m.resize((W, H), Image.LANCZOS)
    papier = Image.new("RGB", (W, H), TEXT[:3])
    korn = papierkorn(512, 226, 255).crop((0, 0, W, H)).convert("RGB")
    rand_dunkel = m.filter(ImageFilter.GaussianBlur(28)).point(lambda v: round(255 * (0.82 + 0.18 * v / 255))).convert("RGB")
    papier = ImageChops.multiply(ImageChops.multiply(papier, korn), rand_dunkel).convert("RGBA")
    papier.putalpha(m.point(lambda v: round(v * 0.94)))
    return ueber(schatten(papier, 6, 0.35, (3, 5)), papier)


def silhouette():
    """Figur im Inventar (Fenster-Vorgabe §2, Fix-Runde 1 der Inventar-Fassung 2, S7even 08.10.): Vorderansicht wie die Figur der
    Vorschau (Kopf, Schultern, Arme, getrennte Beine; eigene Zeichnung im Raster 100 × 220), weiche helle Linie (~4 px in 2×,
    Text #EFE9DC 60 %), leichte dunkle Füllung (Schwarz 35 %), schwacher goldener Schein außen. 240 × 600 bei 1080p (2× = 480 × 1200;
    schmal, damit die Plätze dicht an der Figur stehen)."""
    W, H = 480, 1200
    sk = 1200 / 228 * S                      # Rastereinheit -> Pixel der Überabtastung
    ox, oy = (W * S - 100 * sk) / 2, 4 * sk  # mittig, oben 4 Einheiten Luft
    q = lambda pts: [(ox + x * sk, oy + y * sk) for x, y in pts]
    # Umriss (Hals links unten im Uhrzeigersinn um den Körper): Schulterbogen, Arm, Bein, Schritt, Bein, Arm, Schulterbogen
    koerper = (bez((38, 40), (24, 44), (16, 52), (14, 68)) + [(10, 118), (22, 118), (28, 76), (30, 138), (26, 212), (40, 212), (50, 146),
               (60, 212), (74, 212), (70, 138), (72, 76), (78, 118), (90, 118), (86, 68)] + bez((86, 68), (84, 52), (76, 44), (62, 40))
               + bez((62, 40), (56, 44), (44, 44), (38, 40)))
    kopf = ellipse_pkt(50, 22, 14)
    flaeche, df = neu(W, H)
    df.polygon(q(koerper), fill=(0, 0, 0, 89))
    df.polygon(q(kopf), fill=(0, 0, 0, 89))
    linie, dl = neu(W, H)
    farbe = TEXT[:3] + (153,)
    breite = 4 * S / sk                      # 4 px der 2×-Textur in Rastereinheiten
    for pts, zu in ((koerper, True), (kopf, True), (bez((38, 40), (44, 44), (56, 44), (62, 40)), False)):
        zug(dl, [(ox / sk + x, oy / sk + y) for x, y in pts], breite, sk, farbe, zu)
    form = ueber(flaeche, linie)
    m = form.getchannel("A").point(lambda v: 255 if v else 0).filter(ImageFilter.MaxFilter(9))
    schein = Image.new("RGBA", form.size, GOLD[:3] + (0,))
    innen = form.getchannel("A").point(lambda v: 0 if v else 255)   # Schein nur außen (die Füllung ist halbdurchsichtig)
    schein.putalpha(ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(26 * S)).point(lambda v: round(v * 0.22)), innen))
    return klein(ueber(schein, form))


def hex_knopf():
    img, d = neu(96, 96)
    pts = [(48 + 44 * cos(radians(-90 + 60 * k)), 48 + 44 * sin(radians(-90 + 60 * k))) for k in range(6)]
    d.polygon([(x * S, y * S) for x, y in pts], fill=WINDOW)
    e, de = neu(96, 96)
    zug(de, pts, 2, S, LINE, zu=True)
    img = ueber(img, e)
    d = ImageDraw.Draw(img)
    for pfeil in ([(28, 38), (66, 38)], [(59, 31), (66, 38), (59, 45)], [(30, 58), (68, 58)], [(37, 51), (30, 58), (37, 65)]):
        zug(d, pfeil, 4, S, TEXT)
    return klein(img)


def toenung(farbe):
    return Image.new("RGBA", (64, 64), farbe)


PINSEL = {
    "Box": lambda: kasten(128, 128, BOX, LINE),
    "Window": lambda: kasten(128, 128, WINDOW, LINESOFT),
    "WindowOpaque": lambda: kasten(128, 128, WINDOW_OPAQUE, LINESOFT),
    "Tooltip": lambda: kasten(128, 128, TOOLTIP, GOLD),
    "Corner": ecke,
    "GoldFrame": goldrahmen,
    "DashedGold": gestrichelt,
    "Key": taste,
    "BarBack": leiste_grund,
    "BarFill": leiste_fuellung,
    "HealthBar": lebensleiste,
    "Btn": lambda: kasten(96, 56, WINDOW, LINESOFT, hell=10),
    "BtnHover": lambda: kasten(96, 56, tuple(c + 8 for c in WINDOW[:3]) + WINDOW[3:], GOLD, hell=12),
    "BtnPressed": lambda: kasten(96, 56, TOOLTIP, GOLD[:3] + (180,), hell=-5),
    "Ring": ring,
    "RingMask": ring_maske,
    "Medallion": medaillon,
    "CompassStrip": kompass,
    "Mark_Flag": lambda: marke("Flag"),
    "Mark_Player": lambda: marke("Player"),
    "Mark_Grave": lambda: marke("Grave"),
    "Mark_Quest": lambda: marke("Quest"),
    "Mark_Place": lambda: marke("Place"),
    "Reticle": zielpunkt,
    "Band": band,
    "Parchment": pergament,
    "Vignette": vignette,
    "Note": zettel,
    "Hex": hex_knopf,
    "TintWood": lambda: toenung(BUILD_WOOD),
    "TintStone": lambda: toenung(BUILD_STONE),
    "Silhouette": silhouette,
}


# ---------- Symbole (24er-Raster, Strich 2 Einheiten, 96 px) ----------
IK = 96
U = IK * S / 24  # Pixel je Rastereinheit in der Überabtastung


def strich(d, pts, zu=False):
    zug(d, pts, 2, U, WEISS, zu)


def punkt(d, x, y, r):
    d.ellipse([(x - r) * U, (y - r) * U, (x + r) * U, (y + r) * U], fill=WEISS)


def flaeche(d, pts):
    d.polygon([(x * U, y * U) for x, y in pts], fill=WEISS)


def tropfen(x, spitze, cy, r):
    links = bez((x, spitze), (x - r * 0.3, spitze + (cy - spitze) * 0.4), (x - r, cy - r * 0.8), (x - r, cy))
    unten = ellipse_pkt(x, cy, r, a0=180, a1=0)
    rechts = bez((x + r, cy), (x + r, cy - r * 0.8), (x + r * 0.3, spitze + (cy - spitze) * 0.4), (x, spitze))
    return links + unten + rechts


def dreh(pts, grad, um, nach):
    """Punkte um `um` drehen (Grad, im Uhrzeigersinn) und nach `nach` verschieben."""
    c, s = cos(radians(grad)), sin(radians(grad))
    return [(nach[0] + (x - um[0]) * c - (y - um[1]) * s, nach[1] + (x - um[0]) * s + (y - um[1]) * c) for x, y in pts]


def rrect(x0, y0, x1, y1, r):
    return (ellipse_pkt(x1 - r, y0 + r, r, a0=-90, a1=0) + ellipse_pkt(x1 - r, y1 - r, r, a0=0, a1=90)
            + ellipse_pkt(x0 + r, y1 - r, r, a0=90, a1=180) + ellipse_pkt(x0 + r, y0 + r, r, a0=180, a1=270))


def umriss(d, scheiben, rechtecke=()):
    """Umriss einer Vereinigung aus Kreisen und Rechtecken: nur Randpunkte, die in keiner anderen Form liegen."""
    def drin(x, y, ausser):
        return (any(i != ausser and hypot(x - cx, y - cy) < r - 0.02 for i, (cx, cy, r) in enumerate(scheiben))
                or any(("r", j) != ausser and x0 + .02 < x < x1 - .02 and y0 + .02 < y < y1 - .02 for j, (x0, y0, x1, y1) in enumerate(rechtecke)))
    pts = [p for i, (cx, cy, r) in enumerate(scheiben) for p in ellipse_pkt(cx, cy, r) if not drin(*p, i)]
    for j, (x0, y0, x1, y1) in enumerate(rechtecke):
        pts += [p for p in punkte([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 0.05) if not drin(*p, ("r", j))]
    for x, y in pts:
        d.ellipse([(x - 1) * U, (y - 1) * U, (x + 1) * U, (y + 1) * U], fill=WEISS)


def wolke(d, dy=0.0):
    umriss(d, [(8, 14 + dy, 4), (13.5, 10.5 + dy, 5.5), (17.5, 14.5 + dy, 3.5)], [(8, 14 + dy, 17.5, 18 + dy)])


def welle(y, x0=3, x1=21, amp=1.0, periode=6):
    return [(x0 + (x1 - x0) * i / 80, y + amp * sin((x1 - x0) * i / 80 / periode * 2 * pi)) for i in range(81)]


def s_muedigkeit(d, img):
    """Halb geschlossenes Auge: oberes Lid als Fläche bis y = 11, darunter halbe Pupille und Unterlid."""
    oben = [p for p in bez((2.5, 12), (7, 4.5), (17, 4.5), (21.5, 12)) if p[1] <= 11]
    flaeche(d, oben)
    strich(d, oben + oben[:1])
    pupille = Image.new("RGBA", img.size, LEER)
    punkt(ImageDraw.Draw(pupille), 12, 12.3, 3.4)
    maske = Image.new("L", img.size, 0)
    ImageDraw.Draw(maske).rectangle([0, 12.3 * U, img.width, img.height], fill=255)
    img.paste(pupille, (0, 0), maske)
    strich(d, bez((2.5, 12), (7, 19.5), (17, 19.5), (21.5, 12)))


def s_kalt(d, img):
    for k in range(3):
        a = radians(90 + 60 * k)
        strich(d, [(12 - 9 * cos(a), 12 - 9 * sin(a)), (12 + 9 * cos(a), 12 + 9 * sin(a))])
    for k in range(6):
        a = radians(90 + 60 * k)
        u, v = (cos(a), sin(a)), (-sin(a), cos(a))
        b = (12 + 5.5 * u[0], 12 + 5.5 * u[1])
        for s in (-1, 1):
            strich(d, [b, (12 + 8 * u[0] + s * 2.4 * v[0], 12 + 8 * u[1] + s * 2.4 * v[1])])


def s_mond(d, img):
    c1, r1, c2, r2 = (12, 12), 8.5, (16, 9), 7
    pts = ([p for p in ellipse_pkt(*c1, r1) if hypot(p[0] - c2[0], p[1] - c2[1]) > r2]
           + [p for p in ellipse_pkt(*c2, r2) if hypot(p[0] - c1[0], p[1] - c1[1]) < r1])
    for x, y in pts:
        d.ellipse([(x - 1) * U, (y - 1) * U, (x + 1) * U, (y + 1) * U], fill=WEISS)


def s_temperatur(d, img):
    cx, rt, cy, rb = 10, 2, 17.3, 3.9
    dy = sqrt(rb * rb - rt * rt)
    a = degrees(atan2(-dy, rt))
    strich(d, ellipse_pkt(cx, cy, rb, a0=a, a1=180 - a) + [(cx - rt, 5)] + ellipse_pkt(cx, 5, rt, a0=180, a1=360)
           + [(cx + rt, cy - dy)])
    punkt(d, cx, cy, 1.6)
    for y in (5.5, 9, 12.5):
        strich(d, [(15.5, y), (18.5, y)])


SYMBOL_ZEICHNER = {
    "Hunger": lambda d, i: (strich(d, dreh(ellipse_pkt(0, 0, 7.5, 5.5), -45, (0, 0), (14, 10)), True),  # Keule
                            strich(d, [(9.5, 14.5), (5.8, 18.2)]), punkt(d, 6.72, 19.96, 2.1), punkt(d, 4.04, 17.28, 2.1)),
    "Durst": lambda d, i: strich(d, tropfen(12, 2.5, 15, 6.2), True),
    "Temperatur": s_temperatur,
    "Naesse": lambda d, i: (strich(d, tropfen(12, 2, 10, 4.5), True), strich(d, welle(19.5))),
    "Muedigkeit": s_muedigkeit,
    "Kalt": s_kalt,
    "Erfrierend": lambda d, i: (strich(d, [(3, 4.5), (21, 4.5)]),
                                [flaeche(d, [(x - 1.8, 4.5), (x + 1.8, 4.5), (x, l)]) for x, l in [(5.5, 14), (10, 19.5), (14.5, 12), (19, 17)]]),
    "Erschoepft": lambda d, i: (strich(d, [(13.5, 2.5), (5.5, 13), (11, 13), (9.5, 21.5), (18.5, 10), (13, 10), (15, 2.5)], True),
                                zug(d, [(4, 4), (20, 20)], 5, U, LEER), strich(d, [(4, 4), (20, 20)])),  # Blitz durchgestrichen
    "Blutung": lambda d, i: (strich(d, tropfen(14.5, 6, 16, 5), True), flaeche(d, tropfen(5.5, 11, 15, 2.2)),
                             strich(d, [(3, 7), (9, 3.5)])),
    "Mond": s_mond,
    "Muenze": lambda d, i: (strich(d, ellipse_pkt(12, 12, 8.5), True), flaeche(d, [(12, 8.5), (15.5, 12), (12, 15.5), (8.5, 12)])),
    "Gewicht": lambda d, i: (strich(d, [(4.5, 21), (19.5, 21), (17, 9), (7, 9)], True), strich(d, ellipse_pkt(12, 6, 2.6), True)),
    "Kat_Alles": lambda d, i: [strich(d, rrect(x, y, x + 6.5, y + 6.5, 1.5), True) for x in (4, 13.5) for y in (4, 13.5)],
    "Kat_Waffen": lambda d, i: (strich(d, [(8.5, 13.5), (18.5, 3.5), (20.5, 3.5), (20.5, 5.5), (10.5, 15.5)], True),
                                strich(d, [(5.5, 12.5), (11.5, 18.5)]), strich(d, [(8.5, 15.5), (5, 19)]), punkt(d, 4.2, 19.8, 1.6)),
    "Kat_Ruestung": lambda d, i: (strich(d, [(4.5, 6), (9, 3.5), (12, 6.5), (15, 3.5), (19.5, 6), (17, 10), (17.5, 19), (12, 21),
                                             (6.5, 19), (7, 10)], True), strich(d, [(12, 10), (12, 18)])),
    "Kat_Nahrung": lambda d, i: (strich(d, bez((12, 8.5), (14.5, 6), (20.5, 7), (20, 13)) + bez((20, 13), (19.5, 18.5), (15.5, 21.5), (12, 20))
                                        + bez((12, 20), (8.5, 21.5), (4.5, 18.5), (4, 13)) + bez((4, 13), (3.5, 7), (9.5, 6), (12, 8.5))),
                                 strich(d, [(12, 8.5), (12.8, 4.5)]),
                                 flaeche(d, bez((13.5, 5), (14.5, 2.5), (17.5, 2), (19.5, 3)) + bez((19.5, 3), (18, 5.5), (15, 6), (13.5, 5)))),
    "Kat_Material": lambda d, i: (strich(d, [(12, 3), (20, 7.5), (20, 16.5), (12, 21), (4, 16.5), (4, 7.5)], True),
                                  strich(d, [(4, 7.5), (12, 12), (20, 7.5)]), strich(d, [(12, 12), (12, 21)])),
    "Kat_Quest": lambda d, i: (strich(d, rrect(4, 3, 20, 7.5, 2.25), True), strich(d, rrect(4, 16.5, 20, 21, 2.25), True),
                               [strich(d, p) for p in ([(6.5, 7.5), (6.5, 16.5)], [(17.5, 7.5), (17.5, 16.5)],
                                                       [(9.5, 10.5), (14.5, 10.5)], [(9.5, 13.5), (14.5, 13.5)])]),
    "Stoff_Holz": lambda d, i: [(strich(d, ellipse_pkt(x, y, 3.6), True), punkt(d, x, y, 1.1))
                                for x, y in [(7.5, 16.5), (16.5, 16.5), (12, 8.7)]],  # Scheitstapel von vorn
    "Stoff_Stein": lambda d, i: (strich(d, [(4, 18), (5.5, 10.5), (10, 6), (16, 5.5), (20, 10), (20.5, 17), (16, 20), (8, 20.5)], True),
                                 strich(d, [(10, 6), (12.5, 12), (20.1, 11)])),
    "Stoff_Lehm": lambda d, i: (strich(d, [(3, 13), (21, 13), (21, 19.5), (3, 19.5)], True), strich(d, [(12, 13), (12, 19.5)]),
                                strich(d, [(7.5, 6.5), (16.5, 6.5), (16.5, 13), (7.5, 13)], True)),
    "Stoff_Flagge": lambda d, i: (strich(d, [(6, 3), (6, 21)]), strich(d, [(6, 4), (19, 4), (15.5, 8.5), (19, 13), (6, 13)], True),
                                  strich(d, [(3.5, 21), (8.5, 21)])),
    "Wetter_Klar": lambda d, i: (strich(d, ellipse_pkt(12, 12, 4.5), True),
                                 [strich(d, [(12 + 7 * cos(radians(a)), 12 + 7 * sin(radians(a))), (12 + 9.5 * cos(radians(a)), 12 + 9.5 * sin(radians(a)))])
                                  for a in range(0, 360, 45)]),
    "Wetter_Wolken": lambda d, i: wolke(d, 1),
    "Wetter_Regen": lambda d, i: (wolke(d, -3.5), [strich(d, [(x, 17), (x - 1.5, 21)]) for x in (8.5, 12.5, 16.5)]),
    "Wetter_Nebel": lambda d, i: [strich(d, welle(y, x0, x1, 0.7, 8)) for y, x0, x1 in [(6, 4, 17), (10.5, 7, 20), (15, 4, 18), (19.5, 8, 20)]],
    "Wetter_Schnee": lambda d, i: (wolke(d, -3.5), [punkt(d, x, y, 1.25) for x, y in [(7.5, 17.8), (12, 17.8), (16.5, 17.8), (9.75, 21.2), (14.25, 21.2)]]),
    "Pfeil": lambda d, i: (strich(d, [(4, 12), (20, 12)]), strich(d, [(14, 6), (20, 12), (14, 18)])),
    "Haken": lambda d, i: strich(d, [(4.5, 12.5), (9.5, 17.5), (19.5, 6.5)]),
    "Schloss": lambda d, i: (strich(d, rrect(5, 11, 19, 21, 1.5), True),
                             strich(d, [(8, 11)] + ellipse_pkt(12, 7.5, 4, a0=180, a1=360) + [(16, 11)]),
                             punkt(d, 12, 15, 1.4), strich(d, [(12, 15), (12, 18)])),
    "Sanduhr": lambda d, i: (strich(d, [(5, 3), (19, 3)]), strich(d, [(5, 21), (19, 21)]),
                             strich(d, [(7, 3), (7, 6.5), (12, 12), (7, 17.5), (7, 21)]), strich(d, [(17, 3), (17, 6.5), (12, 12), (17, 17.5), (17, 21)]),
                             flaeche(d, [(9.5, 19.2), (14.5, 19.2), (12, 16.4)])),
    "Schliessen": lambda d, i: (strich(d, [(6, 6), (18, 18)]), strich(d, [(18, 6), (6, 18)])),
    "Pin": lambda d, i: (strich(d, [(8.5, 3), (15.5, 3)]), strich(d, [(10, 3), (10, 8.5), (6.5, 12.5), (17.5, 12.5), (14, 8.5), (14, 3)]),
                         strich(d, [(12, 12.5), (12, 21.5)])),
    # Lichtplatz der Schnellleiste (Interface Task 3, S7even 07.10.): Stiel schräg, Wickel, Flamme als Tropfen nach oben
    "Fackel": lambda d, i: (strich(d, [(8.5, 21.5), (12.5, 12.5)]), strich(d, [(10, 11.5), (15.5, 13.5)]),
                            strich(d, tropfen(13.5, 2, 7.5, 3.4), True)),
    # Platzhalter bis ein offizielles Steam-Symbol (Valve-Markenrichtlinien) eingesetzt wird: zwei Mitspieler, kein Logo
    "Steam": lambda d, i: (strich(d, ellipse_pkt(9.5, 8, 3), True), strich(d, bez((3.5, 20.5), (3.5, 13.5), (15.5, 13.5), (15.5, 20.5))),
                           strich(d, ellipse_pkt(16.5, 6.5, 2.5), True), strich(d, bez((17, 12), (19.5, 12.3), (21, 14.5), (21, 18)))),
    # Nacharbeit Inventar Fassung 2 (08.10.): Filter Werkzeuge (Beil) und Bauteile (Haus), Suche, Spielername, Halskette, Ring
    "Kat_Werkzeug": lambda d, i: (strich(d, [(6, 20), (15.5, 6.5)]),
                                  strich(d, [(12.5, 4.5), (18.5, 3.5), (20.5, 9.5), (17, 11), (14, 8.5)], True)),
    "Kat_Bauteile": lambda d, i: (strich(d, [(3.5, 11.5), (12, 4), (20.5, 11.5)]), strich(d, [(6, 9.5), (6, 20.5), (18, 20.5), (18, 9.5)]),
                                  strich(d, [(10, 20.5), (10, 14.5), (14, 14.5), (14, 20.5)])),
    "Suche": lambda d, i: (strich(d, ellipse_pkt(10, 10, 6), True), strich(d, [(14.5, 14.5), (20.5, 20.5)])),
    "Person": lambda d, i: (strich(d, ellipse_pkt(12, 7.5, 4), True), strich(d, bez((4, 21), (4, 14), (20, 14), (20, 21)))),
    "Halskette": lambda d, i: (strich(d, bez((4, 3), (4, 11), (8.5, 13), (12, 13.5)) + bez((12, 13.5), (15.5, 13), (20, 11), (20, 3))),
                               strich(d, ellipse_pkt(12, 17.5, 4), True), punkt(d, 12, 17.5, 1.4)),
    "Ring": lambda d, i: (strich(d, ellipse_pkt(12, 14.5, 6.5), True), strich(d, [(9, 6.5), (12, 3), (15, 6.5), (12, 8.5)], True)),
}


def symbol(name):
    img = Image.new("RGBA", (IK * S, IK * S), LEER)
    SYMBOL_ZEICHNER[name](ImageDraw.Draw(img), img)
    a = img.getchannel("A").resize((IK, IK), Image.LANCZOS)
    w = Image.new("L", a.size, 255)  # RGB überall weiß: kein dunkler Saum beim Filtern in Unreal
    return Image.merge("RGBA", (w, w, w, a))


# ---------- Kontaktbogen ----------
def schrift(ordner, gewicht, px):
    """Statische Schrift aus G:/AshLager/Fonts laden (Dateiliste aus Tools/fetch_ui_fonts.py)."""
    from PIL import ImageFont
    for o, datei, _, _, g, _ in ff.WUNSCH:
        if o == ordner and g == gewicht:
            return ImageFont.truetype(f"{ff.ZIEL}/{o}/{datei}", px)
    raise KeyError(f"{ordner} {gewicht}")


def toenen(img, farbe):
    r, g, b, a = img.split()
    rgb = ImageChops.multiply(Image.merge("RGB", (r, g, b)), Image.new("RGB", img.size, farbe[:3]))
    return Image.merge("RGBA", (*rgb.split(), a))


def welt(w, h):
    return verlauf(w, h, (104, 116, 126, 255), (52, 62, 46, 255))


def kontaktbogen(pinsel, symbole):
    B, RAND = 1800, 40
    bg = (11, 11, 13, 255)
    img = Image.new("RGB", (B, 6000), bg[:3])
    d = ImageDraw.Draw(img, "RGBA")  # halbtransparente Linien werden gemischt, nicht ersetzt
    titel, kopf = schrift("Oswald", 500, 30), schrift("Oswald", 500, 22)
    lab, lab_b = schrift("SourceSans3", 400, 15), schrift("SourceSans3", 600, 15)
    y = RAND

    def abschnitt(text):
        nonlocal y
        y += 18
        d.text((RAND, y), text.upper(), font=kopf, fill=GOLD)
        y += 34
        d.line([RAND, y, B - RAND, y], fill=(255, 255, 255, 36), width=1)
        y += 16

    def setze(bild, x, yy):
        img.paste(bild, (x, yy), bild)

    d.text((RAND, y), "Ash · Interface „Hexer-Grundriss“ · Stil-Grundlage", font=titel, fill=GOLD)
    y += 44
    d.text((RAND, y), "Kontaktbogen aus Tools/render_ui_brushes.py · Pinsel liegen in 2× (hier in 1× = Größe bei 1080p gezeigt, "
           "kleine Teile in 2×) · Symbole 96 px · alles eigene Zeichnung", font=lab, fill=TEXTDIM)
    y += 24

    abschnitt("Schriften")
    proben = [("Titel / Zahlen · Oswald 500 · 38 px", schrift("Oswald", 500, 38)),
              ("Fließtext · Source Sans 3 400 · 19 px", schrift("SourceSans3", 400, 19)),
              ("Fließtext fett · Source Sans 3 600 · 19 px", schrift("SourceSans3", 600, 19)),
              ("Erzähltext · Cormorant Garamond 400 · 24 px", schrift("CormorantGaramond", 400, 24))]
    hoehe = 30 + sum(f.size + 22 for _, f in proben)
    setze(kasten(B - 2 * RAND, hoehe, WINDOW, LINESOFT), RAND, y)
    yy = y + 18
    for text, f in proben:
        d.text((RAND + 20, yy + f.size // 2), text, font=lab, fill=TEXTDIM, anchor="lm")
        d.text((RAND + 380, yy + f.size // 2), "Hexer-Grundriss · ÄÖÜ äöü ß 0123456789", font=f, fill=TEXT, anchor="lm")
        yy += f.size + 22
    y += hoehe + 6

    abschnitt("Farben")
    farben = [("Text", TEXT), ("TextDim", TEXTDIM), ("Gold", GOLD), ("Health", HEALTH), ("Stamina", STAMINA), ("Hunger", HUNGER),
              ("Thirst", THIRST), ("Warmth", WARMTH), ("Cold", COLD), ("XP", XP), ("GoodQuality", GOOD), ("Red", RED),
              ("BuildWood 60 %", BUILD_WOOD), ("BuildStone 60 %", BUILD_STONE)]
    x = RAND
    for name, f in farben:
        d.rectangle([x, y, x + 104, y + 44], fill=f[:3] + (255,) if f[3] == 255 else None)
        if f[3] != 255:
            setze(ueber(welt(105, 45), Image.new("RGBA", (105, 45), f)), x, y)
        d.text((x, y + 50), name, font=lab_b, fill=TEXT)
        d.text((x, y + 68), "#%02X%02X%02X" % f[:3], font=lab, fill=TEXTDIM)
        x += 122
    y += 100

    abschnitt("Pinsel (auf Welt-Hintergrund, damit Transparenz sichtbar ist)")
    zeige = {"Box": (220, 90), "Window": (220, 90), "WindowOpaque": (220, 90), "Tooltip": (200, 110), "Btn": (160, 40),
             "BtnHover": (160, 40), "BtnPressed": (160, 40), "GoldFrame": (80, 80), "DashedGold": (80, 80), "Key": (30, 30),
             "BarBack": (192, 13), "BarFill": (192, 13), "Band": (420, 64)}
    kacheln = []
    for name, p in pinsel.items():
        if name in RAENDER:
            w, h = zeige[name]
            bild = klein(neun(p, RAENDER[name], 2 * w, 2 * h, kacheln=name == "DashedGold"), 2)
            if name == "BarFill":
                bild = toenen(bild, STAMINA)
            info = f"9-Slice {RAENDER[name]} px" + (" · Border" if name == "DashedGold" else "") + (" · getönt Stamina" if name == "BarFill" else "")
        elif name == "Parchment":
            doppelt = Image.new("RGBA", (2048, 2048))
            for k in range(4):
                doppelt.paste(p, ((k % 2) * 1024, (k // 2) * 1024))
            bild, info = doppelt.crop((1024 - 140, 1024 - 90, 1024 + 140, 1024 + 90)), "1:1 an der Kachelnaht"
        elif max(p.size) <= 128:
            bild, info = p, f"{p.width}×{p.height} (2×)"
        else:
            bild, info = klein(p, 2), f"{p.width}×{p.height}, hier 1×"
        kacheln.append((name, bild, info))
    x, zeile_h = RAND, 0
    for name, bild, info in kacheln:
        w, h = max(bild.width + 24, 180), bild.height + 24
        if x + w > B - RAND:
            x, y = RAND, y + zeile_h + 52
            zeile_h = 0
        setze(welt(w, h), x, y)
        setze(bild, x + (w - bild.width) // 2, y + 12)
        if name == "Key":
            d.text((x + w // 2, y + 12 + bild.height // 2), "E", font=schrift("Oswald", 500, 17), fill=TEXT, anchor="mm")
        d.text((x, y + h + 6), "T_AshUI_" + name, font=lab_b, fill=TEXT)
        d.text((x, y + h + 24), info, font=lab, fill=TEXTDIM)
        x += w + 20
        zeile_h = max(zeile_h, h)
    y += zeile_h + 60

    abschnitt("Vorschau: so setzen sich die Teile zusammen (nur Bogen, keine Datei)")
    vx, vy = RAND, y
    setze(welt(1720, 260), vx, vy)
    med = klein(pinsel["Medallion"], 2)
    setze(med, vx + 30, vy + 24)
    hb = klein(pinsel["HealthBar"], 2)
    fuell = Image.new("RGBA", hb.size, (0, 0, 0, 0))
    fuell.paste(HEALTH, (2, 2, round(hb.width * 0.72), hb.height - 2))
    grund = Image.new("RGBA", hb.size, (0, 0, 0, 0))
    grund.paste(WINDOW_OPAQUE, (2, 2, hb.width - 14, hb.height - 2))
    setze(ueber(grund, fuell, hb), vx + 150, vy + 40)
    d.text((vx + 150 + hb.width + 12, vy + 40 + hb.height // 2), "72 / 100", font=schrift("Oswald", 500, 19), fill=TEXT, anchor="lm")
    bb = klein(neun(pinsel["BarBack"], 6, 384, 26), 2)
    bf = toenen(klein(neun(pinsel["BarFill"], 4, 2 * 140, 26), 2), STAMINA)
    setze(bb, vx + 185, vy + 78)
    setze(bf, vx + 185, vy + 78)
    rg, rm = klein(pinsel["Ring"], 2), klein(pinsel["RingMask"], 2)
    for k, (nm, f, wert) in enumerate([("Hunger", HUNGER, .7), ("Durst", THIRST, .45), ("Temperatur", WARMTH, .8),
                                       ("Naesse", COLD, .3), ("Muedigkeit", hexf("#9C93B0"), .2)]):
        fl = Image.new("RGBA", rm.size, (0, 0, 0, 0))
        fl.paste(f[:3] + (200,), (0, round(rm.height * (1 - wert)), rm.width, rm.height))
        fl.putalpha(ImageChops.multiply(fl.getchannel("A"), rm.getchannel("A")))
        ic = symbole[nm].resize((24, 24), Image.LANCZOS)
        teil = ueber(rg.copy(), fl)
        teil.alpha_composite(ic, ((rg.width - 24) // 2, (rg.height - 24) // 2))
        setze(teil, vx + 160 + k * 56, vy + 104)
    ks = klein(pinsel["CompassStrip"], 2)
    breite = 538
    doppelt = Image.new("RGBA", (ks.width * 2, ks.height))
    doppelt.paste(ks, (0, 0))
    doppelt.paste(ks, (ks.width, 0))
    fenster = doppelt.crop((ks.width - breite // 2, 0, ks.width + breite // 2, ks.height))
    for nm, f, grad in [("Mark_Quest", GOLD, 25), ("Mark_Player", XP, -40), ("Mark_Flag", TEXT, 70)]:
        m = toenen(klein(pinsel[nm], 2), f)
        fenster.alpha_composite(m, (breite // 2 + round(grad / 360 * ks.width) - 16, 9))
    setze(fenster, vx + 600, vy + 24)
    setze(klein(pinsel["Reticle"], 2), vx + 860, vy + 150)
    wx, wy, ww, wh = vx + 1180, vy + 20, 500, 220
    setze(klein(neun(pinsel["Window"], 8, 2 * ww, 2 * wh), 2), wx, wy)
    ec = klein(pinsel["Corner"], 2)
    for fx, fy in [(0, 0), (1, 0), (0, 1), (1, 1)]:
        e = ec.transpose(Image.FLIP_LEFT_RIGHT) if fx else ec
        e = e.transpose(Image.FLIP_TOP_BOTTOM) if fy else e
        setze(e, wx + fx * (ww - ec.width), wy + fy * (wh - ec.height))
    d.text((wx + ww // 2, wy + 26), "INVENTAR", font=schrift("Oswald", 500, 30), fill=TEXT, anchor="mm")
    d.line([wx + 20, wy + 48, wx + ww - 20, wy + 48], fill=(255, 255, 255, 36))
    for k, (nm, sym) in enumerate([("GoldFrame", "Kat_Waffen"), ("DashedGold", "Kat_Quest"), (None, "Stoff_Holz"), (None, "Muenze")]):
        cx = wx + 24 + k * 64
        zelle = klein(neun(pinsel["Box"], 8, 112, 112), 2)
        if sym == "Stoff_Holz":
            zelle = ueber(zelle, klein(Image.new("RGBA", (112, 112), BUILD_WOOD), 2))
        setze(zelle, cx, wy + 64)
        setze(symbole[sym].resize((36, 36), Image.LANCZOS), cx + 10, wy + 74)
        if nm:  # 112 = 2 × 16 Rand + 80 (gestrichelte Kante kachelt sauber in 16er-Schritten)
            setze(klein(neun(pinsel[nm], RAENDER[nm], 112, 112, kacheln=nm == "DashedGold"), 2), cx, wy + 64)
    tt = klein(neun(pinsel["Tooltip"], 8, 2 * 200, 2 * 92), 2)
    setze(tt, wx + 280, wy + 64)
    d.text((wx + 296, wy + 74), "Steinaxt", font=schrift("Oswald", 500, 24), fill=TEXT)
    d.text((wx + 296, wy + 104), "Werkzeug · gut", font=lab, fill=GOOD)
    d.text((wx + 296, wy + 126), "Schaden", font=schrift("SourceSans3", 400, 17), fill=TEXTDIM)
    d.text((wx + 464, wy + 126), "12", font=schrift("Oswald", 500, 17), fill=TEXT, anchor="ra")
    kb = klein(neun(pinsel["Key"], 14, 60, 60), 2)
    setze(kb, wx + 330, wy + 176)
    d.text((wx + 330 + 15, wy + 191), "E", font=schrift("Oswald", 500, 17), fill=TEXT, anchor="mm")
    d.text((wx + 370, wy + 191), "Benutzen", font=schrift("SourceSans3", 400, 17), fill=TEXT, anchor="lm")
    y += 290

    abschnitt("Symbole (96 px, hier 48 px)")
    x = RAND
    for name in SYMBOLE:
        if x + 120 > B - RAND:
            x, y = RAND, y + 100
        setze(kasten(120, 64, WINDOW, LINESOFT), x, y)
        setze(symbole[name].resize((48, 48), Image.LANCZOS), x + 36, y + 8)
        d.text((x, y + 70), name, font=lab, fill=TEXTDIM)
        x += 128
    y += 110

    abschnitt("Lesbarkeitsprobe: alle Symbole bei 24 px (1:1), darunter in Gold")
    for zeile, farbe in enumerate((None, GOLD)):
        setze(kasten(B - 2 * RAND, 44, WINDOW, LINESOFT), RAND, y)
        for k, name in enumerate(SYMBOLE):
            ic = symbole[name].resize((24, 24), Image.LANCZOS)
            setze(toenen(ic, farbe) if farbe else ic, RAND + 16 + k * 50, y + 10)
        y += 52
    y += RAND
    img = img.crop((0, 0, B, y))
    os.makedirs(os.path.dirname(BOGEN), exist_ok=True)
    img.save(BOGEN, optimize=True)
    print(f"  Kontaktbogen: {BOGEN} ({img.width}×{img.height}, {os.path.getsize(BOGEN) // 1024} KB)")


# ---------- Ablauf ----------
def rendern():
    os.makedirs(PINSEL_DIR, exist_ok=True)
    os.makedirs(SYMBOL_DIR, exist_ok=True)
    pinsel, symbole = {}, {}
    for name, f in PINSEL.items():
        pinsel[name] = f()
        pinsel[name].save(f"{PINSEL_DIR}/T_AshUI_{name}.png", optimize=True)
    for name in SYMBOLE:
        symbole[name] = symbol(name)
        symbole[name].save(f"{SYMBOL_DIR}/T_AshIcon_UI_{name}.png", optimize=True)
    with open(f"{PINSEL_DIR}/margins.json", "w", encoding="utf-8") as f:
        json.dump(RAENDER, f, indent=1)
    print(f"  {len(pinsel)} Pinsel nach {PINSEL_DIR}, {len(symbole)} Symbole nach {SYMBOL_DIR}, margins.json")
    kontaktbogen(pinsel, symbole)


# Maße, die Vorgabe oder Brief nennen (2×-Pixel); Symbole immer 96 × 96
MASSE = {"HealthBar": (692, 54), "CompassStrip": (2048, 100), "Medallion": (216, 216), "Parchment": (1024, 1024),
         "Vignette": (1024, 576), "Corner": (46, 46), "Ring": (92, 92), "RingMask": (92, 92), "Reticle": (32, 32),
         "TintWood": (64, 64), "TintStone": (64, 64), "Silhouette": (480, 1200)}


def pruefen():
    """Jede Datei da, PNG RGBA, genannte Maße stimmen, sichtbare Pixel vorhanden, Symbole rein weiß. Die 2-KB-Regel des
    Briefs taugt nicht als Prüfung: flache Formen (z. B. TintWood, eine Farbfläche 64 × 64) komprimieren auf wenige
    hundert Bytes; die Zahl solcher Dateien wird nur angezeigt."""
    fehler, unter2k = [], 0
    dateien = ([(f"{PINSEL_DIR}/T_AshUI_{n}.png", MASSE.get(n), False) for n in PINSEL]
               + [(f"{SYMBOL_DIR}/T_AshIcon_UI_{n}.png", (IK, IK), True) for n in SYMBOLE])
    for p, mass, ist_symbol in dateien:
        if not os.path.isfile(p):
            fehler.append(f"{p}: fehlt")
            continue
        im = Image.open(p)
        if im.format != "PNG" or im.mode != "RGBA":
            fehler.append(f"{p}: {im.format} {im.mode} statt PNG RGBA")
        elif mass and im.size != mass:
            fehler.append(f"{p}: {im.size} statt {mass}")
        elif im.getchannel("A").getextrema()[1] == 0:
            fehler.append(f"{p}: leer (kein sichtbares Pixel)")
        elif ist_symbol and im.convert("RGB").getextrema() != ((255, 255),) * 3:
            fehler.append(f"{p}: nicht rein weiß")
        unter2k += os.path.getsize(p) < 2048
    m = f"{PINSEL_DIR}/margins.json"
    if not os.path.isfile(m) or json.load(open(m, encoding="utf-8")) != RAENDER:
        fehler.append(f"{m}: fehlt oder weicht ab")
    if not os.path.isfile(BOGEN):
        fehler.append(f"{BOGEN}: fehlt")
    for f in fehler:
        print("FEHLER", f)
    print(f"{'PASSED' if not fehler else 'FAILED'}: {len(PINSEL)} Pinsel, {len(SYMBOLE)} Symbole, margins.json "
          f"({len(RAENDER)} 9-Slice-Pinsel), Kontaktbogen; {len(fehler)} Fehler; {unter2k} Dateien unter 2 KB (flache Formen)")
    return len(fehler)


if __name__ == "__main__":
    if "--siegel" in sys.argv:  # nur das Siegel-Medaillon neu schreiben (Paket 13, HUD-Siegel)
        os.makedirs(PINSEL_DIR, exist_ok=True)
        medaillon().save(f"{PINSEL_DIR}/T_AshUI_Medallion.png", optimize=True)
        print(f"Siegel-Medaillon geschrieben: {PINSEL_DIR}/T_AshUI_Medallion.png")
        sys.exit(0)
    if "--nacharbeit" in sys.argv:  # nur Silhouette + neue Symbole (Nacharbeit Inventar Fassung 2, 08.10.)
        os.makedirs(PINSEL_DIR, exist_ok=True)
        os.makedirs(SYMBOL_DIR, exist_ok=True)
        silhouette().save(f"{PINSEL_DIR}/T_AshUI_Silhouette.png", optimize=True)
        for name in NACHARBEIT:
            symbol(name).save(f"{SYMBOL_DIR}/T_AshIcon_UI_{name}.png", optimize=True)
        print(f"Silhouette + {len(NACHARBEIT)} Symbole geschrieben ({', '.join(NACHARBEIT)})")
        sys.exit(0)
    if "--check" not in sys.argv:
        rendern()
    sys.exit(1 if pruefen() else 0)
