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

### 4. Fähigkeitsbaum (genauer Vorschlag, 15.11.)

**Vier Bereiche.** Drei sind von Anfang an offen. Der vierte, **Weben** (Mana), öffnet sich erst beim Erwachen am Siegel, also in der Spielmitte (S7even 15.11.: Mana und Zauber erst ab Mitte des Spiels).

| Bereich (EN / DE) | Tabelle | offen ab | Inhalt |
|---|---|---|---|
| Melee / Nahkampf | `DT_AshSkills_Melee` (in UMPS `Power`) | Start | Hiebe, Parade, schwere Waffen, Hinrichtung |
| Ranged / Fernkampf | `DT_AshSkills_Ranged` (`Agility`) | Start | Bogen, Zielen, Pfeile, Schleichschuss |
| Endurance / Durchhalten | `DT_AshSkills_Endurance` (`Survivor`) | Start | Ausdauer, Hunger, Kälte, Fallschaden, Überleben im Koop |
| Weaving / Weben | `DT_AshSkills_Weaving` (neu) | Erwachen (Story-Flag) | wie man Welt-Mana webt: Vorrat, Schonung der Region, Aufmerksamkeit, Schulen |

Technisch ist das kein Umbau: `UnlockSkill` und `CanBeSkillUnlocked?` bekommen die Tabelle als Eingang, eine vierte Tabelle ist nur eine weitere Tabelle. Mit dem gemeinsamen Punkte-Topf (Abschnitt 3) braucht sie keine eigenen Punkte. Die Sperre bis zum Erwachen ist eine Bedingung in der Wurzel-Zeile.

**Regeln für den Baum:**
- **Drei Ränge (Tiers) je Bereich**, freigeschaltet über die Spielerstufe: Tier I ab Stufe 1, Tier II ab Stufe 5, Tier III ab Stufe 10. Dazu braucht jeder Knoten seinen Vorgänger. UMPS führt je Zeile eine „Stufe“; vor dem Bau prüfen, ob sie die nötige Spielerstufe ist.
- **Kosten 1 Punkt je Rang.** Die meisten Knoten haben einen Rang, Zahlen-Knoten bis zu drei.
- **Werte:** Zahlen-Knoten +5 % je Rang (höchstens +15 %). Spürbare Knoten ändern, *wie* man spielt.
- **Nicht alles erreichbar:** Im fertigen Spiel gibt es rund anderthalbmal so viele Ränge wie Punkte, man muss also wählen. Der Baum wächst mit jeder Region; der Slice zeigt nur Tier I und II.
- **Zauber lernt man nicht mit Punkten.** Man findet sie an Siegeln, in Ruinen und durch Artefakte (Slice-Entwurf: „Zauberbuch, gefüllt nur durch Artefakte/Ruinen“). Der Baum verbessert, *wie* man webt. Das passt zur Vorgabe „Magie selten, aus dem Mana der Welt gewebt“.

**Nahkampf**

| Tier | Fähigkeit (EN / DE) | Ränge | Vorgänger | Wirkung | Art | ab Kapitel |
|---|---|---|---|---|---|---|
| I | Strong Arm / Kräftiger Arm | 3 | – | +5 % Nahkampfschaden je Rang | Zahl | S4 |
| I | Parry Sense / Paradegespür | 1 | – | Paradefenster etwas länger | spürbar | Block und Parade |
| II | Heavy Hand / Schwere Hand | 2 | Kräftiger Arm | +5 % Zweihandschaden je Rang, schwerer Hieb kostet weniger Ausdauer | Zahl | S4 |
| II | Firm Stance / Fester Stand | 1 | Kräftiger Arm | schwerer Hieb und Aufladen nicht unterbrechbar | spürbar | S4 |
| II | Second Wind / Zweiter Atem | 1 | Paradegespür | perfekte Parade gibt Ausdauer zurück | Zahl | Block und Parade |
| III | Riposte / Konter | 1 | Zweiter Atem | nach perfekter Parade ein schneller Gegenhieb | spürbar | Block und Parade |
| III | Backstab / Rückenstich | 2 | Schwere Hand | +10 % Schaden von hinten je Rang | Zahl | nach dem Slice |
| III | Executioner / Henker | 1 | Fester Stand | Hinrichtung schneller, gibt Ausdauer zurück | spürbar | Hinrichtung |

**Fernkampf**

