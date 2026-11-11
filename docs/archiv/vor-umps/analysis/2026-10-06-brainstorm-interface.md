# Brainstorm Interface – Ideensammlung (06.10.2026)

Anlass: S7even wünscht einen Interface-Vorschlag fürs Spiel. Gewählter Umfang: HUD im Spiel, Menü-Bildschirme,
Hauptmenü/Pause und Gesamt-Stil. Gewählte Form: **Ideensammlung, noch keine Festlegung.** Geschmack (06.10.):
Klassisch Survival (alles sichtbar) + RPG-Stimmung (Rahmen, Pergament, Buch) + Souls-artige Zurückhaltung
(klein, wenig Text). Ausdrücklich nicht gewählt: „schlicht und in der Welt“ (Kingdom Come, Valheim).

Alles hier ist Vorschlag. Entscheidungen fallen in einer späteren Runde (Bilder zum Vergleich, siehe Abschnitt 10).

Grundlagen:
- `LORE/ASH_Konzept_V1_Claude_Handoff.md` Kap. 9 (Inventar), 46 (HUD: klassisch, dauerhaft sichtbar: Leben, Ausdauer,
  Hunger, Durst, Status), Karte (aufdecken durch Erkunden, Questziele ungefähr, Orientierung über Landmarken), Questlog
- `docs/archiv/vor-umps/analysis/2026-10-02-fragenkatalog-wetter.md` E2: Anzeige oben rechts → Ziel Symbol + gefühlte Temperatur, Text weg
- `docs/archiv/vor-umps/analysis/2026-10-05-brainstorm-crafting.md` Nr. 22: Berufe-Aufstieg als Meldung + eigene kleine Übersicht per Taste
- `docs/superpowers/plans/2026-10-06-ash-slice-v2-teil2.md` Paket 13 Task 6: HUD-Optik nur über Kind-Widgets/Materialien,
  keine Logik-Änderung; Hauptmenü-Kind; geplante Fenster `WBP_AshSkillsWindow`, `WBP_AshVote`
- `docs/archiv/esrpg/esrpg-intern.md` (Aufbau `UI_HUD`, Balken `UI_CharacterState`), `docs/archiv/esrpg/esrpg-v4-doku.md` 2.3

---

## 1. Was heute da ist (Ist)

**ESRPG-Standard (aktiv im Spiel):**
- Balkenblock `UI_CharacterState` unten links: Atem, Mana, Leben, Energie, Hunger, Durst (Tick-getrieben)
- Schnellleiste mit 6 Plätzen (`UI_Hotbar`, Tasten 1–6, dieselben Tasten sind Dialog-Antworten)
- Statussymbole oben links (`ActiveStatusEffectsBox`), Ereignis-Meldungen darunter (`EventMessagesBox`),
  aufgehobene Gegenstände unten rechts (`PickedItemsBox`)
- Minikarte (`UI_Minimap`, gerendert über `BP_MapRenderActor`), Karte (`UI_Map`) mit Markierungen
- Quest-Verfolgung (`UI_ActiveQuests`), Interaktionshinweis (`UI_InteractionSwitcher`), Chat, schwebende Texte,
  Namen/Leben über Köpfen (`UI_WorldCharacterState`), Fortschrittskreise in der Welt (`UI_WorldProgressState`)
- Fenster: Inventar, Ausrüstung (`UI_Character`), Herstellung, Bau-Menü, Karte, Tagebuch, Zauberbuch, Fertigkeitsbaum,
  Handel, Dialog, Todesmenü, Pause, Hauptmenü, Sitzungen, Speichern/Laden, Einstellungen (Grafik, Audio, Eingabe)
- Eigenheit: offene ESRPG-Fenster schlucken Tasten → dort nur UI-Knöpfe (Doku-Digest 5.2)
- `ToggleHUD` gibt es schon (HUD komplett aus)

**Eigene Ash-Widgets (6):** `WBP_AshSurvivalInfo` (oben rechts: Tag/Uhr/Wetter, Luft- und gefühlte Temperatur,
Müdigkeit), `WBP_AshSleepFade`, `WBP_AshLumenOption`, Stationsfenster Werkbank/Brunnen/Wasserspeicher (mit Knöpfen
„Reparieren“, „Behälter füllen“).

**Geplant (Plan Teil 2):** Fenster „Fertigkeiten & Berufe“, Aufstiegs-Meldung, Abstimmung `WBP_AshVote`,
Mana-Sicht, HUD-Stil-Überschreibung `WBP_AshHUD_Skin`, Hauptmenü-Kind, Slice-Ende-Bildschirm, Status-Symbole
Unterkühlt/Frierend/Erschöpft/Nass.

**Lücke laut Asset-Inventar:** kein Fantasy-HUD/Icon-Kit in der Bibliothek; `Craft Resources Icons` (≤ 5.4, migrierbar)
und ~43 eigene Icons (AS_Studios) vorhanden.

---

## 2. Leitidee: „dicht, aber still“

Die drei gewählten Vorbilder widersprechen sich nur scheinbar. Zusammen ergeben sie eine klare Haltung:

| Aus | Übernehmen | Weglassen |
|---|---|---|
| Klassisch Survival (ARK, Conan) | Alle Überlebenswerte jederzeit sichtbar; Schnellleiste; Stationen mit eigenem Inventar und Warteschlange; Gewicht sichtbar | Grelle Farben, riesige Balken, Zahlen überall, Bildschirm voller Text |
| RPG-Stimmung (Witcher 3, Dragon Age) | Material-Optik (Eisen, Leder, Pergament, Siegelwachs), Tagebuch als Buch, handgezeichnete Karte, Kapitel-Gefühl | Verspielte Schnörkel, die Platz fressen; Pergament hinter jedem Fenster |
| Souls-artig (Elden Ring) | Zurückhaltung: kleine Leisten, ein Symbol statt drei Wörtern, Waffenwechsel kurz einblenden, Gegner-Leben nur bei Zielerfassung | Rätselhafte Werte ohne Erklärung; versteckte Menüs |

Kurzformel: **Jeder Wert ist immer da, aber klein, ruhig und aus Material der Welt.** Große Dinge (Buch, Karte,
Werkbank) dürfen Stimmung haben, das dauerhafte HUD bleibt schlank.

