# Analyse des Ordners G:\ReaAnalyse – was davon taugt für Ash

Stand 14.11.2026. Gelesen: alle vier Berichte, beide READMEs und Formatbeschreibungen, Beispiel- und Namensdaten, Kopf der Code-Dateien. Nicht einzeln gelesen: die großen Rohdaten-JSONs (`perks_all.json`, `records.json` …), die `.obj`/`.exe` und `enshrouded-analysis-snapshot.rea` (REA-Sitzungsabzug, nur für REA lesbar). Sie sind Zwischenstufen der Berichte und bringen keine neuen Ideen.

**Entscheidung zum Ablageort:** `<ORDNER>` war nicht ausgefüllt. Die Datei liegt im untersuchten Ordner, weil sie zu dessen Inhalt gehört und nicht ins Ash-Repo muss.

---

## 1. Was drin ist

Vier Pakete zu zwei fremden Spielen:

| Paket | Spiel | Woher die Daten kommen |
|---|---|---|
| `ENSHROUDED_SKILLSYSTEM_DOKU.md` + `skillsystem-skeleton/` | Enshrouded | aus dem Ressourcen-Paket des Spiels gelesen |
| `ENSHROUDED_IMPACT_GRAPH_ANALYSE.md` | Enshrouded | dasselbe Paket, „Programme“ hinter den Fertigkeiten |
| `ENSHROUDED_PREGAME_DOKU.md` + `pregame-skeleton/` | Enshrouded | exe (Ghidra), Log, eigene Spielstände |
| `rea-analyse/spezifikation.md` | Crimson Desert | exe zerlegt (Neufassung vom 14.11.) |

Die beiden `*-skeleton`-Ordner sind eigenständige C++17-Nachbauten mit Tests. Ash ist reines Blueprint-Projekt (kein `Source`-Ordner), der Code lässt sich also nicht übernehmen. Er taugt nur als Regelvorlage.

### 1.1 Fertigkeiten (Enshrouded)

- **Vier Klassen** (Krieger, Waldläufer, Magier, Allgemein), 93 Knoten, 130 Ränge. Die meisten Knoten haben nur einen Rang, wenige zwei oder drei.
- **Jeder Rang ist ein eigener Datensatz** („Perk“), kein Knoten mit Rang-Liste. Ein Rang trägt eine Liste von Effekten: Zahl oder Verweis, Ziel-Attribut und Anzeigeformat (Prozent oder absolut).
- **Größenordnung der Werte:** Prozent-Boni meist 3–18 %, absolute Boni meist +1 bis +35, Ausreißer +50 und +100.
- **Allgemeine Knoten fürs Überleben:** Holzfällen, Bergbau, Bauen, Angeln, ausgeruht, Wiederbeleben. Kampfknoten: Rückenangriff, Schleichangriff, Parade, Krit, Schaden gegen Gegnertypen.
- **Wo der Baum steht, fehlt in den Daten:** Lage, Kanten, Punktkosten und XP-Kurve sind nicht im Paket. Auch die Texte fehlen, es gibt nur Kennungen.
- **Regel-Engine im Nachbau:** investieren, zurücknehmen (verboten, solange ein abhängiger Knoten Punkte hat), alles zurücksetzen. Dazu die Summe aller Effekte je Attribut, getrennt nach Prozent und absolut.

### 1.2 Werte-Universum (Enshrouded, `value_names.json`)

251 Attributnamen. Das ist für Ash der wertvollste Einzelfund, weil er zeigt, *welche* Stellschrauben ein Survival-RPG dieser Art führt:

