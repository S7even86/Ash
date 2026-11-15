# Enshrouded im Spiel abgelesen (15.11.2026)

Sichtung per Bildschirmsteuerung, Auftrag S7even 15.11.: Fähigkeitsbaum ablesen und alles, was uns sonst hilft. Spiel auf Deutsch, Figur „Mex“ Stufe 1, Welt „Meine Welt 1“ offline. Ergänzt den [Plan 1:1-Übernahme](../superpowers/plans/2026-11-15-enshrouded-daten-uebernehmen.md) und die [Nachfrage](2026-11-15-enshrouded-nachfrage-prompt.md). Nur Werte und Regeln sind für Ash gedacht. Namen, Texte und Symbole übernehmen wir nicht.

## Gebaut
Nichts. Reine Sichtung, keine Commits außer diesem Bericht.

## Entscheidungen
Keine neuen. Für den Plan gilt ab jetzt: **Werte aus dem Spiel gehen vor Werten aus den Daten** (Begründung unten).

## Gelernt

### 1. Die Datenwerte stimmen oft nicht mit dem Spiel überein
Die Zahlen aus `skills_export.json` passen nur selten zum Tooltip. Auch die Bedeutungen, die wir aus den Knotennamen geschlossen hatten, waren mehrfach falsch.

| Interner Name | Daten | Name im Spiel (DE) | Wirkung laut Tooltip | Bisherige Deutung |
|---|---|---|---|---|
| Warrior/Brute | 18 % | Rohling | Nahkampf-**Wuchtschaden** +10 % je Stufe | Zweihand – **falsch** |
| Warrior/Slasher | 1 / 22 % | Schlitzer | Nahkampf-**Schnittschaden** +10 % je Stufe | Einhand – **falsch** |
| Warrior/TitanEdge | 10 % / 16 | Titanenschneide | Großschwert-Schaden +5 % | passt, Wert anders |
| Warrior/Athlete | −6 % / 9 % | Athlet | max. Gesundheit + 3 × Stärke | Ausdauer – **falsch** |
| Warrior/Veteran | 15 | Veteran | Krit-Chance +2 % mit Nahkampfwaffen | Leben – **falsch** |
| Warrior/HeavyPlates | 1 / 3 % | Schwere Platten | physische Rüstung aus Ausrüstung +4 % | passt |
| Warrior/BloodRage | 24 | Blutrausch | Tötung in 5 m mit Nahkampf: +15 % Nahkampfschaden für 10 s | Wut bei wenig Leben – **falsch** |
| Warrior/VigorousDeflection | 6 / 1 | Kräftige Umlenkung | Parade gibt 15 Ausdauer zurück | Leben – **falsch** |
| Generic/PowerParry | 3 / 2 / 2 % | Prachtparade | Parierkraft +10 % | passt |
| Generic/InnerFires | 15 | Inneres Feuer | Zeit im Miasma +1 min | Kälte – **falsch** |
| Generic/Saviour | 7 | Erlöser | Wiederbeleben −1 s (Grundwert 6 s) | passt |
| Generic/Lumberjack | 12 | Holzfäller | Werkzeuge +10 % gegen Holz | passt, Wert anders |
| Generic/Mason | 2 | Steinmetz | Werkzeuge +10 % gegen Stein und Edelsteinadern | Bauen – **falsch** |
| Mage/HealingRevive | 5 % | Neue Blüte (vermutet) | Wiederbelebte +8 % Gesundheit (Grundwert 10 %) | passt, Wert anders |
| Mage/Healer | 3 / 1 | Heiler | Heilung durch Zauber +15 % | passt |
| Mage/ManaCurrents | 4 % / 1 / – | Mana-Ströme | Grund-Manaregeneration +5 | passt |
| Mage/Arsonist | 10 % | Brandstifter | Feuerschaden +10 % je Stufe | passt |
| Mage/Iceman | 12 % | Eiskalt (vermutet) | Eisschaden +10 % je Stufe | passt, Wert anders |
| Mage/FireResistance | 2 % | Feuerbeständigkeit | Feuerresistenz +5 % | passt, Wert anders |
| Ranger/Runner | – / −5 % | Läufer | Sprint +5 % schneller, −5 % Ausdauer | passt |
| Ranger/FatalPrecision | 8 % / 5 % / 3 | Tödliche Präzision | Krit-Chance +1 %, Krit-Schaden +5 % | passt grob |
| Ranger/Puncture | 18 / 14 % | Durchbohrung | Fernkampf-Stichschaden +10 % | Durchschlag – **falsch** |
| Ranger/DaggerMastery | 1 / 12 % | Dolchkunst | Dolchschaden +5 % | passt, Wert anders |

