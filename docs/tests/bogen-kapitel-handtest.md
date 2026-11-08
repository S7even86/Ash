# Handtest: Bogen-Kapitel (ab 17.10.2026)

Für S7even. Gebaut nachts am 17.10., von den automatischen Prüfungen bestätigt (`Tools/check_bogen.py`). Jetzt geht es ums **Ansehen
und das Gefühl**. Bitte zu jedem Punkt kurz „passt“ oder was stört. Einstellungen: Anleitung `docs/anleitungen/editor-einstellungen.md` §47.

Zum Abhaken: Seite **Handtest Bogen** https://claude.ai/artifact/XgnqXygUepXPDFEwSWqcuu (Urteile werden gespeichert, Claude liest sie aus).

## Vorbereitung

- Karte **`L_AshTests`**, Bogen und Pfeile vom Waffen-Tisch (Holzpfeile, Eisenpfeile) in die Schnellleiste.
- Karte danach **nicht speichern** (sie hat noch Änderungen aus anderen Chats).

## Runde 1 – neuer Bogen-Kern und Bewegung

| Nr. | Was tun | Worauf achten | Ergebnis |
|---|---|---|---|
| 1.1 | (ersetzt durch 2.9 und 3.14 – Bewegung ohne Zielen ist seit 17.10. nachmittags „Patrouille aktiv“) | | |
| 1.2 | (zusammengelegt mit 3.15) | | |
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
| 2.1 | (ersetzt durch 3.16 – Kombo jetzt fünf Schläge) | | |
| 2.2 | (ersetzt durch 4.10 – Archer-Bewegung 18.10.) | | |
| 2.3 | beim Spannen ausweichen | Spannen bricht ab, kein Pfeil weg | |
| 2.4 | sich treffen lassen (Banditen im Testraum), auch geduckt | Bogen-Treffer-Animation aus der Richtung des Angreifers; Treffer beim Spannen bricht ab | |
| 2.5 | (ersetzt durch 4.4 – Archer-Bewegung 18.10.) | | |
| 2.6 | sterben (mit Bogen) | Bogen-Tod: von vorn getroffen fällt die Figur nach hinten. Richtung so richtig? | |
| 2.7 | mit Bogen springen (im Stand, gehend, laufend) und von einer Kante fallen | Mocap-Sprung als ganzer Körper, Landung federt ab; beim Fallen eine Flugpose (seit 17.10. vormittags) | |
| 2.8 | 15 s still stehen (Bogen gesenkt), auch geduckt | ab und zu eine Leerlauf-Bewegung des ganzen Körpers (stehend aus „Patrouille aktiv“); Loslaufen oder Zielen beendet sie sofort | |
| 2.9 | mit Bogen laufen: vorwärts, schräg, geduckt, Sprint | ohne Zielen in Laufrichtung (Bogen an der Seite beim Laufen); geduckt zur Kamera mit Richtungsschritten; Sprint wie gewohnt; Füße rutschen nicht | |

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
| 3.14 | (ersetzt durch 4.1 und 4.2 – Archer-Bewegung 18.10.) | | |
| 3.15 | (ersetzt durch 4.2 und 4.7 – Archer-Bewegung 18.10.) | | |
| 3.16 | ohne Zielen fünfmal links klicken (an einem Banditen) | fünf Bogen-Schläge hintereinander, die letzten zwei hart (mehr Rückstoß) | |
| 3.17 | (ersetzt durch 4.11 – Archer-Bewegung 18.10.) | | |
| 3.18 | zielen und voll spannen (auch in der Ich-Sicht) | Bogenarm leicht gebeugt statt durchgestreckt; nach dem Loslassen der rechten Taste wieder normal | |
| 3.19 | (ab Holz-Stufe 2) an der Werkbank einen Jagdbogen aus Pflanzenschnur bauen | Jagdbogen bzw. Langbogen (Stufe 3) stehen zweimal da, mit Sehnen und mit Pflanzenschnur | |

## Runde 4 – Archer-Bewegung (nachts 18.10. gebaut, alle Prüfungen grün)

