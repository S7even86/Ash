# Kapitel 16 (28.10.): Auswahlseite der Stations-Sichtungskarte L_Sichtung_16_Stationen, je Reihe ein Abschnitt, je Modell Bild + Urteil
# (Speicher: Sammlung "wahl", Schlüssel m_<nr>). Bilder st_<nr>.png aus Tools/sichtung_stationen_bilder.py, als JPEG eingebettet.
# Vorlage und Knopf-Logik aus Tools/testkarte_v2/modelle_vorlage.html.
# Aufruf: python Tools/stationen_seite.py   -> docs/tests/seiten/stationen-sichtung.html
import json, base64, io, html, pathlib, re
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
INDEX = json.loads(pathlib.Path("G:/AshLager/AshLager/Saved/ressourcen_stationen.json").read_text(encoding="utf-8"))
BILDER = pathlib.Path("G:/AshLager/AshLager/Saved/Screenshots/WindowsEditor")
# S7even 29.10.: „Was nein ist, aus der Liste raus“ – Stand der Urteile (Sammlung "wahl", per ArtifactData ausgelesen) {nr: {wert, notiz}}
URTEILE = pathlib.Path("G:/AshLager/AshLager/Saved/stationen_urteile.json")
NEIN = {int(n) for n, u in json.loads(URTEILE.read_text(encoding="utf-8")).items() if u["wert"] == "nein"} if URTEILE.exists() else set()
INDEX = [x for x in INDEX if x["nr"] not in NEIN]
e = html.escape
# Materialprüfung 29.10. (Lager): Bitpart Medieval liefert nur graue Platzhalter ohne Materialien (Paket für NPC-Verhalten)
PLATZHALTER = {18, 19, 33, 56, 65, 74, 82, 122}
HINWEIS = {51: "eine Textur (Rauheit/Metall) ist beschädigt, auch das Original auf F: lässt sich nicht lesen; Farbe stimmt"}
INDEX = [x for x in INDEX if x["nr"] not in PLATZHALTER]   # S7even 29.10.: graue, die sich nicht reparieren lassen, raus


def bild(nr):
    p = BILDER / f"st_{nr:03d}.png"
    if not p.exists():
        return None
    im = Image.open(p).convert("RGB").resize((480, 270))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=70)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def hinweis(x):
    nr = x["nr"]
    t = HINWEIS.get(nr)
    return f'<p class="hinweis">{e(t)}</p>' if t else ""


teile, reihen, fehlt =[], list(dict.fromkeys(x["pack"] for x in INDEX)), 0
for r in reihen:
    karten = []
    for x in [x for x in INDEX if x["pack"] == r]:
        src = bild(x["nr"])
        fehlt += not src
        img = (f'<img src="{src}" alt="Nr. {x["nr"]} {e(x["name"])}" loading="lazy" width="480" height="270">' if src
               else '<p class="hinweis" style="padding:8px 10px 0">Bild fehlt</p>')
        karten.append(f'''<figure class="karte">{img}
<figcaption><b>{x["nr"]} {e(x["name"])}</b><span class="mute">{e(x["paket"] or "")} · {x["hoehe_cm"]} cm hoch</span>{hinweis(x)}</figcaption>
<div class="urteil" data-key="m_{x["nr"]}" role="group" aria-label="Urteil Nr. {x["nr"]}"><button type="button" data-wert="passt">passt</button><button type="button" data-wert="vielleicht">vielleicht</button><button type="button" data-wert="nein">nein</button>
<input type="text" placeholder="Notiz" aria-label="Notiz Nr. {x["nr"]}"><span class="stand" aria-live="polite"></span></div></figure>''')
    teile.append(f'<section><h2>{e(r)}</h2><div class="raster">{"".join(karten)}</div></section>')
v = (ROOT / "Tools/testkarte_v2/modelle_vorlage.html").read_text(encoding="utf-8")
v = v.replace("Testkarte V2 Modelle", "Stationen Sichtung").replace("aspect-ratio: 3 / 2", "aspect-ratio: 16 / 9")
v = re.sub(r'<p class="vorwort">.*?</p>', '<p class="vorwort">{{ZAHL}} Modelle aus dem Lager für die Crafting-Stationen (Kapitel 16), je Station eine Reihe wie auf der Karte '
           'L_Sichtung_16_Stationen. Wo es kein fertiges Modell gibt, stehen Grundlagen zum Zusammenbauen. Bitte je Modell „passt“, „vielleicht“ oder „nein“, gern mit Notiz.</p>', v, flags=re.S)
ziel = ROOT / "docs/tests/seiten/stationen-sichtung.html"
ziel.write_text(v.replace("{{GRUPPEN}}", "".join(teile)).replace("{{ZAHL}}", str(len(INDEX))), encoding="utf-8")
print(ziel, ziel.stat().st_size, "ohne Bild:", fehlt)