**Idee mit großem Hebel: HUD-Dichte als Einstellung** („Voll / Schlank / Aus“). Voll = Survival-Spieler sehen alle
Balken mit Zahlen; Schlank = nur Leben/Ausdauer dauerhaft, Hunger/Durst/Temperatur blenden sich ein, wenn sie
kritisch werden oder sich ändern; Aus = nur Interaktionshinweis. Das löst den Geschmacks-Spagat für dich und für
spätere Spieler, kostet aber Disziplin: jedes Element braucht ein „wann zeige ich mich“-Verhalten.

---

## 3. HUD im Spiel – Ideen je Element

| Element | Ideen | Bezug / Hinweis |
|---|---|---|
| **Leben, Ausdauer** | Zwei schmale Leisten unten links (oder oben links, Souls-Lage), Eisenrahmen, Füllung mattrot / mattgelb; Ausdauer pulsiert kurz, wenn leer (Soulslike-Kampf braucht das) | `UI_CharacterState` liefert die Werte schon |
| **Hunger, Durst** | Klein unter Leben/Ausdauer als Symbole mit Ring-Füllung (Brot, Tropfen) statt langer Balken; bei < 25 % wird der Ring rot und wächst leicht | Konzept 46 verlangt dauerhaft sichtbar |
| **Temperatur, Nässe** | Ein Thermometer-Symbol mit gefühlter Temperatur (laut E2 beschlossen), daneben Tropfen-Symbol für Nässe; Zustände Frierend/Unterkühlt als Statussymbol mit Rahmen in Eisblau | Ash-Werte aus `AC_AshTemperature`, `AC_AshWater` |
| **Müdigkeit** | Augenlid-Symbol, das sich mit der Müdigkeit schließt; keine Zahl | `AC_AshFatigue`; heute Teil von `WBP_AshSurvivalInfo` |
| **Tag, Uhr, Wetter** | Beschluss E2: Symbol + gefühlte Temperatur statt Text; Idee: kleiner Sonnen-/Mondbogen (Tagesverlauf) oben rechts, Wetter als Symbol daneben; Datum nur im Tagebuch | bis Slice-Ende zusätzlich volle Anzeige zum Testen |
| **Welt-Mana** | Kein persönlicher Pool, also kein Balken wie ESRPG-Mana. Idee: in der Mana-Sicht erscheint am Bildschirmrand ein Glut-/Runen-Rahmen, dessen Helligkeit das Mana der Region zeigt; außerhalb der Mana-Sicht kein HUD-Element | Spec §Zauber, Plan Teil 2 Task 3; ESRPG-Mana-Leiste umdeuten |
| **Siegel-Zustand** | Rahmen-Material des HUD reagiert auf den Zustand der Region: intakt = sauberes Eisen, geschwächt = Risse mit Glut. Das ist das stärkste „nur in Ash“-Element: Das Interface selbst zeigt, dass die Welt bröckelt | Weltzustand aus Plan Teil 2 (Data Layers, 0005); nur Optik, keine Logik |
| **Schnellleiste** | 6 Plätze als Gürtel: Lederstreifen mit Schnallen; Idee: nur beim Wechseln kurz voll einblenden, sonst nur der aktive Platz (Souls); „Voll“-Dichte zeigt immer alle 6 | `UI_Hotbar`; Ich-Sicht: Leiste bleibt (Hand/Werkzeug sieht man eh) |
| **Kompass statt Minikarte** | Konzept sagt: Karte durch Erkunden aufdecken, Orientierung über Landmarken. Eine Minikarte widerspricht dem. Idee: schmaler Kompass-Streifen oben Mitte mit Himmelsrichtungen, eigenen Markern, Grab, Mitspielern; keine Gegner | ESRPG `UI_Minimap` kann ausgeblendet bleiben; Kompass = eigenes kleines Widget (Spieler-Yaw + Marker-Winkel) |
| **Interaktionshinweis** | Punkt in der Mitte (Ich-Sicht braucht ihn), bei Ziel: Name + Taste in einer Zeile, Material-Optik wie ein Holzschild; ESRPG-Umschalter für mehrere Aktionen bleibt | `UI_InteractionSwitcher` |
| **Zielerfassung** | Gegner-Leben nur bei Zielerfassung, als Bogen am Gegner, nicht als Balken oben; Haltung aus Souls | `AC_AshLockOn`, `UI_WorldCharacterState` |
| **Mitspieler (Koop 4)** | Links oben kleine Kacheln: Name, Leben, Zustand (Frierend, Nass, Verletzt), Entfernung; bei Abstimmung Hand-Symbol | ESRPG hat Namen über Köpfen; Kacheln wären neu |
| **Meldungen** | Ereignis-Meldungen als kurze Zeilen in Serifenschrift, die wie Tinte eintrocknen (ausblenden), nicht mittig, sondern unten links über den Balken; Aufstiegs-Meldung (Beruf, Fertigkeit) mit Siegel-Stempel | `AddEventMessage`, `WBP_AshSkillUpToast` |
| **Aufgehobenes** | Unten rechts bleibt (ESRPG), Icon + „×3“, kleine Schrift | `PickedItemsBox` |
| **Quest-Verfolgung** | Rechts: nur der aktive Schritt in einer Zeile, Ziel „ungefähr“ (kein Pfeil, nur Richtung auf dem Kompass als Kreis) | Konzept: Questziele ungefähr markiert |
| **Zustandseffekte** | Statussymbole oben links wie heute, aber einheitliche Form (runde Eisenmünzen), Reihenfolge fest: Kälte, Nässe, Hunger, Durst, Müde, Vergiftet | Ash-Symbole aus `Craft Resources Icons` / eigene |
| **Ich-Sicht / Dritte Person** | Gleiches HUD, in der Ich-Sicht etwas weiter zum Rand (mehr freier Blick), weil Hand und Werkzeug schon unten rechts stehen | `AC_AshCameraMode`; Prüfung im Bild später |

---

## 4. Menü-Bildschirme

