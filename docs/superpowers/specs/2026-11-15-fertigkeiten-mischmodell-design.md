# Berufe durch Tun, Spielerstufe mit Fähigkeitspunkten (Entwurf)

Stand: 15.11.2026, nachts, ohne Editor. Status: **für den Slice entschieden** (S7even 15.11.: Richtung „so in etwa bauen wir das“; Nachmittag: Werte, Nahkampf, Fernkampf, Allgemein, Weben, Punkte und Neu-Ordnen, siehe „Entschieden“). Nichts gebaut; die Fähigkeiten-Tabelle (Plan Aufgabe 3) kann angelegt werden. Bezug: Roadmap S4, Entscheidung 0002 (alter ESRPG-Weg, durch UMPS überholt), alte Berufe aus der ESRPG-Zeit (`archiv/vor-umps/proposals/2026-10-08-interface-fassung2/berufe.md`), Analyse `G:\ReaAnalyse\analyse.md` (Enshrouded-Fertigkeiten).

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
| General / Allgemein | `DT_AshSkills_General` (`Survivor`) | Start | Ausdauer, Überleben, Koop |
| Weaving / Weben | `DT_AshSkills_Weaving` (neu) | Erwachen (Story-Flag) | wie man Welt-Mana webt: Vorrat, Schonung der Region, Aufmerksamkeit, Schulen |

Technisch ist das kein Umbau: `UnlockSkill` und `CanBeSkillUnlocked?` bekommen die Tabelle als Eingang, eine vierte Tabelle ist nur eine weitere Tabelle. Mit dem gemeinsamen Punkte-Topf (Abschnitt 3) braucht sie keine eigenen Punkte. Die Sperre bis zum Erwachen ist eine Bedingung in der Wurzel-Zeile.

**Regeln für den Baum:**
- **Drei Ränge (Tiers) je Bereich**, freigeschaltet über die Spielerstufe: Tier I ab Stufe 1, Tier II ab Stufe 5, Tier III ab Stufe 10. Dazu braucht jeder Knoten seinen Vorgänger. UMPS führt je Zeile eine „Stufe“; vor dem Bau prüfen, ob sie die nötige Spielerstufe ist.
- **Kosten 1 Punkt je Rang.** Die meisten Knoten haben einen Rang, Zahlen-Knoten bis zu drei.
- **Werte (S7even 15.11.):** Knoten mit Enshrouded-Vorbild (Zuordnung im [Plan](../plans/2026-11-15-enshrouded-daten-uebernehmen.md)) nehmen den **im Spiel abgelesenen Wert** als Endwert ([Ablesung](../../analysis/2026-11-15-enshrouded-im-spiel-abgelesen.md) Abschnitt 1; die Datenwerte aus `skills_export.json` gelten nicht, sie weichen vom Spiel ab) und verteilen ihn auf die Ash-Ränge, ganze Prozent, Rest in den letzten Rang (Scharfe Klinge ← Schlitzer, Schnittschaden 10 % → 3/3/4; Schwere Hand ← Rohling, Wuchtschaden 10 % → 3/3/4). Mehrere Deutungen aus den Knotennamen waren falsch; die Zuordnung Enshrouded → Ash wird in Plan-Aufgabe 3 nach der Ablesung neu gemacht. Knoten, deren Vorbild im Spiel nicht gefunden wurde (z. B. Jägergeduld), behalten den eigenen Wert (Jägergeduld +30 %). Absolute Enshrouded-Zahlen werden umgerechnet (Wert ÷ Enshrouded-Grundwert × Ash-Grundwert). Knoten ohne Vorbild: +5 % je Rang. Die Grenze **höchstens +15 %** gilt nur noch im Bereich Allgemein. Spürbare Knoten ändern, *wie* man spielt; ihre Zahl steht im Knotentext.
- **Nicht alles erreichbar:** Im fertigen Spiel gibt es rund anderthalbmal so viele Ränge wie Punkte, man muss also wählen. Der Baum wächst mit jeder Region; der Slice zeigt nur Tier I und II.
- **Zauber lernt man nicht mit Punkten.** Man findet sie an Siegeln, in Ruinen und durch Artefakte (Slice-Entwurf: „Zauberbuch, gefüllt nur durch Artefakte/Ruinen“). Der Baum verbessert, *wie* man webt. Das passt zur Vorgabe „Magie selten, aus dem Mana der Welt gewebt“.

