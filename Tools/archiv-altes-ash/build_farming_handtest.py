# Kapitel 15 Farming (Plan 2026-10-28-farming, Aufgabe 7): Handtest-Seite „Farming Handtest“ aus docs/tests/2026-10-28-farming-teil1-handtest.md (Vorlage build_bauteile_handtest.py)
# (Tabelle Nr | Ort | So geht's | Erwartet). Urteile passt/falsch/später + Notiz je Punkt in der Sammlung `handtest`; oben ein Streifen
# mit Symbolen (Ash/Saved/Icons). Ausgabe docs/tests/seiten/farming-teil1-handtest.html. Aufruf: python Tools/build_farming_handtest.py
import base64
import html
import io
import re

from PIL import Image

MD = "G:/Game/docs/tests/2026-10-28-farming-teil1-handtest.md"
ZIEL = "G:/Game/docs/tests/seiten/farming-teil1-handtest.html"
STREIFEN = ["Usable_WateringCan", "Building_Farming_CropPlot_Small", "Building_Farming_CropPlot_Large", "Building_Farming_Seeds_Beet", "Building_Farming_Plant_Beet", "Building_Farming_Plant_Corn", "Building_Farming_Plant_Pumpkin", "Component_Fertilizer"]


def uri(p):
    im = Image.open(p).convert("RGBA")
    b = io.BytesIO()
    im.resize((96, 96)).save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