| Fenster | Ideen |
|---|---|
| **Inventar** | Gewicht als Waage-Leiste oben (Zahl klein); Plätze als Lederfächer; Rucksack-Typen (Rucksack, Köcher, Satteltasche) als eigene Fach-Gruppen; Qualität (einfach/gut/meisterhaft) als Rahmenfarbe des Gegenstands, nicht als Text; Haltbarkeit als Abnutzung auf dem Icon (ESRPG-Haltbarkeitsbalken bleibt darunter) |
| **Ausrüstung** | Figur als Zeichnung mit Trefferzonen (Kopf, Rumpf, Arme, Beine), je Zone Zustand der Rüstung; Schichten (Kleidung unter Rüstung) als zwei Ringe; rechts kompakt: Kälteschutz, Hitzeschutz, Gewicht, Beweglichkeit. Konzept Kap. 9 fast 1:1 |
| **Herstellung** | ARK-Gefühl bleibt (Stationen mit Inventar, Warteschlange); Optik: Werkbank-Platte von oben, Rezepte als Karten mit Materialliste, fehlende Materialien ausgegraut mit „fehlt 2“; Berufe-Fortschritt als kleine Leiste im Stationsfenster; Reparatur-Knopf wie heute |
| **Karte** | Handgezeichnet, nur erkundete Teile sichtbar (Nebel als Pergament-Rand, nicht als schwarze Fläche); gekaufte Karten legen Umrisse frei; Kartenfragmente als Puzzlestücke; eigene Marker mit Tintenstift; Grab, Lager, Mitspieler; Questziele als Kreis „hier ungefähr“. Technisch: ESRPG `UI_Map` + Aufdeck-Maske (neu) |
| **Tagebuch** | Ein echtes Buch mit Reitern am Rand: Hauptquest, Nebenquests, Siedlung, Orden, Erkundung, Fraktionen, Hinweise, Notizen (Konzept Questlog). Gefundene Hinweise werden eingeklebt (Zettel, Skizzen). Links Text, rechts Platz für Kartenausschnitt oder Skizze |
| **Fertigkeiten & Berufe** | Wie geplant ein Fenster, zwei Reiter; Optik: Handwerksbuch, Stufen als Siegel-Stempel, nächste Vorteile grau sichtbar (Vorfreude) |
| **Zauberbuch** | Da Mana aus der Welt kommt: „Buch der Siegel“ statt Zauberliste; wenige Seiten, jede gefunden; Heilung als erste Seite; Hinweis auf benötigtes Welt-Mana statt Mana-Kosten |
| **Handel** | Zwei Spalten wie ESRPG, Münzen als Stapel-Symbol, Ruf des Händlers als kleine Zeile (später) |
| **Dialog** | Text unten in breitem Pergament-Streifen, Antworten 1–6 darunter; Abstimmung: Antwort mit Hand-Symbol und „3/4 zugestimmt“; Kamera-Letterbox dezent |
| **Bau-Menü** | Rad oder Raster? Idee: Raster mit Kategorie-Reitern (Fundament, Wand, Dach, Einrichtung), Vorschau-Bild je Teil, benötigte Materialien in einer Zeile; Flagge/Banner als eigener Reiter (Land-Anspruch) |
| **Todesbildschirm** | Ruhig: dunkles Bild, Ort des Grabes als Text („am Fluss nördlich des Dorfes“), Knopf „Aufwachen“; Grab erscheint auf Kompass und Karte |

---

## 5. Hauptmenü, Pause, Einstellungen

- **Hauptmenü:** Standbild oder langsame Kamerafahrt durch das Tal (Level Sequence), Titel in Serifenschrift,
  darunter senkrecht: Weiterspielen (letzter Stand), Neues Spiel, Laden, Koop beitreten, Einstellungen, Beenden.
  Keine Kacheln, kein Netzwerkstatus-Geblinke.
- **Koop beitreten:** Steam-Freunde zuerst, dann Sitzungs-Liste (ESRPG `UI_SessionsMenu`); Spielstand-Name und
  Spielerzahl sichtbar; „Einladen“ aus der Pause heraus.
- **Pause:** schmale Liste rechts, Spiel läuft gedimmt weiter (Koop); Knöpfe: Weiter, Tagebuch, Karte,
  Fertigkeiten & Berufe, Einstellungen, Speichern (nur Host), Verlassen. Dazu Spielerliste mit Zustand.
- **Einstellungen, Ash-eigene Seite:** HUD-Dichte (Voll/Schlank/Aus), Sichtfeld Ich-Sicht (Schieber 70–110),
  Kameramodus merken, Kompass an/aus, Untertitel/Textgröße, Sprache (Deutsch/Englisch), Lumen (gibt es).
- **Slice-Ende-Bildschirm:** Siegel-Symbol, drei Zeilen Text, „Danke fürs Testen“, Knopf zur Rückmeldung
  (öffnet Testseite im Browser oder zeigt einen Code).

---

## 6. Gesamt-Stil – drei Richtungen für die Bildrunde

Noch keine Wahl. Für die spätere Bildrunde drei Richtungen, die zu Ash passen; alle „dicht, aber still“:

| Richtung | Material | Farben | Schrift | Stimmung |
|---|---|---|---|---|
| **A „Asche und Glut“** | Dunkles, geschmiedetes Eisen, feine Risse, Glut-Akzente | Anthrazit, Aschgrau, Glutorange sparsam, Eisblau für Kälte | Serifen-Kapitälchen für Titel, ruhige Grotesk für Werte | Düster, Siegel-Lore sichtbar; Rahmen reagiert auf Weltzustand |
| **B „Pergament und Siegelwachs“** | Leder-Rahmen, Pergament-Flächen, Wachs-Siegel als Knöpfe | Warmes Braun, Elfenbein, Dunkelrot, Gold sparsam | Serife mit Charakter, handschriftliche Akzente im Tagebuch | Witcher/Dragon Age; wärmer, erzählerisch |
| **C „Schlichtes Eisen“** | Dünne Metalllinien, kaum Fläche, viel Transparenz | Fast nur Grau und Weiß, eine Akzentfarbe | Eine Grotesk, Kapitälchen | Souls-Zurückhaltung; das Bild der Welt bleibt Chef |

Mischformen sind möglich (z. B. A fürs HUD, B für Buch und Karte). Für alle gilt:
- **Schrift:** zwei Familien höchstens; Umlaute und Ligaturen prüfen; Englisch braucht ~30 % mehr Platz, Deutsch
  lange Wörter → Textfelder mit Umbruch, keine festen Breiten.
