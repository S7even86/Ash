"""Sammel-Skript für den Skill projekt-aktualisieren.

Liest docs/STAND.md, docs/ROADMAP.md und den Git-Verlauf und gibt einen kurzen
Bericht als Markdown aus. Ändert keine Datei im Repo.

Aufruf:
  python Tools/stand/abgleich.py                    Bericht für heute
  python Tools/stand/abgleich.py --heute 2026-10-23 Bericht für ein festes Datum
  python Tools/stand/abgleich.py --selbsttest       eingebauter Test
"""
import argparse
import datetime as dt
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
GRENZE_ZEICHEN = 400
FERTIG_TAGE = 14
OHNE_PFLEGE_TAGE = 7
# Kapitel-Stichwörter für die Zuordnung der Commits. Beginnt ein neues Kapitel, hier ergänzen.
STICHWOERTER = ["Pflege", "Bogen", "Schwert", "Faust", "Kampf", "Werkzeug", "Pflanzen", "Bäume", "Holz",
                "Rohstoffe", "Stein", "Erz", "Kadaver", "Schmiede", "Werkbank", "Bauen", "Speichern",
                "Ausdauer", "Schaden", "Klettern", "Animation", "Figur", "MetaHuman", "Wasser",
                "Einstellungen", "STAND", "Prüfseite", "Roadmap"]

DATUM = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4})?")
FRIST = re.compile(r"\b(?:bis|endet|Frist|Ende)\b[^\d\n]{0,20}(\d{1,2})\.(\d{1,2})\.(\d{4})?", re.I)
LINK = re.compile(r"\]\(([^)\s]+)\)")
SEITE = re.compile(r"https://claude\.ai/artifact/[A-Za-z0-9]+")
PFLEGE = re.compile(r"Letzte Pflege:\s*(\d{1,2})\.(\d{1,2})\.(\d{4})")
EINTRAG = re.compile(r"^(?:- |\d+[a-z]?\. )")


@dataclass
class Eintrag:
    abschnitt: str
    zeile: int
    text: str


def lese_eintraege(text):
    """Jede Zeile, die mit '- ' oder einer Nummer wie '8.' / '8a.' beginnt, ist ein Eintrag."""
    abschnitt, out = "", []
    for i, z in enumerate(text.splitlines(), 1):
        if z.startswith("## "):
            abschnitt = z[3:].strip()
        elif EINTRAG.match(z):
            out.append(Eintrag(abschnitt, i, z))
    return out


def _datum(tag, monat, jahr, heute):
    try:
        return dt.date(int(jahr) if jahr else heute.year, int(monat), int(tag))
    except ValueError:
        return None


def letzte_pflege(text):
    m = PFLEGE.search(text)
    return dt.date(int(m[3]), int(m[2]), int(m[1])) if m else None


def fristen(eintraege, heute):
    """Einträge mit 'bis/endet/Frist/Ende <Datum>' in der Vergangenheit, je Eintrag die erste solche Frist.
    Der Abschnitt „Fertig“ zählt nicht: dort beschreibt „bis 20.10.“ Erledigtes, keine Frist."""
    out = []
    for e in eintraege:
        if e.abschnitt.startswith("Fertig"):
            continue
        for m in FRIST.finditer(e.text):
            d = _datum(m[1], m[2], m[3], heute)
            if d and d < heute:
                out.append((e, d))
                break
    return out


def alte_fertig(eintraege, heute, tage=FERTIG_TAGE):
    """Fertig-Zeilen älter als `tage`. Es zählt das späteste Datum am Zeilenanfang (Bereiche wie 13.–14.10.).
    Drittes Feld: ob die Zeile einen Kapitel-Bericht unter analysis/ verlinkt."""
    out = []
    for e in eintraege:
        if not e.abschnitt.startswith("Fertig"):
            continue
        daten = [d for d in (_datum(*m.groups(), heute) for m in DATUM.finditer(e.text[:30])) if d]
        if daten and (heute - max(daten)).days > tage:
            out.append((e, max(daten), "](analysis/" in e.text))
    return out


def zu_lang(eintraege, grenze=GRENZE_ZEICHEN):
    return [e for e in eintraege if len(e.text) > grenze]


