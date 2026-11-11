# App-Anpassung – Übergabe an den nächsten Chat

Stand 11.11.2026, 22:30. Vorgänger: Chat der App-Anpassung (Teilprojekte 1–5).

## Worum es geht

S7even bleibt bei der Claude-App (PC und Handy) und lässt sie in sechs Teilprojekten an Ash anpassen, statt ein eigenes Programm zu bauen. Den Codex-Entwurf „Entwicklungszentrale v0.2“ hat er verworfen. Ein Zwischendienst wie OmniRoute als Modellquelle der Desktop-App ist ausgeschieden, weil dann Abo und Remote Control wegfallen. Jedes Teilprojekt läuft so ab: Entwurf → Spezifikation (`docs/superpowers/specs/`) → Bauplan (`docs/superpowers/plans/`) → Bau hier im Chat → Sichtprüfung durch S7even.

## Stand

| Teil | Was | Stand |
| --- | --- | --- |
| 1 | Ash-Wache (`Tools/hooks/ash_wache.py`, Hooks in `.claude/settings.json`) | gebaut, **Probebetrieb** (nur Protokoll `H:/ASH/Saved/ash_wache.log`), Selbsttest 13 Gruppen |
| 2 | Ash-Band über dem Eingabefeld (Mod `Tools/mods/ash-band`) | gebaut, installiert |
| 3 | Ash-Seitenleiste `/ash` (Log, Wache, Offen, Bilder; `Tools/hooks/ash_leiste.py`) | gebaut, installiert, Bilder bestätigt |
| 4 | Reiter „Chats“ (Herzschläge `H:/ASH/Saved/ash_chats/`) und PC-Meldungen | gebaut, installiert (`ash-band@ash` 0.3.1); Meldungen erreichen das Handy **nicht** |
| 5 | Morgen-Seite [Ash Morgen](https://claude.ai/artifact/SU93kG7wec45xoyLthXAgH), `Tools/hooks/ash_morgen.py`, Aufgaben `ash-morgen` (8:17) und `ash-antworten` (alle 30 Min. 8–22:30) | gebaut, Durchlauf bestätigt (11 Antworten übernommen) |
| 6 | Codex und weitere Modelle als Werkzeuge | **offen** |

Entwürfe und Pläne: `docs/superpowers/specs/2026-11-11-{schutz-hooks,ash-band,ash-leiste,ash-chats,morgen-seite}-design.md` und die gleichnamigen Pläne. Landkarte: `docs/README.md` unter „Lebende Dokumente“.

## Was der nächste Chat zuerst tut

1. **Ash-Wache auswerten und scharf schalten** (Plan `2026-11-11-schutz-hooks.md`, Aufgabe 4):
   - `grep -a -E "WÜRDE|FEHLER|SPERRE" /h/ASH/Saved/ash_wache.log`, jede Zeile einordnen (richtig, Fehlalarm, Fehler).
   - Bekannte Auffälligkeiten: `SPERRE KAPUTT` kam einmal vor (Ursache prüfen); Befehle von Unteragenten zählen für den Chat, der sie startet.
   - Fehlalarme zuerst mit einem Test in `Tools/hooks/test_ash_wache.py` festhalten, dann beheben.
   - S7even die Auswertung zeigen; erst nach seinem Ja `Tools/hooks/ash_wache.json` auf `"scharf"`.
2. **Teilprojekt 6 entwerfen** (Skill `superpowers:brainstorming`, dann Spezifikation und Plan):
   - Bestandsaufnahme, nur lesend: Ist Codex installiert (Version, Anmeldeart ChatGPT oder API-Schlüssel, nur Vorhandensein melden, nie Werte)? Gemini CLI? Kein Login auslösen, nichts installieren.
   - Vorgeschlagener Weg (Gespräch 11.11.): Codex als MCP-Server (`codex mcp-server`) in die Projekt-Einstellungen; Befehl wie `/codex-pruefen`: Codex bekommt Plan und Diff und schreibt nur einen Prüfbericht. Danach Gemini.
   - **Wichtig:** Ein Codex-Aufruf über MCP schreibt an den Claude-Hooks der Ash-Wache vorbei. Codex daher nur mit Lese-Sandbox (`read-only`) einbinden, Schreibrechte nur nach eigener Entscheidung von S7even.
   - Abo-Regel: nur vorhandene Abos, keine kostenpflichtigen Ersatzwege ohne ausdrückliche Freigabe.

## Regeln

- CLAUDE.md gilt, besonders: eine Frage pro Runde, Deutsch, kurz; nichts löschen, pushen oder PR ohne Ja; nachts keine Rückfragen.
- Der Mod läuft als installierte Kopie: nach Änderungen in `Tools/mods/ash-band/` die Version in `.claude-plugin/plugin.json` erhöhen, dann `claude plugin marketplace update ash` und `claude plugin update ash-band@ash`. Zum Ausprobieren im eigenen Chat erst den Skill `plugin-authoring` laden; er gibt den Mod-Ordner dieses Chats an.
- Die Kommandozeile `claude` (2.1.280) ist älter als der Mod-Kern der App: `claude plugin validate` lehnt `read`/`update` fälschlich ab, maßgeblich ist das fehlerfreie Laden in der App.
- Tests: Python mit Engine-Python `-I` (`Tools/hooks/test_*.py`), Mod-Logik mit `node Tools/mods/ash-band/hooks/*.test.ts`.

## Offene Fragen an S7even

- Auf der Morgen-Seite stehen vier Fragen auf „Später“ (Löschfragen je Punkt, Schilder spiegelverkehrt, Aussehen-Code, Kleidung ohne MetaHuman-Modell). Antwort dort oder im Chat.
- Meldungen ans Handy: Mod-Meldungen kommen nicht an. Weg über die Push-Funktion von Claude (PushNotification in einem Chat) als eigener kleiner Punkt?
- Die Leiste öffnet sich am PC noch nicht von selbst; Band und Leiste am Handy sind ungeprüft.
