# U5 u3 Handtest-Seite „U3 Figur Handtest“ (10.11., Auftrag Überwacher, ohne Editor) aus docs/tests/2026-11-10-u3-figur-handtest.md, Bilder der
# Nacht als data-URI (H:/ASH/Saved/qa/u5/). Kopie von build_figur_handtest.py. Ausgabe: docs/tests/seiten/2026-11-10-u3-figur-handtest.html,
# noch nicht veröffentlicht. Aufruf: python Tools/build_u3_figur_handtest.py
import base64
import io
import re

from PIL import Image

MD = "G:/Game/docs/tests/2026-11-10-u3-figur-handtest.md"
ZIEL = "G:/Game/docs/tests/seiten/2026-11-10-u3-figur-handtest.html"
BILDER = [("u3_08_spiegel_vorn", "Spiegel-Ecke, Kamera vorn: Head 1 mit Buzz Cut, Stubble, Flat Thick Brows (Punkt 2)"),
          ("u3_08_spiegel_seitlich", "Spiegel-Ecke, Kamera seitlich (Punkt 3)"),
          ("u3_08_spiegel_hinten", "Spiegel-Ecke, Kamera hinten: Bürstenschnitt am Hinterkopf (Punkt 3)"),
          ("u6_06_geladen", "Spiegel-Ecke: Spielfigur mit dem gespeicherten Aussehen-Code B (Head 2, Layered, Full Beard) nach neuem Play (Punkt 19)"),
          ("u3_08_spiegel_wimpern", "Spiegel-Ecke, Kamera vorn mit Blickfeld 8: Augenpartie mit Wimpern, Brauen und Bartstoppeln (Punkt 2)"),
          ("u3_03b_1", "Schulter-Sicht nach Schritt 3b: Ash-Mann, Bruche ohne Hautflecken (Punkt 1, 4)"),
          ("u3_04_griff_axt", "Stone Hatchet in der rechten Hand (Punkt 5)"),
          ("u3_04_griff_schwert", "Sword in der rechten Hand (Punkt 6)"),
          ("u3_06_haar_3m", "Haar bei etwa 2 m von hinten nach Schritt 6 (Punkt 7)"),
          ("u3_07_1", "Koop, Fenster des Wirts: Gast rechts mit Haar (Punkt 9)"),
          ("u3_07_gast_vorn_voll", "Koop, Fenster des Gastes: Gast vorn mit Haar, Wirt hinten OHNE Haar – offener Befund Frage 10 (Punkt 9)"),
          ("u4_ichsicht_45", "Ich-Sicht, Blick −45°: Kamera 30 cm vor der Mitte, nur Boden (Punkt 12)"),
          ("u4_ichsicht_unten", "Ich-Sicht, Blick −80°: Bruche, Fuß und Schatten, Kamera 30 cm vor der Mitte (Punkt 12)"),
          ("u4_06_axt", "Ich-Sicht mit Stone Hatchet (Punkt 14)"),
          ("u6_05_band", "Lobby: Appearance-Kasten, Kamera auf der eigenen Figur (Punkt 15)"),
          ("u6_05_gesicht", "Lobby: Face-Zoom nach Head ‹ › (Head 2, Punkt 16–17)"),
          ("u6_05_frage", "Lobby: Rückfrage „Discard changes?“ nach Back (Punkt 18)"),
          ("u5_hemd", "Leinenhemd angelegt, Bruche bleibt (Punkt 20)")]
PLATZHALTER = []


def uri(p, breite=900, q=80):
    im = Image.open(p).convert("RGB")
    im = im.resize((breite, int(im.height * breite / im.width)))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


punkte = []
for line in open(MD, encoding="utf-8"):
    m = re.match(r"\|\s*(\d+)\s*\|(.*?)\|(.*?)\|(.*?)\|\s*$", line)
    if m:
        punkte.append([m.group(1).strip()] + [x.strip() for x in m.groups()[1:]])

karten = "".join(f'''
<section class="punkt" data-key="p{nr}" id="p{nr}">
  <header><span class="schild">{nr}</span><h2>{titel}</h2></header>
  <p><b>So geht's:</b> {wie}</p>
  <p><b>Erwartet:</b> {soll}</p>
  <div class="urteil" role="group" aria-label="Urteil {nr}">
    <button type="button" data-wert="passt">passt</button>
    <button type="button" data-wert="falsch">falsch</button>
    <button type="button" data-wert="spaeter">später</button>
    <input type="text" id="notiz-p{nr}" placeholder="Notiz" aria-label="Notiz {nr}">
    <span class="stand" aria-live="polite"></span>
  </div>
</section>''' for nr, titel, wie, soll in punkte)

bilder = "".join(f'<figure><img src="{uri(f"H:/ASH/Saved/qa/u5/{k}.png")}" alt="{t}" width="900" height="506"><figcaption>{t}</figcaption></figure>' for k, t in BILDER) + "".join(f'<figure class="platz"><div class="leer">Bild folgt</div><figcaption>{t}</figcaption></figure>' for t in PLATZHALTER)

