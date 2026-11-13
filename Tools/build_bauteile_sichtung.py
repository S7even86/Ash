# Kapitel Bauen 27.10.: Bildbogen der House-Forge-Bauteile (Lager-Karte /Game/Sichtung/L_Sichtung_14_Bauteile, Tools/lager_ressourcen_karte.py
# bauteile). S7even 27.10.: „es reicht, wenn wir die unterschiedlichen Teile nur für ein Material durchgehen“ -> ein Bild je Form: Holz,
# dazu Formen, die es nur bei Primitiv oder Stein gibt. Urteile je Form in der Sammlung `urteil_formen` (Schlüssel = Form).
#   python Tools/build_bauteile_sichtung.py formen   -> J:/Lager/AshLager_Environment/Saved/bauteile_formen.json (liest Tools/sichtung_bauteile_bilder.py)
#   python Tools/build_bauteile_sichtung.py seite    -> docs/tests/seiten/bauteile-sichtung.html (Fotos bt_<nr>.png)
import base64
import html
import io
import json
import os
import re
import sys

INDEX = "J:/Lager/AshLager_Environment/Saved/ressourcen_bauteile.json"
FORMEN = "J:/Lager/AshLager_Environment/Saved/bauteile_formen.json"
FOTOS = "J:/Lager/AshLager_Environment/Saved/Screenshots/WindowsEditor"
ZIEL = "G:/Game/docs/tests/seiten/bauteile-sichtung.html"
STUFEN = ["Holz", "Primitiv", "Stein"]   # Vorrang fürs Bild
DEUTSCH = [(r"Stairs ?Railings", "Treppengeländer"), (r"Roof ?Corner", "Dachecke"), (r"Roof ?End", "Dachende"), (r"Roof ?Overhang", "Dachüberstand"),
           (r"Wall ?Window", "Fensterwand"), (r"Fence ?Foundations?", "Zaunfundament"), (r"Thatch ?Clump", "Strohbüschel"), (r"Doorway", "Türrahmen"),
           (r"Foundation", "Fundament"), (r"Ceiling", "Decke"), (r"Border", "Randleiste"), (r"Pillar", "Pfeiler"), (r"Railings", "Geländer"),
           (r"Ramp", "Rampe"), (r"Stairs", "Treppe"), (r"Roof", "Dach"), (r"Wall", "Wand"), (r"Window", "Fenster"), (r"Door", "Tür"),
           (r"\bLarge\b", "groß"), (r"\bDouble\b", "doppelt"), (r"\bHalf\b", "halb"), (r"\bLong\b", "lang"), (r"\bTri\b", "Dreieck"),
           (r"\bInv\b", "umgekehrt"), (r"\bArc\b", "Bogen"), (r"\bIn\b", "innen"), (r"\bOut\b", "außen"), (r"\bL\b", "links"), (r"\bR\b", "rechts"),
           (r"\b[vV]2\b", "V2"), (r"\b0(\d)\b", r"\1")]


def rest(name):
    return re.sub(r"^SM_((Primitive|Wood|Stone)_?)?", "", name)   # Stein: auch SM_StoneRamp_*, SM_Wall_Tri_*, SM_Reinforced_*


def form(name):   # Stein-Tür/-Fenster heißen „Reinforced“, sind aber dieselbe Form; FenceFoundations (Holz) = FenceFoundation
    return re.sub(r"[_ ]", "", rest(name).replace("Reinforced_", "")).lower().replace("foundations", "foundation")


def deutsch(name):
    s = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", rest(name).replace("Reinforced_", "")).replace("_", " ")   # WallWindowLarge -> Wall Window Large
    for a, b in DEUTSCH:
        s = re.sub(a, b, s)
    return s