- **Krit:** Grundchance, Zuschlag je Nahkampf/Fernkampf/Magie, Krit-Schaden, **Krit-Bonus gegen nasse Ziele**
- **Schaden:** Multiplikator je Schadensart (Schnitt, Wucht, Stich, Feuer, Eis, Blitz …), Zuschlag je Waffenart (Einhand, Zweihand, Bogen, Dolch, Stab …), gegen Gegnerart (Flieger, Fernkämpfer, Nahkämpfer, Magier, je Volk), Rückenangriff, Schleichangriff, „gnadenlos“, Schwachstellen-Schuss
- **Verteidigung:** Rüstung physisch/magisch, Durchschlag, **Anfälligkeit des Ziels je Schadensart**, Block, Parade-Können
- **Werkzeug:** Schaden gegen Holz, Stein, Metall
- **Ausdauer:** Verbrauch getrennt nach Klettern, Gleiten, Sprinten, Tauchen; Regeneration mit Verzögerung und Anlaufkurve
- **Leben/Mana:** Maximum, Regeneration, **Pause nach einem Treffer, bevor die Regeneration einsetzt**
- **Zustände:** Dauer „ausgeruht“, Nässe-Dauer, Kälte-Widerstand, Sauerstoff
- **Koop:** Verzögerung und Heilprozent beim Wiederbeleben

### 1.3 Effekt-Laufzeit (Enshrouded, Impact-Graph)

Hinter den Fertigkeiten stehen kleine Programme: ein Datenfluss-Graph mit Knoten wie „Attribut ändern“, „für jeden Treffer“, „Fraktion filtern“, „Objekt erzeugen“. Er ist in eigenen Bytecode übersetzt. Für Ash zählt nur der Gedanke: **Effekte hängen an Ereignissen** (bei Treffer, bei Tötung, bei Parade, bei erlittenem Schaden). Namen wie „bei Parade Mana“ und „Leben saugen bei Schaden“ zeigen das.

### 1.4 Menü, Spielstand, Sitzung (Enshrouded)

- **Menüfolge:** Startbildschirm → Hauptmenü → Charakterwahl ⇄ Charakter erstellen → Weltwahl → Sitzung einstellen → Laden.
- **Speicherorte:** 5 Charakter-Plätze, 10 Welt-Plätze. Kartennebel und Wissen (Rezepte, Tagebuch) liegen beim **Charakter**, nicht bei der Welt.
- **Schnelle Weltliste:** Jede Weltdatei beginnt mit einem kleinen, unkomprimierten Kopf (Name, Zeit, Revision, rund 100 Byte). Das Menü liest nur diesen Kopf, nie die ganze Welt.
- **Spielstand-Format:** Container mit Teilen, je Teil Typ, Schema-Version, Kompression und Prüfwert.
- **Sperre:** Das Menü wartet, solange noch ein Speichervorgang Plätze hält („Enter Pregame is blocked“).
- **Sitzung in drei unabhängigen Achsen:** wer hostet, wer beitreten darf (aus/Einladung/Freunde/öffentlich), Einstellung „jedes Mal fragen“. Allein spielen ist ein Host ohne Netz; auch dann verbindet sich ein lokaler Client.
- **Fingerabdruck der Sitzungs-Einstellungen** als Prüfsumme (FNV-1a 64): gleiche Einstellungen ergeben gleichen Wert.

### 1.5 Kampf und Schaden (Crimson Desert, Neufassung 14.11.)

Der Großteil stand schon im Bericht vom 12.11. und ist als 16 Bauprinzipien in `docs/reference/fremde-spiele-analyse.md` §3.2a übernommen. **Neu** in dieser Fassung:

- **Todesursachen als eigene Liste:** Fall, Ertrinken, Lava, Sumpf, Erfrieren, Feuer, Blitz, Treffer durch Gegenstand, Schaden über Zeit, Sofort-Tod, Zwischensequenz, Selbsttötung.
- **Perfekte Parade und perfektes Ausweichen** sind eigene Ereignis-Kategorien, keine bloße Animation.
- **Beute-Chance als Stärkungs-Art:** Effekte können Drop-Rate und Beute zur Laufzeit ändern.
- **Gewicht/Traglast** wird im Code wirklich verwendet.
- Technikteil (Archivformat, Verschlüsselung, Wwise/Havok, Registrar-Codes): ohne Nutzen für Ash.

