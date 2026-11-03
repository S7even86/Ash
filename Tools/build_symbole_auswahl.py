# Auswahlseite Symbole Beeren, Pilze, Harz, Kräuter (01.11.): je Gegenstand das Symbol im Spiel neben dem Entwurf. Schreibt eine HTML-Datei für das Artifact-Werkzeug.
# Aufruf: python Tools/build_symbole_auswahl.py <ordner mit Entwürfen aus blender/symbole_entwuerfe.py> <ziel.html>
import base64
import html
import io
import sys

from PIL import Image

ENTWURF, ZIEL = sys.argv[1:3]
GRUPPEN = [
    ("Beeren", "Im Spiel zeigen alle drei den ganzen Strauch, die Frucht ist kaum zu sehen.", [("Ash_Berries", "Brombeeren"), ("Ash_Berries_Blueberry", "Heidelbeeren"), ("Ash_Berries_Raspberry", "Himbeeren"), ("Ash_Berries_Spoiled", "Faule Beeren")]),
    ("Pilze", "Hier gibt es keinen Entwurf: Die Pilz-Modelle sind gut zu erkennen.", [("Ash_Mushroom_Porcini", "Steinpilz"), ("Ash_Mushroom_Honey", "Hallimasch"), ("Ash_Mushroom_FlyAgaric", "Fliegenpilz"), ("Ash_Mushroom_Spoiled", "Fauler Pilz")]),
    ("Harz", "Laut Einbauplan gibt es kein Harz-Modell, das Symbol zeigt einen umgefärbten Lehmklumpen.", [("Ash_Resin", "Harz")]),
    ("Kräuter", "Schafgarbe und Eisenhut sind klein, daher als Entwurf ein Nahausschnitt des gleichen Bildes. Moos als neues Polster.", [("Ash_Herb_Yarrow", "Schafgarbe"), ("Ash_Herb_Nettle", "Brennnessel"), ("Ash_Herb_Aconite", "Eisenhut"), ("Ash_Herb_Moss", "Moos")]),
]
# Nahausschnitt (links, oben, rechts, unten in Anteilen des Bildes) statt Blender-Entwurf
AUSSCHNITT = {"Ash_Herb_Yarrow": (0.22, 0.05, 0.92, 0.75), "Ash_Herb_Aconite": (0.25, 0.08, 0.85, 0.68)}


def bild(pfad, kasten=None):
    i = Image.open(pfad).convert("RGBA")
    if kasten:
        i = i.crop(tuple(int(k * i.width) for k in kasten))
    b = io.BytesIO()
    i.resize((160, 160)).save(b, "WEBP", quality=85)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def wahl(z, wert, titel, quelle):
    return f'<button class="wahl" data-w="{wert}"><img alt="" width="160" height="160" src="{quelle}"><span>{titel}</span></button>'


def karte(z, name):
    jetzt = f"G:/Game/Ash/Saved/Icons/T_AshIcon_{z}.png"
    teile = [wahl(z, "behalten", "So lassen", bild(jetzt))]
    if z in AUSSCHNITT:
        teile.append(wahl(z, "entwurf", "Nahausschnitt", bild(jetzt, AUSSCHNITT[z])))
    elif "Mushroom" not in z and z != "Ash_Herb_Nettle":
        teile.append(wahl(z, "entwurf", "Entwurf", bild(f"{ENTWURF}/{z}.png")))
    return f'<article data-z="{z}"><h3>{html.escape(name)}</h3><div class="waehle">{"".join(teile)}</div><div class="unten"><button class="anders" data-w="anders">Anderes Modell</button><input placeholder="Notiz, zum Beispiel welches Modell" aria-label="Notiz zu {html.escape(name)}"></div></article>'


