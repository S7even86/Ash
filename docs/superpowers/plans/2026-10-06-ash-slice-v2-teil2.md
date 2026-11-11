# Ash Slice v2, Teil 2: Umsetzungsplan Pakete 9–15 (Fertigkeiten, Siegel, Ruine, Questkette, Interface, Politur, Freundes-Test)

> **Status: Entwurf vom 06.10.2026 (Nachtarbeit, zur Abnahme durch S7even).** Nichts hieraus ist gebaut. Schrittfolgen, die ESRPG-Signaturen brauchen, werden wie in Teil 1 zu Beginn des jeweiligen Pakets mit `list_functions`/`read_graph_dsl` nachgeschärft; Schnittstellen, Daten, Prüfungen und Abnahmen hier sind bindend.

> **07.10.:** Das Interface ist ein eigenes Paket 13 (`docs/archiv/vor-umps/superpowers/plans/2026-10-07-ash-interface-paket13.md`); Politur ist Paket 14 (Task 7), der Freundes-Test Paket 15 (Task 8). In Task 5 ersetzt `DT_AshQuestInfo` das nicht existierende `DT_Quests`.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Aus der Spielschleife (Ende Teil 1) wird der komplette Vertical Slice „Der verschwundene Auftraggeber“: Fertigkeiten, die durch Tun wachsen; ein Weltzustand mit Siegel, Welt-Mana und Mana-Sicht; die Ruine mit Skelett-Wachen, Jagdtier und General; die Questkette in acht Schritten mit Dialogen, einstimmiger Abstimmung und Vision; Politur, Lokalisierung, Leistung, Release-Checkliste und der Freundes-Test (Tag `slice-01`).

**Architecture:** Wie Teil 1: reines Blueprint-Projekt auf ESRPG V5, neue Logik unter `Content/Ash/Systems/<System>/`, ESRPG über Kind-Blueprints, Komponenten, Tabellenzeilen und eigene Spielerwerte (`CustomAttributes`) erweitert; jeder Eingriff in ESRPG-Assets steht in `docs/reference/esrpg-lehren.md`. Alles server-autoritativ, Zustand repliziert, Speichern über `BPI_SaveData` (nicht räumlich geladen). Der **Weltzustand `BP_AshWorldState`** ist die einzige Quelle für Story-Flags, Siegel-, Mana- und Regionszustand; Data Layers werden aus ihm abgeleitet und nach dem Laden wiederhergestellt (Entscheidung 0005). Fertigkeiten folgen dem Muster der bereits gebauten Berufe (`AC_AshProfessions`, Entscheidung 0002: Stufen als eigene Spielerwerte, Vorteile als `DT_Skills`-Zeilen). Dialog-Bedingungen und -Ereignisse laufen über eine Regel-Schreibweise in `ConditionsID`/`EventID` (Entscheidung 0006). Werkzeugmuster je Paket wie bisher: `Tools/add_<x>.mjs` (Blueprint-DSL), `Tools/setup_<x>.py` (Editor-Python), `Tools/check_<x>.py` (Prüfung in PIE, 2 Spieler), Handtest-Seite für S7even.

**Tech Stack:** Unreal Engine 5.8.3 (Blueprints, World Partition + Runtime Data Layers, Level Instances, Level Sequence, Niagara, Post-Process-Materials, Gameplay Tags, OnlineSubsystemSteam), Epic Unreal MCP + All Toolsets, Python Remote Execution, Git + LFS.

**Spec:** `docs/superpowers/specs/2026-09-28-ash-slice-v2-design.md` (§4.2 Weltzustand/Siegel/Fertigkeiten/Magie/Quests, §4.4 Welt, §4.8–4.9 Inhalt und Questkette, §5 Pakete 9–15, §6 Qualität, §7 Risiken). Ergänzend: `docs/decisions/0002-fertigkeiten.md`, `0005-data-layers.md`, `0006-dialog-bedingungen.md`; Crafting-Spec `docs/archiv/vor-umps/superpowers/specs/2026-10-05-crafting-stufe1-design.md` (Berufe); Konzept V1 `docs/konzept/2026-09-28-ash-konzept-v1.md` §24–43 (Lore, Siegel, Magie, Prolog).

## Stand heute (06.10.) und Voraussetzungen aus Teil 1

Gebaut (lokal committet, teils nicht gepusht): Pakete 1–5 abgenommen (`week-02`, `week-03`, `week-05`); Paket 6 gebaut mit Himmel aus Dynamic Volumetric Sky, Lumen (abschaltbar), Nebel, Regen/Schnee, Schlaf-Übergang – Handtest fast fertig, Tag `week-06` offen; Wetter Schritt 1 (Bewölkungs-Index, Sequenzen, Regenstärke); Paket 7a (Rolle, Block/Parry, Ausdauer, Lock-on, Trefferreaktionen) und 7b (Banditen Nah/Bogen/Anführer auf ESRPG-`Human_Melee`-Basis mit Fantasy-Characters-Meshes, `AC_AshBandit`, `BP_AshBanditCamp` mit Nähe-Aktivierung und Neubesetzung nach 5 Tagen); Wasser (Schwimmen, Tauchen, Trinken, Nässe); Crafting Stufe 1 komplett (Tasks 1–12: Berufe `AC_AshProfessions`, Baupläne, Qualitätsstufen, Reparatur-Knopf, Wasserbehälter mit Schlucken, Berufs-Fenster `WBP_AshProfessions` auf Taste B; Abschluss 06.10.); neues Tal `L_AshValley` = Brushify-Fantasy-Demo (World Partition, 2 km, Dorf/Fort-Ruine/Windmühlen bei X 1280–1460 / Y 760–1500), altes Tal unter `Ash/Dev/Maps/`.

**Vor Paket 9 müssen abgeschlossen sein:** Paket 7 Rest (Wölfe nachts im Rudel, Grab-Regel, Handtests) und Paket 8 (Bauen mit Flagge, Speicher-Sperre, Koop-Laden, Temperatur/Müdigkeit je Spieler speichern, Tag `slice-loop`); Crafting Stufe 1 ist fertig (06.10.), das **Berufs-Fenster** `WBP_AshProfessions` (Taste B, `/Game/Ash/UI/`) existiert.

## Global Constraints

- Engine 5.8.3 unter `G:\Unreal Engine\UE_5.8`; Editor-Sprache **Englisch**.
- Neue Inhalte nur unter `Content/Ash/` nach Spec §3.1: `Systems/{Skills,WorldState,Seals,Magic,Quests}/`, `Characters/{Enemies,NPCs}/`, `World/Regions/Valley/`, `UI/`, `Dev/`. Fremde Pakete nur über das Lager `G:\AshLager` (ganzes Paket, headless) nach `Content/Vendor/<Paket>/`; nie direkt in Ash laden.
- **Keine ESRPG-Low-Poly-Optik im Spiel** (Regel 03./04.10.): sichtbare Meshes für Siegel, Ruine, Kreaturen, NPC-Kleidung aus realistischen Paketen; fehlt ein Ersatz, wird das gesagt statt ESRPG zu nehmen.
- **Nähe-Regel für KI** (05.10.): Kreaturen, Wachen, General spawnen oder wachen nur bei Spielern in Reichweite auf und werden außerhalb entfernt/schlafen gelegt; Zustand (tot, Respawn-Tag) liegt im Spawner (`BP_AshSaveActor`-Kind), nicht in den Figuren. Bilder/s mit und ohne Gruppe messen, bevor etwas „fertig“ heißt.
- Blueprints, kein C++, kein GAS, keine Modular Game Features. Eingriffe in ESRPG-Assets nur mit Eintrag in `docs/reference/esrpg-lehren.md` und Sicherung unter `Ash/Saved/VendorBackup/<Datum>/`.
- Präfixe `BP_Ash*`, `AC_Ash*`, `BPI_Ash*`, `BFL_Ash*`, `DT_Ash*`, `DA_Ash*`, `ST_Ash_*`, `WBP_Ash*`, `LS_Ash*` (Level Sequence), `DL_Ash*` (Data Layer), `LI_Ash*` (Level Instance). Log `LogAsh`, Präfix `Ash:`.
- Tabellen: Quelle `Tools/ash_tables/`; Änderungen per `DataTableTools.set_rows`/Python; **vor jedem Commit `Tools/archiv-altes-ash/export_tables.py`**.
- Texte: Deutsch zuerst in `ST_Ash_*` (Spalten `de` führend, `en`), Tabellen-Texte `NSLOCTEXT`; keine Hersteller-Doku wörtlich.
- Koop: 4 Spieler im Slice, Auslegung 8; ein Paket ist erst fertig, wenn es mit Host und Client lief (PIE, 2 Spieler, Listen Server). Tasten, die bei offenem ESRPG-Fenster gebraucht werden, sind UI-Knöpfe (Lehre 06.10.).
- Ein Commit pro Arbeitspaket, Tags `week-NN` nach Abnahme, Abschluss `slice-01`. **Push nur nach ausdrücklichem Ja von S7even** (mehrere Sitzungen committen lokal). Nie `--dangerously-skip-permissions`, nie `git checkout` auf Ordner mit fremder Arbeit.
- Lizenzen: nur ✅-Pakete (`docs/reference/asset-inventory.md` §9, `docs/reference/lager-lizenzen.md`); ❓/⚠️ höchstens als gekennzeichneter Platzhalter, vor Release ersetzt; CC-BY in die Credits.

## Review Focus

Fälle, die keine Aufgabe von allein abdeckt; jede Zeile bekommt ihren Test in der genannten Aufgabe:

