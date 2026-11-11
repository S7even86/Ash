# Brushify-Tal: Vorschlag Wald und Ressourcen (05.10.2026 abends)

Auftrag S7even: Vorschlag als Karte, **noch nichts setzen** – die Ressourcen bestimmt S7even, danach kommen die Fernmodelle (HLOD).
Berechnet mit `Tools/archiv-altes-ash/plan_valley_nature.py` aus dem Original-Gelände (8-m-Raster), Fluss/Seen und den Orten (Start, Banditenlager,
Ruine). Norden oben, Osten rechts; weiß = Start, rot = Banditenlager, gelb = Ruine, blau = Wasser.

## Wald (`docs/tests/bilder/brushify_tal_wald_vorschlag.png`)

Hellgrün = Laubwald, mittelgrün = Mischwald, dunkelgrün = Nadelwald (gepunktet über dem Gelände).

| Regel | Wirkung |
|---|---|
| Talboden am Start (unter 15 m Höhe, bis 320 m vom Start) | frei: Wiesen und Platz für Felder/Hof |
| Wasser + 14 m Uferstreifen, Orte (Start 60 m, Lager 140 m, Ruine 30 m), Felswände über 40° | kein Baum |
| flach (< 10°) und tief (< 40 m) | Laubwald: Buche, Eiche |
| 10–18° oder 40–70 m hoch | Mischwald: Buche + Tanne/Kiefer |
| steiler als 18° oder höher als 70 m | Nadelwald: Fichte, Kiefer, Tanne |
| Rauschen | etwa jede dritte Zelle bleibt Lichtung (Waldränder, Wildwechsel) |

Ergebnis: rund **270 ha Wald** von 416 ha (Laub 33, Misch 61, Nadel 177 ha). Alle Bäume aus unseren fällbaren Arten
(FT_AshTree_* / BP_AshTree_*): Buche (4 Formen), Eiche (6, Optik noch offen – Brainstorm), Tanne, Kiefer, Fichte (je 3).
Wie unser Mischwald im alten Tal aussah: `docs/tests/bilder/alt_tal_wald_mix.png`.

## Ressourcen (`docs/tests/bilder/brushify_tal_ressourcen_vorschlag.png`)

| Ressource | Farbe | Wo | Stellen |
|---|---|---|---|
| Schilf (Fasern) | türkis | bis 14 m vom Wasser, flaches Ufer | 113 |
| Lehm | braun | Ufer im Unterlauf und an den Seen, unter 12 m Höhe | 5 |
| Grasbüschel (Fasern) | gelbgrün | freie Wiesen, flach, weg vom Wasser | 256 |
| Schafgarbe | weiß | wie Gras, seltener | 90 |
| Büsche (Stöcke) | dunkelgrün | Waldränder | 925 |
| Beeren | magenta | Waldränder, seltener | 237 |
| Moos | grün | Nordhänge im Wald | 279 |
| Brennnessel | hellgrün | Umgebung der Orte (Lager, Ruine, Start) | 54 |
| Stein (Abbau) | grau | Hänge 18–28° und Felsen | 284 |
| Kupfer | orange | Felsen über 28°, bis 700 m vom Start | 8 |
| Eisen | rotbraun | Felsen über 28°, weiter als 900 m vom Start (Berge) | 30 |

„Stellen“ = 8-m-Zellen; beim Setzen kommen je Stelle 1–3 Exemplare (Büsche, Gras) oder genau eins (Abbau-Felsen).
Kupfer nah und knapp, Eisen fern in den Bergen: Erkunden lohnt sich, Werkzeug-Fortschritt führt aus dem Tal hinaus.

## Offene Entscheidungen (S7even)

1. Wald: Verhältnis Laub/Nadel so lassen oder mehr Laubwald (Brushify-Nadelbäume sind das Erkennungszeichen der Demo)?
2. Eiche: erst nach dem Eichen-Brainstorm einsetzen oder vorerst nur Buche als Laubbaum?
3. Wiesen am Start: Felder/Hof dort (Konzept „Felder + Hof“) – Fläche freihalten?
4. Ressourcen-Mengen: Kupfer reicht (8 Stellen)? Eisen nur fern?
5. Danach: setzen mit den vorhandenen Werkzeugen (Foliage-Typen, Sammel-Blueprints), dann Streaming-Fernmodelle (HLOD).
