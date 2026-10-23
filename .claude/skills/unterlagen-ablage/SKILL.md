---
name: unterlagen-ablage
description: Ablage-Schema für alle Ash-Unterlagen (Dateinamen, Ordner, feste Gliederung je Art) und die Routine am Ende jedes Chats (STAND.md, Gedächtnis, Landkarte). Benutzen, bevor ein Entwurf, Plan, Bericht, eine Übergabe, Kapitel-Notiz, Handtest-Liste oder ein Nachschlagewerk geschrieben wird, und immer beim Abschluss einer Arbeitssitzung.
---

# Unterlagen ablegen

## Wohin und wie benennen
Dateiname immer `JJJJ-MM-TT-thema.md` (Kleinbuchstaben, Bindestriche, ä/ö/ü als ae/oe/ue). Nur Nachschlagewerke in `reference/` dürfen ohne Datum heißen.

| Art | Ordner |
|---|---|
| Entwurf (was und warum) | `docs/superpowers/specs/…-design.md` |
| Plan (Aufgaben zum Bauen) | `docs/superpowers/plans/` |
| Bericht, Übergabe, Kapitel-Notiz, Sichtung | `docs/analysis/` |
| Nachschlagewerk (Fakten zu Paketen, Systemen) | `docs/reference/` |
| Handtest, Checkliste | `docs/tests/` |
| feste Entscheidung | `docs/decisions/NNNN-thema.md` (fortlaufende Nummer) |
| Bedienung im Editor | als neuer § in `docs/anleitungen/editor-einstellungen.md`, keine eigene Datei |

Vor dem Anlegen in `docs/README.md` nachsehen, ob es zum Thema schon eine Datei gibt. Wenn ja, diese ergänzen statt eine neue anzulegen.

## Feste Gliederung

**Entwurf**: Ziel · Vorgaben von S7even · Lösung · Was nicht dazugehört · Offene Fragen
**Plan**: Ziel · Voraussetzungen · Aufgaben (je Aufgabe: Schritte, Prüfung, Commit) · Abschluss
**Bericht / Abschluss**: Gebaut (mit Commits) · Entscheidungen · Gelernt · Fehler · Offen
**Übergabe**: Worum es geht · Stand · Was der nächste Chat zuerst tut · Regeln · Offene Fragen an S7even
**Handtest**: je Punkt eine Nummer, ein Ort, „So geht's“ und „Erwartet“. Urteile: passt / falsch / später

Schreibstil: Deutsch, kurze Sätze, keine Kürzel ohne Erklärung, die Begründungen von S7even in eigenen Worten festhalten.

## Am Ende jedes Chats
1. **`docs/STAND.md`** nachtragen, dazu den Kapitel-Stand (Stand, Handtest) in der Kapitel-Tabelle von `docs/ROADMAP.md`: Fertiges nach „Fertig“ verschieben, Neues zu „Offen“, „Wartet auf S7even“ oder „Nächste Schritte“. Eine Zeile pro Punkt, mit Verweis. Beim Abschluss eines Kapitels zusätzlich aufräumen: Unter „Fertig“ alles streichen, was älter als 14 Tage ist (es steht in den Kapitel-Berichten), und erledigte Punkte aus „Wartet auf S7even“ entfernen. Vorhandene Zeilen anderer Chats nie überschreiben, die Datei vor dem Bearbeiten frisch lesen.
2. **Gedächtnis** nur für Dinge, die nicht in Repo-Dateien stehen (Vorlieben, Regeln, Fallen). Vorher nach einer passenden Datei suchen und die ergänzen. In `MEMORY.md` steht höchstens eine kurze Zeile pro Eintrag.
3. **Landkarte** `docs/README.md`: neues lebendes Dokument oder neues Thema eintragen.
4. Nur die eigenen Dateien committen, nie fremde Änderungen. Nichts löschen ohne Ja von S7even.
