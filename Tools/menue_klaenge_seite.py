# Aufruf: python -X utf8 Tools/menue_klaenge_seite.py  (nach Tools/menue_klaenge.py). Schreibt J:/Lager/_Sicherung/AshLager_alt/Hoerprobe/Menue/index.html
# mit eingebettetem Katalog (file:// darf keine JSON-Datei nachladen). Auswahl bleibt im Browser, „Auswahl kopieren“ gibt den Text für den Chat.
import json
Z = "J:/Lager/_Sicherung/AshLager_alt/Hoerprobe/Menue"
kat = json.load(open(f"{Z}/katalog.json", encoding="utf-8"))
REIHE = ["Altes Ash (UI)", "Altes Ash (Behälter)", "Altes Ash (Handlungen)", "Ash-Grundpaket", "Free Game Sounds", "Holzkiste",
         "UI Menus: Fantasy RPG", "UI Menus: Minimal Modern", "Medieval Game Environment", "RPG Fantasy SFX", "Ultimate Survival Pack (Fab-Cache)",
         "Engine", "UI Menus: Tactical Military", "UI Menus: Casual Mobile", "UI Menus: Retro Arcade", "UI Menus: SciFi Cyberpunk", "UI Menus: Horror Dark"]
kat.sort(key=lambda k: (REIHE.index(k["quelle"]) if k["quelle"] in REIHE else 99, k["rauschen"], k["name"]))
A, AS, G, F, H, M, ME, MI, E, USP = ("Altes Ash (UI)|", "Altes Ash (Behälter)|", "Ash-Grundpaket|", "Free Game Sounds|", "Altes Ash (Handlungen)|",
                                      "UI Menus: Fantasy RPG|FantasyRPG_", "Medieval Game Environment|", "UI Menus: Minimal Modern|MinimalModern_", "Engine|",
                                      "Ultimate Survival Pack (Fab-Cache)|")
# Handlung, Titel, wozu, jetzt (Schlüssel oder ""), Hinweis, Vorschläge (alter Ash-Klang zuerst)
HANDLUNGEN = [
    ("oeffnen", "Öffnen", "Rucksack, Händler, Feuer, Karte gehen auf.", E + "Floating_UI_Open", "jetzt nur beim Fertigkeiten-Fenster",
     [A + "SFX_Inventory_Open", AS + "SFX_Bag_Open", A + "SFX_OpenContainer", G + "WAV_Backpack_01", "Holzkiste|SW_WoodenCrateOpen", M + "03", G + "WAV_MenuEnter03_Stereo"]),
    ("schliessen", "Schließen", "Fenster geht zu (Tab, Esc).", E + "Floating_UI_Close", "jetzt nur beim Fertigkeiten-Fenster",
     [A + "SFX_Inventory_Close", AS + "SFX_Bag_Close", G + "WAV_Backpack_04", "Holzkiste|SW_WoodenCrateClose", G + "WAV_MenuBack01_Stereo", M + "14"]),
    ("klick", "Klick", "Knopf, Fach, Eintrag anklicken.", G + "WAV_UI_Click_01", "",
     [A + "SFX_ClickMenu_1", A + "SFX_ClickMenu_3", A + "SFX_Click_2_001", F + "UI_Click_01", MI + "01", ME + "UI_Menu_Select", A + "SFX_CraftClick"]),
    ("ueber", "Überfahren", "Maus fährt über einen Eintrag.", G + "WAV_UI_Click_02", "",
     [A + "SFX_Click_1_001", A + "SFX_InteractClick_001", ME + "UI_Menu_Hover_01", G + "WAV_MenuCursor03_Stereo", MI + "05", A + "SFX_Click_3_001"]),
    ("kauf", "Kauf", "Handel abschließen beim Händler.", G + "WAV_UI_Click_01", "",
     [H + "SFX_Take_Coins_1", H + "SFX_Take_Coins_2", H + "SFX_Take_Coins_4", F + "UI_Confirm_01", M + "12", G + "WAV_treasurechest_Open_01"]),
    ("fehler", "Fehler", "Geht nicht: zu wenig Münzen, Rucksack voll, nur der Host.", "", "jetzt kein Klang",
     [F + "UI_Access_Denied_01", E + "Invalid_Action", G + "WAV_MenuDiscard_Stereo", USP + "WAV_BlockedHit", A + "SFX_Click_4_001", MI + "10"]),
    ("reiter", "Reiter wechseln", "Q/E oder Klick auf einen Reiter.", G + "WAV_UI_Click_01", "",
     [A + "SFX_ClickMenu_2", H + "SFX_Scroll_2", H + "SFX_Scroll_4", ME + "UI_Menu_Setting_Change", E + "Selection_Changes", G + "WAV_MenuCursor01_Stereo"]),
]
schluessel = {f'{k["quelle"]}|{k["name"]}' for k in kat}
fehlt = [s for h in HANDLUNGEN for s in [h[3]] + h[5] if s and s not in schluessel]
assert not fehlt, fehlt
daten = json.dumps({"kat": [[k["quelle"], k["name"], k["datei"], k["dauer"], k["rauschen"]] for k in kat], "h": HANDLUNGEN, "reihe": REIHE},
                   ensure_ascii=False)
