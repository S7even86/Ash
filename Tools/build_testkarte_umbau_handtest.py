# Platz 26 (02.11.): Handtest-Seite aus docs/tests/2026-11-02-testkarte-umbau-handtest.md, Kopf und Skript von rohstoffe-karte-handtest.html. Urteile in der Sammlung `handtest`. Aufruf: python Tools/build_testkarte_umbau_handtest.py
import base64, html, re

S = "G:/Game/docs/tests/seiten/"
vorlage = open(S + "rohstoffe-karte-handtest.html", encoding="utf-8").read()
kopf = vorlage[:vorlage.index("<main>")].replace("Rohstoffe Handtest", "Testkarte Umbau Handtest")
fuss = vorlage[vorlage.index("</main>"):]
md = open("G:/Game/docs/tests/2026-11-02-testkarte-umbau-handtest.md", encoding="utf-8").read()
BILD = {4: "testkarte-umbau-haus.jpg", 5: "testkarte-umbau-stall.jpg", 8: "testkarte-umbau-gesamt.jpg"}
h = lambda t: html.escape(t, quote=False)
teile = re.split(r"^## (\d+)\. (.+)$", md, flags=re.M)
seite = f'<main>\n  <h1>Testkarte Umbau</h1>\n  <p class="vorwort">{h(teile[0].split(chr(10), 2)[2].strip())}</p>\n  <div class="leiste" id="zahl" aria-live="polite"></div>\n'
for nr, titel, rumpf in zip(teile[1::3], teile[2::3], teile[3::3]):
    so = re.search(r"So geht's: (.+)", rumpf).group(1)
    er = re.search(r"Erwartet: (.+)", rumpf).group(1)
    b = ""
    if int(nr) in BILD:
        d = base64.b64encode(open(S + BILD[int(nr)], "rb").read()).decode()
        b = f'<img src="data:image/jpeg;base64,{d}" alt="Kontrollbild: {h(titel)}" style="border-radius:4px">'
    seite += f'''  <section class="punkt" id="p{nr}">
    <h2><span class="nr">{nr}</span> {h(titel)}</h2>
    {b}
    <p><b>So geht's:</b> {h(so)}</p>
    <p><b>Erwartet:</b> {h(er)}</p>
    <div class="urteil" data-key="p{nr}" role="group" aria-label="Urteil Punkt {nr}">
      <button type="button" data-wert="passt">passt</button><button type="button" data-wert="falsch">falsch</button><button type="button" data-wert="spaeter">später</button>
      <input type="text" id="n-p{nr}" placeholder="Notiz" aria-label="Notiz Punkt {nr}"><span class="stand" aria-live="polite"></span>
    </div>
  </section>
'''
open(S + "testkarte-umbau-handtest.html", "w", encoding="utf-8", newline="\n").write(kopf + seite + fuss)
