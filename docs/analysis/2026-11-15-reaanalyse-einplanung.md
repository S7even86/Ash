# Ideen aus der ReaAnalyse: wo sie eingebaut werden

Stand 15.11.2026. Grundlage: [Analyse](2026-11-14-reaanalyse-enshrouded-crimson-desert.md) des Ordners `G:\ReaAnalyse` (Enshrouded-Fertigkeiten, Ausrüstungs-Eigenschaften, Spielstand und Menü; Crimson-Desert-Kampf). Auftrag S7even 15.11.: alles Brauchbare festhalten und einplanen, entweder direkt in ein Kapitel oder als „genauer ansehen“.

**Regel für die Bau-Chats:** Jeder Punkt wird erst in seinem Kapitel gebaut (Regel 0010). Der Chat dieses Kapitels liest diese Liste beim Start und nimmt die Punkte mit, die „direkt einbauen“ sind. Punkte „genauer ansehen“ bekommen dort zuerst eine kurze Prüfung und eine Frage an S7even.

**1:1 aus den Daten (15.11.):** [Plan 1:1-Übernahme der Enshrouded-Daten](../superpowers/plans/2026-11-15-enshrouded-daten-uebernehmen.md) – Prozentwerte, Rang-Aufbau, Regel-Vertrag, Zusammenrechnen und Attribut-Namen; Zuordnung von 33 Enshrouded-Knoten zu Ash-Knoten.

## Direkt einbauen

| Nr | Idee | Kapitel | So |
|---|---|---|---|
| 1 | **Berufe durch Tun, Spielerstufe mit Fähigkeitspunkten** | S4 Fertigkeiten | [Entwurf](../superpowers/specs/2026-11-15-fertigkeiten-mischmodell-design.md), vier Fragen unter „Fragen für morgens“ |
| 2 | **Werkzeugschaden je Stoff** (Holz, Stein, Metall) | Kämpfen: Schaden an einer Stelle | Spalten in `ash_schaden.csv` je Werkzeug; Bäume und Felsen fragen den passenden Wert ab |
| 3 | **Anfälligkeit des Ziels je Schadensart** (Schnitt, Wucht, Stich, Feuer, Gift) | Schaden an einer Stelle | Faktor je Gegner und Tier, Grundwert 1,0; Waffen tragen ihre Schadensart |
| 4 | **Rüstungs-Durchschlag** | Schaden an einer Stelle | ein Anteil, der immer durchgeht; löst „mit Rüstung unverwundbar“ |
| 5 | **Gegner mit Gruppe und Stufe** | Schaden an einer Stelle | Spalten `gruppe` (Bandit, Wildtier, Untot) und `stufe` in `ash_schaden.csv`; danach richten sich Tötungs-Erfahrung (Nr. 1) und „Schaden gegen Gruppe“ (Nr. 15) |
| 6 | **Todesursache** | Schaden an einer Stelle (Schadensweg gibt sie mit), genutzt in S2 und bei Tod/Grab | Enum `E_AshTodesursache` (Gegner, Sturz, Ertrinken, Kälte, Hunger/Durst, Feuer, Gift, Sonstiges); Grab zeigt sie; Fallschaden-Abschalten per Ereignis wird ein Sonderfall |
| 7 | **Ereignisse für Vorteile:** bei Treffer, bei Tötung, bei Parade, bei perfektem Ausweichen | Kämpfen: Block und Parade ohne Schild | Event Dispatcher im Kampf-Baustein; perfekte Parade und perfektes Ausweichen sind eigene Ereignisse. Daran hängen Hit-Stop, Kamerastoß und später die Fähigkeiten aus Nr. 1 |
| 8 | **Regenerations-Pause nach Treffer** (Leben, Ausdauer) | Kämpfen: Taumeln mit Kamerastoß | ein Sekundenwert je Wert in `ash_schaden.csv`, Bereich `spieler` |
| 9 | **Ausdauerverbrauch je Tätigkeit** (Sprinten, Klettern, Schwimmen) | S2 Zustände, S3 Klettern | eigener Wert je Tätigkeit statt eines gemeinsamen; die Fähigkeit „Langer Atem“ aus Nr. 1 greift hier |
| 10 | **„Ausgeruht“ nach dem Schlafen** | S2 Zustände (Müdigkeit) | Bett gibt einen Zustand mit Dauer; Wert in der Zustands-Tabelle |
| 11 | **Kartennebel und gelernte Rezepte reisen mit dem Charakter** | Tiefe: Baupläne und gelernte Rezepte; P1.9 Karte | als ID-Listen in der Charakter-Datei, nicht in der Welt (passt zur Reise-Grenze „Können reist mit“) |
| 12 | **Rezepte ab Berufsstufe** | Tiefe: Baupläne und gelernte Rezepte | Spalte `RecipeLevel` an den UMPS-Rezepten, wie 08.10.; hängt an den Berufen aus Nr. 1 |

