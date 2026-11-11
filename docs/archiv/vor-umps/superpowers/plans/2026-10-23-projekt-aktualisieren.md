# Skill „projekt-aktualisieren“ – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Ziel:** Ein Skill, der auf Zuruf STAND.md und eine neue ROADMAP.md mit dem echten Projektstand abgleicht, aufräumt und eine Übersichtsseite mit Abhak-Liste neu veröffentlicht.

**Aufbau:** Ein Python-Skript sammelt nur Fakten (Commits, Fristen, alte und lange Einträge, tote Verweise, Prüfseiten) und gibt einen Markdown-Bericht aus. Der Skill beschreibt, wie Claude daraus STAND.md und ROADMAP.md ändert. Die Übersichtsseite ist eine feste HTML-Vorlage, die ihre Inhalte aus einer mitveröffentlichten JSON-Datei liest und Antworten im Seitenspeicher ablegt.

**Werkzeuge:** Python 3.14 (nur Standardbibliothek), Git, Artifact-Tool mit `db`-Fähigkeit, ArtifactData-Tool.

**Entwurf:** `docs/superpowers/specs/2026-10-23-projekt-aktualisieren-design.md`

## Global Constraints

- Alles auf Deutsch, auch Kommentare im Skript. Bezeichner im Code dürfen deutsch sein wie in den übrigen `Tools/`-Skripten.
- Das Sammel-Skript ändert keine Datei im Repo.
- Grenzwerte: Eintrag zu lang ab **400 Zeichen**, „Fertig“-Eintrag alt ab **14 Tagen**, ohne „Letzte Pflege“ gelten die **letzten 7 Tage**.
- Ein Datum ohne Jahr wie „17.10.“ gilt als Datum im laufenden Jahr.
- Kein Löschen von Dateien. Unterlagen nur mit `git mv` nach `docs/archiv/`. Vorher mit `git ls-files` prüfen, ob die Datei im Repo liegt.
- `Ash/Content` und der Editor werden nie angefasst.
- Nur eigene Dateien committen. Kein `git stash`, kein `git checkout` auf Dateien mit fremden Änderungen. Vor jedem Commit `git fetch` und `git status`.
- Kein Pushen ohne ausdrücklichen Auftrag von S7even.
- Windows-Pfade in Bash-Heredocs gehen kaputt: immer `/` verwenden.
- Commit-Nachrichten enden mit `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **Datumsbereiche in „Fertig“-Zeilen** wie „13.–14.10.“ oder „05./06.10.“: Es zählt das spätere Datum. Test in Aufgabe 1.
2. **Ungültiges Datum** wie „31.02.“: wird übersprungen, das Skript stürzt nicht ab. Test in Aufgabe 1.
3. **Verweise mit Sprungmarke** wie `analysis/da.md#teil`: gelten als lebendig, wenn die Datei existiert. Test in Aufgabe 1.
4. **Git nicht lesbar** (kein Repo, `git` fehlt): Der Bericht meldet „Git-Verlauf nicht lesbar“ statt abzustürzen. Test in Aufgabe 1.
5. **Paralleler Chat ändert STAND zwischen Lesen und Schreiben:** Jede Änderung ersetzt nur einen Textanker, der genau einmal vorkommt, sonst bricht sie ab. Regel im Skill (Aufgabe 4), angewendet in Aufgabe 3.

---

### Aufgabe 1: Sammel-Skript mit Selbsttest

**Files:**
- Create: `Tools/stand/abgleich.py`

**Interfaces:**
- Consumes: nichts.
- Produces: Kommandozeile `python Tools/stand/abgleich.py [--heute JJJJ-MM-TT] [--selbsttest]`. Ausgabe ist ein Markdown-Bericht mit den Abschnitten `## Commits seit der letzten Pflege`, `## Abgelaufene Fristen`, `## Alte Fertig-Einträge`, `## Zu lange Einträge`, `## Tote Verweise`, `## Prüfseiten`. Aufgabe 4 verweist auf genau diese Überschriften.

- [ ] **Schritt 1: Skript mit Selbsttest und leeren Funktionen anlegen**

Datei `Tools/stand/abgleich.py`:

```python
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
STICHWOERTER = ["Bogen", "Schwert", "Faust", "Kampf", "Werkzeug", "Pflanzen", "Bäume", "Holz",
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
    raise NotImplementedError


def letzte_pflege(text):
    raise NotImplementedError


def fristen(eintraege, heute):
    raise NotImplementedError


def alte_fertig(eintraege, heute, tage=FERTIG_TAGE):
    raise NotImplementedError


def zu_lang(eintraege, grenze=GRENZE_ZEICHEN):
    raise NotImplementedError


def tote_links(text, basis):
    raise NotImplementedError


def pruefseiten(text):
    raise NotImplementedError


def commits_seit(datum, cwd=ROOT):
    raise NotImplementedError


def ordne(commits, stichwoerter=STICHWOERTER):
    raise NotImplementedError


def bericht(heute, stand_text, roadmap_text, commits, basis=DOCS):
    raise NotImplementedError


BEISPIEL = """# Stand
- Letzte Pflege: 01.10.2026 (Probe).
## Wartet auf S7even
- Sale bis 17.10. 23 Uhr: kaufen.
- Frist bis 30.10. für etwas Späteres.
- Seite https://claude.ai/artifact/AbC123 prüfen.
- LANG
## Fertig (kurz, neueste oben)
- 20.10. Neu fertig.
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
    seit = letzte_pflege(stand) or heute - dt.timedelta(days=OHNE_PFLEGE_TAGE)
    print(bericht(heute, stand, roadmap, commits_seit(seit)))


if __name__ == "__main__":
    main()
```

- [ ] **Schritt 2: Selbsttest laufen lassen, er muss scheitern**

Run: `python Tools/stand/abgleich.py --selbsttest`
Expected: Abbruch mit `NotImplementedError` aus `lese_eintraege`.

- [ ] **Schritt 3: Funktionen ausfüllen**

Ersetze die zehn Funktionen mit `raise NotImplementedError` durch:

