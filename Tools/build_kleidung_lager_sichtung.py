# Kleidung 27.10.: Prüfseite „Kleidung Lager-Sichtung“ zur neuen Karte /Game/Sichtung/L_Sichtung_12_Kleidung – alle Kleidungs- und
# Rüstungsteile aus dem Lager (Fab, Platte), sortiert nach Paket, Stück und Material, dazu Vorschlags-Kombinationen.
# Quellen: J:/Lager/AshLager_Environment/Saved/kleidung_karte.json (lager_kleidung_karte.py), Fotos Saved/Screenshots/WindowsEditor/kl_<nr>.png und
# kombi_<n>.png (sichtung_kleidung_bilder.py). Urteile je Teil in der Sammlung `urteil_teile` (Schlüssel = Modellname), je Kombination in
# `urteil_kombi`. Ausgabe: docs/tests/seiten/kleidung-lager-sichtung.html. Aufruf: python Tools/build_kleidung_lager_sichtung.py
import base64
import html
import io
import json
import os
import re

from PIL import Image

INDEX = "J:/Lager/AshLager_Environment/Saved/kleidung_karte.json"
FOTOS = "J:/Lager/AshLager_Environment/Saved/Screenshots/WindowsEditor"
ZIEL = "G:/Game/docs/tests/seiten/kleidung-lager-sichtung.html"
STUECKE = ["Kopf", "Umhang", "Schultern", "Brust", "Robe", "Arme", "Hände", "Gürtel & Zubehör", "Hose", "Beinschutz", "Füße", "Komplett", "Sonstiges"]
MATS = ["Stoff", "Wolle", "Leder", "Fell", "Knochen", "Kette", "Platte", "Gemischt"]
d = json.load(open(INDEX, encoding="utf-8"))
teile, kombis = d["teile"], d["kombis"]
nach_nr = {t["nr"]: t for t in teile}
fehlend = []


