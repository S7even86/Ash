# Kleidung Aufgabe 1 (Plan docs/superpowers/plans/2026-10-25-kleidung.md): Prüfseite „Kleidung Passform“ aus den Fotos von
# Tools/kleidung_setup.py probe (Ash/Saved/KleidungSichtung/<Nr>_<Haltung>_<Sicht>.png, je Reihe acht Figuren).
# Schneidet je Satz und Ansicht die Figur aus (JPEG, data-URI), baut die Seite mit Urteils-Knöpfen (Sammlung `bewertung`) und der
# Tunika-Wahl (`wahl/kleidung`). Ausgabe: docs/tests/seiten/kleidung-passform.html, veröffentlicht als Artifact mit db + user.
# Aufruf: python Tools/build_kleidung_sichtung.py
import base64
import io
import os

from PIL import Image

QUELLE = "G:/Game/Ash/Saved/KleidungSichtung"
ZIEL = "G:/Game/docs/tests/seiten/kleidung-passform.html"
ANSICHTEN = [("01_Stehen_vorn", "Stehen, vorn"), ("02_Stehen_seite", "Stehen, Seite"), ("03_Gehen_vorn", "Gehen, vorn"),
             ("04_Gehen_seite", "Gehen, Seite"), ("05_Kampf_vorn", "Kampf, vorn"), ("06_Kampf_seite", "Kampf, Seite")]
# Reihenfolge wie SAETZE in kleidung_setup.py probe
SAETZE = [
    ("Unterkleidung", "Unterkleidung", "MetaHuman-Standardstück (Hemd + kurze Hose). Wird noch zu ungefärbtem Leinen umgefärbt (Aufgabe 4).", "unter"),
    ("Leinen", "Leinen-Satz", "Tunika SK_Chest2_Light_T1_white + Hose SK_Pants_Light_T2 + Stiefel SK_Boots2_Light_T7_1 (ROG). Vorschlag für Leinenhemd, Leinenhose, Schuhe.", "leinen"),
    ("T1", "Tunika T1 (ohne Zusatz)", "SK_Chest2_Light_T1, dunkler Stoff. Alternative für Leinen oder Wolle.", "t1"),
    ("T1_green", "Tunika T1 grün", "SK_Chest2_Light_T1_green. Alternative.", "t1_green"),
    ("T1_red", "Tunika T1 rot/braun", "SK_Chest2_Light_T1_red. Alternative.", "t1_red"),
    ("Wolle_T3", "Wolle T3", "SK_Chest3_Light_T3: langärmelig, roter Kragen, verzierte Front. Vorschlag für Wollwams.", "wolle_t3"),
    ("T7", "Tunika T7", "SK_Chest3_Light_T7: rote Robe mit Schürze. Alternative für Wollwams.", "t7"),
    ("Leder", "Leder-Satz", "Lederwams SK_Leather_Chest + Lederhose SK_Leather_Pants + Lederstiefel SK_Leather_Boots (Sketchfab, DevonLux, MetaHuman-Skelett).", "leder"),
]
X0, DX, BREITE, Y0, Y1 = 319, 224, 250, 60, 445   # Figurmitten im 2200-px-Bild, Ausschnitt