```python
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
    """Einträge mit 'bis/endet/Frist/Ende <Datum>' in der Vergangenheit, je Eintrag die erste solche Frist."""
    out = []
    for e in eintraege:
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


def commits_seit(datum, cwd=ROOT):
    """Liste [kurz-hash, datum, betreff] oder None, wenn Git nicht lesbar ist."""
    try:
        r = subprocess.run(["git", "log", f"--since={datum.isoformat()}", "--format=%h%x09%ad%x09%s",
                            "--date=short"], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                           check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return [z.split("\t", 2) for z in r.stdout.splitlines() if z.count("\t") >= 2]


def ordne(commits, stichwoerter=STICHWOERTER):
    gruppen = {}
    for c in commits:
        wort = next((w for w in stichwoerter if w.lower() in c[2].lower()), "ohne Zuordnung")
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
```

- [ ] **Schritt 4: Selbsttest laufen lassen, er muss bestehen**

Run: `python Tools/stand/abgleich.py --selbsttest`
Expected: `Selbsttest bestanden.`

- [ ] **Schritt 5: Echten Bericht einmal ansehen**

Run: `python Tools/stand/abgleich.py > "<Arbeitsordner von Claude>/abgleich-probe.md"` und die Datei lesen.
Expected: Alle sechs Abschnitte sind da. Unter „Abgelaufene Fristen“ stehen keine Fab-Sale-Zeilen mehr (am 21.10. gestrichen). Unter „Commits“ erscheint „Schwert“ mit Commits seit dem 17.10. Unter „Zu lange Einträge“ stehen mehrere Zeilen aus „Läuft gerade“ und „Wartet auf S7even“. Fällt ein Abschnitt offensichtlich falsch aus, zuerst einen Fall in `BEISPIEL` und `selbsttest()` ergänzen, dann den Fehler beheben.

- [ ] **Schritt 6: Commit**

```bash
git fetch -q && git status --short Tools/stand/
git add Tools/stand/abgleich.py
git commit -m "Projekt-Pflege: Sammel-Skript Tools/stand/abgleich.py (Commits, Fristen, alte/lange Einträge, tote Verweise, Prüfseiten; Selbsttest)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Aufgabe 2: Übersichtsseite mit Abhak-Liste

**Files:**
- Create: `docs/tests/seiten/projekt-uebersicht.html`
- Create: `docs/tests/seiten/projekt-uebersicht.json`

**Interfaces:**
- Consumes: nichts.
- Produces: die feste Adresse der Seite (`https://claude.ai/artifact/…`, aus dem Ergebnis des ersten Veröffentlichens). Datenformat der JSON-Datei:
  ```json
  {"datum": "JJJJ-MM-TT", "aktuell": "Text",
   "kapitel": [{"nr": "1", "name": "Bogen", "stand": "fertig|laeuft|offen"}],
   "entscheiden": [{"id": "JJJJ-MM-TT-N", "text": "Punkt", "grund": "warum vermutlich überholt"}],
   "handtests": [{"name": "Test", "url": "https://… oder leer", "stand": "Text"}],
   "geaendert": ["Text"]}
  ```
  Seitenspeicher: Sammlung `entscheidung`, ein Dokument je `id` mit den Feldern `urteil` (`streichen`, `bleibt` oder leer), `notiz`, `text`, `zeit`. Aufgabe 4 liest genau diese Felder.

- [ ] **Schritt 1: Vorlage schreiben**

Datei `docs/tests/seiten/projekt-uebersicht.html`:

