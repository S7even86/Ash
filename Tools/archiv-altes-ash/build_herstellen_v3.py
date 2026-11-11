"""Entwurf Herstellen Fassung 3 (S7even 09.10., Abnahme fe11/fe12/fe13): baut aus der Vorschau Fassung 2
(docs/tests/seiten/ash-herstellen-vorschau.html, gleicher Stil und Symbole) die Seite ash-herstellen-v3-vorschau.html.
Neu: Rucksack und Stationsfach nebeneinander, darunter die Warteschlange (auch von Hand); die Schnellleiste bleibt an ihrem
HUD-Platz unten in der Mitte (S7even 09.10.), die Spalten enden darüber; rechts das Rezept wie
von Hand, Knöpfe Reparieren / Alles reparieren im Werkbank-Kasten; Lagerfeuer im selben Aufbau.
Aufruf: python Tools/build_herstellen_v3.py"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs/tests/seiten/ash-herstellen-vorschau.html")
DST = os.path.join(ROOT, "docs/tests/seiten/ash-herstellen-v3-vorschau.html")

s = open(SRC, encoding="utf-8").read()

# Seitengerüst des Veröffentlichens kommt vom Artifact-Werkzeug: eigene doctype/head/body-Hülle weg
s = re.sub(r'^<!doctype html><html><head>.*?</head><body>', '', s, count=1, flags=re.S)
s = s.replace('</body></html>', '')
s = s.replace('<title>Ash Herstellen Vorschau</title>', '<title>Ash Herstellen Fassung 3</title>')

# Kopf
s = re.sub(r'<header>.*?</header>', '''<header>
    <p class="eyebrow">Ash · Interface · Herstellen · Entwurf Fassung 3 · 09.10.2026</p>
    <h1>Rucksack und Station nebeneinander</h1>
    <p class="lede">Aus deiner Abnahme: An der Werkbank stehen Rucksack und Werkbank-Fach nebeneinander. Darunter kommen die
    Warteschlange. Die Schnellleiste bleibt genau dort, wo sie auch im Spiel ist: unten in der Mitte. Die drei Spalten
    enden knapp darüber, die Tastenhinweise stehen links und rechts neben ihr. Rechts steht das Rezept wie beim Herstellen von
    Hand, ohne Warteschlange.
    „Reparieren“ und „Alles reparieren“ sitzen im Werkbank-Kasten. Das Lagerfeuer bekommt denselben Aufbau, und von Hand gibt
    es jetzt auch eine Warteschlange.</p>
    <p class="hint">Skalierung: Das Fenster ist für 1920 × 1080 entworfen und wächst und schrumpft mit der Bildschirmhöhe (Projekteinstellung
    „DPI-Skalierung nach kürzester Seite“: 720 p = 0,67-fach, 1080 p = 1-fach, 1440 p = 1,33-fach, 2160 p = 2-fach).
    Die Vorschau unten skaliert genauso mit der Breite deines Browserfensters. Bei Breitbild (21:9) soll der Rahmen gleich hoch bleiben
    und die Mittelspalte breiter werden.</p>
  </header>''', s, count=1, flags=re.S)

# Abnahme-Kasten mit Speicher entfällt: Rückmeldung im Chat
s = re.sub(r'\s*<section class="ab" id="ab">.*?</section>', '''
  <section class="ab" id="ab">
    <h2>Fragen zum Entwurf</h2>
    <p class="hint">Antworte einfach im Chat: „passt so“ oder was anders sein soll (Bereich → was stört → wie es sein soll).</p>
  </section>''', s, count=1, flags=re.S)
a = s.index("  var verdict = '';")
b = s.index("})();\n</script>", a)
s = s[:a] + s[b:]

# Zusätzliche Stile: Warteschlangen-Kasten, Schnellleiste am HUD-Platz
extra_css = '''
.qbox{padding:.7em 1em;display:flex;flex-direction:column;gap:.5em;min-height:0}
.qrow{display:flex;justify-content:space-between;align-items:center;gap:1em}
.qrow .queue{flex:1}
.qrow .btns{flex-wrap:nowrap}
.qrow .btn{padding:.5em .8em}
.boxfoot{display:flex;gap:.5em;justify-content:flex-end;flex-wrap:wrap;margin-top:auto}
.hotband{display:grid;grid-template-columns:1fr auto 1fr;align-items:end;gap:1.5em}
.hotband .hints{padding-bottom:1.2em}
.hot{display:flex;gap:.35em;align-items:flex-end}
.hot .cell{width:4.2em}
.hot .cell i{font-family:'Oswald',sans-serif;color:var(--tx)}
.hot .cell.act{border-color:var(--gold);box-shadow:inset 0 0 0 1px var(--gold)}
.hot .cell.light{margin-left:1em;opacity:.8}
.stage .win{padding-bottom:1.24em}
.newtag{font-size:.7em;letter-spacing:.12em;text-transform:uppercase;color:#1a1206;background:var(--gold);padding:.1em .45em;margin-left:.6em;vertical-align:middle}
</style>'''
s = s.replace('</style>\n\n<main>', extra_css + '\n\n<main>', 1)

# Ansichten neu
a = s.index("  var VIEWS = {")
b = s.index("  var cur = (location.hash")
views = r'''  var HOT = [{i:'axe',k:'1',d:62,cls:'act'},{i:'bread',k:'2',n:3},{i:'skin',k:'3',n:2},{i:'bandage',k:'4'},{i:'bow',k:'5',d:80},{i:'arrow',k:'6',n:20},{k:'7'},{k:'8'},{k:'9'}];
  function inv(cols, total){ return '<div class="panel" style="padding:.9em 1em;display:flex;flex-direction:column;gap:.6em;min-height:0"><div class="boxhead"><span class="ttl">Dein Rucksack</span><span class="tx2" style="font-size:.85em">Zutaten grün</span></div>'+
      K.grid(cols, INV.map(function(x){ var y = Object.assign({}, x); y.cls = (y.cls||'').replace('sel',''); if (['stone','log','fiber'].indexOf(x.i) >= 0) y.cls += ' gut'; return y; }), total)+
      '<div style="display:flex;gap:1.2em;align-items:center;margin-top:auto">'+K.wbar('23 / 300')+'<span style="display:flex;gap:.4em;align-items:center;white-space:nowrap">'+ic('coin')+'<b>12</b></span></div></div>'; }
  function station(title, sub, items, cols, total, top, foot){
    return '<div class="panel" style="padding:.9em 1em;display:flex;flex-direction:column;gap:.6em;min-height:0"><div class="boxhead"><span class="ttl">'+title+'</span><span class="tx2" style="font-size:.85em">'+sub+'</span></div>'+(top||'')+
      '<div class="grid" style="--cols:'+cols+'">'+items.concat(Array(Math.max(0,total-items.length)).fill({})).slice(0,total).map(function(it){ return K.cell(it); }).join('')+'</div>'+(foot?'<div class="boxfoot">'+foot+'</div>':'')+'</div>'; }
  function qbox(sub, isNew){ return '<div class="panel qbox"><div class="boxhead"><span class="ttl">Warteschlange'+(isNew?'<span class="newtag">neu</span>':'')+'</span><span class="tx2" style="font-size:.85em">'+sub+' · Klick auf einen Auftrag bricht ihn ab</span></div><div class="qrow">'+K.queue(5,1)+'<div class="btns">'+K.btn('Alle')+K.btn('10')+K.btn('Leeren')+'</div></div></div>'; }
  function foot(right){ var h = '<div class="hot">'+HOT.slice(0,9).map(function(x){ return K.cell(x); }).join('')+K.cell({i:'torch',cls:'light'})+'</div>';
    return '<div class="hotband">'+K.hints([['Q/E','Reiter'],['Esc','Zurück']])+h+K.hints(right,'r')+'</div>'; }
  function mid(top){ return '<div style="display:grid;grid-template-rows:auto auto auto;align-content:start;gap:.8em;min-height:0">'+top+'</div>'; }
  function body(lst, middle, rec){ return '<div style="display:grid;grid-template-columns:minmax(0,30em) minmax(0,1fr) 26em;gap:1.6em;min-height:0">'+left(lst)+middle+recipe(rec)+'</div>'; }
  var BENCH15 = [{i:'axe',name:'Steinaxt',d:62,cls:'sel'},{i:'log',n:5},{i:'stone',n:3},{},{},{i:'helm',d:20}];
  var FIRE10 = [{i:'log',n:4},{i:'log',n:2},{},{},{},{i:'meat',n:2},{},{},{},{}];
  var VIEWS = {
    werkbank: {desc:'An der Werkbank: oben Rucksack und Werkbank-Fach nebeneinander, je 4 Fächer breit und damit größer. Im Werkbank-Kasten unten „Reparieren“ für den gewählten beschädigten Gegenstand (Kosten beim Überfahren) und „Alles reparieren“. Darunter die Warteschlange über die ganze Breite. Die Schnellleiste bleibt am gewohnten Platz unten in der Mitte. Rechts das Rezept wie von Hand.', build:function(){
      var m = mid('<div style="display:grid;grid-template-columns:1fr 1fr;gap:.8em;min-height:0">'+inv(4,20)+station('Werkbank','S7even arbeitet hier',BENCH15,4,16,'',K.btn('Reparieren','pri','R')+K.btn('Alles reparieren','pri'))+'</div>'+qbox('Werkbank · 1 läuft'));
      return header()+body(TOOLS, m, AXE)+foot([['Enter','Herstellen'],['F','Anheften'],['R','Reparieren']]); }},
    feuer: {desc:'Am Lagerfeuer: derselbe Aufbau wie an der Werkbank (deine Notiz „Anordnung von Werkbank kopieren“). Rechts neben dem Rucksack das Feuer mit Brennstoffleiste, oben die Brennstoff-Fächer, unten die Koch-Fächer. Darunter die Warteschlange, die Schnellleiste unten in der Mitte wie überall.', build:function(){
      var m = mid('<div style="display:grid;grid-template-columns:1fr 1fr;gap:.8em;min-height:0">'+inv(4,20)+station('Lagerfeuer','brennt',FIRE10,4,12,fuel())+'</div>'+qbox('Lagerfeuer · 1 läuft'));
      return header()+body(FOOD, m, MEAT)+foot([['Enter','Herstellen'],['F','Anheften']]); }},
    hand: {desc:'Von Hand (aus dem Ring): Rucksack über die ganze Breite, darunter neu die Warteschlange „Aus der Hand“. Die Schnellleiste unten in der Mitte wie überall. Rechts das Rezept wie bisher.', build:function(){
      var m = mid(inv(7,21)+qbox('Aus der Hand · 1 läuft', true));
      return header()+body(TOOLS, m, AXE)+foot([['Enter','Herstellen'],['F','Anheften']]); }}
  };
'''
s = s[:a] + views + s[b:]
s = s.replace("if (!VIEWS[cur]) cur = 'hand';", "if (!VIEWS[cur]) cur = 'werkbank';")
s = s.replace('''    <button type="button" data-v="hand">Von Hand</button>
    <button type="button" data-v="werkbank">An der Werkbank</button>
    <button type="button" data-v="feuer">Am Lagerfeuer</button>''', '''    <button type="button" data-v="werkbank">An der Werkbank</button>
    <button type="button" data-v="feuer">Am Lagerfeuer</button>
    <button type="button" data-v="hand">Von Hand</button>''')
for need in ("var AXE", "function left(", "function fuel(", "function recipe(", "function header("):
    assert need in s, need
open(DST, "w", encoding="utf-8", newline="\n").write(s)
print("geschrieben", DST, len(s))
