# Testlauf Interface – HUD „Hexer-Grundriss“ (Paket 13)

Klick-Seite: „Ash Testlauf Interface“ (baut der Controller). Karte L_AshTests, Play mit 2 Spielern als Listen Server.
Vorlage: Skizze 19 „Hexer-Grundriss“ der Seite „Ash Interface Runde 3“ (https://claude.ai/artifact/RxBN5sQX6e3k8t2Q1Ci7Yr),
Werte in `docs/proposals/2026-10-06-interface-vorgabe-hud.md`. Kontrollbilder (1920 × 1080, Task 3):

| Bild | zeigt |
|---|---|
| `docs/tests/bilder/interface/hud-voll.png` | Dichte Voll: Medaillon, Leben, Ausdauer, Statuskreise, Kompass, Meldung, Pille, angeheftetes Rezept (Probe), Log, Schnellleiste 9 + Lichtplatz, Werkzeug, Tasten |
| `docs/tests/bilder/interface/hud-schlank.png` | Dichte Schlank: ohne Meldung, Platznamen, Rezeptzeile, inaktive Plätze; Statuskreise nur bei Änderung |
| `docs/tests/bilder/interface/hud-aus.png` | Dichte Aus: nur der Zielpunkt |
| `docs/tests/bilder/interface/hud-kampf.png` | Lock-on auf einen Banditen der Kampfecke: Gegner-Leiste über dem Kopf, Taste „Alt Rolle“ |
| `docs/tests/bilder/interface/hud-nacht-regen.png` | 22 Uhr, Starkregen: Pille „22:03 · Starkregen“ mit Regensymbol |
| `docs/tests/bilder/interface/hud-hinweis.png` | Blick auf eine Kiste: Hinweis „[E] Open Crate“ mit Taste im Kästchen |

Einstellen zum Testen (Konsole im Play-Fenster, Taste ^): `ke * AshSetDensity 1` = Schlank (wird gemerkt), `ke * AshSetDensity 0`
= Voll, `ke * AshPreviewDensity 2` = Aus nur zum Ansehen (wird nicht gemerkt). Den Schalter im Einstellungs-Fenster baut Task 6.
Die Tab-Taste bleibt die Inventar-Taste (Tasten-Entscheidung 07.10.), sie schaltet das HUD nicht aus.

Kompass-Marker über Actor-Tags (Ruling Review Task 3; selbstaktivierend, der Kompass sucht alle 5 s): `AshFlag` = Flagge (vergibt
Paket 8), `AshGrave` + zweiter Tag `AshGraveOf:<Spielername>` = eigenes Grab (Loot-Behälter, 7e), `AshQuestTarget` = Questziel als
gestrichelter Kreis (Paket 12). Mitspieler erscheinen ohne Tag. Ohne getaggte Actors zeigt der Kompass nur Himmelsrichtungen und Mitspieler.

## HUD

- [ ] **hu1** Lesbar am Tag: Leben, Ausdauer, Zahlen, Statuskreise, Kompass, Uhrzeit und Tasten unten rechts sind auf hellem Boden und Himmel gut zu lesen. Wo nicht?
- [ ] **hu2** Lesbar nachts und im Regen: Uhr auf 22 Uhr (`ke * SetTimeOfDay 22`) und Regen (`ke * SetWeatherIndex 2`): alles bleibt lesbar, die Pille zeigt „22:… · Regen“ mit Regensymbol.
- [ ] **hu3** Kompass stimmt: Mit der Karte (M) vergleichen: wohin „N“ zeigt, liegt auf der Karte Norden. Beim Drehen läuft der Streifen flüssig mit.
- [ ] **hu4** Statuskreise ohne Erklärung: Hunger, Durst, Temperatur, Nässe, Müdigkeit – sind die Symbole klar? Ein Kreis leert sich von oben, unter einem Viertel leuchtet er rot (z. B. lange nichts essen).
- [ ] **hu5** Zahlen an den Leisten: „100 / 100“ rechts neben Leben und Ausdauer – willst du die Zahlen behalten oder lieber ohne?
- [ ] **hu6** Schrift: Zahlen und Titel in Oswald, Text in Source Sans – wirkt Oswald „zu modern“ (HUD-Vorgabe §5 Punkt 5)?
- [ ] **hu7** Dichte Schlank: `ke * AshSetDensity 1`: Meldung oben, Platznamen, Rezeptzeile und die leeren Schnellplätze verschwinden, die Statuskreise erscheinen nur kurz bei Änderungen. Angenehm? Nach Play-Neustart bleibt Schlank, `ke * AshSetDensity 0` stellt Voll zurück.
- [ ] **hu8** Dichte Aus: `ke * AshPreviewDensity 2`: nur der Punkt in der Mitte, der Hinweis und die Gegner-Leiste bleiben. Brauchst du dafür eine eigene Taste?
- [ ] **hu9** Gruppe im Koop: Links unter den Statuskreisen steht der Mitspieler mit Namen und grüner Leiste (sein Leben); schläft er, erscheint ein Mond. Beim Mitspieler steht der Host.
- [ ] **hu10** Gegner-Leiste: Über Banditen steht „Name · Stufe“ mit schmaler Leiste, nur bei Lock-on (mittlere Maustaste) oder kurz nach einem Treffer. Stört das, fehlt sie dir sonst?
- [ ] **hu11** Schnellleiste 9 + Lichtplatz: Tasten 1–6 wählen wie bisher; 7, 8, 9 wählen die Plätze 7–9. Die Fackel in den abgesetzten Platz rechts legen: F nimmt sie in die Hand, noch einmal F geht zurück zum vorigen Platz. Leer zeigt der Platz eine blasse Fackel und „Fackel oder Laterne“.
- [ ] **hu12** Log unten links: Steine aufheben: „+ 3× Stone“ mit Symbol (Namen aus ESRPG noch englisch); an der Werkbank etwas herstellen: „+… Erfahrung Holz“. Die Zeilen verschwinden nach einigen Sekunden.
- [ ] **hu13** Hinweise: Eine Kiste anschauen: in der Mitte unter dem Punkt „[E] Open Crate“ im Kasten. Unten rechts: am Bett „E Schlafen · überspringt die Nacht“ (abends) bzw. „E Ausruhen“ (tags), im Wasser „Leer Auftauchen“, mit Lock-on „Alt Rolle“. Passt das?
- [ ] **hu14** 21:9 auf deinem Monitor: Play im Vollbild auf dem Breitbild-Monitor: alles mit gleichem Randabstand, nichts abgeschnitten, die Mitte frei.