```html
<title>Ash Projekt-Übersicht</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Source+Sans+3:wght@400;600&display=swap">
<style>
/* Layout: Kopf mit Kapitel-Leiste, darunter drei Abschnitte untereinander */
:root {
  --bg: #eef1f5; --card: #ffffff; --fg: #1c2430; --muted: #5b6676; --line: #d3d9e2;
  --accent: #2456a6; --accent-soft: #dfe8f7;
  --ok: #1f7a4a; --ok-soft: #dcf1e5; --bad: #b3322b; --bad-soft: #f8e0de; --run: #8a6512; --run-soft: #f6ecd2;
  --f-display: "Barlow Condensed", "Arial Narrow", sans-serif;
  --f-body: "Source Sans 3", "Segoe UI", system-ui, sans-serif;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #12161d; --card: #1a2029; --fg: #e3e8ef; --muted: #98a3b3; --line: #2c3542; --accent: #7fa8ec; --accent-soft: #1f2d45;
  --ok: #5fcf91; --ok-soft: #173326; --bad: #f08a83; --bad-soft: #3a1d1c; --run: #e2bb5e; --run-soft: #352a12; color-scheme: dark } }
:root[data-theme="dark"] {
  --bg: #12161d; --card: #1a2029; --fg: #e3e8ef; --muted: #98a3b3; --line: #2c3542; --accent: #7fa8ec; --accent-soft: #1f2d45;
  --ok: #5fcf91; --ok-soft: #173326; --bad: #f08a83; --bad-soft: #3a1d1c; --run: #e2bb5e; --run-soft: #352a12; color-scheme: dark }
body { background: var(--bg); color: var(--fg); font: 16px/1.5 var(--f-body); }
.wrap { max-width: 980px; margin: 0 auto; padding-block: 28px 64px; display: grid; gap: 28px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }
h1, h2 { font-family: var(--f-display); margin: 0; text-wrap: balance; }
h1 { font-size: 2.4rem; line-height: 1.05; } h2 { font-size: 1.5rem; }
.eyebrow { font-weight: 600; font-size: .78rem; text-transform: uppercase; letter-spacing: .1em; color: var(--accent); }
header, section { display: grid; gap: 10px; }
.hint, .status, #aktuell { color: var(--muted); margin: 0; }
.leiste { list-style: none; padding: 0; margin: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 8px; }
.leiste li { background: var(--card); border: 1px solid var(--line); border-radius: 6px; padding: 8px 10px; border-left: 5px solid var(--line); min-width: 0; }
.leiste li[data-s="fertig"] { border-left-color: var(--ok); } .leiste li[data-s="laeuft"] { border-left-color: var(--run); }
.leiste b { font-family: var(--f-display); color: var(--accent); margin-right: 6px; }
.leiste small { display: block; color: var(--muted); }
.item { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 12px 14px; display: grid; gap: 6px; border-left: 5px solid var(--line); }
.item[data-u="streichen"] { border-left-color: var(--bad); } .item[data-u="bleibt"] { border-left-color: var(--ok); }
.item p { margin: 0; overflow-wrap: anywhere; } .item .grund { color: var(--muted); font-size: .92rem; }
.act { display: flex; flex-wrap: wrap; gap: 8px; }
.act button { font: 600 .92rem var(--f-body); padding: 6px 14px; border-radius: 6px; border: 1px solid var(--line); background: var(--bg); color: var(--fg); cursor: pointer; }
.act button.on[data-v="streichen"] { background: var(--bad-soft); border-color: var(--bad); color: var(--bad); }
.act button.on[data-v="bleibt"] { background: var(--ok-soft); border-color: var(--ok); color: var(--ok); }
.act textarea { flex: 1 1 240px; min-width: 0; min-height: 36px; resize: vertical; font: .92rem var(--f-body); padding: 6px 10px; border-radius: 6px; border: 1px solid var(--line); background: var(--bg); color: var(--fg); }
button:focus-visible, textarea:focus-visible, a:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
ul.plain { margin: 0; padding-left: 1.2em; display: grid; gap: 4px; } a { color: var(--accent); }
</style>

<div class="wrap">
  <header>
    <div class="eyebrow" id="datum">Ash · Projekt-Übersicht</div>
    <h1>Projekt-Übersicht</h1>
    <p id="aktuell">Daten werden geladen …</p>
    <ol class="leiste" id="leiste"></ol>
  </header>
  <section>
    <h2>Zu entscheiden</h2>
    <p class="hint">„streichen“: Der nächste Lauf nimmt den Punkt aus STAND. „bleibt“: Er bleibt offen. Alles wird sofort gespeichert.</p>
    <div id="entscheiden" style="display:grid;gap:10px"></div>
    <p class="status" id="status" role="status"></p>
  </section>
  <section><h2>Offene Handtests</h2><ul class="plain" id="handtests"></ul></section>
  <section><h2>Seit der letzten Pflege</h2><ul class="plain" id="geaendert"></ul></section>
</div>

<script>
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const $ = id => document.getElementById(id);
const STAND_TEXT = { fertig: "fertig", laeuft: "läuft", offen: "offen" };
const st = {}; const texte = {}; let db = null; const busy = {}; const timer = {};

function zeige(d) {
  $("datum").textContent = "Ash · Projekt-Übersicht · Lauf vom " + d.datum;
  $("aktuell").textContent = d.aktuell || "";
  $("leiste").innerHTML = (d.kapitel || []).map(k => `<li data-s="${esc(k.stand)}"><b>${esc(k.nr)}</b>${esc(k.name)}<small>${esc(STAND_TEXT[k.stand] || k.stand)}</small></li>`).join("");
  const ent = d.entscheiden || [];
  ent.forEach(p => texte[p.id] = p.text);
  $("entscheiden").innerHTML = ent.length ? ent.map(p => `
    <article class="item" id="p-${esc(p.id)}" data-u="">
      <p>${esc(p.text)}</p><p class="grund">${esc(p.grund)}</p>
      <div class="act">
        ${["streichen", "bleibt"].map(v => `<button type="button" data-id="${esc(p.id)}" data-v="${v}" aria-pressed="false">${v}</button>`).join("")}
        <textarea id="n-${esc(p.id)}" data-id="${esc(p.id)}" placeholder="Notiz" aria-label="Notiz"></textarea>
      </div>
    </article>`).join("") : `<p class="hint">Nichts zu entscheiden. Der nächste Lauf sammelt hier, was nur vermutlich überholt ist.</p>`;
  $("handtests").innerHTML = (d.handtests || []).map(h => `<li>${h.url ? `<a href="${esc(h.url)}" target="_blank" rel="noopener">${esc(h.name)}</a>` : esc(h.name)} – ${esc(h.stand)}</li>`).join("") || "<li>keine</li>";
  $("geaendert").innerHTML = (d.geaendert || []).map(t => `<li>${esc(t)}</li>`).join("") || "<li>nichts</li>";
}

function male(id) {
  const el = $("p-" + id); if (!el) return;
  el.dataset.u = st[id]?.urteil || "";
  el.querySelectorAll("button").forEach(b => { const on = b.dataset.v === st[id]?.urteil; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
  const ta = el.querySelector("textarea"); if (document.activeElement !== ta) ta.value = st[id]?.notiz || "";
}

async function speichere(id) {
  if (!db) { $("status").textContent = "Speicher nicht erreichbar – Antwort nur in dieser Ansicht."; return; }
  if (busy[id]) { busy[id] = "nochmal"; return; }
  busy[id] = true;
  try {
    await db.doc("entscheidung/" + id).set({ urteil: st[id]?.urteil || "", notiz: st[id]?.notiz || "", text: texte[id] || "", zeit: new Date().toISOString() });
    $("status").textContent = "Gespeichert.";
  } catch (e) { $("status").textContent = "Nicht gespeichert (" + (e?.code || "Fehler") + "). Bitte noch einmal klicken."; }
  const nochmal = busy[id] === "nochmal"; busy[id] = false; if (nochmal) speichere(id);
}

document.addEventListener("click", e => {
  const b = e.target.closest(".act button"); if (!b) return;
  const id = b.dataset.id;
  st[id] = { ...(st[id] || {}), urteil: st[id]?.urteil === b.dataset.v ? "" : b.dataset.v };
  male(id); speichere(id);
});
document.addEventListener("input", e => {
  const id = e.target.dataset?.id; if (!id) return;
  st[id] = { ...(st[id] || {}), notiz: e.target.value };
  clearTimeout(timer[id]); timer[id] = setTimeout(() => speichere(id), 800);
});

(async () => {
  try { zeige(await (await fetch("projekt-uebersicht.json", { cache: "no-store" })).json()); }
  catch { $("aktuell").textContent = "Daten nicht gefunden. Der nächste Lauf veröffentlicht sie neu."; return; }
  db = await window.claude?.use?.("db");
  if (!db) { $("status").textContent = "Speicher in dieser Ansicht nicht verfügbar – Antworten werden nicht gesichert."; return; }
  db.collection("entscheidung").onSnapshot(snap => {
    snap.docs.forEach(d => { if (!busy[d.id]) { const v = d.data(); st[d.id] = { urteil: v.urteil, notiz: v.notiz }; male(d.id); } });
  }, e => { $("status").textContent = "Verbindung zum Speicher verloren (" + e.code + "). Seite neu laden."; });
})();
</script>
```

- [ ] **Schritt 2: Erste Datendatei schreiben**

Datei `docs/tests/seiten/projekt-uebersicht.json`. Kapitel-Namen und Stand aus der Kapitel-Tabelle in `docs/STAND.md` nehmen (fertig = „fertig“, Teil gebaut oder in Arbeit = „laeuft“, sonst „offen“). Stand 23.10.:

