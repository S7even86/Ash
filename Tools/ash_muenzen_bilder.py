"""Zeichnet die Ash-Münzen (Gold, Silber, Kupfer, je 64 px) und das Fach-Symbol Münzstapel (256 px).
Aufruf: python Tools/ash_muenzen_bilder.py <ordner>   Ergebnis: T_AshMuenze_Gold/Silber/Kupfer.png, T_AshIcon_UI_Muenzen.png"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter

FARBEN = {  # hell, mitte, dunkel, Glanz
    "Gold": ((255, 231, 150), (226, 181, 74), (120, 82, 18), (255, 250, 220)),
    "Silber": ((246, 248, 250), (184, 191, 199), (88, 95, 104), (255, 255, 255)),
    "Kupfer": ((236, 160, 116), (178, 104, 62), (92, 46, 22), (255, 214, 186)),
}


def mische(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def verlauf(gr, hell, dunkel, winkel=-45):
    """Linearer Verlauf von oben links (hell) nach unten rechts (dunkel)."""
    im = Image.new("RGB", (gr, gr))
    px = im.load()
    c, s = math.cos(math.radians(winkel)), math.sin(math.radians(winkel))
    for y in range(gr):
        for x in range(gr):
            t = ((x - gr / 2) * c - (y - gr / 2) * s) / gr + 0.5
            px[x, y] = mische(hell, dunkel, min(1, max(0, 1 - t)))
    return im


def muenze(name, gr=64, ss=4):
    hell, mitte, dunkel, glanz = FARBEN[name]
    G = gr * ss
    bild = Image.new("RGBA", (G, G), (0, 0, 0, 0))
    m = int(G * 0.04)
    rund = Image.new("L", (G, G), 0)
    ImageDraw.Draw(rund).ellipse((m, m, G - m, G - m), fill=255)
    bild.paste(verlauf(G, hell, dunkel), (0, 0), rund)                  # Rand: heller Verlauf
    r2 = int(G * 0.13)
    innen = Image.new("L", (G, G), 0)
    ImageDraw.Draw(innen).ellipse((r2, r2, G - r2, G - r2), fill=255)
    bild.paste(verlauf(G, dunkel, hell), (0, 0), innen)                 # Mulde: umgekehrt, wirkt vertieft
    r3 = int(G * 0.16)
    feld = Image.new("L", (G, G), 0)
    ImageDraw.Draw(feld).ellipse((r3, r3, G - r3, G - r3), fill=255)
    bild.paste(verlauf(G, mische(hell, mitte, .35), mische(mitte, dunkel, .45)), (0, 0), feld)
    # Prägung: Raute mit Kreuz (Siegel-Zeichen), hell versetzt = erhaben
    d = ImageDraw.Draw(bild)
    cx = cy = G / 2
    a = G * 0.2
    raute = [(cx, cy - a), (cx + a * 0.62, cy), (cx, cy + a), (cx - a * 0.62, cy)]
    w = max(1, int(G * 0.045))
    for dx, farbe in ((w * 0.6, dunkel + (255,)), (0, glanz + (235,))):
        pts = [(x + dx, y + dx) for x, y in raute]
        d.line(pts + [pts[0]], fill=farbe, width=w, joint="curve")
        d.line([(cx + dx, cy - a * 0.55 + dx), (cx + dx, cy + a * 0.55 + dx)], fill=farbe, width=w)
    # Glanz oben links
    gl = Image.new("L", (G, G), 0)
    ImageDraw.Draw(gl).ellipse((G * 0.2, G * 0.12, G * 0.55, G * 0.34), fill=150 if name != "Kupfer" else 95)
    gl = gl.filter(ImageFilter.GaussianBlur(G * 0.05))
    gl = Image.composite(gl, Image.new("L", (G, G), 0), rund)
    bild = Image.composite(Image.new("RGBA", (G, G), glanz + (255,)), bild, gl)
    # dunkle Außenkante
    ImageDraw.Draw(bild).ellipse((m, m, G - m, G - m), outline=dunkel + (255,), width=max(1, int(G * 0.025)))
    return bild.resize((gr, gr), Image.LANCZOS)


def stapel(gr=256, ss=2):
    """Zwei Stapel (Kupfer, Silber) und eine Goldmünze davor, leichte Draufsicht."""
    G = gr * ss
    bild = Image.new("RGBA", (G, G), (0, 0, 0, 0))
    d = ImageDraw.Draw(bild)
    def scheibe(x, y, rw, name, dick):
        hell, mitte, dunkel, glanz = FARBEN[name]
        rh = rw * 0.42
        d.rectangle((x - rw, y, x + rw, y + dick), fill=mische(mitte, dunkel, .55))
        d.ellipse((x - rw, y + dick - rh, x + rw, y + dick + rh), fill=mische(mitte, dunkel, .55))
        for i in range(0, int(2 * rw), max(2, int(rw / 6))):   # Riffelung am Rand
            d.line((x - rw + i, y + 2, x - rw + i, y + dick + rh * 0.8 * math.sin(math.acos(min(1, abs(i - rw) / rw)))), fill=mische(mitte, dunkel, .75), width=2)
        d.ellipse((x - rw, y - rh, x + rw, y + rh), fill=mitte, outline=dunkel, width=3)
        d.ellipse((x - rw * 0.78, y - rh * 0.78, x + rw * 0.78, y + rh * 0.78), outline=mische(mitte, dunkel, .4), width=3)
        d.ellipse((x - rw * 0.55, y - rh * 0.6, x - rw * 0.05, y - rh * 0.1), fill=mische(mitte, glanz, .55))
    rw, dick, step = G * 0.2, G * 0.035, G * 0.05
    for i in range(7):
        scheibe(G * 0.3, G * 0.66 - i * step, rw, "Kupfer", dick)
    for i in range(5):
        scheibe(G * 0.7, G * 0.66 - i * step, rw, "Silber", dick)
    m = muenze("Gold", int(G * 0.38), 2)
    bild.alpha_composite(m, (int(G * 0.31), int(G * 0.56)))
    schatten = Image.new("RGBA", (G, G), (0, 0, 0, 0))
    ImageDraw.Draw(schatten).ellipse((G * 0.1, G * 0.82, G * 0.95, G * 0.97), fill=(0, 0, 0, 110))
    schatten = schatten.filter(ImageFilter.GaussianBlur(G * 0.025))
    schatten.alpha_composite(bild)
    return schatten.resize((gr, gr), Image.LANCZOS)


if __name__ == "__main__":
    ziel = sys.argv[1]
    os.makedirs(ziel, exist_ok=True)
    for n in FARBEN:
        muenze(n).save(os.path.join(ziel, f"T_AshMuenze_{n}.png"))
    stapel().save(os.path.join(ziel, "T_AshIcon_UI_Muenzen.png"))
    # Vorschau auf dunklem Grund
    v = Image.new("RGBA", (520, 300), (22, 20, 17, 255))
    for i, n in enumerate(FARBEN):
        v.alpha_composite(muenze(n), (20 + i * 80, 20))
        v.alpha_composite(muenze(n).resize((20, 20), Image.LANCZOS), (20 + i * 30, 110))
    v.alpha_composite(stapel(), (260, 20))
    v.save(os.path.join(ziel, "vorschau.png"))
    print("ok", ziel)
