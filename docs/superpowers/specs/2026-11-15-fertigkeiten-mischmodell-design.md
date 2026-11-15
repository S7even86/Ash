# Berufe durch Tun, Spielerstufe mit Fähigkeitspunkten (Entwurf)

Stand: 15.11.2026, nachts, ohne Editor. Status: Vorschlag für Kapitel S4, nichts gebaut. Bezug: Roadmap S4, Entscheidung 0002 (alter ESRPG-Weg, durch UMPS überholt), alte Berufe aus der ESRPG-Zeit (`archiv/vor-umps/proposals/2026-10-08-interface-fassung2/berufe.md`), Analyse `G:\ReaAnalyse\analyse.md` (Enshrouded-Fertigkeiten).

## Ziel

Zwei getrennte Erfahrungen:
1. **Berufs-Erfahrung durch Tun.** Herstellen, Holzfällen, Bergbau und so weiter lassen den jeweiligen Beruf steigen. Das läuft von selbst, ohne Punkte. Höhere Stufen bringen mehr Ertrag und neue Rezepte.
2. **Normale Erfahrung für die Spielerstufe.** Quests, Töten und Ähnliches heben die Stufe des Spielers. Jede Stufe gibt Fähigkeitspunkte, die der Spieler frei in einem Fähigkeitsbaum ausgibt, wie bei Enshrouded.

## Vorgaben von S7even

- 15.11., Zusammenfassung: „Berufe wie Herstellen oder Holzfällen, Mining etc. geben Berufs-Erfahrung durchs Tun. Quests, Töten etc. geben normale Erfahrung für die Stufe des Spielers. Für jede Stufe gibt es Fähigkeitspunkte, wie bei Enshrouded.“
- 15.11.: Töten soll Erfahrung geben.
- 08.10. (ESRPG-Zeit, gebaut und mit dem Umzug weggefallen): drei Berufe mit 5 Stufen (Holz und Bauhandwerk, Leder und Schneidern, Schmieden). Sie steigen beim Herstellen und schalten Rezepte frei. Herstellen gibt keine Charakter-Erfahrung. Fenster „Liste + Karte“.
- Reise-Grenze (10.11.): Können reist mit dem Charakter.
- Stil: wenig UI, glaubwürdig. Texte zuerst Englisch, Deutsch als Übersetzung.
- Sinn-Regel: Jedes freigeschaltete Rezept braucht Quelle und Nutzen.

## Lösung

### 1. Was UMPS schon kann

Gelesen aus den Abschriften in `H:/ASH/Saved/cw_dsl/` (10.11.):

| UMPS hat | Wie | Rolle in Ash |
|---|---|---|
| Gesamtstufe | `BPC_Player_ExperienceComponent`: Erfahrung, Stufe, Meldung `W_LevelUp`; Tötungen geben schon Erfahrung (`BPC_AI_DataComponent` → `Add Experience`) | **die Spielerstufe** |
| Fähigkeitsbaum | `BPC_SkillTreeComponent`: drei Bereiche `Power`, `Agility`, `Survivor`; Tabellen wie `DT_PowerSkills` mit Vorgänger, Kosten, Stufe, Symbol; `UnlockSkill` prüft Vorgänger und Punkte | **der Fähigkeitsbaum** |
| Wirkungen | `E_SkillAbility` → Zahlen in `S_CurrentSkills`; gelesen bei Fallschaden, Ausdauerverbrauch, Hunger- und Durstrate, erlittenem Schaden | Wirkungen der Fähigkeiten |
| Erfahrung je Bereich | eigene Erfahrung und Punkte je Bereich, Punkt beim Aufstieg des Bereichs | **wird nicht benutzt**; Punkte kommen aus der Spielerstufe |
| Speichern | im Spielerstand (`S_PlayerSave`): Stufe, Erfahrung, Punkte, freigeschaltete Fähigkeiten | reist mit der Charakter-Datei |

Berufe kennt UMPS nicht, Rezepte lernen fehlt ebenfalls (Plan U6). Die Berufe werden deshalb ein kleiner eigener Ash-Baustein.

### 2. Berufe (Berufs-Erfahrung durch Tun)

**Baustein** `AC_AshBerufe` am Spieler (der Server rechnet, der Stand wird repliziert): eine Map Beruf → Erfahrung, die Stufe wird daraus berechnet.

| Beruf (EN / DE) | steigt durch | Stufen bringen |
|---|---|---|
| Woodcutter / Holzfäller | Bäume fällen, Holz spalten | mehr Holz je Baum, weniger Werkzeugverschleiß, schneller fällen |
| Miner / Bergmann | Stein und Erz abbauen | mehr Erz, seltener Fund (Feuerstein), weniger Verschleiß |
| Hunter / Jäger | Tiere zerlegen | mehr Fell und Fleisch, bessere Felle |
| Carpenter / Zimmermann (Holz und Bauhandwerk) | Holzteile herstellen, bauen | Rezepte für Bauteile und Holzwerkzeuge, billigere Reparatur |
| Tailor / Schneider (Leder und Schneidern) | Kleidung herstellen | Rezepte für Kleidung, Chance auf Qualität „gut“ |
| Smith / Schmied | Metall verarbeiten | Rezepte für Waffen und Werkzeuge, Chance auf Qualität „gut“ |

