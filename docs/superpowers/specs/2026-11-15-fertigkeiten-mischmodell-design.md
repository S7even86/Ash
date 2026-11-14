# Fertigkeiten: durch Tun steigen, mit Punkten wählen (Entwurf)

Stand: 15.11.2026, nachts, ohne Editor. Status: Vorschlag für Kapitel S4, nichts gebaut. Bezug: Roadmap S4 „Fertigkeiten durch Nutzung“, Entscheidung 0002 (alter ESRPG-Weg, durch UMPS überholt), Analyse `G:\ReaAnalyse\analyse.md` (Enshrouded-Fertigkeiten).

## Ziel

Der Spieler wird auf zwei Arten besser:
1. **Können durch Tun:** Wer viel fällt, wird ein besserer Holzfäller. Das geschieht von selbst, in kleinen Schritten.
2. **Fähigkeiten durch Wahl:** Jeder Aufstieg gibt einen Punkt. Den gibt der Spieler in einem Baum aus und wählt damit, *wie* er besser wird (Konter nach Parade oder lieber schneller schleichen).

Punkte gibt es nur in dem Zweig, den man auch benutzt. Wer nie den Bogen nimmt, bekommt keine Bogen-Fähigkeiten.

## Vorgaben von S7even

- 15.11.: Der Enshrouded-Baum gefällt. UMPS hat auch ein Fertigkeitssystem. Beides mischen: durch Ausführen skillen, per Punkte andere Fähigkeiten.
- Roadmap S4: Nahkampf, Fernkampf, Überleben und Handwerk steigen beim Tun.
- Reise-Grenze (10.11.): Können reist mit dem Charakter.
- Stil: wenig UI, glaubwürdig (CLAUDE.md).
- Sprache: Texte zuerst Englisch, Deutsch als Übersetzung.

## Lösung

### 1. UMPS kann das Grundgerüst schon

Gelesen aus den Abschriften `H:/ASH/Saved/cw_dsl/BPC_SkillTreeComponent__*.dsl` (10.11.):

| UMPS hat | Wie |
|---|---|
| drei Zweige | `Survivor`, `Agility`, `Power`, je mit eigener Erfahrung, Stufe, Höchststufe und Punkten |
| Erfahrung je Zweig | `AddExperience(Zweig, Menge)`; Stufenkurve in `GetLevelInformation` (wächst etwa quadratisch) |
| Punkt beim Aufstieg | `EventOnLevelUp` gibt **+1 Punkt in diesem Zweig** |
| Baum in Tabellen | `DT_PowerSkills` u. a.: Vorgänger, Kosten, Stufe, Symbol; `UnlockSkill` prüft Vorgänger und Punkte und zieht die Kosten ab |
| Wirkungen | `E_SkillAbility` → Zahlen in `S_CurrentSkills`. Gelesen werden sie heute bei Fallschaden, Ausdauerverbrauch, Hunger- und Durstrate und erlittenem Schaden |
| Speichern | im Spielerstand (`S_PlayerSave`); reist mit der Charakter-Datei aus dem Speicher-Umbau |

Was fehlt: **Erfahrung kommt heute nur aus Quests** (`BPC_MissionComponent.SkillPointsReward`). Durch Tun steigt noch nichts.

Folge: kein neues System bauen. UMPS bleibt, Ash ergänzt drei Dinge (2–4).

### 2. Zweige

Vorsichtigste Wahl: die drei UMPS-Zweige behalten, nur umbenennen. Ein vierter Zweig bräuchte neue Felder im Spielerstand, und den hat der Speicher-Umbau gerade erst stabil gemacht.

| UMPS | Ash (EN / DE) | steigt durch |
|---|---|---|
| `Power` | Melee / Nahkampf | Treffer und Tötungen mit Nahkampfwaffen, Paraden |
| `Agility` | Ranged / Fernkampf | Pfeiltreffer, Kopftreffer, Jagd |
| `Survivor` | Survival / Überleben | Fällen, Abbauen, Sammeln, Herstellen, Kochen, Bauen |

**Handwerk** liegt vorerst im Zweig Überleben. Ob es ein eigener vierter Zweig wird, steht unter „Offene Fragen“.

### 3. Können durch Tun (neu)

- **Erfahrungstabelle** `Tools/ash_tables/ash_fertigkeiten_xp.csv`: `handlung,zweig,xp,bemerkung` (zum Beispiel `baum_gefaellt,Survivor,5`, `kopftreffer,Agility,6`, `parade,Power,3`). Werte nur als Startpunkt; feinjustiert wird im Handtest.
- **Eine Stelle für alle Aufrufe:** Funktion `AshXP(Handlung)` (Blueprint-Bibliothek). Sie liest die Zeile und ruft `AddExperience(Zweig, xp)` auf dem Server. Fällen, Abbauen, Treffer usw. rufen nur `AshXP` mit ihrem Namen auf, keine Zahl im Blueprint.
- **Kein Hochzüchten an Puppen:** Die Testpuppe und schon tote Ziele geben nichts. Dasselbe Ziel gibt nach dem dritten Treffer innerhalb kurzer Zeit nichts mehr.
- **Kleiner Bonus je Stufe, von selbst:** Jede Stufe schaltet eine unsichtbare Zeile mit Kosten 0 frei (Vorgänger ist die Zeile der vorigen Stufe), zum Beispiel `Survivor_Stufe_3` mit Hungerrate −2 %. Dafür wird der vorhandene Weg `UnlockSkill` benutzt; ein zweiter Mechanismus entsteht nicht. Tabelle `Tools/ash_tables/ash_fertigkeiten_stufen.csv`.

