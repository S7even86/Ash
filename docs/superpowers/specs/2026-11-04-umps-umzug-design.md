# Entwurf: Umzug von Ash auf UMPS

Datum: 2026-11-04 · Bezug: [Entscheidung 0011](../../decisions/0011-umps-als-grundlage.md), [0009](../../decisions/0009-esrpg-abbau.md) (ESRPG-Abbau als Vorbild), [0010](../../decisions/0010-arbeitsweise-kapitel.md) (Arbeitsweise)

## Ziel
Ash läuft auf UMPS. Aus dem alten Projekt kommen House Forge, die Stationen, die Kleidung am MetaHuman und das Aussehen der Fenster mit. Mit wenig Arbeit sollen wir möglichst schnell wieder auf dem Stand sein, den die Tester kennen. Danach gehört UMPS Schritt für Schritt ganz uns.

## Vorgaben von S7even
- **Wenige Baustellen.** Vorher gut überlegen, was wann gebaut, geändert oder hinzugefügt wird. Nicht wieder viele halbe Sachen gleichzeitig wie jetzt.
- **Wenig Arbeit, viel Nutzen.** Was UMPS gut genug kann, bleibt. Neu gebaut wird nur, was fehlt.
- **Bauen mit einzelnen Teilen wie in Ash.** Kein Baumenü. Jedes Hausteil ist ein Gegenstand, wird an der Werkbank hergestellt und mit House Forge gesetzt.
- **Ash-Aussehen statt UMPS-Oberfläche.**
- **Unabhängig werden**, wie bei ESRPG: Am Ende soll nichts mehr im Projekt sein, das nicht uns gehört.
- **Erst umbauen, dann löschen.** Was auf den ersten Blick nicht passt, kann mit einem Umbau trotzdem nützen.
- **Die Tester kennen den Stand vom 03.11. abends.** Wir wollen wissen, wann wir wieder dort sind.

## Lösung

### Grundsätze für die Kapitel
1. **Immer nur ein Kapitel**, und es wird ganz fertig: gebaut, auf der Testkarte, im Handtest abgenommen. Erst dann kommt das nächste (wie in Entscheidung 0010).
2. **Reihenfolge nach Abhängigkeit.** Zuerst kommt, worauf alles andere steht: Gegenstände und Inventar. Danach die Teile, die daran hängen.
3. **Daten per Skript, nicht von Hand.** Gegenstände, Rezepte und Hausteile stehen schon in `Tools/ash_tables/*.csv`. Sie werden in die UMPS-Datenformen umgeschrieben und nicht neu eingetippt.
4. **Jedes Kapitel endet spielbar.** Im Koop mit zwei Fenstern geprüft und mit einem Platz auf der neuen Testkarte.
5. **Umbauen, bevor gelöscht wird.** Jedes UMPS-Teil bekommt einmal ein Urteil (behalten, umbauen, raus), danach wird nur noch gelöscht.

### Kapitel-Folge
| Nr. | Kapitel | Inhalt | Schätzung |
|---|---|---|---|
| U1 | Probe | Kopie von UMPS als eigenes Projekt, Updates eingefroren. Ein Hausteil als UMPS-Gegenstand: herstellen, in die Schnellleiste, mit House Forge setzen, abreißen, speichern, alles bei beiden Spielern. **Entscheidet den Wechsel.** | 2–3 Tage |
| U2 | Aufräumen und übernehmen | Urteil für jedes UMPS-Teil (Liste unten). „Raus“ wird gelöscht, darunter Baumenü, UMPS-Bauteile und Demo-Karten. Der Kern zieht in Ash-Ordner mit Ash-Namen. Neue Testkarte als Gerüst. | 2–3 Tage |
| U3a | Gegenstände | Rohstoffe von Ash und UMPS zusammenlegen (Ash-Namen gelten), 435 erreichbare Gegenstände als UMPS-Gegenstände, Stationen mit Rezepten, Startausrüstung. Kleidung nur im Inventar. [Plan](../plans/2026-11-05-u3-umrechnung.md) (S7even 04.11.: U3 geteilt) | 2–3 Tage |
| U3b | Bauen | 123 Hausteile, Aufwerten, Rückgabe beim Abriss, Fahne, Schlafrolle, Kisten, Zäune, Fackeln; Ash-Sonderformen zuletzt. | 3–4 Tage |
| U4 | Fenster im Ash-Aussehen | Inventar, Herstellen, Schnellleiste, Kiste, Anzeige am Bildschirmrand. Ash-Aufbau und Ash-Stil, angebunden an die UMPS-Daten. Danach fliegen die UMPS-Fenster raus. | 3–5 Tage |
| U5 | Figur | MetaHuman, Charakter-Erstellung, Kleidung wechselt im Spiel sichtbar, auch im Koop. | 2–4 Tage |
| U6 | Ash-Eigenes und Gleichstand | Was Ash hat und UMPS nicht: Holzsorten beim Fällen, Sammelpflanzen, Feinschliff der Waffen nach Urteil, Ställe nach UMPS-Züchten. Aus U3 zurück: Verderben, Rezepte lernen über Baupläne, Stationsstufen, weitere Pfeilarten. Die Testkarte ist vollständig. **Neuer Tester-Build.** | 3–4 Tage |

