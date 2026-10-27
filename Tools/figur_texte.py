# Charakter-Erstellung: Texte des Figur-Fensters zweisprachig (26.10.). Trägt Schlüssel in Tools/ash_tables/ash_ui_strings.csv ein
# (Key,de,en): fig_<zeile>/fig_<knopf> für Beschriftungen und Knöpfe, figv_<row> für jede Teile- und Farben-Zeile (name_de/name_en).
# Danach wie bei allen Menütexten: ue_remote.py Tools/setup_ui_style.py (Zeichenketten-Tabelle ST_Ash_UI bekommt de),
# bash Tools/sprache/lokalisierung.sh sammeln, python Tools/sprache/po_fuellen.py, bash Tools/sprache/lokalisierung.sh uebersetzen.
# Mehrfach ausführbar (vorhandene Schlüssel werden aktualisiert). Aufruf: python Tools/figur_texte.py
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(HERE, "ash_tables")
UI = os.path.join(TAB, "ash_ui_strings.csv")
LABELS = {
    "fig_geschlecht": ("GESCHLECHT", "GENDER"), "fig_mann": ("MANN", "MAN"), "fig_kopf": ("KOPF", "HEAD"), "fig_hautton": ("HAUT", "SKIN"),
    "fig_haar": ("HAAR", "HAIR"), "fig_haarfarbe": ("HAARFARBE", "HAIR COLOR"), "fig_bart": ("BART", "BEARD"), "fig_bartfarbe": ("BARTFARBE", "BEARD COLOR"),
    "fig_brauen": ("BRAUEN", "BROWS"), "fig_augen": ("AUGEN", "EYES"), "fig_narbe": ("NARBE", "SCAR"), "fig_taetowierung": ("TÄTOWIERUNG", "TATTOO"),
    "fig_sommersprossen": ("SOMMERSPROSSEN", "FRECKLES"), "fig_alter": ("ALTER", "AGE"), "fig_schmutz": ("SCHMUTZ", "GRIME"),
    "fig_taetowierung2": ("TÄTOWIERUNG 2", "TATTOO 2"), "fig_taetowierung3": ("TÄTOWIERUNG 3", "TATTOO 3"),   # 27.10. drei Tattoos, je eigene Farbe
    "fig_tattoofarbe": ("FARBE", "COLOR"), "fig_tattoofarbe2": ("FARBE", "COLOR"), "fig_tattoofarbe3": ("FARBE", "COLOR"),
    "fig_drehen_l": ("‹ DREHEN", "‹ TURN"), "fig_drehen_r": ("DREHEN ›", "TURN ›"), "fig_gesicht": ("GESICHT", "FACE"), "fig_ganz": ("GANZ", "FULL"),
    "fig_reiter_koerper": ("KÖRPER", "BODY"), "fig_reiter_haar": ("HAAR", "HAIR"), "fig_reiter_zeichen": ("ZEICHEN", "MARKS"),   # 27.10. Reiter
    "fig_zufall": ("ZUFALL", "RANDOM"), "fig_name": ("NAME", "NAME"), "fig_name": ("NAME", "NAME"),
}
neu = dict(LABELS)
for datei, name_de, name_en in (("ash_figur_teile.csv", "name_de", "name_en"), ("ash_figur_farben.csv", "name_de", "name_en")):
    for r in csv.DictReader(open(os.path.join(TAB, datei), encoding="utf-8")):
        neu[f"figv_{r['row']}"] = (r[name_de], r[name_en] or r[name_de])
rows = list(csv.DictReader(open(UI, encoding="utf-8")))
index = {r["Key"]: r for r in rows}
geaendert = 0
for key, (de, en) in neu.items():
    if key in index:
        if (index[key]["de"], index[key]["en"]) != (de, en):
            index[key]["de"], index[key]["en"] = de, en; geaendert += 1
    else:
        rows.append({"Key": key, "de": de, "en": en}); geaendert += 1
with open(UI, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["Key", "de", "en"]); w.writeheader(); w.writerows(rows)
print(f"ASH-FIGURTEXTE {len(neu)} Schlüssel, {geaendert} neu/geändert, Tabelle jetzt {len(rows)} Zeilen")
