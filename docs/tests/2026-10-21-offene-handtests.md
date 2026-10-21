# Prüfdokument: alle offenen Handtests (21.10.2026)

Sammelt jeden Handtest, der laut `docs/STAND.md` noch auf S7even wartet. Der Bogen-Handtest ist abgenommen (21.10. abends) und fehlt hier.
Große Tests haben eine eigene Liste, hier steht dann nur der Einstieg. Kleine Tests stehen hier vollständig.

Urteile: **passt / falsch / später**. Befunde unten eintragen oder im Chat nennen.

**Klickbare Seite:** https://claude.ai/artifact/4EiJZbZf59Rm9aEpBHDqQY (Quelle `docs/tests/seiten/offene-handtests.html`). Urteile und Notizen landen im Seitenspeicher, Sammlung `bewertung`, ein Eintrag je Punkt-Nummer. Der nächste Chat liest sie dort aus.

**Vorbereitung für alles:** Testkarte `L_AshTests` öffnen und einmal speichern (Wasserfläche, Schwimm-Volumen, Reibung 12 und die Pflanzenreihe sind laut STAND noch nicht gespeichert). Play im Editor, 1 Spieler, wenn nichts anderes steht.

## A. Kurze Tests (je wenige Minuten)

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| A1 | beliebig, Play | Animations-Ordnung vom 20.10.: Bogen zielen/spannen/schießen/Kombo, Faust-Kombo, jedes Werkzeug einmal schwingen, laufen, sprinten, ducken | Alles sieht aus wie vor dem Umbau, nirgends eine T-Pose. Fehlt eine Animation, Namen in `docs/reference/animationen.md` nachschlagen | passt |
| A2 | Raum Bauen | Werkbank (neu aus Blender, Variante K) aus dem Bauplan setzen | Schubfächer zeigen zum Spieler, Rückwand hinten. Größe passt neben Mörser und Lagerfeuer. Nach dem Bauen sichtbar, Holz dunkel genug. Vorschau: `Tools/blender/out/SM_AshWorkbench_001_vorschau.png` | passt |
| A3 | Raum Kampf, Bandit | Block halten (Faust), Banditen so lange zuschlagen lassen, bis die Ausdauer leer ist | Deckung bricht, Figur taumelt, der nächste Treffer geht durch | später |
| A4 | Raum Herstellen | Kiste „Zutaten aller Stationen“ öffnen. Vorher Konsole (Taste ^): `ke * AshTestBeruf Schmieden 3`. Dann an Werkbank, Lagerfeuer, Schmelzofen, Mörser und Amboss je ein Rezept herstellen | Jede Station öffnet ihr Herstellmenü, Rezepte gelingen. Bekannt: Fleisch im Lagerfeuer verbrennt weiter, wenn man es liegen lässt (ESRPG). Anleitung §49 | passt |

## B. Tests mit eigener Liste

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| B1 | Raum Wald, Pflanzenreihe | Liste [2026-10-17-pflanzen-handtest.md](2026-10-17-pflanzen-handtest.md) abarbeiten (14 Punkte, ansehen, sammeln, essen, verderben, nachwachsen) | wie dort je Punkt beschrieben | |
| B2 | Raum Wald | Liste [baeume-faellen-handtest.md](baeume-faellen-handtest.md), Gruppen 1–3 und 6 (Hiebe, Fall, Zerlegen, Äste/Totholz). Gruppe 4 steht unter C, Gruppe 5 dauert lange und kann warten | wie dort, Fragen dort beantworten (Kerbe flach, Fallzeit, Steinbeil doppelt) | |
| B3 | Raum Herstellen | Seite https://claude.ai/artifact/2oHCJoqfi3xZfYTH69YrvK bzw. Liste [2026-10-17-schmiede-handtest.md](2026-10-17-schmiede-handtest.md) (16 Punkte). Vorher Konsole `ke * AshTestBeruf Schmieden 3` und `ke * AshTestBeruf Holz 3`, Schmelzofen neu bauen | Amboss-Stufen, Stahl, Stiele, neue Werkzeuge, Pfeilarten, Schleifstein wie dort | |
| B4 | mehrere Räume | Seite https://claude.ai/artifact/PheLriAxEX5wEoUhm6dGdR, Handtest 4 Animationen (45 Punkte: Halterungen, geduckt sprinten, Kampf, Sitzen) | wie dort. Teile davon kann der Bogen- und Schwert-Umbau überholt haben, solche Punkte mit „später“ markieren | |

