# Ressourcen-Sichtung: Nummernliste mit Leistungs-Urteil aus den Werte-Dateien von Tools/lager_ressourcen_karte.py (S7even 16.10.).
# Aufruf (normales Python, kein Editor):  python Tools/ressourcen_sichtung_liste.py  -> docs/reference/ressourcen-sichtung-karten.md
import json

QUELLE = "G:/AshLager/AshLager/Saved/ressourcen_{}.json"
ZIEL = "G:/Game/docs/reference/ressourcen-sichtung-karten.md"


def foliage(e):
    # ponytail: feste Schwellen aus Erfahrungswerten, nach der ersten fps-Messung auf der Testfläche nachstellen
    tex, mats = e.get("max_textur") or 0, e.get("materialien") or 0
    if e.get("skelett"):
        return "Waldtest"
    if e["nanite"]:
        nt = e.get("nanite_dreiecke") or e["dreiecke"] or 0
        note = "✔✔" if nt <= 200_000 else "✔" if nt <= 1_000_000 else "⚠"
    else:
        lods, t = e["lods"] or 0, e["dreiecke"] or 0
        note = "✔✔" if lods >= 3 and t <= 20_000 else "✔" if lods >= 2 and t <= 50_000 else "✘"
    if note == "✔✔" and (tex > 4096 or mats > 3):
        note = "✔"
    return note


def kollision(e):
    if e.get("kollision_einfach") is None and e.get("kollision_konvex") is None and not e.get("komplex_als_einfach"):
        return "?"   # nicht gemessen (Lauf ohne Grafik vor dem 16.10.-Abend)
    if (e.get("kollision_einfach") or 0) + (e.get("kollision_konvex") or 0) > 0:
        return "ja"
    return "Netz" if e.get("komplex_als_einfach") else "fehlt"


def zahl(v):
    return "–" if v in (None, 0) else f"{v:,}".replace(",", ".")


def check():
    assert foliage({"nanite": True, "nanite_dreiecke": 12978, "dreiecke": 2184, "max_textur": 2048, "materialien": 1}) == "✔✔"
    assert foliage({"nanite": True, "nanite_dreiecke": 3_000_000, "dreiecke": 9, "max_textur": 2048, "materialien": 1}) == "⚠"
    assert foliage({"nanite": False, "lods": 1, "dreiecke": 34000, "max_textur": 2048, "materialien": 1}) == "✘"
    assert foliage({"nanite": True, "nanite_dreiecke": 5000, "dreiecke": 1, "max_textur": 8192, "materialien": 1}) == "✔"
    assert kollision({"kollision_einfach": 0, "kollision_konvex": 2}) == "ja" and kollision({}) == "?"
    assert kollision({"kollision_einfach": 0, "kollision_konvex": 0}) == "fehlt"


def main():
    check()
    out = ["# Ressourcen-Sichtung: Nummern auf den Lager-Karten (16.10.2026, zweite Runde)", "",
           "Karten im Lager: `/Game/Sichtung/L_Sichtung_7_Holz` und `/Game/Sichtung/L_Sichtung_8_Stein` (gebaut mit `Tools/lager_ressourcen_karte.py`,",
           "Pack-Liste `Tools/ressourcen_sichtung_packs.json`, diese Liste aus `Tools/ressourcen_sichtung_liste.py`). Neue Packs stehen hinten (Name beginnt mit NEU),",
           "die alten Nummern sind gleich geblieben.", "",
           "**Spalten (alles im Lager gemessen):** Nanite-Dr. = echtes Nanite-Netz; LOD0-Dr. = Ersatzmodell bzw. Modell ohne Nanite; Mat. = Material-Plätze",
           "(ohne Nanite je ein Zeichenaufruf); Textur = größte Textur in Pixeln; Kollision ja = eigene einfache Kollision, Netz = Kollision aus dem Modell selbst,",
           "fehlt = für einen Abbau-Blueprint nachrüsten.", "",
           "**Foliage-Urteil:** ✔✔ Nanite bis 200 000 Dreiecke bzw. ohne Nanite ab 3 LODs und bis 20 000; ✔ Nanite bis 1 Mio. bzw. 2 LODs und bis 50 000,",
           "oder 8K-Texturen/viele Materialien; ⚠ Nanite über 1 Mio.; ✘ ohne Nanite mit zu wenigen LODs (vor Foliage Nanite einschalten).", ""]
    for gruppe, titel in (("holz", "Holz"), ("stein", "Stein und Erz")):
        daten = json.load(open(QUELLE.format(gruppe), encoding="utf-8"))
        out += [f"## {titel} ({len(daten)} Modelle)", "", "### Packs im Überblick", "",
                "| Pack | Nummern | Foliage ✔✔ | Kollision vorhanden | 8K-Texturen |", "|---|---|---|---|---|"]
        packs = {}
        for e in daten:
            packs.setdefault(e["pack"], []).append(e)
        for p, es in packs.items():
            out.append(f"| {p} | {es[0]['nr']}–{es[-1]['nr']} | {sum(foliage(e) == '✔✔' for e in es)}/{len(es)} | "
                       f"{sum(kollision(e) in ('ja', 'Netz') for e in es)}/{len(es)} | {sum((e.get('max_textur') or 0) > 4096 for e in es)} |")
        out += ["", "### Alle Nummern", "",
                "| Nr | Pack | Modell | Nanite | Nanite-Dr. | LODs | LOD0-Dr. | Mat. | Textur | Kollision | Höhe cm | Foliage |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for e in daten:
            out.append(f"| {e['nr']} | {e['pack']} | {e['name']} | {'ja' if e['nanite'] else 'nein'} | {zahl(e.get('nanite_dreiecke'))} | {e['lods'] if e['lods'] is not None else '–'} | "
                       f"{zahl(e['dreiecke'])} | {e.get('materialien', '–')} | {zahl(e.get('max_textur'))} | {kollision(e)} | {e['hoehe_cm']} | {foliage(e)} |")
        out.append("")
    open(ZIEL, "w", encoding="utf-8").write("\n".join(out))
    print("geschrieben:", ZIEL)


if __name__ == "__main__":
    main()