- **5 Stufen** je Beruf, wie am 08.10. entschieden.
- **Berufs-Handlungen geben keine normale Erfahrung** (Vorlage 08.10.: Herstellen gibt keine Charakter-Erfahrung). So steigt die Spielerstufe nicht durch Holzhacken in Schleife.
- **Tabellen:** `Tools/ash_tables/ash_berufe_xp.csv` (`handlung,beruf,xp`) und `ash_berufe_stufen.csv` (`beruf,stufe,wirkung,wert` bzw. Rezept). Alle Stellen rufen eine einzige Funktion `AshBerufXP(Handlung)` auf, kein Wert steht im Blueprint.
- **Rezepte ab Stufe:** Die alte Spalte `RecipeLevel` kommt wieder, jetzt an den UMPS-Rezepten. Der Teil „Rezepte lernen“ aus Plan U6 hängt daran.
- **Kein Hochzüchten:** Die Testpuppe, gefällte Stümpfe und bereits zerlegte Tiere geben nichts.
- **Speichern:** im Charakter (reist mit). Vorsichtige Wahl: ein eigenes Feld in `SAV_AshCharacter`; `S_PlayerSave` bleibt unverändert. Genaues entscheidet der Bau nach dem Speicher-Umbau.

### 3. Spielerstufe (normale Erfahrung)

**Erfahrung gibt es für:**
- **Töten** von Gegnern und Tieren, nach Stärke gestaffelt (Spalte `kill_xp` je Gegner und Tier in `Tools/ash_tables/ash_erfahrung.csv`). Im Koop bekommen alle, die in den letzten Sekunden getroffen haben, die volle Erfahrung; so muss niemand um den letzten Treffer kämpfen.
- **Quests** und Quest-Schritte. UMPS gibt sie heute an die Bereiche (`SkillPointsReward`); das wird auf die Spielerstufe umgelegt.
- **Bosse** (General) mit eigenem großen Wert.
- **Später:** Orte entdecken, Siegel reparieren (S5).

**Fähigkeitspunkte:**
- Jede Spielerstufe gibt Punkte in **einen gemeinsamen Topf**. Der Spieler gibt sie in jedem Bereich des Baums aus, wie bei Enshrouded.
- UMPS führt drei getrennte Töpfe (einen je Bereich). Vorsichtiger Umbau: Ein Topf (zum Beispiel der von `Power`) wird der gemeinsame, `CanBeSkillUnlocked?` und `UnlockSkill` prüfen und belasten nur noch diesen. `EventOnLevelUp` der Bereiche wird nicht mehr ausgelöst; stattdessen gibt der Aufstieg der Spielerstufe die Punkte. Keine neuen Felder im Spielerstand.
- **Höchststufe** im Slice 15, ein Punkt je Stufe (offen, siehe Fragen).

### 4. Fähigkeitsbaum

Drei Bereiche, auf die drei UMPS-Tabellen verteilt:

| UMPS | Bereich (EN / DE) | Inhalt |
|---|---|---|
| `Power` | Melee / Nahkampf | Hiebe, Parade, schwere Waffen |
| `Agility` | Ranged / Fernkampf | Bogen, Zielen, Pfeile |
| `Survivor` | Endurance / Durchhalten | Ausdauer, Fallschaden, Hunger, erlittener Schaden (die UMPS-Wirkungen sind dafür schon da) |

**Bauart wie Enshrouded, eigene Inhalte:** meist ein Rang, wenige zwei oder drei, Kosten 1 je Rang, ein Vorgänger. Boni etwa +5 bis +15 %, dazu Fähigkeiten, die man spürt. **Umfang im Slice:** 4 bis 5 je Bereich. Fähigkeiten für Systeme, die noch fehlen (Parade, Wiederbeleben), kommen erst mit diesen Kapiteln.

Vorschlag (Namen vorläufig, EN zuerst):