Nicht gefunden oder nicht sicher zuzuordnen: HeavyHanded, Sniper, Marksman, BackstabMastery, SilentStride, Airborne, SnakeEater, WellRested, Prospector, MassDestruction.

**Folge:** Die Datenwerte sind keine Tooltip-Werte. Wahrscheinlich sind es Zwischenwerte oder Werte anderer Stufen. Für Ash gelten die Werte aus dem Spiel.

### 2. Knoten-Anzeige „0 / X“
Jeder Tooltip zeigt unten eine Münze mit „0 / X“, X zwischen 1 und 5. Zahlen-Knoten haben meist 1–2, aktive Fähigkeiten 2–5 (z. B. Henkersmahlzeit 0/5, Dessertmagen 0/4, Teleport 0/4). Viele Texte sagen „… pro Stufe“. Am wahrscheinlichsten sind das die **Punktkosten** des Knotens bei 0 verfügbaren Punkten, nicht die Zahl der Stufen. Mit einer Figur ohne Punkte lässt sich das nicht sicher klären. **[vermutet]**

### 3. Aufbau des Baums
- Ein runder Baum mit Startring in der Mitte (goldene Startknoten, „Gesperrt“) und 12 Klassen-Bereichen außen: Überlebender, Bestienmeister, Waldläufer, Assassine, Gauner, Zauberer, Heiler, Kampfmagier, Tank, Krieger, Barbar, Athlet.
- Drei Knotenarten: große Fähigkeiten (aktive Fähigkeit oder spürbare Wirkung), mittlere Zahlen-Knoten (+x %) und kleine **Attribut-Knoten** (+1 Konstitution, Willenskraft, Kondition, Stärke, Geschick oder Intelligenz). Beispiel: „Intelligenz: +1, Magieschaden +5 % je Attributpunkt“.
- Rechts stehen die sechs Attribute, links „Im Einsatz / Verfügbar“ (Punkte).
- Attribute skalieren Fähigkeiten: Athlet, Verschleierte Kraft und Lebensessenzen geben max. Gesundheit = 3 × Stärke, Geschick oder Intelligenz. Konter, Schockwelle und Strahlende Aura skalieren ebenfalls mit einem Attribut.

### 4. Alle abgelesenen Knoten (Auswahl der Wirkungen)
Kosten = Münzen-Zahl aus Abschnitt 2.

**Nahkampf:** Rohling (Wucht +10 %, 2) · Schlitzer (Schnitt +10 %, 2) · Pfähler (Stich +10 %, 2) · Der Weg des Kriegers (Einhand +5 %, 1) · Der Weg des Barbaren (Zweihand +5 %, 1) · Titanenschneide (Großschwert +5 %, 1) · Großkaliber (Zweihand-Angriffstempo +10 %, 4) · Veteran (Krit +2 %, 2) · Kampfheilung (Nahkampf-Krit heilt 1 % max. Gesundheit, 2) · Blutrausch (s. o., 2) · Seelenraub (Tötung: Spieler in 5 m +15 Mana, 2) · Dickköpfig (Betäubungsbalken +10 % gegen Blockende, 1) · Konter (Parade: Konterhieb 10 Wucht, mit Stärke, 2) · Schockwelle (Parade oder Überwältigen: Schockwelle, mit Stärke, 3) · Kick (im Block treten, füllt Betäubungsbalken, 3) · Gnadenloser Angriff (überwältigter Gegner +500 %, 2) · Ausweichangriff (25 Ausdauer, +50 % Waffenschaden, 4) · Aufwärtsangriff (gegen Fliegende, 25 Ausdauer, 3) · Sturzangriff (Sprungangriff +50 %, Explosionsradius, 3) · Wirbelwind Crescendo (Zweihand-Kettenende, 75 Ausdauer, 3) · Waffen-Spezialisierungen für Einhand, Zweihand, Dolch, Bogen, Zauberstab, Holzfäller-Axt, Spitzhacke (Taste R, braucht „Fokus“ aus Angriffen, 2–3) · Finesse und Unerschütterlich (Haltbarkeit zurück, 1–2) · Säuberung und Überlebensinstinkt (Miasma-Gegner töten: +3 s Miasma-Zeit, 1).

