# Trägt die Übersetzungen in Ash/Content/Localization/Game/{en,de}/Game.po ein (nach „lokalisierung.sh sammeln“):
#   Quellen: Tools/sprache/woerterbuch.csv (Tabellentexte: quelle, en, de) und Tools/ash_tables/ash_ui_strings.csv (Menüs: de, en).
#   Zuordnung über den Ausgangstext: in en/Game.po ist das msgid; in de/Game.po steht als msgid die englische Fassung beim Sammeln,
#   darum gilt dort der Ausgangstext aus en/Game.po mit gleichem msgctxt (Fix 28.10.: vorher blieben 340 Texte trotz Wörterbuch
#   englisch, z. B. „Manacost: 15“). Nicht gefundene Texte, deren Ausgangssprache nicht zur Ziel-Sprache passt, landen in
#   Tools/sprache/offen.csv (Arbeitsliste für die nächste Übersetzungsrunde); in der passenden Sprache bleibt msgstr leer (= Quelle).
# Aufruf: python Tools/sprache/po_fuellen.py   danach: bash Tools/sprache/lokalisierung.sh uebersetzen
import csv, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
PO = "G:/Game/Ash/Content/Localization/Game/{}/Game.po"
sys.path.insert(0, HIER)
from texte_sammeln import sprache  # noqa: E402  gleiche Spracherkennung wie die Sammlung


def po_lesen(pfad):
    """Liste von Einträgen: dict(kopf=[Zeilen vor msgctxt], ctxt, id, str)."""
    eintraege, kopf, cur, feld = [], [], None, None
    for z in open(pfad, encoding="utf-8-sig"):
        z = z.rstrip("\n")
        m = re.match(r'^(msgctxt|msgid|msgstr) "(.*)"$', z)
        if m:
            if m.group(1) == "msgctxt" or (m.group(1) == "msgid" and cur is None):
                cur = {"kopf": kopf, "ctxt": None, "id": "", "str": ""}
                kopf = []
                eintraege.append(cur)
            feld = {"msgctxt": "ctxt", "msgid": "id", "msgstr": "str"}[m.group(1)]
            cur[feld] = m.group(2)
        elif z.startswith('"') and cur is not None and feld:
            cur[feld] += z[1:-1]
        else:
            if z == "" and cur is not None:
                cur, feld = None, None
            kopf.append(z)
    return eintraege, kopf


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")


def unesc(s):
    return re.sub(r'\\(.)', lambda m: {"n": "\n", "r": "\r", "t": "\t"}.get(m.group(1), m.group(1)), s)


def po_schreiben(pfad, eintraege, rest):
    with open(pfad, "w", encoding="utf-8-sig", newline="\n") as f:
        for e in eintraege:
            for k in e["kopf"]:
                f.write(k + "\n")
            if e["ctxt"] is not None:
                f.write(f'msgctxt "{e["ctxt"]}"\n')
            f.write(f'msgid "{e["id"]}"\nmsgstr "{e["str"]}"\n')
        for k in rest:
            f.write(k + "\n")


def main():
    w = {}
    for r in csv.DictReader(open(os.path.join(HIER, "woerterbuch.csv"), encoding="utf-8")):
        w[r["quelle"]] = {"en": r["en"], "de": r["de"]}
    for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_ui_strings.csv", encoding="utf-8")):
        w.setdefault(r["de"], {"en": r["en"], "de": r["de"]})
    # Nach Textanfang (uebersetzung_ui.tsv): kurze Anfänge (< 15 Zeichen) nur bei genauer Gleichheit; „ / “ steht für Zeilenumbruch,
    # „\n“ in der Übersetzung wird ein Umbruch, „§Q“ wird die Qualität aus dem Ausgangstext (gut/meisterhaft).
    anfaenge = []
    for z in open(os.path.join(HIER, "uebersetzung_ui.tsv"), encoding="utf-8"):
        t = z.rstrip("\n").split("\t")
        if len(t) == 3 and not z.startswith("#"):
            anfaenge.append(t)

    def nach_anfang(q):
        flach = q.replace("\r", "").replace("\n", " / ")
        for a, en, de in anfaenge:
            if flach == a or (len(a) >= 15 and flach.startswith(a)):
                gut = "meisterhaft" not in q
                ersetze = lambda s: q if s == "=" else s.replace("\\n", "\n").replace(
                    "§Q", ("fine" if gut else "masterwork") if s is en else ("gut" if gut else "meisterhaft"))
                return {"en": ersetze(en), "de": ersetze(de)}
        return None
    offen, zahl = {}, {}
    quelle_von = {e["ctxt"]: unesc(e["id"]) for e in po_lesen(PO.format("en"))[0] if e["id"]}
    for kultur in ("en", "de"):
        eintraege, rest = po_lesen(PO.format(kultur))
        n_gesetzt = 0
        for e in eintraege:
            if not e["id"]:
                continue
            q = quelle_von.get(e["ctxt"], unesc(e["id"])) if kultur == "de" else unesc(e["id"])
            t = w.get(q) or nach_anfang(q)
            if t and t[kultur] and t[kultur] != q:
                e["str"] = esc(t[kultur])
                n_gesetzt += 1
            elif t:
                e["str"] = ""
            else:
                s = sprache(q)
                if s and s != "?" and s != kultur:
                    ort = next((k[3:].strip() for k in e["kopf"] if k.startswith("#: ")), "")
                    offen.setdefault(q, [q, "", "", ort])[1 if kultur == "en" else 2] = "fehlt"
        po_schreiben(PO.format(kultur), eintraege, rest)
        zahl[kultur] = (len(eintraege), n_gesetzt)
    with open(os.path.join(HIER, "offen.csv"), "w", encoding="utf-8", newline="") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(["quelle", "en", "de", "ort"])
        cw.writerows(sorted(offen.values(), key=lambda x: x[3]))
    for k, (n, g) in zahl.items():
        print(f"{k}: {n} Einträge, {g} Übersetzungen gesetzt")
    print(f"offen.csv: {len(offen)} Texte ohne passende Fassung (Ausgangssprache passt nicht zur Zielsprache)")


if __name__ == "__main__":
    main()