---

## 2. Was für Ash brauchbar ist, und wie man es einbaut

Nach Nutzen sortiert. Bei jedem Punkt steht das Kapitel, in das er gehört, damit nichts außer der Reihe gebaut wird (Regel 0010).

### 2.1 Fertigkeiten: Rang als eigene Datenzeile (Kapitel S4 „Fertigkeiten durch Nutzung“)

S4 sieht vor, dass Nahkampf, Fernkampf, Überleben und Handwerk beim Tun steigen, mit je zwei bis drei Vorteilen. Das Datenmodell von Enshrouded passt dazu, die Punktevergabe nicht.

- **Tabelle** `Tools/ash_tables/ash_fertigkeiten.csv` → DataTable `DT_AshVorteile`. Eine Zeile je Rang: `Zeile` (z. B. `Ueberleben_Holz_2`), `Fertigkeit`, `Rang`, `NoetigeStufe` (Stufe der Fertigkeit, ab der der Rang frei wird), `Attribut`, `Rechnung` (Plus oder Mal), `Wert`, `Format` (Prozent/absolut), Text-Schlüssel EN.
- **Freischalten durch Nutzung statt Punkten:** Erreicht die Fertigkeit `NoetigeStufe`, wird der Rang aktiv. Zurücknehmen und „abhängige Knoten“ entfallen damit; die Regel-Engine des Nachbaus ist für S4 zu groß.
- **Summieren an einer Stelle:** Eine Funktion im Werte-Baustein des Spielers bildet je Attribut die Summe aller aktiven Ränge (Plus-Werte addieren, Mal-Werte als `1 + Summe`). Waffen, Werkzeuge und Zustände fragen nur diese Summe ab.
- **Nur einen Wert speichern:** Enshrouded führt Maschinenwert (0,18) und Anzeigewert (18) doppelt. In Ash nur den Maschinenwert speichern und die Anzeige daraus rechnen. Eine Quelle, kein Abgleich nötig.
- **Werte-Rahmen:** ein Vorteil etwa +5 bis +15 %. Das deckt sich mit Enshrouded und hält die Balance-Tabelle aus Kapitel 8 stabil.
- **Prüfen vor dem Bau:** UMPS bringt `BPC_SkillTreeComponent` mit drei Zweigen und Punkten mit. S4 sollte dessen Speicherfeld (freigeschaltete Fertigkeiten) weiterverwenden und nur die Vergabe auf „durch Nutzung“ umstellen. Keinen zweiten Baum daneben bauen.

### 2.2 Attribut-Liste als Prüfliste (Kapitel 8 „Schaden an einer Stelle“)

Die 251 Namen aus 1.2 nicht übernehmen, aber `ash_schaden.csv` gegen sie abhaken. Für Ash neu und passend:

- **Werkzeugschaden je Stoff** (Holz/Stein/Metall) als eigener Wert. Passt zu den Ash-Holzgruppen und zum Material-Bonus (§3.2a Punkt 6).
- **Anfälligkeit des Ziels je Schadensart** (Schnitt/Wucht/Stich): Der Wolf ist anfällig für Stich, das Skelett für Wucht. Eine Spalte je Gegner in `ash_schaden.csv`, Faktor 1,0 als Grundwert.
- **Rüstungs-Durchschlag:** Ein Teil des Schadens geht immer durch. Das löst den bekannten Widerspruch „Banditen ohne Rüstung zu hart, mit Rüstung unverwundbar“.
- **Regenerations-Pause nach Treffer** für Leben und Ausdauer (Sekunden-Wert). Billig, spürbar und Kampfgefühl ohne UI.
- **Ausdauer-Verbrauch je Tätigkeit** getrennt (Sprinten, Klettern, Schwimmen). Gehört in S2 „Zustände“ und S3 „Klettern“.
- **Nässe als Zustand mit Folge:** nass = kälter (S2) und leichter kritisch zu treffen. Ein Wert, zwei Wirkungen, passt zum glaubwürdigen Weltstil.

