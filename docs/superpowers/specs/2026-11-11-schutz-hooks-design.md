# Schutz-Hooks und Editorsperre – Entwurf

Stand 11.11.2026. Teilprojekt 1 von 6 der App-Anpassung (siehe „Gesamtbild“ unten).

## Ziel

Regeln, die bisher nur in CLAUDE.md stehen, werden technisch durchgesetzt: Kein Chat greift auf den Editor zu, während gespielt wird oder ein anderer Chat baut. Gefährliche Git- und Löschbefehle werden gesperrt oder nachgefragt. Nachts sperrt die Wache statt zu fragen, damit kein Chat an einer Rückfrage hängen bleibt.

## Vorgaben von S7even

- Weiter alles in der Claude-App bedienen, auch vom Handy. Kein eigenes Programm daneben (Gespräch 11.11., nach Prüfung des Codex-Entwurfs „Entwicklungszentrale v0.2“).
- Reihenfolge der Teilprojekte: zuerst Schutz-Hooks (11.11.).
- Bestehende Regeln gelten weiter: nur ein bauender Chat im Editor, vor Skripten Play prüfen, kein `reload_packages`, kein `git stash`, Löschen/Push/PR nur nach Ja, vor Ablage in `Ash/Content` fragen, nachts keine Rückfragen.

## Lösung

### Aufbau

- Ein Skript `Tools/hooks/ash_wache.py`, nur Standardbibliothek, läuft mit der Engine-Python (`G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe -I`).
- Eingetragen in `.claude/settings.json` des Projekts (wird committet, gilt für alle Chats in G:\Game):
  - `PreToolUse`, Matcher `Bash|Write|Edit|mcp__unreal-mcp__.*`
  - `SessionEnd`: gibt die Editorsperre des endenden Chats frei.
- Antwort an Claude Code über `hookSpecificOutput.permissionDecision`: `deny` (sperren, mit Grund), `ask` (Rückfrage an S7even) oder nichts (durchlassen).
- Einstellungen in `Tools/hooks/ash_wache.json`: `"modus": "probe" | "scharf"`. Pfade sind über Umgebungsvariablen überschreibbar (für den Selbsttest).

### Was als Editorzugriff zählt

- Bash-Befehle mit `ue_remote.py`, `run_check`, `run_look`, `run_fp_look`, `pruefrunde`, `pie_taste`, `pie_fenster`, `confirm_pie_dialog`.
- Unreal-MCP `call_tool`. `list_toolsets` und `describe_toolset` sind frei.
- Nicht dazu: `nachtwache_editor.ps1` (Editor starten/neu starten) bleibt immer erlaubt.

### Play-Erkennung

- Neueste aktive Logdatei `H:/ASH/Saved/Logs/Ash.log` bzw. `Ash_2.log` (keine `-backup-`-Dateien), letzte ca. 2 MB.
- Play läuft, wenn die letzte Zeile „Created PIE world“ jünger ist als die letzte Zeile „Shutting down PIE“. Zeitstempel im Log sind UTC.
- Läuft kein Editorprozess, gilt Play als beendet.
- Play gehört dem Chat mit der Editorsperre, wenn dieser höchstens 2 Minuten vor dem Play-Start zuletzt auf den Editor zugegriffen hat. Sonst gilt: S7even spielt selbst.

### Editorsperre

- Datei `H:/ASH/Saved/ash_editor.lock` (JSON: Chat-Kennung, Arbeitsordner, geholt um, zuletzt benutzt um; UTC).
- Der erste Editorzugriff eines Chats legt sie an (exklusives Anlegen, kein Überschreiben). Jeder weitere Zugriff des Besitzers erneuert „zuletzt benutzt“.
- Frei wird sie
  - beim Ende des Chats (`SessionEnd`),
  - wenn S7even oder der Besitzer sie löscht,
  - wenn sie 45 Minuten nicht benutzt wurde und kein `ue_remote.py`/`run_check` mehr läuft.
- Keine Freigabe allein nach Zeit, solange ein Editorskript läuft.

### Regeln

| Fall | Tagsüber (8–23 Uhr Ortszeit) | Nachts (23–8 Uhr) |
| --- | --- | --- |
| Editorzugriff, Play läuft und gehört nicht diesem Chat | sperren: „Play läuft seit …, warten“ | sperren |
| Editorzugriff, Sperre gehört einem anderen Chat | sperren: „Editor gehört Chat … seit …, nur ohne Editor vorbereiten“ | sperren |
| `git stash`, `git reset --hard`, `git checkout -- …` / `git checkout .`, `git clean` | sperren | sperren |
| `git push`, `gh pr create`, `git rm`, Löschen von `.uasset`/`.umap` (`rm`, `del`, `Remove-Item`) | Rückfrage | sperren, Hinweis: „in STAND.md unter ‚Fragen für morgens‘ eintragen“ |
| Skript für `ue_remote.py` enthält `reload_packages` | sperren | sperren |
| Skript enthält `delete_asset`, `delete_directory`, `delete_loaded_asset`; MCP-Werkzeug mit „delete“ im Namen | Rückfrage | sperren |
| Write/Edit in `Ash/Content` (G:/Game/Ash/Content, H:/ASH/Content): `.csv`, `.md`, `.txt` | sperren | sperren |
| Write/Edit in `Ash/Content`, andere Dateien | Rückfrage | sperren |

