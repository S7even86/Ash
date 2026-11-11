# Prüfung aller Tier-Pakete nach Animation, Optik, Vielfalt und KI

S7even 30.10.: Alle Pakete genau prüfen, von dort aus arbeiten wir uns hoch.
Grundlage: `Tools/archiv-altes-ash/tierpakete_pruefen.py` (Daten in `AshLager/Saved/tierpakete_pruefung.json`), 48 Vergleichsbilder von der Karte `L_Sichtung_18_Tiere` (`Tools/archiv-altes-ash/tierpakete_bilder.py`).

## Grenzen der Prüfung
- Die Bilder zeigen die Tiere nur im Stand. Wie flüssig die Animationen laufen, ist nicht beurteilt.
- Handlungen sind nach Clip-Namen gezählt, je Paket und nicht je Tier.
- Keine KI wurde gestartet. Die KI-Wertung beruht auf den Bausteinen im Paket.
- Koop ist nicht belegt. Ein Character repliziert schon von Haus aus, daher sagt die Zahl replizierter Figuren wenig.
- Wurzelbewegung ist der Schalter im Clip. Clips mit Wegstrecke, aber ausgeschaltetem Schalter sind nicht erfasst.

## Wertung (1 schwach bis 5 stark)
| Paket | Animation | Optik | Vielfalt | KI | Lizenz |
|---|---|---|---|---|---|
| AnimX Forest Animals | 5 | 5 | 3 | 2 | offen |
| Forest Animals Pack | 4 | 3 | 4 | 0 | offen |
| Farm Animals Pack | 4 | 3 | 4 | 0 | offen |
| Quadruped Fantasy Creatures | 4 | 3 | 3 | 0 | Fab |
| Animal Variety Pack | 4 | 3 | 3 | 0 | Fab |
| Animalia Gray Wolf jung | 4 | 3 | 1 | 0 | offen |
| ROG Creatures Wolf | 3 | 2 | 1 | 0 | offen |
| Animal Behavior Kit Pro | 3 | 2 | 3 | 5 | offen, UnrealAll-Link |
| Small Animal Behavior Set | 1 | 4 | 2 | 2 | offen |
| Critters Vol. 2 | 2 | 3 | 1 | 0 | offen |
| African Animals Pack | 4 | 3 | 3 | 0 | Fab |
| Animal Pack Ultra | 1 | 2 | 5 | 0 | nicht in Bibliothek |
| Advanced Taming | 2 | 3 | 1 | 3 | offen, UnrealAll-Link |
| Ripper Dog | 2 | 3 | 1 | 0 | nicht in Bibliothek |
| Fishing System | 1 | 1 | 1 | 0 | offen |

## Befunde je Paket
**AnimX Forest Animals:** 391 Clips, 666 Sekunden, 148 mit Wurzelbewegung, auch Springen (50) und Schwimmen (32). 56 Blend Spaces, 6 Animations-Blueprints, fertige Figuren. Beste Optik im Vergleich. Bär, Hirsch, Fuchs, Fennek, Wolf; kein Wildschwein, kein Hase. Die Fell-Modelle haben 470.000 bis 685.000 Ecken. Die Modelle ohne Fell haben 18.000 bis 99.000 und sehen beim Wolf (T25) und Hirsch (T19) trotzdem gut aus. Viele davon haben aber nur eine LOD-Stufe. KI: ein Behavior Tree mit Controller, wirkt wie eine Vorführung.

**Forest Animals Pack:** 174 Clips, vollständiger Grundsatz mit Angriff (28), Treffer (11), Tod (8), Drehen (40). Kein Springen, kein Schwimmen, keine Wurzelbewegung. Rund 6.000 Ecken und vier LOD-Stufen: leicht. Fell wirkt älter. Wolf, Hirsche und Fuchs haben dieselben Eckenzahlen wie im Animal Variety Pack. Neu sind nur Bär, Wildschwein, Hase.

**Farm Animals Pack:** 115 Clips, Kuh, Schaf, Ziege, Schwein, Huhn. Leicht, gleiche Machart wie Forest. Schaf und Huhn überzeugen im Bild. Das Schwein gleicht dem aus Animal Variety. Einziges vollständiges Nutztier-Paket.

**Quadruped Fantasy Creatures:** 186 Clips mit Angriff (40) und Treffer (19). Nur eine LOD-Stufe. Greif und Bergdrache wirken gut, der Zentaur eher nicht zu Ash passend. Auf der Karte stehen auch Zubehörteile als eigene Nummern (T70–T75).

