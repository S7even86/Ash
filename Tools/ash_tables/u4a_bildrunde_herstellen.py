"""U4a Punkt 11: Bildrunde Herstellen (Vorgabe Fassung 4 gegen Ist 06.11.) als Seite docs/tests/seiten/ash-u4a-bildrunde-herstellen.html.
Je Abweichung Ausschnitt Vorgabe | Ist nebeneinander; auf den Gesamtbildern nummerierte Rahmen. Bilder 1920 × 1080:
Vorgabe docs/tests/bilder/interface/vorgabe-u4a/herstellen-f4-<ansicht>.png, Ist docs/tests/bilder/interface/u4a-bildrunde/herstellen-ist_<ansicht>.jpg.
Aufruf: python Tools/ash_tables/u4a_bildrunde_herstellen.py"""
import base64
import io
import json
from PIL import Image, ImageDraw, ImageFont

R = "G:/Game/docs/tests/bilder/interface/"
SRC = {("v", "w"): R + "vorgabe-u4a/herstellen-f4-werkbank.png", ("i", "w"): R + "u4a-bildrunde/herstellen-ist_werkbank.jpg",
       ("v", "h"): R + "vorgabe-u4a/herstellen-f4-hand.png", ("i", "h"): R + "u4a-bildrunde/herstellen-ist_hand.jpg"}
BILD = {k: Image.open(p).convert("RGB") for k, p in SRC.items()}

# Abweichungen: Titel, Vorgabe, Ist, Ausschnitt Vorgabe (x0,y0,x1,y1), Ausschnitt Ist[, Rahmen Ist falls anders] – alles an der Werkbank, 1920 × 1080
A = [
    ("Rezeptliste",
     "Rezepte in Ash-Gruppen mit Überschrift (Werkzeuge, Waffen, Kleidung, Überleben …); unter jedem Namen grün „Alle Teile da“ oder rot „Plant Fiber fehlt 1“; rechts die Qualität „einfach“.",
     "Eine lange Liste ohne Gruppen und ohne Statuszeile; manche Rezepte doppelt (Wooden Arrow, Bandage); unten die UMPS-Knöpfe „Crafting“ und „Repair“.",
     (80, 215, 515, 745), (80, 240, 515, 895)),
    ("Filter und Suche",
     "Sieben Ash-Filter (Alle, Werkzeug, Waffen, Kleidung, Überleben, Material, Bauteile) in einer Zeile, Suche rechts daneben.",
     "Suchfeld oben über die ganze Breite, darunter fünf UMPS-Filter.",
     (80, 135, 515, 210), (80, 135, 515, 240)),
    ("Werkbank-Kasten",
     "An der Werkbank neben dem Rucksack ein eigener Kasten „Werkbank“ (4 × 4 Fächer, „S7even arbeitet hier“) mit Alles nehmen (T), Reparieren (R), Alles reparieren.",
     "Kein Werkbank-Kasten; der Rucksack nimmt die ganze Mitte ein. Reparieren nur über den UMPS-Knopf links unten.",
     (970, 130, 1380, 712), (540, 130, 1380, 712), (975, 150, 1370, 700)),
    ("Rucksack im Herstellen",
     "Zutaten des gewählten Rezepts grün umrandet, Kopf „Zutaten grün“, unten Gewicht und Münzen.",
     "Keine Markierung der Zutaten, keine Münzen; sonst gleich.",
     (540, 130, 950, 712), (540, 130, 1380, 712)),
    ("Warteschlange",
     "Aufträge als Kacheln mit Bild und Fortschrittsstrich, Kopf „1 läuft · Klick auf einen Auftrag bricht ihn ab“, rechts Knopf Leeren.",
     "Kopf da, Aufträge als UMPS-Zeilen, kein „n läuft“, kein Leeren.",
     (540, 735, 1380, 897), (540, 735, 1380, 897)),
    ("Rezept: Werte",
     "Unter der Beschreibung die Werte des Gegenstands (Schaden, Fällen, Haltbarkeit, Gewicht), unter dem Namen Art · Qualität.",
     "Statt der Werte nur „Crafting time: 1 seconds“; unter dem Namen nur die Art.",
     (1402, 130, 1845, 480), (1402, 130, 1845, 480)),
    ("Rezept: Menge und Knöpfe",
     "Menge − 1 + · 10 · Alle, rechts Dauer 0:04; darunter Herstellen (Enter) und Anheften (F).",
     "Amount − 1 + 10, Knopf Craft Item; kein Alle, keine Dauer, kein Anheften.",
     (1402, 765, 1845, 897), (1402, 765, 1845, 897)),
    ("Schnellleiste im Fenster",
     "Nummern 1–9 und F oben links in jedem Platz, Haltbarkeitsstrich, Name des gewählten Gegenstands an der Leiste.",
     "Plätze ohne Nummern, F mit orangem Rand; der Name des Gehaltenen steht nur im Spiel (unter der Leiste).",
     (480, 930, 1440, 1075), (480, 975, 1440, 1075)),
]


def uri(im, w=None, q=82):
    if w and im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=q)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


try:
    FONT = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 34)
except OSError:
    FONT = ImageFont.load_default()


def markiert(im, kasten):
    im = im.copy()
    d = ImageDraw.Draw(im)
    for n, (x0, y0, x1, y1) in kasten:
        d.rectangle((x0, y0, x1, y1), outline=(232, 64, 52), width=5)
        d.rectangle((x0, y0, x0 + 46, y0 + 46), fill=(232, 64, 52))
        d.text((x0 + 12, y0 + 4), str(n), fill=(255, 255, 255), font=FONT)
    return im


IMG = {}
for (art, ansicht), im in BILD.items():
    idx = 3 if art == "v" else 4
    kasten = [(n + 1, a[5] if art == "i" and len(a) > 5 else a[idx]) for n, a in enumerate(A)] if ansicht == "w" else []
    IMG[art + ansicht] = uri(markiert(im, kasten), 1600)
CROP = [[uri(BILD[("v", "w")].crop(a[3]), 900, 85), uri(BILD[("i", "w")].crop(a[4]), 900, 85)] for a in A]

TPL = open("G:/Game/Tools/ash_tables/u4a_bildrunde_vorlage.html", encoding="utf-8").read()
html = (TPL.replace("__IMG__", json.dumps(IMG)).replace("__CROP__", json.dumps(CROP))
        .replace("__A__", json.dumps([a[:3] for a in A], ensure_ascii=False)).replace("__N__", str(len(A))))
open("G:/Game/docs/tests/seiten/ash-u4a-bildrunde-herstellen.html", "w", encoding="utf-8", newline="\n").write(html)
print("ok", len(html))