Sperr- und Rückfragetexte sind Deutsch und nennen die Regel, den Grund und was stattdessen zu tun ist.

### Probebetrieb und Fehler

- Start im Modus `probe`: Die Wache entscheidet wie im scharfen Betrieb, lässt aber alles durch und schreibt „WÜRDE SPERREN / WÜRDE FRAGEN …“ ins Protokoll. Nach einem Tag wertet ein Chat das Protokoll aus; S7even schaltet auf `scharf`.
- Stürzt die Wache selbst ab, lässt sie den Befehl durch und schreibt den Fehler ins Protokoll. Ein Fehler in der Wache darf die Nachtarbeit nicht anhalten.

### Protokoll

- `H:/ASH/Saved/ash_wache.log`, eine Zeile je Sperre, Rückfrage, Probe-Treffer, Sperrwechsel und Fehler: Zeit (UTC), Chat-Kennung, Entscheidung, Regel, gekürzter Befehl.
- Spätere Anzeigen (Statuszeile, Seitenleiste) lesen daraus und zeigen Ortszeit mit richtiger Sommer-/Winterzeit.

### Prüfung

- Selbsttest `Tools/hooks/test_ash_wache.py` mit `assert`: je Regel ein Fall für durchlassen, sperren und fragen, Tag und Nacht, Play eigener/fremder Chat/S7even, verwaiste Sperre, Absturz der Wache führt zu Durchlassen. Arbeitet mit Testpfaden, nie mit dem echten Log oder der echten Sperre.
- Probetag mit echtem Betrieb, danach Auswertung des Protokolls (Fehlalarme, verpasste Fälle).

## Was nicht dazugehört

- Schutz gegen absichtliche Umgehung (z. B. ein Skript, das ein anderes Skript schreibt und startet). Die Wache fängt die üblichen Wege ab.
- Codex und andere Modelle. Sie bekommen ihre Grenzen in Teilprojekt 6.
- Anzeigen. Die Sperre und das Protokoll werden erst in Teilprojekt 2 und 3 sichtbar.
- Änderungen an `run_check.sh` und dessen Play-Schloss `ash_pie.lock`.
- Rechtetrennung über Windows-Konten aus dem Codex-Entwurf.

## Gesamtbild (Teilprojekte, in dieser Reihenfolge)

1. Schutz-Hooks und Editorsperre (dieser Entwurf)
2. Gemeinsame Zustandsquelle und Statuszeile
3. Seitenleiste Ash mit Ash.log live
4. Chat-Übersicht und Handy-Meldungen
5. Morgen-Seite mit Antwort-Knöpfen (Artifact, auch am Handy)
6. Weitere Modelle: Codex als MCP-Werkzeug, danach Gemini

## Offene Fragen

- Reichen 45 Minuten für eine verwaiste Sperre, oder bauen Chats länger ohne Editorzugriff (z. B. lange Planungsphasen mitten im Bau)? Wird am Probetag geprüft.
- Läuft die geplante Aufgabe „Nachtwache“ unter G:\Game und damit unter denselben Hooks? Am Probetag prüfen; sie braucht nur `nachtwache_editor.ps1`, das frei bleibt.

## Aus STAND übernommen (15.11.2026)

- **Ash-Wache im Probebetrieb (11.11., ohne Editor):** Schutz-Hooks für alle Chats (Editorsperre, Play-Warten, Git-/Löschregeln, nachts sperren statt fragen), Selbsttest 11/11, protokolliert nur nach `H:/ASH/Saved/ash_wache.log`. Teilprojekt 1 von 6 der App-Anpassung. Ab 12.11.: Protokoll auswerten, scharf schalten (Plan Aufgabe 4). [Entwurf](superpowers/specs/2026-11-11-schutz-hooks-design.md), [Plan](superpowers/plans/2026-11-11-schutz-hooks.md). Dazu Ash-Band (Teilprojekt 2) und Ash-Seitenleiste (Teilprojekt 3, Öffnen mit `/ash`) sowie Chat-Übersicht (Reiter „Chats“) und PC-Meldungen (Teilprojekt 4) gebaut und für alle Chats installiert (Plugin `ash-band@ash` 0.3.1); Vorschaubilder in der Leiste bestätigt (S7even 11.11.). Morgen-Seite (Teilprojekt 5) gebaut und im Durchlauf bestätigt: [Ash Morgen](https://claude.ai/artifact/SU93kG7wec45xoyLthXAgH), Aufgaben `ash-morgen` (8:17) und `ash-antworten` (alle 30 Min. 8–22:30), Archiv [fragen-antworten.md](archiv/fragen-antworten.md). Offen: Meldungen erreichen das Handy nicht (Probe 11.11., eigener Punkt), Handy-Prüfung von Band und Leiste, Leiste öffnet sich am PC noch nicht von selbst; Teilprojekt 6 (Codex und weitere Modelle). [Plan Chats](superpowers/plans/2026-11-11-ash-chats.md), [Plan Morgen](superpowers/plans/2026-11-11-morgen-seite.md). [Plan Band](superpowers/plans/2026-11-11-ash-band.md), [Plan Leiste](superpowers/plans/2026-11-11-ash-leiste.md).