```json
{
  "datum": "2026-10-23",
  "aktuell": "Kapitel 2 Schwert-Kampf läuft. Der erste Abgleich steht noch aus.",
  "kapitel": [
    {"nr": "1", "name": "Bogen", "stand": "fertig"},
    {"nr": "2", "name": "Schwert-Kampf", "stand": "laeuft"},
    {"nr": "3", "name": "Stein, Erz, Kadaver", "stand": "offen"},
    {"nr": "4", "name": "Werkzeuge Teil 2", "stand": "offen"},
    {"nr": "5", "name": "Ernte-Animationen", "stand": "offen"},
    {"nr": "6", "name": "Bauen und Speichern", "stand": "offen"},
    {"nr": "7", "name": "Ausdauer, müde", "stand": "offen"},
    {"nr": "8", "name": "Schaden", "stand": "offen"},
    {"nr": "9", "name": "Klettern", "stand": "offen"},
    {"nr": "10", "name": "Figuren, Gegner-KI", "stand": "offen"}
  ],
  "entscheiden": [],
  "handtests": [
    {"name": "Offene Handtests (Sammelseite)", "url": "https://claude.ai/artifact/4EiJZbZf59Rm9aEpBHDqQY", "stand": "B1–B4 ohne Urteil, Rest später"}
  ],
  "geaendert": ["Seite neu angelegt."]
}
```

- [ ] **Schritt 3: Seite veröffentlichen**

Artifact-Tool, publish: `file_path` = `G:/Game/docs/tests/seiten/projekt-uebersicht.html`, `files` = `{"projekt-uebersicht.json": "docs/tests/seiten/projekt-uebersicht.json"}`, `capabilities` = `{"db": {}}`, `icon` = `map`, `description` = „Stand der Ash-Kapitel, offene Handtests und Punkte zum Abhaken aus dem letzten Abgleich.“
Expected: Ergebnis nennt eine Adresse `https://claude.ai/artifact/…`. **Diese Adresse notieren**, Aufgaben 3 und 4 brauchen sie.

- [ ] **Schritt 4: Speicher einmal prüfen**

ArtifactData `set` auf Sammlung `entscheidung`, Dokument `probe`, Daten `{"urteil": "", "notiz": "Probe", "text": "Probe", "zeit": "2026-10-23"}`. Danach `list` derselben Sammlung (Probe muss erscheinen), dann `delete` mit `if_version` aus dem `set`-Ergebnis.
Expected: Probe erscheint im `list`, danach ist die Sammlung leer.

- [ ] **Schritt 5: Commit**

```bash
git fetch -q && git status --short docs/tests/seiten/
git add docs/tests/seiten/projekt-uebersicht.html docs/tests/seiten/projekt-uebersicht.json
git commit -m "Projekt-Pflege: Übersichtsseite (Kapitel-Leiste, Abhak-Liste mit Speicher-Sammlung entscheidung, Handtests) und erste Datendatei

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Aufgabe 3: ROADMAP.md anlegen, Kapitel-Tabelle umziehen, alte Roadmaps archivieren

**Files:**
- Create: `docs/ROADMAP.md`
- Modify: `docs/STAND.md` (Abschnitt „Kapitel-Reihenfolge“ und die zwei Zeilen darunter)
- Modify: `.claude/skills/unterlagen-ablage/SKILL.md` (Schritt 1 der Routine am Chat-Ende)
- Modify: `docs/decisions/0010-arbeitsweise-kapitel.md` (Nachtrag)
- Modify: `docs/README.md` (Ordner-Zeile `roadmap/`, Lebende Dokumente)
- Modify: `CLAUDE.md` (Zeile „Kapitel-Reihenfolge laut STAND.md“)
- Move: `docs/roadmap/Ash-Roadmap_2026-10-02.docx` → `docs/archiv/Ash-Roadmap_2026-10-02.docx`
- Move: `docs/analysis/2026-10-08-gesamtueberblick-roadmap.md` → `docs/archiv/2026-10-08-gesamtueberblick-roadmap.md`

**Interfaces:**
- Consumes: Adresse der Übersichtsseite aus Aufgabe 2.
- Produces: `docs/ROADMAP.md` mit der Überschrift `## Phase 1: Kapitel` und einer Tabelle mit den Spalten `Nr. | Kapitel | Stand | Handtest | Unterlagen`. Aufgabe 4 verweist auf diese Überschrift.

- [ ] **Schritt 1: Schwert-Chat Bescheid geben und auf fremde Änderungen prüfen**

SendMessage an `local_3e34d226-4ba5-429e-b74c-cb5a7ce25df5`: „Kurze Info aus dem Chat ‚Stand und offene Punkte‘: Die Kapitel-Tabelle zieht gleich von docs/STAND.md nach docs/ROADMAP.md (Abschnitt ‚Phase 1: Kapitel‘). Bitte den Kapitel-Stand ab jetzt dort nachtragen, nicht mehr in STAND. Falls du gerade STAND.md bearbeitest, committe bitte vorher.“

Run: `git fetch -q && git status --short docs/STAND.md docs/README.md CLAUDE.md .claude/skills/unterlagen-ablage/SKILL.md docs/decisions/0010-arbeitsweise-kapitel.md`
Expected: Keine fremden Änderungen an STAND.md, README.md, SKILL.md und 0010. Hat eine davon fremde Änderungen: anhalten und S7even fragen. CLAUDE.md darf eine fremde Zeile haben, Schritt 6 behandelt das.

- [ ] **Schritt 2: Alte Roadmaps archivieren**

```bash
git ls-files docs/roadmap/Ash-Roadmap_2026-10-02.docx docs/analysis/2026-10-08-gesamtueberblick-roadmap.md
```
Expected: beide Pfade werden ausgegeben. Fehlt einer: die Datei liegt nicht im Repo, dann nicht verschieben und S7even fragen.

```bash
mkdir -p docs/archiv
git mv docs/roadmap/Ash-Roadmap_2026-10-02.docx docs/archiv/Ash-Roadmap_2026-10-02.docx
git mv docs/analysis/2026-10-08-gesamtueberblick-roadmap.md docs/archiv/2026-10-08-gesamtueberblick-roadmap.md
```
Ist `docs/roadmap/` danach leer, verschwindet der Ordner von selbst aus Git.

- [ ] **Schritt 3: ROADMAP.md schreiben**