**Fernkampf:** Durchbohrung (Stich +10 %, 2) · Tödliche Präzision (1) · Schleichangriff (unaufmerksamer Gegner +900 %, nicht mit Stab/Bogen, 3) · Adlerauge (Bogen-Zoom, 3) · Bienenstich (Bogen im Sprung, Fall verlangsamt, 10 Ausdauer/s, 3) · Zuschuss (Bogen-Krit: 12 % Ausdauer-Kugel, 1) · Gesegnete Pfeile (Bogen-Krit +8 Mana, 1) · Salve (Bogen: 15 % Haltbarkeit zurück, 1) · Granatenschock (Sprengstoffe betäuben bis 2 s, 8 Mana, 3) · Schändliches Gemisch (Wurfgegenstände +12 %, 1) · Gegenfeuer (gegen Fernkämpfer +8 %, 1) · Ausrottung (gegen Wildtiere +5 %, 1) · Urkraft (gegen Vukah +5 %, 1) · Dolchkunst (1).

**Allgemein und Bewegung:** Läufer (1) · Spinnentier (Klettern −20 % Ausdauer, 1) · Doppelsprung (10 Ausdauer, 2) · Wasserstoß (Ausweichen beim Schwimmen, 40 Ausdauer, 3) · Aufwind (Gleiter-Auftrieb, aufladbar, 100 Mana, 4) · Strategisches Manöver (Seitwärtsrolle bei Zielerfassung, 20 Ausdauer, 1) · Teleport (ersetzt Ausweichrolle, 20 Ausdauer, 4) · Notfall-Teleport (aus Betäubung, 2) · Greifhaken-Knoten Bruchlandungs-Haken und Riesentöter-Haken (30 Ausdauer, Kosten steigen mit Gegnerstufe, 3–4) · Dessertmagen (ein Nahrungsplatz mehr, 4) · Henkersmahlzeit (Essens-Buffs bleiben nach dem Tod, halbe Dauer, 5) · Guter Stoffwechsel (Kugeln 30 % statt 10 %, Tränke +20 %, 3) · Holzfäller und Steinmetz (Werkzeuge +10 %, 1) · Hochwertige Ausrüstung (Werkzeuge 20 % Haltbarkeit zurück, 1) · Architekt der Lüfte (in der Basis als Funke fliegend bauen, 3) · Inneres Feuer (1) · Erlöser, Neue Blüte (Wiederbeleben, 1) · Märtyrer (beim Tod Verbündete in 30 m +50 % geheilt, Buff +100 max. Gesundheit 15 min, 3) · Nemesis (Aufmerksamkeit der Gegner +10 %, 2) · Erd-Aura (Widerstand +10 % für alle in 4 m, 2) · Schwere Platten (1) · Prachtparade (1) · Kräftige Umlenkung (1) · Arkane Ablenkung (Parade +10 Mana, 1) · Handfertigkeit (waffenlos +30 %, 1).

