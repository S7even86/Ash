"""U4a Punkt 11: Bildrunde Herstellen (Vorgabe Fassung 4 gegen Ist 06.11.) als Seite docs/tests/seiten/ash-u4a-bildrunde-herstellen.html.
Bilder: Vorgabe aus docs/tests/bilder/interface/vorgabe-u4a, Ist aus docs/tests/bilder/interface/u4a-bildrunde (verkleinert, eingebettet).
Aufruf: python Tools/ash_tables/u4a_bildrunde_herstellen.py"""
import base64
import io
import json
from PIL import Image

R = "G:/Game/docs/tests/bilder/interface/"
SRC = {"vw": R + "vorgabe-u4a/herstellen-f4-werkbank.png", "iw": R + "u4a-bildrunde/herstellen-ist_werkbank.jpg",
       "vh": R + "vorgabe-u4a/herstellen-f4-hand.png", "ih": R + "u4a-bildrunde/herstellen-ist_hand.jpg"}
IMG = {}
for k, p in SRC.items():
    im = Image.open(p).convert("RGB")
    im.thumbnail((1280, 720))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=80)
    IMG[k] = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

# Abweichungen: (Titel, Vorgabe, Ist)
A = [
    ("Rezeptliste", "Rezepte in Ash-Gruppen mit Überschrift (Werkzeuge, Waffen, Kleidung, Überleben …); unter jedem Namen grün „Alle Teile da“ oder rot „Plant Fiber fehlt 1“; rechts die Qualität „einfach“.",
     "Eine lange Liste ohne Gruppen und ohne Statuszeile; manche Rezepte doppelt (Wooden Arrow, Bandage); unten die UMPS-Knöpfe „Crafting“ und „Repair“."),
    ("Filter und Suche", "Sieben Ash-Filter (Alle, Werkzeug, Waffen, Kleidung, Überleben, Material, Bauteile) in einer Zeile, Suche rechts daneben.",
     "Suchfeld oben über die ganze Breite, darunter fünf UMPS-Filter."),
    ("Werkbank-Kasten", "An der Werkbank neben dem Rucksack ein eigener Kasten „Werkbank“ (4 × 4 Fächer, „S7even arbeitet hier“) mit Alles nehmen (T), Reparieren (R), Alles reparieren.",
     "Kein Werkbank-Kasten; der Rucksack nimmt die ganze Mitte ein. Reparieren nur über den UMPS-Knopf links unten."),
    ("Rucksack im Herstellen", "Zutaten des gewählten Rezepts grün umrandet, Kopf „Zutaten grün“, unten Gewicht und Münzen.",
     "Keine Markierung der Zutaten, keine Münzen; sonst gleich."),
    ("Warteschlange", "Aufträge als Kacheln mit Bild und Fortschrittsstrich, Kopf „1 läuft · Klick auf einen Auftrag bricht ihn ab“, rechts Knopf Leeren.",
     "Kopf da, Aufträge als UMPS-Zeilen, kein „n läuft“, kein Leeren."),
    ("Rezept: Werte", "Unter der Beschreibung die Werte des Gegenstands (Schaden, Fällen, Haltbarkeit, Gewicht), unter dem Namen Art · Qualität.",
     "Statt der Werte nur „Crafting time: 2 seconds“; unter dem Namen nur die Art."),
    ("Rezept: Menge und Knöpfe", "Menge − 1 + · 10 · Alle, rechts Dauer 0:04; darunter Herstellen (Enter) und Anheften (F).",
     "Amount − 1 + 10, Knopf Craft Item; kein Alle, keine Dauer, kein Anheften."),
    ("Schnellleiste im Fenster", "Nummern 1–9 und F oben links in jedem Platz, Haltbarkeitsstrich, Name des gewählten Gegenstands an der Leiste.",
     "Plätze ohne Nummern, F mit orangem Rand; der Name des Gehaltenen steht nur im Spiel (unter der Leiste)."),
]

TPL = open("G:/Game/Tools/ash_tables/u4a_bildrunde_vorlage.html", encoding="utf-8").read()
html = TPL.replace("__IMG__", json.dumps(IMG)).replace("__A__", json.dumps(A, ensure_ascii=False)).replace("__N__", str(len(A)))
open("G:/Game/docs/tests/seiten/ash-u4a-bildrunde-herstellen.html", "w", encoding="utf-8", newline="\n").write(html)
print("ok", len(html))
