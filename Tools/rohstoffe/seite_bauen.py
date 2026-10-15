# Baut die Rohstoff-Katalog-Seite: Vorschläge + Bilder (als data-URI) in seite_vorlage.html -> <Ausgabe>/rohstoff-katalog.html
# Aufruf: python seite_bauen.py <Arbeitsordner mit bilder/, blender/, thumbs/> <Ausgabedatei>
import base64, glob, io, json, os, sys
from PIL import Image
from curl_cffi import requests

W = sys.argv[1]
OUT = sys.argv[2]
TR = json.load(open("G:/Game/Tools/rohstoffe/fab_treffer.json", encoding="utf-8"))
FAB = {r["title"]: r for rows in TR.values() for r in rows}


def uri(path):
    im = Image.open(path).convert("RGB")
    im.thumbnail((520, 346))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=72)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def A(group, nr, title, detail):
    f = glob.glob(f"{W}/bilder/{group}__{nr:02d}_*.png")
    assert f, (group, nr)
    return {"kind": "own", "title": title, "detail": detail, "img": uri(f[0])}


def B(name, title, detail):
    return {"kind": "diy", "title": title, "detail": detail, "img": uri(f"{W}/blender/{name}.png")}


def F(sub, detail, title=None):
    r = next(v for k, v in FAB.items() if sub.lower() in k.lower())
    fn = f"{W}/thumbs/{r['uid']}.jpg"
    if not os.path.exists(fn):
        open(fn, "wb").write(requests.get(r["thumb"], impersonate="chrome", timeout=30).content)
    kind = "own" if r["owned"] else "shop"
    preis = None if r["owned"] else ("gratis" if r["free"] or not r["price"] else f"{r['price']} $")
    return {"kind": kind, "preis": preis, "title": title or r["title"], "detail": f"{r['seller']}. {detail}", "img": uri(fn)}