**Richtungen (S7even 15.11.: jeder Bereich hat verschiedene Richtungen, zum Beispiel beim Nahkampf Schwert, zwei Waffen, Hammer).** Jeder Bereich hat drei Richtungen mit je einem Strang von Tier I bis zum Meisterknoten, einige mit einem Nebenzweig. Man kann eine Richtung ganz gehen oder mischen.

| Bereich | Richtung (EN / DE) | Waffen und Stil | Tier I → II → III → Meister | Nebenzweig |
|---|---|---|---|---|
| Nahkampf | Blade / Klinge | Schwert, Parade, Konter | Scharfe Klinge (3) → Paradegespür → Konter → **Duellant** (perfekte Parade lässt taumeln und bremst) | Stahltakt (dritter Kombo-Hieb +10 %); Executioner / Henker (taumelnde Gegner 2 s länger hinrichtbar, Hinrichtung gibt 20 % Ausdauer zurück; S7even 15.11.) |
| Nahkampf | Weight / Wucht | Hammer, Zweihand, Axt | Schwere Hand (3) → Fester Stand → Knochenbrecher (schwächt Rüstung 8 s) → **Erdbeben** (aufgeladener Schlag stößt alle im Umkreis um) | – |
| Nahkampf | Twin Blades / Zwei Klingen | zwei Waffen, Tempo, Blutung | Flinke Hände (2) → Wirbel (Kombo +1 Hieb) → Aderlass (Blutung) → **Wirbelsturm** (Drehangriff) | Ausweichhieb |
| Fernkampf | Hunter / Jäger | Bogen, Präzision, Schleichen | Ruhige Hand → Schwachstelle (3) → Jägergeduld (Schleichschuss +30 %) → **Herzsucher** (voller Kopftreffer durchschlägt Rüstung) | Adlerauge |
| Fernkampf | Volley / Salve | schnell schießen, Pfeile sparen | Schnelles Spannen (2) → Pfeile bergen → Doppelpfeil (15 %) → **Pfeilsturm** (kurz ohne Spannzeit, lange Pause) | – |
| Fernkampf | Trapper / Fallensteller | Wurfwaffen, Fallen | Wurfarm → Schlinge → Widerhaken (Blutung) → **Hinterhalt** (Ziel in der Falle +30 %) | – |
| Allgemein | Endurance / Ausdauer | laufen, klettern, schwimmen | Langer Atem (2) → Sicherer Tritt → Weich fallen → **Unermüdlich** (einmal je Minute Ausdauer halb voll) | – |
| Allgemein | Survival / Überleben | Hunger, Kälte, Wunden | Zäh (2) → Abgehärtet (2) → Dicke Haut (2) → **Letztes Aufbäumen** (einmal am Tag tödlichen Treffer überstehen) | – |
| Allgemein | Companion / Gefährte | Koop, tragen, wiederbeleben; **jeder Knoten wirkt auch allein** (S7even 15.11.) | Lasttier (+10 % Traglast) → Feldarzt (2: allein Verbände 20 % schneller; Koop schneller wiederbeleben, Rang 2 mehr Leben danach) → Sammeln (allein +5 % Ausdauer-Erholung; Koop auch für Mitspieler in der Nähe) → **Bund** (allein −5 % erlittener Schaden; Koop Mitspieler in der Nähe −10 %) | – |
| Weben | Elemental / Elementar | Feuer, Eis, Blitz | Entfachen → Frostbiss → Funkenbogen → **Unwetter** | – |
| Weben | Nature / Natur | Region schonen, Tiere, Wurzeln | Sanftes Weben (2) → Grünkraft → Tiersprache → **Herzholz** (Wurzeln halten fest) | Leise Hand (weniger Aufmerksamkeit) |
| Weben | Warding / Schutz | Heilung, Schild, Siegel | Heilkunst (2) → Schutzzeichen → Tiefer Brunnen (2) → **Siegelerbe** | – |

