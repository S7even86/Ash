# Plan: Enshrouded-Daten 1:1 übernehmen (S4 Fähigkeiten)

Stand 15.11.2026. Grundlage: `G:\ReaAnalyse\skillsystem-skeleton\data\` (`skills_export.json`, `value_names.json`, `perks_all.json`) und `ENSHROUDED_SKILLSYSTEM_DOKU.md`, `ENSHROUDED_PREGAME_DOKU.md`. Gehört zum Entwurf [S4 Fertigkeiten](../specs/2026-11-15-fertigkeiten-mischmodell-design.md) und ergänzt die [Einplanung](../../analysis/2026-11-15-reaanalyse-einplanung.md). Nichts davon ist gebaut.

## Ziel

Alles aus den Enshrouded-Daten, was wörtlich passt, unverändert übernehmen, statt eigene Zahlen und Regeln zu raten. Was nicht in den Daten liegt, bauen wir selbst.

## Prüfergebnis: was 1:1 geht

| Was | 1:1? | Begründung |
|---|---|---|
| **Prozentwerte je Rang** (40 Prozent-Effekte, z. B. 18 %, 34 %, 12 %) | **nein** (berichtigt 15.11.) | Im Spiel abgelesen: Die Tooltip-Werte weichen meist ab, mehrere Bedeutungen waren falsch. Es gelten die Werte aus dem Spiel, siehe [Ablesung](../../analysis/2026-11-15-enshrouded-im-spiel-abgelesen.md). |
| **Absolute Werte** (z. B. +15, +20, +7) | nein, umrechnen | Hängen an Enshrouded-Maßstab (Lebenspunkte, Werkzeugschaden). Umrechnen: Wert ÷ Enshrouded-Grundwert × Ash-Grundwert. |
| **Rang-Aufbau** (93 Knoten, 129 Ränge; je Knoten 1–3 Ränge, meist 1) | **ja** | Bestätigt unseren Entwurf (1 Punkt je Rang, Zahlen-Knoten bis 3 Ränge). |
| **Regel-Vertrag** Lernen / Zurücknehmen / Neu ordnen mit Ergebnis-Codes | **ja** | Aus den Daten abgeleitet, engine-neutral (Doku §8.2). |
| **Zusammenrechnen** der Effekte (Prozent je Attribut summieren, Absolutes getrennt) | **ja** | Doku §8.3, genau das braucht `AC_AshVorteile`. |
| **Attribut-Namen** (251 Grundnamen, z. B. `StaminaDepletionMod_Climb`, `Revive_Delay_Base`, `ToolDamageMod_Wood`) | **ja**, als Namensliste | Technische Bezeichner, keine Spieltexte. Zwei Tippfehler im Original (`Cahnge_…`, `Strenght_…`) berichtigen. |
| **Ausrüstungs-Eigenschaften** (238 Perks ohne Fähigkeit: Increase 51, Leech 48, Damage 40, Max 21, Recharge 21 …) | ja, später | Werte übernehmbar; gehört ins Ausrüstungs-Kapitel (P1.5), nicht in S4. |
| **Spielstand-Aufteilung** (Charakter-Datei mit Wissen und Kartennebel, Welt getrennt) | schon gebaut | Am 13.11. umgesetzt, nur gegenprüfen. |
| **Sitzungs-Achsen** (wer hostet, wer darf rein, Nutzer-Einstellung) | ja, Prüfliste | Für das Koop-Menü; Abgleich, kein Neubau. |

**Was nicht 1:1 geht, weil es nicht in den Daten liegt:** Namen und Beschreibungen (nur Kennungen), Symbole, Baum-Layout, Kosten, Voraussetzungen, Erfahrungskurve, Speicherort der gelernten Fähigkeiten. Dafür gelten unser Entwurf und unsere eigenen Namen.

**Was wir bewusst nicht übernehmen:** Enshrouded-Namen, -Texte und -Symbole sowie die Knotenliste als Ganzes. Ash bekommt keinen Nachbau des Enshrouded-Baums, sondern übernimmt Zahlen und Regeln in den eigenen Baum.

**Einschränkung (berichtigt nach der [Nachfrage-Antwort](../../analysis/2026-11-15-enshrouded-nachfrage-prompt.md), `G:/ReaAnalyse/nachfrage-antwort.md`, 15.11.):** Belegt ist nur *welche Zahl* ein Rang hat. Die Kennung im Feld `attributeGuid` bezeichnet **kein** einzelnes Attribut: 188 Einträge teilen sich 35 Kennungen, eine Kennung liegt auf sieben Perks mit ganz verschiedener Wirkung. Eine Zuordnung Kennung → Attributname gibt es in den Daten nicht. Daraus folgt:
- Dass Sniper und Athlete dieselbe Kennung `9270071b` tragen, sagt nichts; beide Deutungen können stimmen.
- Die Bedeutung jedes Knotens ist nur aus seinem Namen geschlossen. Die Spalte „Ash-Attribut“ ist **unsere eigene Festlegung**, die Namen aus `value_names.json` dienen nur als Namensvorlage.
- Namen, Tooltips, Vorgänger, Kosten, Erfahrungskurve und Punkte je Stufe stehen nicht in den Daten (Teil A der Antwort komplett unbekannt). Belegt ist nur, dass es volles und teilweises Neu-Ordnen sowie Punkte aus Fundstücken gibt.

**Berichtigung nach Ablesen im Spiel (15.11.):** Die Tabelle unten beruht auf den Datenwerten. Im Spiel gelten andere Werte, und mehrere Bedeutungen sind falsch (z. B. Brute = Rohling, Wuchtschaden +10 %; Veteran = Krit-Chance +2 %; Athlete = Leben + 3 × Stärke; InnerFires = Miasma-Zeit +1 min; Mason = Steinmetz, Werkzeuge +10 % gegen Stein). Vor Aufgabe 3 die Spalten „Werte“ und „Bedeutung“ aus der [Ablesung](../../analysis/2026-11-15-enshrouded-im-spiel-abgelesen.md) Abschnitt 1 übernehmen. Aufgabe 1 ist damit für 23 von 33 Knoten erledigt.

## Zuordnung Enshrouded-Knoten → Ash-Knoten

Werte je Rang aus `skills_export.json` (belegt). Bedeutung aus dem Knotennamen geschlossen, Attribut von Ash festgelegt (nicht aus den Daten ableitbar).

| Enshrouded-Knoten | Werte je Rang | Bedeutung (aus dem Namen) | Ash-Attribut (eigene Festlegung) | Ash-Knoten |
|---|---|---|---|---|
| Warrior/Brute | 18 % | Zweihand-Schaden | `WeaponCategoryDamageMod_TwoHand` | Wucht: Schwere Hand (3 × 6 %) |
| Warrior/TitanEdge | 10 % / 16 | Großschwert | `WeaponCategoryDamageMod_GreatSword` | Wucht: Fester Stand |
| Warrior/HeavyHanded | 10 % / 1 / 3 | schwere Treffer | – | Wucht: Knochenbrecher |
| Warrior/Slasher | 1 / 22 % | Einhand-Schaden | `WeaponCategoryDamageMod_Single` | Klinge: Scharfe Klinge |
| Generic/PowerParry | 3 / 2 / 2 % | Parade | `ParryProficiency_Base` | Klinge: Paradegespür |
| Warrior/VigorousDeflection | 6 / 1 | Leben nach Parade | – | Klinge: Konter |
| Ranger/DaggerMastery | 1 / 12 % | Dolch-Schaden | `WeaponCategoryDamageMod_Daggers` | Zwei Klingen: Flinke Hände |
| Warrior/BloodRage | 24 | Wut bei wenig Leben | – | Brücke Berserker |
| Ranger/Sniper | 8 % | Bogen-Schaden | `WeaponCategoryDamageMod_Bow` | Jäger: Ruhige Hand |
| Ranger/Marksman | 7 % / 10 % | Fernkampf-Krit | `CritChance_Adder_Ranged` | Jäger: Schwachstelle |
| Ranger/BackstabMastery | 7 % / 34 % | Hinterhalt-Schaden | `DamageModBackstab_Adder` | Jäger: Jägergeduld (statt +30 % jetzt +34 %) |
| Ranger/FatalPrecision | 8 % / 5 % / 3 | Krit-Schaden | `CritDamageMod_Base` | Jäger: Herzsucher |
| Ranger/Puncture | 18 / 14 % | Durchschlag | `Armor_Physical_Blowthrough_Value` | Fallensteller: Widerhaken |
| Ranger/SilentStride | (ohne Zahl) | leiser schleichen | `Movement_Sneak` | Jäger-Nebenzweig |
| Ranger/Runner | – / −5 % | Sprint-Ausdauer | `StaminaDepletionMod_Sprint_Value` | Ausdauer: Langer Atem |
| Warrior/Athlete | −6 % / 9 % | Ausdauer, Klettern | `StaminaDepletionMod_Climb_Value` | Ausdauer: Sicherer Tritt |
| Ranger/Airborne | 5 % | in der Luft | – | Ausdauer: Weich fallen |
| Warrior/Veteran | 15 | mehr Leben | `Health_Max_Adder` | Überleben: Zäh |
| Generic/InnerFires | 15 | Kälte-Widerstand | `FreezingResistance` | Überleben: Abgehärtet |
| Ranger/SnakeEater | 6 | Gift-Widerstand | `DamageSusceptibility_Poison_Value` | Überleben: Abgehärtet (Gift) |
| Warrior/HeavyPlates | 1 / 3 % | Rüstung | `Armor_Physical_Mod_Value` | Überleben: Dicke Haut |
| Generic/Saviour | 7 | schneller wiederbeleben | `Revive_Delay_Base_Value` | Gefährte: Feldarzt |
| Mage/HealingRevive | 5 % | Leben nach Wiederbeleben | `Revive_Healing_Percentage_Value` | Gefährte: Feldarzt, Rang 2 |
| Generic/WellRested | 2 | Ausgeruht länger | `Rested_MinDuration_Value` | Brücke Lagerkoch |
| Generic/Lumberjack | 12 | Werkzeugschaden Holz | `ToolDamageMod_Wood_Value` | Beruf Holzfäller, Stufenbonus |
| Generic/Prospector | 20 | Werkzeugschaden Stein/Erz | `ToolDamageMod_Stone_Value` | Beruf Bergmann, Stufenbonus |
| Generic/Mason | 2 | Bauen | – | Beruf Zimmermann, Stufenbonus |
| Mage/Arsonist | 10 % | Feuer-Schaden | `DamageMod_Fire_All_Value` | Elementar: Entfachen |
| Mage/Iceman | 12 % | Eis-Schaden | `DamageMod_Ice_All_Value` | Elementar: Frostbiss |
| Mage/MassDestruction | 8 % | Flächenschaden | – | Elementar: Unwetter |
| Mage/Healer | 3 / 1 | Heilung | `HealingMod_Multiplier` | Schutz: Heilkunst |
| Mage/ManaCurrents | 4 % / 1 / – | Mana-Erholung | `Mana_Recharge` | Schutz: Tiefer Brunnen |
| Mage/FireResistance | 2 % | Feuer-Widerstand | `DamageSusceptibility_Fire_Value` | Schutz: Schutzzeichen |

33 von rund 75 Ash-Knoten bekommen so echte Werte. Die übrigen behalten die Entwurfsregel (+5 % je Rang, höchstens +15 %). Die drei Generic-Berufsknoten werden in Ash keine Baumknoten, sondern Boni der Berufsstufen, weil Berufe durch Tun steigen.

**Folge für den Entwurf (entschieden, S7even 15.11.):** Der höchste Prozentwert des Enshrouded-Knotens ist der Endwert und wird auf die Ash-Ränge verteilt (ganze Prozent, Rest in den letzten Rang). Die Grenze „höchstens +15 %“ gilt nur noch für Allgemein-Knoten.

## Voraussetzungen

- S4 ist dran laut [ROADMAP](../../ROADMAP.md) und der Handtest des vorigen Bau-Kapitels liegt vor (Regel aus CLAUDE.md). Aufgaben 1–3 brauchen keinen Editor und dürfen vorher laufen.
- Entwurf S4, Abschnitt 6 „Vor dem Bau prüfen“ ist abgearbeitet (Power-Zweig in `CanBeSkillUnlocked?`, leerer Zweig, `GetPlayerController 0`).

## Aufgaben

### 1. Bedeutung bestätigen (ohne Editor) – Datenweg erledigt, Spielweg freiwillig
- Datenweg (15.11.): ausgeschöpft, keine Kennung lässt sich einem Namen zuordnen (siehe Einschränkung). Die Bedeutungen bleiben Schlüsse aus dem Knotennamen.
- Spielweg (freiwillig, nur wenn S7even Enshrouded öffnet): die 33 Knoten im Baum ansehen, Wert im Tooltip gegen die Tabelle halten, Abweichungen hier berichtigen. Blockiert Aufgabe 2 und 3 nicht.
- Commit: `Plan Enshrouded-Daten: Bedeutungen im Spiel bestätigt`.

### 2. Attributliste anlegen (ohne Editor)
- Schritte: `Tools/ash_tables/ash_attribute.csv` mit Spalten `Attribut, Format (Prozent/Absolut), Text_EN, Text_DE, Verbraucher`. Nur die rund 30 Attribute, die die Tabelle oben braucht, plus die für Einplanung Punkt 2–3 (Werkzeugschaden je Stoff, Anfälligkeit je Schadensart). Namen aus `value_names.json`, ohne das Anhängsel `_Value`, Tippfehler berichtigt. Texte zuerst Englisch.
- Prüfung: Kleines Python-Prüfskript bricht ab, wenn ein Attribut doppelt ist oder kein Format hat.
- Commit: `Attributliste für Fähigkeiten aus Enshrouded-Namen`.

### 3. Fähigkeiten-Tabelle anlegen (ohne Editor)
- Schritte: `Tools/ash_tables/ash_faehigkeiten.csv` mit Spalten `Id, Bereich, Richtung, Tier, Rang, Vorgaenger, Vorgaenger2, Attribut, Wert, Format, Quelle`. Alle Knoten der Vorschau. `Quelle` ist der Enshrouded-Knoten oder „eigen“. Prozentwerte 1:1, absolute Werte umgerechnet (Rechenweg in einer Zeile unter der Tabelle).
- Prüfung: Prüfskript – jedes Attribut steht in `ash_attribute.csv`, jeder Vorgänger existiert, keine Schleifen, Slice-Ränge gegen den Punkte-Haushalt (17 Punkte, rund 41 Ränge plus Weben Tier I) ausgeben. Danach `/balance-check Tools/ash_tables/ash_faehigkeiten.csv`.
- Commit: `Fähigkeiten-Tabelle S4 mit Enshrouded-Werten`.
- **Erledigt 15.11. (Aufgaben 2 und 3):** `ash_attribute.csv` (66 Attribute), `ash_faehigkeiten.csv` (73 Knoten, 89 Ränge, eine Zeile je Rang und Wirkung), Prüfung `python -I Tools/ash_tables/ash_faehigkeiten_pruefen.py` „ok“, Slice 41 Ränge für 17 Punkte, Weben Tier I 8 Ränge. Abweichungen: Knoten ohne Zahl haben Format `Schalter` (ohne Attribut, im Spiel als „hat Knoten“ abgefragt). Zahlen aus dem Knotentext des Entwurfs gehen vor; nur wo der Text keine Zahl hat, gilt das Enshrouded-Vorbild oder die +5 %-Regel. Mana-Ströme +5 auf Grundwert 5 ergibt +100 % (2 × 50 %), Ash-Grundwert offen. Warnungen für S7even: Feldarzt Rang 1 Verbände +20 % und Wiederbeleben −17 % liegen über der Allgemein-Grenze 15. Ohne Platz im Baum geblieben: Veteran (Krit +2 %), Durchbohrung (Stich +10 %), Titanenschneide, Prachtparade, Kräftige Umlenkung, Blutrausch, Feuerbeständigkeit, Tödliche Präzision, Dolchkunst, Athlet, Inneres Feuer.
- **Nachtrag 15.11. (nach der [Crimson-Desert-Prüfung](../../analysis/2026-11-15-crimson-desert-stat-modell-pruefung.md) §5.5, Schritte M0 und M1):** Rechenregel als Testorakel `Tools/ash_tables/ash_vorteile_rechner.py` („12 Prüfungen ok“): Quellen ganzzahlig ×1000 addiert, Prozent nur auf den Grundwert, Grenzen erst beim Lesen. `ash_attribute.csv` hat jetzt `Min,Max` (Endwert in Spieleinheiten, `-` = ohne Grenze) und die Zeilen `CritChance_Adder` (Max 75, eigene Festlegung) und `CritDamageMod`. Chancen-Attribute (`ArrowSaveChance`, `ExtraArrowChance`, `StaminaOnExecution`) sind jetzt Absolut in Prozentpunkten, weil Prozent auf Grundwert 0 nichts ergäbe. Das Prüfskript verlangt für jedes Attribut Grenzen mit Min ≤ Max. Nächster Schritt ist Aufgabe 4 (`AC_AshVorteile` im Editor, Log gegen den Rechner prüfen), erst wenn S4 laut Roadmap dran ist.

### 4. `AC_AshVorteile` bauen (Editor)
- Schritte: Ash-Komponente am Spieler mit Map `Attribut → Prozentsumme` und `Attribut → Absolutsumme`, Funktion `AshWert(Attribut)` gibt beides zurück. Beim Lernen und beim Laden neu zusammenrechnen (Doku §8.3). Läuft auf dem Server, repliziert an den Besitzer.
- Prüfung: Testknoten lernen, `AshWert` im Log zeigt die Summe; zweiter Spieler im Koop sieht nur seine eigenen Werte.
- Commit: `AC_AshVorteile: Effekte zusammenrechnen`.

### 5. Regel-Vertrag in `BPC_SkillTreeComponent` (Editor)
- Schritte: `UnlockSkill` gibt einen Ergebnis-Code zurück: Ok, Höchstrang, Voraussetzung fehlt, zu wenig Punkte. Zurücknehmen: Ok, kein Rang, Nachfolger gelernt. Neu ordnen erstattet alle Punkte. Zweiter Vorgänger (`Vorgaenger2`, „A oder B“) für Brücken.
- Prüfung: Je Code ein Fall auf der Testkarte, Ergebnis im Log.
- Commit: `Fähigkeitsbaum: Ergebnis-Codes und zweiter Vorgänger`.

### 6. Verbraucher anschließen (Editor, nur Slice-Teile)
- Schritte: `AshWert` an den Stellen abfragen, die es im Slice gibt: Schaden an einer Stelle (Waffenart, Hinterhalt, Krit, Durchschlag), Ausdauer (Sprint, Klettern), Leben, Kälte, Ausgeruht, Wiederbeleben, Werkzeugschaden.
- Prüfung: Je Verbraucher ein Vorher/Nachher-Wert im Log.
- Commit: je Verbraucher ein Commit.

### 7. Berufsstufen-Boni (Editor)
- Schritte: In `ash_berufe_stufen.csv` die Werte von Lumberjack (Holz), Prospector (Stein/Erz) und Mason (Bauen) als Bonus einer Berufsstufe eintragen, umgerechnet auf Ash-Werkzeugschaden. `AC_AshBerufe` meldet den Bonus an `AC_AshVorteile`.
- Prüfung: Holzfäller-Stufe erreichen, Baum braucht weniger Schläge.
- Commit: `Berufe: Stufenboni aus Enshrouded-Werten`.

### 8. Testkarte und Handtest
- Schritte: Hof „Fähigkeiten“ auf `L_AshTests_V2` mit Schild und Prüfpunkten (Punkte geben, Knoten lernen, Wert spüren). Handtest als Artifact-Seite mit Urteils-Knöpfen.
- Prüfung: Handtest durch S7even.
- Commit: `Testkarte: Hof Fähigkeiten`.

## Später (nicht S4)
- Ausrüstungs-Eigenschaften: die 238 Perks aus `perks_all.json` als Tabelle `ash_ausruestung_eigenschaften.csv` mit 1:1-Prozentwerten, im Ausrüstungs-Kapitel (Einplanung Punkt 15).
- Sitzungs-Achsen aus der Pregame-Doku §6 gegen das Koop-Menü prüfen.

## Abschluss
- STAND.md und Kapitel-Tabelle in der ROADMAP nachtragen.
- Entwurf S4 Abschnitt 4: Wertegrenze ist entschieden (15.11.), nach Aufgabe 3 nur gegenprüfen.