1. **Fertigkeits-Stufe geht beim Laden verloren oder kommt beim Client nicht an:** eigene Spielerwerte (`CustomAttributes`) müssen nach Speichern → Laden und auf dem Client gleich sein; erwartet: Stufe Nahkampf 3 bleibt 3, Vorteil bleibt gelernt, Client-Anzeige zeigt 3. → Task 1, Schritt 6.
2. **Welt-Mana läuft bei langer Abwesenheit oder Zeitsprung aus dem Ruder:** Schlafen überspringt 8 Stunden auf einmal; erwartet: der Weltzustand rechnet 8 Stunden-Ticks nach (Mana ±, Siegel-Entzug), Werte bleiben 0–100, kein Sprung ins Negative. → Task 2, Schritt 7.
3. **Siegel-Reparatur im Koop, während ein Spieler weit weg ist:** Vision startet bei allen Spielern gleichzeitig, auch bei dem im Dorf; nach dem Ende stehen alle wieder frei, kein Spieler bleibt im Schwarzbild; der Data Layer schaltet auch für den Client um. → Task 3, Schritt 8.
4. **General-Kampf unterbrochen (Spieler stirbt, lädt, verlässt die Ruine):** Phase, Leben und Artefakt dürfen nicht doppelt entstehen; erwartet: General setzt sich nach Verlassen der Arena zurück (Leben voll, Phase 1), nach Tod und Grab-Holen ist er noch da, nach Sieg bleibt er tot auch nach Laden, das Artefakt liegt genau einmal. → Task 4, Schritt 7.
5. **Abstimmung mit abgemeldetem oder nachgerücktem Spieler:** nur verbundene `PlayerState`s zählen; ein Spieler, der während der Abstimmung beitritt, sieht das Abstimmungsfenster mit Restzeit; verlässt der einzige Gegenstimmer, wird die Abstimmung mit den verbliebenen Stimmen entschieden. → Task 5, Schritt 6.
6. **Questkette aus einem alten Spielstand:** Spielstand aus Schritt 3 laden, nachdem Schritt 4 schon gebaut war; erwartet: Journal, Flags und NPC-Zustände passen zum Spielstand (Auftraggeber verschwunden, Pergament im Inventar), kein Schritt doppelt. → Task 5, Schritt 7.

---

## Arbeitsweise mit den Werkzeugen (für jede Aufgabe)

**MCP-Aufrufe** über `mcp__unreal-mcp__call_tool` (Toolsets wie Teil 1; `describe_toolset` bei Unsicherheit). **Python** über `Tools/ue_remote.py "<skript> <args>" --project Ash`. **Prüfungen** laufen mit `Tools/run_check.sh <script> <TAG>` in PIE mit **2 Spielern** (Skripte brechen ab, wenn Play nicht auf 2 steht). **Handtests** bekommen je Paket eine Artifact-Seite (db-Sammlung `checks`, Ergebnisse per `ArtifactData` lesen) und eine Repo-Kopie `docs/tests/week-NN-checkliste.md`.

**Bekannte Ash-Bausteine (Teil 1 / Crafting / Wasser):** `Core/BP_AshGameMode`, `BP_AshGameState` (SkipNight, Schläfer, ApplyLocalSettings), `BP_AshSaveActor` (Basis für speicherbare Verwalter), `BFL_AshWorld`, `BFL_AshSettings`, `DT_AshGameplayTags`; `Systems/Weather/BP_AshWeatherManager` (+ `BP_AshSkyDriver_DVS`, `BP_AshDVS`; Stunden-Ereignis `OnHourPassed`, `SkipToMorning`), `Systems/Survival/{AC_AshTemperature, AC_AshFatigue}`, `Systems/Combat/{AC_AshDodge, AC_AshLockOn, AC_AshBandit, BP_AshBanditCamp}`, `Systems/Crafting/{AC_AshProfessions, AC_AshCraftTracker, BP_AshAbility_Plan}`, `Systems/Water/AC_AshWater`, `Systems/Camera/AC_AshCameraMode`, `Characters/Enemies/{BP_AshEnemy_Bandit_Base, _Melee, _Archer, _Leader, DT_AshEnemyAttributes, DT_AshAnimations_Bandit}`, `Characters/Player/BP_AshPlayerCharacter`, `Items/{BP_AshBed, BP_AshBedroll, BP_AshCampfire, BP_AshCarcass, BFL_AshItems}`, `UI/WBP_AshWorkbenchContainer`, `UI/WBP_AshSleepFade`.

**ESRPG-Befunde, die hier gebraucht werden:** `BP_PlayerManagerComponent.TryToLearnCharacterSkill_Server` prüft Attribute + Skillpunkte, nicht das Level (0002); `BP_AttributesComponent.SetCustomAttribute` + `CalculateAttributes` (0002); `DT_DialogueReplies.ConditionsID/EventID`, `BP_Dialogue_Base.CheckConditions/DoDialogueEvent`, Dialoge laufen über `BP_PlayerManagerComponent.TryToStartDialogue_Server → SelectDialogueReply_Server → UpdateDialogue_Client` (0006); `DT_Dialogues.GameQuery/PlayerQuery` für Einstiege je Story-Stand; ESRPG speichert Data-Layer-Zustände nicht (0005); ESRPG speichert/erzeugt NPCs selbst neu (Banditen-Lager zählt deshalb Lebende im Radius); Quest-Task-Komponenten `BP_QuestTaskComponent_{KillCharacter, Crafting, ItemRequired, TimeRemaining, …}`, Journal `DT_JournalNotes`, Interest Points `BP_InterestPoint_Sphere`.

---

## Animations-Kapitel (zwischen Paket 8 und 9, Entscheidung S7even 07.10.)

> **Stand 11.10.2026:** Kapitel vorgezogen (vor Paket 8, S7even 11.10.). GASP-Probe gebaut (Zweig `spike-gasp`, Bericht
> `docs/archiv/vor-umps/analysis/2026-10-11-gasp-probe-bericht.md`), Bestandsaufnahme und Sichtung mit Karten im Lager laufen
> (`docs/analysis/2026-10-11-animations-kapitel-stand.md`). Neu entschieden: Schusswaffen fallen ganz weg, Gießkanne bleibt (Farming).

> Eigener Abschnitt, **nach** Tag `slice-loop` (Paket 8) und **vor** Paket 9. Ein eigener Detailplan (superpowers:writing-plans) entsteht zu Beginn. Davor der GASP-Spike (≤ 2 Tage, Memory „GASP“) als Entscheidungshilfe.

- **Quelle:** Quaternius UAL 1+2 (CC0, im Lager `Vendor/QuaterniusUAL`, 4 × 43 Sequenzen, ein Skelett). Dazu die vorhandenen Close Combat / Flexible Combat Sets. Jede Animation erst am MetaHuman ansehen (stilisiert handanimiert).
- **Retarget:** IK Retargeter UAL-Skelett → MetaHuman im Lager (Lehren: Root-Motion-Op auf `root`, nur Sequenzen neu erzeugen; Memory „MetaHuman retarget lessons“). Danach als ganzes Paket nach Ash.
- **Gesammelte Wünsche:**
  - Trinken am Wasser (Knien/Schöpfen)
  - Ausholen mit Ton
  - Hinlegen/Aufstehen (Schlafrolle)
  - Fackel/Laterne
  - Schwert-Kombos und Block aus UAL
  - Ernten/Säen und Bäume fällen
  - Truhe öffnen
  - Tragen
  - **Alle Waffenklassen (Wunsch S7even 07.10.), je ein vollständiger Satz:** Ruhehaltung, Laufen, Angriffe/Kombo, Block, Treffer-Reaktion, Ziehen/Wegstecken.
    - Unbewaffnet (Faust)
    - Messer/Dolch
    - Einhandschwert
    - Axt (Waffe und Werkzeug)
    - Speer
    - Zweihänder
    - Bogen (Zielen, Spannen, Schießen)
    - Werkzeuge (Spitzhacke, Fackel)
    - **Lücke:** Quaternius hat keinen Speer, keinen Zweihänder und keinen Axt-Kampf. Dafür andere lizenzierte Quellen suchen: Close Combat, Flexible Combat, Hyper v4 (Cosmos), sonst Kauf.
    - Schild und Beidhändigkeit kommen erst in P1, siehe unten.
- **Gesamte Bewegung überarbeiten (Wunsch S7even 07.10.):**
  - Ruhehaltung mit Variationen, Gehen/Joggen/Sprinten mit Start und Stopp, Drehen auf der Stelle, Richtungswechsel.
  - Hänge, Ducken/Schleichen, Springen/Landen (hart/weich, Abrollen nach Sturz), Schwimmen/Tauchen, Klettern/Vault (falls im GASP-Spike machbar).
  - Gleiches Gefühl in Ich-Sicht und Schulter-Sicht.
  - **Weg:** Der GASP-Spike entscheidet zwischen Motion Matching (GASP) und überarbeitetem ESRPG-AnimBlueprint.
  - **Bedingung:** ESRPG-Kopplungen bleiben intakt: Schrittgeräusche, Ausdauer beim Sprinten, Blick/Aim, Haltungen (Community-Warnung: fremde Bewegungssysteme brechen genau diese, Threads `1431654046024073287`, `1471612809199616151`). Kein Wechsel auf den Mover-Pawn.
  - **Prüfung:** Koop mit 2 Spielern, keine Ruckler oder Teleports beim Mitspieler.
- **Regel:** Spieler-Animationen nur über `DT_AshAnimations_Player` (MetaHuman), nie `DT_Animations_Player` (Jess).
- **Nicht hier:** Schild und Beidhändigkeit (P1).

---

## Paket 9

### Task 1: Fertigkeiten durch Nutzung – Nahkampf, Fernkampf, Überleben (Handwerk = Berufe)

**Ruling vorab (aus dem Crafting-Plan übernommen):** Die Spec nannte vier Fertigkeiten inkl. „Handwerk“. Handwerk ist inzwischen als **Berufe** gebaut (`AC_AshProfessions`: Holz+Bauhandwerk, Leder+Schneidern, Schmieden; 5 Stufen; Erfahrung nur durch Herstellen). Paket 9 baut deshalb die drei **Kampf-/Überlebens-Fertigkeiten** nach demselben Muster und zeigt beides in **einem** Fenster „Fertigkeiten & Berufe“. Keine zweite Erfahrungs-Pipeline für Handwerk.

**Files:**
- Create (Editor): `/Game/Ash/Systems/Skills/{AC_AshSkills, DT_AshSkills, DT_AshSkillPerks (= Zeilen für ESRPG DT_Skills), WBP_AshSkillsWindow, WBP_AshSkillRow, WBP_AshSkillUpToast}`, Gameplay-Tags `Ash.Skill.{Melee,Ranged,Survival}` in `DT_AshGameplayTags`
- Modify: `BP_AshPlayerCharacter` (Komponente), ESRPG `DT_Skills` (neue Zeilen `Ash_Melee_*`, `Ash_Ranged_*`, `Ash_Survival_*` → `reference/esrpg-lehren.md`), ESRPG-Pausemenü-Kind `WBP_AshPauseMenu` (Knopf „Fertigkeiten“; falls das Berufs-Fenster aus Crafting Task 11 schon existiert, bekommt es einen Reiter)
- Create: `Tools/add_skills.mjs`, `Tools/setup_skills.py`, `Tools/ash_tables/apply_skills.py`, `Tools/check_skills.py`, `docs/tests/week-09-checkliste.md`

