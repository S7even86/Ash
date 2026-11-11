# Morgen-Seite – Entwurf

Stand 11.11.2026. Teilprojekt 5 von 6 der App-Anpassung (Gesamtbild in `2026-11-11-schutz-hooks-design.md`).

## Ziel

Morgens (auch am Handy) auf einer Seite sehen, was in der Nacht passiert ist, und die „Fragen für morgens“ mit einem Klick beantworten. Die Antworten landen von selbst in STAND.md und beim Chat, der gefragt hat.

## Vorgaben von S7even

- Antworten: in STAND.md übernehmen und den fragenden Chat wecken (11.11.).
- Bestehende Regel: „Morgens beantwortet S7even die Fragen, dann kommen sie weg.“ (STAND.md, Fragen für morgens)
- Löschen, Push, PR und Ausgaben nur nach Ja von S7even (CLAUDE.md).

## Lösung

### Sammeln und Übernehmen: `Tools/hooks/ash_morgen.py`

- `--sammeln` gibt JSON aus:
  - `bericht` für das Fenster von 23 Uhr des Vortags bis jetzt (Ortszeit):
    - Commits (`git log --since`, höchstens 50),
    - Editor-Neustarts (Dateien `PackageRestoreData_nachtwache_*` in `H:/ASH/Saved/Autosaves` mit Zeitstempel im Fenster),
    - die letzten 27 Zeilen von `docs/analysis/nachtwache-log.md`,
    - Treffer der Ash-Wache im Fenster je Art,
    - Chats aus den Herzschlägen,
    - Fehler und Warnungen aus Ash.log.
  - `fragen`: alle Punkte unter „## Fragen für morgens“ mit Kennung (erste 10 Zeichen des SHA-1 der Zeile), Gruppe (letzte fett gedruckte Zwischenüberschrift), Text, vorläufigem Weg (Text nach „Vorläufig“) und Chat (`[Chat: local_…]`, sonst leer). Eingerückte Folgezeilen gehören zur Frage davor.
- `--uebernehmen <datei.json>` mit Antworten `[{id, wahl: bestaetigt|anders, text}]`:
  - nimmt jede gefundene Frage samt Folgezeilen aus STAND.md, ohne andere Zeilen anzufassen (Zeilenenden bleiben),
  - hängt sie mit Datum und Antwort an `docs/archiv/fragen-antworten.md` an,
  - gibt `[{id, gefunden, chat, frage, antwort}]` aus.
  - Nicht gefundene Fragen (inzwischen von Hand entfernt) melden `gefunden: false` und ändern nichts.

### Seite (Artifact mit eigener Datenbank)

- Kopf: Datum und Zeitpunkt der letzten Aktualisierung.
- Abschnitt „Nacht“: kurze Zahlen und aufklappbare Listen (Commits, Nachtwache, Wache, Chats).
- Abschnitt „Fragen“: je Gruppe die Fragen mit vorläufigem Weg und drei Knöpfen **Bestätigen · Anders · Später**. „Anders“ öffnet ein Textfeld mit „Senden“. Nach der Antwort zeigt die Frage „beantwortet“, nach der Übernahme „übernommen“.
- Datenbank: `bericht/aktuell` (Bericht), `fragen/<id>` (Fragen), `antworten/<id>` (`wahl`, `text`, `zeit`, `uebernommen`). Fragen und Bericht schreibt Claude, Antworten schreibt S7even über die Seite.
- Die Seite funktioniert ohne Daten („Noch kein Bericht“) und ohne Schreibrecht (nur lesen).

### Geplante Aufgaben

- **`ash-morgen`**, täglich 8:05 Uhr:
  - `ash_morgen.py --sammeln` ausführen,
  - Bericht und Fragen in die Datenbank der Seite schreiben (Fragen, die es nicht mehr gibt, löschen),
  - Push mit Link: „Morgen-Seite: N Fragen offen“.
- **`ash-antworten`**, alle 30 Minuten von 8 bis 22:30 Uhr:
  - neue Antworten holen (`uebernommen` nicht wahr, `wahl` nicht „spaeter“),
  - `ash_morgen.py --uebernehmen` ausführen,
  - jedem Chat mit Kennung schreiben: „Antwort von S7even (Morgen-Seite) auf deine Frage „…“: …“,
  - Antworten als `uebernommen` markieren,
  - STAND.md und Archiv committen (nur diese zwei Dateien),
  - nichts ausführen, was die Antwort freigibt; das tut der Chat.

### Regel in CLAUDE.md (Nachtbetrieb)

Jede neue Frage unter „Fragen für morgens“ endet mit `[Chat: <Wert von $CLAUDE_CODE_HOST_SESSION_ID>]`. Fragen ohne Angabe werden nur ins Archiv übernommen.

### Prüfung

- Python-Selbsttest:
  - Fragen erkennen (Gruppe, Folgezeilen, vorläufiger Weg, Chat),
  - Kennung stabil,
  - Nachtbericht aus Testdateien,
  - Übernehmen lässt fremde Zeilen und Zeilenenden unverändert,
  - nicht gefundene Frage ändert nichts.
- Durchlauf von Hand: Morgen-Aufgabe einmal starten, eine Frage am Handy beantworten, Antworten-Aufgabe einmal starten, STAND, Archiv und Nachricht prüfen.

## Was nicht dazugehört

- Antworten auf Fragen außerhalb von „Fragen für morgens“.
- Ausführen von Freigaben durch die Aufgaben.
- Meldungen aus dem Ash-Band ans Handy (Teilprojekt 4, offener Punkt).

## Offene Fragen

- Reicht der Takt von 30 Minuten für die Antworten? Wird nach einer Woche beurteilt.