md = open(MD, encoding="utf-8").read()
vorspann = [l for l in md.split("\n") if l.startswith("**Vorbereitung")]
punkte = [m.groups() for m in re.finditer(r"^\|\s*(\d+)\s*\|(.*?)\|(.*?)\|(.*?)\|\s*$", md, re.M)]
bilder = "".join(f'<img src="{uri(f"G:/Game/Ash/Saved/Icons/T_AshIcon_{z}.png")}" alt="{z}" width="64" height="64">' for z in STREIFEN)
karten = "".join(f'''
<section class="punkt" id="p{nr}">
  <h2><span class="nr">{nr}</span> {html.escape(ort.strip())}</h2>
  <p><b>So geht's:</b> {html.escape(so.strip())}</p>
  <p><b>Erwartet:</b> {html.escape(erw.strip())}</p>
  <div class="urteil" data-key="p{nr}" role="group" aria-label="Urteil Punkt {nr}">
    <button type="button" data-wert="passt">passt</button><button type="button" data-wert="falsch">falsch</button><button type="button" data-wert="spaeter">später</button>
    <input type="text" id="n-p{nr}" placeholder="Notiz" aria-label="Notiz Punkt {nr}"><span class="stand" aria-live="polite"></span>
  </div>
</section>''' for nr, ort, so, erw in punkte)
vor = html.escape(re.sub(r"\*\*|`", "", vorspann[0])) if vorspann else ""
seite = f'''<title>Farming Handtest</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Source+Sans+3:wght@400;600&family=IBM+Plex+Mono:wght@500&display=swap">
<style>
/* Layout: Kopf mit Symbolstreifen der drei Stufen, Zähler klebt oben, je Prüfpunkt eine Karte mit Urteil. */
:root {{ --bg:#f2efe8; --fg:#29231f; --mute:#6c6157; --karte:#fbf9f4; --rand:#d8cfc1; --akzent:#1f4e8c; --akzent-fg:#fff;
  --gut:#2f6b3a; --geht:#8a6a1c; --nein:#8c2f2f; --streifen:#5d7085;
  --display:"Cormorant Garamond", Georgia, serif; --text:"Source Sans 3", "Segoe UI", system-ui, sans-serif; --mono:"IBM Plex Mono", Consolas, monospace; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#1b1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#252220; --rand:#3d3632; --akzent:#6fa0dc; --akzent-fg:#0e1a2a;
  --gut:#7ccf8a; --geht:#e0b85a; --nein:#e07a7a; --streifen:#33404d; color-scheme: dark }} }}
:root[data-theme="dark"] {{ --bg:#1b1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#252220; --rand:#3d3632; --akzent:#6fa0dc; --akzent-fg:#0e1a2a;
  --gut:#7ccf8a; --geht:#e0b85a; --nein:#e07a7a; --streifen:#33404d; color-scheme: dark }}
body {{ background: var(--bg); color: var(--fg); font-family: var(--text); font-size: 15px; line-height: 1.5; padding-block: 0 48px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }}
body::before {{ content: ""; position: fixed; inset: 0 0 auto; height: env(safe-area-inset-top, 0px); z-index: 10; background: var(--bg); }}
main {{ max-width: 860px; margin: 0 auto; display: grid; gap: 16px; padding-top: 22px; }}
h1 {{ font-family: var(--display); font-weight: 600; font-size: clamp(30px, 4vw, 42px); margin: 0; text-wrap: balance; }}
h2 {{ font-size: 16px; margin: 0; display: flex; gap: 10px; align-items: baseline; text-wrap: balance; }}
.nr {{ font-family: var(--mono); font-size: 13px; background: var(--akzent); color: var(--akzent-fg); border-radius: 3px; padding: 1px 7px; font-variant-numeric: tabular-nums; }}
.vorwort {{ color: var(--mute); max-width: 72ch; margin: 0; }}
.streifen {{ display: flex; flex-wrap: wrap; gap: 6px; background: var(--streifen); border-radius: 6px; padding: 8px; }}
.leiste {{ position: sticky; top: env(safe-area-inset-top, 0px); z-index: 5; background: var(--bg); padding-block: 8px; border-bottom: 1px solid var(--rand); font-family: var(--mono); font-size: 13px; color: var(--mute); }}
.punkt {{ background: var(--karte); border: 1px solid var(--rand); border-radius: 6px; padding: 12px 14px; display: grid; gap: 6px; min-width: 0; }}
.punkt p {{ margin: 0; max-width: 75ch; }}
.urteil {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
.urteil button {{ font: inherit; font-size: 13px; padding: 3px 10px; border-radius: 4px; border: 1px solid var(--rand); background: transparent; color: var(--fg); cursor: pointer; }}
.urteil button[data-wert="passt"].an {{ background: var(--gut); border-color: var(--gut); color: var(--bg); }}
.urteil button[data-wert="spaeter"].an {{ background: var(--geht); border-color: var(--geht); color: var(--bg); }}
.urteil button[data-wert="falsch"].an {{ background: var(--nein); border-color: var(--nein); color: var(--bg); }}
.urteil input {{ font: inherit; font-size: 13px; flex: 1 1 160px; min-width: 0; padding: 3px 8px; border: 1px solid var(--rand); border-radius: 4px; background: var(--bg); color: var(--fg); }}
button:focus-visible, input:focus-visible {{ outline: 2px solid var(--akzent); outline-offset: 2px; }}
.stand {{ font-size: 12px; color: var(--mute); }}
</style>
<main>
  <h1>Farming Handtest · Teil 1</h1>
  <p class="vorwort">Anbau im normalen Spiel: Gießkanne, Beete, Wachsen in Spieltagen, Dünger aus dem Komposter, Nachwachsen. {vor}</p>
  <div class="streifen" aria-label="Gegenstände des Anbaus">{bilder}</div>
  <div class="leiste" id="zahl" aria-live="polite"></div>
  {karten}
</main>
<script>
(async () => {{
  const gruppen = [...document.querySelectorAll(".urteil")], zahl = document.getElementById("zahl");
  const zaehle = () => {{ zahl.textContent = gruppen.filter(g => g.querySelector("button.an")).length + " von " + gruppen.length + " beurteilt"; }};
  zaehle();
  const db = await (window.claude && window.claude.use ? window.claude.use("db") : Promise.resolve(null));
  if (!db) {{ gruppen.forEach(g => g.querySelector(".stand").textContent = "Speicher nicht verfügbar"); return; }}
  const da = {{}};
  try {{ const s = await db.collection("handtest").limit(200).get(); for (const d of s.docs) if (d.exists) da[d.id] = d.data(); }} catch (e) {{ }}
  for (const g of gruppen) {{
    const key = g.dataset.key, stand = g.querySelector(".stand"), notiz = g.querySelector("input"), kn = [...g.querySelectorAll("button")];
    let akt = da[key] || null;
    const zeige = d => {{ kn.forEach(b => b.classList.toggle("an", !!d && d.wert === b.dataset.wert)); if (d && typeof d.notiz === "string" && document.activeElement !== notiz) notiz.value = d.notiz; zaehle(); }};
    if (akt) {{ zeige(akt); stand.textContent = "gespeichert"; }}
    const speichern = async wert => {{
      const d = {{ wert: wert ?? (akt && akt.wert) ?? null, notiz: notiz.value, punkt: key, zeit: new Date().toISOString() }};
      stand.textContent = "speichert …";
      try {{ await db.doc("handtest/" + key).set(d); akt = d; zeige(d); stand.textContent = "gespeichert"; }}
      catch (e) {{ stand.textContent = "Fehler beim Speichern"; }}
    }};
    kn.forEach(b => b.addEventListener("click", () => speichern(b.dataset.wert)));
    let t; notiz.addEventListener("input", () => {{ clearTimeout(t); t = setTimeout(() => speichern(null), 900); }});
  }}
}})();
</script>
'''
open(ZIEL, "w", encoding="utf-8").write(seite)
print("geschrieben", ZIEL, len(punkte), "Punkte")