### 2.3 Ereignisse für Vorteile (Kapitel „Block und Parade“, danach S4)

Im Kampf-Baustein des Spielers drei bis vier Event Dispatcher: `BeiTreffer`, `BeiToetung`, `BeiParade`, `BeiPerfektemAusweichen`. Effekte wie „Parade gibt Ausdauer zurück“ hängen sich daran und brauchen keinen Eingriff in die Kampflogik. **Perfekte Parade und perfektes Ausweichen** bekommen ein eigenes Ereignis (Crimson Desert, 1.5). Daran hängen auch Hit-Stop und Kamerastoß aus dem Kampfgefühl-Plan. Den Bytecode-Graph von Enshrouded nicht nachbauen: In Ash *ist* der Blueprint der Graph.

### 2.4 Todesursache (vorhandenes Tod/Grab, Kapitel S2)

Enum `E_AshTodesursache` (Gegner, Sturz, Ertrinken, Kälte, Hunger/Durst, Feuer, Gift/Blutung, Sonstiges). Der Schadensweg gibt es mit, der Tod speichert es am Grab. Nutzen: Grab-Text („Erfroren“), Fehlersuche im Koop, und das Abschalten von Fallschaden per Ereignis (§3.2a Punkt 16) wird damit ein Sonderfall derselben Liste. Aufwand klein, nichts sonst ändert sich.

### 2.5 Speichern und Menü (Ash hat das meiste schon)

> **Nachtrag 15.11.:** Auch die neuen Punkte dieses Abschnitts (Kopf-Datei, Menü-Sperre, Versionsmeldung) hat der Planer-Chat schon am 13.11. gebaut (STAND, „Enshrouded-Punkte“). Einplanung aller Punkte: [Einplanung](2026-11-15-reaanalyse-einplanung.md).

Abgleich mit dem Speicher-Umbau (10./11.11.):

| Enshrouded | Ash | Folge |
|---|---|---|
| Charakter getrennt von Welt | gebaut | nichts |
| Charakterwahl vor Weltwahl | gebaut | nichts |
| 10 Sicherungen im Wechsel + Index | gebaut (`_B0`–`_B9`, benannte `_N`) | nichts |
| Wer darf beitreten | gebaut („Who may join“) | nichts |
| Allein = Host mit lokalem Client | entschieden (immer Listen-Server) | bestätigt die Wahl |
| „zuletzt gespielt“ fehlt dort | Ash hat `KZuletzt` | Ash ist hier besser |

Neu und lohnend:

- **Weltliste ohne Laden der ganzen Welt.** Prüfen, ob `WeltEinzelheiten` und die Weltliste die ganze `SAV_ServerData` laden. Wenn ja: pro Welt eine kleine Kopf-Datei `<Welt>_KOPF` (Name, Spielzeit, zuletzt gespielt, Reise-Stufe, letzte Sicherung, Version), geschrieben bei jedem Welt-Speichern. Das Menü liest nur diese. Wird wichtig, sobald Welten durch Bauten groß werden.
- **Menü-Sperre während des Speicherns.** Ash speichert asynchron mit 1 s Verzug. Ein Merker `SpeichernLaeuft` in der Spielinstanz, der „Zurück ins Hauptmenü“ und „Beenden“ bis zum Ende des Speicherns warten lässt. Schützt vor halben Dateien. Klein, gehört zum Handtest des Speicher-Umbaus.
- **Kartennebel und gelernte Rezepte reisen mit dem Charakter.** Entscheidung für später (P1.9 Karte, „Baupläne und gelernte Rezepte“): beides als ID-Liste in `SAV_AshCharacter` ablegen, nicht in der Welt. Das passt zur Reise-Grenze „Können reist mit“.
- **Versions-Fingerabdruck beim Beitritt** (Tester-Build, vor M2): Host und Gast bilden einen Wert aus Spielversion und Regel-Einstellungen. Weicht er ab, kommt die Meldung „Andere Spielversion“ statt merkwürdiger Fehler im Koop. Ein Hash-Knoten auf einen zusammengesetzten Text reicht.