abschnitte = "".join(f'<h2>{g}</h2><p>{t}</p><div class="gitter">{"".join(karte(*e) for e in eintraege)}</div>' for g, t, eintraege in GRUPPEN)
seite = """<title>Symbole Auswahl</title><meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya+Sans:wght@400;700&family=Alegreya+SC:wght@700&display=swap">
<style>
/* Dunkler Grund wie das Inventar, damit die Symbole so wirken wie im Spiel */
:root{color-scheme:dark;--grund:#1b1815;--platz:#2a2520;--linie:#463d33;--text:#ece4d6;--matt:#a89b88;--gold:#d39b45;--titel:"Alegreya SC",Georgia,serif;--satz:"Alegreya Sans",system-ui,sans-serif}
body{background:var(--grund);color:var(--text);font:16px/1.45 var(--satz);padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:24px 48px}
main{max-width:1100px;margin:auto;display:grid;gap:14px}h1,h2{font-family:var(--titel);margin:0;text-wrap:balance}h1{font-size:2rem;color:var(--gold)}h2{font-size:1.3rem;margin-top:16px}p{margin:0;max-width:68ch}#stand{color:var(--matt)}
.gitter{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,350px),1fr));gap:12px}article{background:var(--platz);border:1px solid var(--linie);padding:12px;display:grid;gap:8px;min-width:0}h3{margin:0;font-size:1.05rem}
.waehle{display:flex;gap:8px}button{font:inherit;color:var(--text);background:transparent;border:1px solid var(--linie);cursor:pointer}button:focus-visible,input:focus-visible{outline:2px solid var(--gold)}.wahl{flex:0 1 160px;min-width:0;padding:0 0 6px;display:grid;gap:4px;justify-items:center}.wahl img{max-width:100%;height:auto}button.an{border-color:var(--gold);background:#3d3120;box-shadow:inset 0 0 0 1px var(--gold)}
.unten{display:flex;gap:8px;flex-wrap:wrap}.anders{padding:4px 10px}input{flex:1 1 150px;min-width:0;font:inherit;font-size:.9rem;background:var(--grund);color:var(--text);border:1px solid var(--linie);padding:4px}
</style><main><h1>Symbole: Beeren, Pilze, Harz, Kräuter</h1>
<p>Links steht das Symbol, das seit heute im Spiel ist. Daneben der Entwurf, wenn es einen gibt. Tippe je Gegenstand an, was gelten soll. Die Entwürfe sind nur Bilder, im Spiel ändert sich erst etwas nach deiner Wahl.</p>
<p id="stand">Wahl wird geladen.</p>""" + abschnitte + """</main>
<script>
(async()=>{const st=document.getElementById("stand");const db=window.claude&&claude.use?await claude.use("db"):null;
if(!db){st.textContent="Speichern geht in dieser Ansicht nicht. Bitte im Chat antworten.";return}
const col=db.collection("wahl"),daten={};
const male=()=>{document.querySelectorAll("article").forEach(a=>{const d=daten[a.dataset.z]||{};a.querySelectorAll("button").forEach(b=>b.classList.toggle("an",b.dataset.w===d.wahl));const n=a.querySelector("input");if(document.activeElement!==n)n.value=d.notiz||""});const n=Object.values(daten).filter(d=>d.wahl).length;st.textContent=n+" von "+document.querySelectorAll("article").length+" gewählt."};
const sichern=async(z,f)=>{daten[z]={...(daten[z]||{}),...f};male();try{await col.doc(z).set(daten[z])}catch(e){st.textContent="Nicht gespeichert: "+(e.message||e)}};
col.onSnapshot(s=>{s.docs.forEach(d=>daten[d.id]=d.data());male()},e=>st.textContent="Laden fehlgeschlagen: "+(e.message||e));
document.addEventListener("click",e=>{const b=e.target.closest("button");if(b)sichern(b.closest("article").dataset.z,{wahl:b.dataset.w})});
document.addEventListener("change",e=>{const a=e.target.closest("article");if(a)sichern(a.dataset.z,{notiz:e.target.value})});})();
</script>"""
open(ZIEL, "w", encoding="utf-8").write(seite)
print(len(seite) // 1024, "KB")
