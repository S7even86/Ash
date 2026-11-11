# Chat-Übersicht und Meldungen – Entwurf

Stand 11.11.2026. Teilprojekt 4 von 6 der App-Anpassung (Gesamtbild in `2026-11-11-schutz-hooks-design.md`).

## Ziel

S7even sieht in der Ash-Leiste auf einen Blick, welche Chats arbeiten, auf ihn warten, fertig oder still sind, und bekommt eine Meldung, wenn er gebraucht wird oder etwas schiefgeht.

## Vorgaben von S7even

- Übersicht und Meldungen gewählt (11.11.).
- Meldungen bei (alle vier gewählt, 11.11.): Chat wartet auf dich, Editor abgestürzt, Handtest bereit, Wache sperrt.
- Meldungen am PC und, wenn es geht, am Handy.

## Lösung

### Herzschlag je Chat

- Der installierte Mod `ash-band` schreibt in jedem Chat `H:/ASH/Saved/ash_chats/<Chat-Kennung>.json`:
  - `chat`, `ordner`
  - `titel`: erste Zeile des ersten Auftrags, höchstens 60 Zeichen; vor dem ersten Auftrag „neuer Chat“
  - `zustand`: `arbeitet` | `wartet` | `fertig` | `beendet`
  - `seit`, `letzte` (Anfang der letzten Antwort, höchstens 120 Zeichen), `aktualisiert` (UTC)
- Wechsel:
  - Auftrag abgeschickt → `arbeitet`; Systemnachrichten zählen nicht.
  - Rückfrage über das Fragewerkzeug → `wartet`, nach der Antwort wieder `arbeitet`.
  - Runde beendet → `wartet`, wenn die Antwort mit „?“ endet, sonst `fertig`.
  - Chat geschlossen → `beendet`.
  - Jeder Werkzeugaufruf erneuert `aktualisiert`, höchstens alle 30 Sekunden.
- Unlesbare Dateien werden übersprungen.

### Übersicht: Reiter „Chats“ in der Ash-Leiste

- Erster Reiter, vor Log.
- Gruppen in dieser Reihenfolge: wartet, arbeitet, still, fertig, beendet; innerhalb neueste zuerst.
- „still?“: `arbeitet`, aber seit 30 Minuten nicht aktualisiert (vermutlich abgebrochen).
- Beendete Chats werden 2 Stunden nach der letzten Aktualisierung ausgeblendet.
- Je Chat eine Zeile mit Zustand, Titel, „seit“ (Ortszeit), „Editor“, wenn der Chat die Editorsperre hält, und „(dieser Chat)“. Darunter leise die letzte Antwort, auf 100 Zeichen gekürzt.
- Farben: wartet rot (braucht S7even), arbeitet grün, still gelb, fertig normal, beendet leise.

### Meldungen

| Auslöser | Wer meldet | Schlüssel (ersetzt gleiche Meldung) |
| --- | --- | --- |
| Chat wartet (Rückfrage oder Antwort mit „?“ am Ende) | der wartende Chat | `wartet-<Chat>` |
| Editor abgestürzt: Editor war an und ist aus, während eine Sperre bestand | nur der Chat, der die Sperre hielt | `editor-absturz` |
| Handtest bereit: Artifact-Veröffentlichung mit „Handtest“ im Namen oder Pfad | der veröffentlichende Chat | `handtest-<Chat>` |
| Wache sperrt: echte Sperre (nicht Probe) in diesem Chat | der betroffene Chat | `wache-<Chat>` |

- Über die Meldefunktion der App (`$.ui.notify`), Überschrift „Ash“.
- Nachts (23–8 Uhr Ortszeit) keine Meldungen: Nachtbetrieb ohne Rückfragen, die Nachtwache startet den Editor selbst neu.
- Ob die Meldung am Handy ankommt, klärt eine Probemeldung (`/ash-probe`) als erster Bauschritt. Kommt sie nur am PC an, bleibt es vorerst dabei, und „Meldung ans Handy“ wird ein eigener offener Punkt.

### Prüfung

- Node-Test: Titel, Zustand nach Runde, Nacht, Sortierung, „still?“, Ausblenden, Absturz-Zuständigkeit.
- Sichtprüfung mit zwei offenen Chats; Probemeldung am Handy.

## Was nicht dazugehört

- Chats aus der Leiste öffnen, stoppen oder beantworten.
- Morgen-Seite mit Nachtbericht (Teilprojekt 5).
- Chats ohne installiertes Ash-Band erscheinen nicht.

## Offene Fragen

- Erreicht `$.ui.notify` das Handy? Probemeldung 11.11.: **nein**, am Handy kam nichts an. Meldungen bleiben vorerst am PC. Offener Punkt „Meldung ans Handy“: möglicher Weg über die Push-Funktion, die Claude selbst in einem Chat aufrufen kann (nicht aus dem Mod).