**Magie:** Magierkunst und Magierlehrling (Stab +5 %, 1) · Zauberer (Stab-Krit +2 %, 2) · Brandstifter, Eiskalt, Donner (Element +10 %, 2) · Eis-, Feuer-, Schockresistenz (+5 %, 1) · Schnellladung (Aufladen −10 %, 1) · Schrecken (Zauber-Krit: 20 % Betäubung 2 s, 2) · Aderlass (Zauber-Krit: 20 % zwei Kugeln, 2) · Einheit (Stab-Treffer: 10 % Chance 2 % Mana, 1) · Absorbieren (Magieschaden: 4 % Chance Mana, 1) · Gegenschlag (8 % Chance 20 % Feuer zurück, 1) · Frost (Angreifer 3 s langsamer, 2) · Ewiger Funke (Stab: Haltbarkeit zurück, 1) · Hinfort! (Schlag statt waffenlos, 30 Mana, 3) · Zauberstab-Luftattacke (40 Mana, 3) · Zauberstab-Ausweichangriff (30 Mana, 4) · Heiler (+15 %, 1) · Göttliche Woge (Heilzauber können kritisch treffen, 4) · Wasseraura (heilende Aura 5 m, mit Intelligenz, 1) · Strahlende Aura (Feuerschaden an Brut in 2 m, 1) · Lebensessenzen (1) · Mana-Ströme (1) · Fortgeschrittene Nekromantie (+1 Beschworener, 2).

### 5. Grundwerte einer frischen Figur (Stufe 1, keine Ausrüstung)
- Lebenspunkte 100, Mana 100, Ausdauer 106. Sauerstoff 27 s.
- Regeneration: Gesundheit 0, Mana 5, Ausdauer 54, jeweils 0,5 s Pause nach Verbrauch.
- Krit-Chance 5 %, Krit-Schaden +150 %. Schleichangriff +900 %, Gnadenloser Angriff +500 %, Hinterhalt +10 %.
- Wiederbelebung 6 s, Leben nach Wiederbelebung 10 %. Frostbeständigkeit hält 20 s.
- Miasma: Passierstufe 1, Zeit 5 min.
- **Erfahrung: 1000 Punkte für Stufe 2** (Figur hatte 322/1000).
- Primär-Attribute alle 0, die Flamme gibt je Flammenstufe +X auf alle (Stufe 1: +0).

### 6. Aufbau des Attribut-Blatts (Vorlage für unsere Attributliste)
- **Grundlagen:** sechs Primär-Attribute; Lebens-, Mana-, Ausdauerpunkte; Nah-, Fern-, Magieschaden %; Sauerstoff; Regeneration und Pausen; Heilung %; Wiederbelebungsdauer; Heilung bei Wiederbelebung; Frostbildung; Frostbeständigkeit (Dauer); Verkürzung der Nässe.
- **Schaden:** Krit-Schaden, Krit-Chance, +Nah/+Magie/+Fern; Schleich-, Gnaden-, Hinterhalt-, Skillshot-Schaden; **Schaden gegen** Magisch, Nahkampf, Fernkampf, Fliegende, Gegnervölker (Erloschene, Drak, Brut, Plünderer, Vukah, Wildtiere); **Waffenschaden** je Waffenart (Einhändig, Zweihändig, Großschwert, Magierstab, Zauberstab, Bogen, Dolch, Wurfbar, Unbewaffnet), je Schadensart (Wucht, Schnitt, Stich) und je Element (Feuer, Eis, Schock, Miasma).
- **Schutz:** Blocken, Parierkraft; physischer Schutz (Schnitt, Stich, Wucht) und magischer Schutz (Feuer, Eis, Schock, Miasma), jeweils **Rüstung als Zahl und Widerstand in %**; Giftresistenz.