`docs/STAND.md` frisch lesen. Die Zeilen 1 bis 10 der Kapitel-Tabelle und die Zeile „danach“ in die neue Datei übernehmen. Die Spalte „Stand“ wörtlich übernehmen, gekürzt wird erst beim ersten Lauf. Datei `docs/ROADMAP.md`:

```markdown
# Roadmap Ash

Wohin das Spiel geht und in welcher Reihenfolge. Einzelne offene Punkte stehen nicht hier, sondern in [STAND.md](STAND.md). Gepflegt wird die Datei vom Skill `projekt-aktualisieren` auf Zuruf. Den Kapitel-Stand trägt außerdem jeder Chat an seinem Ende nach (Skill `unterlagen-ablage`).

Übersichtsseite: <Adresse aus Aufgabe 2>

## Ziel

Der Vertical Slice „Der verschwundene Auftraggeber“: S7even und ein bis drei Freunde spielen eine Stunde Koop in einem Waldtal, und es macht Spaß. Dazu gehören Überleben, Sammeln, Herstellen, Bauen, Kampf gegen Banditen und Tiere, ein General als Gegner und der Prolog der Hauptgeschichte. Fertig ist der Slice, wenn der Freundes-Test gelaufen ist. Vorlage: [Slice-Entwurf v2](superpowers/specs/2026-09-28-ash-slice-v2-design.md).

## Phase 1: Kapitel

Erst werden die Grundsysteme auf Crimson-Desert-Niveau gebracht, ein Kapitel nach dem anderen ([Entscheidung 0010](decisions/0010-arbeitsweise-kapitel.md)). Ein Kapitel baut im Editor, eins bereitet ohne Editor vor. Kein neues Bau-Kapitel ohne Handtest des vorigen.

| Nr. | Kapitel | Stand | Handtest | Unterlagen |
|---|---|---|---|---|
| 1 | <Zeile 1 aus STAND: Kapitel> | <Zeile 1 aus STAND: Stand> | abgenommen 21.10. | [Abschluss](analysis/2026-10-19-bogen-essential-abschluss.md) |
| 2 | <Zeile 2 aus STAND: Kapitel> | <Zeile 2 aus STAND: Stand> | offen | [Entwurf](superpowers/specs/2026-10-21-schwert-design.md), [Handtest](tests/schwert-handtest.md) |
| 3 | <Zeile 3 aus STAND: Kapitel> | – | – | [Kapitel Ressourcen](../../analysis/2026-10-16-kapitel-ressourcen.md) |
| 4 | <Zeile 4 aus STAND: Kapitel> | – | – | [Kapitel Werkzeuge](analysis/2026-10-15-kapitel-werkzeuge.md) |
| 5 | <Zeile 5 aus STAND: Kapitel> | – | – | [Abschluss 15.10.](analysis/2026-10-15-abschluss-grundgeruest-bewegung-faust.md) §5 |
| 6 | <Zeile 6 aus STAND: Kapitel> | – | – | – |
| 7 | <Zeile 7 aus STAND: Kapitel> | – | – | [Zustands-Haltungen](analysis/2026-10-15-kapitel-zustands-haltungen.md) |
| 8 | <Zeile 8 aus STAND: Kapitel> | – | – | – |
| 9 | <Zeile 9 aus STAND: Kapitel> | – | – | [Bewegung Runde B](superpowers/plans/2026-10-15-bewegung-runde-b.md) §9 |
| 10 | <Zeile 10 aus STAND: Kapitel> | – | – | [KI-Ideen](analysis/2026-10-11-ki-verbesserung-ideen.md) |

Erledigt aus der alten Roadmap (A–E): Sichern, Testkarte, Abnahme bis auf Block 8, Gegenstands-BPs, Pakete 7c–7e. Alte Roadmap: [08.10.](archiv/2026-10-08-gesamtueberblick-roadmap.md)

## Phase 2: Slice zusammensetzen

- Pakete 9 bis 12 aus dem [Plan Teil 2](superpowers/plans/2026-10-06-ash-slice-v2-teil2.md): Fertigkeiten, Welt-Zustand, Dialoge, Prolog.
- Neues Tal. Bis dahin wird auf der Testkarte `L_AshTests` gebaut.
- Wetter-Zwischenlösung für den Slice.
- Politur: Lebensbalken und Lock-on-Markierung im Ash-Stil, ESRPG-Fenster ablösen, sichtbare Low-Poly-Modelle ersetzen.
- Freundes-Test mit ein bis drei Spielern.

## Phase 3: Nach dem Slice

- Himmel und Wetter neu.
- Schild zum Schwert.
- Kirschholz als Endgame-Holz.
- Halterungen auf drei Platz-Sockel am Körper umstellen.
- Englische Übersetzung vollständig.

## Letzte Pflege

- 23.10.2026: Roadmap neu angelegt. Kapitel-Tabelle aus STAND.md übernommen, alte Roadmaps vom 02.10. und 08.10. nach `archiv/` verschoben.
```

Die Platzhalter in spitzen Klammern sind Anweisungen für diesen Schritt: Dort steht nach dem Schritt der Text aus der jeweiligen STAND-Zeile, in der Datei bleibt keine spitze Klammer stehen.

Run: `grep -n "<" docs/ROADMAP.md`
Expected: keine Ausgabe.

Run: `ls docs/superpowers/specs/2026-09-28-ash-slice-v2-design.md docs/superpowers/plans/2026-10-06-ash-slice-v2-teil2.md docs/archiv/vor-umps/superpowers/specs/2026-10-21-schwert-design.md docs/tests/schwert-handtest.md`
Expected: alle vier existieren. Fehlt eine, den Verweis in ROADMAP.md auf „–“ setzen.

- [ ] **Schritt 4: STAND.md umstellen**

`docs/STAND.md` frisch lesen. Mit einem Python-Skript im Arbeitsordner von Claude genau einen Block ersetzen: von der Zeile `## Kapitel-Reihenfolge (S7even 17.10.)` bis einschließlich der Zeile, die mit `Erledigt aus der alten Roadmap (A–E):` beginnt. Das Skript bricht ab, wenn Anfang oder Ende nicht genau einmal vorkommen. Neuer Block:

```markdown
## Kapitel

Aktuelles Kapitel: **2 Schwert-Kampf auf Faust-Niveau**. Reihenfolge, Stand je Kapitel und Phasen bis zum Slice stehen in [ROADMAP.md](ROADMAP.md).

Beim Wechsel Bogen → Schwert: Archiv-Umzug fertiger Unterlagen nach `docs/archiv/` (S7even 17.10., kein Chat aktiv).
```