| Tier | Fähigkeit (EN / DE) | Ränge | Vorgänger | Wirkung | Art | ab Kapitel |
|---|---|---|---|---|---|---|
| I | Steady Aim / Ruhige Hand | 1 | – | weniger Wackeln beim Zielen | spürbar | S4 |
| I | Quick Draw / Schnelles Spannen | 2 | – | −10 % Spannzeit je Rang | Zahl | S4 |
| II | Eagle Eye / Adlerauge | 1 | Ruhige Hand | stärkerer Zoom beim vollen Spannen | spürbar | S4 |
| II | Weak Spot / Schwachstelle | 3 | Ruhige Hand | +5 % auf Kopftreffer je Rang | Zahl | S4 |
| II | Arrow Saver / Pfeile bergen | 1 | Schnelles Spannen | 25 % Chance, dass der Pfeil heil bleibt | Zahl | S4 |
| III | Hunter's Patience / Jägergeduld | 1 | Schwachstelle | erster Schuss aus dem Schleichen +30 % | Zahl | Lauf- und Schleich-Angriff |
| III | Air Shot / Luftschuss | 1 | Adlerauge | Zielen im Sprung bremst den Fall, kostet Ausdauer | spürbar | nach dem Slice |

**Durchhalten**

| Tier | Fähigkeit (EN / DE) | Ränge | Vorgänger | Wirkung | Art | ab Kapitel |
|---|---|---|---|---|---|---|
| I | Long Breath / Langer Atem | 2 | – | −5 % Ausdauer beim Sprinten je Rang | Zahl | S4 |
| I | Hardy / Zäh | 2 | – | Hunger und Durst 5 % langsamer je Rang (UMPS-Wirkung) | Zahl | S4 |
| II | Thick Skin / Dicke Haut | 2 | Langer Atem | −5 % erlittener Schaden je Rang (UMPS-Wirkung) | Zahl | S4 |
| II | Soft Landing / Weich fallen | 1 | Langer Atem | weniger Fallschaden (UMPS-Wirkung) | Zahl | S4 |
| II | Weathered / Abgehärtet | 2 | Zäh | Kälte wirkt 10 % langsamer je Rang | Zahl | S2 Zustände |
| III | Field Medic / Feldarzt | 1 | Dicke Haut | Mitspieler schneller wiederbeleben | spürbar | Wiederbeleben (Einplanung Nr. 16) |
| III | Last Stand / Letztes Aufbäumen | 1 | Dicke Haut | einmal je Tag einen tödlichen Treffer mit wenig Leben überstehen | spürbar | nach dem Slice |

**Weben (ab dem Erwachen, Spielmitte)**

| Tier | Fähigkeit (EN / DE) | Ränge | Vorgänger | Wirkung | Art |
|---|---|---|---|---|---|
| I | Clear Sight / Klare Sicht | 1 | – (Erwachen) | Mana-Sicht reicht weiter und kostet weniger Ausdauer | spürbar |
| I | Gentle Weave / Sanftes Weben | 2 | – (Erwachen) | Zauber ziehen 10 % weniger Mana aus der Region je Rang | Zahl |
| II | Deep Well / Tiefer Brunnen | 2 | Sanftes Weben | +10 % Mana-Vorrat je Rang | Zahl |
| II | Quiet Hand / Leise Hand | 1 | Klare Sicht | Zauber wecken weniger Aufmerksamkeit (seltener ein Jagdtrupp) | spürbar |
| II | Mending / Heilkunst | 2 | Sanftes Weben | Heilung stärker; Rang 2 heilt Mitspieler in der Nähe mit | Zahl / spürbar |
| III | Elemental / Natural / Warding Affinity – Elementar-, Natur-, Schutz-Gespür | je 1 | Tiefer Brunnen | Zauber dieser Schule stärker und günstiger | Zahl |
| III | Seal-Kin / Siegelerbe | 1 | Leise Hand | Siegel schneller reparieren, Visionen zeigen mehr | spürbar |

Die Schulen folgen dem Slice-Entwurf (Elementar, Heil/Schutz, Natur). Die Zauberliste selbst ist nach V1 §48 noch offen.

**Punkte-Haushalt im Slice:** Höchststufe 15, ein Punkt je Stufe ab Stufe 2, also 14 Punkte. Tier I und II der drei offenen Bereiche haben zusammen 25 Ränge (Nahkampf 8, Fernkampf 8, Durchhalten 9). Wer sich festlegt, füllt einen Bereich ganz und einen zweiten zur Hälfte; wer streut, hat überall etwas.