### 4. Fähigkeiten mit Punkten (Inhalt neu)

Bauart wie bei Enshrouded, aber eigene Namen und Zahlen:
- Die meisten Fähigkeiten haben **einen Rang**, wenige zwei oder drei. Jeder Rang ist eine eigene Tabellenzeile mit Kosten 1.
- **Boni etwa +5 bis +15 %.** Daneben gibt es Fähigkeiten, die man spürt (neue Bewegung, neue Möglichkeit). Nur Zahlen wären langweilig.
- Voraussetzung: ein Vorgänger (UMPS kennt nur einen).
- Umfang im Slice: **4 bis 5 Fähigkeiten je Zweig**. Mehr erst nach dem Slice.

Vorschlag für den Slice (Namen vorläufig, EN zuerst):

| Zweig | Fähigkeit | Wirkung | Art |
|---|---|---|---|
| Nahkampf | Firm Stance / Fester Stand | schwerer Hieb nicht unterbrechbar | spürbar |
| Nahkampf | Riposte / Konter | nach perfekter Parade ein schneller Gegenhieb | spürbar |
| Nahkampf | Second Wind / Zweiter Atem | perfekte Parade gibt Ausdauer zurück | Zahl |
| Nahkampf | Heavy Hand / Schwere Hand | +10 % Schaden mit Zweihand | Zahl |
| Fernkampf | Steady Aim / Ruhige Hand | weniger Wackeln beim Zielen | spürbar |
| Fernkampf | Eagle Eye / Adlerauge | stärkerer Zoom beim Spannen | spürbar |
| Fernkampf | Weak Spot / Schwachstelle | +15 % auf Kopftreffer | Zahl |
| Fernkampf | Arrow Saver / Pfeile bergen | 25 % Chance, dass der Pfeil heil bleibt | Zahl |
| Überleben | Lumberjack / Holzfäller | +10 % Werkzeugschaden an Holz | Zahl |
| Überleben | Stonebreaker / Steinbrecher | +10 % Werkzeugschaden an Stein | Zahl |
| Überleben | Hardy / Zäh | Hunger und Durst 10 % langsamer (UMPS-Wirkung vorhanden) | Zahl |
| Überleben | Soft Landing / Weich fallen | weniger Fallschaden (UMPS-Wirkung vorhanden) | Zahl |
| Überleben | Field Medic / Feldarzt | Mitspieler schneller wiederbeleben (Koop) | spürbar |

Fähigkeiten, die Systeme brauchen, die es noch nicht gibt (Parade, Wiederbeleben), kommen erst mit diesen Kapiteln in den Baum.

### 5. Anzeige

- **Wenig UI:** keine „+5 XP“-Einblendung bei jeder Handlung (UMPS zeigt sie heute in `AddExperience`). Nur der Aufstieg bekommt eine kurze Meldung: „Survival 4 – 1 point to spend“.
- Der Baum bleibt im vorhandenen Reiter „Fähigkeiten“ (`W_SkillTree`, Fenster im A3-Stil). Offener Punkt C9 aus U4b („Fertigkeiten genauer erklären“) wird dort erledigt.

### 6. Vor dem Bau zu prüfen (aus der Abschrift, nicht im Editor gesehen)

- `CanBeSkillUnlocked?` wählt die Punkte nur zwischen `Agility` und `Survivor`, und auch die Meldungstexte kennen nur diese zwei. **`Power` scheint halb verdrahtet zu sein.** Vor dem Bau im Editor ansehen und gegebenenfalls ergänzen.
- Der Zweig „Is Not Valid“ (kein Vorgänger) ist in der Abschrift leer. Ob Wurzel-Fähigkeiten freischaltbar sind, ist offen.
- **Koop-Risiko:** `BPC_PlayerStatsComponent` und `Handled Damage` holen die Wirkungen über `GetPlayerController 0`. Läuft das auf dem Server, bekäme ein Gast die Fähigkeiten des Hosts. Im Zwei-Rechner-Test prüfen und bei Bedarf auf den eigenen Controller umstellen.
- Die Gesamtstufe aus `BPC_Player_ExperienceComponent` (mit `W_LevelUp`) ist ein eigenes System neben den Zweigen. Sie bleibt vorerst unverändert und wird nicht ausgebaut.

## Was nicht dazugehört

- Klassen (Krieger, Magier …) und Enshrouded-Inhalte (Namen, Zahlen, Aufteilung).
- Magie-Zweig: Heilung bleibt laut S5 der einzige Zauber.
- Fähigkeiten zurücksetzen (Respec): im Slice nicht. Später zum Beispiel ein Trank oder ein Altar.
- Gameplay Ability System (GAS) und ein eigener Fertigkeits-Baustein neben UMPS.
- Bau vor S4: Der Entwurf ist Vorbereitung ohne Editor (Regel 0010).

## Offene Fragen

1. Drei Zweige mit Handwerk im Überleben-Zweig (vorsichtig, keine Änderung am Spielerstand) oder vier Zweige mit eigenem Handwerk-Zweig? Vorschlag: drei.
2. Gesamtstufe (`BPC_Player_ExperienceComponent`) sichtbar lassen, verstecken oder aus den Zweigen ableiten? Vorschlag: verstecken; Entscheidung 0002 wollte sie schon unsichtbar.
3. Ein Punkt je Aufstieg (UMPS-Vorgabe) oder mehr? Vorschlag: einer.
4. Höchststufe je Zweig? Vorschlag für den Slice: 10, damit 4 bis 5 Fähigkeiten plus Reserve erreichbar sind.