ITEMS = [
 ("holz", "Holz / Baumstamm", "ersetzt Component_Wood (47×)", "Das meistgebrauchte Material. Gebraucht werden Baumstamm, Stapel und Brennholz.", [
   A("Holz", 4, "Holzstapel", "Brushify, liegt in Ash. Gestapelte Stämme, passt als Beute- oder Lagerstapel."),
   A("Holz", 6, "Gestapelte Stämme", "Brushify, liegt in Ash. Drei Stämme auf Unterlage."),
   A("Holz", 14, "Brennholz einzeln", "Fantasy Interior, liegt in Ash. Ein Scheit, gut als Gegenstand im Inventar."),
   A("Holz", 1, "Kiefernstamm", "Medieval Game Environment (Megascans), liegt in Ash. Stamm mit Rinde, braucht Kürzung.")]),
 ("brett", "Brett / Planke", "ersetzt Component_Plank (2×)", None, [
   A("Brett", 10, "Brett 3 m", "Fantasy Bundle, liegt in Ash. Glattes Brett, sauber zum Bauen."),
   A("Brett", 14, "Treibholz-Brett", "Brushify, liegt in Ash. Verwittert, passt zu rauem Überleben."),
   A("Brett", 4, "Rohes Brett", "Medieval Game Environment, liegt in Ash. Kantig mit Rinde."),
   A("Brett", 1, "Dielenbrett", "Medieval Environment, liegt in Ash. Gleichmäßig, eher fertig verarbeitet.")]),
 ("stock", "Stock / Ast", "ersetzt Component_Wood (Teil)", None, [
   A("Stock", 1, "Reisigbündel", "Medieval Game Environment (Megascans), liegt in Ash. Mehrere Zweige, gut für Zunder."),
   A("Stock", 6, "Eichenast", "MAE Oak Forest, liegt in Ash. Einzelner Ast mit Flechten."),
   A("Stock", 4, "Dürrer Zweig", "Modular Lost Ruin Kit, liegt in Ash. Dünn, passt zu Fackel- und Pfeilbau.")]),
 ("faser", "Faser / Garn / Seil", "ersetzt Component_Fiber (30×)", None, [
   A("Faser", 12, "Seilrolle", "Dungeon, liegt in Ash. Dickes Seil, gut als Endprodukt."),
   A("Faser", 9, "Seilknäuel", "Medieval Game Environment (Megascans), liegt in Ash. Klein, passt ins Inventar."),
   A("Faser", 5, "Dünne Schnur", "Fantasy Bundle, liegt in Ash. Lose Schnur, passt zu Fasern."),
   A("Faser", 2, "Flachs-Pflanze", "Ultimate Farming, liegt in Ash. Pflanze zum Ernten, ergibt Fasern.")]),
 ("stein", "Stein / Bruchstein", "ersetzt Component_Stone (22×)", None, [
   A("Stein", 1, "Kleine Steine", "Modular Lost Ruin Kit, liegt in Ash. Handliche Steine, passt als Rohstoff im Inventar."),
   A("Stein", 10, "Großer Felsbrocken", "MAE Oak Forest, liegt in Ash. Als abbaubarer Felsen im Gelände."),
   A("Stein", 11, "Moosiger Fels", "MAE Oak Forest, liegt in Ash. Waldstein mit Moos."),
   A("Stein", 15, "Isländischer Felsblock", "Medieval Game Environment (Megascans), liegt in Ash. Realistisch gescannt.")]),
 ("feuerstein", "Feuerstein", "ersetzt Component_Flint (4×)", "Im Bestand gibt es keinen Feuerstein. Zur Auswahl stehen Steinmodelle aus dem Shop und mein Entwurf.", [
   B("feuerstein", "Dunkler Feuerstein", "Entwurf: scharfkantige, dunkle Splitter mit glänzenden Bruchflächen."),
   F("Smooth Stones", "Gescannte glatte Steine, zum Umfärben zu Feuerstein geeignet.", "Glatte Steine (Scans)"),
   F("Small Stone", "Kleine Einzelsteine in mehreren Formen."),
   F("Stone Age Tools", "Steinzeit-Werkzeuge, später auch für Faustkeil und Speerspitze nutzbar.")]),
 ("eisenerz", "Eisenerz", "ersetzt Component_IronOre (3×)", "Der eigene Kupfer-Felsen existiert schon. Für Eisen kann er umgefärbt werden, oder wir kaufen ein Erz-Paket.", [
   A("Stein", 16, "Kupferfels (eigener)", "Liegt in Ash (AshRock_Copper). Mit grünem Erz, als Basis für ein Eisen-Gegenstück umfärbbar."),
   F("Mining Ores & Ingots Pack", "PBR-Erze und Barren, Spiele-Qualität.", "Erze und Barren (PBR)"),
   F("Mining Tools, Ore, & Ingots", "Erze, Barren und Werkzeuge in einem Paket."),
   F("Open World Survival Resource Pack", "Rohstoff-Sammlung mit Fell, Holz und Erz im Überlebensstil."),
   B("eisenerz", "Rostiges Eisenerz", "Entwurf: grauer Brocken mit rostroten Adern.")]),
 ("eisenbarren", "Eisenbarren", "ersetzt Component_IronIngot (16×)", "Der Stahlbarren ist schon im Spiel. Eisen kann dieselbe Form in anderer Farbe bekommen.", [
   A("Eisenbarren", 1, "Stahlbarren (eigener)", "Liegt in Ash (SM_AshSteelIngot). Form passt, als Eisen umfärbbar."),
   F("Steel Ingot Iron Bar", "Einzelner Barren, PBR.", "Stahl-/Eisenbarren (Einzelmodell)"),
   F("Medieval Precious Metals Pack", "26 Teile: Barren, Klumpen, Münzen.", "Mittelalterliche Metalle"),
   F("Blacksmith Tool Tiers and Ingots", "Barren in Stufen und Werkzeuge."),
   B("barren", "Gehämmerter Barren", "Entwurf: abgeschrägter Barren mit rauer Oberfläche.")]),
 ("kohle", "Kohle / Holzkohle", "ersetzt Component_Coal (4×)", "Stahl braucht Kohle. Es gibt zwei Kohlebrocken in Ash.", [
   A("Kohle", 6, "Kohlebrocken A", "Medieval Game Environment (Megascans), liegt in Ash. Echte Scankohle."),
   A("Kohle", 7, "Glühende Kohle B", "Medieval Game Environment, liegt in Ash. Mit Glut, passt zu Ofen und Esse."),
   A("Kohle", 8, "Kohlenkorb", "Dungeon, liegt in Ash. Eisenkorb für die Feuerstelle, kein Rohstoff."),
   F("Medieval Charcoal Burner Camp", "Kohlemeiler-Lager als Umgebung, mit Holzkohle-Haufen.", "Kohlemeiler-Lager"),
   B("kohle", "Kohlebrocken-Haufen", "Entwurf: fünf dunkle, glänzende Brocken.")]),
 ("ton", "Ton / Lehm", "ersetzt Component_Clay (3×)", None, [
   A("Ton", 1, "Tonbrocken (eigener)", "Liegt in Ash (SM_AshClay). Sammelbarer Brocken."),
   A("Ton", 2, "Tonhaufen (eigener)", "Liegt in Ash (SM_AshClay_Mound). Fundstelle im Gelände."),
   F("Rustic Clay Pack", "Tonwaren in rustikalem Stil, für Krüge und Gefäße.", "Tonwaren-Paket"),
   F("Clay Pots Pack", "Tontöpfe, passend zur Töpferei.", "Tontöpfe")]),
 ("stoff", "Stoff / Tuch", "ersetzt Component_Cloth (4×)", None, [
   A("Stoff", 1, "Tuchbahn", "Fantasy Interior, liegt in Ash. Hängende Stoffbahn."),
   A("Stoff", 8, "Gefalteter Stoff", "Fantasy Bundle, liegt in Ash. Liegender Stoff, gut als Gegenstand."),
   A("Stoff", 12, "Jutesack", "Modular Medieval Town, liegt in Ash. Sack aus Stoff, passt als Behälter und Rohstoff."),
   A("Stoff", 4, "Baumwolle", "Ultimate Farming, liegt in Ash. Pflanze, ergibt Stoff.")]),
 ("harz", "Harz / Pech", "neu, noch kein ESRPG-Ersatz", "Weder im Bestand noch im Shop gibt es ein passendes Einzelmodell. Nur zwei Vorschläge, ein weiterer Entwurf ist möglich.", [
   B("harz", "Harztropfen am Stamm", "Entwurf: bernsteinfarbene Tropfen an einem Stamm, als Fundstelle und als Gegenstand."),
   A("Harz", 2, "Kerze (Wachs-Ersatz)", "Dungeon, liegt in Ash. Wachsprodukt, ersetzt Harz nicht, passt zu Pech und Fackeln.")]),
 ("federn", "Federn", "neu, für Pfeile", "Nur eine Feder im Bestand und keine im Shop als Einzelmodell. Mein Entwurf ist grob.", [
   A("Federn", 1, "Schreibfeder", "Fantasy Interior, liegt in Ash. Eine Feder, als Pfeilfeder umfärbbar."),
   B("feder", "Federbündel", "Entwurf: geschwungene Feder mit Kiel, mehrere als Bündel denkbar.")]),
 ("salz", "Salz", "neu, Haltbarkeit und Handel", None, [
   B("salz", "Salzkristalle", "Entwurf: weißliche Kristallsäulen, als Fundstelle und Gegenstand."),
   F("Salt Rock (7nJfCh)", "Gescannter Salzfels, PBR.", "Salzfels (Scan 1)"),
   F("Salt Rock (n4wQtZ)", "Zweiter Scan, andere Form.", "Salzfels (Scan 2)")]),
 ("sand", "Sand / Kalk", "neu, Mörtel und Glas", "Im Bestand gibt es keine Sandhaufen. Shop-Pakete sind groß, Einzelstücke selten.", [
   B("sand", "Sandhaufen", "Entwurf: flacher Haufen, grobes Rauschen als Körnung."),
   F("Chalk", "Einzelnes Kalkstück.", "Kreide / Kalk"),
   F("Rocks, Sand and Pebbles", "Steine, Sand und Kiesel in einem Paket.", "Steine, Sand und Kiesel"),
   F("Piles of ruins, stones, soil", "Schutt- und Erdhaufen.", "Schutt- und Erdhaufen")]),
 ("muenzen", "Münzen", "ersetzt Resource_Coins (3×)", None, [
   A("Muenzen", 1, "Einzelne Münze", "Modular Lost Ruin Kit, liegt in Ash. Klein, mit Prägung."),
   A("Sand", 5, "Münzstapel", "Modular Lost Ruin Kit, liegt in Ash. Stapel zwischen Scherben."),
   F("Medieval Coins", "Mittelalterliche Münzen, mehrere Prägungen.", "Mittelalterliche Münzen"),
   F("Fantasy Medieval Coins SM", "Günstiges Paket mit Fantasy-Münzen.")]),
]

data = []
for iid, name, ersetzt, hinweis, props in ITEMS:
    for i, p in enumerate(props):
        p["id"] = f"{iid}-{i + 1}"
    data.append({"id": iid, "name": name, "ersetzt": ersetzt, "hinweis": hinweis, "props": props})
html = open("G:/Game/Tools/rohstoffe/seite_vorlage.html", encoding="utf-8").read().replace("/*DATA*/null", json.dumps(data, ensure_ascii=False))
open(OUT, "w", encoding="utf-8").write(html)
print(len(data), "Gegenstände,", sum(len(d["props"]) for d in data), "Vorschläge,", round(len(html) / 1e6, 2), "MB")
