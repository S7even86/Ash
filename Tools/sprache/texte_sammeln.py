# Sammelt alle Spieltexte (NSLOCTEXT) aus den Tabellen-Abzügen Tools/ash_tables/DT_*.csv in die Arbeitsliste
# Tools/sprache/texte.csv: je Text Tabelle, Zeile, Spalte, Namensraum, Schlüssel, heutige Quelle, erkannte Sprache, en, de.
# Vorhandene Einträge in texte.csv (en/de schon ausgefüllt) bleiben erhalten; neue kommen dazu. Läuft ohne Editor.
# Aufruf: python Tools/sprache/texte_sammeln.py   (Plan docs/superpowers/plans/2026-10-19-einstellungen-render-sprache.md, Aufgabe 3)
import csv, glob, os, re

HIER = os.path.dirname(os.path.abspath(__file__))
TABELLEN = os.path.join(HIER, "..", "ash_tables")
ZIEL = os.path.join(HIER, "texte.csv")
SPALTEN = ["tabelle", "zeile", "spalte", "ns", "key", "quelle", "sprache", "en", "de"]
csv.field_size_limit(10**9)

NSLOC = re.compile(r'NSLOCTEXT\(\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*\)')
DE = set("der die das und ein eine einen nicht mit für von zu ist im am auf aus bei nach oder wird werden kann mehr noch auch nur "
         "sehr sich dem den des wie wenn aber schon zum zur über unter dir dich deine dein du".split())
EN = set("the and a an of to is in on for with from by or can be will more only very this that it its your you are has "
         "into used use when while".split())


def sprache(s):
    if not s.strip() or re.fullmatch(r"[\W\d_]+", s):
        return ""
    if re.search("[äöüÄÖÜß]", s):
        return "de"
    w = re.findall(r"[A-Za-z]+", s.lower())
    d, e = sum(x in DE for x in w), sum(x in EN for x in w)
    return "de" if d > e else "en" if e > d else "?"


def main():
    alt = {}
    if os.path.exists(ZIEL):
        for r in csv.DictReader(open(ZIEL, encoding="utf-8")):
            alt[(r["ns"], r["key"])] = r
    neu = []
    for pfad in sorted(glob.glob(os.path.join(TABELLEN, "DT_*.csv"))):
        rows = list(csv.reader(open(pfad, encoding="utf-8-sig")))
        if not rows:
            continue
        kopf, tab = rows[0], os.path.basename(pfad)[:-4]
        for r in rows[1:]:
            for i, zelle in enumerate(r):
                for m in NSLOC.finditer(zelle.replace('""', '"')):
                    ns, key, q = (x.replace('\\"', '"').replace("\\'", "'") for x in m.groups())
                    s = sprache(q)
                    if not s:
                        continue
                    a = alt.get((ns, key), {})
                    neu.append({"tabelle": tab, "zeile": r[0], "spalte": kopf[i] if i < len(kopf) else str(i), "ns": ns,
                                "key": key, "quelle": q, "sprache": s,
                                "en": a.get("en") or (q if s == "en" else ""), "de": a.get("de") or (q if s == "de" else "")})
    with open(ZIEL, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SPALTEN, lineterminator="\n")
        w.writeheader()
        w.writerows(neu)
    offen_en = sum(1 for x in neu if not x["en"])
    offen_de = sum(1 for x in neu if not x["de"])
    print(f"texte.csv: {len(neu)} Texte, ohne en {offen_en}, ohne de {offen_de}")


if __name__ == "__main__":
    main()