**Interfaces:**
- Consumes: `AC_AshProfessions` (Muster: Stufe als `SetCustomAttribute(Ash.Profession.*)`, Aufstiegs-Meldung), ESRPG `BP_DamageSystemComponent` (Treffer-Ereignis mit Verursacher und Schadensart), `BP_AshCarcass`/Sammel-Blueprints (Ernte-Ereignis), `TryToLearnCharacterSkill_BPI`, `DT_Skills`.
- Produces: `AC_AshSkills` (am Charakter, Server, `BPI_SaveData`-Teil des Spielers): `AddSkillXP(SkillTag, Amount)` (Server), `GetSkillLevel(SkillTag) → int` (1–10), `GetSkillXP(SkillTag) → float`, Dispatcher `OnSkillLevelUp(SkillTag, NewLevel)` (Multicast an den Besitzer → `WBP_AshSkillUpToast`). Stufen als Spielerwert `Ash.Skill.<Name>` (Spec §4.2, 0002). `DT_AshSkills` (Zeile je Fertigkeit: `XPPerLevel[10]`, Erfahrungs-Quellen mit Beträgen). Vorteile = `DT_Skills`-Zeilen mit `RequiredCharacterAttributes = [Ash.Skill.<Name> ≥ Stufe]`, `RequiredSkillPoints 0`, `RequiredCharacterLevel 0`, Wirkung über `BonusAttributes`.

**Inhalt (Slice):**

| Fertigkeit | Erfahrung durch | Vorteile (Stufe → Wirkung) |
|---|---|---|
| Nahkampf (`Ash.Skill.Melee`) | Treffer mit Nahkampfwaffe gegen Gegner (+4), Parade (+6), Kill (+10) | 2: Ausdauerkosten Angriff −10 % · 4: Nahkampfschaden +10 % · 6: Parry-Fenster 0,2 → 0,3 s (Wert in `DT_AshCombatTuning` über BonusAttribute `Ash.Combat.ParryWindowBonus`) |
| Fernkampf (`Ash.Skill.Ranged`) | Pfeiltreffer (+4), Kopftreffer (+8), Kill (+10) | 2: Zielwackeln −20 % · 4: Fernkampfschaden +10 % · 6: Spannzeit −15 % |
| Überleben (`Ash.Skill.Survival`) | Sammeln (+1 je Vorgang), Zerlegen (+5), Nacht im Freien überstanden (+10), Feuer entzündet (+2) | 2: Kräuter/Beeren ab 30 m hervorgehoben (Umriss-Material 3 s nach Taste) · 4: Kälte-Schwelle −5 °C · 6: Zerlegen gibt +1 Ertrag |

Erfahrung je Stufe: `XPPerLevel = [20, 40, 70, 110, 160, 220, 290, 370, 460, 560]` (kumulativ ~2,3 k bis Stufe 10; Slice-Spieler erreichen Stufe 4–6). Werte in `DT_AshSkills`, änderbar ohne Blueprint-Eingriff.

- [ ] **Schritt 1: Tabellen und Tags** (Claude) — `DT_AshGameplayTags`: `Ash.Skill.Melee/Ranged/Survival`, `Ash.Combat.ParryWindowBonus`, `Ash.Combat.StaminaCostMul`, `Ash.Ranged.SwayMul`, `Ash.Ranged.DrawTimeMul`, `Ash.Survival.ColdOffset`, `Ash.Survival.HarvestBonus`. `DT_AshSkills` (Struct `S_AshSkill {Tag, DisplayName (Text), XPPerLevel (Array<int>), Sources (Map<Name,float>)}`) mit den drei Zeilen. Vorteils-Zeilen in ESRPG `DT_Skills` per `Tools/ash_tables/apply_skills.py` (`set_rows`; Spalten wie in 0002; `BonusAttributes` mit den Tags oben; Icon-Pfade aus `Craft Resources Icons`/eigene). Eintrag `reference/esrpg-lehren.md`. Export.
- [ ] **Schritt 2: `AC_AshSkills`** (Claude, DSL `add_skills.mjs`) — Variablen `SkillXP (Map<GameplayTag,float>)`, `SkillLevel (Map<GameplayTag,int>)` (Server, über Spieler-Spielstand gesichert, s. Schritt 6). `AddSkillXP`: nur Server; XP addieren; solange `XP ≥ XPPerLevel[Level]`: Level +1, `SetCustomAttribute(Ash.Skill.<Name>, Level)` + `CalculateAttributes`, dann für jede Vorteils-Zeile der Fertigkeit mit `RequiredCharacterAttributes` erfüllt `TryToLearnCharacterSkill_BPI` (ESRPG prüft selbst), Multicast `OnSkillLevelUp`. `BeginPlay` (Server): Spielerwerte aus `SkillLevel` setzen (nach Laden). Wirkungen der Vorteile lesen die betroffenen Komponenten als Spielerwert: `AC_AshDodge`/Ausdauerkosten → `Ash.Combat.StaminaCostMul`; Parry-Fenster in `CheckBlocking`-Override → `Ash.Combat.ParryWindowBonus`; Bogen-Sway/Spannzeit → ESRPG-Bogen-Logik per `list_functions BP_UsableItem_Bow` finden, in `BP_AshWeapon_Bow` überschreiben; Kälte-Schwelle → `AC_AshTemperature` liest `Ash.Survival.ColdOffset`; Ertrag → `BP_AshCarcass`-Loot-Multiplikator.
- [ ] **Schritt 3: Erfahrungs-Hooks** (Claude, DSL) — Nahkampf/Fernkampf: in `BP_AshPlayerCharacter` am Treffer-Ereignis des eigenen Schadens (ESRPG `BP_DamageSystemComponent` Dispatcher für „Schaden verursacht“ per `list_events`; sonst Hook in der Trefferfunktion der Ash-Waffen) → `AddSkillXP` nach Schadensart Melee/Ranged; Kill-Bonus über das Tod-Ereignis des Gegners (`AC_AshBandit` meldet dem letzten Angreifer); Parade-Bonus aus dem Parry-Zweig von `CheckBlocking`. Überleben: `Collect`-Pfad der Sammel-Blueprints (`BP_AshCollectable_*`, Foliage-Ernte `FT_*`/`BP_AshInstanced_*` – Hook im ESRPG-Ernte-Ereignis am Spieler, per `list_events BP_Character_Player` „Harvest/Collect“), `BP_AshCarcass` Öffnen, `BP_AshCampfire` Anzünden, `BP_AshGameState` bei Sonnenaufgang für Spieler ohne Dach (Trace nach oben) im Freien.
- [ ] **Schritt 4: Fenster „Fertigkeiten & Berufe“** (Claude, DSL/UMG) — `WBP_AshSkillsWindow` (Kopie-Stil von `WBP_AshWorkbenchContainer`): links Reiter „Fertigkeiten“ (3 × `WBP_AshSkillRow`: Name, Stufe, Balken XP/XPPerLevel, nächste Vorteile grau/aktiv), rechts Reiter „Berufe“ (das vorhandene `WBP_AshProfessions` aus Crafting Task 11 wird hier als Reiter eingebettet; es zeigt Stufe, Erfahrung und Balken je Beruf). Öffnen über Knopf im `WBP_AshPauseMenu` (UI-Knopf, kein Pawn-Key) und Taste K außerhalb von ESRPG-Fenstern. `WBP_AshSkillUpToast`: 3 s Einblendung „Nahkampf 3 – Ausdauerkosten −10 %“, Text aus `ST_Ash_Skills`.
- [ ] **Schritt 5: `check_skills.py`** (Claude) — PIE 2 Spieler: Host schlägt Trainingsgegner (Übungsplatz L_AshTests) 5× → Melee-XP 20 → Stufe 2, Spielerwert `Ash.Skill.Melee == 2`, ESRPG-Skill `Ash_Melee_Stamina` gelernt, Ausdauerkosten eines Angriffs 15 → 13,5; Client sammelt 20 Kräuter → Survival Stufe 2; Fernkampf: 5 Pfeiltreffer → Stufe 2. Negativkontrolle: Treffer gegen Mitspieler gibt keine XP (kein Eigenbeschuss).
- [ ] **Schritt 6: Speichern und Replikation** (Review-Focus 1) — Variante A: `CustomAttributes` werden von ESRPG im Spieler-Spielstand mitgespeichert (laut 0002 wahrscheinlich): Prüfung in `check_skills.py`: Stufe 3 setzen → Speichern (Bett) → Laden → `GetSkillLevel == 3`, Vorteil weiter aktiv, Client-Fenster zeigt 3. Variante B (falls A FAILED): `AC_AshSkills` schreibt `SkillXP/SkillLevel` selbst über ESRPGs Spieler-`SaveData_BPI`/`LoadData_BPI` (Erweiterung in `BP_AshPlayerCharacter`, Muster aus `AC_AshProfessions`/Paket 8 Temperatur-Speicherung). Ruling im Ledger.
- [ ] **Schritt 7: Handtest** (S7even) — `docs/tests/week-09-checkliste.md` + Seite „Ash Testlauf Fertigkeiten“: Aufstiegs-Meldung erscheint; Fenster zeigt Fertigkeiten und Berufe; Vorteil spürbar (Ausdauer); Kräuter-Hervorhebung ab Überleben 2; nach Laden alles gleich; im Koop sieht jeder nur seine eigenen Stufen.
- [ ] **Schritt 8: Commit, Tag `week-09`** (Export vorher).

**Abnahme:** `check_skills.py` PASSED (alle Teile), Handtest komplett; keine ESRPG-Datei außer `DT_Skills` geändert.

---

## Paket 10

### Task 2: Weltzustand und Welt-Mana

**Files:**
- Create (Editor): `/Game/Ash/Systems/WorldState/{BP_AshWorldState, DA_AshRegion_Valley, S_AshRegionState, E_AshSealState, DT_AshManaTuning, BFL_AshWorldState}`, Tags `Ash.Region.Valley`, `Ash.Story.*` (Liste aus Task 5), `Ash.Seal.Valley`
- Modify: `BP_AshGameMode` (spawnt den Weltzustand), `BP_AshWeatherManager` (ruft `OnHourPassed` – vorhanden), `BP_AshPlayerCharacter` (Mana-Regeneration), `BFL_AshWorld` (`GetWorldState(WorldContext)`)
- Create: `Tools/add_worldstate.mjs`, `Tools/setup_worldstate.py`, `Tools/check_worldstate.py`

