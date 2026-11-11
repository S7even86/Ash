# Testlauf Wasser – schwimmen, tauchen, trinken, Krug, Nässe, Kälte, Ausdauer

> **Abgeschlossen 09.10.2026:** über die Abnahme-Seite (Block 4) abgenommen; offen nur Bauen im Flachen (Becken ist kein Gelände → im neuen Tal) und Bandit am Fluss (später). Noch ohne Tag. Haken unten nicht nachgetragen.

Stand: 06.10.2026 (Behälter mit Schlucken aus Crafting Task 10; Fluss und Seen im neuen Tal; 05.10.: Unterwasser-Bild, Eintauchen, Schwimmlage 12 cm, 45 s Luft, Ausdauer 80 s) · Tester: S7even · Karten: `L_AshTests` (Testbecken westlich der Testfläche, 21 m vom Rand) und `L_AshValley_Alt`
(Archiv-Karte, alte Schwimmlage) sowie `L_AshValley` (neues Tal mit 248 Fluss-Abschnitten und 28 See-Streifen; Prüfung dort über `docs/archiv/vor-umps/tests/tal-handtest.md`, ta1/ta6/ta7). Plan: `docs/superpowers/plans/2026-10-04-wasser.md`, Spec:
`docs/archiv/vor-umps/superpowers/specs/2026-10-04-wasser-design.md`. **Angeln ist zurückgestellt** (Vorgabe 04.10.) und fehlt hier. Abhaken auf der Seite
[Ash Testlauf Wasser](https://claude.ai/artifact/YWSEVfYwbFb5MZXXjFEAco) (privat; Quelle `docs/tests/seiten/ash-testlauf-wasser.html`).

Play: 2 Spieler, Listen Server. Bedienung: **kurz E** auf die Wasserfläche = trinken, **E halten (ab 0,5 s)** = alle leeren
Behälter füllen (Trinkschlauch 3, Tonkrug 5, Glasflasche 8 Schlucke; Crafting Task 10). Entfallen: wa7, wa8, wa32 (altes Tal, jetzt ta1/ta6/ta7); wa10 → cf14, wa12 → cf15. Die Nässe steht hinter der Müdigkeit („Müdigkeit 12 · nass 40 %“, ab 10 %).

## Schwimmen und Tauchen
- [ ] **wa1** ins Becken laufen: ab ca. 1,3 m Tiefe schwimmt die Figur · **wa2** am Rand wieder herauskommen (Rampe / Ufer)
- [ ] **wa3** tauchen: Luft reicht 45 s, an der Oberfläche schnell wieder voll · **wa4** Luft leer = Schaden
- [ ] **wa5** Bild unter Wasser (05.10. neu: Färbung, trübe Sicht, Wellen, dunkler mit der Tiefe, dumpfer Ton) – passt es? Farbe/Sichtweite je Wasserfläche im Details-Fenster („Ash|Wasser“) · **wa6** Platscher beim Hineinspringen
- [ ] **wa33** Sprung ins Wasser: man taucht nur noch kurz ein (Kopf ca. 40 cm) – passt die Tiefe? · **wa34** Schwimmlage: Figur liegt 20 cm tiefer im Wasser als vorher – passt die Höhe?
- [ ] **wa35** Übergang an der Wasserlinie: Effekt schaltet hart um, sobald die Kamera unter den Spiegel kommt (auch in der Schulter-Sicht, wenn nur die Kamera eintaucht) – stört das?
- [ ] **wa7** Fluss: an mehreren Stellen hinein, entlang schwimmen, keine „trockenen Lücken“ zwischen den Abschnitten
- [ ] **wa8** Teich: nur 0,5 m tief → man watet, schwimmt nicht (so gewollt? sonst Mulde tiefer graben – Mapbau)

## Trinken und Krug
- [ ] **wa9** kurz E am Wasser: Durst +25, danach 2 s Sperre (keine Animation – fehlt sie dir?)
- [ ] **wa10** E halten: alle Behälter in Inventar und Schnellleiste werden voll (Trinkschlauch 3, Tonkrug 5, Glasflasche 8 Schlucke), leere Krüge werden Glasflaschen, Meldung „Behälter gefüllt.“ · **wa11** ohne Behälter: Meldung „Du hast keinen leeren Behälter dabei.“ (seit Crafting Task 10, 06.10.)
- [ ] **wa12** Behälter über die Schnellleiste trinken: Durst steigt, **ein Schluck weniger** (Zahl am Gegenstand), leer bleibt er liegen und lässt sich nicht mehr benutzen (seit Crafting Task 10)
- [ ] **wa13** voller Rucksack beim Füllen mit leeren Krügen (am Ufer und watend): die neuen Glasflaschen fallen vor die Füße – im Wasser wieder erreichbar?
- [ ] **wa14** beim Schwimmen kann man nicht trinken/füllen (nur stehend oder watend)
- [ ] **wa15** anderes Essen (Fleisch, Beeren) funktioniert wie vorher – das Benutzen läuft jetzt über unsere Figur

## Nässe und Kälte
- [ ] **wa16** waten: Nässe steigt bis 50 % · **wa17** schwimmen: sofort 100 %
- [ ] **wa18** an Land trocknet man in ca. 6 min, direkt am Lagerfeuer in ca. 1 min; die Fackel in der Hand hilft nur wenig
- [ ] **wa19** Winterbad (Jahreszeit Winter, Wasser 3 °C): Körpertemperatur fällt deutlich schneller als an Land – spürbar, aber fair?
- [ ] **wa20** nasse Kleidung wärmt nur halb: nach dem Bad an Land friert man eher als trocken

## Ausdauer im Wasser
- [ ] **wa21** schwimmen kostet Ausdauer (2 je Sekunde), keine Erholung im Wasser · **wa22** schnell schwimmen (Sprint-Taste) kostet 6 je Sekunde
- [ ] **wa23** Ausdauer leer: schnelles Schwimmen geht nicht mehr, die Luft sinkt auch an der Oberfläche (wie beim Tauchen) → raus aus dem Wasser!
- [ ] **wa24** an Land: Ausdauer und Luft erholen sich normal
- [ ] **wa25** Gefühl: 50 s Schwimmen bei voller Ausdauer – zu kurz, zu lang?

## Tod, Speichern, Mitspieler
- [ ] **wa26** im Wasser sterben (ertrinken): nach dem Wiedereinstieg trocken, Ausdauer und Luft normal
- [ ] **wa27** im Wasser speichern und laden (auch mit leerer Ausdauer): Figur schwimmt weiter, Erholung an Land normal (Nässe wird noch **nicht** gespeichert – Paket 8)
- [ ] **wa28** zu zweit: Mitspieler schwimmt, taucht, trinkt und füllt den Krug wie der Host; Nässe-Anzeige stimmt bei beiden

## Welt
- [ ] **wa29** Bauen am Ufer: Bauteile lassen sich am und im flachen Wasser setzen (die Wasserfläche darf nicht stören)
- [ ] **wa30** Bandit am Fluss: verfolgt er dich ins Wasser, sieht er dich watend, schwimmend, tauchend?
- [ ] **wa31** Gegenstand im flachen Wasser (Flussrand, Teich) von oben aufheben – **vermutlich fängt die Wasserfläche das E ab** (Befund der Durchsicht, siehe „Bewusst offen“)
- [ ] **wa32** Schilf und Seerosen stehen noch richtig (Mapbau)

## Automatische Prüfungen (Claude, 04.10.)

Aufruf aller Teile: `Tools/archiv-altes-ash/check_water_all.sh` · einzeln: `Tools/run_check.sh "Tools/archiv-altes-ash/check_water.py <Teil>" ASH-WATERCHECK`

| Teil | Inhalt | Ergebnis |
|---|---|---|
| `becken` | Testbecken: schwimmen, tauchen, 45 s Luft, Schwimmlage (Kopf im Mittel +11 cm), wieder an Land | PASSED |
| `trinken` | kurz E: Durst +25, Sperre 2 s, schwimmend nichts | PASSED |
| `krug` | E halten: 2 leere Krüge werden 2 Glasflaschen mit je 8 Schlucken (seit 06.10.) | PASSED |
| `behaelter` | Trinkschlauch 3 / Tonkrug 5 / Glasflasche 8 Schlucke, Schluck wirkt wie früher ein Krug, leer bleibt liegen, E halten füllt alle (auch Schnellleiste) | PASSED |
| `schlauch_leck` | gemeinsame Leck-Uhr: alle 40 min ein Schluck weniger bei jedem Trinkschlauch (Host, Mitspieler, Werkbank), Tonkrug/Glasflasche nicht | PASSED |
| `brunnen_knopf`, `brunnen_knopf_host` | Knopf „Behälter füllen“ im Brunnen-Fenster füllt beim Mitspieler bzw. Host | PASSED |
| `benutzen` | echtes Benutzen (Glasflasche 8 → 7 Schlucke, auch im Fenster des Mitspielers; Fleisch) bei Host und Mitspieler über die überschriebene Funktion | PASSED |
| `trinken_koop` | Host und Mitspieler trinken, beide +25 | PASSED |
| `naesse` | Waten 50 %, Schwimmen 100 %, Nässe kommt beim Mitspieler an, Trocknen nach Wärmestärke | PASSED |
| `kaelte` | 3-Grad-Wasser kühlt 3-fach schneller, nasse Kleidung wärmt halb, Anzeige | PASSED |
| `ausdauer` | −2 je Sekunde ohne Erholung; leer: Luft −2,5 je Sekunde an der Oberfläche; an Land Erholung | PASSED |
| `tod` | echter Tod: Nässe 0, Schwimm-Zustand zurück | PASSED |
| `sprung` | Sprung aus 4 m: Kopf taucht höchstens 80 cm ein (gemessen 38 cm, vorher 138 cm) | PASSED |
| `unterwasser` | Kamera unter Wasser: Bild-Effekt und Ton an, Farbe/Sichtweite von der Wasserfläche, je Spielfenster getrennt | PASSED |
| `tal_naht`, `tal_ufer`, `tal_koop`, `tal_fluss`, `tal_luft`, `tal_teich` | Fluss: Nähte zwischen den 147 Abschnitten, Ufer, Mitspieler, ganzer Fluss, Luft, Teich (Waten) | PASSED |
| `Tools/archiv-altes-ash/check_water_volumes.py` | jedes Paar (Volume + Fläche) liegt deckungsgleich am Wasserspiegel | PASSED |
| Regression | `check_temperature.py`, `check_survival.py`, `check_combat.py` | PASSED |

## Bewusst offen

- **Wasserfläche fängt den Blick ab** (Durchsicht 04.10.): Zum Trinken blockt die Fläche (64 cm dick) den Interaktions-Strahl. Folge: Dinge am Grund im flachen Wasser lassen sich von oben nicht aufheben, und Banditen sehen eine Figur im tieferen Wasser womöglich nicht. Lösung braucht eine Entscheidung nach dem Handtest (wa13, wa30, wa31): eigener Blick-Strahl fürs Trinken statt blockender Fläche.

- **Angeln** (Angelplätze, Spike auf dem Testbecken) – zurückgestellt.
- **Nässe speichern** – mit Paket 8 (Speichern). **Regen macht nass** – Wetter Schritt 4.
- **Sinken bei leerer Ausdauer** gibt es nicht, nur Luftverlust (ESRPG hält Schwimmer von selbst oben).
- **Trink-Animation am Wasser**, eigenes Nässe-Symbol, Regenfass, eigenes Angel-Modell.
- **Unterwasser:** kein weicher Übergang an der Wasserlinie, andere Geräusche werden unter Wasser nicht gedämpft, keine Lichtmuster (Kaustik). Die Archiv-Karte `L_AshValley_Alt` hat noch die alte Schwimmlage und die alten Nebel-Volumes (ändert sich erst mit einem Neuaufbau).
