# Ash-Seitenleiste – Entwurf

Stand 11.11.2026. Teilprojekt 3 von 6 der App-Anpassung (Gesamtbild in `2026-11-11-schutz-hooks-design.md`).

## Ziel

Neben dem Chat liegt eine Seitenleiste mit dem, was man sonst einzeln nachschlagen muss: Fehler und Warnungen aus Ash.log, das Protokoll der Ash-Wache, die offenen Punkte für S7even aus STAND.md und die neuesten Kontrollbilder.

## Vorgaben von S7even

- Inhalt (11.11., alle vier gewählt): Ash.log live, Wache-Protokoll, Offene Punkte, Neueste Bilder.
- Der Zustand von Editor, Play und Sperre steht schon im Ash-Band und wird in der Leiste nicht wiederholt.
- Bedienung in der Claude-App, PC und Handy.

## Lösung

### Datenquelle `Tools/hooks/ash_leiste.py`

Ein Lesewerkzeug, das die Funktionen der Ash-Wache mitbenutzt (`aktives_log`, Protokollpfad). Es ändert weder Projekt noch Sperre noch Wache-Protokoll. Ausgabe: eine JSON-Zeile mit vier Teilen, jeder Teil einzeln mit `fehler`, wenn seine Quelle fehlt.

- **log**
  - Zeilen der Form `[Zeit][Frame]Kategorie: Error|Warning: Text` (die Zeitangabe kann fehlen).
  - Gleiche Meldungen werden zusammengefasst. Schlüssel ist Art + Kategorie + Text, wobei Zahlen und Hex-Adressen durch `#` ersetzt sind.
  - Je Gruppe: Art, Kategorie, Beispieltext (erste Fassung, höchstens 200 Zeichen), Anzahl, erstes und letztes Auftreten (UTC).
  - Ausgabe: Summen (Fehler, Warnungen) und zwei Listen der jeweils 40 zuletzt aufgetretenen Gruppen: nur Fehler, alle.
  - Ash.log ist über 20 MB groß. Deshalb gibt es einen Zwischenstand in `H:/ASH/Saved/ash_leiste/log_stand.json`: Datei, Erstellzeit, gelesene Länge, Gruppen. Neu gelesen wird nur, was seitdem dazukam. Bei neuer Logdatei (Editor neu gestartet) beginnt der Stand von vorn.
- **wache**: die letzten 20 Zeilen von `H:/ASH/Saved/ash_wache.log` (Zeit, Chat, was, Grund, Befehl).
- **offen**: aus `docs/STAND.md` die Abschnitte „Wartet auf S7even“ und „Fragen für morgens“. Je Punkt der fett gedruckte Titel ohne Sternchen, sonst die ersten 80 Zeichen.
- **bilder**
  - Die 6 neuesten PNG-Dateien unter `H:/ASH/Saved/Screenshots` (mit Unterordnern): Name, Zeit (UTC), Pfad, Vorschau.
  - Vorschau = JPEG, 320 Pixel breit, Base64, mit Breite und Höhe. Sie wird einmal mit Windows-Bordmitteln erzeugt (`Tools/hooks/ash_vorschau.ps1`, System.Drawing) und in `H:/ASH/Saved/ash_leiste/` abgelegt.
  - Schlägt die Vorschau fehl: `vorschau: null`, Name und Zeit bleiben.

### Seitenleiste (Erweiterung des Mods `ash-band`)

- Eine Seitenleiste „Ash“ mit vier Reitern: **Log · Wache · Offen · Bilder**. Der gewählte Reiter bleibt für den Chat gespeichert.
- **Log**: Summen oben. Ein Knopf schaltet zwischen „nur Fehler“ (Standard) und „alle“ um. Je Gruppe eine Zeile: Uhrzeit des letzten Auftretens (Ortszeit), ×Anzahl, Kategorie, Text. Fehler rot, Warnungen gelb.
- **Wache**: neueste zuerst; Uhrzeit, Chat-Kennung, was, Grund.
- **Offen**: zwei Überschriften mit den Titeln darunter; leere Abschnitte als „nichts offen“.
- **Bilder**: je Bild Name und Uhrzeit, darunter die Vorschau als SVG mit eingebettetem JPEG. Am PC und am Handy gibt es kein eigenes Bild-Element. Zeigt die App das eingebettete Bild nicht, entfällt die Vorschau, Name und Uhrzeit bleiben.
- Öffnen mit dem Befehl `/ash`. Beim Chat-Start öffnet sie sich am PC automatisch, am Handy nicht.
- Aktualisierung alle 20 Sekunden über `ash_leiste.py`. Ist die Quelle nicht erreichbar, zeigt jeder Reiter „unbekannt“ mit Grund.
- Uhrzeiten in Ortszeit über dieselbe Funktion `uhr` wie im Band.

### Verteilung

Versionsnummer des Mods auf 0.2.0, danach `claude plugin update ash-band@ash`. In diesem Chat lädt die Entwicklungskopie.

### Prüfung

- Python-Selbsttest mit Beispiel-Log, Beispiel-STAND und Test-PNG: Gruppieren, Vereinheitlichen, Zwischenstand (nur neue Zeilen, Neubeginn bei neuer Datei), Abschnitte, Vorschau als JPEG.
- Node-Test für die Aufbereitung der Reiter (Filter, Sortierung, SVG-Text).
- Versuch, ob die App ein SVG mit eingebettetem JPEG zeigt; danach Sichtprüfung durch S7even am PC und am Handy.

## Was nicht dazugehört

- Bearbeiten von STAND.md oder Antworten auf Fragen (Teilprojekt 5, Morgen-Seite).
- Übersicht über alle Chats (Teilprojekt 4).
- Suche im Log, Öffnen der Bilder in voller Größe.

## Offene Fragen

- Reicht die Vereinheitlichung (Zahlen → `#`), oder bleiben zu viele fast gleiche Gruppen? Wird bei der Sichtprüfung beurteilt.
