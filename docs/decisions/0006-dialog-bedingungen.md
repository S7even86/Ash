# Entscheidung 0006: Dialog-Bedingungen und -Ereignisse

Datum: 2026-09-29 · Status: **entschieden (ESRPG erweitern), zur Kenntnisnahme S7even** · Bezug: Spec v2 §4.2 „Quests, Dialoge, Abstimmung“, §4.9 Questkette, Plan v2 Task 4 Spike C, Paket 12

## Frage
Kann das ESRPG-Dialogsystem Antworten an Bedingungen knüpfen (Fertigkeit, Ruf, Story-Flag, Gegenstand) und beim Wählen Ereignisse auslösen (Flag setzen, Abstimmung starten)? Oder brauchen wir das Defender Dialogue System (Fab, 5.8)?

## Befunde
- **`DT_DialogueReplies`** (212 Zeilen) hat die Spalten **`ConditionsID`** und **`EventID`** (Typ Name). In den Demo-Dialogen benutzt: 24 Antworten mit Bedingung (z. B. `ST_1`, `RR_2`, `GD_1`, `M_1`), 24 mit Ereignis (z. B. `GD_4`, `T_1`, `FH_1`), der Rest `None`.
- **`BP_Dialogue_Base`** hat die überschreibbaren Funktionen **`CheckConditions`** (Ergebnis `Success`, wird beim Zusammenstellen der Spieler-Antworten ausgewertet: `FindPlayerReplies`, `FindNpcReply`, `FindFirstReply`) und **`DoDialogueEvent`**.
- Die Demo-Dialoge (`BP_Dialogue_Fred`, `_Greg`, `_Stranger`, `_Undead_Trader`) sind Kind-Klassen, die `CheckConditions` überschreiben und je Präfix eine eigene Funktion aufrufen (`Condition_ST`, `Condition_GD`, `Condition_M`, `Condition_B`, `Condition_FH`).
- **`DT_Dialogues`** wählt pro Gesprächspartner die Dialog-Klasse und hat Tag-Abfragen **`GameQuery`/`PlayerQuery`** (Gameplay-Tag-Queries), mit denen sich je nach Story-Stand andere Einstiege wählen lassen.

## Entscheidung: ESRPG erweitern, Defender nicht nötig
1. **`BP_AshDialogue_Base`** (Kind von `BP_Dialogue_Base`, unter `Ash/Systems/Quests/`) überschreibt `CheckConditions` und `DoDialogueEvent` **einmal allgemein** und liest die ID als kleine Regel, statt je Dialog eigene Funktionen zu bauen. Vorschlag für die Schreibweise (Name-Spalte, keine neue Tabellenspalte nötig):

   | Bedingung (`ConditionsID`) | Bedeutung |
   |---|---|
   | `SKILL.Nahkampf.3` | Fertigkeit ≥ 3 (Attribut `Ash.Skill.Nahkampf`, siehe 0002) |
   | `FLAG.Ash.Story.Leader.Spared` | Story-Tag gesetzt (Weltzustand) |
   | `NOFLAG.Ash.Story.X` | Story-Tag nicht gesetzt |
   | `REP.Dorf.20` | Gruppen-Ruf ≥ 20 (P1) |
   | `ITEM.Quest_AshArtifact_Valley.1` | Gegenstand im Inventar |
   | `A&B` | mehrere Bedingungen |

   | Ereignis (`EventID`) | Wirkung |
   |---|---|
   | `SETFLAG.Ash.Story.X` | Story-Tag im Weltzustand setzen (Server) |
   | `VOTE.Leader` | Koop-Abstimmung starten (`AC_AshVote`, Einstimmigkeit) |
   | `QUEST.<Name>` / `GIVE.<Item>.<Anzahl>` | Quest starten / Gegenstand geben (ESRPG-Funktionen) |

2. Dialogtexte bleiben in ESRPG-Tabellen/StringTables (`ST_Ash_Dialogue_*`), eigene Zeilen mit Präfix `Ash_`.
3. Verschiedene Einstiege je Story-Stand über `GameQuery` in `DT_Dialogues`.

## Warum nicht Defender Dialogue System
ESRPG bringt die nötigen Haken schon mit (Bedingung/Ereignis je Antwort, Tag-Abfragen je Dialog) und ist mit Quests, Journal, Händlern und Replikation verbunden. Ein zweites Dialogsystem würde diese Anbindung verdoppeln. Defender bleibt Rückfall, falls in Paket 12 etwas fehlt (z. B. verzweigte Mehrspieler-Gespräche).

## Nachgeprüft per DSL (29.09. nachts)
- `BP_Dialogue_Base.CheckConditions` gibt in der Basis `true` zurück (reiner Haken zum Überschreiben); `DoDialogueEvent` ist leer.
- `FindPlayerReplies` nimmt eine Antwort nur auf, wenn `CheckConditions(ConditionsID)` `true` liefert.
- `BP_Dialogue_Fred.CheckConditions`: `switch` auf die ID (`M_1`, `ST_1` …) → je Fall eine eigene Funktion. Unsere allgemeine Regel-Auswertung ersetzt genau diesen `switch`.
- `BP_Dialogue_Base` ist ein **Actor**; der Ablauf läuft über `BP_PlayerManagerComponent`: `TryToStartDialogue_Server` → `SelectDialogueReply_Server` → `UpdateDialogue_Client`. Bedingungen und Ereignisse laufen damit **auf dem Server** – passend zum Weltzustand (Story-Flags) für Koop.

## Noch zu prüfen (Paket 12)
- Wie die Abstimmung (`VOTE.*`) den Dialog anhält, bis alle zugestimmt haben.

## Kosten bei Irrtum
Gering bis mittel: Die Regel-Schreibweise steckt nur in `BP_AshDialogue_Base` und in Tabellenzeilen. Ein späterer Wechsel zu Defender würde die Dialogtexte weiterverwenden, aber die Anbindung an Quests neu bauen.