**Mehr Knoten (S7even 15.11.: „gerne noch ein klein bisschen mehr“):**
- **Nebenzweig für jede Richtung** (zwölf, dazu Henker als zweiter bei Klinge), gleich nach Tier I: Stahltakt, Schwung, Ausweichhieb, Adlerauge, Leichtfüßig (schneller gehen mit gespanntem Bogen), Köder (Fallen locken Tiere), Schwimmer, Feldverband, Geteiltes Feuer (Lagerfeuer wärmt Mitspieler weiter), Bündeln (Zauber länger halten), Leise Hand, Zuflucht (im Schutzkreis mehr Mana).
- **Brücken zwischen zwei Richtungen** eines Bereichs (acht), erreichbar ab Tier II einer der beiden: Waffenmeister (Waffenwechsel schneller, erster Hieb +10 %), Berserker (unter halbem Leben +10 % Schaden), Meisterschütze (bewegte Ziele leichter), Späher (Getroffene kurz durch Wände sichtbar), Wanderer (Hunger beim Laufen langsamer), Lagerkoch (Essen wirkt für die Gruppe länger), Grünfeuer (Feuerzauber verbrennen kein lebendes Land), Lebensblüte (wo du heilst, sprießen Kräuter).
- **Brücken zwischen zwei Bereichen** (vier) an den Grenzlinien: Kampfreflexe (Nahkampf + Fernkampf: Ausweichen −10 % Ausdauer), Zauberschuss (Fernkampf + Weben: Pfeile tragen das Element), Kräuterweben (Weben + Allgemein: Heilzauber mit Kräutern statt Mana), Raufbold (Allgemein + Nahkampf: waffenlos stärker).
- Zusammen rund 76 Knoten. Brücken zeigt die Vorschau als Sechsecke.
- **Technik:** UMPS kennt nur einen Vorgänger. Brücken brauchen „Vorgänger A oder B“: ein zweites Feld in der Ash-Tabelle `ash_faehigkeiten.csv` und eine kleine Änderung in `CanBeSkillUnlocked?` (beim Bau prüfen, ob die Tabellenzeile das trägt, sonst in `AC_AshVorteile` prüfen).

Die Wurzel jedes Bereichs ist kostenlos. Weben hat zusätzlich die Wurzel „Klare Sicht“ (Mana-Sicht), die mit dem Erwachen frei wird. Die Waffen-Richtungen setzen voraus, dass es die Waffe gibt: Zwei Klingen, Hammer und Wurfwaffen kommen erst mit ihren Waffen-Kapiteln (Skill `neue-waffe-werkzeug`); bis dahin bleiben diese Richtungen sichtbar, aber gesperrt mit dem Satz „Needs a weapon of this kind“ (für Fallensteller von S7even am 15.11. bestätigt).

