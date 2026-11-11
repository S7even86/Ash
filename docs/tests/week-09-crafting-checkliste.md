# Testlauf Crafting – Rezepte, Berufe, Qualität, Stoff/Stroh/Knochen, Wasserbehälter

> **Abgeschlossen 09.10.2026:** über die Abnahme-Seite (Block 3) abgenommen, Tag `week-09` (inkl. Mischen von Werkbank-Fach + Inventar). Haken unten nicht nachgetragen.

Klick-Seite: „Ash Testlauf Crafting“ (Quelle `docs/archiv/vor-umps/tests/seiten/ash-testlauf-crafting.html`, gebaut mit `Tools/archiv-altes-ash/build_crafting_testpage.py`). Karte L_AshTests, Play mit 2 Spielern als Listen Server. Neu am Knopf „Reparieren“: Kosten-Meldung und nur noch das Werkbank-Fach (cf28, cf29).

## Rezepte und Berufe (Figur und Werkbank)

- [ ] **cf1** Nur Start-Rezepte: An der Figur und an der Werkbank stehen nur einfache Rezepte (Steinwerkzeuge, Fackel, Leinen, Stroh, Truhe …). Bogen, Palisaden und Eisensachen fehlen noch. Passt die Auswahl für den Anfang?
- [ ] **cf2** Leinen von Hand: Im Herstellen-Menü der Figur gibt es Leinen (3 Faser, 2 s), an der Werkbank auch. Den alten ESRPG-Stoff („Cloth“) gibt es nicht mehr.
- [ ] **cf3** Beruf steigt: Etwa 20 einfache Aufträge an der Werkbank (z. B. Truhen): Meldung zum Aufstieg auf Stufe 2. Danach stehen Bogen und Palisaden an der Werkbank. Fühlt sich das Tempo richtig an?
- [ ] **cf4** Aufträge laufen weiter: An der Werkbank mehrere Truhen starten, Fenster schließen, weggehen: die Aufträge werden fertig, und die Erfahrung bekommst du, nicht der andere Spieler.
- [ ] **cf5** Gute Qualität: Mit Holz Stufe 2 „Steinbeil (gut)“ herstellen: es kostet das 1,5-Fache und hält länger (Haltbarkeit im Tooltip). Ist der Unterschied spürbar?
- [ ] **cf6** Mitspieler lernt für sich: Steigt der Mitspieler auf, bekommt nur er die neuen Rezepte, der Host nicht.
- [ ] **cf27** Berufe nach Speichern und Laden: Mit Holz Stufe 2 (Bogen gelernt) speichern, Spiel beenden, laden: Stufe und Erfahrung (Taste B) stimmen, der Bogen steht noch an der Werkbank.
- [ ] **cf28** Kosten beim Reparieren: Beschädigtes Werkzeug ins Werkbank-Fach legen und „Reparieren“ klicken: die Meldung nennt die Kosten, z. B. „Steinbeil repariert (2 Wood, 1 Sharp Stone, 1 Leinen).“ Die Namen aus ESRPG sind noch englisch.
- [ ] **cf29** Nur was im Fach liegt: Eine beschädigte Waffe in der Hand bzw. im Inventar lassen und „Reparieren“ klicken: sie wird NICHT repariert, die Meldung sagt, man soll sie ins Werkbank-Fach legen. Ins Fach gelegt: repariert.

## Berufs-Übersicht (Taste B)

- [ ] **cf22** Übersicht mit B: Ohne offenes Fenster B drücken: rechts erscheint „BERUFE“ mit drei Zeilen (Stufe, Erfahrung, Balken). Noch einmal B: sie verschwindet.
- [ ] **cf23** Werte laufen mit: Bei offener Übersicht ein paar Dinge herstellen: Erfahrung und Balken steigen von selbst, beim Aufstieg springt die Stufe.
- [ ] **cf24** Jeder sieht seine Werte: Der Mitspieler öffnet mit B seine eigene Übersicht und sieht seine Stufen, nicht die des Hosts.
- [ ] **cf25** Bei offener Werkbank: Mit offenem Werkbank-Fenster wirkt B nicht (wie alle Tasten der Figur). Stört das?
- [ ] **cf26** Platz und Größe: Passt die Übersicht rechts in der Mitte, verdeckt sie nichts Wichtiges? Laufen und Umsehen gehen weiter.