**Interfaces:**
- Consumes: `OnHourPassed(Hour)` und `SkipToMorning` des Wettermanagers (Zeitsprung liefert Anzahl übersprungener Stunden – Erweiterung: `OnHoursSkipped(Count)`), `BP_AshSaveActor` als Basis, Entscheidung 0005 (Data-Layer-Wiederherstellung).
- Produces: `BP_AshWorldState` (Kind von `BP_AshSaveActor`, repliziert, nicht räumlich geladen, genau eine Instanz, vom GameMode auf dem Server gespawnt oder in der Karte platziert – Ruling: **in der Karte platziert** wie `BP_AshBanditCamp`, damit ESRPG ihn speichert): `Regions (Array<S_AshRegionState>)` mit `{RegionTag, Mana 0–100, Corruption 0–100, SealState (Intact/Damaged/Repaired/Broken), Threat 0–5, Attention 0–5}`; `StoryFlags (GameplayTagContainer, rep)`; Zähler `MagicUseTotal`, `GeneralsKilled`, `GeneralsSpared`. Funktionen (Server): `SetStoryFlag(Tag)`, `HasStoryFlag(Tag) → bool`, `GetRegion(Tag) → S_AshRegionState`, `ModifyMana(Tag, Delta)`, `SetSealState(Tag, State)`, `AddAttention(Tag, Amount)`, `TickHours(Count)`; Dispatcher `OnStoryFlagSet(Tag)`, `OnRegionChanged(Tag)`, `OnSealStateChanged(Tag, State)`. `BFL_AshWorldState.GetManaFactor(WorldContext, Location) → float` (0–1 aus Regions-Mana: 1,0 bei ≥ 60, linear bis 0,05 bei ≤ 10).
- `DA_AshRegion_Valley`: `RegionTag`, `DisplayName`, `BaseRegen 0,8 /h`, `SealDrain 0,5 /h (Damaged) / 0,2 (Repaired) / 0 (Intact)`, `Vitality 1,0`, Data Layers `DL_AshValley_Corrupted`, `DL_AshValley_Healthy` (Task 4), Spawn-Tabellen je Zustand (Task 4).
- Startwerte Slice: Mana 55, Corruption 35, SealState Damaged, Threat 3, Attention 0.

- [ ] **Schritt 1: Datenstrukturen** (Claude) — `S_AshRegionState`, `E_AshSealState`, `DA_AshRegion` (Primary Data Asset-Klasse) + Instanz `DA_AshRegion_Valley`, `DT_AshManaTuning` (eine Zeile: Schwellen 40/20/10, Regen-Grundwert, Entzüge, Aufmerksamkeits-Schwelle 5, Jagdtrupp-Größe 2). Tags.
- [ ] **Schritt 2: `BP_AshWorldState`** (Claude, DSL) — Variablen/Funktionen wie oben; `TickHours(Count)`: je Stunde `Mana = clamp(Mana + BaseRegen × Vitality × (1 − Corruption/200) − SealDrain(SealState) − ManaUsedThisHour, 0, 100)`, `ManaUsedThisHour = 0`; Schwellen setzen `Corruption` (bei Mana < 20: +0,5/h bis 80; bei Mana ≥ 60 und Siegel repariert: −1/h bis 0); `Attention` fällt alle 2 Stunden um 1. Speichern: `SaveData_BPI/LoadData_BPI` (Muster `BP_AshBanditCamp`) für `Regions`, `StoryFlags`, Zähler; nach `LoadData_BPI` Data Layers nach 0005 wiederherstellen (Task 4 liefert die Layer; hier nur der Aufruf `ApplyRegionVisuals`). Platzierung in `L_AshValley` (Outliner-Ordner `Ash/System`, `is_spatially_loaded=false`) und auf `L_AshTests`.
- [ ] **Schritt 3: Wettermanager-Kopplung** (Claude) — `BP_AshWeatherManager.OnHourPassed` → `WorldState.TickHours(1)`; `SkipToMorning` → `OnHoursSkipped(n)` → `TickHours(n)`. `BFL_AshWorld.GetWorldState` (Suche einmal, Cache).
- [ ] **Schritt 4: Welt-Mana am Spieler** (Claude, DSL) — Spec §4.2 „Umdeutung“: ESRPG-`ManaRegeneration` des Spielers wird jede Sekunde mit `GetManaFactor(Location)` multipliziert (Server; Funktion in `BP_AttributesComponent` per `list_functions`, bevorzugt über eigenen Spielerwert `Ash.Magic.ManaRegenMul`, den ESRPG in `CalculateAttributes` einrechnet, falls `ManaRegeneration` einen Multiplikator-Bonus kennt; sonst Timer in `BP_AshPlayerCharacter` setzt `SetCustomAttribute(ManaRegeneration)`). Jeder Zauber meldet `WorldState.ModifyMana(Region, −Cost)` + `AddAttention(Region, 1)` + `MagicUseTotal +1` (Hook in der Ash-Zauber-Kindklasse, Task 3).
- [ ] **Schritt 5: Aufmerksamkeit → Jagdtrupp** (Claude, DSL) — bei `Attention ≥ 5`: einmalig 2 Jagdtiere (Task 4 `BP_AshEnemy_Hound`) 60–90 m vom Verursacher spawnen (Nähe-Regel: entfernt nach 10 min ohne Spielerkontakt), `Attention = 0`, Log `Ash: Jagdtrupp`. Vor Task 4 als Platzhalter 2 Wölfe.
- [ ] **Schritt 6: `check_worldstate.py`** — Startwerte; 1 Stunde → Mana 55 → 55 + 0,8×1×0,825 − 0,5 ≈ 55,16 (±0,05); `ModifyMana(−50)` → 5 → Corruption steigt pro Stunde, `GetManaFactor` ≈ 0,05; Speichern/Laden: Werte gleich; Client liest `HasStoryFlag` nach `SetStoryFlag` auf dem Server innerhalb 1 s.
- [ ] **Schritt 7: Zeitsprung** (Review-Focus 2) — `SkipToMorning` von 22:00 → 6:00: `TickHours(8)` genau einmal; Mana nach 8 Ticks rechnerisch gleich 8 Einzelticks; Werte innerhalb 0–100 auch bei Mana 1 und Siegel Broken (Entzug 2/h).
- [ ] **Schritt 8: Commit** (Tag erst nach Task 3).

**Abnahme:** `check_worldstate.py` PASSED; Weltzustand liegt in beiden Karten; `reference/esrpg-lehren.md` ohne neue ESRPG-Eingriffe (außer ggf. Mana-Multiplikator).

### Task 3: Siegel, Erwachen, Mana-Sicht, Heilung

**Files:**
- Create (Editor): `/Game/Ash/Systems/Seals/{BP_AshSeal, BP_AshManaSource, LS_AshVision_Valley, WBP_AshVisionText}`, `/Game/Ash/Systems/Magic/{AC_AshManaSight, M_AshManaSight_PP, MI_AshManaSight, NS_AshManaVeins, BP_AshSpell_Heal (Kind der ESRPG-Heil-Ability), BPI_AshManaVisible}`, Item-Zeilen `Quest_AshArtifact_Valley`, `Ash_Spellbook_Heal` (Lern-Item, Kind von `BP_Ability_AddBlueprint`-Muster bzw. ESRPG-Zauber-Lern-Item), Tags `Ash.Story.Awakened`, `Ash.Story.SealRepaired`
- Modify: `BP_AshPlayerCharacter` (Komponente, Taste), `DefaultInput.ini` (`AshManaSight` = Q – prüfen, ob Q frei; sonst Y), ESRPG `DT_Items`/`DT_Abilities`/`DT_Items_Abilities` (neue Zeilen → `reference/esrpg-lehren.md`)
- Create: `Tools/add_seal.mjs`, `Tools/add_manasight.mjs`, `Tools/setup_seal.py`, `Tools/check_seal.py`, `Tools/check_manasight.py`

**Interfaces:**
- Consumes: `BP_AshWorldState` (Task 2), ESRPG-Interaktionsbasis (`BP_InteractionObject_Base` o. ä., per `find_assets`), ESRPG-Heil-Ability (`BP_Ability_*Healing*`), `BP_AshGameState` (Multicast-Startzeit wie `WBP_AshSleepFade`).
- Produces: `BP_AshSeal` (Kind der ESRPG-Interaktionsbasis, `BPI_AshManaVisible`, nicht räumlich geladen, Mesh: `Free Dark Fantasy Stone Statue, Pedestal, and Sword` ✅ oder Lost-Ruins-Altar; Nanite): `SealTag`, Zustand aus dem Weltzustand; Interaktion ohne `Ash.Story.Awakened` → **Erwachen** (Server: Flag setzen, Zauber Heilung lernen für alle Spieler der Session, Mana-Sicht freischalten, 3-s-Puls-VFX, Journal-Notiz); mit `Ash.Story.Awakened` und ohne Artefakt → Hinweis-Text; mit `Quest_AshArtifact_Valley` im Inventar → **Reparatur**: Item entfernen, `SetSealState(Repaired)`, `Threat −2`, `SetStoryFlag(Ash.Story.SealRepaired)`, Vision starten. `AC_AshManaSight` (lokal am Spieler): Taste schaltet Post-Process (`MI_AshManaSight`: Entsättigung 0,8, Kanten, blaue Tönung) und `NS_AshManaVeins` an allen `BPI_AshManaVisible`-Actors im Umkreis 150 m (Adern vom Boden zum Objekt, Helligkeit = Regions-Mana/100) für max. 10 s, Ausdauer −5/s, Abklingzeit 5 s; nur wenn `Ash.Story.Awakened`. `BP_AshManaSource` (Deko-Actor: Quelle/Stein mit `BPI_AshManaVisible`, 6–8 Stück im Tal). Vision: `LS_AshVision_Valley` (Level Sequence 35 s: Kamera-Fahrt um das Siegel, Post-Process Entfärbung/Verzerrung, 3 Standbilder als Ebenen (Konzeptbilder aus dem Lager oder Screenshots der Ruine, Platzhalter erlaubt), `WBP_AshVisionText` mit 3 Text-Fragmenten aus `ST_Ash_Vision`); Start per replizierter Startzeit im `BP_AshGameState` (Muster `SleepFadeStart`), jeder Client spielt lokal ab, Eingabe gesperrt, danach `Ash.Story.SealRepaired` sichtbar im Journal.

