# Baut die Entscheidungsseite zum Fab-Oktober-Sale 2026 (bis 17.10. 23:00) aus Tools/rohstoffe/fab_sale_kandidaten_2026-10-14.json.
# Aufruf: python Tools/rohstoffe/fab_sale_seite.py  -> docs/tests/seiten/fab-sale-2026-10.html
# (Bilder als data-URIs, S7evens Urteile in der Seiten-Datenbank "fab_sale")
import json, html
C = json.load(open("G:/Game/Tools/rohstoffe/fab_sale_kandidaten_2026-10-14.json", encoding="utf-8"))
# S7even 14.10.: nur seine Urteile ja/vielleicht bleiben auf der Seite (Urteile aus der Seiten-Datenbank, gesichert in fab_sale_urteile_2026-10-14.json)
import os
_u = "G:/Game/Tools/rohstoffe/fab_sale_urteile_2026-10-14.json"
if os.path.exists(_u):
    _keep = {k for k, v in json.load(open(_u, encoding="utf-8")).items() if v in ("ja", "vielleicht")}
    C = [c for c in C if c["uid"] in _keep]
# Empfehlung je Angebot: (Gruppe, Urteil, Grund). Urteile: kaufen / ueberlegen / nein
R = {
 "12783d2f": ("Animationen Kampf", "kaufen", "178 Mocap-Animationen Einhand-Schwert (Kubold, Mannequin, umrechnen): Bewegung, Angriffe, Treffer, Blocks, Rollen – bodenständig, passt zum Crimson-Stil; 50 %."),
 "ca8abf87": ("Animationen Kampf", "ueberlegen", "203 Mocap-Animationen Zweihänder (Kubold). Zweihänder ist nicht im Slice, aber zum halben Preis ein Vorrat fürs Kampfgefühl."),
 "fb5752ea": ("Animationen Kampf", "nein", "Schwert + Schild – Schild kommt erst nach dem Slice (Entscheidung 01.10.)."),
 "188e48e2": ("Animationen Kampf", "ueberlegen", "640 Animationen (UE4/UE5-Manny), eher Action-Stil. Nur falls Kubold nicht reicht; erst Videos ansehen."),
 "61664352": ("Animationen Kampf", "nein", "Bacengdu-Bündel ist Anime-Action-Stil – passt nicht zu bodenständigem Kampf."),
 "2c4846f7": ("Animationen Kampf", "ueberlegen", "Billig (5 €), Schwert-Angriffe für Gegner; Stil erst im Video prüfen."),
 "884879df": ("Animationen Kampf", "ueberlegen", "411 HD-Mocap-Animationen Nahkampf (Rapa Motion), teuer aber Mocap-Qualität; Vergleich mit Kubold."),
 "8fe18c2e": ("Animationen Kampf", "ueberlegen", "Hinrichtungen Vol. 1+2 – wir haben Hinrichtungen, mehr Varianten später; nicht dringend."),
 "2aba8225": ("Werkzeuge Animation", "kaufen", "Wurzelbewegung reparieren/bereinigen für jedes Skelett – genau unser Umrechnungs-Problem (Root Lock, Wurzelweg)."),
 "73fc9f34": ("Werkzeuge Animation", "kaufen", "Animationen spiegeln, blenden, umkehren, kürzen im Editor – spart Blender-Umwege für links/rechts-Varianten."),
 "d3f8d256": ("Werkzeuge Animation", "nein", "IK-Plugin; Fuß-IK hat Unreal selbst, MetaHuman-Rig ebenfalls – kein Bedarf jetzt."),
 "7f881534": ("Werkzeuge Animation", "nein", "Fertiges Bewegungssystem – wir bauen die Bewegung bewusst selbst (Entscheidung 12.10.)."),
 "2b0a8d52": ("Werkzeuge Animation", "ueberlegen", "Replizierter Ragdoll (Hyper) für Tod/Niederschlag; billig. Prüfen, ob Hyper Combat v4 das schon mitbringt."),
 "d0d5294f": ("Tiere", "kaufen", "Realistischer Bär mit Animationen (Bewertung 5,0) – Tier für den Wald nach Wolf; ROG-Reihe hat auch Wolf/Hirsch."),
 "d2c4b03a": ("Tiere", "nein", "Hirsch, Bär, Wolf, Wildschwein hochwertig, aber 400 $ – zu teuer, einzeln aus der ROG-Reihe günstiger."),
 "0641220a": ("Menschen", "nein", "Eigenes Skelett und Rüstungsstil – unsere Menschen sind MetaHumans (ein Skelett für alle)."),
 "1e3c3938": ("Menschen", "nein", "Wie Gothic Knight: eigenes Skelett, Wikinger-Stil; Banditen bleiben MetaHuman-Figuren."),
 "678e3373": ("Kleidung MetaHuman", "kaufen", "Mittelalter-Lederrüstung als MetaHuman-Creator-Kleidungsstück (5.6+), passt sich jeder Körperform an; 13 $."),
 "56eef7a6": ("Kleidung MetaHuman", "kaufen", "Mittelalter-Kleidung MetaHuman-Creator (5.6+), größenanpassend, Farben einstellbar; 15 $."),
 "60117802": ("Kleidung MetaHuman", "kaufen", "Mittelalter-Outfit MetaHuman-Creator (5.6), größenanpassend; 15 $ – dritter Kleidungssatz für Dorfbewohner."),
 "3a0f7a42": ("Kleidung MetaHuman", "ueberlegen", "4 Kleidungsstücke (3 Wämser, Hose+Stiefel) MetaHuman 5.6+, 35 $ – wenn die drei billigen gefallen."),
 "5a8910da": ("Kleidung MetaHuman", "ueberlegen", "5 Tuniken, fest geriggt (nicht größenanpassend) – nur für feste Körperform."),
 "efbd4e69": ("Kleidung MetaHuman", "ueberlegen", "3 Tuniken, 2 Hosen, 2 Stiefel, fest geriggt – wie Vol. 03."),
 "63d0ef4e": ("Kleidung MetaHuman", "nein", "Weibliche Kriegerrüstung, fest geriggt, eher Fantasy-Stil."),
 "ef230525": ("Kleidung MetaHuman", "nein", "Doppelt zu Rigged Medieval Cloth Vol 03."),
 "66cd9fcd": ("Waffen", "kaufen", "62 Waffen inkl. Schilde und Scheiden (!), PBR, 35 $ – Scheiden brauchen wir für die Halterungen."),
 "4f709039": ("Waffen", "kaufen", "4 Schwerter, 2 Speere, 3 Messer, 3 Äxte, 2 Schilde, Baukasten-Blueprints; 20 $ – Speer und Messer fehlen uns realistisch."),
 "c7a393b0": ("Waffen", "ueberlegen", "33 AAA-Waffen (Schwerter bis Zweihänder, Äxte, Hämmer), 80 $ – Qualität hoch, aber Überschneidung mit dem 62er-Paket."),
 "8f5ae980": ("Waffen", "nein", "Fantasy-Baukastenschwert – Stil zu fantastisch."),
 "c7445daa": ("Waffen", "nein", "Dark-Fantasy-Stil."),
 "2a3db50d": ("Waffen", "nein", "Dark-Fantasy-Stil."),
 "edde3af4": ("Natur", "kaufen", "Fotogrammetrie-Felsbrocken, Nanite, 10 $ – Felsen für Steinbruch/Kupfer-Stufe und Tal."),
 "9bbac150": ("Natur", "ueberlegen", "Zerbrochene und verbrannte Bäume (Nanite, 5.6 neu gemacht) – passt zum Thema Asche; fürs Tal am Schluss."),
 "d15411fb": ("Natur", "ueberlegen", "Efeu-Meshes 4K für Ruinen und Mauern; billig."),
 "e95d2332": ("Natur", "nein", "Bäume mit Jahreszeiten, älteres Paket – Brushify/Megascans-Bäume reichen."),
 "2bf31eac": ("Natur", "nein", "Nur Blätter-Texturen."),
 "d467510a": ("Natur", "nein", "Prozeduraler Wald – Tal kommt am Schluss komplett neu, dann entscheiden."),
 "3cdb09b5": ("Rohstoffe", "kaufen", "Erze und Kristalle als Bergbau-Paket, anpassbar – Kupfer-/Eisenerz-Stufe braucht genau das; 10 $."),
 "02ff3795": ("Rohstoffe", "kaufen", "Realistisches Fleisch in Formen + Blut-Decal, 4K – Beute von Tieren, Kochen; 10 $."),
 "ce376e6c": ("Rohstoffe", "nein", "Stylized."),
 "2dd237d8": ("Rohstoffe", "nein", "Moderne Rucksäcke."),
 "858e8829": ("Rohstoffe", "nein", "Modern/postapokalyptisch."),
 "1b97cf8b": ("Rohstoffe", "nein", "Modern."),
 "02fe849e": ("Gebäude", "ueberlegen", "Gescanntes slawisches Mittelalterdorf (Scans Factory, 5,0) – sehr bodenständig, 130 $; erst wenn das Tal neu gebaut wird."),
 "e49a4e1a": ("Gebäude", "ueberlegen", "Mittelalter-Dorf-Megapack (Meshingun), 180 $ – gute Qualität, große Überschneidung mit vorhandenen Dörfern."),
 "4cd36577": ("Gebäude", "ueberlegen", "Modulare Burg/Häuser, 50 $ – Burg könnte ein Ort fürs Tal sein."),
 "de76652a": ("Gebäude", "nein", "Dorfhäuser mit Innenräumen – wir haben vier Dorf-Pakete."),
 "dc586f34": ("Gebäude", "nein", "Malerischer Stil (Mana Station)."),
 "4d3fbd2d": ("Gebäude", "ueberlegen", "Optimierte Holzbrücken (HISM) – Fluss im Tal braucht Brücken; 30 $."),
 "18786c79": ("Ton", "kaufen", "186 Schwert-Geräusche – Kampf-Wumms-Plan braucht Treffer-/Schwung-Töne; 10 $."),
 "8288f4c3": ("Ton", "kaufen", "150 Kampf-Geräusche (Treffer, Blocks, Pfeile) – für Wumms und Bogen; 15 $."),
 "9b44e8f1": ("Ton", "kaufen", "345 Überlebens-Geräusche (Sammeln, Bauen, Feuer, Essen) – Crafting-/Bau-Töne fehlen uns; 15 $."),
 "f5696d85": ("Ton", "ueberlegen", "545 Natur-/Umgebungsgeräusche – Wald-Atmosphäre; prüfen gegen vorhandene Ambience."),
 "be6996d3": ("Ton", "ueberlegen", "Mittelalter-Geräusche (Türen, Werkstatt, Markt) – für Dorf später."),
 "4878aa16": ("Ton", "ueberlegen", "Barbaren-Stimmen (Grunzen, Rufe) für Banditen – alte Marketplace-Lizenz, Stil prüfen."),
 "8c4c052f": ("Ton", "nein", "Wir besitzen vier Schritt-Systeme."),
 "cb01de76": ("Ton", "nein", "Schritte doppelt."),
 "c7651a0f": ("Ton", "nein", "Herbst-Bündel (Türen, Keramik) – zu speziell."),
 "6a406962": ("Ton", "nein", "Besitzen wir bereits (Dark Fantasy Music)."),
 "24a27610": ("Ton", "nein", "Elf Musikpakete vorhanden."),
 "d6cce54e": ("Effekte", "kaufen", "111 Blut-Effekte (Niagara, Parameter offen) – Treffer-Wumms; 25 $."),
 "f6bf529f": ("Effekte", "kaufen", "Schlag- und Treffer-Effekte mit Tönen, gut optimiert, 12 $ – Einstieg für den Kampf-Wumms-Plan."),
 "9d886fdb": ("Effekte", "ueberlegen", "Schlag-/Treffer-Effekte (SoftTofu, Parieren, Stich) – falls das 12-$-Paket nicht reicht."),
 "38d114c4": ("Effekte", "nein", "Blut doppelt."),
 "edddcd05": ("Effekte", "nein", "Wetter kommt ganz am Schluss (Entscheidung 07.10.)."),
}
LABEL = {"kaufen": "kaufen", "ueberlegen": "überlegen", "nein": "nein"}
ORDER = ["Animationen Kampf", "Werkzeuge Animation", "Kleidung MetaHuman", "Waffen", "Tiere", "Menschen", "Rohstoffe", "Natur", "Gebäude", "Ton", "Effekte", "Sonst"]
cards = {g: [] for g in ORDER}
summe = {"kaufen": 0.0, "ueberlegen": 0.0}
for c in C:
    g, u, grund = R.get(c["uid"][:8], ("Sonst", "ueberlegen", ""))
    pt = c.get("pt") or {}
    now = pt.get("discountedPrice") or pt.get("price") or 0
    was = pt.get("price") or 0
    if u in summe:
        summe[u] += now or 0
    cards.setdefault(g, []).append((u, c, grund, now, was))