SEITE = r"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ash Menü-Klänge</title>
<style>
:root{--bg:#121110;--fl:#1b1916;--rand:#3a342a;--gold:#d9b25c;--text:#ece4d2;--leise:#9b9284;--wahl:#2a2416;--rot:#c96b5a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.45 system-ui,sans-serif}
main{max-width:1040px;margin:0 auto;padding:24px 16px 90px}h1{font:600 26px Georgia,serif;color:var(--gold);letter-spacing:.06em;margin:0 0 4px}
p.k{color:var(--leise);margin:0 0 18px}section{background:var(--fl);border:1px solid var(--rand);border-radius:8px;padding:14px 16px;margin:0 0 12px}
section.aktiv{border-color:var(--gold)}h2{font:600 17px Georgia,serif;color:var(--gold);margin:0 0 2px;cursor:pointer}.wozu{color:var(--leise);font-size:13px;margin:0 0 10px}
.reihe{display:flex;flex-wrap:wrap;gap:8px}.k_{display:flex;align-items:center;gap:8px;border:1px solid var(--rand);border-radius:6px;padding:5px 10px;cursor:pointer;background:#16140f;font-size:14px}
.k_.an{border-color:var(--gold);background:var(--wahl)}.k_ small{color:var(--leise);font-size:12px}.k_ small.jetzt{color:#0d0c0a;background:var(--leise);border-radius:3px;padding:0 4px}
.k_ small.alt{color:#0d0c0a;background:var(--gold);border-radius:3px;padding:0 4px}.k_ small.r{color:var(--rot)}
button.p{width:28px;height:28px;border-radius:50%;border:1px solid var(--gold);background:none;color:var(--gold);cursor:pointer;flex:none}
.werk{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 10px}input,select{background:#16140f;color:var(--text);border:1px solid var(--rand);border-radius:6px;padding:7px;font:inherit}
input{flex:1;min-width:180px}h3{font:600 14px system-ui;color:var(--leise);margin:14px 0 6px;text-transform:uppercase;letter-spacing:.06em}
.fundus{display:flex;flex-wrap:wrap;gap:6px}.fundus .k_{font-size:13px}.wbtn{border:1px solid var(--rand);background:none;color:var(--leise);border-radius:4px;cursor:pointer;font-size:12px;padding:2px 6px}
.wbtn:hover{color:var(--gold);border-color:var(--gold)}
.unten{position:fixed;left:0;right:0;bottom:0;background:var(--bg);border-top:1px solid var(--rand);padding:10px 16px;display:flex;gap:10px;flex-wrap:wrap;align-items:center;justify-content:center}
.unten button{background:var(--gold);color:#16140f;border:0;border-radius:6px;padding:8px 14px;font-weight:600;cursor:pointer}#stand{color:var(--leise);font-size:13px}
footer{color:var(--leise);font-size:12px;margin-top:16px}
</style></head><body><main>
<h1>Menü-Klänge</h1>
<p class="k">Je Handlung anhören und einen Klang wählen. „jetzt“ läuft heute im Spiel, „altes Ash“ ist der Klang aus dem früheren Ash. Alle Klänge sind auf gleiche Lautstärke gebracht. Eine Handlung anklicken macht sie aktiv; im Fundus darunter setzt „wählen“ den Klang für die aktive Handlung. Am Ende „Auswahl kopieren“ und in den Chat einfügen. Erst danach wird eingebaut.</p>
<div id="liste"></div>
<section><h2>Fundus</h2><p class="wozu" id="fz"></p>
<div class="werk"><input id="suche" placeholder="Suche, z. B. click, coin, bag, open …"><select id="quelle"><option value="">Alle Quellen</option></select></div>
<div id="fundus"></div></section>
<footer>Lizenzware, nur lokal. Quellen: früheres Ash (Easy Survival RPG), Ash-Grundpaket, Ultimate UI &amp; Menus SFX (Traumatic Pixel, Personal), Free Game Sound Effects (Tiny Bat Products, Personal), RPG Fantasy SFX, Medieval Game Environment, Holzkiste, Ultimate Survival Pack (Fab-Cache), Engine. Stile, die nicht zu Ash passen (Tactical, Casual, Retro, SciFi, Horror), stehen am Ende. „Rauschen?“ = viel Energie über 8 kHz, bitte genau hinhören.</footer>
</main>
<div class="unten"><button id="kopie">Auswahl kopieren</button><span id="stand"></span></div>
<script>
const D=__DATEN__;
const KAT=new Map(D.kat.map(k=>[k[0]+"|"+k[1],{quelle:k[0],name:k[1],datei:k[2],dauer:k[3],rausch:k[4]}]));
const S="ash_menue_klaenge2";let U={},AKT=D.h[0][0];try{U=JSON.parse(localStorage.getItem(S))||{}}catch(e){}
const merk=()=>{try{localStorage.setItem(S,JSON.stringify(U))}catch(e){}stand()};
let ton=null;const spiel=s=>{const k=KAT.get(s);if(!k)return;if(ton)ton.pause();ton=new Audio(k.datei);ton.play()};
const kurz=s=>{const k=KAT.get(s);return k?k.quelle.replace(/^UI Menus: /,"")+" · "+k.name.replace(/_/g," "):s};
function chip(s,extra){const k=KAT.get(s),l=document.createElement("label");l.className="k_";
 const b=document.createElement("button");b.className="p";b.textContent="▶";b.title="Anhören";b.onclick=e=>{e.preventDefault();e.stopPropagation();spiel(s)};
 const t=document.createElement("span");t.textContent=kurz(s);l.append(b,t);
 const d=document.createElement("small");d.textContent=k?k.dauer+" s":"";l.append(d);
 if(k&&k.rausch){const r=document.createElement("small");r.className="r";r.textContent="Rauschen?";l.append(r)}
 for(const [cls,txt] of extra||[]){const x=document.createElement("small");x.className=cls;x.textContent=txt;l.append(x)}return l}
function zeichne(){const L=document.getElementById("liste");L.innerHTML="";
 for(const [id,tit,wozu,jetzt,hinweis,vor] of D.h){const s=document.createElement("section");if(id===AKT)s.className="aktiv";
  const h=document.createElement("h2");h.textContent=tit+(id===AKT?"  ◂ aktiv":"");h.onclick=()=>{AKT=id;zeichne()};
  const p=document.createElement("p");p.className="wozu";p.textContent=wozu+(hinweis?" ("+hinweis+")":"");
  const r=document.createElement("div");r.className="reihe";
  const wahl=[...(jetzt?[jetzt]:[]),...vor];if(U[id]&&U[id]!=="-"&&!wahl.includes(U[id]))wahl.push(U[id]);
  for(const n of wahl){const ex=[];if(n===jetzt)ex.push(["jetzt","jetzt"]);if(n.startsWith("Altes Ash"))ex.push(["alt","altes Ash"]);if(!vor.includes(n)&&n!==jetzt)ex.push(["","aus dem Fundus"]);
   const c=chip(n,ex);if(U[id]===n)c.classList.add("an");c.onclick=()=>{U[id]=n;AKT=id;merk();zeichne()};r.append(c)}
  const k=document.createElement("label");k.className="k_"+(U[id]==="-"?" an":"");k.textContent="Kein Klang";k.onclick=()=>{U[id]="-";merk();zeichne()};r.append(k);
  s.onclick=e=>{if(e.target===s){AKT=id;zeichne()}};s.append(h,p,r);L.append(s)}}
const QS=document.getElementById("quelle");for(const q of D.reihe){const o=document.createElement("option");o.value=q;o.textContent=q;QS.append(o)}
function fundus(){const such=document.getElementById("suche").value.trim().toLowerCase(),q=QS.value,F=document.getElementById("fundus");F.innerHTML="";let n=0,akt="";
 const tit=D.h.find(h=>h[0]===AKT)[1];
 for(const [s,k] of KAT){if(q&&k.quelle!==q)continue;if(such&&!(k.name+" "+k.quelle).toLowerCase().includes(such))continue;
  if(k.quelle!==akt){akt=k.quelle;const h=document.createElement("h3");h.textContent=akt;F.append(h);const d=document.createElement("div");d.className="fundus";F.append(d)}
  const c=chip(s);const w=document.createElement("button");w.className="wbtn";w.textContent="wählen für "+tit;w.onclick=e=>{e.preventDefault();e.stopPropagation();U[AKT]=s;merk();zeichne();fundus()};
  c.append(w);F.lastChild.append(c);n++}
 document.getElementById("fz").textContent=n+" von "+KAT.size+" Klängen. Aktive Handlung: "+tit+"."}
document.getElementById("suche").oninput=fundus;QS.onchange=fundus;
function stand(){const n=D.h.filter(h=>U[h[0]]).length;document.getElementById("stand").textContent=`${n} von ${D.h.length} gewählt`}
document.getElementById("kopie").onclick=()=>{const t="Menü-Klänge: "+D.h.map(h=>`${h[1]} = ${U[h[0]]?(U[h[0]]==="-"?"kein Klang":U[h[0]]):"offen"}`).join("; ");
 navigator.clipboard.writeText(t).then(()=>document.getElementById("stand").textContent="Kopiert: "+t,()=>prompt("Kopieren:",t))};
const altZeichne=zeichne;zeichne=function(){altZeichne();fundus()};zeichne();stand();
</script></body></html>
"""
open(f"{Z}/index.html", "w", encoding="utf-8").write(SEITE.replace("__DATEN__", daten))
print("Seite", len(kat), "Klänge,", sum(k["rauschen"] for k in kat), "mit Rauschverdacht")