- **Farbcode fest:** Leben rot, Ausdauer gelb, Hunger ocker, Durst blau, Kälte eisblau, Hitze orange, Welt-Mana
  glut/violett; Qualität einfach grau, gut grün, meisterhaft gold.
- **Symbole:** eine Linienstärke, eine Perspektive; Quelle `Craft Resources Icons` (migrieren) + eigene Icons;
  Lücke Fantasy-HUD-Kit bleibt (kaufen oder selbst bauen).
- **Ton:** Interface-Klänge aus der Welt (Pergament, Leder, Eisen, Tinte), kein Piepen.

---

## 7. Was Ash besonders machen könnte (USP-Ideen fürs Interface)

1. **Das HUD zeigt den Zustand der Welt.** Rahmen und Kompass bröckeln, wenn das Siegel schwächelt, heilen,
   wenn es geschützt ist. Niemand muss eine Zahl lesen, um zu wissen, dass die Region kippt.
2. **Mana-Sicht als eigener Bildschirm-Modus.** Post-Process plus Runen-Rahmen, Welt-Mana als Glut am Rand,
   Quellen in der Welt leuchten; HUD-Werte blenden aus, nur Mana-Dinge bleiben.
3. **Tagebuch als Beweis-Buch.** Hinweise aus der Questkette (Auftraggeber, Ruine, General) werden als
   Fundstücke eingeklebt; die Gruppe liest dasselbe Buch (geteilter Story-Fortschritt).
4. **Karte, die ehrlich bleibt.** Nur Erkundetes, gekaufte Karten als grobe Umrisse, Questziele als Kreise.
   Zusammen mit Kompass statt Minikarte fühlt sich das Tal größer an.
5. **Abstimmung am Lagerfeuer.** Gruppen-Entscheidungen als Rat-Bild: alle Spieler als kleine Figuren,
   erhobene Hand bei Zustimmung, 60-s-Uhr als Kerze.
6. **HUD-Dichte wählbar.** Ein Schalter deckt Survival-Spieler und Souls-Spieler ab.
7. **Sichtbare Ausrüstung statt Symbol-Flut.** Wenn Gürtel/Köcher/Werkzeug am Charakter hängen (Konzept Kap. 9),
   kann die Schnellleiste im Modus „Schlank“ meist verschwinden.

---

## 8. Chancen und Grenzen mit ESRPG (ehrlich)

- **Stil-Pass ist der sichere Weg:** Kind-Widgets, Texturen, Farben, Schriften tauschen, keine Logik anfassen
  (Plan Paket 13). Das deckt Richtung A/B/C für alle ESRPG-Fenster ab.
- **Neue Elemente sind eigene Widgets:** Kompass, Mitspieler-Kacheln, Welt-Mana-Rahmen, Karten-Aufdeckmaske,
  Buch-Tagebuch mit eingeklebten Hinweisen. Aufwand jeweils klein bis mittel, Karten-Aufdecken mittel bis groß
  (Maske speichern, Koop-Synchronisation).
- **`UI_HUD` ist groß und zentral.** Änderungen dort nur über Durchreichungen (`BPI_HUD_Game`), eigene Dinge als
  Kind-Widgets hinzufügen, nicht die Wurzel umbauen (Doku-Digest 2.3, `esrpg-intern.md`).
- **Balken laufen über Tick.** Ring-Symbole statt Balken sind rein optisch, Werte kommen weiter aus den
  `UI_CharacterState`-Funktionen; Umbau klein.
- **Fenster schlucken Tasten.** Alles in Fenstern über Knöpfe lösen (bekannt aus Crafting).
- **Gamepad/Konsole** ist P2; Layout trotzdem so planen, dass Reiter und Listen mit Steuerkreuz gehen (kein
  Verlust, wenn man es jetzt mitdenkt).
- **Lokalisierung von Tag 1:** String Tables, keine Texte in Widgets einbrennen; Textfelder mit Umbruch.
- **Reihenfolge-Risiko:** Berufe-Fenster (Crafting Task 11/12) und Fertigkeiten-Fenster (Paket 9) werden *vor*
  Paket 13 gebaut. Ohne Stil-Vorgabe entstehen sie im Werkbank-Stil von heute und müssen später nachgezogen
  werden. Empfehlung: Stil-Entscheidung (Bildrunde) **vor** diesen Fenstern, Umsetzung des HUD-Stils kann
  trotzdem in Paket 13 bleiben.

---

## 9. Vorbilder – was wir uns konkret abschauen

| Spiel | Abschauen | Nicht abschauen |
|---|---|---|
| ARK | Stationen mit eigenem Inventar und Warteschlange, Gewicht sichtbar, Statussymbole | Zahlenwüste, grelles HUD |
| Conan Exiles | Schnellleiste als Gürtel, Ausrüstungsfenster mit Figur, Baumenü-Raster | Dichte Icon-Reihen |
| Witcher 3 | Tagebuch/Bestiarium als Buch, Karte mit Zeichnungsstil, Meditations-/Zeit-Anzeige | Fragezeichen-Flut |
| Dragon Age (Inquisition) | Kodex-Einträge, Reiter-Logik, Rat-/Entscheidungs-Szenen | Taktik-Overlays |
| Elden Ring | Leisten klein oben links, Waffenwechsel kurz einblenden, Gegner-Leben am Ziel | Fehlende Erklärungen |
| Kingdom Come | Kompass-Streifen, Zustand des Helden als Symbole, Karte handgezeichnet | Sehr ausgedünntes HUD (nicht gewählt) |
| Valheim | Wetter/Temperatur-Symbole, Ereignis-Zeilen in Serifenschrift, Minimalismus bei Meldungen | Pixel-Optik |
| Green Hell / The Long Dark | Status-Ringe, Nässe/Kälte-Rückmeldung, Zustände am Körper | Simulationsdichte |

---

## 10. Offene Fragen für die nächste Runde (noch nicht entscheiden)

**Bildrunde 06.10. (Seite „Ash Interface Bildrunde“):** A/B/C gefielen S7even nicht wirklich, Richtung ist The Witcher 3 (Anordnung, Menüs, Stimmung; nicht die Bronze-Optik). Daraus Entwurf **D „Dunkel und edel“**: Leben oben links ohne Beschriftung, Questziel oben rechts, Schnellwahl unten rechts, Gegner-Leben über dem Kopf, Inventar mit Figur und Raster. Eigene Formen und Schriften, keine Kopie.

