# Handtest: Bogen-Kapitel (ab 17.10.2026)

Für S7even. Gebaut nachts am 17.10., von den automatischen Prüfungen bestätigt (`Tools/check_bogen.py`). Jetzt geht es ums **Ansehen
und das Gefühl**. Bitte zu jedem Punkt kurz „passt“ oder was stört. Einstellungen: Anleitung `docs/anleitungen/editor-einstellungen.md` §47.

## Vorbereitung

- Karte **`L_AshTests`**, Bogen und Pfeile vom Waffen-Tisch (Holzpfeile, Eisenpfeile) in die Schnellleiste.
- Karte danach **nicht speichern** (sie hat noch Änderungen aus anderen Chats).

## Runde 1 – neuer Bogen-Kern und Bewegung

| Nr. | Was tun | Worauf achten | Ergebnis |
|---|---|---|---|
| 1.1 | Bogen in die Hand, herumlaufen, rennen, seitwärts, rückwärts | normal schnell wie ohne Waffe; Figur schaut immer zur Kamera; **Beine sind die der Faust-Kampfhaltung** (rutschen am wenigsten, Messung). Passen sie zum Bogen, oder lieber normale Bewegung bzw. Bogen-Satz? (AshBogenBeine 0/1/2) | |
| 1.2 | rechte Taste halten und gehen | langsames Gehen mit dem Bogen-Satz, Blick zur Kamera, Schulterkamera | |
| 1.3 | beim Zielen linke Taste halten, nach 1 s loslassen | Spannen, Pfeil an der Sehne, Schuss fliegt dorthin, wohin die Bildmitte zeigt; ein Pfeil weniger; **noch ohne Bogen-Töne** (kommen in Runde 3) | |
| 1.4 | kurz antippen (unter ¼ s) | kein Schuss, kein Pfeil weg | |
| 1.5 | spannen, dann rechte Taste loslassen | Spannen bricht ab, kein Pfeil weg | |
| 1.6 | geduckt zielen und schießen | geduckte Zielhaltung und geduckter Schuss | |
| 1.7 | Eisenpfeile allein im Inventar, auf eine Wand schießen | Pfeil steckt, beim Aufheben bekommt man einen **Eisenpfeil** | |
| 1.8 | während des Spannens aufs Schwert wechseln | sauberer Wechsel, Figur dreht wieder in Laufrichtung, kein Pfeil weg | |
| 1.9 | springen / hinsetzen (X) und dabei spannen | geht nicht | |
| 1.10 | ohne Pfeile spannen | geht nicht | |
| 1.11 | mit einem Freund (Koop) | Freund sieht deine Zielrichtung, dein Pfeil steckt bei ihm an derselben Stelle | |

## Runde 2 – Bewegungen mit Bogen (nachts 17.10. gebaut, alle Prüfungen grün)

| Nr. | Was tun | Worauf achten | Ergebnis |
|---|---|---|---|
| 2.1 | Bogen in der Hand, **ohne** zu zielen 3× links klicken (in jeden Schlag einmal) | Bogen-Kombo aus dem Mocap-Paket (3 Schläge), trifft Banditen, stößt sie zurück. Tempo/Fluss ok? (Schläge 1,3-fach, nächster ab 40 %) | |
| 2.2 | ausweichen nach hinten / links / rechts (Alt halten + Richtung) | Bogen-Ausweichsprung ~1,3 m; nach vorn die normale Rolle | |
| 2.3 | beim Spannen ausweichen | Spannen bricht ab, kein Pfeil weg | |
| 2.4 | sich treffen lassen (Banditen im Testraum), auch geduckt | Bogen-Treffer-Animation aus der Richtung des Angreifers; Treffer beim Spannen bricht ab | |
| 2.5 | im Stand die Kamera langsam bzw. schnell drehen | Bogen gesenkt: ab ~60° ein Dreh-Schritt (90°/180°) statt Rutschen; beim Zielen/Spannen und geduckt dreht die Figur direkt mit (seit der Korrekturrunde) | |
| 2.6 | sterben (mit Bogen) | Bogen-Tod: von vorn getroffen fällt die Figur nach hinten. Richtung so richtig? | |
| 2.7 | mit Bogen springen (im Stand, gehend, laufend) und von einer Kante fallen | Mocap-Sprung als ganzer Körper, Landung federt ab; beim Fallen eine Flugpose (seit 17.10. vormittags) | |
| 2.8 | 15 s still stehen (Bogen gesenkt), auch geduckt | ab und zu eine Leerlauf-Bewegung des ganzen Körpers; Loslaufen beendet sie sofort | |
| 2.9 | mit Bogen laufen: vorwärts, seitwärts, rückwärts, schräg, geduckt, Sprint | alles aus dem Mocap-Paket, keine fremden Beine; Füße rutschen nicht (Tempo richtet sich nach der Laufrichtung, mit Bogen langsamer als ohne) | |