## C. Koop-Tests (zwei Fenster)

Einstellen: Pfeil neben ▶ → Modes „Standalone Game“, Number of Players = 2, Net Mode „Play Standalone“. Danach wieder „Selected Viewport“ wählen.

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| C1 | Hauptmenü `L_AshMainMenu` | Fenster A: Koop beitreten → Eigene Welt eröffnen → Start. Fenster B: Koop beitreten → Welt von A anklicken | B landet bei A im Spiel, unter 2 Minuten | später |
| C2 | wie C1 | in A: Esc → Hauptmenü → Ja | B landet im Hauptmenü mit „Der Host hat die Welt beendet.“ | später |
| C3 | Raum Start, 1 Spieler Standalone | K öffnet Fertigkeiten, Esc schließt. Tab (Inventar), dann K | Esc schließt, K wechselt direkt zu Fertigkeiten | später |
| C4 | Raum Bauen | Hammer, auf Holzfundament zielen, einmal Rechtsklick | Menü bleibt offen. Zerstören/Aufwerten führt aus und schließt, Drehen bleibt offen, erneuter Rechtsklick schließt | später |
| C5 | Raum Start, zwei Fenster | beide Spieler ziehen Waffen und stecken sie weg (Hüfte, Rücken) | jeder sieht beim anderen die Waffe am richtigen Platz am Körper. Die Menüzeile „Waffen am Körper zeigen“ ist noch nicht gebaut und fehlt hier | später |
| C6 | Raum Wald, zwei Fenster | Bäume-Liste Gruppe 4: einer fällt, der Gast hackt, Gast tritt während eines Falls bei | beide sehen Kerbe, Fall, Stamm, Holz. Fall läuft beim Gast sauber zu Ende | später |

C1 bis C4 sind die Abnahme Block 8 (Seite JymP8Q1RJRocW6vEQ9q8et, Liste [2026-10-09-abnahme.md](2026-10-09-abnahme.md) Abschnitt 8).

## D. Im eigenen Spielfenster (nicht Editor-Play)

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| D1 | Einstellungen → Reiter Spiel | Spiel mit `-game` oder gepackt starten, Sprache auf English stellen, dann zurück auf Deutsch | Menüs und Gegenstände wechseln die Sprache. Im Editor-Play wird sie nur gespeichert, das ist so gewollt. Anleitung §48 | später |
| D2 | Einstellungen → Reiter Grafik | Render-Auflösung 100 / 85 / 70 / 50 % durchschalten | Welt wird weicher, HUD und Schrift bleiben scharf | später |

## E. Wahrscheinlich überholt – bitte nur bestätigen

Diese Punkte stehen noch unter „Wartet auf S7even“, gelten aber vermutlich nicht mehr. Ein „weg“ reicht, dann streicht der nächste Chat sie aus STAND.md.

| Nr. | Punkt | Warum vermutlich überholt | Urteil |
|---|---|---|---|
| E1 | Fab-Sale-Auswahl (Ende 17.10. 23 Uhr) und Ressourcen-Kaufvorschläge zum Sale | Sale ist vorbei | passt (gestrichen) |
| E2 | Bogen Zielen/Ziehen mit Sparrow-Vorlage neu machen | Zielen und Ziehen sind seit 19.–21.10. mit Essential Bow gebaut und abgenommen | passt (gestrichen) |
| E3 | Bogen-Ziehen-Vorschlag (greift auf Kopfhöhe) und Pfeil-Anzeige/Schleichen mit Bogen vom 14.10. | durch das Bogen-Kapitel ersetzt | passt (gestrichen) |
| E4 | Tags bogen-r1..r3 setzen | Handtest ist abgenommen. Setzen oder streichen? | passt (Tags gesetzt) |

## Befunde

Ausgelesen am 21.10.2026 abends aus der Prüfseite. Kein Punkt „falsch“, keine Notizen.

- **passt:** A1, A2, A4. E1 bis E3 sind aus STAND.md gestrichen. Zu E4 sind die Tags lokal gesetzt: bogen-r1 auf c30a4c4cd, bogen-r2 auf b5423e6d8, bogen-r3 auf 95d329075.
- **später:** A3, C1 bis C6, D1, D2.
- **noch ohne Urteil:** B1 bis B4.
