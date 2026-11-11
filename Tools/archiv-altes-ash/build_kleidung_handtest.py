# Kleidung Aufgabe 6: Handtest-Seite „Kleidung Handtest“ aus docs/tests/2026-10-25-kleidung-handtest.md (Tabelle) und den Spielbildern
# Ash/Saved/KleidungSichtung/09..12_Play_*.png (JPEG, data-URI). Urteile passt/falsch/später + Notiz je Punkt in der Sammlung `handtest`.
# Ausgabe: docs/tests/seiten/kleidung-handtest.html; veröffentlicht als Artifact mit db + user. Aufruf: python Tools/build_kleidung_handtest.py
import base64
import io
import re

from PIL import Image

MD = "G:/Game/docs/tests/2026-10-25-kleidung-handtest.md"
ZIEL = "G:/Game/docs/tests/seiten/kleidung-handtest.html"
BILDER = [("09_Play_Unterkleidung", "Standard: nur Bruche"), ("10_Play_Leinen", "Leinen-Satz"), ("11_Play_Leder", "Leder-Satz"), ("12_Play_Wolle", "Wollwams, Wollhose, Schuhe")]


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

bilder = "".join(f'<figure><img src="{uri(f"G:/Game/Ash/Saved/KleidungSichtung/{k}.png")}" alt="{t}" width="900" height="506"><figcaption>{t}</figcaption></figure>' for k, t in BILDER)

# Bildserie (Aufgabe 6, 27.10.): Ash/Saved/KleidungSichtung/serie/*.png aus play_serie – Figur mittig ausgeschnitten, 10 m / 30 m ganz
import glob, os
SERIE_ORDNER = "G:/Game/Ash/Saved/KleidungSichtung/serie"


def uri_serie(p, fern):
    # nah: Figur mittig ausschneiden; fern (Sichtfeld 147° / 168° = Bildgröße wie aus 10 m / 30 m): Bildmitte stark vergrößert
    im = Image.open(p).convert("RGB")
    w, h = im.size
    if not fern:
        im = im.crop((int(w * 0.36), int(h * 0.40), int(w * 0.60), int(h * 1.0)))
    else:
        f = 0.16 if p.endswith("_10m.png") else 0.07
        im = im.crop((int(w * (0.5 - f)), int(h * (0.5 - f * 1.6)), int(w * (0.5 + f)), int(h * (0.5 + f * 1.9))))
    im = im.resize((520, int(im.height * 520 / im.width)))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=78, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def serie_titel(name):
    t = name.split("_", 1)[1].replace("_", " ") if "_" in name else name
    return t.replace("10m", "aus 10 m").replace("30m", "aus 30 m").replace("Satz ", "Satz: ")


serie = "".join(f'<figure><img src="{uri_serie(f, f.endswith(("_10m.png", "_30m.png")))}" alt="{serie_titel(os.path.basename(f)[:-4])}" loading="lazy">'
                f'<figcaption>{serie_titel(os.path.basename(f)[:-4])}</figcaption></figure>' for f in sorted(glob.glob(f"{SERIE_ORDNER}/*.png")))

html = f'''<title>Kleidung Handtest</title>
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
.serie-titel {{ font-family: var(--display); font-size: 24px; font-weight: 600; margin: 12px 0 0; }}
.serie {{ display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); }}
.serie figure {{ margin: 0; display: grid; gap: 3px; }}
.serie img {{ width: 100%; height: auto; border-radius: 4px; background: #333; }}
.serie figcaption {{ font-size: 12px; color: var(--mute); }}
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
  <h1>Kleidung Handtest</h1>
  <div class="vorwort">
    <p>18 Punkte auf L_AshTests_V2 in Hof 1 Kleidung an der Test-Kiste „Kleidung“ neben dem Schneiderhaus. Die Play-Prüfungen vom 25.10. (anlegen, fremd, alle acht Stücke) waren grün; hier geht es um Aussehen, Bewegung, Kampf, Ich-Sicht, Koop.</p>
    <p>Je Punkt ein Urteil, Notiz nur wenn etwas auffällt. Die Tunika-Wahl bleibt auf der Seite „Kleidung Passform“.</p>
  </div>
  <div class="bilder">{bilder}</div>
  <h2 class="serie-titel">Bildserie 27.10.: acht Stücke, drei Sätze, 10 m und 30 m</h2>
  <div class="serie">{serie}</div>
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
