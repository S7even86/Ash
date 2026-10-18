# Führt quellen.tsv (alle verschiedenen Spieltexte) und die Übersetzungsblöcke uebersetzung_*.tsv zu woerterbuch.csv zusammen
# (quelle, en, de) und füllt damit texte.csv. Zusammengesetzte Texte werden nach Regeln gebildet statt einzeln übersetzt:
#   „X (gut)“ / „X (meisterhaft)“          -> en „X (Fine)“ / „X (Masterwork)“, de „X (gut)“ / „X (meisterhaft)“
#   „Bauplan: X“                            -> en „Blueprint: X“, de „Bauplan: X“
#   „<Text> Qualität: gut.“ / „… meisterhaft.“ -> Text übersetzt + „Quality: fine.“ / „Quality: masterwork.“
# Blockformat: id <Tab> en <Tab> de; „=“ heißt: wie die Quelle. Meldet Texte ohne Übersetzung. Läuft ohne Editor.
# Aufruf: python Tools/sprache/uebersetzung_bauen.py
import csv, glob, os, re

HIER = os.path.dirname(os.path.abspath(__file__))
QUAL = {"gut": ("Fine", "gut"), "meisterhaft": ("Masterwork", "meisterhaft")}
QUAL_SATZ = {"gut": ("Quality: fine.", "Qualität: gut."), "meisterhaft": ("Quality: masterwork.", "Qualität: meisterhaft.")}


def lesen():
    quellen = {}
    for z in open(os.path.join(HIER, "quellen.tsv"), encoding="utf-8"):
        t = z.rstrip("\n").split("\t")
        if len(t) >= 4:
            quellen[int(t[0])] = t[3].replace("\\\\'", "'").replace("\\'", "'")
    paare = {}
    for pfad in sorted(glob.glob(os.path.join(HIER, "uebersetzung_*.tsv"))):
        for z in open(pfad, encoding="utf-8"):
            t = z.rstrip("\n").split("\t")
            if len(t) == 3 and t[0].isdigit():
                q = quellen[int(t[0])]
                paare[q] = (q if t[1] == "=" else t[1], q if t[2] == "=" else t[2])
    return quellen, paare


def regel(q, paare, tiefe=0):
    if q in paare:
        return paare[q]
    if tiefe > 3:
        return None
    m = re.fullmatch(r"Bauplan:\s*(.*)", q)
    if m:
        if not m.group(1).strip():
            return None
        r = regel(m.group(1).strip(), paare, tiefe + 1)
        return (f"Blueprint: {r[0]}", f"Bauplan: {r[1]}") if r else None
    m = re.fullmatch(r"(.*) \((gut|meisterhaft)\)", q)
    if m:
        r = regel(m.group(1), paare, tiefe + 1)
        if not r:
            # Grundname nur als Teil eines übersetzten „(gut)“-Namens bekannt? Über die englische Fassung suchen.
            r = next(((e, d) for (e, d) in paare.values() if e == m.group(1) or d == m.group(1)), None)
        return (f"{r[0]} ({QUAL[m.group(2)][0]})", f"{r[1]} ({QUAL[m.group(2)][1]})") if r else None
    m = re.fullmatch(r"(.*) Qualität: (gut|meisterhaft)\.", q)
    if m:
        r = regel(m.group(1), paare, tiefe + 1)
        return (f"{r[0]} {QUAL_SATZ[m.group(2)][0]}", f"{r[1]} {QUAL_SATZ[m.group(2)][1]}") if r else None
    return None


def main():
    quellen, paare = lesen()
    fehlt = []
    woerter = {}
    for i, q in sorted(quellen.items()):
        r = regel(q, paare)
        if r:
            woerter[q] = r
        else:
            fehlt.append((i, q))
    with open(os.path.join(HIER, "woerterbuch.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["quelle", "en", "de"])
        for q, (e, d) in woerter.items():
            w.writerow([q, e, d])
    pfad = os.path.join(HIER, "texte.csv")
    zeilen = list(csv.DictReader(open(pfad, encoding="utf-8")))
    for z in zeilen:
        q = z["quelle"].replace("\\'", "'")
        if q in woerter:
            z["en"], z["de"] = woerter[q]
    with open(pfad, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(zeilen)
    print(f"woerterbuch.csv: {len(woerter)} von {len(quellen)} Texten übersetzt; texte.csv aktualisiert")
    for i, q in fehlt:
        print(f"  fehlt {i}: {q[:90]}")


if __name__ == "__main__":
    main()
