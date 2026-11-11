# Entscheidung 0007: ESRPG-Fassung (Easy Survival RPG V5)

Datum: 2026-09-29 · Status: **entschieden: bei unserer Fassung bleiben, KI-Controller in Paket 7 selbst reparieren** · Bezug: Spec v2 §2 (Basis) und §7 (Risiko ESRPG-5.8-Brüche), Plan v2 Task 4 Spike D

## Frage
Gibt es eine neuere ESRPG-Fassung für Unreal 5.8, die die bekannten 5.8-Brüche behebt? Wenn ja: migrieren wir vor Paket 7 (Kampf/KI)?

## Vorgehen und Messung
- **Fab-Export** (`docs/fab-library/fab_library.json`, Stand 28.09.): Eintrag „Easy Survival RPG V5“, Typ `game-template`, gekauft am 22.10.2024, **letzte Änderung am Angebot 10.02.2025**. Das Angebot nennt die Engine-Versionen **5.0 bis 5.8**, es gibt also einen 5.8-Download.
- **Unser Stand im Projekt:** Gespeichert von welcher Engine (Kennung im Paketkopf):

  | Engine | Pakete unter `Content/EasySurvivalRPG` |
  |---|---|
  | UE 5.0 | 9.118 |
  | UE 5.3 | 4 |
  | UE 5.8 | 10 (von uns geänderte Tabellen/Widgets, siehe `docs/archiv/esrpg/esrpg-changes.md`) |

  → Unser ESRPG ist die **5.0-Fassung**, die Unreal 5.8 beim Laden umwandelt.
- **Bekannte Brüche unter 5.8** (Logs 27.–28.09.): AI-Controller referenzieren `PawnActionsComponent` (Klasse existiert in 5.8 nicht mehr), `/Engine/EngineMeshes/Humanoid` fehlt. Beides betrifft KI/Gegner (Paket 7), nicht die bisherigen Pakete.

## Einschätzung
Epic/Fab liefert pro Engine-Version eine eigens gespeicherte Fassung. Die 5.8-Fassung wurde mit hoher Wahrscheinlichkeit in 5.8 geöffnet und gespeichert; ob der Hersteller dabei die beiden Brüche behoben hat, lässt sich nur durch Herunterladen feststellen. Die Inhalte (Tabellen, Blueprints) sind laut Angebot seit Februar 2025 unverändert, größere Unterschiede sind daher unwahrscheinlich.

## Vergleich mit dem frischen 5.8-Download (29.09.)
S7even hatte die Fab-Fassung für 5.8 am 27.09. sauber geladen: `E:\Unreal Projekte Clean\EasySurvivalRPGV5` (`EngineAssociation 5.8`).
- **Engine-Kennung dort:** 9.140 × UE 5.0, 4 × UE 5.3, 2 × UE 5.6 (`Demo_Menu`) – der Hersteller hat für 5.8 **nichts neu gespeichert**.
- **Datei-Vergleich** (MD5 aller 4.576 Dateien unter `Content/EasySurvivalRPG`): keine Datei fehlt, keine ist zusätzlich; **nur 5 Dateien unterscheiden sich** – genau unsere Änderungen `DT_CraftingLists`, `DT_LootLists`, `DT_StartingEquipment`, `DT_Skills`, `UI_SkillTree` (alle in `docs/archiv/esrpg/esrpg-changes.md`; das Protokoll ist vollständig).
- **Bekannte Brüche auch im 5.8-Download:** `PawnActionsComponent` in `BP_AIController_Base`, `BP_AIController_Detour`, `BP_AIController_SmallAnimal`; `/Engine/EngineMeshes/Humanoid` in `SK_Jess_Skeleton`, `SK_Undead_Skeleton` (vermutlich nur Vorschau-Mesh).

## Entscheidung
1. **Keine Migration** – es gibt keine neuere oder reparierte Fassung.
2. **Paket 7 (Kampf/KI):** die drei AI-Controller prüfen und den toten `PawnActionsComponent`-Verweis entfernen bzw. Ash-Kindklassen der Controller anlegen (Spec §7, Plan B); Eintrag in `docs/archiv/esrpg/esrpg-changes.md`.
3. Den `Humanoid`-Verweis der Skelette nur beheben, falls er stört (Vorschau im Skelett-Editor); im Spiel ohne Wirkung.
4. `E:\Unreal Projekte Clean\EasySurvivalRPGV5` bleibt als unveränderte Referenz liegen (Vergleichsbasis für `docs/archiv/esrpg/esrpg-changes.md`).

## Kosten bei Irrtum
Gering: Paket 7 kann in beiden Fällen weitergehen; eine spätere Migration bleibt möglich, solange `docs/archiv/esrpg/esrpg-changes.md` vollständig geführt wird.