def card(u, c, grund, now, was):
    disc = c.get("disc") or 0
    return (f'<article class="k {u}" data-uid="{c["uid"]}">'
            f'<img src="{c.get("thumb_b64", "")}" alt="">'
            f'<div class="t"><a href="https://www.fab.com/listings/{c["uid"]}" target="_blank" rel="noopener">{html.escape(c["title"])}</a>'
            f'<span class="s">{html.escape(c.get("seller") or "")}</span></div>'
            f'<div class="p"><b>{now:.2f} €</b> <s>{was:.2f} €</s> <em>−{disc:.0f} %</em> · {c.get("rating") or "–"} ★ ({c.get("reviews") or 0})</div>'
            f'<div class="u u-{u}">Claude: {LABEL[u]}</div><p class="g">{html.escape(grund)}</p>'
            f'<div class="v"><button data-v="ja">ja</button><button data-v="vielleicht">vielleicht</button><button data-v="nein">nein</button><span class="st"></span></div>'
            f'</article>')


RANK = {"kaufen": 0, "ueberlegen": 1, "nein": 2}
secs = ""
for g in ORDER:
    if not cards.get(g):
        continue
    inner = "".join(card(*x) for x in sorted(cards[g], key=lambda x: RANK[x[0]]))
    secs += f'<section><h2>{html.escape(g)} <small>{len(cards[g])}</small></h2><div class="grid">{inner}</div></section>'