Alles mit dem Bogen kommt jetzt aus dem Paket Archer Animset Pro (deine Auswahl vom 18.10.); Sprint und Nahkampf-Kombo bleiben Mocap.

| Nr. | Was tun | Worauf achten | Ergebnis |
|---|---|---|---|
| 4.1 | Bogen in die Hand, stehen bleiben | Stand wie B1 (Bogen gesenkt vor dem Körper), nach einer Weile B2 (Leerlauf-Variante) | |
| 4.2 | ohne Zielen in alle Richtungen laufen: vor, seitwärts, rückwärts, schräg | Figur schaut immer zur Kamera, passende Richtungs-Schritte, Füße rutschen kaum – besonders zwischen zwei Richtungen (halb vorn-rechts) hinsehen | |
| 4.3 | ohne Zielen mit der Kamera hoch und runter schauen | Oberkörper und Kopf folgen der Blickrichtung | |
| 4.4 | stehen, Kamera langsam bzw. weit drehen (auch geduckt) | bis etwa 60° dreht nur der Oberkörper, darüber ein Dreh-Schritt 90°/180°; beim Zielen dreht die Figur direkt mit | |
| 4.5 | aus dem Stand loslaufen: vor, seitwärts, zurück – auch zielend und geduckt | kurzer Anlauf-Schritt aus dem Paket, dann normales Laufen. **Gefühl: zu träge?** (abschaltbar, Anleitung §47) | |
| 4.6 | im Lauf loslassen, auch zielend und geduckt | Abstopp-Schritt mit dem passenden Fuß, gleitet beim Laufen ~0,8 m aus, beim Zielen ~0,3 m; neue Eingabe, Zielen, Schlag oder Treffer brechen ihn ab. **Gefühl: zu lang?** | |
| 4.7 | rechte Maustaste drücken und loslassen, auch im Gehen | Bogen hebt sich (Idle_2_Aim_Fast) und senkt sich (Aim_2_Idle); die Beine laufen dabei weiter | |
| 4.8 | spannen und bis zu 8 s halten, dann loslassen; einmal halb, einmal voll gespannt | Sehne zieht nach, Haltung bleibt gespannt; Schuss mit Nachladen, voll gespannt der starke Schuss (anderes Bild, Sehne schwingt nach) | |
| 4.9 | geduckt: stehen, in alle Richtungen gehen, zielen, schießen | geduckte Archer-Fassungen, Oberkörper folgt der Blickrichtung | |
| 4.10 | ausweichen in alle vier Richtungen (Alt + Richtung), auch beim Zielen | Archer-Ausweichen: vorn Rolle ~1,6 m, rechts ~1 m, hinten und links nur ~0,7 m. **Frage: reicht die Weite?** (sonst strecke ich den Weg, dann rutschen die Füße etwas) | |
| 4.11 | treffen lassen von vorn, hinten, seitlich – auch beim Zielen und geduckt | Archer-Treffer auf der Stelle, beim Zielen mit erhobenem Bogen; von vorn drei Varianten | |
| 4.12 | mit Bogen sterben (von vorn), auch geduckt | fällt nach hinten (Archer), geduckt eigener Tod | |
| 4.13 | von einer Kante fallen (Tisch, Felsen) | Fall-Schleife, Landung mit Abfang-Schritt; der normale Sprung bleibt wie bisher | |
| 4.14 | Bogen aus der Schnellleiste ziehen und wegstecken | Archer-Ziehen über die Schulter vom Rücken; der Bogen erscheint im richtigen Moment in der Hand | |
| 4.15 | Koop: dein Freund geht mit Bogen los und hält an (laufend, zielend, geduckt) | bei ihm kein Ruck oder Zurückspringen beim Anlauf- und Stopp-Schritt (die Schritte startet der Server) | |

## Runde 5 – Zielen, Spannen, Schießen mit Essential Bow (19.–20.10.)