def formen():
    teile = json.load(open(INDEX, encoding="utf-8"))
    f = {}
    for t in teile:
        f.setdefault(form(t["name"]), {})[t["pack"].split(": ")[1]] = t
    aus = []
    for key, je in f.items():
        st = next(s for s in STUFEN if s in je)
        t = je[st]
        aus.append({"form": key, "nr": t["nr"], "name": t["name"], "deutsch": deutsch(je[st]["name"]), "bild_stufe": st,
                    "stufen": {s: {"nr": je[s]["nr"], "name": je[s]["name"]} for s in ("Primitiv", "Holz", "Stein") if s in je},
                    "breite_cm": t["breite_cm"], "hoehe_cm": t["hoehe_cm"], "dreiecke": t["dreiecke"]})
    aus.sort(key=lambda e: (STUFEN.index(e["bild_stufe"]), e["deutsch"]))
    json.dump(aus, open(FORMEN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(aus), "Formen aus", len(teile), "Teilen; Bild aus", {s: sum(e["bild_stufe"] == s for e in aus) for s in STUFEN})


def uri(p, breite, ausschnitt=0.75, q=72):
    from PIL import Image
    if not os.path.exists(p):
        return ""
    im = Image.open(p).convert("RGB")
    w, h = im.size
    b = int(w * ausschnitt)
    im = im.crop(((w - b) // 2, 0, (w + b) // 2, h)).resize((breite, int(h * breite / b)))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def seite():   # Aussehen wie die Kleidungs-Sichtung (Tools/build_kleidung_lager_sichtung.py), Urteile in `urteil_formen`
    formen_ = json.load(open(FORMEN, encoding="utf-8"))
    fehlend, gruppen = [], [("Holz", "Holz", "Alle Formen der Holz-Stufe. Die meisten gibt es genauso bei Primitiv und Stein."),
                            ("Primitiv", "Nur bei Primitiv", "Formen, die Holz nicht hat: zweite Fassungen „V2“, Stroh-Büschel, Randleiste, einfaches Fenster."),
                            ("Stein", "Nur bei Stein", "Formen, die Holz und Primitiv nicht haben.")]
    teile = []
    for st, titel, text in gruppen:
        gx = [e for e in formen_ if e["bild_stufe"] == st]
        teile.append(f'<section class="paket" id="{st}"><h2>{titel} <span class="anz">{len(gx)} Formen</span></h2><p class="erkl">{text}</p><div class="raster">')
        for e in gx:
            p = f"{FOTOS}/bt_{e['nr']:03d}.png"
            bild = uri(p, 320)
            if not bild:
                fehlend.append(p)
            chips = "".join(f'<span class="chip{"" if s in e["stufen"] else " aus"}" title="{s}: {html.escape(e["stufen"][s]["name"]) if s in e["stufen"] else "gibt es nicht"}">{s}</span>'
                            for s in ("Primitiv", "Holz", "Stein"))
            teile.append(f'''<article class="teil" id="f-{e["form"]}">
  <figure>{f'<img src="{bild}" alt="{html.escape(e["deutsch"])}" loading="lazy">' if bild else '<p class="fehlt">Foto fehlt</p>'}<span class="schild">{e["nr"]}</span></figure>
  <p class="name">{html.escape(e["deutsch"])}</p><p class="orig">{html.escape(e["name"])} · {e["breite_cm"]}×{e["hoehe_cm"]} cm</p><p class="chips">{chips}</p>
  <div class="urteil" data-key="{e["form"]}" data-sammlung="urteil_formen" role="group" aria-label="Urteil {html.escape(e["deutsch"])}">
   <button type="button" data-wert="ja">Ja</button><button type="button" data-wert="vielleicht">Vielleicht</button><button type="button" data-wert="nein">Nein</button>
   <input type="text" id="n-{e["form"]}" placeholder="Notiz" aria-label="Notiz"><span class="stand" aria-live="polite"></span></div></article>''')
        teile.append("</div></section>")
    seite_ = f'''<title>Bauteile House Forge</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Source+Sans+3:wght@400;600&family=IBM+Plex+Mono:wght@500&display=swap">
<style>
/* Layout wie die Lager-Sichtungen: Kopf, Zähler (klebt oben), je Gruppe ein Bildraster, je Form eine Karte mit Urteil. */
:root {{ --bg:#f2efe8; --fg:#29231f; --mute:#6c6157; --karte:#fbf9f4; --rand:#d8cfc1; --schild:#1f4e8c; --schild-fg:#fff; --akzent:#1f4e8c;
  --gut:#2f6b3a; --geht:#8a6a1c; --nein:#8c2f2f; --chip:#e3d9c6; --chipfg:#2a241f;
  --display:"Cormorant Garamond", Georgia, serif; --text:"Source Sans 3", "Segoe UI", system-ui, sans-serif; --mono:"IBM Plex Mono", Consolas, monospace; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#1b1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#252220; --rand:#3d3632; --schild:#6fa0dc; --schild-fg:#0e1a2a; --akzent:#6fa0dc;
  --gut:#7ccf8a; --geht:#e0b85a; --nein:#e07a7a; --chip:#4a443d; --chipfg:#f1e9dd; color-scheme: dark }} }}
:root[data-theme="dark"] {{ --bg:#1b1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#252220; --rand:#3d3632; --schild:#6fa0dc; --schild-fg:#0e1a2a; --akzent:#6fa0dc;
  --gut:#7ccf8a; --geht:#e0b85a; --nein:#e07a7a; --chip:#4a443d; --chipfg:#f1e9dd; color-scheme: dark }}
body {{ background: var(--bg); color: var(--fg); font-family: var(--text); font-size: 15px; line-height: 1.45; padding-block: 0 48px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }}
body::before {{ content: ""; position: fixed; inset: 0 0 auto; height: env(safe-area-inset-top, 0px); z-index: 10; background: var(--bg); }}
main {{ max-width: 1280px; margin: 0 auto; display: grid; gap: 22px; padding-top: 22px; }}
h1 {{ font-family: var(--display); font-weight: 600; font-size: clamp(30px, 4vw, 44px); margin: 0; text-wrap: balance; }}
h2 {{ font-family: var(--display); font-weight: 600; font-size: 28px; margin: 6px 0 0; text-wrap: balance; }}
.vorwort {{ max-width: 72ch; color: var(--mute); display: grid; gap: 6px; }} .vorwort p, .erkl {{ margin: 0; }} .erkl {{ color: var(--mute); max-width: 72ch; }}
.anz {{ font-family: var(--mono); font-size: .8em; color: var(--mute); font-variant-numeric: tabular-nums; }}
.leiste {{ position: sticky; top: env(safe-area-inset-top, 0px); z-index: 5; background: var(--bg); padding-block: 10px; border-bottom: 1px solid var(--rand); display: flex; flex-wrap: wrap; gap: 6px 16px; align-items: center; }}
.leiste a {{ color: var(--akzent); }}
.paket {{ display: grid; gap: 10px; }}
.raster {{ display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); }}
.teil {{ background: var(--karte); border: 1px solid var(--rand); border-radius: 6px; padding: 6px; display: grid; gap: 5px; align-content: start; min-width: 0; }}
.teil figure {{ margin: 0; position: relative; }}
.teil img {{ width: 100%; height: auto; border-radius: 4px; display: block; background: #6d8fb5; }}
.teil .name {{ margin: 0; font-size: 14px; font-weight: 600; overflow-wrap: anywhere; }}
.orig {{ margin: 0; font-family: var(--mono); font-size: 11px; color: var(--mute); overflow-wrap: anywhere; }}
.schild {{ position: absolute; left: 4px; top: 4px; background: var(--schild); color: var(--schild-fg); font-family: var(--mono); font-size: 12px; padding: 1px 6px; border-radius: 3px; font-variant-numeric: tabular-nums; }}
.chips {{ margin: 0; display: flex; flex-wrap: wrap; gap: 4px; }}
.chip {{ font-size: 11px; padding: 1px 6px; border-radius: 10px; background: var(--chip); color: var(--chipfg); }}
.chip.aus {{ background: transparent; color: var(--mute); text-decoration: line-through; border: 1px dashed var(--rand); }}
.urteil {{ display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }}
.urteil button {{ font: inherit; font-size: 12px; padding: 2px 8px; border-radius: 4px; border: 1px solid var(--rand); background: transparent; color: var(--fg); cursor: pointer; }}
.urteil button[data-wert="ja"].an {{ background: var(--gut); border-color: var(--gut); color: var(--bg); }}
.urteil button[data-wert="vielleicht"].an {{ background: var(--geht); border-color: var(--geht); color: var(--bg); }}
.urteil button[data-wert="nein"].an {{ background: var(--nein); border-color: var(--nein); color: var(--bg); }}
.urteil input {{ font: inherit; font-size: 12px; flex: 1 1 100px; min-width: 0; padding: 2px 6px; border: 1px solid var(--rand); border-radius: 4px; background: var(--bg); color: var(--fg); }}
button:focus-visible, input:focus-visible, a:focus-visible {{ outline: 2px solid var(--akzent); outline-offset: 2px; }}
.stand {{ font-size: 11px; color: var(--mute); }} .fehlt {{ color: var(--nein); font-size: 12px; }}
@media (max-width: 560px) {{ .raster {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
</style>
<main>
  <h1>Bauteile House Forge</h1>
  <div class="vorwort">
    <p>Karte <b>L_Sichtung_14_Bauteile</b> im Lager: alle {sum(len(e["stufen"]) for e in formen_)} Teile der Stufen Primitiv, Holz und Stein (Reihen in dieser Reihenfolge, blaue Nummern). Hier steht jede <b>Form</b> nur einmal, {len(formen_)} Formen. Das Bild zeigt die Holz-Fassung, sonst die Stufe, die die Form hat.</p>
    <p>Ein Urteil gilt für die Form in allen Stufen, in denen es sie gibt (Kästchen unter dem Namen; durchgestrichen = gibt es dort nicht). „Ja“ heißt: wird ein Bauteil-Gegenstand, an der Werkbank herzustellen.</p>
  </div>
  <div class="leiste"><a href="#Holz">Holz</a><a href="#Primitiv">Nur Primitiv</a><a href="#Stein">Nur Stein</a><span class="anz" id="zahl" aria-live="polite"></span></div>
  {"".join(teile)}
</main>
<script>
(async () => {{
  const gruppen = [...document.querySelectorAll(".urteil")];
  const zahl = document.getElementById("zahl");
  const zaehle = () => {{ const n = gruppen.filter(g => g.querySelector("button.an")).length; zahl.textContent = n + " von " + gruppen.length + " beurteilt"; }};
  zaehle();
  const db = await (window.claude && window.claude.use ? window.claude.use("db") : Promise.resolve(null));
  if (!db) {{ gruppen.forEach(g => g.querySelector(".stand").textContent = "Speicher nicht verfügbar"); return; }}
  const vorhanden = {{}};
  try {{ const snap = await db.collection("urteil_formen").limit(1000).get(); for (const doc of snap.docs) if (doc.exists) vorhanden[doc.id] = doc.data(); }} catch (e) {{ }}
  for (const g of gruppen) {{
    const pfad = "urteil_formen/" + g.dataset.key, stand = g.querySelector(".stand"), notiz = g.querySelector("input");
    const knoepfe = [...g.querySelectorAll("button[data-wert]")];
    let aktuell = vorhanden[g.dataset.key] || null;
    const zeige = (d) => {{ knoepfe.forEach(b => b.classList.toggle("an", !!d && d.wert === b.dataset.wert)); if (d && typeof d.notiz === "string" && document.activeElement !== notiz) notiz.value = d.notiz; zaehle(); }};
    if (aktuell) {{ zeige(aktuell); stand.textContent = "gespeichert"; }}
    const speichern = async (wert) => {{
      const d = {{ wert: wert ?? (aktuell && aktuell.wert) ?? null, notiz: notiz.value, form: g.dataset.key, zeit: new Date().toISOString() }};
      stand.textContent = "speichert …";
      try {{ await db.doc(pfad).set(d); aktuell = d; zeige(d); stand.textContent = "gespeichert"; }}
      catch (e) {{ stand.textContent = e && e.code === "invalid_argument" ? "kein Schreibrecht" : "Fehler beim Speichern"; }}
    }};
    knoepfe.forEach(b => b.addEventListener("click", () => speichern(b.dataset.wert)));
    let t; notiz.addEventListener("input", () => {{ clearTimeout(t); t = setTimeout(() => speichern(null), 900); }});
  }}
}})();
</script>
'''
    open(ZIEL, "w", encoding="utf-8").write(seite_)
    print("geschrieben", ZIEL, len(formen_), "Formen,", round(os.path.getsize(ZIEL) / 1e6, 2), "MB; fehlende Fotos:", len(fehlend))


if __name__ == "__main__":
    {"formen": formen, "seite": seite}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print("formen | seite"))()
