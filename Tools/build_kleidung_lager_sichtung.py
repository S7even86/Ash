# Kleidung 25.10.: Prüfseite „Kleidung Lager-Sichtung“ zur Karte /Game/Sichtung/L_Sichtung_12_Kleidung (Rogue männlich, Cultist,
# ROG-Hemden und leichte Brust). Quellen: Index G:/AshLager/AshLager/Saved/ressourcen_kleidung.json (lager_ressourcen_karte.py kleidung)
# und die Fotos G:/AshLager/AshLager/Saved/Screenshots/WindowsEditor/kleidung_<reihe>_<n>.png (sichtung_kleidung_bilder.py, 4 Modelle je Bild).
# Je Bild die vier Nummern mit Name und Paket und je Nummer Urteils-Knöpfe (gut / geht so / nein + Notiz) in der Sammlung `bewertung`.
# Ausgabe: docs/tests/seiten/kleidung-lager-sichtung.html. Aufruf: python Tools/build_kleidung_lager_sichtung.py
import base64
import glob
import io
import json
import os
import re

from PIL import Image

INDEX = "G:/AshLager/AshLager/Saved/ressourcen_kleidung.json"
FOTOS = "G:/AshLager/AshLager/Saved/Screenshots/WindowsEditor"
ZIEL = "G:/Game/docs/tests/seiten/kleidung-lager-sichtung.html"
JE_BILD = 4
KURZ = {"rogue": "Rogue männlich", "cultist": "Cultist", "rog": "ROG Hemden und leichte Brust"}

eintraege = json.load(open(INDEX, encoding="utf-8"))
reihen = {}
for e in eintraege:
    reihen.setdefault(e["pack"], []).append(e)


def kurz_von(pack):
    w = pack.split(" ")[0]
    return {"Rogue": "rogue", "Cultist": "cultist"}.get(w, "rog")


def uri(p, breite=1400, q=78):
    im = Image.open(p).convert("RGB")
    im = im.resize((breite, int(im.height * breite / im.width)))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64;," .replace(";,", ",") + base64.b64encode(b.getvalue()).decode()


karten, fehlende = [], []
for pack, liste in reihen.items():
    liste.sort(key=lambda e: e["nr"])
    kurz = kurz_von(pack)
    karten.append(f'<h2 class="reihe">{pack}</h2>')
    for n in range(0, len(liste), JE_BILD):
        teil = liste[n:n + JE_BILD]
        foto = f"{FOTOS}/kleidung_{kurz}_{n // JE_BILD + 1}.png"
        bild = f'<img src="{uri(foto)}" alt="{pack}, Nummern {teil[0]["nr"]} bis {teil[-1]["nr"]}" width="1400" height="583">' if os.path.exists(foto) else '<p class="fehlt">Foto fehlt</p>'
        if not os.path.exists(foto):
            fehlende.append(foto)
        zeilen = "".join(f'''
      <div class="eintrag" data-key="n{e["nr"]}" id="n{e["nr"]}">
        <span class="schild">{e["nr"]}</span><span class="name">{e["name"]}</span><span class="paket">{e.get("paket") or ""}</span>
        <span class="urteil" role="group" aria-label="Urteil {e["nr"]}">
          <button type="button" data-wert="gut">Gefällt mir</button><button type="button" data-wert="geht">Geht so</button><button type="button" data-wert="nein">Nein</button>
          <input type="text" id="notiz-n{e["nr"]}" placeholder="Notiz" aria-label="Notiz {e["nr"]}"><span class="stand" aria-live="polite"></span>
        </span>
      </div>''' for e in teil)
        karten.append(f'<section class="bild"><figure>{bild}</figure><div class="liste">{zeilen}</div></section>')

ueb = f"{FOTOS}/kleidung_uebersicht.png"
uebersicht = f'<figure class="ganz"><img src="{uri(ueb, 1600, 72)}" alt="Übersicht der Karte" width="1600" height="700"><figcaption>Ganze Karte von oben</figcaption></figure>' if os.path.exists(ueb) else ""