html = f'''<title>U5 Figur Handtest</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
/* Layout: eine Spalte; oben vier Spielbilder als Belege, darunter je Prüfpunkt eine Karte mit Urteilszeile. */
:root {{ --bg:#f3efe6; --fg:#2a2420; --mute:#6b5f55; --karte:#fbf8f1; --rand:#d9d0c1; --schild:#1f4e8c; --schild-fg:#ffffff; --passt:#2f6b3a; --spaeter:#8a6a1c; --falsch:#8c2f2f; --akzent:#1f4e8c;
  --display:"Cormorant Garamond", Georgia, serif; --text:"Source Sans 3", "Segoe UI", system-ui, sans-serif; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#1c1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#262220; --rand:#3d3632; --schild:#6fa0dc; --schild-fg:#0e1a2a; --passt:#7ccf8a; --spaeter:#e0b85a; --falsch:#e07a7a; --akzent:#6fa0dc; color-scheme: dark }} }}
:root[data-theme="dark"] {{ --bg:#1c1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#262220; --rand:#3d3632; --schild:#6fa0dc; --schild-fg:#0e1a2a; --passt:#7ccf8a; --spaeter:#e0b85a; --falsch:#e07a7a; --akzent:#6fa0dc; color-scheme: dark }}
body {{ background: var(--bg); color: var(--fg); font-family: var(--text); font-size: 16px; line-height: 1.45; padding-block: 24px 48px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }}
main {{ max-width: 960px; margin: 0 auto; display: grid; gap: 18px; }}
h1 {{ font-family: var(--display); font-weight: 600; font-size: clamp(30px, 4vw, 42px); margin: 0; text-wrap: balance; }}
h2 {{ font-family: var(--display); font-size: 22px; margin: 0; font-weight: 600; }}
.vorwort {{ max-width: 68ch; color: var(--mute); }}
.vorwort p {{ margin: 0 0 6px; }}
.bilder {{ display: grid; gap: 12px; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); }}
.bilder figure {{ margin: 0; display: grid; gap: 4px; }}
.bilder img {{ width: 100%; height: auto; border-radius: 4px; }}
.leer {{ aspect-ratio: 16/9; border: 1px dashed var(--rand); border-radius: 4px; display: grid; place-items: center; color: var(--mute); }}
figcaption {{ font-size: 13px; color: var(--mute); }}
.punkt {{ background: var(--karte); border: 1px solid var(--rand); border-radius: 6px; padding: 14px 16px; display: grid; gap: 8px; min-width: 0; }}
.punkt header {{ display: flex; align-items: center; gap: 12px; }}
.punkt p {{ margin: 0; }}
.schild {{ background: var(--schild); color: var(--schild-fg); font-weight: 700; min-width: 32px; height: 32px; border-radius: 4px; display: inline-grid; place-items: center; font-variant-numeric: tabular-nums; }}
.urteil {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
.urteil button {{ font: inherit; padding: 6px 12px; border-radius: 4px; border: 1px solid var(--rand); background: transparent; color: var(--fg); cursor: pointer; }}
.urteil button:focus-visible, .urteil input:focus-visible {{ outline: 2px solid var(--akzent); outline-offset: 2px; }}
.urteil button[data-wert="passt"].an {{ background: var(--passt); border-color: var(--passt); color: #fff; }}
.urteil button[data-wert="spaeter"].an {{ background: var(--spaeter); border-color: var(--spaeter); color: #fff; }}
.urteil button[data-wert="falsch"].an {{ background: var(--falsch); border-color: var(--falsch); color: #fff; }}
.urteil input {{ font: inherit; flex: 1 1 220px; min-width: 0; padding: 6px 8px; border: 1px solid var(--rand); border-radius: 4px; background: var(--bg); color: var(--fg); }}
.stand {{ font-size: 13px; color: var(--mute); min-width: 7ch; }}
</style>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Source+Sans+3:wght@400;600&display=swap">
<main>
  <h1>U5 Figur Handtest</h1>
  <div class="vorwort">
    <p>{len(punkte)} Punkte zur MetaHuman-Spielfigur in H:/ASH (U5 Schritt u3: Ash-Mann statt Manny, Bruche, Werkzeuggriff, Haar, Koop, Spiegel-Ecke). Die Skript-Prüfungen waren grün; hier urteilt ein Mensch über Aussehen, Sitz der Haare und Griff. Punkte 9–12 warten auf Schritt 7 und 8.</p>
    <p>Je Punkt ein Urteil, Notiz nur wenn etwas auffällt.</p>
  </div>
  <div class="bilder">{bilder}</div>
  {karten}
</main>
<script>
(async () => {{
  const db = await (window.claude && window.claude.use ? window.claude.use("db") : Promise.resolve(null));
  const melde = (el, t) => {{ el.textContent = t; }};
  if (!db) document.querySelectorAll(".stand").forEach(s => melde(s, "Speicher nicht verfügbar"));
  for (const sec of document.querySelectorAll(".punkt")) {{
    const key = sec.dataset.key, stand = sec.querySelector(".stand"), notiz = sec.querySelector("input");
    const knoepfe = [...sec.querySelectorAll("button[data-wert]")];
    let aktuell = null;
    const zeige = (d) => {{ knoepfe.forEach(b => b.classList.toggle("an", d && d.wert === b.dataset.wert)); if (d && typeof d.notiz === "string" && document.activeElement !== notiz) notiz.value = d.notiz; }};
    if (db) {{
      try {{ const s = await db.doc("handtest/" + key).get(); if (s.exists) {{ aktuell = s.data(); zeige(aktuell); melde(stand, "gespeichert"); }} }} catch (e) {{ melde(stand, "Lesen fehlgeschlagen"); }}
    }}
    const speichern = async (wert) => {{
      if (!db) return;
      const d = {{ wert: wert ?? (aktuell && aktuell.wert) ?? null, notiz: notiz.value, punkt: key, zeit: new Date().toISOString() }};
      melde(stand, "speichert …");
      try {{ await db.doc("handtest/" + key).set(d); aktuell = d; zeige(d); melde(stand, "gespeichert"); }}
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
print("geschrieben", ZIEL, len(punkte), "Punkte")