### 7. Außerhalb des Baums
- **Ausgeruht:** erhöht max. Ausdauer und Regeneration. Bedingungen: keine Gefahr in der Nähe, Komfort, Wärme, Schutz (Dach). Daneben die Komfortstufe als Zahl.
- **Nahrung:** drei Nahrungsplätze (Skill gibt einen vierten), Zustand „Hungrig“.
- **Die Flamme (Weltfortschritt):** Aufwertung mit Rohstoffen (z. B. 5 Harz, 5 Steinpilz, 5 Knochen, 5 Miasma-Flüssigkeit, 1 Funke, 5 Tierfell). Je Stufe: Altäre, Wasserquellen, Miasma-Passierstufe, Attributsbonus für alle Figuren, Stufe der herstellbaren Lore-Gegenstände, Frostschutz, Miasma-Entfernung. Passt zu unserem Siegel.
- **Tagebuch:** getrennt nach **Weltfortschritt** (Aufträge, Flamme, Überlebende, Basen, Werkstätten) und **Persönlichem Wissen** (Geschichten, Sets, Tutorial). Bestätigt die Trennung Welt/Charakter.
- **Handwerk unterwegs:** Gruppen Essenzielles, Vorräte (Nutzen, Essen), Wasser-Werkzeuge, Waffen. Rechts Name, Stufe, Seltenheit, Reiter „Item Info / Rezept“, Rohstoffe x/y, Herstellen halten, Anpinnen.
- **Rucksack:** Raster mit 8 Plätzen je Reihe, Aktionsleiste mit 8 Plätzen plus zweite Leiste per ALT, rechts Gegenstand mit Stufe, Seltenheit und Kurztext.
- **Startmenü und Sitzung:** Spielen → Sitzung starten / Beitreten / geteilte Abenteuer. 10 Weltplätze je Ablage (lokal, Steam, Abonnements), Sortierung nach letztem Spielen, Welt zeigt Flammenstufe, aktive Altäre, Schwierigkeit. Sitzungsmodus Offline (1 Spieler) / Freunde / Öffentlich (je 6 Spieler), mit Passwort, Text- und Sprachchat und der Rolle beim Beitreten (Vollmitglied oder Teilnehmer, mit Rechte-Symbolen).

### 8. Mechaniken aus Tutorial, Tagebuch und Karte (zweite Runde, 15.11.)
Von jedem Tutorial-Eintrag ist nur Seite 1 gelesen (Weiterblättern braucht die Tastatur).

**Fortschritt und Fähigkeitspunkte**
- Fähigkeitspunkte gibt es **durch Stufenaufstieg und durch das Zerstören von Miasmawurzeln** an den Elixierbrunnen. Eine Wurzel gibt **allen Spielern in der Nähe** einen Punkt, jedem Spieler aber nur einmal je Pflanze, auch wenn sie nachwächst. → Für Ash: Punkte auch aus der Welt (z. B. an Siegeln), koopfreundlich und nicht farmbar.
- Elixierbrunnen liegen immer im Nebel und sind als Herausforderung gebaut.
- Die erste Hauptquest gibt **1000 Erfahrung**, genau eine Stufe. Quests sind „Weltquests“, einmal je Welt abschließbar.
- **Sets:** Gegenstände eines Gebiets bilden Sammlungen (z. B. Bausteine 15, rohe Lebensmittel 11, Gerichte 10). Ein volles Set gibt 50 Erfahrung, manche schalten Rezepte frei. Unentdeckte Gegenstände zeigen Hinweise, die man von NPCs oder Notizen bekommt. → Für Ash: Entdecken gibt Erfahrung, passt zur Sinn-Regel.
- **Erbauer-Warten:** hinaufklettern, an der Flamme sprechen, dann erscheinen Elixierbrunnen und Refugien auf der Karte, und die Warte wird Schnellreisepunkt.
- **Obelisken:** erzählen Geschichte und verraten Schreine (Funken für die Flamme) und Miasmawurzeln.

**Welt und Überleben**
- **Miasma:** tödlicher Nebel, wird zum Talende dichter. Die Passierstufe kommt von der Flamme, im Nebel tickt eine Zeit (Grundwert 5 min). Schätze im Nebel sind selten und wertvoll.
- **Tod:** Wiederbelebung am letzten Leuchtfeuer oder an der Basis. Man verliert alles **außer der Aktionsleiste**, dazu entsteht ein Grabstein, der auf der Karte markiert ist.
- **Klima:** Kälte zieht die Frostresistenz ab. Essen, warme Rüstung und Feuer erhöhen sie. Ist sie aufgebraucht, folgt Unterkühlung mit schnellem Lebensverlust.
- **Ausgeruht:** sicher und warm sitzen oder schlafen. Die Buff-Dauer lädt sich beim Ausruhen auf.
- **Kochen:** am Lagerfeuer oder an Kochstationen. Die Wirkung hängt von der Kategorie ab (Fleisch, Gemüse, Früchte), drei Nahrungsplätze.
- **Haltbarkeit:** Waffen, Werkzeuge und Fackeln nutzen sich ab und werden an der Werkbank repariert.
- **Dietriche:** öffnen verschlossene Türen und Truhen automatisch, aus Metallschrott.
- **Landschaftsbau:** In der Basis mit dem Bauhammer bleibt alles. Außerhalb (Spitzhacke, Sprengstoff) setzt sich das Gelände **nach einiger Zeit zurück**.
- **Basis:** Der Flammenaltar gründet sie und zeigt den Baubereich. Der Bereich wächst mit der Flamme.