Skript (in den Arbeitsordner von Claude schreiben, nicht ins Repo):

```python
import io, re
p = "G:/Game/docs/STAND.md"
s = io.open(p, encoding="utf-8").read()
start = "## Kapitel-Reihenfolge (S7even 17.10.)\n"
assert s.count(start) == 1, "Anfang nicht eindeutig"
m = re.search(r"^Erledigt aus der alten Roadmap \(A–E\):.*\n", s, re.M)
assert m and len(re.findall(r"^Erledigt aus der alten Roadmap \(A–E\):", s, re.M)) == 1, "Ende nicht eindeutig"
a = s.index(start)
neu = ("## Kapitel\n\nAktuelles Kapitel: **2 Schwert-Kampf auf Faust-Niveau**. Reihenfolge, Stand je Kapitel "
       "und Phasen bis zum Slice stehen in [ROADMAP.md](ROADMAP.md).\n\n"
       "Beim Wechsel Bogen → Schwert: Archiv-Umzug fertiger Unterlagen nach `docs/archiv/` (S7even 17.10., kein Chat aktiv).\n")
s = s[:a] + neu + s[m.end():]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
```

Run: das Skript, danach `git diff --stat docs/STAND.md` und `sed -n '1,20p' docs/STAND.md`
Expected: `ok`, die Tabelle ist weg, der neue Block steht vor `## Läuft gerade`.

- [ ] **Schritt 5: unterlagen-ablage, Entscheidung 0010 und README anpassen**

In `.claude/skills/unterlagen-ablage/SKILL.md` den Punkt 1 der Routine am Chat-Ende um einen Satz ergänzen. Alt:

```
1. **`docs/STAND.md`** nachtragen: Fertiges nach „Fertig“ verschieben,
```
Neu (nur der Anfang ändert sich, der Rest der Zeile bleibt):
```
1. **`docs/STAND.md`** nachtragen, dazu den Kapitel-Stand (Stand, Handtest) in der Kapitel-Tabelle von `docs/ROADMAP.md`: Fertiges nach „Fertig“ verschieben,
```

An `docs/decisions/0010-arbeitsweise-kapitel.md` ans Ende anhängen:

```markdown

## Nachtrag 23.10.2026
Die Kapitel-Reihenfolge steht seit 23.10. nicht mehr in `docs/STAND.md`, sondern in `docs/ROADMAP.md` (Abschnitt „Phase 1: Kapitel“). STAND.md bleibt die einzige Liste offener Punkte. Abgleich auf Zuruf: Skill `projekt-aktualisieren` (Entwurf `docs/superpowers/specs/2026-10-23-projekt-aktualisieren-design.md`).
```

In `docs/README.md`:
- Die Ordner-Zeile, die mit ``| `roadmap/` |`` beginnt, ersetzen durch:
  ```
  | `archiv/` | Abgelöste Unterlagen (alte Roadmaps 02.10./08.10., alte Fertig-Zeilen aus STAND) | selten |
  ```
- Unter „Lebende Dokumente“ direkt nach der STAND-Zeile einfügen:
  ```
  - **`ROADMAP.md` – Ziel, Kapitel-Reihenfolge mit Stand, Phasen bis zum Slice und danach**
  ```

Jede Ersetzung per Python mit `assert s.count(alt) == 1` wie in Schritt 4.

- [ ] **Schritt 6: CLAUDE.md ohne fremde Zeile ändern und vormerken**

CLAUDE.md hat womöglich eine fremde, nicht committete Zeile. Deshalb wird die eigene Änderung auf den Stand von HEAD angewendet und nur dieser Stand vorgemerkt. In der Arbeitskopie wird dieselbe Zeile ebenfalls geändert, die fremde Zeile bleibt dort stehen.

```bash
cd G:/Game
git show HEAD:CLAUDE.md > "$TMPDIR/claude_head.md"
python - "$TMPDIR/claude_head.md" CLAUDE.md <<'EOF'
import io, sys
alt = "- Ein Chat pro Kapitel. Kapitel-Reihenfolge laut STAND.md."
neu = "- Ein Chat pro Kapitel. Kapitel-Reihenfolge laut docs/ROADMAP.md."
for p in sys.argv[1:]:
    s = io.open(p, encoding="utf-8").read()
    assert s.count(alt) == 1, p
    io.open(p, "w", encoding="utf-8", newline="").write(s.replace(alt, neu))
print("ok")
EOF
h=$(git hash-object -w "$TMPDIR/claude_head.md")
git update-index --cacheinfo 100644,$h,CLAUDE.md
git diff --cached CLAUDE.md
```
`$TMPDIR` steht für den Arbeitsordner von Claude.
Expected: `ok`, und `git diff --cached CLAUDE.md` zeigt genau eine geänderte Zeile. `git diff CLAUDE.md` (Arbeitskopie gegen Vormerkung) zeigt nur noch die fremde Zeile.

- [ ] **Schritt 7: Abgleich-Skript gegen die neue Lage laufen lassen**

Run: `python Tools/stand/abgleich.py`
Expected: Unter „Tote Verweise“ steht keine Zeile aus ROADMAP.md und kein Verweis auf `analysis/2026-10-08-gesamtueberblick-roadmap.md` aus STAND.md. Steht doch einer da: Verweis in der genannten Datei auf `archiv/2026-10-08-gesamtueberblick-roadmap.md` umstellen. Alte Verlaufsdokumente in `analysis/` und `superpowers/` behalten ihre alten Verweise, sie werden nicht angefasst.

- [ ] **Schritt 8: Commit**

```bash
git fetch -q && git status --short docs/ .claude/skills/unterlagen-ablage/ CLAUDE.md
git add docs/ROADMAP.md docs/STAND.md docs/README.md docs/decisions/0010-arbeitsweise-kapitel.md .claude/skills/unterlagen-ablage/SKILL.md docs/archiv/ docs/roadmap/ docs/analysis/2026-10-08-gesamtueberblick-roadmap.md
git commit -m "Roadmap neu: docs/ROADMAP.md (Ziel, Kapitel-Tabelle aus STAND, Phasen), STAND verweist darauf, alte Roadmaps nach docs/archiv/, unterlagen-ablage/0010/README/CLAUDE.md nachgezogen

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git show --stat HEAD
```
Expected: `CLAUDE.md` ist im Commit mit einer Zeile, die fremde Zeile steht danach weiter nur in der Arbeitskopie (`git diff CLAUDE.md`).