## Runde 3 – Gefühl, Treffer, Zeitlupe (nachts 17.10. gebaut, Prüfungen siehe unten)

Kein eigener Testraum gebaut (L_AshTests hat ungespeicherte Änderungen von dir): Banditen im Kampfbereich, Bäume, Steine und Holzbauteile reichen.

| Nr. | Was tun | Worauf achten | Ergebnis |
|---|---|---|---|
| 3.1 | halb spannen und schießen, dann voll spannen und schießen | voll = starker Schuss (andere Animation, Sehne schwingt hörbar nach, Kamera ruckt stärker) | |
| 3.2 | allein voll spannen | Welt wird ~1,5 s langsam (40 %), dann normal; sofort nochmal: erst nach 6 s wieder; Schuss beendet die Zeitlupe | |
| 3.3 | voll gespannt halten (> 4 s) | Zielrichtung pendelt leicht, nach 8 s lässt die Figur ab, kein Pfeil weg | |
| 3.4 | auf einen Banditen schießen, mehrfach | Pfeil steckt am getroffenen Körperteil und bewegt sich mit; ab dem 9. fällt einer heraus | |
| 3.5 | Bandit töten, Beutesack öffnen; Wolf töten, Kadaver öffnen | alle steckenden Pfeile liegen im Sack/Kadaver (gebrochen wird nur beim Aufprall, etwa jeder vierte Treffer steckt gar nicht erst) | |
| 3.6 | Kopftreffer | doppelter Schaden + Kopftreffer-Meldung | |
| 3.7 | halber Schuss vs. voller Schuss auf einen Banditen | halb: kurzes Zucken; voll: deutlich zurück + Taumeln | |
| 3.8 | auf Holz, Stein, Metall, Boden schießen | Holz/Boden: Pfeil steckt; Stein/Metall: prallt ab, liegt aufhebbar am Boden; Ton je Fläche (noch Platzhalter, Liste `docs/analysis/2026-10-17-bogen-toene.md`) | |
| 3.9 | Koop: Mitspieler schaut zu, du schießt einen Banditen an | Mitspieler sieht den steckenden Pfeil; beim vollen Spannen keine Zeitlupe, nur bei dir Ton gedämpft und kein Zittern | |
| 3.10 | Koop: Mitspieler tritt bei, während du allein in der Zeitlupe bist | Zeitlupe endet sofort | |
| 3.11 | jeden der vier Bögen nehmen, zielen, langsam voll spannen | Wurfarme biegen sich, die Sehne geht mit der rechten Hand nach hinten; nur EIN Bogen in der Hand, in Holz-/Bogenfarbe (kein schwarzer zweiter Bogen) | |
| 3.12 | Bogen in die Schnellleiste, Holzpfeile ins Inventar | Köcher (Leder, Quixel) am Rücken, Pfeile ragen über der rechten Schulter heraus, höchstens 12 Pfeile sichtbar; jeder Schuss nimmt einen weg, sobald weniger als 12 da sind; ohne Bogen in der Schnellleiste kein Köcher | |
| 3.13 | nur Stahlpfeile (oder Eisen) dabei | Köcher zeigt Pfeile mit der passenden Spitze | |
| 3.14 | Bogen in die Hand, stehen bleiben, dann laufen | Stand: Bogen tief vor dem Körper („Patrouille aktiv“), nach 8–12 s eine Leerlauf-Variante; Laufen: Figur dreht in Laufrichtung, Füße rutschen nicht | |
| 3.15 | rechte Maustaste halten und seitwärts/rückwärts gehen | Bogen oben, Figur schaut zur Kamera, Richtungs-Schritte; loslassen → zurück in „Patrouille aktiv“ | |
| 3.16 | ohne Zielen fünfmal links klicken (an einem Banditen) | fünf Bogen-Schläge hintereinander, die letzten zwei hart (mehr Rückstoß) | |
| 3.17 | mit Bogen mehrmals von vorn treffen lassen | wechselnde Treffer-Reaktionen (drei Varianten) | |
| 3.18 | zielen und voll spannen (auch in der Ich-Sicht) | Bogenarm leicht gebeugt statt durchgestreckt; nach dem Loslassen der rechten Taste wieder normal | |