**Aussehen wie bei Enshrouded:** ein runder Baum. In der Mitte sitzt das Ash-Siegel, die vier Bereiche liegen als Viertel darum, jede Richtung ist ein Strahl nach außen, die Tiers sind Ringe. Gelernte Knoten leuchten in der Farbe des Bereichs, Meisterknoten sind Rauten. Weben ist bis zum Erwachen gedämpft und trägt ein Schloss. Vorschau: [Ash Fähigkeitsbaum](https://claude.ai/artifact/Gyc9wmKBPTmkVB9hqx5af1).

Die Schulen folgen dem Slice-Entwurf (Elementar, Heil/Schutz, Natur). Die Zauberliste selbst ist nach V1 §48 noch offen.

**Punkte-Haushalt im Slice (S7even 15.11.):** Höchststufe 15, ein Punkt je Stufe ab Stufe 2 (14), dazu **wenige feste Fundpunkte**: Boss (General) +1, Erwachen +2. Zusammen **17 Punkte**, keine zufälligen Funde. Im Slice sind nur Tier I und II der Richtungen offen, deren Waffen es schon gibt (Klinge, Wucht mit Kampfaxt, Jäger, Salve, alle drei Allgemein-Richtungen): mit Nebenzweigen und Brücken rund 41 Ränge, dazu nach dem Erwachen Weben Tier I. Man muss also deutlich wählen: eine Richtung bis Tier II, eine zweite angefangen.

**Weben im Slice (S7even 15.11.):** Das Erwachen ist der **Schluss des Slice**. Dann öffnet Weben, die Wurzel „Klare Sicht“ und Tier I (Entfachen, Sanftes Weben, Heilkunst, dazu die drei Nebenzweige) sind probierbar. Voraussetzung: S5 legt mindestens einen gefundenen Zauber je Schule in den Slice, sonst wirken die Knoten ins Leere.

**Neu ordnen (Respec, S7even 15.11.):** einmal kostenlos beim Erwachen, weil der Spieler dann Punkte ins Weben umlegen will; danach volles Neu-Ordnen nur mit einem seltenen Fundstück. Im Slice also genau einmal, am Schluss. Kein teilweises Zurücknehmen.

### 5. Anzeige

- **Wenig UI:** keine „+XP“-Einblendung bei jeder Handlung (UMPS zeigt sie heute in `AddExperience`). Beim Aufstieg kommt eine kurze Meldung: „Woodcutter 3“ bzw. „Level 4 – 1 point to spend“.
- Der Reiter „Fähigkeiten“ (`W_SkillTree`, A3-Stil) zeigt den Baum mit den vier Bereichen. Die Berufe bekommen eine eigene Seite im Muster vom 08.10. (links die Liste mit Ring und Stufe, rechts die Karte mit „So bekommst du Erfahrung“ und „Das schaltest du frei“). Offener Punkt C9 aus U4b wird dort erledigt.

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
- Weben über Tier I hinaus: Die Tabelle wird in S4 ganz angelegt, im Slice sind nur Wurzel und Tier I offen; getestet wird mit Siegel und Mana (S5).
- Kochen und Heilkunde als Berufe: später, wenn Kochen und Kräuter (S5) tiefer werden.
- Teilweises Zurücknehmen einzelner Knoten; das Fundstück für späteres Neu-Ordnen (kommt mit der Beute-Liste).
- Siedlungs-Bewohner mit Berufen (P1.2): eigenes Kapitel, nur der Name ist gleich.
- Bau vor S4 (Regel 0010).

## Offene Fragen

Für den Slice keine. Weiter offen außerhalb von S4: die Zauberliste (V1 §48, S5) und das Fundstück fürs spätere Neu-Ordnen.

## Entschieden (S7even 15.11.)

- Ein Fähigkeitspunkt je Spielerstufe.
- Höchststufe im Slice: 15.
- Sechs Berufe: Holzfäller, Bergmann, Jäger, Zimmermann, Schneider, Schmied.
- Berufs-Handlungen geben nur Berufs-Erfahrung, keine Erfahrung für die Spielerstufe (die kommt aus Quests und Töten).
- Werte: Enshrouded-Endwert auf die Ash-Ränge verteilt, Grenze +15 % nur noch für Allgemein.
- Nahkampf wie vorgeschlagen, dazu Nebenzweig Henker bei Klinge.
- Fernkampf wie vorgeschlagen, Fallensteller sichtbar gesperrt bis zu Wurfwaffen und Fallen.
- Gefährte: jeder Knoten wirkt auch allein, im Koop zusätzlich für Mitspieler.
- Erwachen am Schluss des Slice; danach Weben Wurzel und Tier I probierbar.
- Neu ordnen: einmal kostenlos beim Erwachen, sonst nur mit seltenem Fundstück.
- Punkte: 1 je Stufe plus Boss +1 und Erwachen +2, 17 im Slice.

## Aus STAND übernommen (15.11.2026)

- 15.11. nachts, S4 nach Zusammenfassung von S7even (Berufe durch Tun; Quests und Töten geben Erfahrung für die Spielerstufe; jede Stufe gibt Fähigkeitspunkte wie bei Enshrouded; Vorbereitung ohne Editor): UMPS-Gesamtstufe = Spielerstufe, UMPS-Baum = Fähigkeitsbaum mit drei Bereichen (Nahkampf, Fernkampf, Durchhalten) und einem gemeinsamen Punkte-Topf. (1) Ein Punkt je Stufe (vorläufig) oder zwei? (2) Höchststufe im Slice 15 (vorläufig)? (3) Sechs Berufe (Holzfäller, Bergmann, Jäger, Zimmermann, Schneider, Schmied; vorläufig) oder nur die drei Herstell-Berufe vom 08.10.? (4) Berufs-Handlungen geben keine normale Erfahrung (vorläufig, Vorlage 08.10.)? [Entwurf](superpowers/specs/2026-11-15-fertigkeiten-mischmodell-design.md) [Chat: local_122dd5e7-5183-4dc6-ac07-bdb7fe00aba2]