def uri(img, q=82):
    b = io.BytesIO()
    img.convert("RGB").save(b, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


bilder = {k: Image.open(f"{QUELLE}/{k}.png") for k, _ in ANSICHTEN}
karten = []
for i, (satz, titel, text, key) in enumerate(SAETZE):
    zellen = []
    for k, label in ANSICHTEN:
        cx = X0 + i * DX
        crop = bilder[k].crop((cx - BREITE // 2, Y0, cx + BREITE // 2, Y1))
        zellen.append(f'<figure><img src="{uri(crop)}" alt="{titel}, {label}" width="{BREITE}" height="{Y1 - Y0}"><figcaption>{label}</figcaption></figure>')
    karten.append(f'''
<section class="satz" id="{key}" data-key="{key}">
  <header><span class="schild">{i + 1}</span><h2>{titel}</h2></header>
  <p class="quelle">{text}</p>
  <div class="reihe">{''.join(zellen)}</div>
  <div class="urteil" role="group" aria-label="Urteil {titel}">
    <button type="button" data-wert="gut">Gefällt mir</button>
    <button type="button" data-wert="geht">Geht so</button>
    <button type="button" data-wert="nein">Nein</button>
    <input type="text" id="notiz-{key}" placeholder="Notiz (wo stößt es durch, was stört)" aria-label="Notiz {titel}">
    <span class="stand" aria-live="polite"></span>
  </div>
</section>''')

ganze = "".join(f'<figure class="ganz"><img src="{uri(bilder[k].resize((1600, 436)), 78)}" alt="Reihe {label}" width="1600" height="436"><figcaption>{label}: Unterkleidung, Leinen, T1, T1 grün, T1 rot, Wolle T3, T7, Leder</figcaption></figure>' for k, label in ANSICHTEN)

html = f'''<title>Kleidung Passform</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
/* Layout: eine Spalte, je Kleidungs-Satz eine Karte mit sechs Ausschnitten in einer scrollbaren Reihe, darunter die Urteilszeile. */
:root {{ --bg:#f3efe6; --fg:#2a2420; --mute:#6b5f55; --karte:#fbf8f1; --rand:#d9d0c1; --schild:#1f4e8c; --schild-fg:#ffffff; --gut:#2f6b3a; --geht:#8a6a1c; --nein:#8c2f2f; --akzent:#1f4e8c;
  --display:"Cormorant Garamond", Georgia, serif; --text:"Source Sans 3", "Segoe UI", system-ui, sans-serif; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#1c1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#262220; --rand:#3d3632; --schild:#6fa0dc; --schild-fg:#0e1a2a; --gut:#7ccf8a; --geht:#e0b85a; --nein:#e07a7a; --akzent:#6fa0dc; color-scheme: dark }} }}
:root[data-theme="dark"] {{ --bg:#1c1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#262220; --rand:#3d3632; --schild:#6fa0dc; --schild-fg:#0e1a2a; --gut:#7ccf8a; --geht:#e0b85a; --nein:#e07a7a; --akzent:#6fa0dc; color-scheme: dark }}
body {{ background: var(--bg); color: var(--fg); font-family: var(--text); font-size: 16px; line-height: 1.45; padding-block: 24px 48px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }}
main {{ max-width: 1240px; margin: 0 auto; display: grid; gap: 22px; }}
h1 {{ font-family: var(--display); font-weight: 600; font-size: clamp(30px, 4vw, 42px); margin: 0; text-wrap: balance; }}
h2 {{ font-family: var(--display); font-size: 24px; margin: 0; font-weight: 600; }}
.vorwort {{ max-width: 68ch; color: var(--mute); display: grid; gap: 6px; }}
.vorwort p {{ margin: 0; }}
.satz {{ background: var(--karte); border: 1px solid var(--rand); border-radius: 6px; padding: 16px 18px; display: grid; gap: 10px; min-width: 0; }}
.satz header {{ display: flex; align-items: center; gap: 12px; }}
.schild {{ background: var(--schild); color: var(--schild-fg); font-weight: 700; min-width: 32px; height: 32px; border-radius: 4px; display: inline-grid; place-items: center; font-variant-numeric: tabular-nums; }}
.quelle {{ margin: 0; color: var(--mute); font-size: 14px; max-width: 80ch; }}
.reihe {{ display: flex; gap: 8px; overflow-x: auto; padding-bottom: 6px; }}
.reihe figure {{ margin: 0; flex: 0 0 auto; display: grid; gap: 4px; }}
.reihe img {{ display: block; width: {BREITE // 2 + 40}px; height: auto; max-width: 100%; border-radius: 4px; background: #6d8fb5; }}
figcaption {{ font-size: 12px; color: var(--mute); letter-spacing: .02em; }}
.urteil {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
.urteil button {{ font: inherit; padding: 6px 12px; border-radius: 4px; border: 1px solid var(--rand); background: transparent; color: var(--fg); cursor: pointer; }}
.urteil button:focus-visible, .wahl select:focus-visible, .wahl button:focus-visible, .urteil input:focus-visible {{ outline: 2px solid var(--akzent); outline-offset: 2px; }}
.urteil button[data-wert="gut"].an {{ background: var(--gut); border-color: var(--gut); color: #fff; }}
.urteil button[data-wert="geht"].an {{ background: var(--geht); border-color: var(--geht); color: #fff; }}
.urteil button[data-wert="nein"].an {{ background: var(--nein); border-color: var(--nein); color: #fff; }}
.urteil input {{ font: inherit; flex: 1 1 260px; min-width: 0; padding: 6px 8px; border: 1px solid var(--rand); border-radius: 4px; background: var(--bg); color: var(--fg); }}
.stand {{ font-size: 13px; color: var(--mute); min-width: 7ch; }}
.wahl {{ background: var(--karte); border: 2px solid var(--schild); border-radius: 6px; padding: 16px 18px; display: grid; gap: 12px; }}
.wahl label {{ display: grid; gap: 4px; font-size: 14px; color: var(--mute); }}
.wahl select, .wahl input, .wahl textarea {{ font: inherit; font-size: 16px; padding: 6px 8px; border: 1px solid var(--rand); border-radius: 4px; background: var(--bg); color: var(--fg); max-width: 100%; }}
.wahl .zeile {{ display: grid; gap: 12px; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); }}
.wahl button {{ font: inherit; padding: 8px 16px; border-radius: 4px; border: 0; background: var(--schild); color: var(--schild-fg); cursor: pointer; justify-self: start; }}
.ganz {{ margin: 0; display: grid; gap: 4px; }}
.ganz img {{ width: 100%; height: auto; border-radius: 4px; }}
details {{ border-top: 1px solid var(--rand); padding-top: 12px; }}
summary {{ cursor: pointer; font-family: var(--display); font-size: 22px; }}
@media (prefers-reduced-motion: no-preference) {{ .urteil button {{ transition: background .15s ease; }} }}
</style>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Source+Sans+3:wght@400;600&display=swap">
<main>
  <h1>Kleidung Passform</h1>
  <div class="vorwort">
    <p>Probe vom 25.10. ohne Play: MetaHuman-Körper mit Kopf in eingefrorener Haltung, Kleidung als eigene Teile mit Leader Pose. Acht Sätze, je sechs Ansichten. Links die Figur in Unterkleidung als Vergleich.</p>
    <p>Bekannt und schon eingeplant: Das weiße Unterhemd blitzt an der Taille durch die Tuniken, die Bruche durch die Lederhose. Beides wird unter Oberkleidung ausgeblendet. Die Hosen sind unter den langen Tuniken nur an den Waden zu sehen.</p>
    <p>Bitte je Satz ein Urteil, unten die Wahl: welche Tunika wird das Leinenhemd, welche der Wollwams.</p>
  </div>
  {''.join(karten)}
  <section class="wahl" id="wahl" aria-labelledby="wahl-titel">
    <h2 id="wahl-titel">Deine Wahl</h2>
    <div class="zeile">
      <label>Leinenhemd wird
        <select id="wahl-leinen">
          <option value="">(noch offen)</option>
          <option value="SK_Chest2_Light_T1_white">Leinen-Satz: T1 weiß/khaki (2)</option>
          <option value="SK_Chest2_Light_T1">T1 dunkel (3)</option>
          <option value="SK_Chest2_Light_T1_green">T1 grün (4)</option>
          <option value="SK_Chest2_Light_T1_red">T1 rot/braun (5)</option>
          <option value="keine">Keine davon, Blender-Ersatz (Red_Ilya)</option>
        </select>
      </label>
      <label>Wollwams wird
        <select id="wahl-wolle">
          <option value="">(noch offen)</option>
          <option value="SK_Chest3_Light_T3">Wolle T3 (6)</option>
          <option value="SK_Chest3_Light_T7">T7 rote Robe (7)</option>
          <option value="SK_Chest2_Light_T1">T1 dunkel (3)</option>
          <option value="SK_Chest2_Light_T1_red">T1 rot/braun (5)</option>
          <option value="keine">Keine davon, Gambeson aus Blender</option>
        </select>
      </label>
    </div>
    <label>Anmerkung (Durchstoßen, Farben, Länge der Tuniken)
      <textarea id="wahl-notiz" rows="3"></textarea>
    </label>
    <button type="button" id="wahl-speichern">Wahl speichern</button>
    <span class="stand" id="wahl-stand" aria-live="polite"></span>
  </section>
  <details>
    <summary>Ganze Reihen</summary>
    {ganze}
  </details>
</main>
<script>
(async () => {{
  const db = await (window.claude && window.claude.use ? window.claude.use("db") : Promise.resolve(null));
  const alle = document.querySelectorAll(".satz");
  const melde = (el, t) => {{ el.textContent = t; }};
  if (!db) {{
    document.querySelectorAll(".stand").forEach(s => melde(s, "Speicher nicht verfügbar"));
  }}
  for (const sec of alle) {{
    const key = sec.dataset.key, stand = sec.querySelector(".stand"), notiz = sec.querySelector("input");
    const knoepfe = [...sec.querySelectorAll("button[data-wert]")];
    const zeige = (d) => {{ knoepfe.forEach(b => b.classList.toggle("an", d && d.wert === b.dataset.wert)); if (d && typeof d.notiz === "string" && document.activeElement !== notiz) notiz.value = d.notiz; }};
    let aktuell = null;
    if (db) {{
      try {{ const s = await db.doc("bewertung/" + key).get(); if (s.exists) {{ aktuell = s.data(); zeige(aktuell); melde(stand, "gespeichert"); }} }} catch (e) {{ melde(stand, "Lesen fehlgeschlagen"); }}
    }}
    const speichern = async (wert) => {{
      if (!db) return;
      const d = {{ wert: wert ?? (aktuell && aktuell.wert) ?? null, notiz: notiz.value, satz: key, zeit: new Date().toISOString() }};
      melde(stand, "speichert …");
      try {{ await db.doc("bewertung/" + key).set(d); aktuell = d; zeige(d); melde(stand, "gespeichert"); }}
      catch (e) {{ melde(stand, e && e.code === "invalid_argument" ? "kein Schreibrecht" : "Fehler beim Speichern"); }}
    }};
    knoepfe.forEach(b => b.addEventListener("click", () => speichern(b.dataset.wert)));
    let t; notiz.addEventListener("input", () => {{ clearTimeout(t); t = setTimeout(() => speichern(null), 900); }});
  }}
  const wl = document.getElementById("wahl-leinen"), ww = document.getElementById("wahl-wolle"), wn = document.getElementById("wahl-notiz"), ws = document.getElementById("wahl-stand");
  if (db) {{
    try {{ const s = await db.doc("wahl/kleidung").get(); if (s.exists) {{ const d = s.data(); wl.value = d.leinen || ""; ww.value = d.wolle || ""; wn.value = d.notiz || ""; melde(ws, "gespeichert"); }} }} catch (e) {{}}
  }}
  document.getElementById("wahl-speichern").addEventListener("click", async () => {{
    if (!db) {{ melde(ws, "Speicher nicht verfügbar"); return; }}
    melde(ws, "speichert …");
    try {{ await db.doc("wahl/kleidung").set({{ leinen: wl.value, wolle: ww.value, notiz: wn.value, zeit: new Date().toISOString() }}); melde(ws, "gespeichert"); }}
    catch (e) {{ melde(ws, e && e.code === "invalid_argument" ? "kein Schreibrecht" : "Fehler beim Speichern"); }}
  }});
}})();
</script>
'''
os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
with open(ZIEL, "w", encoding="utf-8") as f:
    f.write(html)
print("geschrieben", ZIEL, round(os.path.getsize(ZIEL) / 1e6, 2), "MB")
