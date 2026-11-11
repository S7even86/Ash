# Entscheidung 0002: Fertigkeiten durch Nutzung auf dem ESRPG-Skillsystem

Datum: 2026-09-29 · Status: **entschieden (Variante A), zur Kenntnisnahme S7even** · Bezug: Spec v2 §4.2 „Fertigkeiten“, Fragerunde 1.1/2.4, Plan v2 Task 4 Spike A, Paket 9

## Frage
Lässt sich die ESRPG-Level-Sperre sauber umgehen, sodass Vorteile an **Fertigkeitsstufen** (Nahkampf 3, Überleben 5 …) statt an Charakterlevel und Skillpunkten hängen? Oder brauchen wir ein eigenes Fertigkeits-UI und eigene Vorteils-Logik?

## Befunde im ESRPG-Code (gelesen per Blueprint-DSL)
- **Fertigkeits-Zeile** (`DT_Skills`): pro Stufe `RequiredSkillPoints`, `RequiredCharacterLevel`, `RequiredCharacterAttributes` (Liste Tag ≥ Wert), dazu `BonusAttributes` (Wirkung, z. B. `Damage.Melee% +0,2`) und `BonusBlueprints` (freigeschaltete Rezepte).
- **Oberfläche** `UI_SkillSlot.CheckSkillRequirements`: lernbar, wenn Attribute erfüllt **und** Charakterlevel ≥ benötigt; Skillpunkte werden separat geprüft.
- **Server** `BP_PlayerManagerComponent.TryToLearnCharacterSkill_Server`: prüft **nur Attribute und Skillpunkte**, nicht das Charakterlevel. Zieht die benötigten Skillpunkte ab, erhöht die Stufe.
- **Skillpunkte** entstehen nur beim Levelaufstieg (`IncreaseCharacterLevel_Server`: +2), Level nur über Erfahrung (`AddExperience_Server`).
- **Attribute** (`BP_AttributesComponent`): berechnet = Basis + Bonus + Ausrüstung + Effekte + gewählter Gegenstand + **eigene Attribute** (`CustomAttributes`). ESRPG führt das Charakterlevel selbst als eigenes Attribut (`EasyRPG.Attributes.Base.Level`). Setzen über `SetCustomAttribute(Attribut)`; beim **Neuanlegen** rechnet die Funktion nicht neu, danach `CalculateAttributes` aufrufen.
- Anforderungsprüfung `BP_GameLibrary.CheckRequiredAttribute`: Wert des Attributs **≥** verlangter Wert; fehlt das Attribut, gilt die Anforderung als nicht erfüllt.

## Messung (PIE, Host-Spieler, Testzeilen nur im Speicher, danach verworfen)

| Schritt | Ergebnis |
|---|---|
| Start | 2 Skillpunkte, keine Fertigkeiten |
| `Ash_TestSkill_Free` lernen (0 SP, Level 0, keine Attribute) | **gelernt** (Stufe 1), Skillpunkte weiter 2 |
| `Ash_TestSkill_Attr` lernen (verlangt `Skills.Mining ≥ 5`, Mining fehlt) | **verweigert** |
| `SetCustomAttribute(Mining = 5)` + `CalculateAttributes` | Mining = 5 in den berechneten Attributen |
| `Ash_TestSkill_Attr` erneut lernen | **gelernt**, Skillpunkte weiter 2 |

## Entscheidung: Variante A – ESRPG-Skillsystem bleibt, als Vorteils-System
1. **`AC_AshSkills`** (am Charakter, Server) führt Erfahrung und Stufe je Fertigkeit (Nahkampf, Fernkampf, Überleben, Handwerk; später Schmieden, Heilkunde, Schleichen) und schreibt die **Stufe als eigenes Attribut** `Ash.Skill.<Name>` per `SetCustomAttribute` + `CalculateAttributes`.
2. **Vorteile** sind `DT_Skills`-Zeilen `Ash_<Fertigkeit>_<Vorteil>` mit `RequiredSkillPoints 0`, `RequiredCharacterLevel 0` und `RequiredCharacterAttributes = [Ash.Skill.<Name> ≥ Stufe]`. Wirkung über `BonusAttributes` (z. B. Ausdauerkosten) und `BonusBlueprints` (Rezepte).
3. **Freischalten automatisch:** Erreicht eine Fertigkeit die Stufe, ruft `AC_AshSkills` `TryToLearnCharacterSkill_BPI` auf, kein Klick und keine Punkte nötig. Der ESRPG-Server prüft trotzdem die Anforderung.
4. **Charakterlevel** bleibt intern 1 und unsichtbar; ESRPG-Erfahrungsquellen (z. B. `DT_Blueprints.Experience`) werden in Paket 9 auf Fertigkeits-Erfahrung umgeleitet.
5. **Oberfläche:** eigenes `WBP_AshSkillTree` unter `Ash/Systems/Skills/` (Reiter pro Fertigkeit, nutzt ESRPGs `UI_SkillSlot` weiter). `UI_SkillTree` bleibt unverändert und wird nicht mehr angezeigt.
6. Tags `Ash.Skill.*` kommen über eine eigene Tag-Tabelle `DT_AshGameplayTags` (in `GameplayTagTableList` eingetragen), keine Änderung an ESRPG-Tabellen außer den neuen `DT_Skills`-Zeilen (Eintrag in `docs/archiv/esrpg/esrpg-changes.md`).

Variante B (eigenes Fertigkeits-UI und eigene Vorteils-Logik) ist damit nicht nötig.

## Noch zu prüfen (Paket 9, mit Test)
- Werden `CustomAttributes` im Spielstand gespeichert? (Wahrscheinlich ja, weil ESRPG das Level so führt, aber nicht gemessen.) Falls nein: `AC_AshSkills` speichert Erfahrung/Stufe selbst über `BPI_SaveData`.
- Kommt das eigene Attribut beim Client an (Anzeige, Anforderungsprüfung in der Oberfläche)?
- Erfahrungsverlauf pro Stufe (Tabelle `DT_AshSkills`), Vorteile je Fertigkeit (2–3, Spec §4.2).

## Kosten bei Irrtum
Gering. Stellt sich in Paket 9 heraus, dass eigene Attribute nicht gespeichert oder nicht repliziert werden, trägt `AC_AshSkills` die Werte selbst. Die Vorteils-Zeilen und das UI bleiben gleich.