**Neu ordnen (Respec):** im Slice nicht. Später einmal kostenlos beim Erwachen, weil der Spieler dann Punkte ins Weben umlegen will; danach nur über einen seltenen Gegenstand.

### 5. Anzeige

- **Wenig UI:** keine „+XP“-Einblendung bei jeder Handlung (UMPS zeigt sie heute in `AddExperience`). Beim Aufstieg kommt eine kurze Meldung: „Woodcutter 3“ bzw. „Level 4 – 1 point to spend“.
- Der Reiter „Fähigkeiten“ (`W_SkillTree`, A3-Stil) zeigt den Baum mit den drei Bereichen. Die Berufe bekommen eine eigene Seite im Muster vom 08.10. (links die Liste mit Ring und Stufe, rechts die Karte mit „So bekommst du Erfahrung“ und „Das schaltest du frei“). Offener Punkt C9 aus U4b wird dort erledigt.

### 6. Vor dem Bau zu prüfen (aus der Abschrift, nicht im Editor gesehen)

- `CanBeSkillUnlocked?` wählt die Punkte nur zwischen `Agility` und `Survivor`, die Meldungstexte ebenso. Mit dem gemeinsamen Topf entfällt die Auswahl ohnehin; die Stelle muss aber angepasst werden.
- Der Zweig „Is Not Valid“ (kein Vorgänger) ist in der Abschrift leer. Ob Wurzel-Fähigkeiten freischaltbar sind, ist offen.
- **Koop-Risiko:** `BPC_PlayerStatsComponent` und `Handled Damage` holen die Wirkungen über `GetPlayerController 0`. Auf dem Server bekäme ein Gast damit die Fähigkeiten des Hosts. Im Zwei-Rechner-Test prüfen, bei Bedarf auf den eigenen Controller umstellen.
- Wie die Gesamtstufe von UMPS ihre Kurve rechnet (`Leveling|GetLevelInformation`) und ob `W_LevelUp` zum wenig-UI-Stil passt, beim Bau ansehen.
- **Neue Wirkungen nicht in UMPS-Strukturen:** `S_CurrentSkills` und `E_SkillAbility` decken nur Fallschaden, Ausdauer, Hunger/Durst und erlittenen Schaden ab. Strukturfelder lassen sich mit dem Werkzeug nicht anlegen (Lehre U5). Alle neuen Wirkungen laufen deshalb über einen Ash-Baustein `AC_AshVorteile`: eine Map Attribut → Summe, gefüllt beim Freischalten aus der Tabellenzeile. Waffen, Bogen und Zustände fragen `AshWert(Attribut)` ab. Die vier UMPS-Wirkungen bleiben, wo sie sind.

### 7. Bauweg in S4 (Reihenfolge)

1. **UMPS prüfen** im Editor: Power-Verdrahtung, Wurzel-Fähigkeiten, Feld „Stufe“, `GetPlayerController 0` im Koop. Ergebnis als Notiz im Plan.
2. **Spielerstufe und Topf:** Aufstieg der Gesamtstufe gibt einen Punkt in den gemeinsamen Topf; `CanBeSkillUnlocked?`/`UnlockSkill` belasten nur diesen.
3. **Erfahrungsquellen:** `ash_erfahrung.csv` (Töten nach Gruppe und Stufe, Quests, Bosse), Koop-Anteil, keine Erfahrung an der Testpuppe.
4. **Baum-Tabellen** aus `Tools/ash_tables/ash_faehigkeiten.csv` (Bereich, Tier, Zeile, Ränge, Vorgänger, Attribut, Wert, Art, Text-Schlüssel EN) per Skript in die vier DataTables. Weben bleibt gesperrt.
5. **`AC_AshVorteile`** und die ersten Abfragen (Nahkampfschaden, Spannzeit, Kopftreffer, Ausdauer beim Sprinten).
6. **Berufe:** `AC_AshBerufe`, `ash_berufe_xp.csv`, `ash_berufe_stufen.csv`, `AshBerufXP` an Fällen, Abbauen, Zerlegen, Herstellen.
7. **Fenster:** Baum im Reiter „Fähigkeiten“ (vier Bereiche als Reiter, Weben mit Schloss und dem Satz „Awakens at a seal“), Berufe-Seite.
8. **Testkarte** `L_AshTests_V2`: ein Hof „Fähigkeiten und Berufe“ mit Schild, Testpuppe ohne Erfahrung, Banditen für Tötungs-Erfahrung, Baum und Fels für Berufe, Prüfpunkt je Tier.
9. **Handtest** als Artifact-Seite mit Urteils-Knöpfen; Zwei-Rechner-Punkte (geteilte Tötungs-Erfahrung, Fähigkeiten des Gasts) auf eigener Seite.

