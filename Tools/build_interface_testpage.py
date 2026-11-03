"""Interface Paket 13: baut die Handtest-Seite docs/tests/seiten/ash-testlauf-interface.html aus der Checkliste
docs/tests/week-13-interface-checkliste.md (Abschnitte "## …" mit Zeilen "- [ ] **id** Name: Text"). Vorlage für Aussehen
und Markier-Speicher (Artifact-Datenbank, Sammlung "checks") ist die Wasser-Seite docs/tests/seiten/ash-testlauf-wasser.html,
Muster Tools/build_crafting_testpage.py. Die Markdown-Checkliste bleibt die Quelle (die Tasks hängen ihre Abschnitte dort an).
Aufruf: python Tools/build_interface_testpage.py   (danach die Seite als Artifact veröffentlichen, Sammlung "checks")"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs/tests/seiten/ash-testlauf-wasser.html")
OUT = os.path.join(ROOT, "docs/tests/seiten/ash-testlauf-interface.html")
MD = os.path.join(ROOT, "docs/tests/week-13-interface-checkliste.md")

HEAD = """<div class="eyebrow">Ash · Interface · HUD, Fenster, Menüs</div>
    <h1>Testlauf Interface</h1>
    <p class="lede">Das neue Interface „Hexer-Grundriss“ aus Paket 13: HUD, die Fenster im Spiel und die Menüs. Markiere jeden Punkt mit <strong>Geht</strong> oder <strong>Problem</strong>. Bei Problemen kurz aufschreiben, was du gesehen hast; Geschmacksfragen bitte auch beantworten.</p>
  </header>"""

KEYS = """<details class="keys" id="keys" open>

    <summary>Vorbereitung, Tasten und Konsole</summary>

    <div class="keys-body">
      <p><strong>Play:</strong> Play-Menü (drei Punkte neben ▶): <strong>Number of Players = 2</strong>, <strong>Net Mode → Play As Listen Server</strong>, dann ▶. Karte <strong>L_AshTests_V2</strong>; Hauptmenü und Koop über <strong>L_AshMainMenu</strong> (Ash › World › Maps) mit Play.</p>
      <p><strong>Konsole</strong> im Spiel mit der Taste <kbd>^</kbd>: <code>ke * AshSetDensity 1</code> (Schlank, wird gemerkt), <code>0</code> (Voll), <code>ke * AshPreviewDensity 2</code> (Aus, nur ansehen), <code>ke * SetTimeOfDay 22</code>, <code>ke * SetWeatherIndex 2</code> (Regen), <code>ke * AshTestVote</code>, <code>ke * AshTestVision</code>, <code>ke * AshTestSliceEnd</code>.</p>
      <div class="keys-grid">
        <span><kbd>Tab</kbd> Inventar auf/zu (schließt jedes Fenster)</span>
        <span><kbd>K</kbd> Fertigkeiten und Berufe</span>
        <span><kbd>J</kbd> Tagebuch</span>
        <span><kbd>M</kbd> Karte</span>
        <span><kbd>Q</kbd> / <kbd>E</kbd> Reiter im offenen Fenster</span>
        <span><kbd>Esc</kbd> Fenster schließen / Pause</span>
        <span><kbd>1</kbd>–<kbd>9</kbd> Schnellleiste, <kbd>F</kbd> Fackelplatz</span>
        <span><kbd>Alt</kbd> Rolle, mittlere Maustaste Zielerfassung</span>
      </div>
      <ul class="known">
        <li>Namen von ESRPG-Gegenständen sind noch englisch („Stone“, „Torch“); Deutsch kommt mit Paket 14.</li>
        <li>Fertigkeiten, Zauberbuch, Abstimmung, Vision und Grab sind vorbereitet und füllen sich, sobald die Pakete 7e, 9, 10 und 12 gebaut sind. Was heute leer ist, zeigt einen Hinweis.</li>
        <li>Dichte „Aus“ hat noch keine eigene Taste (Tab ist das Inventar). Einstellung im Menü oder Konsole.</li>
      </ul>
    </div>
  </details>"""


def parse_checklist():
    groups, current = [], None
    for line in open(MD, encoding="utf-8").read().splitlines():
        m = re.match(r"^## (.+)$", line)
        if m:
            title = m.group(1).strip()
            gid = re.sub(r"[^a-z0-9]+", "", title.lower())[:12] or f"g{len(groups) + 1}"
            current = {"id": gid, "title": title, "hint": "", "items": []}
            groups.append(current)
            continue
        m = re.match(r"^- \[[ x]\] \*\*([a-z]+\d+)\*\* (.+?): (.+)$", line)  # Name bis zum ersten „: “ (Namen dürfen 21:9 enthalten)
        if m and current is not None:
            current["items"].append([m.group(1), m.group(2).strip(), m.group(3).strip()])
    return [g for g in groups if g["items"]]


def main():
    groups = parse_checklist()
    assert groups, "keine Prüfpunkte in der Checkliste gefunden"
    s = open(SRC, encoding="utf-8").read()
    s = s.replace("<title>Ash Testlauf Wasser</title>", "<title>Ash Testlauf Interface</title>", 1)
    s = s.replace('"ash-wasser-checks"', '"ash-interface-checks"')
    a = s.index('<div class="eyebrow">')
    b = s.index("</header>", a) + len("</header>")
    s = s[:a] + HEAD + s[b:]
    a = s.index('<details class="keys" id="keys" open>')
    b = s.index("</details>", a) + len("</details>")
    s = s[:a] + KEYS + s[b:]
    a = s.index("const GROUPS = ") + len("const GROUPS = ")
    depth, i = 0, a
    while True:
        ch = s[i]
        depth += ch == "["
        depth -= ch == "]"
        i += 1
        if depth == 0:
            break
    s = s[:a] + json.dumps(groups, ensure_ascii=False, indent=1) + s[i:]
    assert "Wasser" not in s.split("const GROUPS")[0].split("<style>")[0], "Titel"
    open(OUT, "w", encoding="utf-8", newline="\n").write(s)
    print(f"{OUT}\n{len(groups)} Abschnitte, {sum(len(g['items']) for g in groups)} Prüfpunkte: "
          + ", ".join(f"{g['title']} ({len(g['items'])})" for g in groups))


main()