- [ ] **Schritt 1: Items und Zauber** (Claude) — Zeilen `Quest_AshArtifact_Valley` (Quest-Item, nicht ablegbar/handelbar, Icon), Heilung: ESRPG-Heilzauber als Kind `BP_AshSpell_Heal` mit Hook `WorldState.ModifyMana(−0,3)`/`AddAttention(+1)`/`MagicUseTotal` und Mega-Magic-VFX (✅) statt ESRPG-Partikel; Lern-Weg: Erwachen ruft die ESRPG-Funktion zum Lernen eines Zaubers (per `list_functions BP_PlayerManagerComponent` „Spell/Ability“) für jeden Spieler. Export, `reference/esrpg-lehren.md`.
- [ ] **Schritt 2: `BP_AshSeal`** (Claude, DSL `add_seal.mjs`) — wie Schnittstelle; Mesh + Sockel aus dem ✅-Paket (über das Lager); Interaktions-Text je Zustand aus `ST_Ash_Seal`; Erwachen-Puls `NS_AshManaVeins` Burst; Journal-Notiz über ESRPG `DT_JournalNotes`-Zeile `Ash_Journal_Awakened` (Funktion „AddJournalNote“ per `list_functions`).
- [ ] **Schritt 3: Mana-Sicht** (Claude, DSL `add_manasight.mjs`) — `AC_AshManaSight`, Post-Process-Material (Szene-Textur, Entsättigung, Sobel-Kanten, Tönung), Niagara-Adern (Ribbon vom Boden zum Ziel), Suche über `GetAllActorsWithInterface(BPI_AshManaVisible)` im Radius; Ausdauer über ESRPG-Attribut; Taste `AshManaSight`; Sperre ohne Flag (Hinweis-Text).
- [ ] **Schritt 4: Vision** (Claude + S7even) — `LS_AshVision_Valley` per Sequencer-Toolset/Python anlegen (Kamera-Schnitt, Post-Process-Track, Widget-Einblendung), S7even wählt 3 Bilder (Lager: Konzeptbilder aus Dark-Fantasy-Paketen ✅ oder eigene Screenshots) und prüft den Schnitt im Sequencer. Start/Ende repliziert über `BP_AshGameState.VisionStart`; während der Vision `DisableInput` lokal, danach wieder frei; Mitspieler weit weg sehen sie ebenfalls (Spec: bei allen gleichzeitig).
- [ ] **Schritt 5: Platzierung** (S7even, Claude) — Siegel in der Ruine (Task 4 legt die Ruine fest; bis dahin auf `L_AshTests`), 6–8 `BP_AshManaSource` im Tal (Quellen, Steinkreis-Ersatz aus Lost-Ruins-Felsen), `is_spatially_loaded=false` für das Siegel.
- [ ] **Schritt 6: `check_seal.py` / `check_manasight.py`** — Interaktion ohne Flag → Flag gesetzt, Zauber in der Zauberliste beider Spieler, Mana-Sicht schaltbar (PP-Gewicht > 0, Ausdauer sinkt), ohne Flag gesperrt; Interaktion mit Artefakt → Item weg, `SealState == Repaired`, `Threat 3 → 1`, Vision-Startzeit repliziert, nach 35 s Eingabe frei; Heilung: Regions-Mana −0,3, Attention +1; 5 Heilungen → Jagdtrupp gespawnt (Task 2), Attention 0.
- [ ] **Schritt 7: Speichern** — Siegel repariert → Speichern → Laden → `Repaired`, Vision nicht erneut, Zauber weiter gelernt.
- [ ] **Schritt 8: Koop-Vision** (Review-Focus 3) — Client steht im Dorf, Host repariert: beide sehen die Vision zeitgleich (Startzeit-Differenz < 0,5 s), beide nach dem Ende frei; Data Layer (Task 4) auch beim Client umgeschaltet.
- [ ] **Schritt 9: Handtest** (S7even) — Seite „Ash Testlauf Siegel“: Erwachen fühlt sich wie ein Ereignis an; Mana-Sicht lesbar, nicht blendend; Heilung wirkt und kostet sichtbar Welt-Mana (Adern dunkler nach 10 Zaubern); Vision verständlich ohne Erklärung.
- [ ] **Schritt 10: Commit, Tag `week-10`** (Export vorher).

**Abnahme:** beide Prüfskripte PASSED, Handtest komplett, Spec-Erfolgskriterium „Siegel und Mana ohne Erklärung verständlich“ von S7even bestätigt.

---

## Paket 11

### Task 4: Ruine, Data Layers, Skelett-Wache, Jagdtier, General

**Files:**
- Create (Editor): `/Game/Ash/World/Regions/Valley/{LI_AshRuin (Level Instance), DL_AshValley_Corrupted, DL_AshValley_Healthy, BP_AshRuinArena, BP_AshCreatureNest (Spawner, Kind von BP_AshSaveActor)}`, `/Game/Ash/Characters/Enemies/{BP_AshEnemy_Creature_Base, BP_AshEnemy_SkeletonGuard, BP_AshEnemy_Hound, BP_AshEnemy_General, AC_AshCreature, AC_AshGeneral, DT_AshAnimations_Skeleton, DT_AshAnimations_Hound}` (+ Zeilen in `DT_AshEnemyAttributes`), Loot-Listen `Ash_Skeleton`, `Ash_Hound`, `Ash_General` (Artefakt + Unikat `Ash_Weapon_GeneralSword`), Tags `Ash.Creature.*`, `Ash.Story.GeneralKilled`
- Vendor (über das Lager): `Skeleton Knight Modular` (5.7 → Lager → `Vendor/SkeletonKnight`), `Quadruped Fantasy Creatures` (5.5 → `Vendor/QuadrupedCreatures`), Ruinen-Teile aus `Modular Lost Ruins Kit` (schon in Ash) und ggf. `[SCANS] Ruined Crypt`/`Medieval Dungeon` für den Innenraum (Version prüfen)
- Create: `Tools/add_creatures.mjs`, `Tools/add_general.mjs`, `Tools/setup_ruin.py`, `Tools/setup_datalayers.py`, `Tools/check_creatures.py`, `Tools/check_general.py`, `Tools/check_datalayers.py`

