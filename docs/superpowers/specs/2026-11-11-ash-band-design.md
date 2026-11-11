# Zustandsquelle und Ash-Band – Entwurf

Stand 11.11.2026. Teilprojekt 2 von 6 der App-Anpassung (Gesamtbild in `2026-11-11-schutz-hooks-design.md`).

## Ziel

In jedem Chat ist ohne Nachfragen zu sehen, ob der Editor läuft, ob gespielt wird, wer den Editor hält, was die Ash-Wache tut und wie viel vom Abo verbraucht ist. Das gilt am PC und am Handy.

## Vorgaben von S7even

- Anzeige als Band über dem Eingabefeld, sichtbar am PC und am Handy (11.11.).
- Inhalt (11.11., alle vier gewählt): Editor und Play, Editorsperre, Wache und Nacht, Abo-Kontingent.
- Bedienung bleibt in der Claude-App, kein eigenes Programm (siehe Teilprojekt 1).

## Lösung

### Zustandsquelle: `ash_wache.py --zustand`

- Neuer Lesemodus der Ash-Wache. Er ändert nichts: Er holt keine Sperre, übernimmt keine verwaiste Sperre und schreibt nichts ins Protokoll.
- Ausgabe ist eine JSON-Zeile auf stdout, Zeiten in UTC (ISO):

```json
{
  "editor": true,
  "play": {"laeuft": true, "seit": "2026-11-11T13:05:00+00:00", "von": "chat", "chat": "329d8680-…"},
  "sperre": {"chat": "329d8680-…", "geholt": "…", "zuletzt": "…"},
  "wache": {"modus": "probe", "nacht": false,
            "letzte": {"zeit": "…", "chat": "329d8680", "was": "WÜRDE SPERREN", "grund": "…"}}
}
```

- `play.von`: `"chat"`, wenn das Play nach der bestehenden Regel dem Chat mit der Editorsperre gehört (Play-Start höchstens 2 Minuten nach dessen letztem Zugriff ohne Play), sonst `"S7even"`. Die Regel wird dafür als eigene Funktion aus `editor_regel` herausgezogen, damit Wache und Band dieselbe Entscheidung treffen.
- `sperre`: `null`, wenn keine oder eine unlesbare Sperre da ist.
- `wache.letzte`: die letzte Protokollzeile mit `SPERREN`, `FRAGEN`, `WÜRDE SPERREN` oder `WÜRDE FRAGEN` (keine Sperrwechsel, keine Fehler).
- Bei einem Fehler: `{"fehler": "<Text>"}` und Exit-Code 0.

### Ash-Band (Mod `ash-band`)

- Ein Mod für die Claude-App. Er zeichnet das Band über dem Eingabefeld (`AbovePrompt`), am PC (`desktop`) und am Handy (`mobile`).
- Beim Chat-Start und danach alle 15 Sekunden: `ash_wache.py --zustand` mit der Engine-Python starten, dazu das Abo-Kontingent aus `$.session.usage()` lesen.
- Eine Zeile, Teile mit „·“ getrennt:
  - **Editor:** „Editor an“ / „Editor aus“
  - **Play:** fehlt, wenn kein Play läuft; sonst „Play seit 14:05 (dieser Chat | anderer Chat | S7even)“
  - **Sperre:** „Sperre frei“ / „Sperre: dieser Chat“ / „Sperre: anderer Chat seit 14:05“
  - **Wache:** „Wache Probe, Tag“ / „Wache scharf, Nacht“; wenn die letzte Meldung aus diesem Chat stammt und jünger als 10 Minuten ist, zusätzlich deren Grund gekürzt
  - **Abo:** „Abo 5 h 42 % · Woche 18 %“; fehlende Werte als „unbekannt“, nie als 0 %
- Farben: grün = frei oder eigen, gelb = belegt durch anderen Chat oder Play durch S7even, rot = Zustand unbekannt oder Wache hat in diesem Chat gesperrt. Die Bedeutung steht immer auch im Text.
- Uhrzeiten in Ortszeit mit richtiger Sommer- und Winterzeit.
- Kurze Einblendungen bei Wechseln seit der letzten Abfrage: Play beginnt oder endet, ein anderer Chat übernimmt den Editor, die Wache sperrt oder fragt in diesem Chat.
- Antwortet die Zustandsquelle nicht oder liefert `fehler`: „Ash-Zustand unbekannt“ in Rot. Nie fälschlich „frei“.

### Verteilung

- Entwicklung und erster Test im Mod-Ordner dieses Chats (lädt nach jeder Runde neu).
- Danach liegt der Mod im Repo unter `Tools/mods/ash-band/`, zusammen mit einer lokalen Plugin-Quelle `Tools/mods/.claude-plugin/marketplace.json` (Name `ash`).
- S7even installiert ihn einmal in einem Terminal:
  - `claude plugin marketplace add G:/Game/Tools/mods`
  - `claude plugin install ash-band@ash`
  
  Danach lädt er in jedem neuen Chat, auch in der Desktop-App.

### Prüfung

- Python: Selbsttest-Gruppe für `--zustand` (Felder, `play.von` beide Fälle, keine Änderung an Sperre und Protokoll, Fehlerfall).
- Mod: Test mit festen Zuständen: richtige Bandzeile, Farben, „unbekannt“-Fälle, Einblendungen nur bei Wechsel. `claude plugin validate` und `claude plugin test`.
- Sichtprüfung durch S7even am PC und am Handy.

## Was nicht dazugehört

- Seitenleiste und Ash.log live (Teilprojekt 3).
- Übersicht über alle Chats und Handy-Meldungen (Teilprojekt 4).
- Kontingent von Codex und anderen Modellen (Teilprojekt 6).
- Bedienknöpfe im Band, etwa „Sperre freigeben“. Das Band zeigt nur an.

## Offene Fragen

- Reichen 15 Sekunden, oder ist das Band am Handy zu träge oder zu teuer? Wird bei der Sichtprüfung entschieden.
- Zeigt die Handy-App das Band vollständig oder gekürzt? Bei der Sichtprüfung prüfen, gegebenenfalls am Handy eine Kurzform.