### 2.6 Nachtrag 15.11.: Ausrüstungs-Eigenschaften (Kapitel P1.5 „Ausrüstung in der Tiefe“)

Von den 367 Perk-Objekten in `perks_all.json` gehören nur 129 zum Fertigkeitsbaum. Die übrigen **238 sind Eigenschaften auf Ausrüstung** (Waffe „Wpn“, Ring „Ring“), meist in sieben Stufen T1–T7:

- Leben, Mana oder Ausdauer saugen bei Treffer (fest oder in Prozent)
- Maximum und Regeneration von Leben, Mana, Ausdauer
- Krit-Chance und Krit-Schaden, auch gegen nasse Ziele; Rückenangriff, Schleichangriff, „gnadenlos“
- Schaden gegen eine Gegnergruppe (je Volk, Wildtiere, Skelette), nach Gegnerstufe gestaffelt
- Rüstung und Widerstand je Schadensart
- Auslöser: Gift bei Treffer, Vergeltung bei erlittenem Schaden, **Haltbarkeit zurück bei Tötung**, Ausdauer bei Kopftreffer, Bonus für Angriffe in der Luft

Für Ash: Die Qualitätsstufen „gut“ und „meisterhaft“ (Crafting Stufe 1) könnten je eine Eigenschaft aus einer kleinen Liste bekommen. Die Tabelle wäre `Tools/ash_tables/ash_eigenschaften.csv` (`eigenschaft,stufe,attribut,wert`), angewendet beim Herstellen. Vorschlag für den Anfang: Haltbarkeit bei Tötung, Ausdauer bei Kopftreffer, Schaden gegen Wildtiere, Rüstung gegen Schnitt, Regeneration. Das zahlt auch auf den Schmied- und Schneider-Beruf ein, deren Stufen die Chance auf „gut“ erhöhen.

**Nicht verwertbar:** Die Zahlen je Stufe. Der erste Anzeigewert springt zwischen den Stufen (Krit-Schaden T1–T7: 5, 6, 28, 16, 1, 1, 5), steht also nicht für den Haupteffekt. Für eine saubere Kurve müsste man jeden Effekt einzeln zuordnen. Das lohnt nicht, weil Ash eigene Zahlen braucht.

**Weitere Kleinigkeiten:**
- **Gegner mit Gruppe und Stufe** (Volk + T1–T7): In Ash in `ash_schaden.csv` als Spalten `gruppe` und `stufe`. Damit lassen sich „Schaden gegen Wildtiere“ und die Tötungs-Erfahrung (Entwurf S4) einfach staffeln.
- **Schadensarten-Liste** aus `damageModifier`: Schnitt, Wucht, Stich, Feuer, Eis, Blitz, Nebel, Gift, Heilung, **Holzschaden**, Explosion. Für Ash genügt vorerst Schnitt, Wucht, Stich, Feuer, Gift sowie Holz und Stein für Werkzeuge.
- **182 Effekt-Bausteine** (Attribut ändern, für jeden Treffer, Fraktion filtern, Objekt erzeugen …): höchstens als Prüfliste, wenn die Ereignisse aus 2.3 gebaut werden.

---

## 3. Unklar, zu vage oder für Ash nicht passend