**Interfaces:**
- Consumes: Banditen-Muster (`BP_AshEnemy_Bandit_Base` + `AC_AshBandit`: Jess ausblenden, Fremd-Mesh per `RetargetPoseFromMesh`, Stats aus `DT_AshEnemyAttributes`, Flucht, Taumeln), `BP_AshBanditCamp` (Nähe-Aktivierung, Zählen im Radius, Respawn-Tag), ESRPG-Undead-Animationen (`A_Undead_*`, retargetet auf das Skeleton-Knight-Rig – gleiche UE4-Knochen), Weltzustand (Task 2), Siegel (Task 3), Spec §4.4 (General: 2 Phasen bei 50 %, spricht einen Satz).
- Produces: `BP_AshEnemy_Creature_Base` (Kind von `BP_Character_Undead` oder `BP_AshEnemy_Bandit_Base` – Ruling zu Paketbeginn nach `read_graph_dsl`: Undead-Basis, wenn deren Fraktion/Loot-Pfad sauberer ist), `AC_AshCreature` (Nähe-Schlaf, Rückkehr zum Nest, Aufmerksamkeits-Reaktion: Kreaturen mit `Ash.Creature.Hunter` laufen bei `Attention ≥ 3` zum Verursacher). `BP_AshEnemy_SkeletonGuard` (120 HP, 22 Schaden, langsam, blockt vorn, Skeleton Knight klein, ESRPG-Undead-Anims `_SK`), `BP_AshEnemy_Hound` (80 HP, 18 Schaden, schnell, Quadruped-Kreatur, eigene Anims aus dem Paket, Rudel 2), `BP_AshEnemy_General` (600 HP, 35/45 Schaden, Skeleton Knight groß ×1,25; `AC_AshGeneral`: Phase 1 Schwert+Schild-Block, bei ≤ 50 % **Phase 2** – Rüstungsteile abwerfen (modulare Teile ausblenden + Chaos-Trümmer oder Partikel), Zweihänder (`Dark Knight Longsword`/`Ruinbreaker Hammer` ✅ Personal), Ansturm wie Banditenführer, Tempo +20 %; Dialog-Satz vor dem Kampf über ESRPG-Dialog `Ash_General_Intro` (ein Satz, ohne Antwort) beim ersten Sichtkontakt; Tod → Loot `Ash_General` (Artefakt genau einmal, Unikat), `WorldState.SetStoryFlag(Ash.Story.GeneralKilled)`, `GeneralsKilled +1`, `Threat −1`; Arena `BP_AshRuinArena` (Box: Betreten weckt den General, Verlassen aller Spieler → Reset nach 20 s auf Phase 1/volles Leben, Nähe-Regel). `BP_AshCreatureNest`: Spawner für 2–3 Hounds + 2 Wachen am Kreaturenlager (Questschritt 4) und in der Ruine, zählt Lebende im Radius, `RespawnDays 7`, bei `SealState == Repaired` keine Neubesetzung in der Ruine. Data Layers: `DL_AshValley_Corrupted` (Runtime, Start **Activated**: verdorrte Pflanzen (MGE DeadBranches/DeadBroomBush/DryPlant), 3 Nester, dunkler Post-Process-Volume um Ruine/Kreaturenlager, Megascans-Decals Bane/Asche) und `DL_AshValley_Healthy` (Start **Unloaded**: grüne Pflanzen, Blumen, Lichtstrahlen); `BP_AshWorldState.ApplyRegionVisuals`: `Repaired` → Corrupted Unloaded, Healthy Activated (Server, `SetDataLayerInstanceRuntimeState`), auch nach `LoadData_BPI` (0005).

- [ ] **Schritt 1: Pakete über das Lager** (S7even lädt, Claude migriert) — Skeleton Knight Modular, Quadruped Fantasy Creatures, ggf. Ruined Crypt: Lizenz in `lager-lizenzen.md` ✅, `lager_sort_pack.py`, `lager_deps.py`, Ash geschlossen → `lager_migrate.py`, `check_vendor_migration.py` PASSED, Zeile in `vendor-migrationen.md`. LODs für Skeletal Meshes erzeugen (50/25/12 %), Texturen 4K-Cap, Nanite auf Ruinen-Meshes.
- [ ] **Schritt 2: Ruine** (S7even baut, Claude prüft) — Standort im Brushify-Tal: **Vorschlag** Fort-Ruine der Demo (X 1280–1460 / Y 760–1500) als Außenruine, Innenraum als Level Instance `LI_AshRuin` (Lost Ruins Kit + Crypt-Teile, Siegelraum mit Altar/Podest, 2 Wachposten, Arena 25 × 25 m); Entscheidung S7even in `docs/archiv/vor-umps/analysis/2026-10-05-brushify-tal-vorschlaege.md` beachten. Claude: Navmesh-Invoker, `BP_AshRuinArena`, Siegel aus Task 3 hineinsetzen, Nester, `is_spatially_loaded=false` für Spawner/Siegel/Arena, Bilder/s vorher/nachher messen (`Tools/archiv-altes-ash/brush_bench.py`).
- [ ] **Schritt 3: Kreaturen-Basis + Wache + Jagdtier** (Claude, DSL `add_creatures.mjs`) — wie Schnittstelle; Fraktion `Ash_Creatures` in `DT_Relationships` (Feind: Player, Ash_Bandits, Ash_Wildlife), Attribute-Zeilen, Animations-Tabellen (Undead-Anims retargeten mit `Tools/archiv-altes-ash/retarget_anims.py`-Muster auf das Skeleton-Knight-Skelett; Hound nutzt Paket-Anims direkt), Loot-Listen, Nähe-Regel über `BP_AshCreatureNest` (Muster `BP_AshBanditCamp`).
- [ ] **Schritt 4: General** (Claude, DSL `add_general.mjs`) — `AC_AshGeneral` Phasenlogik (Tags `Ash.Boss.Phase1/2`), Rüstungs-Abwurf (Komponenten der modularen Teile `SetVisibility false` + `NS`-Trümmer), Spezialangriff Ansturm (Muster Anführer), Arena-Reset, Intro-Satz, Loot, Weltzustand-Hooks. Tuning in `DT_AshEnemyAttributes` (General 600 HP; Zielzeit zu zweit 3–5 min).
- [ ] **Schritt 5: Data Layers** (Claude, `setup_datalayers.py`) — Layer-Assets, Zuordnung der verdorbenen/gesunden Actors (S7even platziert in Outliner-Ordnern `Ash/Verderbnis` / `Ash/Erholung`, Claude ordnet per Skript zu), `ApplyRegionVisuals` im Weltzustand, Spawn-Tabellen je Zustand (Repaired: keine Hound-Patrouillen um die Ruine, Wölfe normal).
- [ ] **Schritt 6: `check_creatures.py`, `check_datalayers.py`** — Wache blockt vorn, stirbt nach 5–6 Treffern (Tuning), Hound-Rudel 2 greift an, flieht unter 25 %; Nest schläft ohne Spieler (Figuren entfernt nach 10 min, Zähler bleibt), weckt bei 60 m; Bilder/s mit 6 Kreaturen vs. ohne (Differenz < 8 fps bei 2 Spielern, sonst Ruling); Data Layer: `SetSealState(Repaired)` → Corrupted Unloaded/Healthy Activated auf Server **und Client** innerhalb 3 s; Speichern → Laden → Layer wieder gesund (0005).
- [ ] **Schritt 7: `check_general.py`** (Review-Focus 4) — Betreten weckt; bei 50 % Phase 2 (Rüstung weg, Waffe gewechselt, Tag gesetzt); Verlassen → Reset nach 20 s; Spieler stirbt in der Arena → General bleibt, Grab liegt, Spieler kehrt zurück; Sieg → Artefakt genau 1× im Loot, Flag gesetzt, nach Speichern/Laden General tot und kein zweites Artefakt; Intro-Satz genau einmal pro Session.
- [ ] **Schritt 8: Handtest** (S7even + 1 Freund/2 Fenster) — Seite „Ash Testlauf Ruine“: Ruine lesbar (Weg, Wachen, Siegelraum), General zu zweit in 3–5 min, Phase 2 spürbar, Verderbnis vor/nach Reparatur sichtbar, Bilder/s ≥ 50 in der Ruine (PIE), Koop ohne Doppelgänger.
- [ ] **Schritt 9: Commit, Tag `week-11`**.

**Abnahme:** drei Prüfskripte PASSED, Handtest komplett, Nähe-Regel und fps-Messung dokumentiert.

---

## Paket 12

### Task 5: Questkette, Dialoge, NPCs, Abstimmung, Journal, Texte

**Files:**
- Create (Editor): `/Game/Ash/Systems/Quests/{BP_AshDialogue_Base, AC_AshVote, WBP_AshVote, BP_QuestTaskComponent_AshWorldState, BP_QuestTaskComponent_AshVote, BP_AshQuest_01_Bandits … BP_AshQuest_08_Outlook (8 Quests), BP_AshInterestPoint_Settlement, BP_AshPrisonCage, DT_AshQuestInfo (eine Zeile je QuestID: Group Haupt/Siedlung/Neben, Badge, Chapter, Place, RewardLine, TargetTag; Fenster-Vorgabe §3)}`, `/Game/Ash/Characters/NPCs/{BP_AshNpc_Base (Kind der ESRPG-NPC-Basis), BP_AshNpc_Merchant, BP_AshNpc_Innkeeper, BP_AshNpc_Healer, BP_AshNpc_Client (Auftraggeber), BP_AshNpc_BanditLeader_Informant, MH_Ash_Npc_{Merchant,Innkeeper,Healer,Client} (MetaHumans aus dem Creator)}`, `/Game/Ash/Core/Localization/{ST_Ash_Dialogue_Village, ST_Ash_Dialogue_Client, ST_Ash_Quests, ST_Ash_Journal, ST_Ash_UI, ST_Ash_Vision, ST_Ash_Skills, ST_Ash_Seal}`; Tabellenzeilen in ESRPG `DT_Dialogues`, `DT_DialogueReplies`, `DT_JournalNotes`, `DT_TradeLists` (`Ash_Village_Trader`), `DT_Items` (`Quest_AshParchment`, `Quest_AshArtifact_Valley` aus Task 3) → `reference/esrpg-lehren.md`; Tags `Ash.Story.{BanditsCleared, LeaderSpared, LeaderKilled, ClientMissing, SettlementFound, ClientRescued, Awakened, GeneralKilled, SealRepaired, OutlookGiven}`
- Create: `Tools/add_dialogue.mjs`, `Tools/add_vote.mjs`, `Tools/add_quests.mjs`, `Tools/setup_quests.py`, `Tools/ash_tables/apply_quests.py`, `Tools/check_dialogue.py`, `Tools/check_vote.py`, `Tools/check_quests.py`, `docs/tests/week-12-checkliste.md`

**Interfaces:**
- Consumes: Entscheidung 0006 (Regel-Schreibweise), Weltzustand (`SetStoryFlag/HasStoryFlag`, Siegel-Zustand), Banditenlager (`BP_AshBanditCamp`: Ereignis „alle Banditen tot“ und Anführer-Tod/-Flucht), General (Task 4), Siegel (Task 3), ESRPG-Quest-Tasks, Journal, Händler, `BP_InterestPoint_Sphere`, MetaHuman Creator (Task 2 Teil 1).
- Produces: `BP_AshDialogue_Base` (Kind `BP_Dialogue_Base`): `CheckConditions(ConditionsID)` wertet `SKILL.<Name>.<Stufe>`, `FLAG.<Tag>`, `NOFLAG.<Tag>`, `ITEM.<Row>.<Anzahl>`, `REP.<Fraktion>.<Wert>` (P1, hier immer true), Verknüpfung `&`; `DoDialogueEvent(EventID)`: `SETFLAG.<Tag>`, `VOTE.<Name>`, `QUEST.<Name>`, `GIVE.<Row>.<Anzahl>`, `TAKE.<Row>.<Anzahl>`, `NOTE.<JournalRow>` – alles Server. `AC_AshVote` (am `BP_AshGameState`): `StartVote(VoteName, Question (Text), Options[2] (Text), TimeoutSeconds 60)` (Server), `CastVote(PlayerState, OptionIndex)` (Server-RPC), Zustand repliziert (`ActiveVote`, `Votes`, `EndTime`), **Einstimmigkeit**: entschieden, wenn alle verbundenen `PlayerState`s dieselbe Option gewählt haben; sonst nach Ablauf oder bei Gegenstimme `Undecided` → Dialog bleibt offen (Antwort wieder wählbar); Dispatcher `OnVoteResolved(VoteName, OptionIndex)`; `WBP_AshVote` (bei allen Spielern, Frage, zwei Knöpfe, Restzeit, Stimmen-Anzeige „2/3“). Quest-Tasks: `BP_QuestTaskComponent_AshWorldState (RequiredFlag / RequiredSealState)`, `BP_QuestTaskComponent_AshVote (VoteName → Flag je Ergebnis)`. NPCs: `BP_AshNpc_Base` mit MetaHuman-Mesh, Kleidung ROG Robes (✅, Skin-Transfer) oder Fantasy-Characters-Kleidungsteile, fester Platz, Dialog-Klasse `BP_AshDialogue_Base`, `DT_Dialogues`-Einstieg je Story-Stand über `GameQuery`.

**Questkette (Spec §4.9) als Daten:**

| # | Quest | Start | Aufgaben (ESRPG-Tasks) | Abschluss → Flags/Ereignisse |
|---|---|---|---|---|
| 1 | Banditen vertreiben | Dialog Auftraggeber im Dorf (`QUEST.Ash_01`) | `KillCharacter` Banditen Nah/Bogen 5; Anführer: Dialog bei < 25 % Leben oder Kampf → **Abstimmung** `VOTE.Leader` („Töten“/„Laufen lassen“) | Töten → `LeaderKilled`; Laufen lassen → `LeaderSpared` (Anführer entfernt, spawnt in 4 als Informant); `BanditsCleared`; Belohnung Münzen |
| 2 | Rückkehr | automatisch nach 1 | `ItemRequired Quest_AshParchment` (liegt am Platz des Auftraggebers; NPC ausgeblendet) | `ClientMissing`; Journal-Notiz Symbol/Hinweis |
| 3 | Verlassene Siedlung | Journal-Hinweis + Wirt-Gerücht (`FLAG.ClientMissing`) | Interest Point Radius 60 m an der verlassenen Siedlung (ohne Kartenmarker) | `SettlementFound`; Notiz Spuren |
| 4 | Spuren zum Kreaturenlager | automatisch nach 3 | Interest Point Kreaturenlager; `KillCharacter` Hound 2 + Wache 1 (Nest); Interaktion `BP_AshPrisonCage` mit Auftraggeber (braucht Verband `ITEM.Ash_Bandage.1` → `TAKE`) | `ClientRescued`; Dialog Auftraggeber (Blut, mehrere Siegel, Nachfahre); bei `LeaderSpared`: Informant steht vor dem Lager und nennt den Weg |
| 5 | Das Siegel | Dialog Auftraggeber | `AshWorldState RequiredFlag Ash.Story.Awakened` (Siegel in der Ruine berühren) | Journal „Erwachen“ |
| 6 | Die Ruine | automatisch nach 5 | `KillCharacter` General 1 (oder `ItemRequired Quest_AshArtifact_Valley`) ; 3 Chronik-Fragmente als `NOTE.*` an Interaktionspunkten | `GeneralKilled`; Notizen |
| 7 | Reparatur | automatisch nach 6 | `AshWorldState RequiredSealState Repaired` | `SealRepaired`; Dialog Auftraggeber (kennt nur Teile) |
| 8 | Ausblick | Dialog Auftraggeber | `TimeRemaining` 0 / Dialog-Ende | `OutlookGiven`; Journal „Ordensruine“; Slice-Ende: Server ruft `BP_AshGameState.SliceEndStart` (Multicast); das Widget `WBP_AshSliceEnd` baut Paket 13 Task 6, bis dahin HUD-Meldung „Danke fürs Spielen – hier endet der Vertical Slice“ |

- [ ] **Schritt 1: Texte** (Claude, S7even liest) — alle Dialogzeilen (ca. 120), Journal-Notizen (12), Quest-Texte, UI-Texte deutsch in `ST_Ash_*` (en-Spalte als Rohübersetzung), Namen als Platzhalter (`[Auftraggeber]`, `[Dorf]`) bis S7even Namen setzt (Konzept §48). Tabellenzeilen in `DT_Dialogues`/`DT_DialogueReplies` mit `ConditionsID`/`EventID` nach 0006, `DT_AshQuestInfo` 8 Zeilen (ESRPG hat keine Quest-Tabelle), `DT_JournalNotes`. Export. `reference/esrpg-lehren.md`.
- [ ] **Schritt 2: `BP_AshDialogue_Base`** (Claude, DSL `add_dialogue.mjs`) — Regel-Parser (Split an `.`/`&`), Zugriffe auf `AC_AshSkills`, Weltzustand, Inventar (`GetInventoryContainer_BPI → GetItemList`), ESRPG-Funktionen für Quest starten/Item geben (per `list_functions BP_PlayerManagerComponent`), Journal. `check_dialogue.py`: Antwort mit `SKILL.Melee.3` erscheint erst ab Stufe 3; `SETFLAG` setzt Flag auf dem Server, Client sieht es; `GIVE` legt Item ins Inventar; `GameQuery` wählt nach `ClientMissing` den zweiten Einstieg beim Wirt.
- [ ] **Schritt 3: `AC_AshVote` + `WBP_AshVote`** (Claude, DSL `add_vote.mjs`) — wie Schnittstelle; `DoDialogueEvent VOTE.*` startet; Dialog-Ablauf: die Antwort wird erst „verbraucht“, wenn `OnVoteResolved` mit einem Ergebnis kommt (Dialog hält an `WaitingForVote`; bei `Undecided` zurück zur Frage).
- [ ] **Schritt 4: NPCs** (Claude + S7even) — 4 MetaHumans im Creator (per MCP wie Teil 1 Task 2; S7even wählt Gesichter), Kleidung: ROG Robes auf MetaHuman (Skin-Transfer-Skript `Tools/setup_npc_clothing.py`; falls der Transfer scheitert: Fantasy-Characters-Kleidung als Platzhalter, als ❓-Optik markiert, **kein ESRPG-Low-Poly**), Plätze im Dorf (Händler am Markt, Wirt vor der Taverne, Heiler am Brunnen, Auftraggeber am Tor), Händlerliste `Ash_Village_Trader` (Verbände, Fackeln, Pfeile, Essen; kein Werkzeug über Stufe 1). Informant = Banditenführer-Klasse mit `AC_AshBandit` passiv + Dialog.
- [ ] **Schritt 5: Quests** (Claude, DSL `add_quests.mjs`) — 8 Quest-Blueprints (Kinder `BP_Quest_Base`) mit den Tasks aus der Tabelle; `BP_QuestTaskComponent_AshWorldState/AshVote`; `BP_AshBanditCamp` meldet „alle tot“ und Anführer-Zustand; Auftraggeber-NPC: nach Quest 1 ausgeblendet (Weltzustand-Flag → `SetActorHiddenInGame` + Kollision aus, server-seitig; Pergament-Pickup erscheint), nach Quest 4 am Lager-Käfig, nach Quest 5 im Dorf. Verlassene Siedlung und Kreaturenlager: S7even platziert (Lost-Ruins-/Medieval-Town-Teile), Interest Points ohne Kartenmarker (Spec: Landmarken).
- [ ] **Schritt 6: `check_vote.py`** (Review-Focus 5) — 2 Spieler: beide „Töten“ → `LeaderKilled` in < 1 s; Host „Töten“, Client „Laufen lassen“ → `Undecided`, Dialog erneut wählbar; Zeitablauf 60 s ohne zweite Stimme → `Undecided`; Client trennt während der Abstimmung → verbleibende Stimme entscheidet; Spieler tritt während der Abstimmung bei → Widget mit Restzeit sichtbar.
- [ ] **Schritt 7: `check_quests.py`** (Review-Focus 6) — Kette per Debug-Ereignisse durchlaufen (Banditen per Konsole töten, Flags setzen): jede Quest startet/endet genau einmal, Journal-Einträge in Reihenfolge, Flags gesetzt; Spielstand nach Quest 3 laden → Auftraggeber ausgeblendet, Pergament im Inventar, Quest 3 aktiv, keine Doppel-Quest; `LeaderSpared`-Pfad: Informant steht am Lager; `LeaderKilled`-Pfad: kein Informant.
- [ ] **Schritt 8: Handtest** (S7even + Freund) — `docs/tests/week-12-checkliste.md`, Seite „Ash Testlauf Questkette“: komplette Kette in 2–3 h, Texte deutsch und verständlich, Abstimmung fühlt sich fair an, Siedlung ohne Marker findbar, Ende-Einblendung.
- [ ] **Schritt 9: Commit, Tag `week-12`**.

**Abnahme:** drei Prüfskripte PASSED; Handtest komplett; Spec-Erfolgskriterium „Kette in 2–3 h durchspielbar“ erfüllt.

---

## Paket 13

> **09.10.:** Das Interface wurde vor 7e/8 gebaut, mit Platzhaltern für alles, was erst später kommt (Tod, Bauen, Speichern, Quests, Zauber). Neue Reihenfolge aller Pakete: `docs/analysis/2026-10-08-gesamtueberblick-roadmap.md`.

### Task 6: Interface – HUD, Fenster, Menüs (eigener Plan)

Eigener Umsetzungsplan `docs/archiv/vor-umps/superpowers/plans/2026-10-07-ash-interface-paket13.md` (07.10.): sechs Tasks – Stil-Grundlage (Schriften, Farben, Pinsel, `BFL_AshUI`; läuft **vor Paket 9**), HUD-Gerüst mit Umbauweg (Entscheidung 0008), HUD „Hexer-Grundriss“, Fenster Teil 1 (Inventar, Tagebuch, Karte, Herstellen), Fenster Teil 2 (Fertigkeiten, Dialog und Abstimmung, Handel, Bauen, Beute, Tod, Zauberbuch, Schlafen, Vision), Menüs (Hauptmenü, Figurwahl, Pause, Einstellungen, Koop, Slice-Ende, Verbindungsfehler). Grundlage: `docs/proposals/2026-10-06-interface-vorgabe-hud.md` und `…-fenster.md`. Baut auf Paket 7e, 8 und 9–12; liefert `WBP_AshSliceEnd` (Task 5 ruft `SliceEndStart`), `WBP_AshPauseMenu` (Task 1 nutzt den Knopf „Fertigkeiten“), Stil-Grundlage für `WBP_AshSkillsWindow` (Task 1) und `WBP_AshVote` (Task 5). Abnahme und Tag `week-13` stehen dort.

---

## Paket 14

### Task 7: Politur – Lokalisierung, Leistung, Tests, Release-Checkliste

**Files:**
- Create (Editor): Localization Target `Ash` (Kulturen `de`, `en`); `/Game/Ash/UI/Menus/WBP_AshCredits` (Abspann mit Rollen und Lizenzliste, Band-Stil aus Paket 13)
- Modify: `DefaultEngine.ini`/`DefaultGame.ini` (Localization, Packaging ohne `Dev/`), HLOD der Tal-Karte (Commandlet), Streaming-Einstellungen
- Create: `Tools/check_perf.py` (Bilder/s an 5 Messpunkten), `Tools/check_localization.py`, `Tools/release_checklist.py` (Platzhalter-Scan), `docs/tests/release-checkliste.md`, `docs/tests/week-14-checkliste.md`

**Interfaces:**
- Consumes: alle Pakete; `docs/analysis/2026-10-01-offene-punkte.md` (bekannte Lücken), `docs/reference/asset-inventory.md` §9 (❓/⚠️-Liste), `docs/reference/lager-lizenzen.md`, CC-BY-Liste.
- Produces: Interface aus Paket 13 nachgezogen (Handtest-Befunde), Abspann; alle sichtbaren Texte deutsch, Englisch über `Localization Dashboard` kompiliert; `Dev/`, Test-Kisten (`Ash_Dev_TestKiste_*`), Kampfecke, Übungsplatz aus dem Build ausgeschlossen; 60 FPS-Ziel geprüft im **Standalone** (nicht PIE) an 5 Messpunkten (Dorf, Wald, Banditenlager, Ruine, Fluss) mit 2 Spielern; Release-Checkliste erfüllt.

- [ ] **Schritt 1: Bekannte Lücken abarbeiten** — Liste aus `offene-punkte.md` Abschnitt B/C/D und den Handtest-Befunden aller Pakete sichten; Ruling je Punkt: beheben / dokumentiert verschieben (P1). Pflicht: Figur legt sich ins Bett; Bett-Freigabe ohne Abbauen; ESRPG `LoadData_BPI`-Fehler beim Laden mitten im Spiel; englisches Schild „The Inn“.
- [ ] **Schritt 2: Interface-Nacharbeit** — Befunde aus den Handtests von Paket 13 (HUD, Fenster, Menüs) abarbeiten; Abspann `WBP_AshCredits` hinter „Credits“ im Hauptmenü mit Rollen und der Lizenzliste aus Schritt 6 (Fenster-Vorgabe Teil 3, Vorschlag 14); `BP_GameInstance.Singleplayer/MultiplayerStartLevel` → `L_AshValley` ist seit 29.09. gesetzt (`reference/esrpg-lehren.md`), hier nur prüfen.
- [ ] **Schritt 3: Lokalisierung** — Localization Target `Ash`, Gather (StringTables + `NSLOCTEXT`), Übersetzung `en` aus den ST-Spalten, Compile; `check_localization.py`: Kulturwechsel im Spiel ändert 5 Stichproben-Texte; keine fehlenden Schlüssel im Log.
- [ ] **Schritt 4: Leistung** — HLOD-Neubau für `L_AshValley` (`WorldPartitionBuilderCommandlet -Builder=WorldPartitionHLODsBuilder`, Editor zu), Streaming-Abstand, Foliage-Cull (Lehre: ESRPG-Vorlage 48 m), Kreaturen/NPC-Nähe-Regel überall; Standalone-Messung `check_perf.py` (Start mit `-game`, 2 Instanzen, `stat fps` Mittelwert 30 s je Punkt) – Ziel ≥ 60 FPS 1440p auf dem Referenzrechner; unter 60 → Maßnahmenliste (VSM-Qualität, Lumen-Qualität, Schatten-Distanz, Nanite-Fallback) mit Messung je Maßnahme; Ergebnis in `docs/tests/week-14-checkliste.md`.
- [ ] **Schritt 5: Automation-Tests** — Functional Tests in `L_AshTests` für Spec §6: Temperatur, Dodge, Parry, Fertigkeits-XP, Welt-Mana-Regeneration, Abstimmung (Einstimmigkeit/Zeitablauf), Siegel-Zustandswechsel – als Blueprint Functional Tests mit Filter `Ash.`, `AutomationTestToolset.RunTests` grün; die bestehenden `check_*.py` bleiben die PIE-Prüfungen.
- [ ] **Schritt 6: Release-Checkliste** — `Tools/release_checklist.py`: scannt Content nach Verweisen auf ❓/⚠️-Vendor-Ordner und ESRPG-Low-Poly-Meshes in sichtbaren Ash-Klassen, listet CC-BY-Pakete für die Credits (`WBP_AshCredits`), prüft `Dev/` im Packaging-Ausschluss, Test-Kisten/Kampfecke entfernt, `SteamDevAppId` (480 bleibt bis zum eigenen Konto – Hinweis), Lizenzstufen „Personal“ (Umsatzgrenze) dokumentiert. Ergebnis `docs/tests/release-checkliste.md`.
- [ ] **Schritt 7: Paketieren** — Shipping-Build (Windows, `-build -cook -stage -pak`) nach `G:\Game\Builds\Ash_slice_<Datum>\`; Start des Pakets, Hauptmenü, Neues Spiel, 5-Minuten-Lauf, Koop über Steam (AppId 480) mit zwei Rechnern oder zwei Instanzen.
- [ ] **Schritt 8: Commit, Tag `week-14`**.

**Abnahme:** Standalone ≥ 60 FPS an allen Messpunkten oder dokumentierte Abweichung mit Entscheidung von S7even; Automation-Tests grün; Release-Checkliste ohne offene Pflichtpunkte; Shipping-Build läuft.

---

## Paket 15

### Task 8: Freundes-Test, Fehlerbehebung, Tag `slice-01`

**Files:** `docs/tests/slice-01-testlauf.md`, Artifact-Seite „Ash Slice-01 Testlauf“ (db `checks`), Fehlerliste `docs/analysis/<Datum>-slice-01-befunde.md`, Build `Ash_slice_rc<N>`

**Interfaces:** Consumes: Shipping-Build (Task 7), Spec §1 Erfolgskriterium.

- [ ] **Schritt 1: Testlauf planen** — Termin mit 1–3 Freunden, Build verteilen (Zip, Steam AppId 480 → alle brauchen Steam offen), Testbogen mit 15 Punkten entlang der Kette + Fragen (Spaß 1–5, Kampf fair?, Siegel/Mana verstanden?, Abstürze, fps).
- [ ] **Schritt 2: Durchführung** — 2–3 Stunden, S7even hostet; Claude liest Logs der Hosts (`Saved/Logs`) nach dem Lauf, sammelt Befunde.
- [ ] **Schritt 3: Fehlerbehebung** — Befunde nach Schwere (Absturz, Blocker, Störend, Kosmetik); Blocker und Abstürze beheben, erneuter Build `rc2`; zweiter Kurztest (30 min).
- [ ] **Schritt 4: Abschluss** — Erfolgskriterien der Spec §1 abhaken (Kette in 2–3 h, kein Absturz, Speichern/Laden im Koop, Kampf fordernd/fair, Siegel/Mana verständlich, 60 FPS), Ergebnis in `docs/tests/slice-01-testlauf.md`; Tag `slice-01`; Memory/Docs: Stand, offene Punkte für P1; Entscheidungsvorlage für S7even: Release-Strategie (Early Access vs. Vollrelease) und Region-Anzahl (Spec §9).

**Abnahme:** Testlauf mit mindestens 2 Spielern (Host + 1 Freund) dokumentiert; alle Blocker behoben; Tag `slice-01` gesetzt.

---

## Reihenfolge, Abhängigkeiten, Aufwand

| Paket | Task | Baut auf | Wochen (10 h) | Hinweis |
|---|---|---|---|---|
| 9 | 1 Fertigkeiten | Paket 7 fertig (Berufs-Fenster vorhanden) | 2 | parallel zu Paket 8 möglich, außer Speichern (Schritt 6 nach Paket 8) |
| 10 | 2 Weltzustand/Mana | Paket 6 (Wettermanager) | 1,5 | |
| 10 | 3 Siegel/Mana-Sicht/Heilung/Vision | Task 2 | 1,5 | Siegel steht bis Task 4 auf `L_AshTests` |
| 11 | 4 Ruine/Kreaturen/General/Data Layers | Task 2, 3, Paket 7 (Banditen-Muster), Lager-Migrationen | 3 | S7even baut die Ruine parallel |
| 12 | 5 Questkette/Dialoge/NPCs/Abstimmung | Task 3, 4, Paket 8 (Speichern) | 3 | Texte zuerst, S7even liest gegen |
| 13 | 6 Interface (eigener Plan, 6 Tasks) | 7e, 8, 9–12 (Task 1 sofort; Tasks 2–3 HUD nach Paket 10; Tasks 4–6 nach 12) | 7 | `docs/archiv/vor-umps/superpowers/plans/2026-10-07-ash-interface-paket13.md` |
| 14 | 7 Politur/Leistung/Release-Checkliste | alle | 2 | HLOD mit geschlossenem Editor |
| 15 | 8 Freundes-Test | Task 7 | 2 | Termin mit Freunden |

Summe 22 Wochen laut Spec-Plan (davon 7 Interface); nach dem Tempo von Teil 1 (Pakete 1–7b in ~9 Kalendertagen) ist deutlich weniger realistisch, aber der Freundes-Test braucht einen echten Termin.

## Self-Review (Ergebnis)

- **Spec-Abdeckung:** §4.2 Weltzustand → Task 2; Siegel/Magie/Mana-Sicht/Heilung/Aufmerksamkeit → Task 3 (+ Jagdtrupp Task 2/4); Fertigkeiten → Task 1 (Handwerk über die gebauten Berufe, Ruling dokumentiert); Quests/Dialoge/Abstimmung → Task 5 (0006, Einstimmigkeit); §4.4 Ruine/Kreaturen/General/Data Layers/NPCs → Task 4/5; §4.8 Loot (Artefakt + Unikat) → Task 4; §4.9 alle 8 Schritte → Task 5 Tabelle; §5 Pakete 9–15 → Tasks 1–8 (Interface = Paket 13, eigener Plan); §6 Automation-Tests/Performance/Release-Checkliste → Task 7; §1 Erfolgskriterium → Task 8. Nicht in Teil 2: Paket 7 Rest und Paket 8 (Voraussetzungen, Teil 1), Schild/Beidhändigkeit (P1), Ruf (P1, Regel `REP.*` liefert `true`).
- **Platzhalter:** keine „TBD“. Schritte mit ESRPG-Signaturen nennen Asset, Werkzeug und Erwartung (Arbeitsweise Teil 1). Konzeptbilder der Vision dürfen Platzhalter sein (gekennzeichnet).
- **Typ-Konsistenz:** `AC_AshSkills.AddSkillXP/GetSkillLevel` (Task 1 → 5 `SKILL.*`); `BP_AshWorldState.SetStoryFlag/HasStoryFlag/SetSealState/ModifyMana/AddAttention/ApplyRegionVisuals` (Task 2 → 3, 4, 5); `BPI_AshManaVisible` (Task 3); `BP_AshCreatureNest`, `BP_AshEnemy_Hound` (Task 4 → Task 2 Jagdtrupp, Task 5 Quest 4); `AC_AshVote.StartVote/OnVoteResolved` (Task 5); Tags `Ash.Story.*` einheitlich (Liste in Task 5).
- **Review Focus:** 1 → Task 1 Schritt 6; 2 → Task 2 Schritt 7; 3 → Task 3 Schritt 8; 4 → Task 4 Schritt 7; 5 → Task 5 Schritt 6; 6 → Task 5 Schritt 7.
- **Offene Entscheidungen für S7even vor dem Start:** (a) Ruinen-Standort im Brushify-Tal (Fort-Ruine oder eigener Ort); (b) Namen für Dorf, Auftraggeber, NPCs (Platzhalter in `ST_Ash_*` bis dahin); (c) Taste für die Mana-Sicht; (d) Vision-Bilder; (e) ob `[SCANS] Ruined Crypt` migriert wird (Version prüfen) oder der Innenraum aus Lost Ruins + Medieval Dungeon entsteht.