**Bewohner, Tiere, Pflanzen**
- **Überlebende** befreit man aus Krypten mit dem Beschwörungsstab. Sie schalten Handwerk frei. Sie brauchen Nahrung und ein **geschütztes Bett** (Dach und genug Wände), um glücklich zu sein. Glückliche Bewohner sind für Flammen-Aufwertungen nötig.
- **Tiere zähmen:** mit passendem Futterköder, schleichend nähern, Köder in Sichtweite werfen, beim Fressen näher, streicheln. Nach mehreren Malen trägt man das Tier nach Hause. Es braucht Schlafplatz, Futter und Schutz vor Raubtieren. Zwei glückliche Tiere und ein zusätzliches Bett ergeben Nachwuchs. → Passt direkt zu Ash Stall und Gehege.
- **Gießkanne:** zeigt an Setzlingen das Wachstumsstadium (die Höchststufe ist einstellbar, z. B. damit Bäume klein bleiben), den passenden Boden (dort wächst es schneller) und den Wasserbedarf.
- **Angeln:** Biss abwarten, schnell anschlagen, mit Links/Rechts gegen die Fischbewegung die Fisch-Ausdauer leeren, einholen, bevor die Schnur reißt.

**Bewegung**
- **Gleiter:** wird aus Miasma-Holz hergestellt, das von toten Bäumen im Nebel kommt. Leertaste in der Luft, verbraucht Ausdauer.
- **Greifhaken:** an Ankerpunkten, verbraucht Ausdauer. Rezept an der Werkbank: 4 Metallschrott, 7 Garn, 10 Miasma-Sporen.
- **Kletterwände:** nur Wände mit Eisengitter, Klettern kostet Ausdauer, bei 0 fällt man.

**Bedienung (Vorlagen für Ash-Menüs)**
- **Rezeptansicht:** Jede fehlende Zutat zeigt, **wo man sie findet** (z. B. „Brut-Gegner, Hochweiden-Miasma“). Rezepte lassen sich anpinnen. Bekannte Werkstätten lassen sich im Tagebuch aus der Ferne ansehen.
- **Quests:** verfolgte Quest oben, Haupt- und Nebenquests, Belohnung mit Gegenstand und Erfahrung, Schwierigkeit, Ort, „Auf Karte anzeigen“, Schalter „Wichtige Quests automatisch verfolgen“.
- **Karte:** Pergament mit Nebel, Legende „Menschen & Orte“, Marker-Filter. Links stehen Flammenstufe, aktive Altäre (0/2), Überlebende (0/11) und platzierte Wasserquellen (0/1). Dazu Schnellreise zum letzten Altar, Wegpunkt setzen und finden, Zoomen.

### 9. Pausenmenü, Schwierigkeit und Einstellungen (dritte Runde, 15.11.)
**Pausenmenü (offline hält das Spiel an):** Zurück zum Spiel, Einstellungen, Schwierigkeitsgrad, Controller-Belegung, HUD ausblenden; dann Neuigkeiten, Fehler melden, Feedback, Discord, Add-Ons, Twitch Drops; zum Schluss Hauptmenü und Desktop.