def tote_links(text, basis):
    """Markdown-Verweise auf Dateien relativ zu `basis`, die es nicht gibt. Sprungmarken werden abgeschnitten."""
    out = []
    for i, z in enumerate(text.splitlines(), 1):
        for m in LINK.finditer(z):
            ziel = m[1].split("#")[0]
            if not ziel or ziel.startswith(("http:", "https:", "mailto:")):
                continue
            if not (basis / ziel).exists():
                out.append((i, ziel))
    return out


def pruefseiten(text):
    return list(dict.fromkeys(SEITE.findall(text)))


def seit_datum(stand_text, heute):
    """Ab wann Commits zählen: der Tag nach der letzten Pflege (der Pflegetag ist schon abgeglichen)."""
    pflege = letzte_pflege(stand_text)
    return pflege + dt.timedelta(days=1) if pflege else heute - dt.timedelta(days=OHNE_PFLEGE_TAGE)


def _entschluessle(roh):
    """Git-Ausgabe als Text, kaputte Bytes werden ersetzt statt abzubrechen."""
    return roh.decode("utf-8", errors="replace")


def commits_seit(datum, cwd=ROOT):
    """Liste [kurz-hash, datum, betreff] oder None, wenn Git nicht lesbar ist."""
    try:
        r = subprocess.run(["git", "log", f"--since={datum.isoformat()} 00:00", "--format=%h%x09%ad%x09%s",
                            "--date=short"], cwd=cwd, capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return [z.split("\t", 2) for z in _entschluessle(r.stdout).splitlines() if z.count("\t") >= 2]


def ordne(commits, stichwoerter=STICHWOERTER):
    """Erstes Stichwort, das als ganzes Wort im Betreff steht (Schießstand ist nicht STAND, Erzeuger nicht Erz)."""
    gruppen = {}
    for c in commits:
        wort = next((w for w in stichwoerter if re.search(rf"\b{re.escape(w)}\b", c[2], re.I)), "ohne Zuordnung")
        gruppen.setdefault(wort, []).append(c)
    return gruppen


def _kurz(text, n):
    return text if len(text) <= n else text[:n] + " …"


def bericht(heute, stand_text, roadmap_text, commits, basis=DOCS):
    e = lese_eintraege(stand_text)
    pflege = letzte_pflege(stand_text)
    z = [f"# Abgleich {heute.isoformat()}", "",
         f"Letzte Pflege laut STAND: {pflege.isoformat() if pflege else f'fehlt, nehme die letzten {OHNE_PFLEGE_TAGE} Tage'}",
         "", "## Commits seit der letzten Pflege"]
    if commits is None:
        z.append("- Git-Verlauf nicht lesbar.")
    elif not commits:
        z.append("- keine")
    else:
        for wort, cs in ordne(commits).items():
            z.append(f"- **{wort}** ({len(cs)})")
            z += [f"  - {h} {d} {_kurz(s, 110)}" for h, d, s in cs]
    z += ["", "## Abgelaufene Fristen"]
    z += [f"- Zeile {x.zeile} ({x.abschnitt}), Frist {d.strftime('%d.%m.')}: {_kurz(x.text, 100)}"
          for x, d in fristen(e, heute)] or ["- keine"]
    z += ["", "## Alte Fertig-Einträge"]
    z += [f"- Zeile {x.zeile}, {d.strftime('%d.%m.')}, Bericht verlinkt: {'ja' if b else 'nein'}: {_kurz(x.text, 80)}"
          for x, d, b in alte_fertig(e, heute)] or ["- keine"]
    z += ["", "## Zu lange Einträge"]
    z += [f"- Zeile {x.zeile} ({x.abschnitt}), {len(x.text)} Zeichen: {_kurz(x.text, 80)}"
          for x in zu_lang(e)] or ["- keine"]
    z += ["", "## Tote Verweise"]
    tote = [f"- STAND.md Zeile {i}: {ziel}" for i, ziel in tote_links(stand_text, basis)]
    tote += [f"- ROADMAP.md Zeile {i}: {ziel}" for i, ziel in tote_links(roadmap_text, basis)]
    z += tote or ["- keine"]
    z += ["", "## Prüfseiten"]
    z += [f"- {u}" for u in pruefseiten(stand_text + "\n" + roadmap_text)] or ["- keine"]
    return "\n".join(z)


BEISPIEL = """# Stand
- Letzte Pflege: 01.10.2026 (Probe).
## Wartet auf S7even
- Sale bis 17.10. 23 Uhr: kaufen.
- Frist bis 30.10. für etwas Späteres.
- Seite https://claude.ai/artifact/AbC123 prüfen.
- LANG
## Fertig (kurz, neueste oben)
- 20.10. Neu fertig.
- 22.10. Gesichert bis 20.10. (keine Frist, nur Fertig)
- 13.–14.10. Bereich [Bericht](analysis/da.md#teil)
- 08.10. Alt fertig → [Liste](tests/gibt-es-nicht.md)
- 07.10. Mit Bericht [da](analysis/da.md)
- 05./06.10. Doppel ohne Bericht
- 31.02. Unsinn
"""


def selbsttest():
    heute = dt.date(2026, 10, 23)
    text = BEISPIEL.replace("LANG", "x" * 450)
    e = lese_eintraege(text)
    assert letzte_pflege(text) == dt.date(2026, 10, 1)
    assert letzte_pflege("ohne Datum") is None
    f = fristen(e, heute)
    assert [x[1] for x in f] == [dt.date(2026, 10, 17)], f
    alt = alte_fertig(e, heute)
    assert [(x[1], x[2]) for x in alt] == [
        (dt.date(2026, 10, 8), False), (dt.date(2026, 10, 7), True), (dt.date(2026, 10, 6), False)], alt
    assert len(zu_lang(e)) == 1
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "analysis").mkdir()
        (Path(d) / "analysis" / "da.md").write_text("x", encoding="utf-8")
        tl = tote_links(text, Path(d))
        assert [x[1] for x in tl] == ["tests/gibt-es-nicht.md"], tl
        b = bericht(heute, text, "", [["a1", "2026-10-22", "Schwert: Kombo"]], basis=Path(d))
        assert "## Abgelaufene Fristen" in b and "Schwert" in b and "tests/gibt-es-nicht.md" in b
        assert commits_seit(heute, cwd=Path(d)) is None
    assert pruefseiten(text) == ["https://claude.ai/artifact/AbC123"]
    g = ordne([["a1", "2026-10-22", "Schwert: Kombo"], ["b2", "2026-10-22", "Kleinkram"]])
    assert set(g) == {"Schwert", "ohne Zuordnung"}
    # Wortanfang zählt: Schießstand ist nicht STAND, Erzeuger ist nicht Erz; Pflege-Commits haben eigenes Stichwort.
    g2 = ordne([["c", "d", "Schießstand im Raum"], ["e", "d", "Erzeuger-Skript"], ["f", "d", "Projekt-Pflege: Skill in STAND"]])
    assert {k: len(v) for k, v in g2.items()} == {"ohne Zuordnung": 2, "Pflege": 1}, g2
    # Kaputte Bytes im Git-Verlauf brechen nicht ab.
    assert "�" in _entschluessle(bytes([97, 9, 98, 9, 99, 255]))
    # Der Pflegetag selbst ist schon abgeglichen, es zählt der Tag danach.
    assert seit_datum(text, heute) == dt.date(2026, 10, 2)
    assert seit_datum("ohne Datum", heute) == heute - dt.timedelta(days=OHNE_PFLEGE_TAGE)
    print("Selbsttest bestanden.")


def main():
    ap = argparse.ArgumentParser(description="Sammelt Fakten für den Abgleich von STAND und Roadmap.")
    ap.add_argument("--heute", help="Datum JJJJ-MM-TT statt heute")
    ap.add_argument("--selbsttest", action="store_true", help="eingebauten Test laufen lassen")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.selbsttest:
        selbsttest()
        return
    heute = dt.date.fromisoformat(a.heute) if a.heute else dt.date.today()
    stand = (DOCS / "STAND.md").read_text(encoding="utf-8")
    rp = DOCS / "ROADMAP.md"
    roadmap = rp.read_text(encoding="utf-8") if rp.exists() else ""
    print(bericht(heute, stand, roadmap, commits_seit(seit_datum(stand, heute))))


if __name__ == "__main__":
    main()
