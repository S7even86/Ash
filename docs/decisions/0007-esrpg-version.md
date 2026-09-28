# Entscheidung 0007: ESRPG-Fassung (Easy Survival RPG V5)

Datum: 2026-09-29 · Status: **offen, Vergleich mit frischer 5.8-Fassung nötig (Aufgabe für S7even, ca. 20 min)** · Bezug: Spec v2 §2 (Basis) und §7 (Risiko ESRPG-5.8-Brüche), Plan v2 Task 4 Spike D

## Frage
Gibt es eine neuere ESRPG-Fassung für Unreal 5.8, die die bekannten 5.8-Brüche behebt? Wenn ja: migrieren wir vor Paket 7 (Kampf/KI)?

## Vorgehen und Messung
- **Fab-Export** (`docs/fab-library/fab_library.json`, Stand 28.09.): Eintrag „Easy Survival RPG V5“, Typ `game-template`, gekauft am 22.10.2024, **letzte Änderung am Angebot 10.02.2025**. Das Angebot nennt die Engine-Versionen **5.0 bis 5.8**, es gibt also einen 5.8-Download.
- **Unser Stand im Projekt:** Gespeichert von welcher Engine (Kennung im Paketkopf):

  | Engine | Pakete unter `Content/EasySurvivalRPG` |
  |---|---|
  | UE 5.0 | 9.118 |
  | UE 5.3 | 4 |
  | UE 5.8 | 10 (von uns geänderte Tabellen/Widgets, siehe `docs/esrpg-changes.md`) |

  → Unser ESRPG ist die **5.0-Fassung**, die Unreal 5.8 beim Laden umwandelt.
- **Bekannte Brüche unter 5.8** (Logs 27.–28.09.): AI-Controller referenzieren `PawnActionsComponent` (Klasse existiert in 5.8 nicht mehr), `/Engine/EngineMeshes/Humanoid` fehlt. Beides betrifft KI/Gegner (Paket 7), nicht die bisherigen Pakete.

## Einschätzung
Epic/Fab liefert pro Engine-Version eine eigens gespeicherte Fassung. Die 5.8-Fassung wurde mit hoher Wahrscheinlichkeit in 5.8 geöffnet und gespeichert; ob der Hersteller dabei die beiden Brüche behoben hat, lässt sich nur durch Herunterladen feststellen. Die Inhalte (Tabellen, Blueprints) sind laut Angebot seit Februar 2025 unverändert, größere Unterschiede sind daher unwahrscheinlich.

## Nächster Schritt (S7even, ca. 20 min)
1. Epic Games Launcher → **Unreal Engine → Bibliothek → Tresor (Fab)** → „Easy Survival RPG V5“ → **Projekt erstellen**, Engine-Version **5.8**, Ordner z. B. `I:\Vergleich\ESRPG58` (**nicht** in `G:\Game`).
2. Claude vergleicht dann per Skript: Engine-Kennung der Pakete, Dateiliste, Zeilenzahlen der 37 Tabellen, ob `PawnActionsComponent`/`Humanoid` noch referenziert werden.

## Entscheidungsregel (nach dem Vergleich)
- **Brüche in der 5.8-Fassung behoben →** Migration vor Paket 7: frische 5.8-Kopie von `Content/EasySurvivalRPG` übernehmen, danach alle Zeilen aus `docs/esrpg-changes.md` erneut anwenden (derzeit 3 Einträge, per Skript/MCP in < 1 h).
- **Nicht behoben →** Wir bleiben bei der 5.0-Fassung und ersetzen die betroffenen AI-Controller in Paket 7 durch eigene Kind-Klassen (Spec §7, Plan B).

## Kosten bei Irrtum
Gering: Paket 7 kann in beiden Fällen weitergehen; eine spätere Migration bleibt möglich, solange `docs/esrpg-changes.md` vollständig geführt wird.
