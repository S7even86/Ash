# Testkarte V2: Bilderseite der Modell-Kandidaten (Häuser, Zäune, Brunnen, Licht, Wegweiser, Pflaster, Extras)
# mit Urteils-Knöpfen je Modell (Speicher: Sammlung "wahl"). Bilder aus dem Editor (HighResShot Kand_NN.png,
# Aufnahme 28.10. auf einer Wiesen-Platte abseits der Karte), als JPEG eingebettet.
# Aufruf: python Tools/testkarte_v2/modelle_seite.py (Liste: modelle_liste.json)   → docs/tests/seiten/testkarte-v2-modelle.html
import json, base64, io, html, pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[2]
liste = json.loads((pathlib.Path(__file__).parent / "modelle_liste.json").read_text(encoding="utf-8"))
BILDER = ROOT / "Ash/Saved/Screenshots/WindowsEditor"
GRUPPEN = {
    "haus": ("Häuser", "Für Waffenkammer, Werkstatt, Schneiderhaus, Bauernhaus und Hütte an der Rückseite der Höfe."),
    "zaun": ("Zäune und Mauern", "Um die Höfe, mit Tor zur Straße. Die Arena bekommt eine dichtere oder höhere Fassung."),
    "brunnen": ("Brunnen", "Mitten auf dem Marktplatz."),
    "licht": ("Laternen und Fackeln", "An den Straßenecken und Toren."),
    "schild": ("Wegweiser", "Am Marktplatz und an jedem Tor, statt der blauen Schwebe-Schilder."),
    "pflaster": ("Pflaster", "Für die Hauptstraßen und den Marktplatz. Die Gassen bleiben Erde aus der Landschaft."),
    "extra": ("Extras", "Vorschläge: Marktstand am Platz, Holzsteg am Teich, Wachturm am Nordtor."),
}
HINWEIS = {  # was auf dem Bild schon auffällt (Kontrolle 28.10.)
    "SM_MH_02_House_01": "grau, Textur fehlt im Bild",
    "SM_MH_02_House_04b": "nur Dachgerüst, Baustelle",
    "SM_WoodFence02": "im Bild kaum zu sehen (sehr dünn)",
    "SM_FenceWall02": "Material fehlt (Schachbrett)",
    "SM_FenceWall05": "im Bild nicht zu sehen",
    "SM_Townsign": "liegt flach, müsste aufgestellt werden",
}
e = html.escape
def bild(i):
    im = Image.open(BILDER / f"Kand_{i:02d}.png").convert("RGB").resize((600, 400))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=72)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
teile = []
for g, (titel, text) in GRUPPEN.items():
    karten = []
    for i, (gr, pfad, paket) in enumerate(liste):
        if gr != g: continue
        name = pfad.split("/")[-1]
        h = f'<p class="hinweis">{e(HINWEIS[name])}</p>' if name in HINWEIS else ""
        karten.append(f'''<figure class="karte"><img src="{bild(i)}" alt="{e(name)} aus {e(paket)}" loading="lazy" width="600" height="400">
<figcaption><b>{e(name)}</b><span class="mute">{e(paket)}</span>{h}</figcaption>
<div class="urteil" data-key="m_{e(name)}" role="group" aria-label="Urteil {e(name)}"><button type="button" data-wert="passt">passt</button><button type="button" data-wert="vielleicht">vielleicht</button><button type="button" data-wert="nein">nein</button>
<input type="text" placeholder="Notiz, z. B. wofür" aria-label="Notiz {e(name)}"><span class="stand" aria-live="polite"></span></div></figure>''')
    teile.append(f'<section><h2>{e(titel)}</h2><p class="mute">{e(text)}</p><div class="raster">{"".join(karten)}</div></section>')
vorlage = (pathlib.Path(__file__).parent / "modelle_vorlage.html").read_text(encoding="utf-8")
ziel = ROOT / "docs/tests/seiten/testkarte-v2-modelle.html"
VORWORT = (f"{len(liste)} Kandidaten für das neue Dorf, alle schon im Projekt. Aufgenommen am 28.10. im Editor auf einer Wiese, ohne Nachbearbeitung. "
           "Bitte je Modell „passt“, „vielleicht“ oder „nein“, gern mit Notiz, wofür es sein soll. Gebaut wird erst mit deinen Urteilen.")
ziel.write_text(vorlage.replace("{{GRUPPEN}}", "".join(teile)).replace("{{TITEL}}", "Testkarte V2 Modelle").replace("{{VORWORT}}", html.escape(VORWORT)), encoding="utf-8")
print(ziel, ziel.stat().st_size)
