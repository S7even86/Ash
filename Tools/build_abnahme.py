"""Gemeinsame Abnahme-Seite (Roadmap Schritt C, 09.10.2026): alle noch offenen Handtests aus Woche 6, Kampf, Crafting, Wasser
und Interface auf EINER Seite, in Abnahme-Reihenfolge, mit Testraum im Testgelände (L_AshTests). Quelle der Punkte:
JSON-Liste (gesammelt aus den Testseiten-Datenbanken, Tal- und Regenpunkte ausgelassen). Seite und Speicher wie
Tools/build_offene_punkte.py (Artifact-Datenbank, Sammlung "punkte"); Knöpfe heißen hier OK / Nicht OK / Später.
Aufruf: python Tools/build_abnahme.py <items.json>   -> docs/tests/seiten/ash-abnahme.html + docs/tests/2026-10-09-abnahme.md"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_offene_punkte as bop  # noqa: E402  (Stil, Skript, Seitengerüst)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = ["Woche 6", "Kampf", "Crafting", "Wasser", "Interface"]
TAGS = {"Woche 6": "week-06", "Kampf": "week-08"}
items = json.load(open(sys.argv[1], encoding="utf-8"))

blocks = []
for i, g in enumerate(ORDER, 1):
    rows = [x for x in items if x["gruppe"] == g]
    if not rows:
        continue
    tag = f" – danach Tag {TAGS[g]}" if g in TAGS else ""
    entries = []
    for x in rows:
        bad = x.get("status") == "nicht ok"
        text = f"Raum: {x.get('raum') or '–'}. Erwartet: {x.get('erwartet') or '–'}."
        if bad:
            text += f" Beim letzten Test nicht ok: {x.get('notiz') or 'ohne Notiz'}."
        elif x.get("notiz"):
            text += f" Notiz: {x['notiz']}."
        text += f" Quelle: {x.get('quelle', '')}"
        entries.append((f"{g[:2].lower().replace(' ', '')}-{x['id']}", "du", x["text"], text))
    blocks.append((f"g{i}", f"{i} · {g}", f"{len(rows)} Punkte{tag}", entries))

bop.BLOCKS = blocks
bop.OUT = os.path.join(ROOT, "docs/tests/seiten/ash-abnahme.html")
bop.MD = os.path.join(ROOT, "docs/tests/2026-10-09-abnahme.md")
bop.HEAD = """<div class="eyebrow">Ash · Abnahme-Runde · Stand 09.10.2026</div>
    <h1>Abnahme</h1>
    <p class="lede">Alle noch offenen Handtests aus Woche 6, Kampf, Crafting, Wasser und Interface auf einer Seite, in dieser Reihenfolge. Getestet wird im Testgelände (Karte L_AshTests), der Raum steht bei jedem Punkt. Markiere jeden Punkt mit <strong>OK</strong>, <strong>Nicht OK</strong> (dann kurz notieren, was falsch war) oder <strong>Später</strong>.</p>
  </header>"""
bop.KEYS = """<details class="keys" id="keys">
    <summary>So gehst du vor</summary>
    <div class="keys-body">
      <p><strong>Reihenfolge:</strong> Block 1 bis 5 von oben nach unten. Nach Block 1 setzt Claude den Tag week-06, nach Block 2 week-08 – sofern nichts auf „Nicht OK“ steht.</p>
      <p><strong>Nicht OK:</strong> Die Notiz öffnet sich von selbst. Ein Satz reicht: was du gemacht hast und was passiert ist.</p>
      <p><strong>Tal und Regen</strong> sind hier bewusst nicht drin: Das Tal wird am Schluss neu gebaut, Regen kommt ganz am Ende.</p>
      <p class="rule">Vor jedem Play: kein anderer Chat im Ash-Editor, AshLager geschlossen.</p>
    </div>
  </details>"""
bop.SCRIPT = (bop.SCRIPT.replace(">Erledigt<", ">OK<").replace(">Entschieden<", ">Nicht OK<")
              .replace('+ " erledigt"', '+ " ok"').replace('+ " entschieden"', '+ " nicht ok"'))
bop.build_html()
html = open(bop.OUT, encoding="utf-8").read()
html = (html.replace("<title>Ash Offene Punkte</title>", "<title>Ash Abnahme</title>")
        .replace(">0 erledigt<", ">0 ok<").replace(">0 entschieden<", ">0 nicht ok<"))
open(bop.OUT, "w", encoding="utf-8", newline="\n").write(html)
n = bop.build_md()
md = open(bop.MD, encoding="utf-8").read().replace("# Offene Punkte gesamt – Stand 06.10.2026 nachts", "# Abnahme-Runde – Stand 09.10.2026", 1)
open(bop.MD, "w", encoding="utf-8", newline="\n").write(md)
ids = [e[0] for b in blocks for e in b[3]]
assert len(ids) == len(set(ids)), "doppelte IDs"
print(f"ok: {n} Punkte in {len(blocks)} Blöcken -> {bop.OUT}")
