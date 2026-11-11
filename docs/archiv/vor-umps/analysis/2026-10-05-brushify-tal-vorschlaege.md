# Brushify-Tal: Vorschläge zu Tarnung, Fluss und Orten (05.10.2026, nachts)

Auftrag S7even (04.10. nachts): „Vorschläge, wie wir die Map anpassen, dass nicht jeder erkennt, dass es die aus Brushify ist. Wo soll der Fluss hin? Die Assets sind gut verteilt, das können wir als Überlegung für die Positionierung unserer POIs nutzen.“

Grundlage: Vermessung der Karte (`Tools/archiv-altes-ash/map_survey.py` → `Ash/Saved/Valley/survey.json`, 16-m-Raster). Karte mit Vorschlägen: `docs/tests/bilder/brushify_tal_vorschlag.png` (Norden = +X oben, Osten = +Y rechts, Raster 200 m).

## Was die Karte hergibt
- **Landschaft:** 2.040 × 2.040 m, 1–218 m hoch, überwiegend hügelig bis bergig. Felsrücken liegen ringförmig um ein zentrales Becken.
- **Zentrales Becken** (3–10 m, flach): X 1.200–1.450, Y 800–1.450. Hier stehen alle Demo-Gebäude: Dorf mit Laternen um (1.415 | 820), die Festungsruine mit Zugbrücke und Burggraben um (1.330 | 1.200), zwei Windmühlen bis (1.451 | 1.480). Der Demo-Start liegt an der Zugbrücke (1.322 | 1.147).
- **Rest der Karte:** etwa 90 % Wald (27.600 Bäume), Klippen (1.288) und Felsen, ohne Bauten. Das gibt viel Platz für unsere Orte.
- **Flach** sind fast nur das Becken und die Kartenecken. Orte außerhalb des Beckens brauchen etwas Formen (Plateau glätten).
- **Ein echtes Flussbett fehlt.** Die Brücken am Start gehören zum trockenen Burggraben (4 m). Ein berechneter tiefster Weg durchs Gelände hat bis zu 12 m Gegenanstieg. Für einen Fluss muss also ein Bett gezogen werden.

## Wo der Fluss hin soll

| | Verlauf | Vorteile | Nachteile |
|---|---|---|---|
| **A (empfohlen) Talfluss** | Quelle im Nordtal (1.660 \| 600), südlich durch das Becken westlich am Dorf vorbei, Wassermühle bei (1.250 \| 960), dann nach Südwesten in die Senke (944 \| 608), dort ein **See** | Verbindet Dorf, Mühle und See. Teilt die Karte wie geplant: Osten mit Dorf und Höfen sicher, Westen und Süden Wildnis. Mit dem See gibt es auch tiefes Wasser zum Schwimmen (der alte Teich war 0,5 m flach). Der Fluss macht die Demo schwer wiedererkennbar. | ~1,3 km Bett formen (du mit Brushify-Pinseln), Wasser-Spline und See neu; die Wasser-Sitzung baut danach Schwimmen/Trinken auf. |
| B Randfluss | Am Ostrand (Y ≈ 1.980) von Süd nach Nord, dort ist das Gelände ohnehin tief (1–16 m) | Wenig Formen; gleichzeitig natürliche Grenze im Osten | Weit weg vom Dorf (≈ 1,1 km), keine Mühle, kein Fluss im Spielgeschehen |
| C Nur See + Bach | See in der Südwest-Senke, kurzer Bach aus dem Becken dorthin | Schnell | Kein durchgehender Fluss, die Trennung Ost/West fehlt |

Zusätzlich möglich: **Wasser im Burggraben** der Festungsruine (Zugbrücke bekommt Sinn, schöner Blick am Start).

## Orte (POIs) – Vorschlag
Die Nummern stehen auf der Karte. Die Positionen folgen den vorhandenen Demo-Bauten und dem Gelände.