## Genauer ansehen

| Nr | Idee | Wann | Was zu klären ist |
|---|---|---|---|
| 13 | **Nässe als Zustand** (kälter, leichter kritisch zu treffen) | S2 Zustände, spätestens S8 Wetter | Woher kommt Nässe vor dem neuen Wetter (Wasser, Regen von Ultra Dynamic Sky)? Lohnt die Krit-Wirkung, solange es kaum Krit gibt? |
| 14 | **Krit in zwei Werten** (Chance, Multiplikator) und Krit je Kampfart | Schaden an einer Stelle | steht schon als Vorschlag in §5 des Schaden-Entwurfs; offen ist, ob Ash überhaupt Krit will (wenig UI, keine Zahlen) |
| 15 | **Ausrüstungs-Eigenschaften** auf „gut“ und „meisterhaft“ (Haltbarkeit bei Tötung, Ausdauer bei Kopftreffer, Schaden gegen Wildtiere, Rüstung gegen Schnitt, Regeneration …) | P1.5 Ausrüstung in der Tiefe | wie viele Eigenschaften, zufällig oder gewählt, wie sie im Fenster ohne viel UI erscheinen; Tabelle `ash_eigenschaften.csv` |
| 16 | **Wiederbeleben im Koop** (Verzögerung, Heilprozent) | S2 oder S9 Freundes-Test | UMPS hat einen „Knocked“-Zustand in `Handled Damage`. Prüfen, was er kann; die Fähigkeit „Feldarzt“ (Nr. 1) braucht ihn |
| 17 | **Beute-Chance als Stärkung** | P1.4 Ruf oder P1.5 | Ob Ash Beute-Boni überhaupt will; erst mit Ausrüstung in der Tiefe |
| 18 | **Gewicht und Traglast** | Tiefe nach M1 | UMPS hat `Update Weight`; prüfen, ob es greift und ob Ash Traglast will |
| 19 | **Effekt-Bausteine** (182 Knotenarten aus Enshrouded) | bei Nr. 7 | nur als Prüfliste: Fehlt Ash ein Ereignis oder ein Filter? |

## Schon gebaut (13.11., nichts mehr zu tun)

Die Spielstand- und Menü-Ideen aus Enshrouded hat der Planer-Chat am 13.11. umgesetzt (STAND, „Enshrouded-Punkte“): Kopf-Datei je Welt und Charakter für schnelle Listen, Speicher-Sperre beim Beenden, sicheres Speichern über einen Neben-Slot, Meldung bei falscher Spielversion, Höchstzahl 10 Welten und 5 Charaktere, Sichtbarkeit je Welt, Startbild vor dem Hauptmenü. Dazu aus dem Speicher-Umbau: Charakter getrennt von der Welt, 10 Sicherungen im Wechsel.

## Nicht übernommen

Enshrouded-Inhalte (Namen, Zahlen, Klassen), Zahlen je Eigenschafts-Stufe (nicht sauber lesbar), Punktebaum mit Zurücknehmen, Impact-Bytecode und alle Datei- und Archivformate, Prüfsumme im Spielstand (S7even 10.11. dagegen), Crimson-Desert-Formel und Technikteil.