def uri(p, breite, ausschnitt=0.62, q=70):
    if not os.path.exists(p):
        fehlend.append(p)
        return ""
    im = Image.open(p).convert("RGB")
    w, h = im.size
    b = int(w * ausschnitt)
    im = im.crop(((w - b) // 2, 0, (w + b) // 2, h))
    im = im.resize((breite, int(im.height * breite / im.width)))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def schluessel(name):
    return re.sub(r"[^A-Za-z0-9_-]", "_", name)[:120]


def kurz(name):
    return name.replace("SKM_", "").replace("SK_", "")


def knoepfe(key, sammlung, etiketten=("Gefällt", "Geht so", "Nein")):
    return f'''<div class="urteil" data-key="{key}" data-sammlung="{sammlung}" role="group" aria-label="Urteil">
      <button type="button" data-wert="gut">{etiketten[0]}</button><button type="button" data-wert="geht">{etiketten[1]}</button><button type="button" data-wert="nein">{etiketten[2]}</button>
      <input type="text" id="n-{sammlung}-{key}" placeholder="Notiz" aria-label="Notiz"><span class="stand" aria-live="polite"></span></div>'''


# Vorschläge
kombi_html = []
for i, k in enumerate(kombis, 1):
    bild = uri(f"{FOTOS}/kombi_{i:02d}.png", 420, 0.5)
    liste = ", ".join(f'<a href="#t{n}">{n}</a>' for n in k["nrs"])
    teile_namen = " · ".join(html.escape(kurz(nach_nr[n]["name"])) for n in k["nrs"] if n in nach_nr)
    kombi_html.append(f'''<article class="kombi" id="k{i}">
  <figure>{f'<img src="{bild}" alt="Vorschlag {html.escape(k["name"])}" loading="lazy">' if bild else '<p class="fehlt">Foto fehlt</p>'}</figure>
  <div class="kombi-text"><p class="stufe">{html.escape(k["stufe"])}</p><h3>{html.escape(k["name"])}</h3><p>{html.escape(k["idee"])}</p>
  <p class="nrs">Teile {liste}</p><p class="namen">{teile_namen}</p>{'' if k.get("koerper") else '<p class="hinweis">ohne Körper (keiner im Lager)</p>'}
  {knoepfe(f"k{i}", "urteil_kombi", ("Gefällt", "Mit Änderungen", "Nein"))}</div></article>''')

# Rüstungsklassen (S7even 28.10.: „3 Rüstungssets – leicht Schurke/Dolche, mittel Bogen/Schwert, schwer Tank/Zweihand, je mindestens 2 Vorlagen“):
# Vorschläge nach Namen den Klassen zuordnen; Urteil gibt es weiter auf der Vorschlags-Karte (#k<n>)
KLASSEN = [("Leicht", "Schurke, Dolche", ["Schurke (Rogue)", "Assassine"]),
           ("Mittel", "Bogen, Schwert", ["Lamellen-Späher", "Kettenkrieger (Moore)", "Söldner (Leder)", "Krieger-Held (Krieger-Paket)"]),
           ("Schwer", "Tank, Zweihand", ["Paladin", "Plattenritter (Moore)", "Schwerer Ritter", "Dunkler Ritter (Krieger-Paket)"])]
nr_von = {k["name"]: i for i, k in enumerate(kombis, 1)}
klassen_html = []
for titel, rolle, namen in KLASSEN:
    karten = "".join(f'''<a class="vorlage" href="#k{nr_von[n]}"><img src="{uri(f"{FOTOS}/kombi_{nr_von[n]:02d}.png", 220, 0.4)}" alt="{html.escape(n)}" loading="lazy"><span>{html.escape(n)}</span></a>''' for n in namen if n in nr_von)
    klassen_html.append(f'<div class="klasse"><h3>{titel} <span class="rolle">{rolle}</span></h3><div class="vorlagen">{karten}</div></div>')

# Katalog: Paket -> Stück -> Teile (schon nach Material/Stufe sortiert)
packs = list(dict.fromkeys(t["pack"] for t in teile))
kat = []
inhalt = []
for pi, pack in enumerate(packs, 1):
    pt = [t for t in teile if t["pack"] == pack]
    inhalt.append(f'<li><a href="#p{pi}">{html.escape(pack)}</a> <span class="anz">{len(pt)}</span></li>')
    kat.append(f'<section class="paket" id="p{pi}"><h2>{html.escape(pack)} <span class="anz">{len(pt)} Teile</span></h2>')
    for st in STUECKE:
        sx = [t for t in pt if t["stueck"] == st]
        if not sx:
            continue
        kat.append(f'<div class="stueck" data-stueck="{html.escape(st)}"><h3>{html.escape(st)} <span class="anz">{len(sx)}</span></h3><div class="raster">')
        for t in sx:
            bild = uri(f"{FOTOS}/kl_{t['nr']:03d}.png", 300)
            stufe = f'<span class="chip stufe-chip">T{t["stufe"]}</span>' if t["stufe"] else ""
            kat.append(f'''<article class="teil" id="t{t["nr"]}" data-material="{t["material"]}" data-stueck="{html.escape(st)}" data-name="{html.escape(t["name"].lower())}">
  <figure>{f'<img src="{bild}" alt="{html.escape(kurz(t["name"]))}" loading="lazy">' if bild else '<p class="fehlt">Foto fehlt</p>'}<span class="schild">{t["nr"]}</span></figure>
  <p class="name">{html.escape(kurz(t["name"]))}</p><p class="chips"><span class="chip mat-{t["material"]}">{t["material"]}</span>{stufe}{'<span class="chip">starr</span>' if t.get("starr") else ''}</p>
  {knoepfe(schluessel(t["name"]), "urteil_teile")}</article>''')
        kat.append("</div></div>")
    kat.append("</section>")

zaehl = {m: sum(1 for t in teile if t["material"] == m) for m in MATS}
mat_chips = "".join(f'<button type="button" class="filter" data-mat="{m}" aria-pressed="false">{m} <span class="anz">{zaehl[m]}</span></button>' for m in MATS if zaehl[m])
st_opts = "".join(f'<option value="{html.escape(s)}">{html.escape(s)}</option>' for s in STUECKE if any(t["stueck"] == s for t in teile))

seite = f'''<title>Kleidung Lager-Sichtung</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Source+Sans+3:wght@400;600&family=IBM+Plex+Mono:wght@500&display=swap">
<style>
/* Layout: Kopf mit Filterleiste (klebt oben), Vorschläge als breite Karten, darunter Katalog je Paket -> Stück als Bildraster. */
:root {{ --bg:#f2efe8; --fg:#29231f; --mute:#6c6157; --karte:#fbf9f4; --rand:#d8cfc1; --schild:#1f4e8c; --schild-fg:#fff; --akzent:#1f4e8c;
  --gut:#2f6b3a; --geht:#8a6a1c; --nein:#8c2f2f; --stoff:#e6dcc6; --wolle:#d9cbb0; --leder:#c49a6c; --fell:#a98a66; --knochen:#ddd6c8; --kette:#a7adb3; --platte:#8d96a0; --gemischt:#cfc6b8; --chipfg:#2a241f;
  --display:"Cormorant Garamond", Georgia, serif; --text:"Source Sans 3", "Segoe UI", system-ui, sans-serif; --mono:"IBM Plex Mono", Consolas, monospace; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#1b1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#252220; --rand:#3d3632; --schild:#6fa0dc; --schild-fg:#0e1a2a; --akzent:#6fa0dc;
  --gut:#7ccf8a; --geht:#e0b85a; --nein:#e07a7a; --stoff:#5d5544; --wolle:#5a4d39; --leder:#6e5236; --fell:#5f4c37; --knochen:#57524a; --kette:#4f555b; --platte:#454c55; --gemischt:#4a443d; --chipfg:#f1e9dd; color-scheme: dark }} }}
:root[data-theme="dark"] {{ --bg:#1b1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#252220; --rand:#3d3632; --schild:#6fa0dc; --schild-fg:#0e1a2a; --akzent:#6fa0dc;
  --gut:#7ccf8a; --geht:#e0b85a; --nein:#e07a7a; --stoff:#5d5544; --wolle:#5a4d39; --leder:#6e5236; --fell:#5f4c37; --knochen:#57524a; --kette:#4f555b; --platte:#454c55; --gemischt:#4a443d; --chipfg:#f1e9dd; color-scheme: dark }}
body {{ background: var(--bg); color: var(--fg); font-family: var(--text); font-size: 15px; line-height: 1.45; padding-block: 0 48px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }}
body::before {{ content: ""; position: fixed; inset: 0 0 auto; height: env(safe-area-inset-top, 0px); z-index: 10; background: var(--bg); }}
main {{ max-width: 1280px; margin: 0 auto; display: grid; gap: 22px; padding-top: 22px; }}
h1 {{ font-family: var(--display); font-weight: 600; font-size: clamp(30px, 4vw, 44px); margin: 0; text-wrap: balance; }}
h2 {{ font-family: var(--display); font-weight: 600; font-size: 28px; margin: 6px 0 0; text-wrap: balance; }}
h3 {{ font-size: 15px; letter-spacing: .06em; text-transform: uppercase; margin: 0; color: var(--mute); }}
.vorwort {{ max-width: 72ch; color: var(--mute); display: grid; gap: 6px; }} .vorwort p {{ margin: 0; }}
.anz {{ font-family: var(--mono); font-size: .8em; color: var(--mute); font-variant-numeric: tabular-nums; }}
.leiste {{ position: sticky; top: env(safe-area-inset-top, 0px); z-index: 5; background: var(--bg); padding-block: 10px; border-bottom: 1px solid var(--rand); display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
.leiste select, .leiste input {{ font: inherit; padding: 5px 8px; border: 1px solid var(--rand); border-radius: 4px; background: var(--karte); color: var(--fg); min-width: 0; }}
.filter, .urteil button {{ font: inherit; font-size: 13px; padding: 4px 10px; border-radius: 4px; border: 1px solid var(--rand); background: transparent; color: var(--fg); cursor: pointer; }}
.filter[aria-pressed="true"] {{ background: var(--akzent); border-color: var(--akzent); color: var(--schild-fg); }}
button:focus-visible, input:focus-visible, select:focus-visible, a:focus-visible {{ outline: 2px solid var(--akzent); outline-offset: 2px; }}
.inhalt {{ display: flex; flex-wrap: wrap; gap: 4px 16px; padding: 0; margin: 0; list-style: none; font-size: 14px; }}
a {{ color: var(--akzent); }}
.kombis {{ display: grid; gap: 14px; grid-template-columns: repeat(auto-fill, minmax(min(100%, 560px), 1fr)); }}
.kombi {{ background: var(--karte); border: 1px solid var(--rand); border-radius: 6px; padding: 12px; display: grid; grid-template-columns: minmax(0, 200px) minmax(0, 1fr); gap: 14px; }}
.kombi figure, .teil figure {{ margin: 0; position: relative; }}
.kombi img, .teil img {{ width: 100%; height: auto; border-radius: 4px; display: block; background: #6d8fb5; }}
.kombi-text {{ display: grid; gap: 6px; align-content: start; min-width: 0; }} .kombi-text p {{ margin: 0; }}
.kombi h3 {{ font-family: var(--display); font-size: 22px; letter-spacing: 0; text-transform: none; color: var(--fg); }}
.stufe {{ font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: var(--akzent); font-weight: 600; }}
.nrs {{ font-family: var(--mono); font-size: 13px; }} .namen {{ font-size: 12px; color: var(--mute); overflow-wrap: anywhere; }} .hinweis {{ font-size: 12px; color: var(--geht); }}
.paket {{ display: grid; gap: 14px; }} .stueck {{ display: grid; gap: 8px; }}
.raster {{ display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); }}
.teil {{ background: var(--karte); border: 1px solid var(--rand); border-radius: 6px; padding: 6px; display: grid; gap: 5px; align-content: start; min-width: 0; }}
.teil .name {{ margin: 0; font-size: 12px; font-weight: 600; overflow-wrap: anywhere; }}
.schild {{ position: absolute; left: 4px; top: 4px; background: var(--schild); color: var(--schild-fg); font-family: var(--mono); font-size: 12px; padding: 1px 6px; border-radius: 3px; font-variant-numeric: tabular-nums; }}
.chips {{ margin: 0; display: flex; flex-wrap: wrap; gap: 4px; }}
.chip {{ font-size: 11px; padding: 1px 6px; border-radius: 10px; background: var(--gemischt); color: var(--chipfg); }}
.mat-Stoff {{ background: var(--stoff); }} .mat-Wolle {{ background: var(--wolle); }} .mat-Leder {{ background: var(--leder); }} .mat-Fell {{ background: var(--fell); }}
.mat-Knochen {{ background: var(--knochen); }} .mat-Kette {{ background: var(--kette); }} .mat-Platte {{ background: var(--platte); }} .mat-Gemischt {{ background: var(--gemischt); }}
.urteil {{ display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }}
.teil .urteil button {{ font-size: 11px; padding: 2px 6px; }}
.urteil button[data-wert="gut"].an {{ background: var(--gut); border-color: var(--gut); color: var(--bg); }}
.urteil button[data-wert="geht"].an {{ background: var(--geht); border-color: var(--geht); color: var(--bg); }}
.urteil button[data-wert="nein"].an {{ background: var(--nein); border-color: var(--nein); color: var(--bg); }}
.urteil input {{ font: inherit; font-size: 12px; flex: 1 1 100px; min-width: 0; padding: 2px 6px; border: 1px solid var(--rand); border-radius: 4px; background: var(--bg); color: var(--fg); }}
.stand {{ font-size: 11px; color: var(--mute); }} .fehlt {{ color: var(--nein); font-size: 12px; }}
.leer {{ color: var(--mute); }}
.klassen {{ display: grid; gap: 14px; }} .klasse h3 {{ margin: 0 0 6px; }} .rolle {{ font-size: 13px; color: var(--mute); font-weight: 400; }}
.vorlagen {{ display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); }}
.vorlage {{ display: grid; gap: 4px; background: var(--karte); border: 1px solid var(--rand); border-radius: 6px; padding: 6px; color: var(--fg); text-decoration: none; font-size: 13px; }}
.vorlage img {{ width: 100%; height: auto; border-radius: 4px; }} .hinweis-text {{ color: var(--mute); max-width: 70ch; }}
@media (max-width: 560px) {{ .kombi {{ grid-template-columns: 1fr; }} .raster {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
</style>
<main>
  <h1>Kleidung Lager-Sichtung</h1>
  <div class="vorwort">
    <p>Karte <b>L_Sichtung_12_Kleidung</b> im Lager, neu am 27.10.: <b>{len(teile)} Kleidungs- und Rüstungsteile aus {len(packs)} Paketen</b> (Fab-Käufe und Funde von den Platten), je Paket ein Block, darin eine Reihe je Stück, sortiert nach Material und Stufe. Ganz hinten auf der Karte stehen die {len(kombis)} Vorschläge als Figuren.</p>
    <p>Je Teil ein Urteil genügt. „Gefällt“ heißt: kommt in die engere Wahl, ich binde es dann an den MetaHuman-Körper (wie die Leinenhose). Teile aus einer Familie (ROG, Polyphoria, Moore) lassen sich frei kombinieren.</p>
    <p>Vorschlag für die Stufen im Spiel: Unterhose → Leinen (Bauer, Wanderer) → Fell und Leder (Steinzeit, Jäger, Barbar, Schmied, Söldner) → Kette → Platte.</p>
  </div>
  <div class="leiste" role="search">
    {mat_chips}
    <label for="f-stueck" class="anz">Stück</label><select id="f-stueck"><option value="">alle</option>{st_opts}</select>
    <input id="f-suche" type="search" placeholder="Name suchen" aria-label="Name suchen">
    <span class="anz" id="f-zahl" aria-live="polite"></span>
  </div>
  <section id="ruestung"><h2>Rüstungsklassen (28.10.)</h2><p class="hinweis-text">Je Klasse die Vorlagen als Figur; Klick führt zur Vorschlags-Karte mit Urteil. Polyphoria- und Moore-Teile sind schon für MetaHuman gebaut, ROG- und Krieger-Teile müssten umgebunden werden.</p><div class="klassen">{"".join(klassen_html)}</div></section>
  <section><h2>Vorschläge</h2><div class="kombis">{"".join(kombi_html)}</div></section>
  <nav aria-label="Pakete"><h2>Pakete</h2><ul class="inhalt">{"".join(inhalt)}</ul></nav>
  {"".join(kat)}
  <p class="leer" id="f-leer" hidden>Keine Teile für diesen Filter.</p>
</main>
<script>
(() => {{
  const aktiv = new Set();
  const teile = [...document.querySelectorAll(".teil")];
  const zeige = () => {{
    const st = document.getElementById("f-stueck").value, q = document.getElementById("f-suche").value.trim().toLowerCase();
    let n = 0;
    for (const t of teile) {{
      const ok = (!aktiv.size || aktiv.has(t.dataset.material)) && (!st || t.dataset.stueck === st) && (!q || t.dataset.name.includes(q));
      t.hidden = !ok; if (ok) n++;
    }}
    for (const s of document.querySelectorAll(".stueck")) s.hidden = ![...s.querySelectorAll(".teil")].some(t => !t.hidden);
    for (const p of document.querySelectorAll(".paket")) p.hidden = ![...p.querySelectorAll(".teil")].some(t => !t.hidden);
    document.getElementById("f-zahl").textContent = n + " von " + teile.length + " Teilen";
    document.getElementById("f-leer").hidden = n > 0;
  }};
  for (const b of document.querySelectorAll(".filter")) b.addEventListener("click", () => {{
    const m = b.dataset.mat; if (aktiv.has(m)) aktiv.delete(m); else aktiv.add(m);
    b.setAttribute("aria-pressed", aktiv.has(m)); zeige();
  }});
  document.getElementById("f-stueck").addEventListener("change", zeige);
  document.getElementById("f-suche").addEventListener("input", zeige);
  zeige();
}})();
(async () => {{
  const db = await (window.claude && window.claude.use ? window.claude.use("db") : Promise.resolve(null));
  const melde = (el, t) => {{ el.textContent = t; }};
  const gruppen = [...document.querySelectorAll(".urteil")];
  if (!db) {{ gruppen.forEach(g => melde(g.querySelector(".stand"), "Speicher nicht verfügbar")); return; }}
  const vorhanden = {{}};
  for (const sammlung of ["urteil_teile", "urteil_kombi"]) {{
    try {{ const snap = await db.collection(sammlung).limit(1000).get(); for (const doc of snap.docs) if (doc.exists) vorhanden[sammlung + "/" + doc.id] = doc.data(); }} catch (e) {{ }}
  }}
  for (const g of gruppen) {{
    const pfad = g.dataset.sammlung + "/" + g.dataset.key, stand = g.querySelector(".stand"), notiz = g.querySelector("input");
    const knoepfe = [...g.querySelectorAll("button[data-wert]")];
    let aktuell = vorhanden[pfad] || null;
    const zeige = (d) => {{ knoepfe.forEach(b => b.classList.toggle("an", !!d && d.wert === b.dataset.wert)); if (d && typeof d.notiz === "string" && document.activeElement !== notiz) notiz.value = d.notiz; }};
    if (aktuell) {{ zeige(aktuell); melde(stand, "gespeichert"); }}
    const speichern = async (wert) => {{
      const d = {{ wert: wert ?? (aktuell && aktuell.wert) ?? null, notiz: notiz.value, schluessel: g.dataset.key, zeit: new Date().toISOString() }};
      melde(stand, "speichert …");
      try {{ await db.doc(pfad).set(d); aktuell = d; zeige(d); melde(stand, "gespeichert"); }}
      catch (e) {{ melde(stand, e && e.code === "invalid_argument" ? "kein Schreibrecht" : "Fehler beim Speichern"); }}
    }};
    knoepfe.forEach(b => b.addEventListener("click", () => speichern(b.dataset.wert)));
    let t; notiz.addEventListener("input", () => {{ clearTimeout(t); t = setTimeout(() => speichern(null), 900); }});
  }}
}})();
</script>
'''
open(ZIEL, "w", encoding="utf-8").write(seite)
print("geschrieben", ZIEL, len(teile), "Teile,", len(kombis), "Vorschläge,", round(os.path.getsize(ZIEL) / 1e6, 2), "MB; fehlende Fotos:", len(fehlend))
