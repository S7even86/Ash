"""Ergänzt ash_st_texte.csv um Zeilen mit dem englischen Quelltext als Schlüssel (für AshT(Quelle) in den Graphen).

Warum: Viele Texte laufen zur Laufzeit als Zeichenkette (Einstellungszeilen, Meldungen, Händler). AshT sucht den Schlüssel = englischer
Text in ST_AshUI und fällt sonst auf den Text selbst zurück (Zahlen, Namen). Gleiches Englisch mit verschiedenem Deutsch bleibt ohne
Quell-Schlüssel (Liste „mehrdeutig“), dort braucht es den sprechenden Schlüssel.
Aufruf: python -I Tools/ash_tables/ash_st_quelle_als_key.py   (schreibt die Datei neu, sprechende Schlüssel bleiben unverändert)
"""
import csv
import io
import sys

DATEI = "G:/Game/Tools/ash_tables/ash_st_texte.csv"
QUELLE = "src:"   # Präfix der Quell-Schlüssel, damit sie nie mit sprechenden Schlüsseln (frame.backpack …) kollidieren


def bauen(zeilen):
    sprechend = [z for z in zeilen if not z["Key"].startswith(QUELLE)]
    de_je_en = {}
    for z in sprechend:
        de_je_en.setdefault(z["SourceString"], set()).add(z["de"])
    eindeutig = {en: next(iter(de)) for en, de in de_je_en.items() if len(de) == 1 and en.strip()}
    mehrdeutig = sorted(en for en, de in de_je_en.items() if len(de) > 1)
    alt = [z for z in zeilen if z["Key"].startswith(QUELLE)]   # vorhandene src:-Zeilen bleiben (z. B. Gegenstandsnamen des Planers)
    da = {z["Key"] for z in alt}
    neu = sprechend + alt + [{"Key": QUELLE + en, "SourceString": en, "de": de} for en, de in sorted(eindeutig.items()) if QUELLE + en not in da]
    return neu, mehrdeutig


def selbstpruefung():
    z = [{"Key": "a.x", "SourceString": "Chest", "de": "Kiste"}, {"Key": "b.y", "SourceString": "Chest", "de": "Brust"},
         {"Key": "c.z", "SourceString": "Back", "de": "Zurück"}, {"Key": "src:Old", "SourceString": "Old", "de": "Alt"}]
    neu, mehr = bauen(z)
    assert mehr == ["Chest"], mehr
    assert [r["Key"] for r in neu] == ["a.x", "b.y", "c.z", "src:Old", "src:Back"], neu
    print("Selbstprüfung grün")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    selbstpruefung()
    zeilen = list(csv.DictReader(open(DATEI, encoding="utf-8")))
    neu, mehr = bauen(zeilen)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=["Key", "SourceString", "de"], lineterminator="\n")
    w.writeheader()
    w.writerows({k: r[k] for k in ("Key", "SourceString", "de")} for r in neu)
    open(DATEI, "w", encoding="utf-8", newline="").write(out.getvalue())
    print(f"{len(neu)} Zeilen, davon {sum(r['Key'].startswith(QUELLE) for r in neu)} Quell-Schlüssel; mehrdeutig ({len(mehr)}): {mehr[:20]}")