### 8. Werkzeuge für den Bau

| Schritt | Skill oder Agent | wofür |
|---|---|---|
| Planen | `superpowers:writing-plans` | Plan `superpowers/plans/…-s4-faehigkeiten.md` aus diesem Entwurf |
| Prüfliste | Skill `rpg` | Stufenkurve, Punkte, Fähigkeiten gegen übliche Fallen abgleichen |
| Blueprints | Skill `unreal-blueprints`, Skill `unreal-mcp` | UMPS-Baum anpassen, `AC_AshVorteile`, `AC_AshBerufe` |
| Zahlen | `/balance-check` | Werte und Kurve gegen den Balance-Bericht vom 11.11. |
| Fenster | Skill `game-ui-ux`, Agent `ue-umg-specialist` | Baum-Reiter und Berufe-Seite im A3-Stil |
| Koop | Agent `ue-replication-specialist` | geteilte Erfahrung, `GetPlayerController 0`, Replikation der Vorteile |
| Abnahme | Skill `qa-pruefteam` | drei Prüfer vor dem Handtest |

## Was nicht dazugehört

- Klassen und Enshrouded-Inhalte (Namen, Zahlen, Aufteilung).
- Punkte für Berufe, Wahl innerhalb eines Berufs.
- Zauber als Baum-Knoten: Zauber werden gefunden, der Baum verbessert nur das Weben.
- Weben-Inhalte vor dem Erwachen-Kapitel: Die Tabelle wird in S4 angelegt und bleibt gesperrt; gefüllt und getestet wird sie mit Siegel und Mana.
- Kochen und Heilkunde als Berufe: später, wenn Kochen und Kräuter (S5) tiefer werden.
- Zurücksetzen der Fähigkeitspunkte (Respec): im Slice nicht.
- Siedlungs-Bewohner mit Berufen (P1.2): eigenes Kapitel, nur der Name ist gleich.
- Bau vor S4 (Regel 0010).

## Offene Fragen

1. Punkte je Stufe: einer (UMPS-Vorgabe, vorläufig) oder zwei?
2. Höchststufe der Spielerstufe im Slice: 15 (vorläufig)?
3. Berufe-Liste: die sechs oben (vorläufig) oder nur die drei Herstell-Berufe vom 08.10.?
4. Geben Berufs-Handlungen auch ein wenig normale Erfahrung? Vorläufig nein (Vorlage 08.10.).
5. Erwachen und Mana: S5 sieht Erwachen und Heilung schon im Slice vor, S7even will Mana erst ab der Spielmitte. Vorläufig: Der Bereich Weben öffnet beim Erwachen, egal wann es in der Geschichte liegt. Ob das Erwachen im Slice bleibt oder in die Spielmitte rückt, entscheidet S7even.
6. Neu ordnen: einmal kostenlos beim Erwachen, sonst nur über einen seltenen Gegenstand (vorläufig)?

## Aus STAND übernommen (15.11.2026)

- 15.11. nachts, S4 nach Zusammenfassung von S7even (Berufe durch Tun; Quests und Töten geben Erfahrung für die Spielerstufe; jede Stufe gibt Fähigkeitspunkte wie bei Enshrouded; Vorbereitung ohne Editor): UMPS-Gesamtstufe = Spielerstufe, UMPS-Baum = Fähigkeitsbaum mit drei Bereichen (Nahkampf, Fernkampf, Durchhalten) und einem gemeinsamen Punkte-Topf. (1) Ein Punkt je Stufe (vorläufig) oder zwei? (2) Höchststufe im Slice 15 (vorläufig)? (3) Sechs Berufe (Holzfäller, Bergmann, Jäger, Zimmermann, Schneider, Schmied; vorläufig) oder nur die drei Herstell-Berufe vom 08.10.? (4) Berufs-Handlungen geben keine normale Erfahrung (vorläufig, Vorlage 08.10.)? [Entwurf](superpowers/specs/2026-11-15-fertigkeiten-mischmodell-design.md) [Chat: local_122dd5e7-5183-4dc6-ac07-bdb7fe00aba2]