| Bereich | Fähigkeit | Wirkung | Art |
|---|---|---|---|
| Nahkampf | Firm Stance / Fester Stand | schwerer Hieb nicht unterbrechbar | spürbar |
| Nahkampf | Riposte / Konter | nach perfekter Parade ein schneller Gegenhieb | spürbar |
| Nahkampf | Second Wind / Zweiter Atem | perfekte Parade gibt Ausdauer zurück | Zahl |
| Nahkampf | Heavy Hand / Schwere Hand | +10 % Schaden mit Zweihand | Zahl |
| Fernkampf | Steady Aim / Ruhige Hand | weniger Wackeln beim Zielen | spürbar |
| Fernkampf | Eagle Eye / Adlerauge | stärkerer Zoom beim Spannen | spürbar |
| Fernkampf | Weak Spot / Schwachstelle | +15 % auf Kopftreffer | Zahl |
| Fernkampf | Arrow Saver / Pfeile bergen | 25 % Chance, dass der Pfeil heil bleibt | Zahl |
| Durchhalten | Thick Skin / Dicke Haut | −10 % erlittener Schaden | Zahl |
| Durchhalten | Hardy / Zäh | Hunger und Durst 10 % langsamer | Zahl |
| Durchhalten | Soft Landing / Weich fallen | weniger Fallschaden | Zahl |
| Durchhalten | Long Breath / Langer Atem | −10 % Ausdauer beim Sprinten | Zahl |
| Durchhalten | Field Medic / Feldarzt | Mitspieler schneller wiederbeleben (Koop) | spürbar |

### 5. Anzeige

- **Wenig UI:** keine „+XP“-Einblendung bei jeder Handlung (UMPS zeigt sie heute in `AddExperience`). Beim Aufstieg kommt eine kurze Meldung: „Woodcutter 3“ bzw. „Level 4 – 1 point to spend“.
- Der Reiter „Fähigkeiten“ (`W_SkillTree`, A3-Stil) zeigt den Baum mit den drei Bereichen. Die Berufe bekommen eine eigene Seite im Muster vom 08.10. (links die Liste mit Ring und Stufe, rechts die Karte mit „So bekommst du Erfahrung“ und „Das schaltest du frei“). Offener Punkt C9 aus U4b wird dort erledigt.

### 6. Vor dem Bau zu prüfen (aus der Abschrift, nicht im Editor gesehen)

- `CanBeSkillUnlocked?` wählt die Punkte nur zwischen `Agility` und `Survivor`, die Meldungstexte ebenso. Mit dem gemeinsamen Topf entfällt die Auswahl ohnehin; die Stelle muss aber angepasst werden.
- Der Zweig „Is Not Valid“ (kein Vorgänger) ist in der Abschrift leer. Ob Wurzel-Fähigkeiten freischaltbar sind, ist offen.
- **Koop-Risiko:** `BPC_PlayerStatsComponent` und `Handled Damage` holen die Wirkungen über `GetPlayerController 0`. Auf dem Server bekäme ein Gast damit die Fähigkeiten des Hosts. Im Zwei-Rechner-Test prüfen, bei Bedarf auf den eigenen Controller umstellen.
- Wie die Gesamtstufe von UMPS ihre Kurve rechnet (`Leveling|GetLevelInformation`) und ob `W_LevelUp` zum wenig-UI-Stil passt, beim Bau ansehen.

## Was nicht dazugehört

- Klassen und Enshrouded-Inhalte (Namen, Zahlen, Aufteilung).
- Punkte für Berufe, Wahl innerhalb eines Berufs.
- Magie-Bereich: Heilung bleibt laut S5 der einzige Zauber.
- Kochen und Heilkunde als Berufe: später, wenn Kochen und Kräuter (S5) tiefer werden.
- Zurücksetzen der Fähigkeitspunkte (Respec): im Slice nicht.
- Siedlungs-Bewohner mit Berufen (P1.2): eigenes Kapitel, nur der Name ist gleich.
- Bau vor S4 (Regel 0010).

## Offene Fragen

1. Punkte je Stufe: einer (UMPS-Vorgabe, vorläufig) oder zwei?
2. Höchststufe der Spielerstufe im Slice: 15 (vorläufig)?
3. Berufe-Liste: die sechs oben (vorläufig) oder nur die drei Herstell-Berufe vom 08.10.?
4. Geben Berufs-Handlungen auch ein wenig normale Erfahrung? Vorläufig nein (Vorlage 08.10.).

## Aus STAND übernommen (15.11.2026)

- 15.11. nachts, S4 nach Zusammenfassung von S7even (Berufe durch Tun; Quests und Töten geben Erfahrung für die Spielerstufe; jede Stufe gibt Fähigkeitspunkte wie bei Enshrouded; Vorbereitung ohne Editor): UMPS-Gesamtstufe = Spielerstufe, UMPS-Baum = Fähigkeitsbaum mit drei Bereichen (Nahkampf, Fernkampf, Durchhalten) und einem gemeinsamen Punkte-Topf. (1) Ein Punkt je Stufe (vorläufig) oder zwei? (2) Höchststufe im Slice 15 (vorläufig)? (3) Sechs Berufe (Holzfäller, Bergmann, Jäger, Zimmermann, Schneider, Schmied; vorläufig) oder nur die drei Herstell-Berufe vom 08.10.? (4) Berufs-Handlungen geben keine normale Erfahrung (vorläufig, Vorlage 08.10.)? [Entwurf](superpowers/specs/2026-11-15-fertigkeiten-mischmodell-design.md) [Chat: local_122dd5e7-5183-4dc6-ac07-bdb7fe00aba2]