CSS = """
:root{--bg:#f6f3ee;--fg:#1e1a16;--mut:#6b6259;--card:#fff;--line:#ded7cd;--ok:#2d7a3a;--mid:#b07a12;--no:#9b2d2d;--acc:#7a4b1f}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#1b1815;--fg:#ece5dc;--mut:#a89d90;--card:#262119;--line:#3a332b;--ok:#6fcf7f;--mid:#e0a93a;--no:#e07070;--acc:#d9a56a;color-scheme:dark}}
:root[data-theme=dark]{--bg:#1b1815;--fg:#ece5dc;--mut:#a89d90;--card:#262119;--line:#3a332b;--ok:#6fcf7f;--mid:#e0a93a;--no:#e07070;--acc:#d9a56a;color-scheme:dark}
body{background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif;margin:0;padding-block:20px;padding-inline:16px}
h1{font-size:1.5rem;margin:0 0 4px;text-wrap:balance} h2{font-size:1.15rem;margin:28px 0 10px;border-bottom:1px solid var(--line);padding-bottom:4px} h2 small{color:var(--mut);font-weight:400}
.lead{color:var(--mut);max-width:70ch} .sum{display:flex;gap:16px;flex-wrap:wrap;margin:10px 0 0;font-variant-numeric:tabular-nums}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.k{background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden;display:flex;flex-direction:column;min-width:0}
.k img{width:100%;aspect-ratio:16/9;object-fit:cover;max-width:100%;background:#000}
.t{padding:8px 10px 0} .t a{color:var(--fg);font-weight:600;text-decoration:none} .t .s{display:block;color:var(--mut);font-size:.85rem}
.p{padding:4px 10px;font-variant-numeric:tabular-nums} .p s{color:var(--mut);margin-left:4px} .p em{color:var(--acc);font-style:normal;margin-left:4px}
.u{padding:0 10px;font-size:.8rem;letter-spacing:.04em;text-transform:uppercase;font-weight:700} .u-kaufen{color:var(--ok)} .u-ueberlegen{color:var(--mid)} .u-nein{color:var(--no)}
.g{padding:2px 10px 8px;margin:0;color:var(--mut);font-size:.9rem;flex:1}
.v{display:flex;gap:6px;padding:8px 10px;border-top:1px solid var(--line);align-items:center} .v button{border:1px solid var(--line);background:transparent;color:var(--fg);border-radius:6px;padding:4px 10px;cursor:pointer}
.v button.on[data-v=ja]{background:var(--ok);color:#fff} .v button.on[data-v=vielleicht]{background:var(--mid);color:#fff} .v button.on[data-v=nein]{background:var(--no);color:#fff} .st{color:var(--mut);font-size:.8rem;margin-left:auto}
.k.nein{opacity:.75}
"""
JS = """
(async()=>{
 const prices={}; document.querySelectorAll('.k').forEach(k=>{prices[k.dataset.uid]=parseFloat(k.querySelector('.p b').textContent)});
 const paint=(k,v)=>{k.querySelectorAll('.v button').forEach(b=>b.classList.toggle('on',b.dataset.v===v));};
 const summe=()=>{let s=0;document.querySelectorAll('.k').forEach(k=>{if(k.querySelector('.v button.on[data-v=ja]'))s+=prices[k.dataset.uid]||0});document.querySelector('#dein b').textContent=s.toFixed(0)+' €'};
 let db=null; try{db=await claude.use('db')}catch(e){}
 const col=db?db.collection('fab_sale'):null;
 if(col){try{const snap=await col.get();const rows=snap.docs||snap;rows.forEach(d=>{const k=document.querySelector('.k[data-uid="'+d.id+'"]');if(k){paint(k,d.data().verdict)}});}catch(e){}}
 summe();
 document.querySelectorAll('.v button').forEach(b=>b.addEventListener('click',async()=>{const k=b.closest('.k');paint(k,b.dataset.v);summe();const st=k.querySelector('.st');
  if(!col){st.textContent='nicht gespeichert';return} try{await col.doc(k.dataset.uid).set({verdict:b.dataset.v,title:k.querySelector('.t a').textContent,at:new Date().toISOString()});st.textContent='gespeichert'}catch(e){st.textContent='Fehler'}}));
})();
"""
page = (f"<title>Fab Sale Oktober</title>\n<style>{CSS}</style>\n<h1>Fab Flash-Sale Oktober 2026</h1>\n"
        f'<p class="lead">Bis 17.10. 23:00 Uhr. {len(C)} Kandidaten aus über 14.000 Angeboten, nach unseren Bedürfnissen gesiebt (Stil bodenständig/Crimson Desert, MetaHuman, Kampf-Wumms, Kupfer-Stufe, Halterungen). Preise in Euro inkl. Steuer, Rabatt gegen den niedrigsten Preis der letzten 30 Tage. Was wir schon besitzen, ist abgezogen. Stand 14.10.: nur noch deine Ja- und Vielleicht-Urteile; Nein und Unbewertetes sind raus. Urteile werden gespeichert.</p>\n'
        f'<div class="sum"><span>Claude „kaufen“: <b>{summe["kaufen"]:.0f} €</b></span><span>„überlegen“: <b>{summe["ueberlegen"]:.0f} €</b></span><span id="dein">Dein „ja“: <b>0 €</b></span></div>\n'
        f"{secs}\n<script>{JS}</script>")
open("G:/Game/docs/tests/seiten/fab-sale-2026-10.html", "w", encoding="utf-8").write(page)
print("Seite", len(page) // 1024, "KB; kaufen", round(summe["kaufen"]), "EUR, ueberlegen", round(summe["ueberlegen"]), "EUR")
