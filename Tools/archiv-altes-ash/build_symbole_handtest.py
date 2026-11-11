# Prüfseite Symbol-Tausch (01.11.): alle neuen Symbole mit Urteils-Knöpfen. Schreibt eine HTML-Datei für das Artifact-Werkzeug.
# Aufruf: python Tools/build_symbole_handtest.py <ziel.html>
import base64
import csv
import html
import io
import re
import sys

from PIL import Image

csv.field_size_limit(10**8)
src = open("G:/Game/Tools/symbole_esrpg.py", encoding="utf-8").read()
zeilen = re.findall(r'"((?:Ash|Component|Usable)_[A-Za-z_]+)": ', src) + ["Ash_PlantString", "Ash_Sinew", "Ash_Feather", "Ash_Bedroll", "Ash_Cloth_Rogue_BodyB", "Ash_Cloth_Civil_Body"]
HINWEIS = "Noch ohne eigenes Symbol, weil der Gegenstand selbst noch ein ESRPG-Modell ist: Holzkeule, Riesenkeule, Knochenhammer, Knochen-Stangenwaffe, Seilschuhe, Seilhandschuhe, Seilhose, Holzhut, einfaches Türschloss, Tisch, Hocker, Hühner- und Schweinestall, fünf alte Zäune, Schlammhaufen."
if len(sys.argv) > 2:   # 02.11.: zweite Runde, nur die genannten Zeilen (Datei mit Zeilen, kommagetrennt) und ein eigener Hinweis
    zeilen = open(sys.argv[2], encoding="utf-8").read().strip().split(",")
    HINWEIS = sys.argv[3]
namen = {}
for r in csv.DictReader(open("G:/Game/Tools/ash_tables/DT_Items.csv", encoding="utf-8-sig", errors="replace")):
    m = re.search(r'"([^"]*)"\)\s*$', r["Name"])
    namen[r["---"]] = m.group(1) if m else r["---"]
GRUPPEN = [("Holz, Stein, Erde", ("Wood", "Stick", "Plank", "Clay", "Flint", "Coal", "Sand", "Resin", "Jar", "Glass", "Jug")), ("Pflanzen und Pilze", ("Herb", "Berries", "Mushroom", "Flax", "Hemp", "Fiber", "Straw")),
           ("Stoff, Tier, Schrift", ("Linen", "Bandage", "Wool", "Leather", "Fur", "String", "Sinew", "Bone", "Feather", "knowledge")), ("Bauten und Kleidung", ("Build", "Bedroll", "Cloth"))]
karten = {g: [] for g, _ in GRUPPEN}
for z in dict.fromkeys(zeilen):
    if z not in namen:
        continue
    g = "Bauten und Kleidung" if "Cloth" in z else next(g for g, k in GRUPPEN if any(x in z for x in k))
    b = io.BytesIO()
    Image.open(f"G:/Game/Ash/Saved/Icons/T_AshIcon_{z}.png").convert("RGBA").resize((128, 128)).save(b, "WEBP", quality=85)
    karten[g].append(f'<article data-z="{z}"><img alt="" width="128" height="128" src="data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}"><h3>{html.escape(namen[z])}</h3><code>{z}</code><div class="k"><button id="{z}-passt" data-u="passt">passt</button><button id="{z}-falsch" data-u="falsch">falsch</button><button id="{z}-spaeter" data-u="später">später</button></div><input id="{z}-n" placeholder="Notiz" aria-label="Notiz zu {html.escape(namen[z])}"></article>')