**Animal Variety Pack:** 146 Clips. Liegt schon teilweise in Ash und ist in der Bibliothek. Bringt gegenüber Forest die Krähe und das Schwein.

**Animalia Gray Wolf jung:** 125 Clips, 70 mit Wurzelbewegung, viele Liege- und Stehhaltungen, **keine Angriffe**. Fell ohne GFur-Plugin glatt, wirkt wie ein Welpe. Nur als Jungtier sinnvoll.

**ROG Creatures Wolf:** 36 Clips mit Angriff (8) und Treffer (9), Schalter für Wurzelbewegung überall aus. Im Bild wirkt der Wolf grob und fast pferdeartig. Die frühere Empfehlung als bester Kampf-Wolf ist damit zurückgezogen.

**Animal Behavior Kit Pro:** Mit Abstand die größte KI: 144 Blueprints, Behavior Tree, 8 EQS-Abfragen. Bausteine für Umherziehen, Futter, Wasser, Ruhen, Flucht, Verstecken, Angriff, Verteidigung, Gruppen, Eltern und Partner, Beute und Räuber, Köder, Kadaver mit Verwesung, Bevölkerungs-Spawner, Vogel- und Fischschwärme. `BP_ActivationManager` passt zur Regel, dass Tiere nur in Spielernähe aktiv sind. Tiere selbst uneinheitlich: gepanzerter Bär, Riesenspinne, Hund; `red_deer` ohne Textur. 8 Blueprint-Fehler im Aktivierungs-Bauteil. Der UnrealAll-Link spricht gegen die Übernahme ohne geklärten Kauf.

**Advanced Taming:** Zähm-System aus demselben Zip, Hirsche doppelt zum Kit. `BP_SimpleGroundAnimal` enthält als einziger geprüfter Blueprint Hinweise auf Server- oder Multicast-Aufrufe.

**Small Animal Behavior Set:** Huhn (36.855 Ecken) und Hase sehen sehr gut aus, die Forelle ordentlich. Nur 1–5 Clips je Tier, dafür 36 Tiergeräusche, Spawner und einfache KI (`GenericAnimalAI`, nicht geöffnet).

**Critters Vol. 2:** Im Stand wirken die Vögel im Bild wie am Boden liegend, weil die Bewegung im Material steckt. Der Flug ist nicht beurteilt. Nur für Schwärme am Himmel und über Ruinen.

**African Animals Pack:** Solide Machart, passt aber nicht in die Welt.

**Animal Pack Ultra:** 32 Tiere, oft nur Laufen, Fressen, Tod. Bär und Wildschwein sehen besser aus als erwartet, Ecken gering, keine LOD-Stufen. Nur Platzhalter für Arten, die sonst fehlen: Hecht, Lachs, Barsch, Steinbock, Ratte, Schlange.

**Ripper Dog:** Monster, 10 Clips, könnte ein Gegner im verdorbenen Gebiet sein.

**Fishing System:** Ein tropischer Doktorfisch und ein Fisch ohne Textur (42.000 und 51.000 Ecken). Als Tier-Paket unbrauchbar. Die frühere Empfehlung ist zurückgezogen.

## Beste Wahl je Tier
| Tier | Erste Wahl | Zweite Wahl |
|---|---|---|
| Wolf | AnimX ohne Fell (T25) | Forest/Animal Variety (T7) |
| Bär | AnimX (T8–T17) | Forest (T1) |
| Hirsch | AnimX (T18/T19) | Forest (T3/T4) |
| Fuchs | AnimX (T21–T23) | Forest (T5) |
| Wildschwein | Forest (T2) | Animal Pack Ultra (T90) |
| Hase | Small Animal, Optik (T58), nur 4 Clips | Forest, 12 Clips (T6) |
| Nutztiere | Farm Animals | Huhn aus Small Animal (T54) |
| Krähe | Animal Variety (T36) | Critters für Schwärme |
| Fische | Small Animal (T55–T57) | Animal Pack Ultra |
| Fantasy | Quadruped: Greif, Bergdrache, Barghest | Ripper Dog |

## Offen
- Eigene Tier-KI oder Ideen aus dem Behavior Kit: Entscheidung von S7even.
- AnimX: Clips je Tier zählen, Modelle ohne Fell im Spiel messen, fehlende LOD-Stufen erzeugen.
- Lizenz aller offenen Pakete vor dem Release klären.