**Gesamt: etwa 16–24 Arbeitstage, also 3–5 Wochen.** Zum Vergleich: Ash hat seit dem 27.09. an 39 Arbeitstagen den heutigen Stand erreicht. Allein Bauen und Fenster haben je rund 29 Tage gebraucht. Der Umzug geht schneller, weil Pläne, Modelle, Tabellen und Entscheidungen schon da sind. Die Schätzung ist grob. Nach U1 messen wir nach: Dauert U1 länger als 5 Tage, verlängern wir die Schätzung entsprechend.

**Tester:** Sie spielen bis U6 den Build vom 03.11. weiter. Einen neuen Build gibt es erst beim Gleichstand, damit sie nichts verlieren. Wenn sie früher Bewegung und Kampf von UMPS ausprobieren sollen, geht nach U2 ein eigener Probe-Build, ausdrücklich als Vorschau.

**Baustopp im alten Ash:** Ab sofort nur noch Fehler, die den Testern im Weg sind. Keine neuen Funktionen.

### Erste Ideen zum Umbau von UMPS-Teilen (Urteil in U2)
| UMPS-Teil | Möglicher Umbau für Ash |
|---|---|
| Drohne | Rabe oder Falke als Späher |
| Fahrzeuge, Aufsitzen (`BPC_MountVehicleComponent`) | Pferd oder Handkarren |
| Begleiter (`BPC_CompanionComponent`) | Hund |
| Veredeln (`BPC_ItemRefinery`) | Schmelzofen, Gerberei, Mühlstein |
| Brennstoff (`BPC_BasicFuelSystem`) | Lagerfeuer, Ofen, Fackel |
| Schloss knacken, Zahlenschloss | Schlösser an Truhen und Türen |
| Körperteil-Schaden (`BPC_CharacterLimbSystem`) | Verletzungen, Haltung „verletzt“ |
| Fertigkeitsbaum, Erfahrung | die drei Hauptfertigkeiten von Ash |
| Missionen, Dialoge, Laden | Questkette, Dorf-Händler (Pakete 12) |
| Granate | Brandtopf oder Öltopf zum Werfen |
| Schusswaffen (`BPC_ShootingHandler`) | Grundlage für eine Armbrust, sonst raus |
| Chat, Gruppe | Koop-Chat |
| Karte, Mini-Karte | nur die große Karte, wenig Bildschirmanzeige |
| Strom, Generator, Airdrop | eher raus |
| Wetter-System | raus, Ultra Dynamic Sky ist geplant |

## Was nicht dazugehört
- Neue Funktionen, die Ash heute nicht hat. Sie kommen nach dem Gleichstand als normale Kapitel aus der ROADMAP.
- Der Stall aus Ash, er wird durch UMPS-Züchten ersetzt.
- Das Tal, das Wetter und die Politur, sie bleiben am Schluss.

## Offene Fragen
1. Reicht der Nahkampf von UMPS, oder ziehen Schwert-Kombos und Kamerastoß aus Ash mit um? Urteil nach einem Vergleich in U2.
2. Bewegung: Nutzt UMPS Motion Matching wie GASP in Ash, oder ist das ein Rückschritt? Prüfen in U1.
3. Ist der Stall nach UMPS-Art gut genug, oder bekommt er in U6 die Ash-Regeln (Fläche bestimmt die Tierzahl, Trog nur fürs eigene Gehege)?
4. Wo liegt das neue Projekt, und wie heißt es? Ort H: ist entschieden (04.11.), Ordner `H:\ASH`, Projektdatei `Ash.uproject` (S7even 04.11.).