---

### Aufgabe 4: Der Skill

**Files:**
- Create: `.claude/skills/projekt-aktualisieren/SKILL.md`
- Modify: `CLAUDE.md` (Abschnitt „Feste Abläufe“)

**Interfaces:**
- Consumes: Kommandozeile und Bericht-Überschriften aus Aufgabe 1, Adresse, Datenformat und Sammlung `entscheidung` aus Aufgabe 2, `docs/ROADMAP.md` mit `## Phase 1: Kapitel` aus Aufgabe 3.
- Produces: den Skill `projekt-aktualisieren`.

- [ ] **Schritt 1: SKILL.md schreiben**

Datei `.claude/skills/projekt-aktualisieren/SKILL.md` (die Adresse der Seite aus Aufgabe 2 einsetzen, sie steht auch oben in `docs/ROADMAP.md`):

````markdown
---
name: projekt-aktualisieren
description: Großer Abgleich von docs/STAND.md und docs/ROADMAP.md mit dem tatsächlichen Projektstand (Commits, Prüfseiten, Fristen, alte und zu lange Einträge), danach aufräumen und die Übersichtsseite neu veröffentlichen. Benutzen, wenn S7even „Projekt aktualisieren“, „Stand abgleichen“, „Roadmap aktualisieren“ oder „aufräumen“ sagt. Nicht für den kurzen Eintrag am Chat-Ende, der gehört zu unterlagen-ablage.
---

# Projekt aktualisieren

Läuft nur auf Zuruf. Ändert nur Unterlagen unter `docs/`, nie `Ash/Content`, nie den Editor. Löscht keine Dateien. Pusht nicht.

**Übersichtsseite:** <Adresse aus Aufgabe 2> · Vorlage `docs/tests/seiten/projekt-uebersicht.html` · Daten `docs/tests/seiten/projekt-uebersicht.json` · Antworten in der Speicher-Sammlung `entscheidung`.

## Ablauf

1. **Vorab sichern.** `git fetch -q`, `git reflog -5`, `git status --short docs/STAND.md docs/ROADMAP.md`. Haben STAND.md oder ROADMAP.md fremde, nicht committete Änderungen: anhalten, S7even sagen, welcher Chat vermutlich gerade schreibt, und warten.
2. **Fakten sammeln.** `python Tools/stand/abgleich.py > "<Arbeitsordner>/abgleich.md"` und die Datei lesen. Vorher einmal `python Tools/stand/abgleich.py --selbsttest`. Scheitert der Selbsttest: anhalten und melden.
3. **Antworten zuerst.** ArtifactData `list` auf die Seite, Sammlung `entscheidung`. Nur Dokumente zählen, deren Kennung in der jetzigen `docs/tests/seiten/projekt-uebersicht.json` unter `entscheiden` steht. Ältere Antworten sind schon umgesetzt und bleiben unbeachtet. Punkte ohne Antwort wandern in Schritt 5 wieder auf die Liste. Jedes zählende Dokument mit `urteil` = `streichen`: den Punkt (Feld `text`) aus STAND.md nehmen. `bleibt`: den Punkt in STAND.md stehen lassen und mit „S7even <Datum>: bleibt“ ergänzen. Eine Notiz gilt als Auftrag von S7even, nur wenn sie klar sagt, was zu tun ist; sonst nachfragen. Danach die Prüfseiten aus dem Bericht (Abschnitt `## Prüfseiten`) mit ArtifactData `list` auslesen. Welche Sammlung eine Seite benutzt, steht in ihrer Quelle unter `docs/tests/seiten/` (Suche nach `collection(`). Lässt sich eine Seite nicht lesen: im Abschlussbericht als „nicht gelesen“ nennen und auf die Abhak-Liste mit „selbst prüfen“ setzen.
4. **Belegtes selbst eintragen.**
   - Ein Punkt ist fertig, wenn ein Commit ihn belegt (Bericht `## Commits seit der letzten Pflege`) oder eine Prüfseite „passt“ sagt. Dann nach „Fertig“ mit Datum und Verweis.
   - Abgelaufene Fristen (Bericht `## Abgelaufene Fristen`) streichen, wenn der Eintrag nur wegen der Frist besteht, etwa ein Sale. Hängt noch etwas anderes daran: Abhak-Liste.
   - Alte Fertig-Einträge (Bericht `## Alte Fertig-Einträge`): Bei „Bericht verlinkt: ja“ löschen. Bei „nein“ die Zeile unverändert ans Ende von `docs/archiv/stand-fertig.md` hängen (Datei bei Bedarf mit der Überschrift `# Alte Fertig-Zeilen aus STAND` anlegen) und dann aus STAND nehmen.
   - Zu lange Einträge (Bericht `## Zu lange Einträge`): auf eine Zeile mit Kern und Verweis kürzen. Die Einzelheiten wandern in den verlinkten Kapitel-Bericht unter einen Abschnitt „Aus STAND übernommen (<Datum>)“. Gibt es keinen Bericht: nach `docs/archiv/stand-fertig.md` unter derselben Überschrift.
   - Tote Verweise (Bericht `## Tote Verweise`) reparieren. Ist die Datei nur umgezogen, den neuen Pfad suchen (`git log --follow --name-status -- <alter Pfad>`). Ist sie weg: Verweis entfernen und das in den Abschlussbericht schreiben.
   - In STAND die Zeile `- Letzte Pflege: TT.MM.JJJJ (…)` auf heute setzen.