**Zweite Bildrunde 06.10. abends (auf Wunsch „mind. 15, kreativ“):** 16 weitere Richtungen E–T auf derselben Seite, je mit eigenem Einfall und drei Anordnungen (oben = A/B/C, wie D = Witcher-Art, alles unten): E Glut unter Asche (atmende Glutfugen), F Runenstein (Runenzeile im Kompass), G Mönchs-Chronik (Pergament, rote Rubriken, Zeigefinger), H Kartographen-Tisch (Schraffur, Sepia, alles unten), I Jägerzeichen (Holz, Knochen, Gürtel an Schnur), J Nebelglas (Milchglas, Anordnung D), K Schmiedefeuer (Nieten, flüssiges Metall, unten), L Blutsiegel (Wachssiegel an jedem Fenster), M Wandteppich (Gewebe, Goldborte, Fransen), N Mondsilber (Filigran, Anordnung D), O Knochen und Sehne (Steinzeitstufe, unten), P Obsidian (Fasen, violettes Welt-Mana, Anordnung D), Q Tarot (Kartenfächer als Gürtel), R Tuschewasser (Tusche, roter Stempel, unten), S Sternenkarte (Sternbild-Linie, Anordnung D), T Holzschnitt (schwarz auf Elfenbein). **Nachtrag (S7even: „sehen vom Layout alle fast gleich aus, sei kreativer“):** jede Variante E–T bekam eine eigene Anordnung: E Säulen am Bildrand, F zwei Spalten mit senkrechtem Kompass, G Bildnis mit Ringen oben links, H Kartusche unten links, I Beutel unten rechts, J Linien am unteren Rand, K alles unten, L Medaillon unten Mitte mit Gürtelbogen, M Banner oben, N Schein um den Kopf der Figur + Bodenring, O Körpersilhouette mit Zonen, P Waben, Q Kartenfächer unten rechts, R nur Schrift (große Ziffern, Textliste), S Astrolabium um die Bildmitte, T durchgehende Leiste. Je Variante Knöpfe „Gefällt mir / Geht so / Nein“ + Notiz (db-Sammlung `bewertung`, Dokument je Buchstabe), Gesamtwahl als Auswahllisten.