## Stoff, Stroh und Knochen (Werkbank und Bau-Menü)

- [ ] **cf7** Beute gibt Leinen: Die Holzkiste im Tal und die Test-Kiste Werkzeug geben Leinen statt Stoff.
- [ ] **cf8** Stroh herstellen: An der Werkbank: 2 Faser → 1 Stroh (2 s). Stroh brennt im Lagerfeuer.
- [ ] **cf9** Dach aus Stroh: Ein Dach kostet 5 Holz, 6 Stroh und 1 Faser. Ohne Stroh lässt es sich nicht herstellen. Neu 09.10.: Zutaten dürfen verteilt liegen, z. B. Holz und Stroh im Werkbank-Fach, Faser im Inventar – das Rezept wird grün und lässt sich herstellen. Aussehen ist noch das ESRPG-Holzdach.
- [ ] **cf10** Puppe, Komposter, Ställe: Übungspuppe, Komposter, Hühner- und Schweinestall brauchen Stroh statt Palmblättern.
- [ ] **cf11** Knochenwaffen: Knochenhammer und Knochen-Stangenwaffe brauchen Knochen (Test-Kiste Paket 5).

## Wasserbehälter (Testbecken, Brunnen, Lagerfeuer)

- [ ] **cf12** Trinkschlauch herstellen: An der Werkbank aus 2 Leder und 1 Sehne (Test-Kiste Paket 5). Er kommt leer heraus (0 Schlucke), der Leder-Beruf bekommt Erfahrung.
- [ ] **cf13** Tonkrug formen und brennen: 4 Lehm (Test-Kiste Material) von Hand zum ungebrannten Krug formen, dann im brennenden Lagerfeuer oder Ofen brennen (20 s). Er kommt leer heraus.
- [ ] **cf14** Füllen am Wasser: Am Becken E halten: alle Behälter in Inventar und Schnellleiste werden voll (Trinkschlauch 3, Tonkrug 5, Glasflasche 8), leere Krüge werden Glasflaschen. Meldung „Behälter gefüllt.“
- [ ] **cf15** Trinken mit Schlucken: Einen Behälter über die Schnellleiste benutzen: Durst steigt, die Zahl am Gegenstand sinkt um 1. Leer bleibt er liegen und lässt sich nicht mehr benutzen.
- [ ] **cf16** Knopf am Brunnen: Brunnen öffnen (E) und „Behälter füllen“ klicken: alle getragenen Behälter sind voll. Passen Text und Platz neben „Take all“?
- [ ] **cf17** Knopf am Wasserspeicher: Nur wenn du einen Wasserspeicher bauen kannst (Holz Stufe 3): derselbe Knopf, dieselbe Wirkung.
- [ ] **cf18** Speichern und Laden: Behälter halb leer trinken, speichern, laden: die Schlucke stimmen noch.
- [ ] **cf19** Wie sie aussehen: Trinkschlauch und Tonkrug fallen lassen: passt die Größe am Boden?
- [ ] **cf20** Zu zweit: Der Mitspieler füllt, trinkt und nutzt den Brunnen-Knopf genauso, die Zahlen stimmen in seinem Fenster.
- [ ] **cf21** Leck (dauert lange): Freiwillig: einen vollen Trinkschlauch liegen lassen. Nach 40 Minuten Spielzeit hat er einen Schluck weniger.

## Automatische Prüfungen

`Tools/archiv-altes-ash/check_crafting_all.sh` (alle Teile von `Tools/archiv-altes-ash/check_crafting.py`), `Tools/archiv-altes-ash/check_inhalte.py alle`, `Tools/archiv-altes-ash/check_crafting_lists.py`, `Tools/archiv-altes-ash/check_quality.py`, `python Tools/archiv-altes-ash/check_recipe_info.py`; Wasser-Behälter in `Tools/archiv-altes-ash/check_water_all.sh` (behaelter, schlauch_leck, brunnen_knopf, brunnen_knopf_host, krug, benutzen).
