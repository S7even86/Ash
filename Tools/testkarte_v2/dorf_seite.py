# Testkarte V2: Handy-Seite aller Modelle der Lager-Sichtungskarte L_Sichtung_17_Dorf, je Paket ein aufklappbarer Abschnitt,
# je Modell Bild, Nummer, Name, Größe und Urteil (passt / vielleicht / nein, Speicher „wahl“, Schlüssel d_<nr>).
# Quelle: J:/Lager/AshLager_Environment/Saved/ressourcen_dorf.json (Tools/lager_ressourcen_karte.py dorf) und die Bilder dorf_<nr>.png
# (Tools/archiv-altes-ash/sichtung_dorf_bilder.py). Vorlage: modelle_vorlage.html.
# Aufruf: python Tools/testkarte_v2/dorf_seite.py   → docs/tests/seiten/testkarte-v2-dorf-modelle.html
import json, base64, io, html, pathlib, collections
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[2]
LISTE = json.loads(pathlib.Path("J:/Lager/AshLager_Environment/Saved/ressourcen_dorf.json").read_text(encoding="utf-8"))
BILDER = pathlib.Path("J:/Lager/AshLager_Environment/Saved/Screenshots/WindowsEditor")
e = html.escape
def bild(nr):
    f = BILDER / f"dorf_{nr:03d}.png"
    if not f.exists(): return None
    im = Image.open(f).convert("RGB").resize((400, 225))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=62)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
gruppen = collections.OrderedDict()
for m in LISTE: gruppen.setdefault(m["pack"], []).append(m)
teile, ohne = [], 0
for pack, modelle in gruppen.items():
    karten = []
    for m in modelle:
        src = bild(m["nr"]); ohne += src is None
        b = f'<img src="{src}" alt="Nr. {m["nr"]} {e(m["name"])}" loading="lazy" width="400" height="225">' if src else '<p class="hinweis">kein Bild</p>'
        groesse = f'{m.get("breite_cm", 0) / 100:.1f} m breit, {m.get("hoehe_cm", 0) / 100:.1f} m hoch' + (" · Blueprint" if m.get("blueprint") else "")
        karten.append(f'''<figure class="karte">{b}
<figcaption><b>{m["nr"]} · {e(m["name"])}</b><span class="mute">{e(groesse)}</span></figcaption>
<div class="urteil" data-key="d_{m["nr"]:03d}" role="group" aria-label="Urteil Nummer {m["nr"]}"><button type="button" data-wert="passt">passt</button><button type="button" data-wert="vielleicht">vielleicht</button><button type="button" data-wert="nein">nein</button>
<input type="text" placeholder="Notiz, z. B. wofür" aria-label="Notiz Nummer {m["nr"]}"><span class="stand" aria-live="polite"></span></div></figure>''')
    teile.append(f'<details><summary>{e(pack)} <span class="mute">· {len(modelle)} Modelle</span></summary><div class="raster">{"".join(karten)}</div></details>')
VORWORT = (f"Alle {len(LISTE)} Modelle der Lager-Karte L_Sichtung_17_Dorf, je Paket aufklappbar. Die Nummer ist dieselbe wie auf der Karte. "
           "Bitte je Modell „passt“, „vielleicht“ oder „nein“, gern mit Notiz, wofür (Haus, Zaun, Tor, Arena, Marktplatz …). "
           "Pakete, die noch nicht in Ash liegen, ziehen bei Wahl ganz um. Einige Bilder zeigen nur einen Schatten oder die ganze Karte (sehr kleine oder "
           "unsichtbare Teile), Medieval-Game-Environment-Modelle können grau sein, bis das Lager neu gestartet ist.")
vorlage = (pathlib.Path(__file__).parent / "modelle_vorlage.html").read_text(encoding="utf-8")
ziel = ROOT / "docs/tests/seiten/testkarte-v2-dorf-modelle.html"
ziel.write_text(vorlage.replace("{{GRUPPEN}}", "".join(teile)).replace("{{TITEL}}", "Dorf Modelle").replace("{{VORWORT}}", e(VORWORT)), encoding="utf-8")
print(ziel, ziel.stat().st_size, "ohne Bild:", ohne)