5. **Unklares sammeln.** Alles, was nur vermutlich überholt ist, kommt als Punkt in `entscheiden` der Datendatei (Kennung `JJJJ-MM-TT-N`, `text` = Kern des Punkts, `grund` = warum vermutlich überholt). In STAND bleibt es unverändert.
6. **Roadmap nachziehen.** In `docs/ROADMAP.md`, Abschnitt `## Phase 1: Kapitel`, Stand und Handtest je Kapitel aus den Commits und STAND nachtragen und die Spalte „Stand“ auf einen kurzen Satz kürzen. In STAND die Zeile „Aktuelles Kapitel“ angleichen. Unter `## Letzte Pflege` oben eine Zeile mit Datum und den drei bis fünf wichtigsten Änderungen einfügen, ältere Zeilen nach drei Läufen streichen.
7. **Seite veröffentlichen.** `docs/tests/seiten/projekt-uebersicht.json` neu schreiben: `datum`, `aktuell`, `kapitel` aus ROADMAP.md (fertig / laeuft / offen), `entscheiden` aus Schritt 5, `handtests` aus „Wartet auf S7even“ in STAND (Name, Prüfseiten-Adresse, kurzer Stand), `geaendert` aus Schritt 3 und 4. Dann Artifact publish mit `file_path` = die Vorlage und `files` = `{"projekt-uebersicht.json": "docs/tests/seiten/projekt-uebersicht.json"}`, ohne `icon` und ohne `capabilities`. Die Adresse bleibt gleich.
8. **Abschluss.** `git fetch -q`, `git status --short`, dann nur die eigenen Dateien committen (STAND.md, ROADMAP.md, die JSON-Datei, geänderte Kapitel-Berichte, `docs/archiv/…`). Bericht an S7even in drei Teilen: was geändert wurde, was zu entscheiden ist (mit Anzahl), Link zur Seite. Pushen nur auf Wunsch.

## Regeln beim Schreiben

- STAND.md und ROADMAP.md direkt vor dem Schreiben frisch lesen.
- Jede Änderung ersetzt einen Textanker, der genau einmal vorkommt (`assert s.count(alt) == 1`). Kommt er nicht genau einmal vor, hat ein anderer Chat geschrieben: neu lesen und die Änderung neu aufsetzen, nie blind überschreiben.
- Zeilen anderer Chats nicht umformulieren, nur verschieben, kürzen mit Verweis oder streichen nach den Regeln oben.
- Unterlagen nur mit `git mv` nach `docs/archiv/` verschieben, vorher `git ls-files` prüfen.
- Deutsch, eine Frage pro Runde, keine Kürzel ohne Erklärung.
````

- [ ] **Schritt 2: CLAUDE.md „Feste Abläufe“ ergänzen, ohne fremde Zeile**

Wie Aufgabe 3 Schritt 6, mit:

```
alt = "- Jede neue Unterlage und das Ende jedes Chats: Skill **unterlagen-ablage**."
neu = "- Jede neue Unterlage und das Ende jedes Chats: Skill **unterlagen-ablage**.\n- Großer Abgleich von STAND und Roadmap auf Zuruf („Projekt aktualisieren“): Skill **projekt-aktualisieren**."
```

Expected: `git diff --cached CLAUDE.md` zeigt genau eine neue Zeile.

- [ ] **Schritt 3: Skill gegen den Entwurf lesen**

Den Abschnitt „Ablauf eines Laufs“ im Entwurf neben die acht Schritte von SKILL.md legen. Jeder der acht Punkte im Entwurf hat seinen Schritt, jeder Sonderfall aus dem Entwurf steht im Ablauf oder unter „Regeln beim Schreiben“.
Expected: keine Lücke. Fehlt etwas, in SKILL.md ergänzen.

- [ ] **Schritt 4: Commit**

```bash
git fetch -q && git status --short .claude/skills/ CLAUDE.md
git add .claude/skills/projekt-aktualisieren/SKILL.md
git commit -m "Skill projekt-aktualisieren: Abgleich von STAND und Roadmap auf Zuruf (Ablauf, Regeln, Übersichtsseite); CLAUDE.md Feste Abläufe

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git show --stat HEAD
```

---

### Aufgabe 5: Abschluss und Übergabe an den ersten Lauf

**Files:**
- Modify: `docs/STAND.md` (Abschnitt „Fertig“, „Wartet auf S7even“)
- Modify: `docs/README.md` (Themen-Zeile „Projekt-Pflege“)

**Interfaces:**
- Consumes: alles aus Aufgabe 1 bis 4.
- Produces: nichts für weitere Aufgaben.

- [ ] **Schritt 1: STAND und README nachtragen**

STAND.md frisch lesen. Unter `## Fertig (kurz, neueste oben)` als erste Zeile:

```
- 23.10. **Skill projekt-aktualisieren gebaut**: Sammel-Skript `Tools/stand/abgleich.py` (Selbsttest), [ROADMAP.md](ROADMAP.md) mit Kapitel-Tabelle (aus STAND umgezogen), Übersichtsseite <Adresse aus Aufgabe 2>, alte Roadmaps in `archiv/`. → [Entwurf](superpowers/specs/2026-10-23-projekt-aktualisieren-design.md), [Plan](superpowers/plans/2026-10-23-projekt-aktualisieren.md)
```

Unter `**Handtests**` in „Wartet auf S7even“ als erste Zeile:

```
- **Erster Lauf „Projekt aktualisieren“ als Abnahme:** in einem neuen Chat „Projekt aktualisieren“ sagen, die Änderungen an STAND.md vor dem Commit ansehen. Erwartet: kein Eintrag über 400 Zeichen, „Letzte Pflege“ mit dem Datum des Laufs, Übersichtsseite neu veröffentlicht.
```

In `docs/README.md` die Themen-Zeile „Projekt-Pflege“ ersetzen durch:

```
| Projekt-Pflege (STAND, Roadmap abgleichen) | Skill `.claude/skills/projekt-aktualisieren/SKILL.md`, `ROADMAP.md`, `superpowers/specs/2026-10-23-projekt-aktualisieren-design.md`, `superpowers/plans/2026-10-23-projekt-aktualisieren.md`, Skript `Tools/stand/abgleich.py`, Seite `tests/seiten/projekt-uebersicht.html` |
```

Beide Änderungen mit eindeutigem Textanker wie in Aufgabe 3.

- [ ] **Schritt 2: Letzte Prüfung**

Run: `python Tools/stand/abgleich.py --selbsttest && python Tools/stand/abgleich.py | grep -A5 "## Tote Verweise"`
Expected: `Selbsttest bestanden.` und unter „Tote Verweise“ keine Zeile aus ROADMAP.md.

- [ ] **Schritt 3: Commit**

```bash
git fetch -q && git status --short docs/STAND.md docs/README.md
git add docs/STAND.md docs/README.md
git commit -m "Projekt-Pflege: Skill fertig, erster Lauf als Abnahme in STAND, Landkarte

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

Danach S7even melden: was gebaut ist, Link zur Übersichtsseite, und dass der erste Lauf in einem neuen Chat die Abnahme ist. Pushen nur auf Wunsch.
