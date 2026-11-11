---
name: skill-finden
description: Hilft, für eine Aufgabe den besten Skill oder Agenten in Ash auszuwählen. Benutzen, wenn S7even fragt „welcher Skill passt“, „gibt es einen Skill für …“, „womit mache ich …“, „wie rufe ich … auf“ oder /skill-finden tippt. Nennt den besten Treffer mit fertiger Aufrufzeile, höchstens zwei Alternativen und sagt ehrlich, wenn nichts passt.
argument-hint: "[Aufgabe in eigenen Worten]"
---

# Skill finden

Aufgabe: `$ARGUMENTS`. Fehlt sie, einmal fragen: „Was willst du erreichen?“

## Ablauf
1. `docs/reference/skills-uebersicht.md` lesen. Das ist die gepflegte Liste aller Skills und Agenten mit ihrem Einsatz in Ash.
2. Gegenprüfen, ob es den Kandidaten wirklich gibt: `.claude/skills/<name>/SKILL.md` bzw. `.claude/agents/<name>.md`. Steht ein Ordner unter `.claude/skills/`, aber nicht in der Übersicht, dessen `description` lesen und mitbewerten. Rollen im `.claude/agenten-lager/` zählen als Möglichkeit „allgemeiner Hilfsagent mit dieser Rolle“.
3. Auswählen nach dieser Rangfolge:
   - Feste Ash-Abläufe gehen vor (CLAUDE.md „Feste Abläufe“): neue Waffe oder Werkzeug → `neue-waffe-werkzeug`; Unterlage oder Chat-Ende → `unterlagen-ablage`; Stand abgleichen → `projekt-aktualisieren`; Video → `video-analyse`; Spiel prüfen → `qa-pruefteam`.
   - Dann der Skill, der das Ergebnis liefert, nicht der, der nur Wissen dazu hat. Beispiel: Rezeptwerte prüfen → `/balance-check`, nicht `survival-crafting`.
   - Unreal-Fachfrage → der passende `unreal-*`-Skill oder `ue-*`-Agent; Engine-neutrale Skills nur als Prüfliste.
   - Mehrere Fachgebiete zugleich → ein `team-*`-Skill.
   - Passt nichts gut: das sagen und den normalen Weg ohne Skill vorschlagen. Keinen Skill erzwingen.
4. Prüfen, wie der Skill startet: Steht in seiner Kopfzeile `disable-model-invocation: true`, läuft er nur, wenn S7even ihn selbst mit Schrägstrich tippt. Dann die Zeile zum Kopieren liefern, nicht selbst starten.

## Antwort (kurz, Deutsch)
- **Empfehlung:** Name, ein Satz warum.
- **Aufruf:** fertige Zeile im Code-Block, mit passender Datei aus Ash als Argument (z. B. `/balance-check Tools/ash_tables/<Tabelle>.csv`, `/ux-review docs/proposals/<Datei>.md`). Bei selbst startenden Skills: „starte ich auf dein Ja“.
- **Alternativen:** höchstens zwei, je ein Halbsatz, wann sie besser wären.
- **Hinweis:** nur wenn nötig, z. B. „braucht den Editor“, „schreibt einen Bericht nach docs/analysis“, „Studio-Paket: Brücke in CLAUDE.md gilt“.

Keine vollständige Liste ausgeben. Wer alles sehen will, bekommt den Verweis auf `docs/reference/skills-uebersicht.md`.

## Pflege
Kommt ein Skill oder Agent dazu oder fällt einer weg, wird `docs/reference/skills-uebersicht.md` im selben Chat nachgezogen. Dieser Skill ist nur so gut wie die Übersicht.