**Schwierigkeit:** vier Reiter, eine Voreinstellung (hier „Hart“). Sie lässt sich nur vor dem Start einer Sitzung ändern, in der Weltliste über „Bearbeiten“. Rechts erklärt ein Feld jede Einstellung.
- **Gegner:** feindlicher Schaden 125 %, Boss-Schaden 100 %, feindliche Gesundheit 100 %, Boss-Leben 150 %, feindliche Ausdauer 100 %, Wahrnehmungsreichweite 100 %, friedliche Feinde aus, gleichzeitige Angriffe „Standard“, Angriffsfrequenz 150 %, Menge der Feinde „Mehr“.
- **Spieler:** Gesundheit, Mana, Ausdauer, Frostbeständigkeit je 100 %, Tauchzeit 90 %, **Bergbau-Erfahrung 50 %, Quest- und Erkundungs-Erfahrung 100 %, Kampf-Erfahrung 50 %**. Erfahrung kommt also aus drei getrennt regelbaren Quellen, auch aus dem Abbauen. → Für Ash: dieselben drei Regler, falls Berufe doch Spieler-Erfahrung geben sollen.
- **Überleben:** Hungermodus (Verhungern) aus, Zeit bis zum Verhungern 10 min, Zeit im Miasma 100 %, Flammenstufe zur Miasma-Entfernung 11, Beuteverlust beim Tod „Standard“, **Tag 30 min, Nacht 12 min**, Nahrungs-Buffs 90 %, Waffenhaltbarkeit an, raues Wetter „Normal“, Gleiter-Turbulenzen an, Folgen eines Zähmungs-Rückschlags „einen Teil des Fortschritts verlieren“, Angel-Schwierigkeit und Fluch-Chance „Standard“.
- **Ressourcen:** Tempo der Produktionsstätten, Pflanzenwachstum, Kosten für Waffen-Aufwertungen, Bergbau-Schaden, Beutemenge je 100 %, Ausbeute beim Zerlegen von Aufwertungen 50 %.

**Einstellungen:** Reiter Anzeige, Sound, Spiel, Tastatur & Maus, Controller, Barrierefreiheit, Rechtliches.
- **Anzeige:** Das Menü belegt nur die linke Hälfte, rechts sieht man das Spiel und damit die Wirkung sofort. Fenstermodus, Auflösung, 3D-Renderauflösung, V-Sync, Schärfe, Bloom, Helligkeit; Qualität mit Voreinstellung, Anti-Aliasing (DLSS), Texturen, Schatten, Kontaktschatten, Punktlicht-Schatten, indirekte Beleuchtung.
- **Spiel:** Sprache und Vertonungssprache getrennt, Kameraabstand, Sichtfeld (65), Aufladetempo für Aufwind, verstreute Beute automatisch aufheben, Gegenstände zuerst in den Rucksack, Notizen automatisch abspielen oder stoppen (in Kämpfen); Aktionsleiste: Verhalten der Tastenkürzel bei Verbrauchsgütern („verwenden“) und anderen („auswählen“); Kampf: Schadenszahlen, Schadenstexte, Zielerfassung beim Sprinten, Zielerfassung nach Tötung beenden, Freizielen mit Zauberstab; Aussehen: Helm und Handschuhe verstecken.
- **Barrierefreiheit:** Textgröße, Stärke der Frost- und der Wenig-Leben-Vignette, Seltenheits-Symbole, **Spinnen verstecken**; Kamera: Bewegung bei Untätigkeit, dynamische Bewegungen reduzieren, Trägheit verringern, automatische Drehung (Maus und Controller getrennt), Kampfkamera-Hilfe, Stärke des Bildschirmschüttelns.
→ Für Ash: Vorlage für Einstellungen und Welt-Regeln. „Spinnen verstecken“, die Schüttel-Stärke und die getrennte Vertonungssprache sind günstig und passen zu „wenig UI, filmisch“.

## Fehler
- Tastatureingaben der Bildschirmsteuerung kommen im Spiel nicht an, auch nicht als Hardware-Codes. Mausklicks und Ziehen gehen. S7even hat den Baum selbst geöffnet.
- Das Mausrad zum Zoomen wirkt nicht. Ziehen verschiebt die Ansicht.
- Die Lupe der Bildschirmsteuerung lieferte im Spiel nur graue Bilder, normale Bildschirmfotos gingen.

## Offen
- Punkte je Stufe und die Bedeutung von „0 / X“: nur mit einer Figur prüfbar, die Punkte hat (oder mit dem Stufenaufstieg einer Figur).
- Erfahrungsbedarf ab Stufe 3.
- Zehn Knoten aus den Daten wurden im Spiel nicht eindeutig gefunden (Liste in Abschnitt 1).