| # | Ort | X \| Y (m) | Begründung |
|---|---|---|---|
| 1 | Start | 1.322 \| 1.147 | Demo-Start an der Zugbrücke; Blick über Burgruine und Dorf |
| 2 | Dorf | 1.415 \| 820 | Demo-Dorf (Häuser, Laternen, Brunnen), flach |
| 3 | Burgruine | 1.330 \| 1.230 | Demo-Festung als Wahrzeichen (Quest-Ort, Aussicht) |
| 4 | Felder + Hof | 1.300 \| 1.400 | Flach (5–6 m), neben der Demo-Windmühle |
| 5 | Wassermühle | 1.250 \| 960 | Am Talfluss (A), nahe am Dorf |
| 6 | See (statt Teich) | 944 \| 608 | Natürliche Senke, rundum höher |
| 7 | Banditenlager | 672 \| 1.312 | Flaches Waldplateau auf 30 m, ~700 m südlich vom Dorf, vom Dorf verdeckt |
| 8 | Verlassene Siedlung | 1.056 \| 864 | Flache Waldlichtung (12–16 m) zwischen Dorf und See |
| 9 | Kreaturenlager | 480 \| 470 | Südwestliches Bergland zwischen Klippen, weit weg |
| 10 | Ruine mit Siegel | 1.392 \| 256 | Gipfel (200 m) im Nordwesten, vom Dorf aus sichtbar |
| 11 | Wolfswald | 960 \| 800 | Dichtester Wald nahe dem Dorf (≈ 490 Bäume je 200 m), nachts ziehen Wölfe ins Becken |

## Damit man die Brushify-Demo nicht erkennt
Sortiert nach Wirkung pro Aufwand:
1. **Wasser:** Fluss, See und Burggraben (siehe oben) verändern das Gesamtbild am stärksten. Die Demo hat kein Wasser.
2. **Bäume mischen:** Die Brushify-Kiefern und -Fichten sind das Erkennungsmerkmal der Demo. Laubwald (Buche, später Hainbuche/Erle) im Becken und an den Waldrändern, Nadelwald nur an den Hängen. Das passt auch zu „alle Bäume fällbar“.
3. **Dorf umbauen:** Demo-Häuser teilweise durch unsere Packs (Medieval Houses Vol 2, Modular Medieval Town) ersetzen, Grundriss ändern, Straßen und Wegweiser von uns. Die Festungsruine bleibt als Landmarke, bekommt aber Gerüste und Lager (Banditen oder Wache).
4. **Startblick ändern:** Spieler starten nicht an der Zugbrücke mit Demo-Blick, sondern z. B. am Dorfrand Richtung Burg. Die Trailer- und Screenshot-Perspektiven der Demo kommen so nicht vor.
5. **Landschaftsfarbe:** Graston und Felsfarbe des Brushify-Materials leicht ändern (Tint), Acker- und Feldweg-Schicht dazu. Die Demo-Farbpalette ist dann nicht mehr dieselbe.
6. **Gelände formen:** Flussbett und Plateaus für Orte (Banditenlager, Siedlung) verändern die Silhouette. Ein bis zwei markante Hügel abflachen oder erhöhen.
7. **Himmel und Licht:** Unser Tag-Nacht-Wechsel und das Wetter unterscheiden sich ohnehin vom festen Demo-Himmel.
8. **Demo-Reste entfernen:** Kino-Kameras, Showroom-Material, Deko-Wassereimer und Krüge in Mengen, „FakeFog“-Karten.

## Nächste Schritte (deine Entscheidung)
1. Fluss A, B oder C? Danach ziehst du das Bett (oder ich schreibe eine Anleitung mit Koordinaten), ich setze Wasser-Spline und See, und die Wasser-Sitzung baut Schwimmen und Trinken.
2. POI-Plan bestätigen oder ändern. Danach setze ich Ressourcen, fällbare Bäume, Banditenlager usw. Schritt für Schritt (je eigene Rückfrage, wie besprochen).