**Nicht passend:**
- **Die C++-Nachbauten** (`pregame-skeleton`, `skillsystem-skeleton`): Ash hat kein C++. Nur die Regeln sind verwertbar, und die stehen oben.
- **Enshrouded-Inhalte selbst:** Knotennamen, genaue Zahlen und Klassen-Aufteilung nicht übernehmen. Das sind deren Spielinhalte, und Ash hat keine Klassen, sondern Fertigkeiten durch Nutzung. Übernommen wird nur Struktur und Größenordnung.
- **Punktebaum mit Voraussetzungen, Zurücknehmen und Respec:** widerspricht S4. Erst wieder ansehen, falls S7even später doch einen Baum will.
- **Impact-Graph, Bytecode, Opcodes, Record-Tabellen, FNV-Hashes, SV2C- und PAZ-Format, ChaCha-Verschlüsselung, Wwise/Havok/Kafka:** reines Werkzeugwissen über fremde Engines, ohne Bezug zu Unreal.
- **Prüfwert je Spielstand-Teil:** S7even hat am 10.11. entschieden, keine Prüfsumme zu bauen; die Sicherungen sind der Schutz. Bleibt so.
- **Startbildschirm vor dem Hauptmenü** („Press any key“): Für Ash ohne Nutzen, die Menüs sind ohnehin nur zum Klicken (Gedächtnis „Menüs nur Klicken“).
- **Einstellung „Sitzungsart jedes Mal fragen“:** Ash hat „Who may join“ je Welt. Eine zweite Stelle dafür wäre doppelt.

**Zu vage oder unbelegt:**
- **Krit-Formel von Crimson Desert:** im Bericht ausdrücklich nicht belegt. Laut Übergabe vom 12.11. nicht weiterverfolgen. Ash legt die Reihenfolge Block/Krit selbst fest (Frage für Kapitel 8).
- **Beute-Chance als Stärkung:** Die Idee ist klar, ein Ash-Kapitel dafür gibt es noch nicht (frühestens P1.4 Ruf oder P1.5 Ausrüstung). Vorerst geparkt.
- **Wo Enshrouded den Fertigkeits-Stand speichert:** Der Bericht hat ihn nicht gefunden. Für Ash egal, der Platz ist in `SAV_AshCharacter` schon da.
- **Skill-Baum-Lage und XP-Kurve von Enshrouded:** nicht in den Daten. Wer das Aussehen des Baums will, muss Bildschirmfotos nehmen. Für S4 nicht nötig.
- **`enshrouded-analysis-snapshot.rea`:** nicht geöffnet, weil es nur den REA-Zustand der Untersuchung enthält und keine Ideen.

---

## Kurz

Brauchbar sind drei Dinge: **Fertigkeits-Ränge als Datenzeilen mit Summe je Attribut** (für S4), **die Attribut-Liste als Prüfliste** für die Schadenstabelle (Werkzeug je Stoff, Anfälligkeit je Schadensart, Durchschlag, Regenerations-Pause, Nässe) und **Ereignisse für Parade, perfektes Ausweichen und Tod**. Beim Speichern ist Ash schon weiter als die Vorlage. Offen ist nur, ob die Weltliste die ganze Welt lädt, und die Sperre während des Speicherns. Alles andere ist fremde Engine-Technik ohne Nutzen für Unreal.

## Aus STAND übernommen (15.11.2026)

- **Ideen aus G:\ReaAnalyse (14./15.11., Enshrouded/Crimson Desert):** [Analyse](analysis/2026-11-14-reaanalyse-enshrouded-crimson-desert.md), **[Einplanung je Kapitel](analysis/2026-11-15-reaanalyse-einplanung.md)** (12 Punkte direkt einbauen, 7 genauer ansehen; die Spielstand-Punkte sind seit 13.11. gebaut). Für S4 (15.11.): Entwurf „Berufe durch Tun, Spielerstufe mit Fähigkeitspunkten“ ([Entwurf](superpowers/specs/2026-11-15-fertigkeiten-mischmodell-design.md)). Schaden-Entwurf §6 verweist auf die Punkte für „Schaden an einer Stelle“.
