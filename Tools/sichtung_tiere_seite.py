# Sichtungsseite zur Karte L_Sichtung_18_Tiere (S7even 30.10.): baut docs/tests/seiten/tier-sichtung.html aus Saved/sichtung_tiere.json.
# Aufruf: python Tools/sichtung_tiere_seite.py   (danach als Artifact veröffentlichen, Urteile in db „bewertung“)
import json
import re

d = json.load(open("G:/AshLager/AshLager/Saved/sichtung_tiere.json", encoding="utf-8"))
NAMEN = [("deerdoe", "Hirschkuh"), ("deer_female", "Hirschkuh"), ("deerstag", "Hirsch"), ("red_deer", "Rothirsch"), ("deer", "Hirsch"), ("bear", "Bär"),
         ("boar", "Wildschwein"), ("wolf", "Wolf"), ("fennec", "Fuchs und Fennek"), ("fox", "Fuchs"), ("rabbit", "Hase"), ("crow", "Krähe"), ("seagull", "Möwe"),
         ("iron_age_pig", "Eisenzeit-Schwein"), ("pig", "Schwein"), ("chicken", "Huhn"), ("cow", "Kuh"), ("cattle", "Rind"), ("goat", "Ziege"), ("sheep", "Schaf"),
         ("ibex", "Steinbock"), ("crocodile", "Krokodil"), ("elephant", "Elefant"), ("hippo", "Nilpferd"), ("lion", "Löwe und Löwin"), ("rhino", "Nashorn"),
         ("zebra", "Zebra"), ("dog", "Hund"), ("spider", "Riesenspinne"), ("barghest", "Barghest"), ("centaur", "Zentaur"), ("griffon", "Greif"), ("dragon", "Bergdrache"),
         ("salamander", "Feuersalamander"), ("scorpion", "Skorpion"), ("viper", "Viper"), ("butterfly", "Schmetterling"), ("frog", "Frosch"), ("crab", "Krabbe"),
         ("driver_ant", "Ameise"), ("eagle", "Steinadler"), ("grouper", "Zackenbarsch"), ("shark", "Weißer Hai"), ("mackerel", "Makrele"), ("octopus", "Krake"),
         ("perch", "Barsch"), ("pike", "Hecht"), ("rat_", "Ratte"), ("red_eye", "Rotauge"), ("salmon_old", "Lachs (alt)"), ("salmon", "Lachs"), ("snail", "Schnecke"),
         ("swan", "Schwanengans"), ("ayu", "Ayu"), ("koi", "Koi"), ("trout", "Forelle"), ("fish", "Fisch")]


def deutsch(t):
    n = t.lower()
    return next((de for k, de in NAMEN if k in n), t)


rows = {}
for nr, v in d["index"].items():
    rows.setdefault((v["paket"], v["tier"]), []).append((int(nr), v["aktion"], v["name"]))
tiere = []
for t in d["tiere"]:
    gr = {}
    for nr, a, n in sorted(rows.get((t["paket"], t["tier"]), [])):
        gr.setdefault(a, []).append([nr, n])
    tiere.append({"id": re.sub(r"[^A-Za-z0-9_-]", "_", t["paket"] + "--" + t["tier"]), "p": t["paket"], "l": t["lizenz"], "t": t["tier"], "de": deutsch(t["tier"]),
                  "m": len(t["modelle"]), "a": t["animationen"], "cm": t.get("laenge_cm"), "g": gr})
html = open("G:/Game/Tools/sichtung_tiere_vorlage.html", encoding="utf-8").read().replace("/*DATEN*/[]", json.dumps(tiere, ensure_ascii=False, separators=(",", ":")))
open("G:/Game/docs/tests/seiten/tier-sichtung.html", "w", encoding="utf-8").write(html)
print(len(tiere), "Tiere", len(html) // 1024, "KB")