**Dritte Bildrunde 06.10. nachts (S7even: „auch alles kagge. schau dir doch mal von the witcher 3, ark usw alles genau an“):** 28 Spiele angesehen, Notizen in `docs/reference/hud-vorbilder.md` (Tabelle + 10 Regeln). Neue Seite „Ash Interface Runde 3“ (https://claude.ai/artifact/RxBN5sQX6e3k8t2Q1Ci7Yr): 18 Vorschläge, jeder setzt die Anordnung **eines** Spiels in Ash um, mit Skizze des Vorbilds: 1 Hexer (Witcher 3), 2 Barbar (Conan), 3 Insel (ARK Ascended), 4 Wikinger (Valheim), 5 Der Befleckte (Elden Ring), 6 Heinrich (KCD2), 7 Drachenblut (Skyrim), 8 Revolverheld (RDR2), 9 Jäger (MH Wilds), 10 Flammgeborener (Enshrouded), 11 Erweckter (Dragon's Dogma 2), 12 Aloy (Horizon FW), 13 Eivor (AC Valhalla), 14 Siedler (New World), 15 Prospektor (Icarus), 16 Waldläufer (Sons of the Forest), 17 Kratos (GoW Ragnarök), 18 Samurai (Ghost of Tsushima). Urteile in db `bewertung` (n01–n18), Gesamtwahl in `wahl/runde3` (erste, zweite, dichte, notizen).

**Urteile Runde 3 (06.10., 21:50):** Gefällt mir: 1 Hexer (Witcher 3), 2 Barbar (Conan), 3 Insel (ARK Ascended), 5 Der Befleckte (Elden Ring), 10 Flammgeborener (Enshrouded), 12 Aloy (Horizon), 15 Prospektor (Icarus); nachträglich im Chat: Palworld „auch cool“. Geht so: 4 Wikinger (Valheim), 14 Siedler (New World), 16 Waldläufer (Sons of the Forest), 18 Samurai (Ghost). Nein: 6 Heinrich (KCD2), 7 Drachenblut (Skyrim), 8 Revolverheld (RDR2), 9 Jäger (MH Wilds), 11 Erweckter (DD2), 13 Eivor (AC Valhalla), 17 Kratos (GoW). Keine Notizen, keine Gesamtwahl.

**Muster:** Gefällt: dichte, informative HUDs mit Zahlen an den Werten (Horizon, Enshrouded, ARK, Icarus, Palworld), immer eine sichtbare Schnellleiste bzw. Gegenstandsliste, Quest sichtbar (meist rechts, Titel farbig + Ziel weiß), Status als runde Symbole, Kompass dünn oben Mitte, Gruppe sichtbar (Palworld-Liste oben links). Werte oben links (W3, Conan, Elden, Horizon) oder unten bei der Schnellleiste (ARK, Enshrouded, Icarus, Palworld) sind beide ok. Abgelehnt: minimale oder versteckte HUDs (Skyrim, DD2, KCD2, Ghost nur mittel), Kompass-Rad unten links (RDR2, MH), Boss-Leiste oben Mitte (GoW), Quest groß oben links (ACV). → Drei Synthesen gebaut: 19 „Hexer-Grundriss mit Survival-Dichte“ (Werte oben links), 20 „Lagerleiste“ (Werte unten um die Berufsstufe), 21 „Gefährten“ (Palworld-Art: Gruppe oben links, Werte mit Zahlen unten links). Wahl offen.

**Fenster-Runde 06.10. nachts (Seite „Ash Interface Fenster“):** Menüs von 11 Spielen angesehen (Notizen am Ende von `docs/reference/hud-vorbilder.md`). 16 Vorschläge, je Fenster vier Anordnungen in Hexer-Optik: Inventar 1 Hexer (W3: Kopfzeile, Raster + Tooltip, große Figur, Plätze beidseitig, Vitalität rechts unten), 2 Barbar (Conan: drei Kästen mit roten Kopfbalken, Herstellen gleich im Inventar), 3 Insel (ARK: Werte als Leisten mit Zahl und +, Figur rechts, Schnellleiste unten), 4 Siedler (Palworld: beschriftete Plätze, Berufsabzeichen, Werteliste); Tagebuch 5 Hexer (W3: Liste · Ziele · Erzähltext, Zettel im Hintergrund), 6 Flammgeborener (Enshrouded: Karte mit Abzeichen, Belohnung, Rautenkette), 7 Reisetagebuch (RDR2: Buch mit Skizze, Handschrift, eingeklebtem Zettel, Reitern), 8 Aloy (Horizon: Kategorien · Quests · Detail mit Kartenausschnitt); Karte 9 Hexer (W3: Pergament, Wappen, Infokasten, Legende, dunkle Ränder), 10 Der Befleckte (Elden Ring: Tinte, Wolken, Kompassrose, nur eine Hinweiszeile), 11 Heinrich (KCD2: gemalt, Schriftbänder, Filterliste mit Zählern, Notiz „hier ungefähr“), 12 Insel (ARK: Gitter mit Koordinaten, Anzeigen/Verbergen, Tod-Marker); Werkbank 13 Hexer (W3-Schmied: Bauplanliste mit Status, Zutatenreihe, Wertekasten), 14 Flammgeborener (Enshrouded: Textliste mit Rauten, großes Feld mit Ressourcenzeilen), 15 Barbar (Conan-Station: Rucksack · Lagerfeuer mit Brennstoff · Rezepte + Warteschlange), 16 Siedler (Palworld: Rezeptraster, Mengenwähler, „Produktion starten“, Warteschlange senkrecht, „Mara arbeitet hier“). Urteile in db `bewertung` (i1–i4, t1–t4, k1–k4, w1–w4), Wahl je Fenster in `wahl/fenster` (inventar, tagebuch, karte, werkbank, notizen).

**Urteile Fenster-Runde (06.10., 23:07):** Inventar: 1 Hexer ja, 2 Barbar mittel, 3 Insel mittel, 4 Siedler ja. Tagebuch: 5 Hexer ja, 6 Flammgeborener ja, 7 Reisetagebuch mittel, 8 Aloy ja. Karte: 9 Hexer ja, 10 Der Befleckte mittel, 11 Heinrich mittel, 12 Insel ja. Werkbank: 13 Hexer ja, 14 Flammgeborener ja, 15 Barbar ja, 16 Siedler mittel. Kein Nein, keine Notizen, keine Wahl je Fenster. → je Fenster eine Synthese gebaut (17 Inventar = W3 + Palworld, 18 Tagebuch = W3 + Enshrouded + Horizon, 19 Karte = W3 + ARK, 20 Werkbank = W3 + Enshrouded + Conan), Wahl offen.

**Urteile Synthesen Fenster (06.10., 23:18):** 17 Inventar ja, 18 Tagebuch mittel, 19 Karte ja, 20 Werkbank ja. **Entschieden:** Inventar = 17, Karte = 19, Werkbank = 20, Tagebuch = 18 ohne Kartenausschnitt (23:40). Vorgabe ausgeschrieben in `docs/proposals/2026-10-06-interface-vorgabe-fenster.md`.

**Fenster-Runde 2, 07.10. nachts (Seite „Ash Interface Fenster 2“):** Vorbilder für Fertigkeiten, Dialog, Handel, Bauen, Beute, Tod und Zauber angesehen (Notizen am Ende von `docs/reference/hud-vorbilder.md`). 20 Vorschläge in Hexer-Optik: Fertigkeiten 1 Wikinger (Valheim-Liste mit Leisten, rechts Vorteilskarte), 2 Hexer (W3: drei Spalten mit Rautenkette), 3 Aloy (Horizon: sechs Banner mit Rauten, Berufe grün); Dialog 4 Hexer (W3: Balken, Antworten nummeriert, Zeitbalken, Abstimmungskasten oben rechts), 5 Heinrich (KCD2: Schriftbänder mit Fertigkeit, Hände + Kerze), 6 Rat am Feuer (Horizon/DA-Rad, Porträts im Kreis mit erhobener Hand); Handel 7 Hexer (W3-Shop: zwei Raster, Preis „13 (182)“), 8 Heinrich (KCD2-Listen mit Spalten, Fußzeile Du/Händler/Verkaufen/Kaufen/Zahlen, Waage für späteres Feilschen), 9 Drachenblut (Skyrim-Liste, „Wie viele?“); Bauen 10 Barbar (Conan-Raster mit Werkstoffen und Zählern, Flaggen-Hinweis), 11 Wikinger (Valheim-Brett mit Reiterzählern, Materialien rechts, Flaggen-Warnung), 12 Siedler (Palworld-Rad); Beute 13 Flammgeborener (zwei Kästen mit Tausch, Grab = Inventar + Schnellleiste), 14 Barbar (Conan-Schnellplündern neben dem Zielpunkt, Grab-Kasten mit Restzeit), 15 Wikinger (Truhe als Brett unter dem Inventar); Tod 16 Der Befleckte (Elden: „GEFALLEN“ auf Band, Zeile zu Grab und Aufwachen), 17 Siedler (Palworld/Valheim: Raute, Zähler, Knopf „Aufwachen · Bettrolle“), 18 Insel (ARK: Karte mit Grab und Aufwachpunkten, Liste rechts); Zauber 19 Drachenblut (Skyrim-Liste nach Schulen, Karte rechts), 20 Buch der Siegel (Buchform wie Reisetagebuch). Urteile in db `bewertung` (f1–f3, d1–d3, h1–h3, b1–b3, k1–k3, t1–t3, z1–z2), Wahl je Fenster in `wahl/fenster2`.

**Urteile Fenster-Runde 2 (07.10., 08:56):** Fertigkeiten 1 ja, 2 mittel, 3 nein. Dialog 4 ja, 5 nein, 6 mittel. Handel 7 ja, 8 ja, 9 mittel. Bauen 10 ohne Urteil, 11 ja, 12 ja. Beute 13 ja, 14 mittel, 15 ja. Tod 16 ja, 17 ja, 18 mittel. Zauber 19 ja, 20 mittel. Keine Notizen, keine Wahl je Fenster. **Entschieden 07.10., 09:05 (Nachfrage im Chat):** Fertigkeiten = 1 Wikinger, Dialog = 4 Hexer mit Abstimmungskasten, Handel = 7 Hexer-Shop, Bauen = 10 Barbar-Raster (das unbewertete), Kiste und Beute = 13 zwei Kästen, Tod = 16 mit dem Knopf aus 17, Zauberbuch = 19 Drachenblut. Vorgabe: Teil 2 in `docs/proposals/2026-10-06-interface-vorgabe-fenster.md` (§7–§14).

**Menü-Runde, 07.10. vormittags (Seite „Ash Interface Menüs“):** Hauptmenüs, Pause, Einstellungen, Beitreten und Abspann von 13 Spielen angesehen (Notizen am Ende von `docs/reference/hud-vorbilder.md`). 14 Vorschläge in Hexer-Optik: Hauptmenü 1 Hexer (W3-Band links mit Siegel, Liste, letzter Stand unter Weiterspielen), 2 Heinrich (KCD2: Szene voll, Liste rechts in Serife auf Schriftband, Tipp links), 3 Der Befleckte (Elden: dunkel, Titel groß mittig, kurze Liste); Pause 4 Hexer (Band mit Liste, Gruppe und Einladen, Spiel läuft weiter), 5 Flammgeborener (Enshrouded: schlichte Liste oben links in drei Gruppen, Latenz unten), 6 Aloy (Horizon: Liste unten links, Gruppen-Chips oben rechts); Einstellungen 7 Hexer (Band mit Kategorien, Zeilen mit Wert und Balken), 8 Flammgeborener (Enshrouded/Horizon: Reiter Q/E, ‹ Wert ›, HUD-Dichte als drei Felder, Erklärkasten rechts), 9 Der Befleckte (Elden: Symbol-Reiter, wenige Zeilen, Erklärzeile unten); Koop 10 Flammgeborener (Enshrouded: Weltenliste Freunde/Öffentlich mit Filterkasten), 11 Waldläufer (SOTF/Valheim: Kasten Welt eröffnen / Beitreten, Leiste unten), 12 Steam-Freunde zuerst (Freundesliste mit Beitreten/Einladen, Einladungscode wie Palworld); Slice-Ende 13 Siegel (Titel, Siegel groß, drei Zeilen, Rückmeldung/Weiterspielen/Hauptmenü), 14 Hexer-Abspann (Zeichnung links, laufende Rollen rechts). Urteile in db `bewertung` (m1–m3, p1–p3, e1–e3, k1–k3, s1–s2), Wahl je Bildschirm in `wahl/menues`.

**Urteile Menü-Runde (07.10., 10:16):** Hauptmenü 1 ja, 2 mittel, 3 ja. Pause 4 ja, 5 mittel, 6 ja. Einstellungen 7 ja, 8 ja, 9 mittel. Koop 10 mittel (Notiz: „zu transparent, man kann nichts lesen“), 11 mittel, 12 ja. Slice-Ende 13 ja, 14 mittel. **Entschieden 07.10., 10:25 (Nachfrage im Chat):** Hauptmenü = 1 Hexer-Band, Pause = 4 Hexer-Band mit Gruppe, Einstellungen = 8 Flammgeborener (Reiter + Erklärkasten), Koop beitreten = 12 Steam-Freunde zuerst (zweiter Schritt „Welt eröffnen“ aus 11), Slice-Ende = 13 Siegel. Vorgabe: Teil 3 (§15–§20) in `docs/proposals/2026-10-06-interface-vorgabe-fenster.md`. **Damit sind HUD und alle Bildschirme des Slices festgelegt.** **Regel aus der Notiz zu 10:** Kästen über der hellen Titelszene müssen deckender sein (mindestens 85 %), halbdurchsichtig nur über abgedunkelter Welt.

**Prüfung der Vorgaben, 07.10. 10:40–11:10 (Workflow, 17 Agenten):** fünf Prüfer (innere Widersprüche, Abgleich Spec/Plan, ESRPG-Machbarkeit, Lücken, Maße) fanden 60 Beanstandungen, 36 nach Dedup, 12 verifiziert: 10 bestätigt, 2 widerlegt (Bettrolle als Wiedereinstieg ist Spec-Ziel; Welt-Mana-Anzeige ist bewusst offen). Eingearbeitet: Fußzeilen-Regel präzisiert (Fenster-Widget fängt Tasten selbst ab, jede Aktion auch als Knopf); Tastenkonflikte Q/E (Enter Benutzen, Leer Marker setzen, Mana-Sicht nur im HUD); Pause: Speicher-Sperre CanSaveHere, Laden als Host im Koop (Paket 8); Tod: Zustand „Am Boden“ (AC_AshDowned, 30 s) vor dem Band, Welt läuft weiter; Einstellungen: Schadenszahlen, Wetter-Effekte/Bildschirmtropfen, Welt-Werte (Wetter-Häufigkeit, Sturm, Tageslänge) beim Welt-Eröffnen; HUD: fünfter Statuskreis Müdigkeit + Zustandssymbole (ActiveStatusEffectsBox); Grab = BP_LootContainer, MakeDeathLoot ohne Ausrüstung überschreiben; Tagebuch: keine DT_Quests in ESRPG → DT_AshQuestInfo (Plan Teil 2 nachziehen); neuer §14 Schlafen und Nacht überspringen; Verbindungsabbruch (BP_AshGameInstance) und Verlassen während der Abstimmung. Zweiter Durchgang (24 Skeptiker, 11:10–11:25): 17 bestätigt, 2 schon durch den ersten Durchgang erledigt (Chat, Speicher-Sperre), 5 widerlegt (Reparieren-Reiter ist bewusst der bestehende Knopf; FOV 70–110 vs. Konsole 60–130 ist kein Widerspruch, die Konsole ist Testwerkzeug; 2560/3840-Umrechnung unnötig, UMG skaliert nach der kürzeren Seite mit 1080 = 1,0; Bedingungs-Etikett nur an sichtbaren Antworten ist deckungsgleich mit ESRPG; Avatar-Größen stammen aus den gewählten Entwürfen). Eingearbeitet: Schriftgrößen im HUD (Grundgröße 1 em = 1 % = 19 px, Untergrenze 0,8 %) und em-Basis in der Fenster-Vorgabe (Teil 3 auf em umgestellt); Erzählschrift Cormorant Garamond in HUD §3; Dichte in HUD als entschieden markiert; angeheftetes Rezept als HUD-Zeile unter der Quest (WBP_AshPinnedRecipe); Reiter immer mit Tab/Shift+Tab, Q/E nur für Nachbar-Fenster (Bauen, Einstellungen, Werkbank, Fertigkeiten angepasst); Abstimmung für Mitspieler nur per Knopf, Tasten 1–6 bleiben Schnellleiste; Heilung = beim Erwachen am Siegel gelernt, Werte vom ESRPG-Heilzauber + 0,3 Regions-Mana; Fertigkeits-Beispiele auf Plan-Werte (Stufe 4 +10 % Nahkampfschaden, 45/70 XP); Quest-Belohnung ohne Berufs-Erfahrung, Koop-Questführung als offen markiert; Dialogkamera als neu ausgewiesen (SetViewTargetWithBlend auf CameraComponent am NPC); Einstellungen im Ash-Slot „AshSettings“ statt BP_GameSave_Settings; Figurwahl als Mini-Vorgabe in §15 (ESRPG CustomizeCharacterBorder, zwei Kacheln); neuer §18a Vision; Werteliste im Inventar mit Temperatur/Nässe/Müdigkeit; Bauen schließt mit Esc, 4er-Raster als Ausnahme begründet; Tag-Anzeige in der Tagebuch-Kopfzeile; HUD-Verweise auf die Fenster-Runde als erledigt.

**Entschieden 06.10., 22:05 bis 23:40:** HUD und alle vier Fenster festgelegt (Vorgaben `docs/proposals/2026-10-06-interface-vorgabe-hud.md` und `-fenster.md`). HUD-Grundlage = **Vorschlag 19 „Synthese A: Hexer-Grundriss“** (S7even im Chat). Vorgabe ausgeschrieben in `docs/proposals/2026-10-06-interface-vorgabe-hud.md` (Anordnung, Dichte, Optik, ESRPG-Abbildung, offene Punkte). Damit auch beantwortet: Frage 4 → Schnellleiste immer sichtbar (in „Voll“); Zahlen an den Werten ja; Gegner-Leben über dem Kopf, keine Boss-Leiste; Quest rechts in Gold.

**Entschieden 06.10.:** Frage 1 → **Kompass statt Minikarte, die richtige Karte auf Taste M.**

1. ~~Kompass statt Minikarte?~~ entschieden, siehe oben
2. HUD-Dichte als Einstellung, oder eine feste Dichte für alle?
3. Welt-Mana nur in der Mana-Sicht zeigen, oder dauerhaft klein?
4. Schnellleiste immer sichtbar oder nur beim Wechsel?
5. Stilrichtung A/B/C oder Mischung? (Bildrunde mit drei Mockups desselben Spielmoments)
6. Tagebuch als Buch mit eingeklebten Hinweisen: Slice oder später?
7. Mitspieler-Kacheln im Slice?
8. Zielpunkt in der Ich-Sicht: Punkt, Kreis, oder nur bei Interaktion?
9. Zeitpunkt: Stil-Entscheidung vor Berufe-/Fertigkeiten-Fenster (Empfehlung) oder alles in Paket 13?
10. Schriftfamilien: zwei Vorschläge mit Lizenz (OFL) aus der Bildrunde wählen.

Nächster Schritt (wenn gewünscht): Bildrunde mit drei Mockups desselben Spielmoments (Abend, Regen, Lagerfeuer,
Gegner in Zielerfassung) für A, B und C, danach Fragen 1–9 als Fragerunde.

### Umsetzungsplan (07.10., 12:30)

S7even: „mach das interface als separates paket“. Plan `docs/archiv/vor-umps/superpowers/plans/2026-10-07-ash-interface-paket13.md` (Entwurf, zur Abnahme): sechs Tasks (Stil-Grundlage, HUD-Gerüst mit Umbauweg 0008, HUD, Fenster Teil 1, Fenster Teil 2, Menüs), 7 Wochen laut Spec-Takt. Politur wird Paket 14, der Freundes-Test Paket 15 (Plan Teil 2, Spec §5/§6/§10 und die Verweise in week-02-Checkliste, mesh-quellen, place_test_chests.py, offene-punkte nachgezogen). Vorgabe §20: Punkte 2, 4, 7, 8, 9, 11, 12 im Plan entschieden bzw. erledigt.

**Antworten der Fragen-Seite (07.10., 11:57, Seite `TqDYkemBA7qWFS23kxr1M6`):** 1 kein Fenster-Ring, Q und E weg; Tasten Tab Inventar („da kann man ja auch umschalten“), K Fähigkeiten, J Questlog, M Karte → Zauberbuch wird Reiter im Inventar, Reiter-Wechsel mit Q/E als Vorschlag (Bestätigung offen). 2 Hauptmenü-Bild: Hang über dem Dorf, Abend 19:30. 3 HUD früh, nach Paket 10. 4 Ausführung je Task mit Bauer und Prüfer. Plan, Vorgaben und Teil 2 nachgezogen.

**Bauen geändert (Chat „Tests“, 07.10. 12:33–13:45):** S7even: „alle Hausteile als Items, wie bei Conan und ARK“; gebaut: 15 Holz- und 15 Steinteile als Gegenstände, Setzen aus Inventar/Schnellleiste, Bau-Rad raus, Hammer gibt Teil (Aufheben) bzw. Rohstoffe (Zerstören) zurück. Folge fürs Interface: Vorschlag 10 (Bau-Fenster) entfällt; Ersatz Setz-Hinweis + Hammer-Menü + Gruppe „Bauteile“ im Herstellen (Vorgabe §10, Plan Task 5); Entscheidung Fenster ganz weg oder schlank offen (§20 Punkt 15).

**07.10., 14:05 (S7even):** „setzen wie in ARK, farblich abgesetzt“ → kein Bau-Fenster, Setzen aus der Schnellleiste; Bauteile mit getöntem Platz-Hintergrund (Holz ocker, Stein schiefer) in Inventar, Schnellleiste, Rezeptliste. Offen bleibt nur Q/E für Reiter.

**07.10., 14:10 (S7even):** Q/E für Reiter bestätigt, aber nur bei offenem Fenster oder Menü; in der Welt bleiben Q und E für künftige Spielmechaniken frei. Damit sind alle Vorfragen zu Paket 13 beantwortet.