Seit 19.10. kommen Zielen, Spannen, Lösen, Nachladen, Hüftschuss-Kombo und Nahkampf-Kette aus dem Paket **Essential Bow and Arrow**; die Bewegung bleibt Archer.
Zum Abhaken: Seite **Handtest Bogen Essential** https://claude.ai/artifact/6frJJQJVKNsQGaUDAmjAvS. Urteile vom 20.10. abends und die Befunde: `docs/archiv/vor-umps/tests/2026-10-20-bogen-essential-handtest-befunde.md`.

| Nr. | Was tun | Worauf achten | Ergebnis 20.10. |
|---|---|---|---|
| 5.1 | Bogen ziehen, Pfeile im Inventar | erst der Zieh-Clip, dann zieht die Figur aus der gesenkten Haltung einen Pfeil (Reload_Hip), kein Anheben davor; danach liegt der Pfeil im Bogen | nicht OK (Schuss-Ansatz) → gebaut, offen |
| 5.2 | Übergänge nach dem Laden | keine springenden Hände, kein Rutsch in die Grundhaltung | OK |
| 5.3 | ohne Pfeile ziehen, dann Pfeile geben; oder Köcher leer schießen und Pfeile aufheben | erst der Reload-Clip, dann der Pfeil | nicht OK → gebaut, offen |
| 5.4 | rechte Taste drücken / loslassen | glattes Anlegen und Senken, Pfeil liegt drin | OK |
| 5.5 | zielend und gespannt von hinten/seitlich | Sehne zwischen Zeige- und Mittelfinger, Pfeilende auf der Sehne | OK |
| 5.6 | von hinten über die Schulter, alle drei Bögen | Pfeil rechts am Holz vorbei | OK |
| 5.7 | linke Taste halten | ein durchgehendes Spannen (~1 s), kein Ruck am Ende | OK |
| 5.8 | jeden Bogen zielend ansehen | eingestellte Griff-Lage, Legende 1,5-mal so dick | OK |
| 5.9 | zielend hoch/runter schauen | Bogen neigt sich mit | OK |
| 5.10 | geduckt anlegen, spannen, schießen | geduckte Haltungen | OK |
| 5.11 | voll spannen, loslassen | Ton, Pfeil zur Bildmitte, Schweif, Nachladen aus dem Köcher | OK |
| 5.12 | Übergang nach dem Nachladen | glatt | OK |
| 5.13 | auf einen Banditen schießen | Pfeil steckt, einer weniger | OK |
| 5.14 | dreimal Linksklick ohne Zielen | drei Hüftschüsse, zweiter nach 0,5 s, Ausfallschritt beim dritten | „noch optimieren“, offen |
| 5.15 | Rückmeldung je Kombo-Schuss | Ton, Mündungs-Effekt, Kamera-Ruck, Sehne an der Zughand, Schweif | „noch nicht so gut“ – Einzelheiten offen |
| 5.16 | seitlich zur Kamera, Linksklick | Figur dreht hart in Blickrichtung | OK |
| 5.17 | Kombo-Sehne | Sehne löst an der Schuss-Marke, nicht erst am Rollen-Ende | nicht OK → gebaut, offen |
| 5.18 | ohne Pfeile links klicken | nichts | OK |
| 5.19 | fünfmal F am Banditen | fünf Schläge bis zum Salto; Bogen bleibt in der Hand (Versatz nur bei den ersten drei) | nicht OK → gebaut, offen |
| 5.20 | zielend F | kein Schlag | OK |
| 5.21 | T | Fackel | OK |
| 5.22 | Faust, Beil, Laufen | wie vor der Animations-Ordnung, keine T-Pose | OK |
| 5.23 | zielen, ganz kurz links klicken | kein Schuss, Pfeil bleibt eingelegt | Befund 1 → gebaut, offen |
| 5.24 | allererstes Ausrüsten in der Sitzung | kein Zucken vor dem Zieh-Clip | Befund 2 → umgangen (ZiehEin 0), offen |
| E1 | Schulterkamera beim Zielen | ESRPG-Versatz bleibt | entschieden: so lassen |
| E2 | Schweif | auch beim gezielten Schuss | gebaut |