abschnitte = "".join(f"<h2>{g} <small>{len(v)}</small></h2><div class=\"gitter\">{''.join(v)}</div>" for g, v in karten.items())
seite = """<title>Symbol-Tausch Prüfung</title><meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya+Sans:wght@400;700&family=Alegreya+SC:wght@700&display=swap">
<style>
/* Aufbau: dunkler Grund wie das Inventar, damit die Symbole so wirken wie im Spiel */
:root{color-scheme:dark;--grund:#1b1815;--platz:#2a2520;--linie:#463d33;--text:#ece4d6;--matt:#a89b88;--gold:#d39b45;--gut:#6fae62;--schlecht:#d3604c;--titel:"Alegreya SC",Georgia,serif;--satz:"Alegreya Sans",system-ui,sans-serif}
body{background:var(--grund);color:var(--text);font:16px/1.45 var(--satz);padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:24px 48px}
main{max-width:1100px;margin:auto;display:grid;gap:18px}h1,h2{font-family:var(--titel);margin:0;text-wrap:balance}h1{font-size:2rem;color:var(--gold)}h2{font-size:1.3rem;margin-top:14px}small{color:var(--matt);font:400 .9rem var(--satz)}p{margin:0;max-width:68ch}
.gitter{display:grid;grid-template-columns:repeat(auto-fill,minmax(165px,1fr));gap:12px}article{background:var(--platz);border:1px solid var(--linie);padding:10px;display:grid;gap:6px;min-width:0}article img{margin:auto;display:block}h3{margin:0;font-size:1rem}code{font-size:.72rem;color:var(--matt);overflow-wrap:anywhere}
.k{display:flex;gap:4px;flex-wrap:wrap}button{flex:1;font:inherit;font-size:.85rem;background:transparent;color:var(--text);border:1px solid var(--linie);padding:4px 2px;cursor:pointer}button:focus-visible,input:focus-visible{outline:2px solid var(--gold)}button.an[data-u=passt]{background:var(--gut);color:#10140e}button.an[data-u=falsch]{background:var(--schlecht);color:#1b0d0a}button.an[data-u="später"]{background:var(--gold);color:#1c1408}
input{font:inherit;font-size:.85rem;background:var(--grund);color:var(--text);border:1px solid var(--linie);padding:4px;width:100%;box-sizing:border-box}.so{border-left:3px solid var(--gold);padding-left:12px}#stand{color:var(--matt)}
</style><main><h1>Symbol-Tausch</h1>
<p class="so"><b>So geht's:</b> Auf L_AshTests_V2 Kisten und Werkbank öffnen und die Gegenstände dort ansehen. Hier je Symbol urteilen. <b>Erwartet:</b> Jedes Symbol zeigt erkennbar den Gegenstand und hat Farbe. Fällt dir ein farbloses Symbol auf, das hier nicht steht, schreib seinen Namen ins Feld unten.</p>
<p>""" + HINWEIS + """</p>
<p id="stand">Urteile werden geladen.</p>""" + abschnitte + """<h2>Sonst noch farblos?</h2><input id="sonst" placeholder="Name des Gegenstands und wo du ihn gesehen hast" aria-label="Weitere farblose Symbole"></main>
<script>
(async()=>{const st=document.getElementById("stand");const db=window.claude&&claude.use?await claude.use("db"):null;
if(!db){st.textContent="Speichern geht in dieser Ansicht nicht. Bitte im Chat antworten.";return}
const col=db.collection("bewertung"),daten={};
const male=()=>{document.querySelectorAll("article").forEach(a=>{const d=daten[a.dataset.z]||{};a.querySelectorAll("button").forEach(b=>b.classList.toggle("an",b.dataset.u===d.urteil));const n=a.querySelector("input");if(document.activeElement!==n)n.value=d.notiz||""});const s=document.getElementById("sonst");if(document.activeElement!==s)s.value=(daten._sonst||{}).notiz||"";const n=Object.values(daten).filter(d=>d.urteil).length;st.textContent=n+" von "+document.querySelectorAll("article").length+" beurteilt."};
const sichern=async(z,f)=>{daten[z]={...(daten[z]||{}),...f};male();try{await col.doc(z).set(daten[z])}catch(e){st.textContent="Nicht gespeichert: "+(e.message||e)}};
col.onSnapshot(s=>{s.docs.forEach(d=>daten[d.id]=d.data());male()},e=>st.textContent="Laden fehlgeschlagen: "+(e.message||e));
document.addEventListener("click",e=>{const b=e.target.closest("button");if(b)sichern(b.closest("article").dataset.z,{urteil:b.dataset.u})});
document.addEventListener("change",e=>{const a=e.target.closest("article");if(a)sichern(a.dataset.z,{notiz:e.target.value});else if(e.target.id==="sonst")sichern("_sonst",{notiz:e.target.value})});})();
</script>"""
open(sys.argv[1], "w", encoding="utf-8").write(seite)
print(sum(len(v) for v in karten.values()), "Symbole,", len(seite) // 1024, "KB")