html = f'''<title>Kleidung Lager-Sichtung</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
/* Layout: je Reihe eine Überschrift, je Foto eine Karte: Bild oben, darunter die vier Nummern mit Urteilszeile. */
:root {{ --bg:#f3efe6; --fg:#2a2420; --mute:#6b5f55; --karte:#fbf8f1; --rand:#d9d0c1; --schild:#1f4e8c; --schild-fg:#ffffff; --gut:#2f6b3a; --geht:#8a6a1c; --nein:#8c2f2f; --akzent:#1f4e8c;
  --display:"Cormorant Garamond", Georgia, serif; --text:"Source Sans 3", "Segoe UI", system-ui, sans-serif; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#1c1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#262220; --rand:#3d3632; --schild:#6fa0dc; --schild-fg:#0e1a2a; --gut:#7ccf8a; --geht:#e0b85a; --nein:#e07a7a; --akzent:#6fa0dc; color-scheme: dark }} }}
:root[data-theme="dark"] {{ --bg:#1c1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#262220; --rand:#3d3632; --schild:#6fa0dc; --schild-fg:#0e1a2a; --gut:#7ccf8a; --geht:#e0b85a; --nein:#e07a7a; --akzent:#6fa0dc; color-scheme: dark }}
body {{ background: var(--bg); color: var(--fg); font-family: var(--text); font-size: 16px; line-height: 1.45; padding-block: 24px 48px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }}
main {{ max-width: 1240px; margin: 0 auto; display: grid; gap: 18px; }}
h1 {{ font-family: var(--display); font-weight: 600; font-size: clamp(30px, 4vw, 42px); margin: 0; text-wrap: balance; }}
h2.reihe {{ font-family: var(--display); font-size: 26px; margin: 16px 0 0; font-weight: 600; }}
.vorwort {{ max-width: 70ch; color: var(--mute); }}
.vorwort p {{ margin: 0 0 6px; }}
.bild {{ background: var(--karte); border: 1px solid var(--rand); border-radius: 6px; padding: 12px 14px; display: grid; gap: 10px; min-width: 0; }}
.bild figure {{ margin: 0; }}
.bild img {{ width: 100%; height: auto; border-radius: 4px; background: #6d8fb5; }}
.liste {{ display: grid; gap: 6px; }}
.eintrag {{ display: grid; grid-template-columns: 36px minmax(0, 1fr); gap: 4px 10px; align-items: center; padding: 6px 0; border-top: 1px solid var(--rand); }}
.eintrag .schild {{ grid-row: span 2; background: var(--schild); color: var(--schild-fg); font-weight: 700; height: 32px; border-radius: 4px; display: inline-grid; place-items: center; font-variant-numeric: tabular-nums; }}
.eintrag .name {{ font-weight: 600; overflow-wrap: anywhere; }}
.eintrag .paket {{ color: var(--mute); font-size: 13px; grid-column: 2; }}
.urteil {{ grid-column: 2; display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
.urteil button {{ font: inherit; font-size: 14px; padding: 4px 10px; border-radius: 4px; border: 1px solid var(--rand); background: transparent; color: var(--fg); cursor: pointer; }}
.urteil button:focus-visible, .urteil input:focus-visible {{ outline: 2px solid var(--akzent); outline-offset: 2px; }}
.urteil button[data-wert="gut"].an {{ background: var(--gut); border-color: var(--gut); color: #fff; }}
.urteil button[data-wert="geht"].an {{ background: var(--geht); border-color: var(--geht); color: #fff; }}
.urteil button[data-wert="nein"].an {{ background: var(--nein); border-color: var(--nein); color: #fff; }}
.urteil input {{ font: inherit; font-size: 14px; flex: 1 1 160px; min-width: 0; padding: 4px 8px; border: 1px solid var(--rand); border-radius: 4px; background: var(--bg); color: var(--fg); }}
.stand {{ font-size: 12px; color: var(--mute); min-width: 7ch; }}
.fehlt {{ color: var(--nein); }}
.ganz {{ margin: 0; display: grid; gap: 4px; }}
.ganz img {{ width: 100%; height: auto; border-radius: 4px; }}
figcaption {{ font-size: 13px; color: var(--mute); }}
</style>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Source+Sans+3:wght@400;600&display=swap">
<main>
  <h1>Kleidung Lager-Sichtung</h1>
  <div class="vorwort">
    <p>Lager-Karte <b>L_Sichtung_12_Kleidung</b> (25.10.): {len(eintraege)} Teile in drei Reihen, je Bild vier Modelle mit blauen Nummern-Schildern. Die Stücke stehen ohne Körper in ihrer Ruhehaltung; wie sie am MetaHuman sitzen, zeigt erst der Einbau.</p>
    <p>Bitte je Nummer ein Urteil. „Gefällt mir“ heißt: kommt als Kleidungsstück ins Spiel (Zuordnung zu Leinen/Wolle/Leder mache ich dann vorschlagsweise). Notiz, wenn dir eine Farbe oder ein Einsatz vorschwebt.</p>
  </div>
  {uebersicht}
  {''.join(karten)}
</main>
<script>
(async () => {{
  const db = await (window.claude && window.claude.use ? window.claude.use("db") : Promise.resolve(null));
  const melde = (el, t) => {{ el.textContent = t; }};
  if (!db) document.querySelectorAll(".stand").forEach(s => melde(s, "Speicher nicht verfügbar"));
  for (const sec of document.querySelectorAll(".eintrag")) {{
    const key = sec.dataset.key, stand = sec.querySelector(".stand"), notiz = sec.querySelector("input");
    const knoepfe = [...sec.querySelectorAll("button[data-wert]")];
    let aktuell = null;
    const zeige = (d) => {{ knoepfe.forEach(b => b.classList.toggle("an", d && d.wert === b.dataset.wert)); if (d && typeof d.notiz === "string" && document.activeElement !== notiz) notiz.value = d.notiz; }};
    if (db) {{
      try {{ const s = await db.doc("bewertung/" + key).get(); if (s.exists) {{ aktuell = s.data(); zeige(aktuell); melde(stand, "gespeichert"); }} }} catch (e) {{ melde(stand, "Lesen fehlgeschlagen"); }}
    }}
    const speichern = async (wert) => {{
      if (!db) return;
      const d = {{ wert: wert ?? (aktuell && aktuell.wert) ?? null, notiz: notiz.value, nummer: key, zeit: new Date().toISOString() }};
      melde(stand, "speichert …");
      try {{ await db.doc("bewertung/" + key).set(d); aktuell = d; zeige(d); melde(stand, "gespeichert"); }}
      catch (e) {{ melde(stand, e && e.code === "invalid_argument" ? "kein Schreibrecht" : "Fehler beim Speichern"); }}
    }};
    knoepfe.forEach(b => b.addEventListener("click", () => speichern(b.dataset.wert)));
    let t; notiz.addEventListener("input", () => {{ clearTimeout(t); t = setTimeout(() => speichern(null), 900); }});
  }}
}})();
</script>
'''
with open(ZIEL, "w", encoding="utf-8") as f:
    f.write(html)
print("geschrieben", ZIEL, len(eintraege), "Teile,", round(os.path.getsize(ZIEL) / 1e6, 2), "MB; fehlende Fotos:", len(fehlende))
