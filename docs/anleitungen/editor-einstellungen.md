# Ash – Einstellen im Editor

Sammlung kurzer Anleitungen: Wo stelle ich was ein, und welcher Regler bewirkt was. Claude ergänzt diese Datei laufend,
sobald etwas Neues einstellbar wird. Stand: 09.10.2026 abends (Abschnitte 17–24 aus der ESRPG-Doku ergänzt, 31 Testgelände,
32 Speichern-Fenster, 33 Herstellen-Fenster; 14 und 30 aktualisiert; 10.10.: Hammer-Menü vor §22, ESRPG-Vorlagen vor §30).

**Grundregeln**

- **ESRPG-Originale nicht direkt ändern** (alles unter `Content/EasySurvivalRPG`). Erst duplizieren, die Kopie in einen
  Ash-Ordner legen und dort ändern – sonst ändert sich das Original überall, wo es benutzt wird.
- **Live ausprobieren:** Play starten, mit `Shift+F1` die Maus lösen, den Actor im Outliner anklicken und Werte ändern.
  Das gilt nur bis zum Ende von Play. Dauerhaft wird es erst, wenn du denselben Wert ohne Play einstellst und speicherst.
- **Nie „Compile“ drücken, während Play läuft.** Erst Play beenden (Esc), dann Wert ändern, Compile, Save. Ein Blueprint der Spielfigur
  (z. B. `AC_AshWater`, `BP_AshPlayerCharacter`) mitten im Spiel zu kompilieren hat am 05.10. den Editor abstürzen lassen
  (2 Spieler, Listen Server). Werte an Actors im Level (Details-Fenster) darfst du während Play gefahrlos ändern.
- **Werkzeuge überschreiben Handarbeit:** Manche Dinge baut Claude per Skript neu auf (z. B. das Testbecken). Dabei gehen
  von Hand gesetzte Werte verloren. Steht bei einem Abschnitt „Vorgabe im Werkzeug“, nenne Claude deinen Wunschwert.

## Inhalt

1. [Wasser: Sicht unter Wasser](#1-wasser-sicht-unter-wasser)
2. [Wasser: Farbe der Wasseroberfläche](#2-wasser-farbe-der-wasseroberfläche)
3. [Wasser: Eintauchen, Schwimmlage, Luft](#3-wasser-eintauchen-schwimmlage-luft)
4. [Testbecken und Test-Kisten](#4-testbecken-und-test-kisten-karte-l_ashtests_v2)
5. [Tal: Karte im Editor laden](#5-tal-karte-im-editor-laden)
6. [Himmelsrichtung, Sonnenbahn](#6-himmelsrichtung-sonnenbahn)
7. [Markierungen für Claude (Notes)](#7-markierungen-für-claude-notes)
8. [Fluss und Seen im Tal](#8-fluss-und-seen-im-tal)
9. [Schwimmen und Trinken im Tal](#9-schwimmen-und-trinken-im-tal)
10. [Banditenlager](#10-banditenlager)
11. [Karte und Minikarte](#11-karte-und-minikarte)
12. [Licht, Belichtung, Nebel im Tal](#12-licht-belichtung-nebel-im-tal)
13. [Streaming (was um den Spieler geladen wird)](#13-streaming-was-um-den-spieler-geladen-wird)
14. [Testen: Spielerzahl und Bildrate](#14-testen-spielerzahl-und-bildrate)
15. [Wege (Landschafts-Splines)](#15-wege-landschafts-splines)
16. [Werkbank-Fenster: Knopf „Reparieren“](#16-werkbank-fenster-knopf-reparieren)
17. [Projekteinstellungen, die ESRPG voraussetzt](#17-projekteinstellungen-die-esrpg-voraussetzt)
18. [Gewässer: Kollision für Schwimmen und Trinken](#18-gewässer-kollision-für-schwimmen-und-trinken)
19. [Bäume und Foliage: fällbar, versteckbar](#19-bäume-und-foliage-fällbar-versteckbar)
20. [Gegner und Tiere: Verhalten und Wahrnehmung](#20-gegner-und-tiere-verhalten-und-wahrnehmung)
21. [Bauen: Untergrund, Verbotszonen, neue Bauteile, Flagge](#21-bauen-untergrund-verbotszonen-neue-bauteile-flagge)
22. [Crafting-Station einstellen](#22-crafting-station-einstellen)
23. [Items: Pflichtfelder für Meshes, Geräusche, Verweise](#23-items-pflichtfelder-für-meshes-geräusche-verweise)
24. [Kampf und Werkzeuge im Wasser, Kombos](#24-kampf-und-werkzeuge-im-wasser-kombos)
25. [Rezepte ändern: Zutaten tauschen, Mengen und Zeiten](#25-rezepte-ändern-zutaten-tauschen-mengen-und-zeiten)
26. [Wasserbehälter: Schlucke, Leck-Uhr, Knopf am Brunnen](#26-wasserbehälter-schlucke-leck-uhr-knopf-am-brunnen)
27. [Berufe und Qualität](#27-berufe-und-qualität)
28. [ESRPG-Voraussetzungen im Tal](#28-esrpg-voraussetzungen-im-tal-geprüft-0610-toolscheck_valley_esrpg_setuppy)
29. [Schriften und UI-Pinsel (Interface)](#29-schriften-und-ui-pinsel-interface)
30. [Menüs: Hauptmenü-Bild, Ladebilder, Einstellungs-Slot, Spielstart](#30-menüs-hauptmenü-bild-ladebilder-einstellungs-slot-spielstart-interface-task-6)
31. [Testgelände: Räume und Test-Tische](#31-testgelände-räume-und-test-tische-karte-l_ashtests_v2)
32. [Speichern-Fenster nach Claudes Umbauten](#32-speichern-fenster-nach-claudes-umbauten)
33. [Herstellen-Fenster: Kategorien, Spalten, Maßstab](#33-herstellen-fenster-kategorien-spalten-maßstab)

---

## 1. Wasser: Sicht unter Wasser

Es gibt zwei Stellen: drei Regler je Wasserfläche und drei Regler, die für alle Gewässer gelten.

### Je Wasserfläche (verschieden für Teich, See, Meer, Sumpf …)

Wasserfläche im Level anklicken (im Testbecken: `AshWater_Test`), im Details-Fenster die Kategorie **„Ash|Wasser“**.

| Regler | Wirkung | Testbecken |
|---|---|---|
| `UnderwaterTint` | Farbe des Wassers. Färbt alles, was man sieht, und ist die Farbe, in der Entferntes verschwindet. Dunklere Farbe = insgesamt dunkleres Wasser. | grün (0,25 / 0,42 / 0,22) |
| `UnderwaterVisibility` | Sichtweite in Metern. In dieser Entfernung ist fast nichts mehr zu erkennen, bei einem Drittel davon schon gut die Hälfte. Kleiner = trüber. | 10 (von dir gesetzt) |
| `UnderwaterDarkPerMeter` | Abdunkeln je Meter Tauchtiefe der Kamera. 0,1 = in 3 m Tiefe 30 % dunkler. 0 = kein Abdunkeln. | 0,12 |

**Vorgabe im Werkzeug:** Startwerte je Wassertyp stehen in `Tools/archiv-altes-ash/water_presets.py`.

| Wassertyp | Farbe (R / G / B) | Sichtweite | Abdunkeln je m |
|---|---|---|---|
| Fluss | 0,30 / 0,55 / 0,45 (klar, grünlich) | 12 m | 0,06 |
| Teich | 0,25 / 0,42 / 0,22 (trüb, grün) | 5 m | 0,12 |
| See | 0,16 / 0,40 / 0,55 (blau) | 15 m | 0,05 |
| Meer | 0,05 / 0,25 / 0,50 (tiefblau) | 25 m | 0,04 |
| Sumpf | 0,30 / 0,24 / 0,10 (braun) | 2,5 m | 0,20 |

### Für alle Gewässer

Blueprint **`AC_AshWater`** öffnen (Content › Ash › Systems › Water), oben in der Leiste auf **Class Defaults** klicken. Im
Details-Fenster rechts steht die Kategorie **Ash › Tuning** (im Suchfeld des Details-Fensters z. B. „Underwater“ tippen).
Nach dem Ändern **Compile** und **Save**. (Am Bauteil „AshWater“ in der Spielfigur sind diese Werte nicht sichtbar.)

| Regler | Wirkung | Wert |
|---|---|---|
| `UnderwaterDistort` | Stärke der Wellen-Verzerrung. 0 = ruhiges Bild, 0,01 = deutlich wabernd. | 0,004 |
| `UnderwaterBlur` | Unschärfe. 0 = scharf, 2–3 = stark verschwommen. | 1,0 |
| `UnderwaterMaxDark` | Obergrenze fürs Abdunkeln in großer Tiefe. 0,8 = nie dunkler als 20 % Helligkeit. | 0,8 |
| `UnderwaterSurfaceMargin` | Ab wie vielen cm **über** dem glatten Wasserspiegel der Effekt schon einsetzt. Gleicht die Wellen der sichtbaren Fläche aus: Siehst du knapp unter der Oberfläche kurz ungefärbt ins Wasser, Wert erhöhen; setzt der Effekt schon über Wasser ein, Wert senken. Alternativ die Wellen kleiner stellen (`Wave_Height` im Oberflächen-Material, Abschnitt 2). | 25 |

**Vorgabe im Werkzeug:** `Tools/archiv-altes-ash/setup_water.py` (Abschnitt `DEFAULTS`) setzt diese drei Werte bei jedem Lauf zurück.

Der dumpfe Ton unter Wasser ist das Bauteil **AshUnderwaterSound** in `BP_AshPlayerCharacter` (Content › Ash › Characters › Player; links in der Bauteil-Liste anklicken, Lautstärke: `Volume Multiplier`).

## 2. Wasser: Farbe der Wasseroberfläche

Gilt für einfache Wasserflächen nach ESRPG-Muster (Testbecken: Actor `AshWater_Test_Optik`). Die Farbe steckt im Material
`MI_Water_Foam`, Parameter **`Water_Color`**.

1. Im Content Browser `MI_Water_Foam` suchen (EasySurvivalRPG › Materials › Instances), Rechtsklick → **Duplicate**,
   z. B. als `MI_AshWater_Teich`, und in einen Ash-Ordner legen.
2. Die Kopie öffnen, Haken bei `Water_Color` setzen, Farbe wählen, speichern.
3. Wasserfläche im Level anklicken, im Details-Fenster das Bauteil **WaterPlane** wählen und unter **Materials**
   bei Element 0 die Kopie eintragen.

| Weitere Regler im Material | Wirkung |
|---|---|
| `Max_Opacity` / `Min_Opacity` | wie durchsichtig das Wasser ist (tief / am Ufer) |
| `Wave_Height`, `Wave_Speed` | Wellen |
| `Foam_Strenght`, `Shoreline_Depth` | Schaum am Ufer |

Fertige ESRPG-Varianten: `MI_Water`, `MI_Water_Aqua`, `MI_Water_Cave`.

- Oberflächenfarbe und Unterwasser-Farbe (Abschnitt 1) sind getrennt – für ein stimmiges Bild beide ähnlich einstellen.
- **Testbecken:** Seit du es am 05.10. von Hand umgebaut hast, baut Claude es nicht mehr neu auf (das Aufbau-Skript ist gelöscht). Auf `L_AshTests_V2` liegt es in Hof 8 Wasser. Kleine Nachstellungen macht `Tools/archiv-altes-ash/adjust_water_test.py`, ohne Material oder Lage anzufassen.
- Seen auf der Brushify-Karte (Brushify-Wassermaterial) und der Fluss (Water-Plugin) haben andere Regler; der Abschnitt
  wird ergänzt, sobald dort Wasser steht.

## 3. Wasser: Eintauchen, Schwimmlage, Luft

| Was | Wo | Regler | Wert |
|---|---|---|---|
| Eintauchtiefe beim Sprung | `AC_AshWater` › Class Defaults › Ash › Tuning | `EntryMaxSinkSpeed` – höchste Sinkgeschwindigkeit beim Eintauchen in cm/s. Größer = tieferes Eintauchen. | 150 |
| Schwimmlage (Höhe der Figur im Wasser) | Wert `SWIM_SINK` in `Tools/archiv-altes-ash/adjust_water_test.py` (Testbecken, ohne Neuaufbau) und `Tools/archiv-altes-ash/build_water_volumes.py` (Fluss/Teich, Neuaufbau) | cm, die das unsichtbare Schwimm-Volume unter dem Wasserspiegel endet. Größer = Figur liegt tiefer. Von Hand: `AshWater_Test_PV` in der Höhe verschieben (Oberkante = Spiegel minus Wert). | 12 |
| Luft beim Tauchen | nur über Claude: `DIVE_AIR_SECONDS` in `Tools/archiv-altes-ash/setup_water.py` | Sekunden bis die Luft leer ist | 45 |
| Ausdauer beim Schwimmen | `AC_AshWater` › Class Defaults › Ash › Tuning | `SwimStaminaPerSecond` (normal; 1,25 = rund 80 s Schwimmen), `FastSwimStaminaPerSecond` (schnell, mit Shift) | 1,25 / 6 |
| Trinken | ebenda | `DrinkThirst` (Durst je Schluck), `DrinkSeconds` (Sperre danach), `HoldToFill` (E halten bis Krug füllen) | 25 / 2 s / 0,5 s |
| Nässe und Trocknen | ebenda | `WadeWetnessMax` (Nässe beim Waten), `DrySeconds` (trocken an der Luft), `DrySecondsAtFire` (am Feuer) | 50 / 360 s / 60 s |

**Zum Testen:** im Spiel Konsole `ke * SetSeasonIndex 3` stellt den Winter ein (0 Frühling, 1 Sommer, 2 Herbst, 3 Winter; Wasser im Winter 3 °C).

**Vorgabe im Werkzeug:** Alle Werte in `AC_AshWater` setzt `Tools/archiv-altes-ash/setup_water.py` bei jedem Lauf zurück – Wunschwerte bitte Claude nennen.

## 4. Testbecken und Test-Kisten (Karte L_AshTests_V2)

- **Lage:** Das Becken ist der Badeteich in Hof 8 Wasser. Eingepasst hat es `Tools/testkarte_v2/teich.py` (Skript am 02.11. gelöscht, verbrauchter Umzugsschritt).
- **Becken verschieben oder umbauen:** alle Actors `AshWater_Test…` zusammen bewegen. Wichtig ist nur: `AshWater_Test` (Fläche,
  Trinken, Unterwasser-Bild) und `AshWater_Test_Optik` (sichtbares Wasser) liegen auf Spiegelhöhe, `AshWater_Test_PV`
  (Schwimmen) endet 12 cm darunter. Die Marker `AshWater_Test_Mitte` (tiefer Teil) und `AshWater_Test_Flach` (über der
  Flachzone, 0,5 m Wasser) braucht Claude für die automatischen Prüfungen.
- **Kiste „Krüge“** (leere Krüge und Wasserkrüge) steht in Hof 8 Wasser, die Kiste „Kleidung“ in Hof 1 Kleidung. Inhalt der Krug-Kiste: Zeile `Ash_Debug_Wasser` in
  `Tools/ash_tables/ash_loot_slice.csv`.

## 5. Tal: Karte im Editor laden

Das Tal (`L_AshValley`) ist eine World-Partition-Karte. Beim Öffnen zeigt der Editor nur eine grobe Fernansicht; Felsen,
Häuser und Lager erscheinen erst, wenn ein Bereich geladen ist.

- **Ash_Ladebereich_Tal** (Outliner › Ash/System) deckt die ganze Karte ab. Der Editor merkt sich, dass er geladen war, und
  lädt ihn beim nächsten Öffnen von selbst.
- Falls die Karte doch leer aussieht: **Window › World Partition › World Partition Editor**, dort `Ash_Ladebereich_Tal`
  doppelklicken – oder das Volumen im Outliner anklicken und in den Details **Load** drücken.
- Wird der Editor zu träge: denselben Bereich mit **Unload** wieder entladen (betrifft nur das Bearbeiten, das Spiel lädt selbst).

## 6. Himmelsrichtung, Sonnenbahn

| Was | Wo / Regler | Wert |
|---|---|---|
| Norden | Richtung **+X** (roter Pfeil im Achsenkreuz unten links), Osten = **+Y** (grüner Pfeil). Location X größer = weiter nördlich. | – |
| Top-Ansicht | Achtung: Unreal dreht die Top-Ansicht um 180°. Dort ist **Norden unten, Osten links**. Spielkarte und Minikarte zeigen Norden oben. | – |
| Nordmarke | Deine Würfel `Cube2..4` (das „N“) stehen am Nordrand, 300 m hoch. | – |
| Sonnenbahn | Blueprint `BP_AshDVS` (Content › Ash › Systems › Weather) › Class Defaults › `NorthOffset`. Dreht die ganze Sonnenbahn um so viele Grad. Gilt für alle Karten. | −49,02 (Aufgang Osten, mittags Süden, Untergang Westen) |

Prüfung: `Tools/archiv-altes-ash/check_sun_path.py` (Claude).

## 7. Markierungen für Claude (Notes)

So zeigst du Claude, wo etwas hin soll:

1. **Place Actors** › Suchfeld `Note` › an die Stelle ziehen.
2. Umbenennen (F2), z. B. `POI_Banditenlager`, `POI_Fluss_Ende`, `POI_See1`.
3. In den Details im Feld **Text** beschreiben, was dort hin soll (optional, hilft aber).
4. Speichern (Strg+S) und Claude Bescheid sagen. Claude liest alle Notes mit `Tools/archiv-altes-ash/read_map_notes.py` aus.

Flächen oder Wege: mehrere Notes (`POI_Feld_Ecke1` … oder `POI_Fluss_1`, `_2` …).

## 8. Fluss und Seen im Tal

Fluss `Ash_Fluss` und die Seen `Ash_See`, `Ash_See1`, `Ash_See2` (Outliner › Ash/Wasser) sind Water-Plugin-Gewässer. Sie
graben ihr Bett selbst in die Landschaft (eigene Landschafts-Ebene „Water“).

**Fluss von Hand ändern**

- Punkte: Fluss anklicken, weiße Punkte der Linie verschieben; **Alt + Ziehen** verlängert; Rechtsklick auf die Linie ›
  **Add Spline Point Here**. Das Wasser fließt vom ersten zum letzten Punkt.
- Die **Höhe der Punkte ist der Wasserspiegel.** Punkte stetig abfallen lassen, nie ansteigen.
- Breite und Tiefe je Punkt: Punkt anklicken › Details › **Water** › `River Width`, `Depth`, `Velocity`.

| Regler an Fluss/See (Details › **Terrain**) | Wirkung | Wert |
|---|---|---|
| `Affects Landscape` | Bett graben an/aus | an |
| `Blend Mode` | `Alpha Blend` = Gelände auf Wasserhöhe bringen (abtragen **und** auffüllen); `Min` = nur graben | Alpha Blend |
| `Falloff Width` | so breit laufen die Ufer weich aus (cm) | 2000 (20 m) |
| `Edge Offset` | so breit ist der flache Uferkamm auf Wasserhöhe neben dem Wasser (cm). Zu klein → an steilen Stellen „Wasserwände“ | 600 |
| `Channel Depth` (Effect Curves) | Tiefe des Betts unter dem Spiegel (cm) | Fluss 240, Seen 300–400 |

**See:** Der Wasserspiegel ist die **Höhe des See-Actors** (nicht die der Punkte). See höher oder tiefer = Actor in Z verschieben.
Die Uferlinie sind die weißen Punkte (geschlossener Ring).

**Wenn Wasser im Spiel als Wand neben dem Ufer steht:** Das Gelände hat eine Änderung nicht übernommen. Claude rechnet dann die
Landschaft neu und speichert sie (Teil von `Tools/archiv-altes-ash/build_valley_water.py`).

**Bett gräbt sich nach Punkt-Änderung nicht neu?** Das Water-Plugin rechnet nur neu, wenn sich am Fluss eine Eigenschaft ändert.
Abhilfe: Details › Terrain › `Affects Landscape` einmal aus- und wieder einschalten.

**Nur einen Abschnitt tiefer legen** (ohne Neubau, Seen bleiben wie sie sind): `Tools/archiv-altes-ash/lower_river_section.py <von_m> <bis_m> <Meter>`
senkt die Fluss-Punkte in diesem Abschnitt (Meter entlang des Flusses), gräbt das Bett neu und speichert nur, was es geändert hat.
Mit `0` Metern gräbt es nur neu. 05.10. nachts: 520–660 m um 1,2 m, 639 m um weitere 1,0 m (Damm-Hinweise).
**Damm-Hinweis** der Prüfung `check_valley_river.py` = Land 6–15 m neben dem Ufer liegt tiefer als der Spiegel, der Fluss läuft
dort wie auf einem Wall. Kein Fehler (keine Wasserwand), nur Optik; heute noch 4 Stellen mit 0,4–1,0 m bei 490–680 m und am
Ostufer von See 1.

**Vorgabe im Werkzeug:** `Tools/archiv-altes-ash/build_valley_water.py` baut Fluss und Seen komplett neu (Verlauf aus deinen Notes, Gefälle,
Breite 12 → 20 m, Tiefe 1,4 → 2,4 m, Seen aus den Mulden im Gelände). Von Hand gezogene Punkte gehen dabei verloren –
Änderungen am Verlauf besser per Notes beschreiben. Danach immer Schwimmbereiche (Abschnitt 9) und Kartenbild (Abschnitt 11)
neu bauen lassen.

## 9. Schwimmen und Trinken im Tal

Unsichtbare Bereiche `AshWater_Fluss_###` (382 Stück, an Kurven und Stromschnellen kürzer, bis 1 m) und `AshWater_See_<See>_##`
(10-m-Streifen) im Outliner › Ash/Wasser. Je Bereich: Fläche (Trinken, Unterwasser-Bild, Wassertyp) und `…_PV` (Schwimmen).

- Unterwasser-Aussehen je Bereich wie in Abschnitt 1 (`UnderwaterTint` …). Flüsse haben Typ „Fluss“, Seen Typ „See“.
- **Vorgabe im Werkzeug:** `Tools/archiv-altes-ash/build_water_volumes.py /Game/Ash/World/Maps/L_AshValley` setzt alle neu, sobald sich Fluss
  oder Seen ändern (sonst passen sie nicht mehr). Prüfungen: `check_water_volumes.py`, `check_valley_swim.py`.
- **Speichern der Werkzeuge:** Claudes Werkzeuge speichern nur, was sie selbst geändert haben. Deine ungespeicherten Änderungen
  bleiben offen – die speicherst du selbst (Strg+Umschalt+S).

## 10. Banditenlager

Das ganze Demo-Dorf ist das Banditenlager. Teile im Outliner unter **Ash/Banditenlager** (Palisade, Türme, Zelte, Feuer, Kram;
`Dorf/…` = unteres Dorf). Alles darf von Hand verschoben, gelöscht oder ergänzt werden.

Der **Verwalter** `Ash_Banditenlager_Verwalter` (Ash/Banditenlager/Verwalter) steuert die Banditen:

| Regler (Details › Ash › Camp) | Wirkung | Wert |
|---|---|---|
| `ActivateRadius` | Kommt ein Spieler näher als das (cm), werden die Banditen eingesetzt. | 15000 (150 m) |
| `DeactivateRadius` | Sind alle Spieler weiter weg, werden sie herausgenommen (Überlebende gemerkt) – spart viel Bildrate. | 25000 (250 m) |
| `RespawnDays` | So viele Spieltage nach „alle tot“ ist das Lager wieder voll. | 5 |
| `CampRadius` | Umkreis, in dem Banditen zum Lager zählen. | 12000 (passt sich beim Setzen an) |
| `CheckInterval` | So oft (s) prüft das Lager. | 3 |

**So verhält sich das Lager (Stand 05.10. nachts):**

- Es zählen nur **lebende, gesteuerte** Spielfiguren. Stirbt ein Spieler im Lager, hält seine Leiche das Lager nicht wach.
- Zum Lager gehören alle Banditen, die es selbst gesetzt hat – auch **Nachzügler**, die einem Spieler weit hinterherlaufen – und
  alle im Umkreis `CampRadius`. Beim Schlafenlegen verschwinden alle, ihre Zahl wird gemerkt (`DormantAlive`).
- **Nach dem Laden** eines Spielstands ist das Lager immer erst schlafend; gespeicherte Banditen werden mitgezählt. Kommt ein
  Spieler, sind genau die Überlebenden da (keine doppelten).
- Grenze: Zwei Lager müssen weiter als `CampRadius` auseinanderliegen, sonst zählt eines die Banditen des anderen mit.
- Bekannt, noch offen: `ActivateRadius` wird von der Lagermitte gemessen; die Plätze im unteren Dorf liegen ~110 m davon weg.
  Von dieser Seite erscheinen Banditen erst ~40 m vor dem Spieler. Größer stellen kostet Bildrate am Start (273 m entfernt).

**Wo die Banditen stehen:** Ziel-Punkte (Target Point) `Bandit_Nah_1..7`, `Bandit_Bogen_1..4`, `Bandit_Anfuehrer` in den
Unterordnern „Banditen“. Verschieben oder neue mit diesen Namensanfängen anlegen, dann Claude `Tools/archiv-altes-ash/place_bandit_camp.py`
laufen lassen (übernimmt die Punkte in den Verwalter). Prüfung: `check_bandit_camp.py`.

**Vorgabe im Werkzeug:** `Tools/archiv-altes-ash/build_valley_pois.py banditenlager,banditendorf,ruine` baut Lager und Ruine komplett neu (deine
Handarbeit in diesen Ordnern ginge verloren) – nur auf ausdrücklichen Wunsch.

## 11. Karte und Minikarte

Die Karte zeigt nicht die echte Welt, sondern ein Foto des Tals von oben.

- `Ash_Karte_Tal` (Ash/System, Kartenvolumen über das ganze Tal): `MapEnabledInVolume` / `MinimapEnabledInVolume` schalten Karte
  bzw. Minikarte in diesem Bereich an oder aus. `MapSprite` zeigt auf das Kartenbild.
- `Ash_Kartenbild_Tal` (Ash/System) ist das Kartenbild. Es liegt flach 60 m unter dem Gelände (für Spieler unsichtbar) – nicht verschieben.
- **Nach Änderungen an Gelände, Wasser oder großen Bauten:** Claude `Tools/archiv-altes-ash/build_valley_minimap.py` laufen lassen (fotografiert
  das Tal neu, 12:30 Uhr, ohne Nebel). Prüfung: `check_valley_minimap.py`.

## 12. Licht, Belichtung, Nebel im Tal

| Was | Wo | Regler | Wert |
|---|---|---|---|
| Helligkeit (Belichtung) | `Ash_Sky_DVS` › Bauteil **PostProcess** › Lens › Exposure | `Exposure Compensation`. Kleiner = dunkler; 1 Stufe = halb bzw. doppelt so hell. | −2,2 |
| Grenzen der Auto-Belichtung | ebenda | `Min EV100` / `Max EV100` | 10 / 17 |
| Kontrast, Bloom (Demo-Look) | `PostProcessVolume` der Demo (Outliner, nicht unter Ash) | `Contrast`, `Bloom Intensity` | 1,1 / 0,675 |
| Nebelfarben | `Ash_Hoehennebel` › Details | `Fog Inscattering Color`, `Directional Inscattering Color`, `Albedo` | wie Brushify-Demo |
| Nebeldichte | wird vom Himmel (DVS) laufend aus der Luftfeuchte berechnet (Dichte = Feuchte × 0,0006). Von Hand am Nebel gesetzte Dichte wird überschrieben. `DVSFogScale` am `Ash_SkyDriver` wirkte nicht, solange die Verbindung Himmel ↔ Nebel (nächste Zeile) fehlte – seit sie steht (05.10. abends) noch nicht erneut geprüft. | – | 0,0375 |
| Boden- und Morgennebel | `Ash_SkyDriver` › Ash › Tuning: `GroundFogDensity` (bei Nebel-Wetter), `MorningFogDensity` (morgens 5–11:30 Uhr, nicht jeden Tag), `MorningStart`/`MorningEnd` | Dichte der Nebelschicht am Boden | 0,8 / 0,25 / 5 / 11,5 |
| Verbindung Himmel ↔ Nebel | `Ash_Sky_DVS` › `Custom Height Fog` muss auf `Ash_Hoehennebel` zeigen. Fehlt der Verweis, bleibt der Morgennebel vom Spielstart den ganzen Tag stehen (milchiges Bild). | – | Ash_Hoehennebel |

**Vorgabe im Werkzeug:** `Tools/archiv-altes-ash/tune_brushify_atmosphere.py` setzt Nebelfarben und Belichtung.

## 13. Streaming (was um den Spieler geladen wird)

Bisher lädt das Tal immer die ganze Karte. Einschalten geht nur von Hand:

1. **Window › World Settings** › Bereich **World Partition Setup** › Haken **Enable Streaming**.
2. **Runtime Settings › Grids › Index 0 › Loading Range** = `50000` (500 m um jeden Spieler).
3. Speichern.

**Wichtig (geprüft 06.10. nachts, `Tools/archiv-altes-ash/check_valley_streaming.py`):** Der Haken „Enable Streaming“ ist an, aber das Testspiel
läuft als **Listen-Server** (der Host ist zugleich Server, auch mit 1 Spieler) – und ein Server lädt ohne **Server-Streaming** immer
die ganze Karte. Mit Server-Streaming (nur für die Prüfung per Konsole `wp.Runtime.EnableServerStreaming 2` und
`wp.Runtime.EnableServerStreamingOut 1`) lädt der Start 2.819 statt 4.111 Objekte, nichts weiter als 700 m, und am anderen Ende
wird nach- und entladen. Dauerhaft einschalten = Entscheidung: World Settings › World Partition Setup (erweitert) ›
`Server Streaming Mode` = Enabled und `Server Streaming Out Mode` = Enabled, oder die zwei Zeilen in `Config/DefaultEngine.ini`.
Haken: Das ESRPG-Speichern speichert nur geladene Actors (Abschnitt Speichern, Paket 8) – entladene Kisten/Ressourcen würden
ihren Stand verlieren. Bildrate mit 1 Spieler kaum anders (Start 59 → 60 fps); der Gewinn ist Grafikspeicher (2 Spieler).

Immer geladen bleiben (Details › **Is Spatially Loaded** = aus): Landschaft (4 Teile), Fluss und Seen, Hintergrundberge, Himmel,
Nebel, Schwimmbereiche, Lager-Verwalter, Kartenvolumen und -bild, Startpunkte. Soll ein neues Objekt von weitem sichtbar
bleiben: dort den Haken bei `Is Spatially Loaded` entfernen. Fernmodelle (HLOD) kommen, wenn die Ressourcen feststehen.
Werkzeug: `Tools/archiv-altes-ash/prepare_valley_streaming.py`.

## 14. Testen: Spielerzahl und Bildrate

- Spielerzahl: Pfeil neben **Play** › **Number of Players**. Für normales Testen **1 Spieler** – 2 Spieler zeichnen alles zweimal.
- Bildrate anzeigen: im Spiel `~` drücken, `stat fps` eingeben (`stat unit` zeigt Spiellogik, Zeichnen und Grafikkarte getrennt).
- Den Lager-Editor (AshLager) nicht gleichzeitig offen lassen; den Editor nach langem Testen ab und zu neu starten.
- KI-Gegner und NPCs kosten am meisten Rechenzeit – deshalb erscheinen sie nur in Spielernähe (Abschnitt 10).
- **Mit 2 Spielern nur ~8 fps (gemessen 05.10.):** Der Grafikspeicher läuft über. Der Editor allein belegt 11,4 von 16 GB
  (ganze Karte geladen), jede Spielwelt kommt dazu; dann lagert die Grafikkarte über 5 GB in den normalen Arbeitsspeicher aus.
  Abhilfe: vor dem Test mit 2 Spielern den Ladebereich entladen (Abschnitt 5, spart ~2,5 GB), Browser und andere Programme
  schließen, Streaming einschalten (Abschnitt 13). Mit 1 Spieler passt es (47 fps).
- **Automatische Prüfungen des Tals** (Claude startet sie mit `Tools/run_check.sh`, Spielerzahl 1):

  | Prüfung | Was |
  |---|---|
  | `check_valley_river.py` | Fluss/Seen: Wasser überall, Gefälle, keine Wasserwände (ohne Play) |
  | `check_water_volumes.py`, `check_valley_swim.py` | Schwimm-/Trinkbereiche lückenlos, Schwimmen an 9 Stellen |
  | `check_bandit_camp.py`, `check_valley_bandits_move.py` | Lager: Nähe, Schlafen, Nachzügler, Überlebende, 5-Tage-Regel; Banditen laufen zum Spieler |
  | `check_valley_save.py` | Speichern/Laden: richtige Banditen-Zahl, Uhrzeit, nichts doppelt |
  | `check_valley_respawn.py` | Tod im Fluss und im Lager: Wiedereinstieg am Start, Lager schläft danach |
  | `check_valley_minimap.py`, `check_sun_path.py` | Kartenbild, Sonne geht im Osten auf |
- **Wohin die Bildzeit geht (gemessen 05.10. nachts, 1 Spieler, Start, 13 Uhr, `Tools/archiv-altes-ash/profile_valley_frame.py` = Unreals
  CSV-Profiler, Datei `Ash/Saved/Profiling/CSV/`):** Bild 18,5 ms (52 fps); Zeichen-Thread 18,5 ms (davon 9 ms Sichtbarkeit von
  130.000 Objekt-Instanzen), Grafikkarte 15,9 ms, Spiellogik 12 ms (davon 5,4 ms Oberfläche – im Editor zählt dessen eigene
  Oberfläche mit). Gegenproben (`brush_bench.py <Name> 13 <Befehl>`): halbe Auflösung 64 fps, ohne Hardware-Raytracing 53,
  ohne virtuelle Schatten ~57, ohne Volumennebel 51 – keine einzelne Grafik-Einstellung ist der Bremsklotz.
- **Größter Einzelposten war die ESRPG-Kartenkamera** (`BP_MapRenderActor` › `MapSceneCapture`, rendert jedes Bild für die
  Minikarte). Seit 05.10. nachts zeichnet sie ohne Schatten/Lumen/Spiegelungen/Nachbearbeitung: 52 → 59 fps. Wieder einschalten:
  Blueprint öffnen › Komponente `MapSceneCapture` › Details › Show Flags. Messen: `Tools/archiv-altes-ash/check_capture_cost.py`.
- **Nächste Hebel:** Streaming (Abschnitt 13) und Fernmodelle (HLOD) senken die 130.000 Instanzen; im fertigen Spiel fällt die
  Editor-Oberfläche weg.
- **Testgelände (gemessen 09.10. abends, 1 Spieler, `Tools/archiv-altes-ash/probe_perf.py`):** 63 Bilder/s, die Grafikkarte begrenzt über die
  Bildfläche. Selbst ausprobieren im Spiel mit `~` (gilt bis Play endet):

  | Befehl | Wirkung | gemessen |
  |---|---|---|
  | `t.MaxFPS 0` und `r.VSync 0` | Bildbremse aus (sonst deckelt der Editor bei ~60) | – |
  | `r.ScreenPercentage 50` | Welt mit halber Auflösung rechnen (100 = normal) | 63 → 88 |
  | `r.HairStrands.Enable 0` | MetaHuman-Haar aus | 63 → 71 |
  | `r.Shadow.Virtual.Enable 0` | virtuelle Schatten aus | 63 → 67 |
  | `r.Lumen.DiffuseIndirect.Allow 0` | Lumen-Licht aus (wie der Schalter in den Einstellungen) | 63 → 66 |

  Bericht: `docs/archiv/vor-umps/analysis/2026-10-09-leistung-messung.md`. Die Einstellung „Render-Auflösung“ ist als Entwurf vorbereitet
  (`docs/archiv/vor-umps/tests/seiten/ash-renderaufloesung-entwurf.html`), noch nicht gebaut.
- **Absturz beim Play-Start (05.10. 22:44):** Der Editor hing 17 s beim Einrichten des Tons (Audiogerät „SteelSeries Sonar“) und
  stürzte dann ab. Nach einem Absturz beim Neustart **Wiederherstellen** wählen, dann Strg+Umschalt+S.

## 15. Wege (Landschafts-Splines)

1. **Umschalt+2** (Landschafts-Modus) › Reiter **Manage** › **Splines**. Erst dann sind Punkte und Abschnitte wählbar.
   World Partition: der Bereich muss geladen sein (Abschnitt 5).
2. Punkt anklicken und mit dem Gizmo verschieben (Höhe des Punkts = Höhe des Wegs). **Strg+Klick** auf die Landschaft hängt einen
   neuen Punkt an, **Strg+Klick** auf einen Abschnitt fügt einen ein, **Entf** löscht. Kurven über die Tangenten-Pfeile.
3. Regler:

| Wo | Regler | Wirkung |
|---|---|---|
| Punkt | `Width` | Breite des Wegs |
| Punkt | `Side Falloff` / `End Falloff` | weicher Übergang seitlich / am Ende |
| Punkt | `Raise Terrain` / `Lower Terrain` | Weg hebt bzw. senkt das Gelände |
| Punkt / Abschnitt | `Layer Name` | Bodenfarbe (Paint-Layer) unter dem Weg |
| Abschnitt | `Spline Meshes` | Modell entlang des Wegs (z. B. Weg-Mesh), Skalierung |

4. Gelände übernimmt die Änderung über den Spline-Layer selbst; sonst im Splines-Werkzeug **Apply Splines to Landscape**.
5. Kreuzt ein Weg den Fluss: danach Claude `check_valley_river.py` laufen lassen (ein angehobener Weg kann einen Damm bilden).

## 16. Werkbank-Fenster: Knopf „Reparieren“

Das Fach rechts im Werkbank-Fenster ist unser eigenes Fenster-Bauteil **`Content/Ash/UI/WBP_AshWorkbenchContainer`**
(Kopie des ESRPG-Fachs `UI_LootContainer`). Doppelklick öffnet den Widget-Editor.

| Was | Wo | Hinweis |
|---|---|---|
| Titel „WERKBANK“ | Designer › `TextBlock_0` › Details › **Text** | |
| Knopf-Text „Reparieren“ | Designer › `BtnRepair` › Details › **Text**; Schrift unter **Text Font › Size** (24 wie „Take all“) | Hilfetext beim Drüberfahren: **Tool Tip Text** |
| Breite der Knöpfe | `SizeBox_Repair` / `SizeBox_2` › **Width Override** (200) | Fenster ist 540 breit, beide Knöpfe + Abstand müssen hineinpassen |
| Abstand zwischen den Knöpfen | `SizeBox_Repair` anklicken › Details › **Slot › Padding › Right** (20) | |
| Was der Knopf tut | Graph › Funktion `AshRepairClicked` | ruft `AC_AshProfessions.RequestRepair` (Server repariert). Repariert wird nur, was im Werkbank-Fach liegt (Entscheidung S7even 06.10.); Material erst aus der Werkbank, sonst aus dem Inventar |
| Welches Fach die Werkbank zeigt | ESRPG `BP_Building_Workbench` › Komponente `ContainerComponent` › **Container Widget Class** | leer = ESRPG-Original ohne Knopf |
| Wie viel die Reparatur kostet | `Content/Ash/Systems/Crafting/AC_AshProfessions` › Class Defaults › **Ash › Tuning › Repair Share** (0,5) | Anteil der Rezept-Zutaten für den fehlenden Haltbarkeits-Anteil; die Meldung nennt die Kosten, z. B. „Steinbeil repariert (2 Wood, 1 Sharp Stone, 1 Leinen).“ |

Wichtig: Nach Änderungen im Widget **Compile** und **Save**, aber nicht während Play.
Baut Claude das Fenster neu (`Tools/archiv-altes-ash/add_crafting.mjs`), setzt das Skript Titel, Knopf-Text, Breite und Abstand wieder auf
die Werte oben – eigene Änderungen daran bitte Claude sagen, dann trägt es sie im Skript ein.


---

*Abschnitte 17 bis 24 stammen aus der ESRPG-Dokumentation (Zusammenfassung in `docs/reference/esrpg-lehren.md` und
`esrpg-v5-doku.md`). Sie sagen, wo ESRPG etwas erwartet. Was davon im Projekt schon so steht, ist noch nicht überall
nachgeprüft; steht bei einem Punkt „prüfen“, kann Claude das per Skript tun.*

## 17. Projekteinstellungen, die ESRPG voraussetzt

Alles hier liegt in `Ash/Config/DefaultEngine.ini` bzw. `DefaultInput.ini`, nicht in Assets. Nach einer Migration
(AshLager) oder in einem neuen Projekt fehlt es sonst stillschweigend: kein Fehler, nur Dinge, die nicht gehen.

| Was | Wo (Edit › Project Settings) | Soll-Wert | Wirkung, wenn falsch |
|---|---|---|---|
| Kollisionskanäle | Engine › **Collision** › Object Channels | `StaticFoliage`, `FoliageChecker`, `DynamicFoliage`, `SurfaceOverride`, `Water`, `Projectile`, `SpawnPoint`, `SpawnChecker` (Default Response Ignore) | Bäume nicht fällbar, Schwimmen/Trinken ohne Wirkung, Spawnpunkte spawnen ins Leere |
| Trace-Kanal | Engine › Collision › Trace Channels | `WaterTrace` | Wasser wird nicht erkannt |
| Presets | Engine › Collision › Preset | je ein Preset gleichen Namens; Foliage/Projectile mit Physik, SurfaceOverride/SpawnPoint/SpawnChecker nur Abfrage | |
| Navmesh zur Laufzeit | Engine › **Navigation Mesh** › Runtime › **Runtime Generation** | `Dynamic` | KI läuft nicht auf neuem Gelände |
| Navmesh nur um Figuren | Engine › **Navigation System** › Navigation Enforcing › **Generate Navigation Only Around Navigation Invokers** | an, **Active Tiles Update Interval** 1,0 | Ohne: das ganze Tal bekommt Navmesh, kostet Ladezeit und Speicher |
| Agentenzahl für Ausweichen | Engine › **Crowd Manager** › **Max Agents** | größer als die Zahl gleichzeitig aktiver Figuren mit Detour-Controller | Zu klein: Figuren bleiben an Ort und Stelle stehen (siehe Abschnitt 20) |
| Tasten | Engine › **Input** › Action/Axis Mappings | ESRPG-Aktionen (`Interact`, `Jump`, `Sprint`/`FastSwim`, `Dive`, `Hotbar1..6`, `HotbarMainAction`/`SubAction`, `BuildingModifier`, `ToggleInventory` …) und Achsen (`MoveForward`, `MoveRight`, `Turn`, `LookUp`, `BuildingInput` …) | Neue Tasten (Ich-Sicht, Trinken) als **eigene** Action anlegen, keine bestehende umdeuten |

Hinweis Plugins: Die Doku verlangt „Apex Destruction“ für zerstörbare Objekte. Das ist UE4-Technik; in UE 5.8 ist Chaos
zuständig. Welches Plugin im Projekt aktiv ist und ob ESRPG-Fässer und -Kisten noch zerbrechen, ist zu prüfen.

## 18. Gewässer: Kollision für Schwimmen und Trinken

Ergänzung zu Abschnitten 8 und 9. Jede neue Wasserfläche (Teich, See, Flussabschnitt) muss für ESRPG als Wasser erkennbar sein:

| Was | Wo | Wert |
|---|---|---|
| Objekttyp | Wasser-Actor › Kollisionskomponente › Details › **Collision › Collision Presets** = Custom › **Object Type** | `Water` |
| Antwort auf Wasserabfragen | dieselbe Stelle › Trace Responses | `WaterTrace` nicht ignorieren |
| Vorlage | Ein Wasser aus der ESRPG-Demokarte öffnen und die Kollisionseinstellungen übernehmen | |

Unser eigenes Wassersystem (`AC_AshWater`) kommt mit Brushify-Flächen und dem Water-Plugin zurecht; die ESRPG-Erkennung
(Fallgeräusch „Splash“, Schwimm-Zustand der ESRPG-Figur) hängt aber an diesem Objekttyp. Bei einem neuen Gewässertyp
(Abschnitt 8) beides einstellen.

## 19. Bäume und Foliage: fällbar, versteckbar

**Fällbarer Baum (Regel: jeder Baum ist fällbar).** Zwei Assets gehören zusammen: der Foliage-Typ `FT_AshTree_…` und die
Komponentenklasse, die beim Treffer den Baum-Actor `BP_AshTree_…` an die Stelle setzt.

| Was | Wo | Wert |
|---|---|---|
| Welche Klasse die Instanz ersetzt | Foliage-Typ › Details › **Mesh › Component Class** | Kindklasse von `BP_InstancedComponent_Base` (unsere Baum-Komponente) |
| Kollision der Instanz | Foliage-Typ › **Instance Settings › Collision Presets** | `StaticFoliage` (sonst findet der Prüfer am Spieler den Baum nicht) |
| Sichtweite | Foliage-Typ › Instance Settings › **Cull Distance** Max | für große Bäume deutlich über 6000, sonst verschwinden sie sichtbar |
| Beweglichkeit | Foliage-Typ › Instance Settings › **Mobility** | Stationary |
| Nur Server spawnt | Komponentenklasse › Class Defaults › **SpawnOnServerOnly** | an (Baum-Actor ist repliziert); sonst doppelte Bäume im Koop |
| Dedizierter Server | Komponentenklasse › Class Defaults › **SpawnOnDedicatedServer** | nur aus, wenn der Actor **nicht** repliziert ist |
| Darf versteckt werden | Komponentenklasse › **CanBeHidden** / **HideLevel** | Bäume: aus. Gras, Farn, Büsche: an, mit Stufe |

Der Tausch passiert erst beim Treffer mit dem Werkzeug, nicht bei Annäherung. Der Prüfer dafür ist die
`BP_FoliageCheckerComponent` in der Spielfigur (Kugelradius dort); bei einer neuen Spielerklasse prüfen, dass sie drin ist.

**Gras unter Gebäuden wegnehmen:** `BP_FoliageHideComponent` an das Bauteil hängen (Fundament, Flagge, Lagerfeuer):
Add Component › Settings › **HideOnBeginPlay** an, **ShowOnEndPlay** an, **HideLevelRadiuses** = je Versteck-Stufe ein
Radius; **CollisionComponentTag** nur, wenn statt des Radius die Ausdehnung einer Kollisionskomponente gelten soll
(denselben Tag an diese Komponente schreiben).

## 20. Gegner und Tiere: Verhalten und Wahrnehmung

Das Lager (Abschnitt 10) regelt, **wann** Gegner da sind. **Wie** sie sich verhalten, steht an der Figur und am Controller.

**An der Figur** (`BP_Character_…` › Class Defaults):

| Regler | Wirkung |
|---|---|
| **AI › Default Behavior Tree** | Grundbaum, normal `BT_Base`. Ein Spawnpunkt kann ihn in seinen Spawn-Einstellungen überschreiben. |
| **SubBehaviorTrees** (Map Tag → Baum) | Die vier Einhängepunkte von `BT_Base`: `EasyRPG.BehaviorTree.Orders` → `BT_Sub_Orders_Base`, `…Combat` → `BT_Sub_Combat_Melee_Base` (oder `_Ranged_Base`, `_Bow_Base`), `…Scared` → `BT_Sub_IsScared_Base`, `…NoThreat` → `BT_Sub_NoThreat_Base`. Eigenes Verhalten = eigener Kindbaum hier eintragen, **nicht** `BT_Base` kopieren. Fehlt ein Eintrag, passiert an der Stelle nichts. |
| **IsAgressive** + **CanAttack** | Beides an: greift erkannte Bedrohungen von selbst an und verfolgt sie. |
| **CanBeScared** | An (und `CanAttack` aus): flieht ein Stück und bewertet neu. Für Wild und Dorfbewohner. |
| Erster Patrouillenpunkt | Figur läuft nach dem Spawn dorthin; ohne Punkt bleibt sie um ihren Wachort (`GuardLocation`). |
| **AI Controller Class** | `BP_AIController_Base` oder `BP_AIController_Detour`. Detour weicht aus, braucht aber einen Platz in **Max Agents** (Abschnitt 17); sonst Basis nehmen. |

**Am Controller** (Kind von `BP_AIController_Base` › Komponente `AIPerceptionComponent` › **Senses Config**):

| Regler | Wert | Pflicht |
|---|---|---|
| AI Sight config › **Sight Radius** | Erkennungsweite (Beispiel der Doku 1000) | |
| **Lose Sight Radius** | etwas größer als Sight Radius (1100) | ja |
| **Peripheral Vision Half Angle** | halber Blickwinkel (70) | |
| **Detect Neutrals**, **Detect Friendlies** | an | **immer an**, sonst erkennt die KI Freund und Feind falsch |
| **Max Age** | größer 0 (15 s Sehen, 3 s Hören) | ja |
| AI Hearing config › **Hearing Range** | Hörweite (300) | |

**Leine und Flucht:** Die Verfolgung endet, wenn das Ziel zu weit weg ist oder die Figur zu weit vom Wachort weggelockt
wurde; diese Abstände stehen in den Aufgaben des Kampf-Baums, nicht an der Figur. Fluchtweite (400 bis 500) und
Bedrohungsradius (300) stehen im Angst-Baum. Für Wölfe, Hirsche, Plünderer je einen Kindbaum mit eigenen Werten.

## 21. Bauen: Untergrund, Verbotszonen, neue Bauteile, Flagge

| Was | Wo | Wert |
|---|---|---|
| Editor drosselt im Hintergrund (automatische Prüfungen laufen mit 3 Bildern/s, Zeitwerte wertlos) | Edit › Editor Preferences › General › **Performance** › „Use Less CPU when in Background“ | **aus** (S7even 07.10.); vorher liefen alle Play-Prüfungen gedrosselt, sobald ein anderes Fenster vorn war |
| Worauf gebaut werden darf | Landschaft bzw. Boden-Mesh › Details › **Actor › Tags** | Tag `IsLandscape` **und** Collision › **Generate Overlap Events** an. Bei World Partition ist jeder Landschaftsteil ein eigener Actor: alle prüfen. |
| Bauverbot (um Ruinen, Spawnpunkte) | `BP_BlockBuildingZone` ins Level ziehen und aufziehen | Jeder Actor mit Trigger-Kollision und Tag `BlockBuildingZone` wirkt genauso |
| Platzprüfung eines Bauteils | Bauteil-BP › Kollisionskomponenten mit Tag `BuildCollision` | Überlappt im Baumodus etwas davon, ist der Platz rot |
| Stützprüfung | Bauteil-BP › Kollisionskomponenten mit Tag `CheckSupport`, Preset OverlapAllDynamic | **Alle** müssen Landschaft oder Boden treffen; auf unebenem Brushify-Gelände großzügiger auslegen |
| House-Forge-Bauteile (seit 28.10.) | siehe **§58** | Quelle `Tools/hausteile_plan.py` |
| Neues Bauteil | 1. Kind von `BP_Building_BaseObject`, 2. Zeile in `DT_BuildingObjects` (Mesh, Haltbarkeit, Reparatur), 3. Item in `DT_Items` mit Tag `Building` und Handle `Building` auf diese Zeile, 4. in die Bauliste (`DT_BuildingLists`), die das Baumenü lädt | Beim Tausch auf realistische Meshes danach `BuildCollision`, `CheckSupport` und Sockel an die neuen Maße anpassen |
| Flagge als Baubedingung | noch nicht gebaut. ESRPG-Haken: Interface `BPI_Ownership` (Objekt, das Fremden das Bauen verwehrt) und die Prüfung `CheckBuildStatus` / `TryStartBuildObject` für „ohne Flagge nur Schlafmatte und Lagerfeuer“ | Radius und Ausnahmen werden an der Flagge einstellbar, sobald sie existiert |

**Hammer-Menü (seit 10.10.):** Rechtsklick mit dem Hammer öffnet das Menü und lässt es offen, ein zweiter Rechtsklick schließt es
(vorher nur offen, solange die Taste gehalten wurde). Geändert in ESRPG `BP_PlayerManagerComponent` (`TryHotbarSlotSubInteraction_Server`,
`TryOpenMalletMenu_Client`) durch `Tools/archiv-altes-ash/fix_mallet_toggle.mjs`; zurück zum Halten: Sicherung aus `Ash/Saved/VendorBackup/2026-10-10-hammer/`
zurückkopieren (Editor zu).

## 22. Crafting-Station einstellen

Jede Station (Werkbank, Ofen, Mörser …) hat eine Komponente `CraftingComponent`. Dort stehen die Regler (Station-BP ›
Komponente › Details › **Settings**):

| Regler | Wirkung | Hinweis |
|---|---|---|
| **CraftingListHandle** | Zeile in `DT_CraftingLists` = welche Rezepte die Station anbietet | Unsere gekürzten Listen (Werkbank 36 statt 139) stehen dort |
| **CraftingEnabled** | Station stellt überhaupt her | Haken für „läuft nur mit Brennstoff“: an die `FuelGeneratorComponent` koppeln (baut Claude) |
| **Autocrafting** | Station fängt von selbst an, sobald Zutaten für irgendein Rezept im Fach liegen | Schmelzofen nach ARK-Art |
| **MulticraftCount** | So viele Rezepte laufen gleichzeitig | |
| **CraftingTickTime** | Takt der Fortschrittsanzeige (s) | |
| **CompleteEventBinds** | Nur mit Haken feuert `OnCraftingCompleted` | Berufserfahrung und Quest-Zähler hängen daran |
| Nur Warteschlange zeigen | Station-BP › Interaktionsgraph › Aufruf `OpenCraftingPlace_BPI` › **Only Crafting Queue** | Für Automatik-Stationen: Spieler sieht nur, was gerade läuft |

Das Fach rechts im Fenster: Abschnitt 16. Rezepte freischalten, Qualität und Reparatur sitzen in
`AC_AshProfessions`, nicht in der Station.

## 23. Items: Pflichtfelder für Meshes, Geräusche, Verweise

In jeder `DT_Items`-Zeile gibt es vier Maps mit **festen Schlüsselnamen**. Ein anderer Name wird von keiner Funktion
gefunden; neue Schlüssel brauchen eine Funktion in `BP_ItemsLibrary` (Claude fragen).

| Map | Schlüssel | Wofür |
|---|---|---|
| **StaticMeshes** | `Drop` | Mesh in der Welt (fallengelassen). Pflicht für alles, was man ablegen kann |
| | `Usable` | Mesh in der Hand (Werkzeug, Waffe). Pflicht für Handgegenstände |
| | `Dummy` | Mesh auf der Schaufensterpuppe. Für Kleidung, sonst bleibt die Puppe leer |
| **SkeletalMeshes** | `Usable` | Handgegenstand mit Skelett (Bogen) |
| | `Jess` | Kleidung am ESRPG-Standardskelett. **MetaHuman:** offen, ob derselbe Schlüssel mit passenden Meshes oder ein eigener Schlüssel; nicht blind befüllen |
| **Sounds** | `Take`, `Drop_Grass`/`_Sand`/`_Rock`/`_Wood`/`_Flesh`/`_Splash`, `Impact_Grass`/`_Sand`/`_Rock`/`_Wood`/`_Flesh`, `Whoosh`, `Shoot`, `DryShoot` | Welcher Untergrund gilt, entscheidet das **Physik-Material** der Fläche (Material › Phys Material). Brushify-Materialien brauchen einen der sechs ESRPG-Typen, sonst bleibt es stumm |
| **Handles** | `Building` auf `DT_BuildingObjects` | Item setzt dieses Bauteil (Tag `Building`) |
| | `BuildingList` auf `DT_BuildingLists` | Item öffnet das Baumenü mit dieser Liste (Tag `Building.BuildingPlan`) |
| | `Usable` auf `DT_UsableItems` | erweiterte Handgegenstände (Bogen, Fackel) mit eigener Logik |
| | `Ability` auf `DT_Abilities` | Fähigkeit mit eigenen Werten je Item (Essen, Trank) |

Qualitätsstufen (gut, meisterhaft) teilen sich die Meshes: Maps von der Grundzeile kopieren.

## 24. Kampf und Werkzeuge im Wasser, Kombos

Laut V5-Doku, im Projekt noch nicht ausprobiert. ESRPG erlaubt pro Item eigene Interaktionen mit eigenen Bedingungen,
rein über Tabellen. Normal sperrt die Figur im Wasser alles; das lässt sich hier gezielt öffnen.

| Was | Wo | Hinweis |
|---|---|---|
| Voreinstellung je Haltung | `DT_PlayerStancePresets` (eine Zeile pro Haltung, z. B. Schwert) | enthält Interaktionen direkt oder verweist auf Zeilen der nächsten Tabelle |
| Einzelne Interaktion | `DT_PlayerStanceInteractions` | Felder: **InteractionName** (`MainPressed`, `MainReleased`, `MainPressedAim`, `MainReleasedAim`, `SubPressed`, `SubReleased` = linke/rechte Maustaste, Drücken/Loslassen, mit Zielen), **InteractionTypes** (z. B. `StartBlocking`), Montage/Animation, **RequiredEnergy** |
| Prüfschalter | dieselbe Zeile: `CheckRootMotion`, `CheckUpperBody`, `CheckTiredState`, `CheckFalling`, **`CheckSwimming`** | Haken raus = Bedingung wird nicht geprüft. **Wasserkampf = `CheckSwimming` aus**, `RequiredEnergy` höher |
| Zuordnung zum Item | Item-Handle-Schlüssel `StanceInteractionsPresetKey` auf eine Zeile in `DT_PlayerStancePresets`; sonst Spieler › **StanceInteractionsPresets** (Map je Haltung) | Erst das Preset wird gesucht, dann die Standard-Interaktion |

Blocken liegt als `StartBlocking` auf `SubPressed` (rechte Maustaste); dort kommt später der Schild hin. Kombos über
Tasten gemischt (links, rechts) sind hier ebenfalls Tabellenzeilen.

## 25. Rezepte ändern: Zutaten tauschen, Mengen und Zeiten

Rezepte und Gegenstände stehen in ESRPG-Tabellen (`Content/EasySurvivalRPG/Blueprints/DataTables/`). **Nicht von Hand im
Tabellen-Fenster ändern**: Claude spielt sie aus Dateien in `Tools/ash_tables/` ein, mit Sicherung und Prüfung, dass sich
sonst nichts ändert. Sag Claude einfach, was anders sein soll. So hängt es zusammen:

| Was | Datei (Tools/ash_tables/) | Einspielen |
|---|---|---|
| Eine Zutat in vielen Rezepten gegen eine andere tauschen (z. B. Stoff → Leinen, Palmblatt → Stroh) | `ash_swaps.csv` (Tabelle, Zeile oder *, Spalte, von, zu, Ausnahmen) | `apply_swaps.py`, danach `apply_quality.py` (gute/meisterhafte Stufen ziehen nach) und `setup_crafting.py` |
| Menge, Zeit oder Zutaten eines Ash-Rezepts (z. B. Leinen 3 Faser, 2 s) | `ash_recipes_slice.csv` | `apply_recipes.py <Rezept>` |
| Werte eines Ash-Gegenstands (Name, Stapel, Gewicht, Schlucke, Modell am Boden) | `ash_items_slice.csv` | `apply_items.py <Gegenstand>` |
| Wer ein Rezept wann kann (Start, Beruf mit Stufe, Fund) | `ash_recipe_info.csv` (wird aus Gruppen + `ash_recipe_extra.csv` gebaut) | `build_recipe_info.py`, `apply_crafting_lists.py`, `setup_crafting.py` |

Stand 06.10. (Crafting Task 10): Stoff und Leinen sind ein Material (Leinen, 3 Faser, von Hand und an der Werkbank).
Knochenwaffen brauchen Knochen (`Ash_Bone`). Dach, halbes Dach, Übungspuppe, Komposter, Hühner- und Schweinestall brauchen Stroh
(2 Faser an der Werkbank, brennt im Feuer). Das Strohdach sieht noch aus wie das ESRPG-Holzdach (Platzhalter).

## 26. Wasserbehälter: Schlucke, Leck-Uhr, Knopf am Brunnen

Seit Crafting Task 10 (06.10.) haben Wasserbehälter **Schlucke**: Trinkschlauch 3, Tonkrug 5, Glasflasche 8 (die Glasflasche ist
der frühere „Wasserkrug“). Ein Schluck wirkt wie früher ein ganzer Krug. Leer bleibt der Behälter im Inventar. Am Wasser
**E halten** füllt alle Behälter in Inventar und Schnellleiste; leere ESRPG-Krüge werden dabei volle Glasflaschen.

| Was | Wo | Hinweis |
|---|---|---|
| Wie viele Schlucke ein Behälter hat | Claude sagen → `Tools/ash_tables/ash_items_slice.csv`, Spalte `max_charges` → `apply_items.py` | Steht in DT_Items als **Max Charges**; nicht von Hand im Tabellen-Fenster ändern |
| Welche Gegenstände Wasserbehälter sind | `Content/Ash/Systems/Water/AC_AshWater` › Class Defaults › **Ash › Tuning › Container IDs** | Zeilennamen aus DT_Items |
| Welche Behälter lecken | dort **Leak IDs** (heute nur `Ash_Waterskin`) | |
| Wie schnell der Trinkschlauch leckt | dort **Leak Seconds** (2400 = alle 40 Minuten ein Schluck) | Gemeinsamer Takt für alle Schläuche überall (Inventar, Truhe, Station); ein frisch gefüllter Schlauch ist nach 80–120 Minuten leer |
| An welchen Stationen der Knopf „Behälter füllen“ wirkt | dort **Fill Stations** (Rezeptlisten `Well`, `WaterStorage`) | |
| Wie lange E gehalten werden muss | dort **Hold To Fill** (0,5 s) | |
| Knopf-Text, Titel des Fensters | `Content/Ash/UI/WBP_AshWellContainer` (Brunnen) und `WBP_AshWaterStorageContainer` (Wasserspeicher) › Designer › `BtnFill` / `TextBlock_0` | wie beim Werkbank-Knopf (Abschnitt 16) |

Leer hergestellt: Trinkschlauch (Werkbank, 2 Leder + 1 Sehne) und Tonkrug (4 Lehm von Hand formen, dann am Lagerfeuer oder im
Ofen brennen) kommen ohne Wasser aus der Herstellung. Nach Änderungen im Blueprint: **Compile** und **Save**, nicht während Play.

## 27. Berufe und Qualität

Drei Berufe steigen beim Herstellen: **Holz und Bauhandwerk**, **Leder und Schneidern**, **Schmieden**. Jeder hat 5 Stufen.
Eine neue Stufe schaltet Rezepte frei (Meldung im Spiel). Herstellen gibt nur Berufs-Erfahrung, keine Charakter-Erfahrung.

| Was | Wo | Hinweis |
|---|---|---|
| Erfahrung bis zur nächsten Stufe | `Content/Ash/Systems/Crafting/AC_AshProfessions` › Class Defaults › **Level Thresholds** | Stufe 1 bis 5: 0, 100, 300, 700, 1500. Stufe 2 nach etwa 20 einfachen Aufträgen |
| Erfahrung je Rezept, welcher Beruf, ab welcher Stufe, Start/Beruf/Fund | Claude sagen → `Tools/ash_tables/ash_recipe_info.csv` (gebaut von `Tools/archiv-altes-ash/build_recipe_info.py`) → `Tools/setup_crafting.py` | Start-Rezept 5, Beruf-Rezept 10 × Leiter-Stufe; gut × 1,5, meisterhaft × 2. Nicht in den Class Defaults von Hand ändern, das Skript überschreibt sie |
| Wer die Erfahrung an einer Station bekommt | fest: wer den Auftrag gestartet hat (auch bei geschlossenem Fenster); beim Lagerfeuer/Ofen ohne Start-Knopf, wer das Fenster zuletzt offen hatte | |
| Nachlernen | fest: 2 s und 10 s nach dem Erscheinen der Figur (Spielstart, Laden, Wiederbeleben) lernt jeder Spieler alle Rezepte bis zu seiner Stufe nach; ein Sprung über mehrere Stufen lernt alle dazwischen | heilt alte Spielstände, wenn Claude Rezepte einer Stufe ändert |

**Qualität** gibt es als eigene Gegenstände mit „(gut)“ oder „(meisterhaft)“ im Namen. „Gut“ kann man mit einer höheren
Berufsstufe herstellen, „meisterhaft“ nur mit einem gefundenen Bauplan.

| Stufe | Haltbarkeit | Wirkung (Schaden, Holz-/Erzschaden, Rüstung, Kälteschutz, Hitzeschutz) | Zutaten |
|---|---|---|---|
| gut | × 1,5 | × 1,2 | × 1,5 (aufgerundet) |
| meisterhaft | × 2 | × 1,4 | × 2 |

**Zum Testen:** im Spiel Konsole `ke * AshTestBeruf Holz 2` setzt den eigenen Beruf sofort auf eine Stufe und lernt alle
Rezepte bis dahin (Berufe `Holz`, `Leder`, `Schmieden`; Stufe 1–5). Im Koop im Fenster des Gastgebers eingeben. Danach steht
z. B. „Stein-Beil (gut)“ im Herstellen-Fenster. Zurücksetzen geht damit nicht (eine niedrigere Stufe vergisst keine Rezepte) –
dafür Play neu starten. Prüfung: `Tools/run_check.sh Tools/archiv-altes-ash/check_test_beruf.py ASH-BERUFCHECK`.

Welche Gegenstände Qualitätsstufen haben: `Tools/ash_tables/ash_quality.csv` (30 Werkzeuge, Waffen, Kleidung). Die Faktoren stehen in
`Tools/ash_tables/apply_quality.py` (LEVELS); nach einer Änderung lässt Claude `apply_quality.py` laufen, dann entstehen alle
Qualitätszeilen neu. Reparatur an der Werkbank: Abschnitt 16.

**Berufs-Übersicht (Taste B):** zeigt rechts in der Bildmitte je Beruf Stufe, Erfahrung bis zur nächsten Stufe und einen Balken;
jeder Spieler sieht seine eigenen Werte, sie frischen sich alle 0,5 s auf. Sie öffnet nur ohne offenes ESRPG-Fenster (dort kommen
Tasten der Figur nicht an). Fenster: `Content/Ash/UI/WBP_AshProfessions` (Designer: Titel `Title`, Namen `TxtName0–2`, Balken `Bar0–2`,
Breite `PanelSize` › Width Override, Abstand zum Rand `Panel` › Slot › Offsets Left). Andere Taste: in `BP_AshPlayerCharacter` im
Event Graph den Knoten „B“ durch eine andere Taste ersetzen (Claude sagen, damit `Tools/archiv-altes-ash/add_crafting.mjs` Abschnitt 7 mitzieht).


## 28. ESRPG-Voraussetzungen im Tal (geprüft 06.10., `Tools/check_valley_esrpg_setup.py`)

| Punkt | Wo | Stand |
|---|---|---|
| **Bauen** | jeder Landschafts-Teil (`Landscape`, 4× `LandscapeStreamingProxy`) › Details: Actor **Tags** + `IsLandscape`, Collision › **Generate Overlap Events** an | **seit 06.10. gesetzt** (`Tools/archiv-altes-ash/fix_valley_landscape_build.py`, Prüfung `check_valley_build.py`); Testkarte `L_AshTests_V2` (`--map /Game/Ash/Dev/Maps/L_AshTests_V2`, Prüfung `check_building_meshes.py`). Neue Landschafts-Teile und neue Karten brauchen beides wieder – ohne Überlappungs-Ereignisse ist jedes Bauteil rot. Bett nur auf gebautem Boden (PlacedOnLandscape aus, ESRPG-Vorgabe). Ein Fundament wirklich setzen = Handtest |
| Bauverbot | Actor `BP_BlockBuildingZone` (ESRPG) bzw. Trigger mit Tag `BlockBuildingZone` | noch keine (z. B. um Lager, Ruine) |
| Fällbare Bäume / Sammelpflanzen | `FT_AshTree_*`, `FT_AshCollectable_*` | ok (nur-Server-Spawn an, nicht versteckbar, Bäume wie ESRPG `BlockAll`, Pflanzen `StaticFoliage`) |
| Schritt-/Treffergeräusche | Landschafts-Ebenen (Grass, Forest, Mud, Snow …) › Layer Info › **Phys Material** mit Oberfläche Grass/Sand/Rock/Wood | seit 06.10.: Gras/Wald → `PM_Grass`, Wüste/Matsch/Pfützen/Schnee → `PM_Sand`; ungemalte (automatisch gefärbte) Flächen über das **Default Phys Material** jedes Landschafts-Teils → `PM_Grass` (`Tools/archiv-altes-ash/fix_valley_physmats.py`, Prüfung `check_valley_surfaces.py`: 120 Gras, 3 Sand von 123). Felsen/Klippen sind Meshes mit eigenem Material |
| Wasser für ESRPG | Fluss/Seen › Collision › Antwort auf `WaterTrace` | Fluss/Seen selbst ignorieren es – richtig so: die AshWater-Bereiche setzen beim Spielstart Objekttyp Water und antworten auf `WaterTrace` (geprüft 06.10.: Strahl trifft an Fluss und See 2). Fluss/Seen zusätzlich antworten lassen = jede Wasserfläche doppelt |

## 29. Schriften und UI-Pinsel (Interface)

Seit 07.10. (Interface Task 1). Alles liegt unter `Content/Ash/UI/Style` bzw. `Content/Ash/Core`; angelegt von
`Tools/setup_ui_style.py`, Logik von `Tools/add_ui_style.mjs`, Prüfung `Tools/check_ui_style.py`.

| Was | Wo | Hinweis |
|---|---|---|
| **Farben, Schriftgrößen** | `Content/Ash/UI/Style/DT_AshUiStyle`, Zeile `Default` | **Die einzige Stelle für Farben.** Doppelklick, Zeile `Default` wählen, Farbe ändern (z. B. `Text`, `Gold`, `Health`), Save. Wirkt beim nächsten Play. `BaseFontPx` 19 = Grundgröße, `MinFontPx` 15 = kleinste Schrift. `BuildWood`/`BuildStone` = Tönung der Bauteil-Plätze |
| ESRPG-Rahmen, die Ash ersetzt | dieselbe Zeile, `EsrpgFrameTextures` | Namen der ESRPG-Texturen (`T_UI_Button_001`, `T_UI_Button_002`, `T_UI_Button_LongFrame_001`), die `Restyle` gegen den Ash-Kasten tauscht |
| Pinsel-Liste, 9-Slice-Ränder | dieselbe Zeile, `Brushes` und `BrushMarginPx` | Name → Textur; Rand in Pixeln der Textur (die Pinsel sind doppelt so groß gezeichnet wie sie erscheinen) |
| Schriften | `Content/Ash/UI/Style/F_AshOswald` (Titel, Versalien), `F_AshSourceSans` (Fließtext; Eintrag „Bold“ = halbfett), `F_AshCormorant` (Erzähltexte) | daneben die Schrift-Dateien `FF_*`; Quelle `G:/AshLager/Fonts`, Lizenzen `docs/reference/lizenzen-schriften.md` |
| Pinsel | `Content/Ash/UI/Style/Brushes/T_AshUI_*` | Übersicht: `docs/tests/bilder/interface/stil-pinsel.png` |
| Symbole | `Content/Ash/UI/Icons/T_AshIcon_UI_*` | weiß, Farbe kommt aus dem Widget; die Gegenstands-Symbole `T_AshIcon_<Zeile>` daneben gehören zur Asset-Leiter |
| Texte | `Content/Ash/Core/Localization/ST_Ash_UI` | Quelle ist `Tools/ash_tables/ash_ui_strings.csv` (Spalte `de`, `en` = Rohübersetzung). Text ändern: dort, dann `setup_ui_style.py` – direkt in der String Table geänderte Texte überschreibt der nächste Lauf |
| Orte im Tal | `Content/Ash/Core/DT_AshPlaces` | 8 Orte: Name (aus `ST_Ash_UI`, noch Platzhalter wie `[Dorf]`), Mitte in cm, Radius, Symbol, Dienste. `BFL_AshUI.GetPlaceName` nennt den nächsten Ort im Radius, sonst „im Tal“ (für Kompass und Karte, ab Task 3/4) |
| Balken, Ringe, Karte | `M_AshBar` (`Fill`, `Color`, `Glow`), `M_AshRing` (`Fill`, `Color`, `Critical`), `M_AshMapParchment` (`MapRT`, `Parchment`) | Werte über Material-Instanzen; das Aussehen der Karte wird in Task 4 abgestimmt |
| Testfenster | `Content/Ash/UI/Windows/WBP_AshStyleProbe` | im Designer ESRPG-Optik; in Play nach dem Knopf „Restyle“ Ash-Optik |

**Pinsel neu zeichnen:** Claude ändert `Tools/archiv-altes-ash/render_ui_brushes.py` und lässt es laufen (schreibt nach `G:/AshLager/UI`), danach
`setup_ui_style.py`: es importiert jede PNG neu, die neuer ist als ihr Asset. Von Hand geht es auch: im Content Browser Rechtsklick
auf die Textur › **Reimport**. Danach müssen in der Textur stehen: Texture Group **UI**, **sRGB** an, Mip Gen Settings
**NoMipmaps**, Compression **UserInterface2D** (setzt das Skript selbst; `check_ui_style.py` prüft es).

**Schrift neu importieren:** neue TTF unter gleichem Namen nach `G:/AshLager/Fonts/<Familie>/` legen, im Content Browser die
`FF_*`-Datei › **Reimport**. Eine neue Schrift-Art (anderer Schnitt, andere Familie) macht Claude (Font-Asset und Typeface-Eintrag).

**Tabellen und Skript:** `setup_ui_style.py` füllt `DT_AshUiStyle` und `DT_AshPlaces` nur, wenn sie neu sind oder Zeilen fehlen
(Saat: `Tools/ash_tables/ash_ui_style.csv`, `ash_places.csv`). Danach gilt, was im Editor steht – deine Änderungen bleiben.

**ESRPG-Vorlagen fest in Ash-Optik (seit 10.10.):** Tooltips, Knopf `UI_Button`, Spielstand-Eintrag, Ja/Nein-Rückfrage, Laden/Speichern,
Pausemenü und Ladebildschirm sind nicht mehr nur zur Laufzeit umgefärbt, sondern in der Vorlage selbst umgestellt
(`Tools/restyle_esrpg_templates.mjs`, Probe mit `--dry`; Sicherung `Ash/Saved/VendorBackup/2026-10-10-vorlagen/`). Taucht irgendwo
noch alte ESRPG-Schrift auf (orange, „Easy Survival RPG“-Optik), Claude den Fensternamen nennen – die Vorlage kommt in die Liste
`TEMPLATES` des Skripts. Von Hand in diesen Vorlagen nichts ändern; ein neuer Skript-Lauf würde Schriften/Farben wieder setzen.

**Einfache Tooltips (seit 01.11.):** nur über `BFL_AshUI.SetAshTip` (Widget, Text), nie über `SetToolTipText`, das zeigt immer die Engine-Schrift Roboto. Ohne Text übernimmt die Funktion den im Designer eingetragenen Tooltip. `check_schrift.py` sucht `SetToolTipText` im Ash-UI.
Seit 28.10. auch Schadenszahlen, Namensschild/Leben über Figuren, Stall-Anzeige, Emote-Menü, Codeschloss, Chat, Koop-Sitzungen u. a.
(16 Vorlagen mehr). Knöpfe und Werte haben eigene Schrift-Variablen (`TextFont`, `NameTextFont`, `ValueTextFont`), die beim Aufbau
die Beschriftung setzen; das Skript stellt sie im Klassen-Standard und an jedem eingebauten Knopf um (`FONT_VARS`, Liste `VAR_ONLY`
= nur diese Variablen). Nur einzelne Vorlagen: `--nur=UI_A,UI_B` (Fenster, die ein anderer Chat offen hat, auslassen). Prüfung im
Spiel: `bash Tools/run_check.sh Tools/check_schrift.py ASH-SCHRIFT` zählt alle Textfelder der Play-Welt, legt jede umgestellte
Vorlage einmal an, trifft die Testpuppe A (Schadenszahl) und öffnet Pausemenü › Speichern und die Beenden-Rückfrage.
Wichtig: Nach einer Umstellung halten schon geladene Fenster im laufenden Editor noch die alte Knopf-Schrift (Kopie beim Laden) –
erst ein Editor-Neustart oder ein Skript-Lauf über das Fenster selbst zeigt sie neu.

## 30. Menüs: Hauptmenü-Bild, Ladebilder, Einstellungs-Slot, Spielstart (Interface Task 6)

- **Hauptmenü-Bild:** Textur `Content/Ash/UI/Menus/T_AshMenu_Siegel` (links 35–40 % bewusst dunkel fürs Band). Austauschen: neue Textur gleichen Namens importieren (UI-Gruppe, keine Mips) – das Band (`WBP_AshMenuBand`, Element `Bg`) holt sie per Name. Seit 10.10. füllt es den ganzen Schirm ohne Verzerren; was über den Rand ragt (auf Breitbild oben und unten), wird abgeschnitten (S7even 10.10.). Funktion `FitBg` passt die Größe alle 0,25 s an die Fenstergröße an (Seitenverhältnis des Originals 1672 × 941). Ein neues Bild mit anderem Seitenverhältnis: Claude die Maße nennen. Die Hauptmenü-Karte `L_AshMainMenu` ist leer (10.10.) – dort nichts mehr hineinstellen, das Menü braucht nur den GameMode in den World Settings.
- **Ladebilder:** füllen seit 10.10. den ganzen Schirm wie das Menübild (`WBP_AshLoadingScreen`, Funktion `FitImage`, ScaleBox „Scale to Fill“); Tipp-Zeile und „Lädt …“ liegen mit leichtem Schatten auf dem Bild (Vorlage `UI_LoadingScreen`, `Tools/restyle_esrpg_templates.mjs`).
- **Ladebilder und Tipps:** `Content/Ash/UI/Menus/WBP_AshLoadingScreen` → Class Defaults → `Random Images` (Wald, Archiv, Gebirge) und `Random Tips` (Texte aus `ST_Ash_UI`, Zeilen `tip_1`…`tip_7` in `Tools/ash_tables/ash_ui_strings.csv`). Angebunden über `BP_AshGameInstance` → Funktion `AddLoadingScreen`.
- **Spielstart:** Project Settings → Maps & Modes: `Game Default Map = L_AshMainMenu`, `Game Instance Class = BP_AshGameInstance` (steht in `Ash/Config/DefaultEngine.ini`, wirkt nach Editor-Neustart). Die Hauptmenü-Karte (Kopie von `Demo_Menu`) hat in den World Settings den GameMode `BP_AshGameMode_MainMenu` (HUD `BP_AshHUD_MainMenu` → `WBP_AshMainMenu`).
- **Figurwahl:** `BP_AshGameInstance` → Class Defaults → `Player Character Classes` (0 = Mann `BP_AshPlayerCharacter`, 1 = Frau `BP_AshPlayerCharacter_F`; die Frau trägt bis zur MetaHuman-Montage dieselbe Gestalt).
- **Welt eröffnen (Host):** Startwerte in `BP_AshGameInstance` → `Host Max Players`, `Host Day Length`, `Host Weather`, `Host Storm`.
- **Einstellungs-Slot:** Spielstand-Slot `AshSettings` (`Ash/Saved/SaveGames/AshSettings.sav`), Felder in `Content/Ash/Core/BP_AshSettingsSave` (`AshFovFP`, `AshFovTP`, `AshTextSize`, …; Standardwerte = Class Defaults). Zeilen und Seiten des Einstellungsfensters: `Tools/add_menus.mjs` (Tabelle `SET`/`PAGES`), Texte `set_*` in `ash_ui_strings.csv`. Zum Zurücksetzen die Datei `AshSettings.sav` löschen.
- **Pause:** `BP_AshHUD` → Class Defaults → `Pause Menu Widget Class = WBP_AshPauseMenu` (die Welt läuft weiter).
- **Slice-Ende testen:** im Spiel Konsole `ke * AshTestSliceEnd`; die Rückmelde-Adresse steht in `BP_AshGameState` → Class Defaults → `Slice Feedback Url`.

## 31. Testgelände: Räume und Test-Tische (Karte `L_AshTests_V2`)

Die alte Karte `L_AshTests` ist am 01.11. gelöscht. Die Testkarte ist `L_AshTests_V2`, die Räume stehen in
`Tools/testkarte_v2/umzug.json` und in §60. Bis zum Tal-Neubau wird dort getestet.

- **Test-Kisten** stehen in den passenden Höfen: Kleidung in Hof 1, Rohstoffe, Metall und Steinwerkzeug in Hof 5 Herstellen,
  Bauteile und Pläne in Hof 6 Bauen, Krüge in Hof 8 Wasser.

**Test-Tisch einrichten** (Gegenstände liegen einfach auf dem Tisch, wie im alten Projekt):

1. Einen Tisch ins Level stellen, z. B. `Content/Vendor/Brushify/DesignPacks/Medieval/Buildings/Geometry/Props/Furniture/Tables/S_TableWooden`.
2. `BP_Item` aus `Content/EasySurvivalRPG/Blueprints/InteractionObjects/Items` auf den Tisch ziehen.
3. Im Detail-Fenster des Gegenstands:
   - **Item Handle** → Data Table `DT_Items`, Row Name = die Zeile (z. B. `Weapon_Torch`, `Tool_StoneHatchet`, `Ash_Knife`).
   - **Amount** = Menge (meist 1).
   - **Simulate Physics** ausschalten – sonst fällt oder rollt er beim Spielstart.
4. Gegenstand mit dem Verschiebe-Pfeil (Z, blau) so hinstellen, dass er auf der Platte liegt. Tipp: `End` lässt ihn auf die
   Fläche darunter fallen.
5. Speichern.

- Aufgehobenes ist weg, bis Play neu startet – jeder Start setzt die Karte zurück.
- Beispiel: Tisch `Ash_Test_Tisch_Beispiel` (Fackel, Stein-Beil, Messer, Bogen, Stein-Spitzhacke). Auf `L_AshTests_V2` steht er nicht. Neu
  aufstellen: `Tools/archiv-altes-ash/place_test_tisch.py` (setzt ihn an die alte Stelle x 7 m / y 30 m und speichert die Karte); Prüfung im Spiel: `Tools/run_check.sh Tools/archiv-altes-ash/check_test_tisch.py ASH-TISCHCHECK`.
- Hinweis für Skripte: Die Höhe eines Gegenstands nach dem Modell messen, nicht nach den Actor-Grenzen – `BP_Item` hat eine
  unsichtbare Interaktionskugel von etwa 1,3 m.

## 32. Speichern-Fenster nach Claudes Umbauten

Nach einem Umbau-Lauf von Claude fragt der Editor beim Play-Start oder beim Schließen oft „Save Content“ mit einer langen Liste
(z. B. `WBP_AshHUD`, `AC_AshBandit`, `BP_HUD_Game`, `UI_DeathMenu`, `MI_Siegelkette_*`).

- Claudes Skripte **speichern selbst** und laden alles hoch. Was danach noch in der Liste steht, hat der Editor nur neu übersetzt
  (abhängige ESRPG-Blueprints, Materialien) – inhaltlich ist nichts neu.
- **So geht es am saubersten:** oben den Haken in der Kopfzeile heraus (alles abwählen), nur die Karte anhaken, an der du selbst
  gebaut hast (meist `L_AshTests_V2`), dann **Save Selected**. Hast du nichts selbst geändert: **Don't Save**.
- Alles speichern macht nichts kaputt, aber ESRPG-Dateien erscheinen dann in Git als geändert. Das stört nur beim Nachverfolgen;
  Claude rührt solche Dateien nicht an, wenn sie nicht zum eigenen Auftrag gehören.
- Nie speichern oder kompilieren, während Play läuft (Grundregeln oben).

## 33. Herstellen-Fenster: Kategorien, Spalten, Maßstab

- **Kategorien zuklappen:** im Spiel auf eine Überschrift der Rezeptliste klicken („–“ offen, „+“ zu). Der Zustand gilt, bis das
  Spiel endet (`WBP_AshHUD` › Variable `CollapsedGroups`); er wird nicht gespeichert.
- **Welche Kategorie ein Rezept bekommt:** nach dem hergestellten Gegenstand (`WBP_AshHUD` › Funktion `GroupOf`). Werkzeug,
  Waffen, Kleidung, Überleben und Material kommen aus der Gegenstandsart in `DT_Items`; Bauteile nach ihrem Zeilennamen:
  `Door`/`Window` → Türen und Fenster, `Foundation`/`Ramp`/`Stairs` → Fundamente, `Wall`/`Fence` → Wände, `Ceiling`/`Roof` → Dächer,
  Stationen (`Campfire`, `Workbench`, `Furnace`, `Chest`, `Bed` …) → Stationen, sonst Einrichtung. Ein neues Bauteil landet also
  richtig, wenn sein Zeilenname eines dieser Wörter enthält. Die Namen der Kategorien stehen in
  `Tools/ash_tables/ash_ui_strings.csv` (Zeilen `grp_*`).
- **Spalten, Reihen, Maßstab der Fächer:** Vorgabe im Werkzeug (`Tools/add_windows.mjs`, Funktionen `LayoutCrafting`,
  `FitStation`): von Hand 7 × 3 Fächer, an Werkbank und Lagerfeuer Rucksack 4 breit × 5 Reihen, Maßstab 0,86 bzw. 0,92,
  Rezeptliste 470 breit. Wunschwerte Claude nennen – ein Neuaufbau würde Handänderungen im Widget überschreiben.
- **Fenster skaliert mit der Auflösung:** alle Fenster hängen an der Bildschirmgröße (DPI-Skalierung der Engine, Project Settings
  › User Interface › DPI Scale Rule „Scale To Fit“, Design Screen Size 1920 × 1080, seit 01.11.). Ab 16:9 gleiche Werte wie zuvor mit „Shortest Side“ (1080 Pixel Höhe = Maßstab 1, 1440 = 1,33, 2160 = 2).
  Schmaler bleibt die Breite immer 1920 Einheiten, die Lage ist die von 1080p, alles wird nur kleiner (16:10 um 10 %); so liegt die rechte Platzspalte im Inventar nie über den Werten. Dort nichts ändern, ohne Claude Bescheid zu geben – die Fenster sind darauf abgestimmt. Prüfung je Größe: `Tools/check_hud.py --res <B>x<H>`.

## 34. Gegenstand ändern: wo stelle ich was ein? (eigene Gegenstands-Blueprints, 10.10.)

Seit 10.10. hat jeder Hand-Gegenstand und jede Station einen **eigenen Blueprint**. Modell und Lage stehen im Blueprint, die
Tabellen enthalten nur noch Daten. Was du im Blueprint änderst, sehen beide Spieler, und die Vorschau beim Aufstellen zeigt es auch.

- **Hand-Gegenstände** (Fackel, Messer, Schärfstein, Stein-/Metallbeil, Stein-/Metallspitzhacke, Stein-/Metallschaufel, Hammer,
  Holzspeer): `/Game/Ash/Items/<Name>/BP_Ash<Name>` (Speer: `/Game/Ash/Items/Spear/BP_AshWoodenSpear`, Bogen:
  `/Game/Ash/Items/BP_AshBow`).
  - **Modell und Griff:** Bauteil **AshMesh** auswählen › Details › Static Mesh (Modell), Location/Rotation/Scale (Lage in der Hand).
    Das geerbte `StaticMeshComponent` bleibt leer, sonst sieht der Mitspieler ein zweites Modell.
  - **Fackel – Flamme, Licht, Ton:** Bauteile **ParticleSystem** (Flamme), **PointLight** (Licht: Intensity, Attenuation Radius,
    Light Color), **Audio** (Ton). Sie sitzen auf der Spitze des Fackel-Modells; nach einem Modell-Tausch dort nachschieben.
  - **Bogen:** das Bauteil **SkeletalMeshComponent** nicht ausschalten und nicht auf „Hidden in Game“ stellen. Es wird nur nicht
    gezeichnet, aber der Pfeil startet an ihm. Sonst fällt der Pfeil neben den Schützen.
- **Stationen** (Werkbank, Kiste, Fahne, Wandfackel, Bett, Lagerfeuer, Schlafrolle): `/Game/Ash/Items/BP_Ash<Station>` (Flagge =
  `BP_AshFlag`). Modell und Größe im Bauteil **StaticMesh**. Baukollision und Stützpunkte sind eigene Bauteile, sie wachsen beim
  Skalieren des Modells **nicht** mit; Claude passt sie an, wenn du die Größe stark änderst.
- **Name, Werte, Stapel, Haltbarkeit, Rezept:** `DT_Items` / `DT_Blueprints`. Bitte über Claude (`Tools/ash_tables`), sonst
  überschreibt der nächste Tabellen-Lauf deine Handänderung.
- **Haltung und Hand-Sockel:** `DT_UsableItems`, Spalten `EquipmentStance` und `SocketName`. Die Spalten `StaticMesh` und
  `RelativeTransform` bleiben leer bzw. neutral.
- **Modell am Boden (fallengelassen):** `DT_Items` › `StaticMeshes` › Eintrag „Drop“.
- **Neuer Gegenstand mit eigenem Blueprint:** Claude Bescheid geben. Er trägt ihn in `Tools/item_bps_plan.py` ein und legt ihn mit
  `Tools/setup_item_bps.py <Name>` an. Prüfen kann man das mit `Tools/archiv-altes-ash/check_item_bps.py`.

## 35. Waffen und Pfeil: wo stelle ich was ein? (Paket 7c, 10.10.)

- **Modell und Griff der Kampfaxt:** im Blueprint `/Game/Ash/Items/BattleAxe/BP_AshBattleAxe`, Bauteil **AshMesh** (Static Mesh,
  Location/Rotation/Scale) – wie bei den Werkzeugen (§34).
- **Griff der Schwerter (seit 22.10.):** je Schwert ein Hand-Sockel am Körper `SKM_MH_Ash_M_BodyMesh` (Knochen `hand_r`):
  `AshGrip_Sword_Wood`, `AshGrip_Sword_Iron`, `AshGrip_Sword_Steel`. Der Sockel trägt die ganze Lage, das Bauteil **AshMesh** in
  `BP_AshWoodSword`/`BP_AshSword`/`BP_AshSteelSword` steht auf 0 (nur der Maßstab bleibt, Eisen 0,85). Einstellen im Skelett-Editor des
  Körpers: Sockel wählen, Rechtsklick → *Add Preview Asset* → `SM_AshWoodSword` / `SM_Sword` (Weapon_Pack) / `SM_AshSteelSword` – die
  Vorschau zeigt genau das Spiel. Die Banditen halten das Eisen-Schwert am gleichnamigen Sockel des Jess-Modells `SK_Jess_Accessory_001`
  (Lage wie der alte `socket_weapon_r`). Werkzeug: `Tools/schwert_griff.py` (liste, anlegen, bandit).
- **Schaden, Holz-/Erzschaden, Haltbarkeit, fehlende Kennzeichen (z. B. reparierbar):** `Tools/ash_tables/ash_weapons.csv`, dann Claude
  `apply_weapons.py` → `apply_quality.py <Rezept>` → `apply_meshes.py` → `apply_icons.py` laufen lassen (Stufen gut/meisterhaft
  werden neu abgeleitet).
- **Pfeil-Bruch und Liegezeit:** Blueprint `/Game/Ash/Items/Arrow/BP_AshArrowProjectile`, Kategorie *Ash|Pfeil*:
  `BreakChanceWorld` (Wand/Boden/Baum, 0,10), `BreakChanceCharacter` (Figur, 0,25), `StuckLifetime` (steckende Pfeile, 600 s).
  Bruchstücke: `BP_AshArrowBroken` → Class Defaults → *Initial Life Span* (30 s).
- **Pfeil-Modell:** `/Game/Ash/Items/Arrow/SM_AshArrow` (gedrehte Kopie des Brushify-Pfeils, Spitze nach vorn). Im Flug:
  `DT_Projectiles` Zeile `Ammo_Bow_Arrow` (setzt `Tools/archiv-altes-ash/setup_arrow.py`), am Boden: `ash_meshes.csv` Zeile `Ammo_Arrow`, auf der Sehne:
  `BP_AshBow` Bauteil **Arrow**. Neues Modell: Claude `make_arrow_meshes.py --force` laufen lassen.
- **Pfeil auf der Sehne ausrichten:** `/Game/Ash/Items/BP_AshBow` öffnen → links **Components** → **Arrow** → rechts **Details → Transform**:
  Location (X = entlang des Pfeils), Rotation, Scale (z. B. X 0,9 = kürzer); Vorschau im Reiter **Viewport**, dann Compile + Save.
  Ziel: hinteres Ende an der Sehne, Schaft auf der Bogenhand. Claudes Skripte setzen dort nur das Modell, Lage/Drehung bleiben deine.
- **Banditen-Beute:** `Tools/ash_tables/ash_loot_slice.csv`, Format `Zeile:Chance:Min-Max[:Haltbarkeit von-bis]` (z. B.
  `Weapon_Sword:0.3:1-1:23-69` = 30 %, beschädigt 23–69), dann `apply_loot.py`. Welche Liste eine Rolle nutzt: `Tools/archiv-altes-ash/setup_bandits.py`
  (`ROLES[…]["loot"]`). Beutesack-Modell: ESRPG `BP_LootContainer`, Bauteil **Mesh** (Jutesack).
- **Reparatur-Kosten:** Werkbank-Regel aus Crafting Stufe 1: je Zutat aufgerundet Rezept-Menge × 0,5 × fehlender Anteil der Haltbarkeit
  (`AC_AshProfessions` → `RepairShare`).

## 36. Wolf: wo stelle ich was ein? (Paket 7d, 10.10.)

- **Leben:** `/Game/Ash/Characters/Enemies/DT_AshEnemyAttributes`, Zeile `Ash_Wolf` (`MaxHealth` 80; setzt `Tools/archiv-altes-ash/setup_bandits.py`).
- **Laufen, Abstände:** Blueprint `/Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf` → Class Defaults: `WalkSpeed` 200, `RunSpeed` 500,
  `AggressionDistance` (ab hier greift er an, 30 m), `ChasingDistance` (so weit verfolgt er, 40 m), `CanAttack` muss an sein.
  Claude setzt sie mit `Tools/archiv-altes-ash/create_wolf.py` (Liste `BASE_VALUES`) – dort ändern, sonst überschreibt der nächste Lauf deine Werte.
- **Biss, Rudel, Flucht, Kadaver:** Bauteil `/Game/Ash/Systems/Combat/AC_AshWolf` → Class Defaults, Kategorie *Ash|Wolf*:
  `BiteDamage` 20, `BiteCooldown` 3 s (je Wolf), `PackBiteGap` 0,8 s (zwischen zwei Wölfen), `BiteRange` 190 cm, `BiteHitDelay` 0,35 s
  (Zeit zum Blocken/Rollen), `HitReactCooldown` 1,5 s, `RingRadius` 170 cm und `RingSpin` 12 °/s (Einkreisen), `FleeBelowHealth` 0,25,
  `CarcassDelay` 2,17 s. Dauerhaft: `Tools/archiv-altes-ash/create_wolf.py` (Liste `AW_VALUES`).
- **Revier (wie viele, wann, wo):** auf der Karte das Revier-Objekt anklicken (`BP_AshWolfDen`, auf dem Testgelände `Wolfsrevier_Feld`
  und `Wolfsrevier_Raum`) → Details, Kategorie *Ash|Wolf*: `PackMin`/`PackMax` (Rudelgröße), `PackSpots` (Startplätze relativ zum
  Revier; so viele Plätze, so viele Wölfe höchstens), `ActiveFromHour`/`ActiveToHour` (21–5), `ActivateRadius` 45 m (Spieler so nah →
  Rudel kommt), `DeactivateRadius` 80 m (alle Spieler weiter weg → Rudel schläft), `HuntRadius` 25 m (jagt den nächsten Spieler),
  `RespawnDays` 2 (neues Rudel nach so vielen Spieltagen, wenn alle tot sind). Neues Revier: `BP_AshWolfDen` in die Karte ziehen,
  Werte setzen, **SaveID negativ und eindeutig** (z. B. −920003). Auf `L_AshTests_V2` stehen beide Reviere draußen hinter Hof 3 Kampf,
  beim Wolfsfeld. Das Aufstell-Skript ist gelöscht, Änderungen direkt auf der Karte.
- **Beute im Kadaver:** `Tools/ash_tables/ash_loot_slice.csv`, Zeile `Ash_Wolf_Carcass`, dann `apply_loot.py`.
- **Aussehen:** Modell und Animationen aus dem Animal Variety Pack (`/Game/Vendor/AnimalVarietyPack/Wolf`); Animations-Blueprint
  `ABP_AshWolf`. Nach Änderungen an der Logik baut Claude ihn mit `Tools/archiv-altes-ash/add_wolf.mjs figur` neu – danach immer
  `Tools/archiv-altes-ash/setup_wolf_anim.py` (sonst laufen Stehen/Gehen/Rennen nicht mehr in Schleife).
- **Wer mit wem kämpft:** ESRPG-Tabelle `DT_Relationships`, Zeile `Wolf` (Freund Wolf; Feind Spieler, Menschen, Banditen, Tiere).

## 37. Tod und Grab: wo stelle ich was ein? (Paket 7e, 10.10.)

- **Am Boden (Koop):** Bauteil `/Game/Ash/Systems/Combat/AC_AshDowned` → Class Defaults, Kategorie *Ash|Tuning*: `DownedSeconds` 30
  (so lange liegt man, bevor man stirbt), `ReviveHoldSeconds` 3 (so lange muss der Helfer E halten), `ReviveHealth` 0,25 (Leben nach dem
  Aufstehen, Anteil), `ReviveRange` 250 cm (so nah muss der Helfer sein). Allein, wenn niemand steht, oder beim Schwimmen stirbt man sofort.
- **Grab:** `/Game/Ash/Items/BP_AshGrave` – Bauteil **Mesh** (Modell, Jutesack, ohne Physik), Class Defaults `ContainerName` („Grab“),
  `GraveDays` (3 Spieltage). `DestroyTime` rechnet Claude mit `Tools/setup_tod_grab.py grab` aus `GraveDays` × Tageslänge
  (`BP_AshWeatherManager` → `DayLengthMinutes`) – nach einer Änderung von Tagen oder Tageslänge das Skript laufen lassen.
- **Was ins Grab geht:** Inventar und Schnellleiste; die Ausrüstung bleibt angezogen (fest in `Tools/add_tod_grab.mjs`, Funktion
  `AshMakeDeathLoot`). Leeres Inventar und leere Schnellleiste → kein Grab.
- **Aufwachen:** am zuletzt benutzten Bett oder an der Schlafrolle (gilt erst nach dem Hinlegen), sonst am Startpunkt (Player Start der
  Karte). `AfterRespawnDelay` an `BP_AshPlayerCharacter` (Kategorie *Ash|Tuning*, 0 s) verzögert Ausrüstung-Zurückgeben und Versetzen.
- **Grundausstattung nach dem Aufwachen:** ESRPG `RespawnEquipmentHandle` an der Spielfigur (Class Defaults, Kategorie Customization).
- **Erfahrung beim Tod:** ESRPG setzt sie auf den Anfang der aktuellen Stufe zurück (`BP_PlayerManagerComponent.Death_Server`) –
  bleibt vorerst so (S7even 10.10.).
- **Texte** (Todesbildschirm, „Aufhelfen (E halten)“): `Tools/ash_tables/ash_ui_strings.csv` (Zeilen `w2_dead_*`, `w2_bed`, `w2_start`,
  `downed_revive`), dann `setup_ui_style.py`.

## 38. Objekte auf den Boden setzen (Tastenkürzel, 10.10.)

- Im Level-Viewport (vorher einmal hineinklicken) mit ausgewähltem Objekt: **Ende** = auf den Boden darunter; **Alt + Ende** =
  Drehpunkt auf den Boden; **Shift + Ende** = Unterkante auf den Boden (für Modelle mit Drehpunkt in der Mitte).
- Darunter muss etwas mit Kollision liegen. Gegner (Wolf, Bandit) einfach mit **Ende** setzen – die Kapsel stellt sie richtig hin.
- Navigationsnetz: nach dem Setzen oder Verschieben von Gegnern ist **nichts** zu bauen („Build Paths“ unnötig) – das Projekt erzeugt
  das Netz im Spiel selbst rund um die Figuren (Navigation Invoker).

## 39. Animationen sichten: Karten im Lager (Animations-Kapitel, 11.10.)

- **Neu seit 14.11.: Anims-Lager `J:\Lager\AshLager_Anims`.** Urteile je Nummer auf der Seite [Animations-Urteil](https://claude.ai/artifact/W2rK88mVEqgvybtYTqDskT). Unter `Content/Sichtung` liegen neun kleine Karten `L_Sicht_Anim_…`
  (höchstens rund 40 Figuren je Karte, damit sie schnell laden): `1_springen`, `2_ausweichen`, `3_klettern`, `4_leiter_schwimmen`,
  `5_benutzen`, `6_arbeiten`, `7_treffer_tod`, `8_zustaende_sitzen` (Kandidaten je Lücke der Bedarfsliste
  `docs/analysis/2026-11-10-animationen-bestand-bedarf.md`) und `figuren` (je Paket die mitgelieferten Figuren mit einer Idle-Animation).
  Öffnen: Lager starten, Doppelklick auf die Karte. Vorne steht ein großes Schild mit dem Kartentitel, jede Reihe ist eine Lücke (Schild links),
  jede Figur hat ein blaues Schild mit **Nummer** (z. B. `3.07`), Name, Paket, Länge und „umrechnen“, wenn das Skelett nicht der UE5-Manny ist.
  Die Figuren bewegen sich erst mit **Alt + S** (Simulieren, **Esc** beendet). Fliegen: rechte Maustaste + **W/A/S/D**.
  Nummern an Claude nennen. Neu bauen: `Tools/lager_anim_sichtung.py <karte>` (Auswahl in `Tools/anim_sichtung_kandidaten.json`),
  Liste aller Figuren: `J:\Lager\AshLager_Anims\Saved\anim_sichtung.json`. Die alten Karten unten zeigen auf das gelöschte alte Lager.

- Im **Lager** (nicht Ash) liegen unter `Content/Sichtung` fünf Karten: `L_Sichtung_1_GASP`, `_2_Kampf`, `_3_Bewegung`, `_4_Tiere` und
  `_5_Rest` (alles, was nicht auf 1–4 steht: aussortierte Pakete, Schusswaffen, Doppelte, Mischräume, Montagen, kleine Pakete,
  Hilfsdateien – sortiert nach Grund → Paket → Pose; ohne Modell nur Schild).
  Doppelklick im Content Browser öffnet sie (Lager ~10–17 GB Arbeitsspeicher – Ash dabei besser zu).
- **Alt + S** = Simulieren: alle Figuren im Bild spielen ihre Animation in Schleife (nur sichtbare werden animiert). **Esc** beendet.
- Fliegen: rechte Maustaste halten + **W/A/S/D**, Mausrad dabei = Tempo.
- Aufbau: je Paket ein großes Schild, dahinter Reihen nach Pose in fester Reihenfolge (1 Stehen, 2 Gehen/Laufen, 3 Sprinten …
  17 Tod, 18 Sonstiges; leere Reihen fehlen). Jede Figur hat ein Schild mit **Nummer** und Name – Nummer an Claude nennen.
- Die Sichtungs-Seite (Artifact „Ash Animations-Sichtung“) zeigt zu jedem Platz die passenden Kandidaten mit derselben Nummer.
- Karten neu bauen / Pakete herunternehmen macht Claude per Skript (`Tools/archiv-altes-ash/sichtung_karte.py`, `sichtung_karten_pruefen.py`);
  Figuren von Hand löschen geht auch – danach kurz Bescheid geben, damit Liste und Seite nachgezogen werden.
- **Schwert-Karte** `L_Sichtung_11_Schwert` (23.10.): alle Schwert-Animationen aller Lager-Pakete, 1433 Figuren mit Nummern
  **W1–W1437** – 9CG W1–418, Essential Sword & Shield W419–797, Flexible Combat W798–849, kleine Pakete W850–887 (Free 100, Free Anims Mix,
  Modern RPG, Open World Locomotion, Quaternius, RamsterZ), Simple Survival 1H W888–1111, SnS Animset Pro W1112–1253, Sword Animset Pro
  W1254–1437. Reihen je Paket: 1 Stehen, 2 Ziehen/Wegstecken, 3 Gehen, 4 Gehen in Kampfhaltung, 5 Laufen, 6 Laufen in Kampfhaltung,
  7 Sprinten, 8 Start/Stopp, 9 Drehen, 10 Geduckt, 11 Leichte Angriffe/Kombos, 12 Schwere Angriffe/Aufladen, 13 Lauf-/Sprung-/Luftangriffe,
  14 Block, 15 Bewegen im Block, 16 Parade/Konter, 17 Hinrichtung/Schleich-Angriff, 18 Opfer, 19 Ausweichen/Rolle, 20 Springen/Fallen/
  Klettern, 21 Treffer/Niederschlag/Aufstehen, 22 Tod, 23 Blickrichtung, 24 Gesten/Benutzen. Doppelte fehlen (9CG nur UE5-Skelett ohne
  Root-Motion-Kopien, Kubold nur In-Place). Neu bauen: `ue_remote.py "G:/Game/Tools/archiv-altes-ash/sichtung_karte.py schwert" --project AshLager`
  (ändert die W-Nummern), nur zählen: `… schwert probe`. Index: `AshLager/Saved/sichtung_schwert.json`.
  Achtung: Auf der Karte vom 23.10. stehen Quaternius W870–874 (`StandardSword_Regular_*`) noch unter Stehen, es sind Hiebe;
  das Werkzeug sortiert sie inzwischen richtig, ein Neubau verschiebt aber die W-Nummern im Quaternius-Feld.
- **Auswahl-Karte Stehen mit Schwert** `L_Sichtung_Schwert_Stehen` (23.10.): die 17 Kandidaten der Seite „Stehen mit Schwert“
  nebeneinander, alle zur Kamera gedreht, Nummer blau darüber. Bauen mit `Tools/archiv-altes-ash/lager_auswahl_karte.py <liste.json> <Kartenname>`
  (JSON-Liste [[Kürzel, Animations-Pfad], …]); Bilder dazu mit `Tools/archiv-altes-ash/lager_pose_bilder.py <liste.json> <Ordner>`.


- **Dorf-Karte** `L_Sichtung_17_Dorf` (29.10.): 467 Häuser, Mauern, Zäune, Tore, Türme, Mühlen, Brücken, Brunnen und Laternen aus 20 Lager-Paketen, je Paket eine Reihe mit Nummern, auch Blueprint-Häuser. Bau: `Tools/lager_ressourcen_karte.py dorf` (Paketliste `Tools/archiv-altes-ash/ressourcen_sichtung_packs.json` › `dorf`), Liste mit Größen in `G:/AshLager/AshLager/Saved/ressourcen_dorf.json`. Die House-Forge-Prefabs stehen außerhalb der Bodenplatte.

## 40. Bewegung: wo stelle ich was ein? (eigene Bewegung, 12.10.)

- **Tempo:** `BP_AshPlayerCharacter` → Klassen-Standards → `WalkSpeed` (250), `RunSpeed` (Joggen, 500), `SprintSpeed` (Rennen, 800),
  `CrouchSpeed` (150). **Geduckt sprinten** (Sprint-Taste im Ducken, kostet Ausdauer wie Sprinten): `AshDuckSprintTempo` (326 =
  Tempo der normalen Paket-Ducken-Animation); das normale Ducktempo bleibt `CrouchSpeed`. Beschleunigung, Bremsen, Reibung, Sprung, Luftsteuerung und Schwerkraft stehen im Bauteil
  **Character Movement** (Demo-Werte 1500 / 2000 / 8 / 700 / 0,35 / 1,75). Ändert sich `CrouchSpeed`, danach
  `Tools/bewegung_setup.py ducken` laufen lassen (Ducken-Blend-Spaces haben das Tempo eingebaut).
- **Waffe ziehen/wegstecken:** seit 13.10. über die Waffen-Halterungen (§41): die Zieh-Bewegung läuft als Montage im Oberkörper,
  die Ausrüsten-Zustände des Pakets laufen nur noch sofort durch (Rate 50). Tempo: `AC_AshHolster` → `ZiehRate` / `WechselDauer`.
- **Sprung-Animation:** kommt nur aus dem Paket. An `BP_AshPlayerCharacter` sind ESRPGs `JumpAnims` leer und `DefaultJumpAnim` ohne
  Zeile, sonst spielt ESRPG eine zweite Sprung-Animation darüber.
- **Kamera:** wie ESRPG (Handtest 12.10.: die Demo-Kamera war schlechter, auch wegen des Fadenkreuzes). Werte in der Tabelle
  `EasySurvivalRPG/Blueprints/DataTables/DT_StanceCameraSettings`, Spalte `CameraSettings` je Haltung (Abstand, Versatz,
  Nachlauf), `AimingCameraSettings` beim Zielen; Höhe des Kamera-Arms = Position des Bauteils SpringArmComponent (Z 60).
- **Welche Haltung ein Gegenstand bekommt:** in `ABP_AshPlayer_MH` die Funktion `AshFindPuppet`. Einhändig: Schwert, Werkzeug, Stein,
  Fackel. Zweihändig: Speer, Zweihänder, Stangenwaffe. Alles andere: Beine aus dem Paket, Arme wie bei ESRPG. Ändern am besten per
  Werkzeug (`Tools/archiv-altes-ash/bewegung_abp.mjs haltung`, Listen `ONE`/`TWO`).
- **Animationen tauschen:** die Blend Spaces in `/Game/Ash/Characters/Animations/Bewegung/MH` (Gehen, Joggen, Rennen) und
  `Bewegung/BS_Ash_Base_Crouch_BH/1H/2H` (Ducken) öffnen und Animationen hineinziehen. Achsen: Richtung −180…180 Grad, Tempo 0…800.
- **Füße zu hoch oder zu tief:** Stellknopf `Tools/bewegung_setup.py koerperhoehe <z>` (Körper-Mesh, Standard −97).
- **Angriffe, Treffer-Reaktion, Rolle, Tod tauschen:** nicht von Hand in der Tabelle, sondern in `Tools/bewegung_setup.py`, Liste
  `AKTIONEN` (Zeile → Animation in `Bewegung/MH`, Kanal: `StateSlot` = ganzer Körper, `UpperBody` = Oberkörper, `DefaultSlot` = Rolle).
  Danach `aktionen` (schreibt `DT_AshAnimations_Player`, legt je Angriffs-Zeile eine eigene Kopie an) und `marken` (Treffer- und
  Kombo-Marken aus der bisherigen Jess-Animation übertragen) laufen lassen, dann `aktionen_pruefen`. Jede Angriffs-Zeile braucht eine
  eigene Animation, weil das Kombo-Ziel (nächste Zeile) in der Animation steckt. Ablauf der Kombo: `docs/reference/bewegung-einbau.md`.
- **Haupt-Blueprint der Figur:** `Bewegung/ABP_AshFigur` (Paket); `Bewegung/ABP_AshJessSchicht` nur vorübergehend für Bogen/Block/Schwimmen.
- **Rolle weiter/langsamer:** `Tools/bewegung_setup.py` oben `ROLLE_WEITE` (Wurzelweg-Faktor, 1,5 ≈ 3,6 m) und `ROLLE_RATE` (1,05), dann `aktionen`.
- **Sprint-Angriff:** Zeilen `Attack_<Waffe>_Run` in `DT_AshAnimations_Player` (Animation tauschen wie oben über `AKTIONEN`).
- **Ziehen/Wegstecken-Tempo:** `ZIEH_RATE` in `bewegung_setup.py` (1,2), dann `bewegung_setup.py ziehen_oben`.
- **Fackel nur im Lichtplatz:** `BP_AshPlayerCharacter` → Komponente `HotbarContainer` → `Container Slot Settings` (10 Einträge:
  Platz 1–9 „Restriction Disabled Items“ = Weapon_Torch, Lichtplatz „Restriction Enabled Items“ = Weapon_Torch). Neu setzen mit
  `Tools/archiv-altes-ash/hotbar_lichtplatz.py` (Liste `LICHT`, z. B. später die Laterne dazu).
- **Ich-Sicht-Kamera:** Zeile `Player_FirstPerson` in ESRPGs `DT_StanceCameraSettings` muss Länge 0 haben (X 2, Lag 100). Der Teil
  `bewegung_setup.py kamera_haltungen` (alle Haltungen 30/330/8/55) lässt sie seit 15.10. aus – am 14.10. hatte er sie mit überschrieben,
  die Ich-Sicht ging nicht mehr (S7even 15.10.). Prüfung `Tools/check_first_person.py`.
- **Sitzen:** Taste X = Tastatur-Knoten „X“ im EventGraph von `BP_AshPlayerCharacter` (dort umstecken). Nur im Stehen (unter 50 cm/s,
  `AshSitzenTaste`; S7even 15.10.: im Sprint glitt er ins Sitzen). Animationen: `ABP_AshFigur`
  AnimGraph, die vier „Sequence Evaluator“-Knoten vor dem Kanal `DefaultSlot` (oben nach unten: Hinsetzen, aus der Hocke, Sitzen,
  Aufstehen); Längen 1,4 / 1,4 / 2,17 / 1,75 s stehen in `AshUpdate` (bei anderer Animation dort mit anpassen).
  Seit dem GASP-Umbau gibt es die vier Knoten **zweimal** (alter Kanal und GASP-Kanal, `bewegung_abp.mjs sitzen_gasp`, S7even 15.10.:
  „Sitzen geht nicht mehr“) – Animation tauschen: `bewegung_setup.py` SITZ_ANIMS, dann `sitzen_abp` (setzt beide).
  Die Weichen Hocke/Schleife/Ende und der Rückweg zur Bewegung wechseln **ohne Überblendung** (`sitzen_blend`) – die vier
  Animationen teilen sich eine Zeit, eine Überblendung zeigte kurz den Stand (S7even 15.10.). Prüfung `sitzen_verlauf_bew`.
- **Hinrichtungen/Schleichangriff:** Wehrlos-Grenze 25 % und Dauer 4 s stehen in `Tools/archiv-altes-ash/add_bandit.mjs` (`WehrlosPruefen`), Abstände
  (100/90/80 cm), Suchweite 1,7 m und Blickwinkel in `Tools/archiv-altes-ash/bewegung_abp.mjs` Schritt `hinrichtung`; Animationen tauschen: Spieler über
  `AKTIONEN` (Zeilen `Attack_<Waffe>_ExecVorn/_ExecHinten/_Schleich`), Gegner in `bewegung_setup.py` `GEGNER_ZEILEN` → `bandit_zeilen`.


## 41. Waffen-Halterungen: wo stelle ich was ein? (13.10., neu aufgebaut 13.10. mittags)

Weggesteckte Waffen hängen an drei Stellen:
- **Hüfte links**: die zuletzt benutzte Einhand-Waffe.
- **Hüfte rechts**: die davor benutzte.
- **Rücken**: lange Waffen (Speer, Bögen, Schaufeln, Hacken).

Gebaut ist das in `/Game/Ash/Systems/Combat/AC_AshHolster` (Bauteil **AshHolster** an `BP_AshPlayerCharacter`).

### 41.1 Feinjustierung: jede Waffe hat ihren eigenen Sockel

Jede Waffe hat für jeden Platz einen **eigenen Sockel** am Körper:
- **Hüft-Waffen** (Schwert, Beile, Messer, Spitzhacken, Hämmer …): `AshHalter_L_<Name>` und `AshHalter_R_<Name>`, z. B. `AshHalter_L_Sword` und `AshHalter_R_Sword`.
- **Rücken-Waffen** (Speer, Bögen, Schaufeln, Hacken): `AshHalter_Ruecken_<Name>`, z. B. `AshHalter_Ruecken_Bow`.

Die Waffe hängt **ohne Versatz** direkt am Sockel. Darum zeigt die Vorschau im Skelett-Editor genau das, was du im Spiel siehst.

1. Content Browser → `/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh` doppelklicken → oben den Reiter **Skeleton** wählen.
2. Links im **Skeleton Tree** ins Suchfeld den Sockel eingeben, z. B. `AshHalter_L_Sword`.
   - Hüft-Sockel hängen unter `pelvis`, Rücken-Sockel unter `spine_03`.
   - Siehst du keine Sockel: im Skeleton Tree auf das Zahnrad → bei *Sockets* „Show All Sockets“ wählen.
3. **Rechtsklick auf den Sockel → Add Preview Asset** → das Modell der Waffe wählen. Im Suchfeld den Namen eingeben, z. B. `SM_Sword`, `StoneAxe_Mesh`, `SM_AshSpear_Wood_001`. Welches Modell zu welcher Waffe gehört, steht in `AC_AshHolster` → Class Defaults → **LageMesh** neben **LageName**.
4. Sockel anklicken und zurechtschieben:
   - **W** = verschieben, **E** = drehen.
   - Für genaue Werte rechts **Details → Socket Parameters**: *Relative Location*, *Relative Rotation*.
5. Die Vorschau-Waffe kannst du am Sockel lassen; sie kommt nicht ins Spiel. Dann **Speichern** (Strg+S).
6. Ansehen: Ash → Play → Waffe wegstecken, Kamera drehen. Links und rechts stellst du getrennt ein, jede Seite hat ihren eigenen Sockel.

**Vorsicht:** Die Sockel gehören jetzt dir; meine Werkzeuge setzen sie nicht zurück. Nur `halter_item_sockel --neu` würde alle wieder auf die Startlage setzen; das mache ich nur auf deinen Wunsch.

**Tipp:** Die Figur steht im Skelett-Editor in der Grundhaltung. Im Spiel bewegt sich das Becken etwas mit, die Waffe folgt ihm.

Die Platz-Sockel `AshHalter_HuefteL`, `AshHalter_HuefteR` und `AshHalter_Ruecken` braucht nur noch eine Waffe ohne eigenen Sockel, außerdem das Hand-Ziel beim Ziehen (wohin die Hand greift).

### 41.2 Weitere Stellknöpfe

| Was | Wo | Wert |
|---|---|---|
| Wie schnell Ziehen/Wegstecken läuft | `AC_AshHolster` → Class Defaults → **Ash › Halterung** → `ZiehRate` | 1,2 (1,0 = Paket) |
| Wie lange ein Wechsel A → B dauert | dort `WechselDauer` | 1,2 s |
| Wie stark die Hand zur Hüft-Halterung gezogen wird | dort `HueftIK` | 1,0 (0 = aus, dann greift die Hand an den Rücken wie im Paket) |
| Wie weit Hüft-Waffen im **Ducken** nach hinten kippen (damit sie nicht durch Bein und Boden gehen) | `AC_AshHolster` → `KippDuck` | 40° |
| … und im **Sitzen** | dort `KippSitz` | 80° (liegen flach hinter der Figur) |
| Welcher Gegenstand wohin kommt | `ArtNamen`/`ArtWerte` (1 Hüfte, 2 Rücken, 3 Fackel = nie am Körper), Quelle: Liste `ART` in `Tools/bewegung_setup.py` | |

**Neuer Gegenstand soll an den Körper:** siehe 41.3.

**Einstellung „Waffen am Körper zeigen“:**
- Sie wird im Einstellungs-Spielstand gespeichert (Feld `AshShowHolster`) und gilt nur für diesen Rechner.
- Die Zeile im Einstellungsfenster fehlt noch, die baut der Menü-Chat. Bis dahin ist sie über `BFL_AshSettings.SetShowHolster` schaltbar.

### 41.3 Neue Waffe einführen: fester Ablauf (S7even 13.10.)

> Der vollständige Ablauf für Claude, inklusive Fragerunde und Kampf-Schritte, steht im Skill `.claude/skills/neue-waffe-werkzeug/SKILL.md` (17.10.).

Jede neue Waffe und jedes neue Werkzeug geht durch diese Schritte. Claude erledigt die Bau-Schritte von sich aus und fragt dich nur
nach Schritt 3 und 6.

1. **Gegenstands-Blueprint** mit dem Bauteil **AshMesh**: Modell und Griff in der Hand (§34). Claude: `Tools/item_bps_plan.py` +
   `setup_item_bps.py`.
2. **Halterung festlegen:** Hüfte, Rücken oder nie am Körper (Liste `ART`). Claude lässt laufen: `halterung_daten`, `halter_lage`,
   `halter_item_sockel`. Damit entstehen die neuen Sockel `AshHalter_L_/R_<Name>` bzw. `AshHalter_Ruecken_<Name>`.
3. **Du: Sockel ausrichten** (§41.1). Claude nennt dir dafür die Sockel-Namen und das Modell für *Add Preview Asset*.
4. **Animationen** (Claude):
   - Haltung einhändig/zweihändig.
   - Angriffs-Zeilen (Kombo 1–3, aus dem Lauf, Hinrichtung vorn/hinten, Schleichangriff), wenn nötig mit eigener Kopie.
   - Marken übertragen (Treffer, Kombo-Fenster, Zustände).
   - Zieh- und Wegsteck-Bewegung und den Griff in der Hand prüfen.
   - **Fernwaffe (Bogen-Muster, Essential Bow 19.10.):** Clip-Satz je Haltung stehend/geduckt: Anlegen (Aim_Begin), Ziel-Schleife, Spannen (Draw_Begin, auf die Spannzeit gedehnt), Halte-Schleife, Lösen (Release), Nachladen (Reload_Back aus dem Zielen, Reload_Hip gesenkt), Zielversätze (AimOffset Aim/Draw, 9 Posen), Leerlauf, Hüftschuss-Kette (Attack_10/13/14) und Nahkampf-Kette (Attack_01/02/05/07/09); Zeilen `Ash_<Waffe>_Ess_*` in `DT_AshAnimations_Player`, Werte in `bogen_setup.py essential_werte`.
5. **Werte, Symbol, Rezept** (Claude): Waffenwerte, Bild, Herstellung.
6. **Prüfen:** Claude lässt die Halterungs- und Kombo-Prüfungen mit der neuen Waffe laufen. Du bekommst Punkte für den nächsten Handtest.

Nach dem Slice ändert sich Schritt 2/3: Dann gibt es nur noch drei Platz-Sockel am Körper und einen Sockel „Halter“ am Modell der Waffe.

## 42. Animationen anpassen, Sockel verschieben, Notifies bearbeiten (Schaden, Geräusche …) (13.10.)

### 42.1 Welche Datei spielt wirklich?

- **Spieler:** Es spielen die MetaHuman-Kopien in `/Game/Ash/Characters/Animations/Bewegung/MH/` (Namen `AS_…_Seq_MH`).
  - Die Originale im Paket (`/Game/Vendor/SimpleSurvivalAnimationPack/…`) **nicht** bearbeiten.
  - Sie spielen nicht im Spiel, sondern dienen als Quelle für neue Kopien.
- **Banditen** (Gegner-Teil der Hinrichtungen, Betäubung): `/Game/Ash/Characters/Animations/Bewegung/Jess/`.
  Dort liegen die Animationen (`…_Seq_Jess`) und die Halte-Montagen (`AM_…`).
- **Welche Animation zu welcher Handlung gehört:** Tabelle `/Game/Ash/Characters/Animations/DT_AshAnimations_Player` (Spieler) bzw.
  `DT_AshAnimations_Bandit` (Banditen).
  - Der Zeilenname ist die Handlung, z. B. `Attack_Sword_A1` = erster Schwerthieb.
  - In der Zeile steht die Animation oder Montage, die dafür spielt.
- **Wichtig:** Viele Angriffe haben **je Waffe eine eigene Kopie**, z. B. `AS_2H_Attack_01_Seq_Spear_MH`, `…_Polearm_MH` oder
  `AS_1H_Attack_01_Seq_Torch_MH`.
  - Was du in einer Kopie änderst, gilt nur für diese Waffe.
  - Welche Datei eine Zeile benutzt: Zeile in der Tabelle anklicken → Spalte Animation/Montage → Doppelklick öffnet die Datei.

### 42.2 Animation öffnen und ansehen

1. Im Content Browser die Datei doppelklicken. Der **Animations-Editor** öffnet sich.
2. Unten liegt die **Zeitleiste**:
   - Leertaste = abspielen/anhalten.
   - Pfeiltasten = Bild für Bild.
   - Mit dem roten Strich springst du an eine Stelle.
3. Rechts unter **Asset Details** stehen die wichtigen Felder:
   - **Rate Scale** – Tempo nur dieser Animation (1 = normal, 1,2 = 20 % schneller). Wirkt überall, wo die Datei spielt.
   - **Enable Root Motion** / **Force Root Lock** – legt fest, ob die Animation die Figur bewegt (Rolle, Lauf-Angriff: an) oder an der
     Stelle lässt (Zieh-Bewegungen: aus, Root Lock an). Nur ändern, wenn du den Grund kennst, sonst rutscht oder springt die Figur.
4. Speichern mit **Strg+S** (oder oben Save). Ohne Speichern ist die Änderung beim Neustart weg.

### 42.3 Notifies: was ist das, welche gibt es?

Ein **Notify** ist eine Markierung auf der Zeitleiste: „An dieser Stelle passiert etwas.“ Es gibt zwei Arten:
- **Einzel-Notify** (ein Punkt), z. B. Treffer auslösen oder Schritt-Geräusch.
- **Zeitraum-Notify** (ein Balken von–bis), z. B. „Kombo-Fenster offen“ oder „greift gerade an“.

Die wichtigsten bei uns:

| Notify | Art | Wozu | Wo setzen |
|---|---|---|---|
| `BP_Notify_TraceDamage` | Punkt | **Schaden austeilen** | genau in dem Bild, in dem die Waffe treffen soll |
| `BP_NotifyState_ContinueAttack` | Balken | Kombo-Fenster: ein Klick in diesem Zeitraum löst den nächsten Schlag aus. Feld **NextAnim** = Zeile des nächsten Schlags | kurz nach dem Treffer bis kurz vor dem Ende |
| `BP_NotifyState_InteractionState` | Balken | Zustand setzen (z. B. „Attacking“, „UpperBody“); sperrt Laufen und andere Aktionen | über die ganze Angriffs-Bewegung |
| `BP_NotifyState_BlockUsedSlot` | Balken | Schnellleiste gesperrt, kein Waffenwechsel mitten im Schlag | wie InteractionState |
| `BP_Notify_Footstep` | Punkt | **Schritt-Geräusch und Staub** je Untergrund. Felder `FootstepType` (Gehen/Rennen/Landen …), `IsLeftFoot`, `PlaySound` | in dem Bild, in dem der Fuß aufsetzt |
| `BP_Notify_PlayItemSound` | Punkt | Geräusch des Gegenstands in der Hand, nach Name (`SoundName`), z. B. Schwung | wo es klingen soll |
| **Play Sound** (Engine) | Punkt | **beliebiges Geräusch** (Sound-Datei auswählen), z. B. Schnaufen, Klirren | wo es klingen soll |
| **Play Particle Effect / Play Niagara Effect** (Engine) | Punkt | Effekt (Funken, Staub) an einem Knochen oder Sockel | wo er erscheinen soll |
| `BP_Notify_ItemUsed` | Punkt | Essen/Trinken wirkt jetzt, der Gegenstand wird verbraucht | am Ende des Schluckens/Beißens |

**Wie viel Schaden** ein Treffer macht, steht **nicht** in der Animation. Das legen die Waffenwerte fest (`Tools/ash_tables/ash_weapons.csv`,
siehe §35). Die Animation sagt nur, **wann** getroffen wird.

### 42.4 Notify bearbeiten, verschieben, neu setzen

1. Animation öffnen (42.2). Die Notifies stehen unter der Zeitleiste in **Spuren** (Zeilen mit Namen).
2. **Verschieben:** Notify anklicken und nach links oder rechts ziehen. Tipp: erst mit den Pfeiltasten das richtige Bild suchen, dann das
   Notify an den roten Strich ziehen.
3. **Einstellungen ändern:** Notify anklicken, rechts unter **Details** die Werte ändern, z. B. `FootstepType` oder `NextAnim`. Bei Play
   Sound sind das die Sound-Datei, die Lautstärke (`Volume Multiplier`) und die Tonhöhe (`Pitch Multiplier`).
4. **Neues Notify:**
   - Rechtsklick in eine Spur an der gewünschten Stelle → **Add Notify…** (Punkt) oder **Add Notify State…** (Balken).
   - Aus der Liste wählen. Engine-Notifies wie *Play Sound* stehen direkt dort; ESRPG-Notifies heißen `BP_Notify_…` bzw. `BP_NotifyState_…`.
5. **Löschen:** Notify anklicken, dann Entf.
6. **Neue Spur für deine eigenen Notifies:** links bei den Spuren auf **+** klicken (oder Rechtsklick → *Add Track*) und einen Namen
   geben, z. B. **S7even**.
7. Speichern (Strg+S). Zum Prüfen Play starten und die Handlung ausführen.

**Achtung, damit deine Arbeit nicht überschrieben wird:**
- **Fremde Spuren:** Claudes Skripte schreiben die Spuren **`AshKampf`** (Kampf-Marken: Treffer, Kombo, Zustände) und **`AshZiehen`** bei
  jedem Lauf **neu** (`Tools/bewegung_setup.py marken` bzw. `zieh_marken`).
  - Änderst du dort etwas von Hand, sag Claude Bescheid: welche Datei, welches Notify, welche Zeit. Dann übernimmt er es ins Skript.
  - **Eigene Geräusche und Effekte** gehören in eine eigene Spur (z. B. „S7even“). Die fasst kein Skript an.
- **Koop:** Notifies laufen auf jedem Rechner. Für Geräusche und Effekte ist das richtig. Ein eigenes Notify, das Ausdauer, Leben oder
  Gegenstände ändert, würde im Koop aber doppelt wirken. Dafür immer Claude fragen, es braucht eine Server-Prüfung.
- **Treffer-Zeitpunkt:** Die Rolle aus dem eigenen Schlag ist ab 0,35 s erlaubt (`AC_AshDodge` → `DodgeAttackCancel`). Liegt das
  Treffer-Notify später, kann die Rolle den Schlag vor dem Treffer abbrechen. Faustregel: `TraceDamage` vor 0,35 s setzen, sonst
  `DodgeAttackCancel` mit anpassen.

### 42.5 Sockel anpassen (wo Gegenstände an der Figur hängen)

Erst überlegen, **was** sich verschieben soll. Oft ist der Sockel gar nicht die richtige Stelle:

| Du willst … | richtige Stelle |
|---|---|
| **ein** Gegenstand sitzt schief in der Hand | sein Blueprint, Bauteil **AshMesh** → Location/Rotation (§34). Betrifft nur diesen Gegenstand. |
| **alle** Gegenstände einer Hand sitzen gleich falsch | der Hand-Sockel am Skelett (siehe unten) |
| eine Waffe an Hüfte oder Rücken hängt falsch | ihr eigener Sockel `AshHalter_L_/R_/Ruecken_<Name>` am Körper (§41) |
| welchen Sockel ein Gegenstand benutzt | `DT_UsableItems` → Spalte `SocketName` (Waffen/Werkzeuge `socket_weapon_r`, Fackel `hand_r_torch`, Bögen `AshGrip_Bow_<Hunter|Wood|Long|Legend>`, seit 18.10.) |

**Sockel am Skelett verschieben:**
1. `/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh` öffnen und oben auf den Reiter **Skeleton** wechseln.
2. Links im **Skeleton Tree** den Sockel suchen, z. B. `socket_weapon_r` ins Suchfeld eingeben. Sockel hängen unter ihrem Knochen
   (z. B. `hand_r`).
3. **Vorschau mit Gegenstand:** Rechtsklick auf den Sockel → **Add Preview Asset** → das Modell wählen (z. B. `SM_Sword`). Jetzt siehst
   du die Waffe in der Hand.
4. Den Sockel anklicken:
   - Im Fenster mit den Pfeilen verschieben (Taste W) und mit den Ringen drehen (Taste E).
   - Für genaue Werte rechts unter **Details** → Relative Location / Relative Rotation eintragen.
5. **In Bewegung prüfen:** rechts oben **Preview Scene Settings** → eine Animation wählen (z. B. einen Schwerthieb) und abspielen.
6. Speichern (Strg+S). Das Vorschau-Modell dient nur zum Ansehen und kommt nicht ins Spiel.
7. **Neuer Sockel:** Rechtsklick auf einen Knochen → **Add Socket** → umbenennen. Damit ein Gegenstand ihn benutzt, muss der Name in
   `DT_UsableItems` → `SocketName` stehen. Das trägt Claude ein, weil Skripte die Tabelle schreiben.

**Vorsicht:** Ein Hand-Sockel gilt für **alle** Gegenstände, die ihn benutzen.
- Ein verschobener `socket_weapon_r` verschiebt Schwert, Beil, Messer, Speer usw. gleichzeitig.
- Nach dem Ändern deshalb kurz alle Waffen in der Hand ansehen.

### 42.6 Animation austauschen: umrechnen und in die Tabelle einhängen

Paket-Animationen gehören zum Paket-Skelett (Mannequin). Auf der Figur spielen sie erst, wenn sie auf das MetaHuman **umgerechnet** sind.

**Umrechnen (Paket → MetaHuman):**
1. Im Content Browser die Paket-Animation suchen, z. B. unter `/Game/Vendor/SimpleSurvivalAnimationPack/Animation/Sequence/1H/Attack/`.
2. Rechtsklick → **Retarget Animations…**
3. Im Fenster einstellen:
   - **Source**: bleibt das Paket-Modell.
   - **Target**: `SKM_MH_Ash_M_BodyMesh`.
   - **IK Retargeter**: `Bewegung/RTG_AshManny_To_MH`. Für Banditen stattdessen `RTG_AshManny_To_Jess`.
4. Unten den **Ausgabe-Ordner** `/Game/Ash/Characters/Animations/Bewegung/MH` und als Endung (Suffix) **`_MH`** wählen. Bei Banditen
   ist es der Ordner `…/Bewegung/Jess` mit der Endung `_Jess`.
5. **Export Animations** klicken. Die neue Datei heißt dann z. B. `AS_1H_Attack_01_Seq_MH`.
6. **Nie eine vorhandene `_MH`-Datei überschreiben lassen.** Der Editor legt sonst eine `…_MH1`-Kopie an, und Montagen, die auf die alte
   Datei zeigen, gehen kaputt. Lieber einen neuen Namen wählen (z. B. `…_MH_neu`) und danach in der Tabelle umhängen.
7. Kurz prüfen: die neue Datei öffnen und abspielen. Steht die Figur zu tief, oder schwebt die Kleidung wie ein Kleid? Dann Claude
   Bescheid geben, der Umrechner braucht dafür eine bestimmte Einstellung.

**Einhängen in die Tabelle:**
1. `DT_AshAnimations_Player` öffnen und die Zeile der Handlung suchen, z. B. `Attack_Sword_A2` = zweiter Schwerthieb.
2. Im Eintrag **Animation** die neue Datei auswählen. **Montage** bleibt leer, außer die Zeile hatte schon eine.
3. Den Kanal (**Slot**) so lassen, wie er war:
   - `StateSlot` = Angriffe (ganzer Körper, mit Wurzelbewegung).
   - `UpperBody` = nur Oberkörper (Treffer-Reaktion, Trinken).
   - `DefaultSlot` = ganzer Körper (Rolle).
4. Speichern.

**Notifies in die neue Datei übernehmen** (42.4). Die alte Datei zum Vergleich daneben öffnen:
- **Angriff:** `TraceDamage` (Treffer-Moment), `ContinueAttack` mit **NextAnim** auf die Zeile des nächsten Schlags (beim letzten
  Schlag der Kombo keine), `InteractionState` „Attacking“ und `BlockUsedSlot` über die ganze Bewegung.
- **Gehen/Laufen/Ducken:** `BP_Notify_Footstep` an jedem Fuß-Aufsetzen (`IsLeftFoot` richtig setzen).
- **Essen/Trinken/Benutzen:** `BP_Notify_ItemUsed` an der Stelle, an der es wirkt.
- **Geräusche/Effekte:** nach Wunsch, in einer eigenen Spur (z. B. „S7even“).

Für Angriffe kann das auch Claude erledigen: Das Skript überträgt die Kampf-Marken und setzt den Treffer auf den schnellsten
Schwung-Moment.

**Damit es bleibt:** Claudes Skript (`Tools/bewegung_setup.py`, Liste `AKTIONEN`) schreibt die Spieler-Zeilen bei jedem Lauf neu. Nach
einem Austausch deshalb Claude sagen „Zeile X spielt jetzt Datei Y“. Er trägt es in die Liste ein und lässt die Prüfungen laufen
(Kombo, Treffer, Rolle).

### 42.7 Was du besser Claude machen lässt

- Viele Animationen auf einmal umrechnen oder eine neue Handlung anlegen (neue Tabellenzeile, neue Logik).
- Tempo oder Ausblenden einer Tabellenzeile ändern. Das setzen Skripte, z. B. 0,5 s Ausblenden bei Angriffen oder eine eigene Kopie der
  Rolle mit weiterem Wurzelweg.
- Die Pose einer Animation korrigieren (Arm höher, Hand anders).
  - Im Editor geht das über *Edit in Sequencer → Bake to Control Rig*, ist aber fehleranfällig.
  - Deshalb vorher eine **Kopie** der Datei anlegen (Rechtsklick → Duplicate) und Claude die Kopie zuordnen lassen.
- Alles, was im Koop wirkt (Schaden, Ausdauer, Gegenstände).

Wenn du etwas von Hand geändert hast, sag kurz **welche Datei** und **was**. Dann prüft Claude es mit den Play-Prüfungen und übernimmt es
in die Skripte, damit es beim nächsten Lauf nicht verloren geht.

## 43. Faustkampf: wo stelle ich was ein? (Kampf-Kapitel, 14.10.)

Ohne Waffe in der Hand (leeres Schnellleisten-Fach):
- **Linksklick** = leichte Kombo L1 → L2 → L3 → L4.
- **Rechtsklick** = schwerer Tritt: aus dem Stand H0, nach einem leichten Schlag Ln der passende Hn.
- **Linksklick im Sprint** = Lauf-Schlag, danach geht es mit L2 weiter.
- Ein Klick während eines Schlags wird gemerkt und startet den nächsten Schlag, sobald das Weiter-Fenster aufgeht.
- **Strg halten** = Blocken (nur ohne Waffe; im Wasser taucht Strg wie bisher). Strg **kurz vor dem Treffer** = Parade → Angreifer
  taumelt, 1 s lang ist der nächste Linksklick ein **Konter** (doppelter Schaden). Mehr in 43.5.
- **R antippen** = Kampfhaltung an/aus (R **halten** steckt wie bisher die Waffe weg). Mehr in 43.7.

### 43.1 Welche Animation ist welcher Schlag?

Ordner im Content Browser: **`/Game/Ash/Characters/Animations/Kampf/Faust`**. Seit 25.10. kommen Schläge, Tritte, Lauf-Schlag, Konter und
Kampfhaltung aus **Combat Master Hand-to-Hand** (S7even: „wechsele die animation im nahkampfmodus zu den neuen aus dem handtohand“; Zuordnung in
`Tools/archiv-altes-ash/kampf_auswahl.txt`). Nur Block und Block-Treffer sind noch aus dem Fight Animations Pack, Hand-to-Hand hat keinen Block. Die alten
Fight-Animations-Clips `A_Ash_Fist_Light_*`, `Heavy_*`, `Run`, `Counter`, `Idle` liegen noch im Ordner, werden aber nicht mehr gespielt.

| Schlag | Datei | Paket-Clip | Länge | Treffer (Schadens-Marker) | Rolle bricht ab ab |
|---|---|---|---|---|---|
| L1 | `A_Ash_Fist_Combo_D1_RM` | Combo D1 | 0,57 s | 0,16 s | 0,34 s |
| L2 | `A_Ash_Fist_Combo_D2_RM` | Combo D2 | 0,65 s | 0,16 s | 0,39 s |
| L3 | `A_Ash_Fist_Combo_D3_RM` | Combo D3 | 0,57 s | 0,16 s | 0,34 s |
| L4 | `A_Ash_Fist_Combo_C1_RM` | Combo C1 (Ausfall) | 0,72 s | 0,33 s | 0,43 s |
| H0 | `A_Ash_Fist_CommonATK2_RM` | Tritt im Stand | 0,90 s | 0,48 s | 0,54 s |
| H1 | `A_Ash_Fist_Combo_B1_RM` | Combo B1 (Tritt) | 1,02 s | 0,40 s | 0,61 s |
| H2 | `A_Ash_Fist_Combo_B2_RM` | Combo B2 (Tritt) | 0,75 s | 0,19 s | 0,45 s |
| H3 | `A_Ash_Fist_Combo_B3_RM` | Combo B3 (Tritt) | 0,80 s | 0,14 s | 0,48 s |
| Lauf | `A_Ash_Fist_CommonATK1_RM` | Sprint-Schlag (398 cm, gestaucht auf 330) | 1,27 s | 0,40 s | 0,76 s |
| Konter | `A_Ash_Fist_Combo_C3_RM` | Combo C3 (schnellster Schlag) | 0,38 s | 0,10 s | 0,23 s |
| Block (Schleife) | `A_Ash_Fist_Block_Idle` | Fight Animations | – | – | – |
| Block-Treffer | `A_Ash_Fist_BlockHit` | Fight Animations | – | – | – |
| Kampfhaltung (Schleife) | `A_Ash_Fist_Idle_RM` | Hand-to-Hand Idle | – | – | – |

Die Hand-to-Hand-Clips laufen im Spiel mit **Paket-Tempo 1,0** (`SCHLAG_RATE_DHTH`; die 80 % galten für die alten Fight-Animations-Clips),
Animations-Zeit = Spielzeit. L1–L4 und Konter haben eine Lauf-Kopie `…_Upper` (nur Oberkörper, §43.10); `kampf_setup.py marken` setzt die
Marker auch dort. Schritt nach vorn wie bisher gestaucht (`SCHRITT_CM`: L 30, H 70, Lauf 330 cm). Die fünf Stand-Punkte des Kampf-Bewegungssatzes
`BS_Ash_Fist_Combat` zeigen auf `A_Ash_Fist_Idle_RM` (Teil `stand`); die aufgerichtete Kopie `A_Ash_Fist_Idle_Upright` gehört zum alten Stehen.
Alte Tabelle (Fight Animations, 14.10.): `git show f499c7c2a:docs/anleitungen/editor-einstellungen.md`.

### 43.2 Schadens-Marker verschieben (wann der Schlag trifft)

Der Schadens-Marker ist das Notify **`BP_Notify_TraceDamage`**. In dem Bild, in dem er steht, prüft das Spiel, ob vor der Figur ein Gegner
steht, und teilt Schaden aus. Claude hat ihn auf den Moment gesetzt, in dem Faust oder Fuß am schnellsten ist (Tabelle oben).

1. Im Content Browser den Ordner `/Game/Ash/Characters/Animations/Kampf/Faust` öffnen und die Datei doppelt anklicken (Tabelle 43.1).
2. Unten unter der Zeitleiste die Spur **`AshKampf`** suchen. Darin steht der Punkt **`BP_Notify_TraceDamage`**.
   *Achtung:* L1–L4 und Konter haben eine Lauf-Kopie `…_MH_Oben` (Schlag im Laufen, §43.10) – den Marker dort genauso verschieben,
   sonst trifft der Schlag im Laufen zur alten Zeit.
3. Mit **Pause** und den **Pfeiltasten** Bild für Bild das Bild suchen, in dem Faust oder Fuß das Ziel treffen würde (Arm oder Bein fast
   gestreckt). Der rote Strich zeigt die Stelle.
4. Den Marker anklicken und an den roten Strich ziehen. Die genaue Zeit siehst du rechts unter **Details** → *Trigger Time*.
5. **Strg+S** speichern.
6. Prüfen: Play, ohne Waffe im Testgelände vor eine Testpuppe stellen und schlagen. Die Puppe muss Schaden bekommen.

Was du dabei wissen musst:
- **Der Marker sagt nur, wann getroffen wird.** Geprüft wird eine Box vor der Figur (Reichweite 75 cm), nicht die Faust selbst. Der
  Marker muss also nicht aufs Bild genau sitzen.
- **Genau ein Schadens-Marker pro Schlag.** Zwei Marker teilen zweimal Schaden aus. Für einen Doppeltritt frag Claude.
- **Vor dem Abbruch-Punkt bleiben** (letzte Spalte der Tabelle). Liegt der Marker später, kann eine Rolle den Schlag abbrechen, bevor er
  trifft.
- **Die Zustands-Balken nicht löschen.** In den Spuren 1–11 und in `AshKampf` liegen `BP_NotifyState_InteractionState` (Zustand
  *ATTACKING* = greift an, *UPPER_BODY* = Oberkörper beschäftigt) und `BP_NotifyState_BlockUsedSlot` (kein Waffenwechsel im Schlag).
  Sie liegen mehrfach da (5× ATTACKING, 2× UPPER_BODY, 4× Slot-Sperre), weil schon die ESRPG-Schwert-Vorlage sie mehrfach hatte.
  Das schadet nicht (alle decken denselben Zeitraum ab). Aufräumen kommt später; bis dahin lieber nichts davon löschen.
- **Claudes Skript schreibt die Spur `AshKampf` neu**, wenn `Tools/archiv-altes-ash/kampf_setup.py marken` läuft. Dann ist dein verschobener Marker wieder am
  alten Platz. Sag Claude nach dem Verschieben kurz Bescheid („L1 Treffer auf 0,30 s“), dann übernimmt er die Zeit ins Skript.
- **Geräusche und Effekte** (Schnaufen, Schlag-Geräusch, Staub) in eine eigene Spur legen, z. B. „S7even“ (§42.4, Punkt 6). Die fasst kein
  Skript an.

### 43.3 Werte im Kampf-Bauteil `AC_AshKampf`

1. Content Browser: **`/Game/Ash/Systems/Combat/AC_AshKampf`** doppelt anklicken.
2. Oben auf **Class Defaults** klicken. Rechts steht der Bereich **Ash | Kampf**.
3. Die Listen haben 11 Einträge, einen pro Schlag: **0 = unbenutzt, 1 = L1, 2 = L2, 3 = L3, 4 = L4, 5 = H0, 6 = H1, 7 = H2, 8 = H3,
   9 = Lauf, 10 = Konter**.

| Wert | Bedeutung | Startwerte |
|---|---|---|
| `WeiterVon` | Ab dieser Zeit (Sekunden nach Schlag-Beginn) startet ein gemerkter Klick den nächsten Schlag. Kleiner = flüssigere, schnellere Kombo. | 55 % der Länge (L1 0,50 s bei 80 % Tempo) |
| `WeiterBis` | Bis zu dieser Zeit gehört ein Klick noch zur Kombo; danach fängt sie wieder bei L1 bzw. H0 an. | ganze Länge |
| `Abbruch` | Ab dieser Zeit darf eine Rolle (linke Alt-Taste) den Schlag abbrechen. Früher gedrückt: die Rolle wartet bis dahin. | 60 % der Länge (L1 0,55 s bei 80 % Tempo) |
| `Faktor` | Schadens-Vervielfacher: ESRPG-Grundschaden × Faktor | L 1,0 · H 1,8 · Lauf 1,3 · Konter 2,0 |
| `Ausdauer` | Ausdauer-Kosten pro Schlag. Zu wenig Ausdauer: kein Schlag. | L 8 · H 15 · Lauf 10 · Konter 0 |
| `Zeilen` | Welche Zeile in `DT_AshAnimations_Player` der Schlag spielt | `Faust_L1` … `Faust_Konter` |
| `SprintTempo` | Ab diesem Tempo (cm/s) wird Linksklick zum Lauf-Schlag. Joggen ist höchstens 515, Sprint 721. | 560 |
| `KonterDauer` | So lange (Sekunden) nach einer Parade ist der nächste Linksklick ein Konter. | 1,0 |
| `BlockAnim` | Oberkörper-Schleife beim Faust-Block | `A_Ash_Fist_Block_Idle` |
| `ObenTempo` | Ab diesem Tempo (cm/s) schlagen L1–L4 und der Konter nur mit dem Oberkörper, die Beine laufen weiter (Zeilen `Faust_…_Oben`). Darunter voller Schlag mit kurzem Schritt. | 150 |
| `ZeilenOben` | Welche Zeile ein Schlag im Laufen spielt (Tritte und Lauf-Schlag nutzen dieselbe Zeile wie im Stand) | `Faust_L1_Oben` … |

4. Ändern, dann **Compile** und **Save**.
5. Mit Play ausprobieren.

**Achtung:** `Tools/archiv-altes-ash/kampf_setup.py werte` setzt alle Listen neu (aus den Animationslängen). Hast du Werte von Hand geändert, sag Claude
Bescheid, damit er sie ins Skript übernimmt.

**Tempo aller Schläge und Tritte (S7even 14.10.: 80 %):** `Tools/archiv-altes-ash/kampf_setup.py` → `SCHLAG_RATE = 0.8`, dann `zeilen` und `werte` laufen
lassen (die Kombo-Fenster und der Abbruch-Punkt rechnen sich mit). Einzelne Schläge: `InPlayRate` in der Zeile (43.4), danach `werte`.

### 43.4 Animation eines Schlags austauschen oder schneller machen

1. In **`/Game/Ash/Characters/Animations/DT_AshAnimations_Player`** die Zeile `Faust_L1` … `Faust_Konter` öffnen.
2. Unter **AnimationToPlay** stehen:
   - **Anim**: welche Animation läuft.
   - **BlendInTime** / **BlendOutTime**: weiches Ein- und Ausblenden.
   - **InPlayRate**: Tempo, z. B. 1,2 = 20 % schneller.
3. Speichern.

**Schritt nach vorn (S7even 14.10.: „echter Schritt, gekürzt“):** Im Stand machen die Schläge einen echten Schritt (Root Motion an),
auf etwa 30 cm (leichte Schläge, Konter), 70 cm (Tritte) und 330 cm (Lauf-Schlag im Sprint, verlängert 14.10. für mehr Wucht – im Spiel gemessen 3,45 m) gebracht. Die Weiten stehen in `Tools/archiv-altes-ash/kampf_setup.py`
(`SCHRITT_CM`); `werte` staucht oder streckt den Wurzelweg der Animation darauf. Im Laufen spielen die leichten Schläge die Oberkörper-Kopien
`<Datei>_Oben` (ohne Root Motion, Kanal *UpperBody*).

Eine neue Animation muss erst auf den MetaHuman umgerechnet sein (§42.6) und braucht ihren Schadens-Marker (43.2). Ändert sich die Länge
oder das Tempo, passen die Zeiten aus 43.3 (Weiter-Fenster, Abbruch) nicht mehr. Dann `Tools/archiv-altes-ash/kampf_setup.py werte` laufen lassen bzw.
Claude Bescheid sagen.

### 43.5 Blocken, Parade, Konter: wo stelle ich was ein?

| Was | Wo | Startwert |
|---|---|---|
| Parier-Fenster (so kurz nach dem Drücken von Strg zählt ein Treffer als Parade) | `BP_AshPlayerCharacter` → Class Defaults → **Ash \| Combat** → `ParryWindow` | 0,2 s |
| Block-Kegel (Treffer von vorn) | dort `BlockConeDegrees` | 120° |
| Ausdauer-Kosten pro abgefangenem Treffer | dort `BlockStaminaCost` | 10 |
| Wie lange der Angreifer nach einer Parade taumelt | dort `StaggerSeconds` | 1,5 s |
| Konter-Fenster | `AC_AshKampf` → `KonterDauer` (43.3) | 1,0 s |
| Block-Haltung (Oberkörper-Schleife) | `AC_AshKampf` → `BlockAnim` | `A_Ash_Fist_Block_Idle` |
| Reaktion, wenn ein Block getroffen wird | Zeile `Faust_BlockTreffer` in `DT_AshAnimations_Player` | `A_Ash_Fist_BlockHit` |

Gut zu wissen:
- Blocken ohne Waffe sperrt die normalen Schläge. Nur der Konter nach einer Parade geht aus dem Block heraus.
- Mit Waffe blockt weiter die **rechte Maustaste** (wie bisher). Strg-Blocken für Waffen kommt in den Waffen-Kapiteln.
- **Koop:** Die Strg-Taste schickt ihr An/Aus über zwei Server-Ereignisse im Bauteil `AC_AshKampf`. Beide brauchen das Häkchen
  „Run on Server“ (siehe 43.6).

### 43.6 Einmal von Hand: Server-Häkchen für „Block an“ (Koop)

Stand 14.10. abends: alle drei Ereignisse (`ServerBlockAn`, `ServerBlockAus`, `ServerHaltung`) hat Claude gesetzt. Seit 15.10. gehören
auch `ServerModusRolle` und `ServerModusSchritt` in `AC_AshDodge` dazu (Alt tippen/halten) – nach einem vollen Lauf von
`Tools/archiv-altes-ash/add_dodge.mjs` (ohne `--only`) alle Server-Ereignisse dort neu auf *Run on Server* stellen. Falls du eines von Hand
prüfen oder neu setzen musst (z. B. nachdem ein Skript das Bauteil neu gebaut hat), so geht es. Tipp, wenn du den Knoten nicht findest:
im Blueprint **Ctrl+F**, Namen eintippen, in der Ergebnisliste doppelklicken – der Knoten wird angesprungen.
1. Im Content Browser **`/Game/Ash/Systems/Combat/AC_AshKampf`** doppelt anklicken.
2. Im Graphen **Event Graph** den roten Ereignis-Knoten **`ServerBlockAn`** anklicken. Falls du ihn nicht siehst: links unter **My Blueprint**
   bei **Graphs → EventGraph** auf `ServerBlockAn` doppelklicken.
3. Rechts unter **Details** → Bereich **Graph** → Feld **Replicates**: **Run on Server** auswählen.
4. Darunter den Haken **Reliable** setzen.
5. Oben **Compile**, dann **Save**.
6. Zur Kontrolle denselben Knoten **`ServerBlockAus`** anklicken: dort muss ebenfalls *Run on Server* und *Reliable* stehen.

Ohne das Häkchen geht Blocken als Gastgeber trotzdem; nur ein Mitspieler im Koop könnte mit Strg nicht blocken.

### 43.7 Kampfhaltung (R antippen)

- **An/aus:** R kurz antippen (nur ohne Waffe). Ein Schlag oder Strg-Block schaltet sie automatisch an.
- **Aus:** 8 s nach dem letzten Schlag/Block, beim Sprinten (zum Weglaufen), sobald eine Waffe in der Hand ist (das beendet auch eine
  laufende Faust-Kombo und den Faust-Block) und mit R antippen.
- **Aussehen:** der ganze Körper in Kampfstellung (Fight Animations Pack): im Stand `A_Idle_Active`, beim Gehen (Y) und Joggen die
  Kampf-Lauf-Animationen in 8 Richtungen. Die Figur schaut dabei zur Kamera und geht seitlich/rückwärts – wie beim Blocken mit Waffe.
- **Drehen auf der Stelle:** im Stand folgt die Figur der Kamera nicht sofort. Liegt die Kamera mehr als 60° daneben, macht sie einen
  Dreh-Schritt (Fight-Pack `A_Rotate45/90_L/R`, `A_Rotate180_R`; die Animation dreht die Figur). Beim Gehen dreht sie sich sofort mit.

| Was | Wo | Startwert |
|---|---|---|
| Wie lange die Haltung nach dem letzten Schlag/Block bleibt | `AC_AshKampf` → Class Defaults → **Ash \| Kampf** → `HaltungDauer` | 8 s |
| Kampf-Bewegungssatz (Stand, Gehen, Laufen in 8 Richtungen) | `/Game/Ash/Characters/Animations/Kampf/Faust/BS_Ash_Fist_Combat` (doppelklicken: Proben sehen, Animation tauschen) | Fight-Pack `A_Move_*`, `A_Run_*` |
| Schaltet die Haltung im Animations-Blueprint | `ABP_AshFigur` → Funktion `AshKampfUpdate` (Variable `AshFaustHaltung`) | – |
| Ab wie viel Grad Kamera-Abstand ein Dreh-Schritt kommt | `AC_AshKampf` → **Ash \| Kampf** → `DrehAb` | 60° |
| Dreh-Schritte (Animation, Ein-/Ausblenden) | Zeilen `Faust_Drehen_L45`, `_R45`, `_L90`, `_R90`, `_180` in `DT_AshAnimations_Player` | sofort ein, 0,1 s aus |

Die Proben im Bewegungssatz laufen bei Tempo 206 (Gehen) und 515 (Joggen), passend zur Figur; neu bauen mit
`Tools/archiv-altes-ash/kampf_setup.py bewegung_umrechnen` und `bewegung_bs` (überschreibt Änderungen am Bewegungssatz).

### 43.8 Kampf-Stand-Animation (Idle in der Kampfhaltung) anpassen

Die Stand-Animation der Kampfhaltung ist **`A_Ash_Fist_Idle_Upright`** (Ordner `/Game/Ash/Characters/Animations/Kampf/Faust`): eine Kopie
von `A_Ash_Fist_Idle` mit 10° aufrechterem Rücken (S7even 14.10., Rate 0,8 aus dem Original übernommen). Neu rechnen mit anderem
Winkel: `Tools/archiv-altes-ash/kampf_setup.py idle_aufrecht -15` (negativ = aufrechter; der Hals gleicht 80 % aus, damit der Blick vorn bleibt). Sie steckt im
Bewegungssatz **`BS_Ash_Fist_Combat`** als **unterste Reihe** (Speed 0): fünf Punkte nebeneinander (Direction −180, −90, 0, 90, 180), alle
mit derselben Animation – so steht die Figur in jeder Richtung gleich.

**A) Andere Animation nehmen**
1. `BS_Ash_Fist_Combat` doppelt anklicken. Unten in der Mitte siehst du das Raster mit den Punkten.
2. Einen Punkt der **untersten Reihe** anklicken. Rechts im Panel (**Sample** → **Animation**) steht `A_Ash_Fist_Idle`.
3. Dort die neue Animation auswählen. Das für **alle fünf** Punkte der untersten Reihe machen (sonst steht die Figur je nach
   Richtung anders).
4. **Save**. Play → R antippen und ansehen.

Die Animation muss schon auf den MetaHuman umgerechnet sein (Name endet auf `_MH`) und auf der Stelle stehen (Animation öffnen → Details
→ **Force Root Lock** an). Im Fight-Pack gibt es noch `A_Idle_Base` (ruhigere Grundhaltung) – sag Claude Bescheid, dann rechnet er sie
(oder eine aus einem anderen Paket) um.

**B) Ruhiger oder lebhafter**
- Im selben Panel am Punkt **Rate Scale** ändern: 0,8 = langsameres Atmen/Wippen, 1,2 = nervöser. Wieder für alle fünf Punkte gleich.

**C) Die Pose selbst ändern (Hände höher, Kopf tiefer …)**
1. `A_Ash_Fist_Idle` doppelt anklicken.
2. Oben **Edit in Sequencer** → zuerst den Haken **Filter Asset By Skeleton** entfernen (sonst ist die Liste leer) → **Bake To Control
   Rig** → **MetaHuman_ControlRig** (`/Game/MetaHumans/Common/Common`). Einfacher für kleine Korrekturen: **Edit With FK Control Rig**
   (Knochen direkt drehen).
3. Im Sequencer die Regler (Hände, Kopf, Becken) verschieben und Schlüssel setzen (Taste **S**). Achtung: gebackene Schleifen haben in
   jedem Bild einen Schlüssel – eine Änderung nur in einem Bild zuckt. Für eine Änderung über die ganze Schleife eine Zusatz-Schicht
   (Additive) nehmen oder Claude in Worten sagen, was anders sein soll (er ändert eine Kopie per Skript über alle Bilder).
4. Rechtsklick auf die Spur → **Bake Animation Sequence** → unter neuem Namen speichern, z. B. `A_Idle_Active_S7even_MH`.
5. Diese neue Animation wie in A) in die fünf Punkte eintragen.

Das Original bleibt so unverändert, und du kannst jederzeit zurück.

**Achtung:** `Tools/archiv-altes-ash/kampf_setup.py bewegung_bs` baut den Bewegungssatz neu und setzt wieder `A_Ash_Fist_Idle` ein. Hast du etwas
getauscht, sag Claude Bescheid – dann trägt er deine Animation ins Skript ein (`Haltung` in `Tools/archiv-altes-ash/kampf_auswahl.txt`).

### 43.9 Rollen in 8 Richtungen (linke Alt-Taste, 14.10.)

Seit 14.10. hat jede Richtung ihre eigene Roll-Animation (Survival Pack). Die Figur dreht sich dabei **nicht** mehr herum
(vorher riss sie sich beim Rückwärts-Rollen um 180° um). Richtung = WASD beim Drücken, ohne Taste nach hinten.

| Nr. | Richtung | Zeile in `DT_AshAnimations_Player` | Animation (Ordner `Characters/Animations/Bewegung/MH`) |
|---|---|---|---|
| 0 | vorn | `Ash_Dodge_Roll` | `AS_BH_Roll_F_Seq_Ash_MH` |
| 1 | zurück | `Ash_Dodge_Roll_B` | `AS_BH_Roll_BL_Seq_Ash_MH` (rollt gerade zurück) |
| 2 | links | `Ash_Dodge_Roll_L` | `AS_BH_Roll_L_Seq_Ash_MH` |
| 3 | rechts | `Ash_Dodge_Roll_R` | `AS_BH_Roll_R_Seq_Ash_MH` |
| 4 | vorn-links | `Ash_Dodge_Roll_FL` | `AS_BH_Roll_L_45_Seq_Ash_MH` |
| 5 | vorn-rechts | `Ash_Dodge_Roll_FR` | `AS_BH_Roll_R_45_Seq_Ash_MH` |
| 6 | hinten-links | `Ash_Dodge_Roll_BL` | `AS_BH_Roll_BL_45_Seq_Ash_MH` |
| 7 | hinten-rechts | `Ash_Dodge_Roll_BR` | `AS_BH_Roll_BR_45_Seq_Ash_MH` |

- **Wo eingetragen:** `Systems/Combat/AC_AshDodge` → Klassen-Standardwerte → **DodgeAnims** (8 Einträge, Reihenfolge wie die Nummern
  oben). Die `…_Ash_MH`-Animationen sind Kopien der Pack-Animationen mit 1,5-fachem Weg (4,5 m statt 3 m, wie die alte Rolle).
- **Animation tauschen:** in der Tabellen-Zeile das Feld *Anim* auf eine andere Animation stellen. Die neue Animation muss **in die
  Richtung der Zeile rollen** und die Figur nicht drehen, sonst rollt sie schief. Root Motion muss an sein.
- **Weg ändern:** Claude sagen „Rolle X m“ – er rechnet die Kopien neu (`Tools/archiv-altes-ash/kampf_setup.py rollen`, Wert `ROLL_WEITE`) und
  stellt `AC_AshDodge` → `DodgeRollDistance` auf denselben Weg (jetzt 451 cm).
- **Bogen um den Gegner:** Steht ein Gegner vor dir (≤ 6 m, `DodgeOrbitRange`), rollen links/rechts im Bogen um ihn herum statt
  weg. Dafür braucht `DodgeRollDistance` den echten Rollweg – stimmt er nicht, rollt die Figur vom Gegner weg.

### 43.10 Schlag in der Bewegung getrennt vom Stand anpassen (14.10.)

Im Gehen/Joggen spielt die Figur eigene Kopien der leichten Schläge (nur Oberkörper, die Beine laufen weiter). Beim Sprinten kommt
statt der Kombo der Lauf-Angriff. Der Stand ist davon getrennt:

| Wann | Tabellen-Zeile (`DT_AshAnimations_Player`) | Datei (`Kampf/Faust`) |
|---|---|---|
| im Stand, 1.–4. Schlag | `Faust_L1` … `Faust_L4` | `A_Ash_Fist_Light_1` … (ohne Endung) |
| im Gehen/Joggen, 1.–4. Schlag | `Faust_L1_Oben` … `Faust_L4_Oben` | `A_Ash_Fist_Light_1_Upper`, `A_Ash_Fist_Light_2_Upper`, `A_Ash_Fist_Light_3_Upper`, `A_Ash_Fist_Light_4_Upper` |
| Konter in der Bewegung | `Faust_Konter_Oben` | `A_Ash_Fist_Counter_Upper` |
| beim Sprinten (Lauf-Angriff) | `Faust_Lauf` | `A_Ash_Fist_Run` |

- **Bewegung, Haltung, Marker:** in der `_Oben`-Datei ändern – der Stand merkt davon nichts (eigene Datei).
- **Tempo nur in der Bewegung:** Zeile `Faust_L1_Oben` (usw.) → *InPlayRate*. `Faust_L1` bleibt wie es ist.
- **Neue Animation nur für die Bewegung** (z. B. nach *Bake Animation Sequence*): nur in der `_Oben`-Zeile das Feld *Anim* auf die
  neue Datei stellen. Root Motion in der neuen Datei aus, *Force Root Lock* an – sonst schiebt der Schlag die laufende Figur.
- Danach Claude Bescheid sagen: `Tools/archiv-altes-ash/kampf_setup.py` legt die `_Oben`-Kopien nur an, wenn sie fehlen – damit deine Änderung
  nie überschrieben wird, trägt er sie ins Skript ein.

### 43.11 Kamera-Stoß beim Treffer (14.10.)

Trifft dein Schlag eine Figur, stößt deine Kamera kurz nach vorn und nickt leicht (Crimson-Desert-Gefühl, kein Bild-Stocken).
Nur du siehst ihn – der Mitspieler nicht. Stärke = Schadens-Faktor des Schlags: Jab 10 cm, Lauf-Angriff 13 cm, Tritte 18 cm,
Konter 20 cm; hin und zurück in 0,28 s.

- **Datei:** `Content/Ash/Systems/Camera/BP_AshTrefferStoss` öffnen → *Class Defaults*:
  - *Oscillation Duration* = Dauer (0,28 s),
  - *Loc Oscillation → X → Amplitude* = Schub nach vorn in cm (10),
  - *Rot Oscillation → Pitch → Amplitude* = Nicken in Grad (−0,6).
  - **Frequency nicht von Hand ändern** – sie muss zur Dauer passen (π ÷ Dauer, jetzt 11,2). Lieber Claude die neue Dauer
    nennen: `Tools/archiv-altes-ash/kamera_stoss.py` stellt alles passend ein.
- **Ausschalten zum Vergleich:** *Loc Oscillation → X → Amplitude* und *Pitch → Amplitude* auf 0.
- Abgespielt wird er in `BP_AshPlayerCharacter` → Funktion `AshSchadenMal` (bei jedem Treffer auf eine Figur, Server → nur
  dein Bildschirm).

### 43.12 Rückstoß der Gegner und Wumms-Schalter (15.10.)

Triffst du einen Banditen (auch den Übungs-Banditen) oder Wolf, rutscht er in 0,3 s vom Treffer weg – weich auslaufend, an einer
Wand bleibt er stehen. Leichte Schläge (Jab, Kombo, Schwert) 20 cm; schwere = **Grundwert × Schadens-Faktor**: Superman-Punch 52 cm,
Tritte 72 cm, Konter 80 cm (S7even 15.10.).
(Die Kampf-Puppen sind einfache ESRPG-Figuren – die rutschen nicht.)

- **Werte:** `BP_AshPlayerCharacter` → *Class Defaults* → Kategorie *Ash|Combat* → **AshRueckstossLeicht** (20 cm, leichte Schläge) und
  **AshRueckstoss** (40 cm × Faktor, schwere Schläge); 0 = aus.
- **Taumeln** (schwere Treffer: Tritte, Superman-Punch, Konter): Bandit spielt seine Treffer-Animation und kann **AshTaumeln**
  Sekunden (0,6) weder angreifen noch laufen – wie nach einer Parade. **Nicht**, wenn er gerade standfest ist (§43.17) oder schon
  taumelt (Review 15.10.: sonst Dauer-Taumeln durch Tritt-Ketten). Wölfe taumeln nicht (nur Rutschen + eigene Reaktion).
- **Vergleichs-Schalter** für Rückstoß, Taumeln **und** Kamera-Stoß zusammen: Konsole (^) → `ke * AshWumms 0` (aus) / `ke * AshWumms 1` (an).
  Wirkt nur beim **Gastgeber** (der Server rechnet die Treffer) – im Koop schaltet ein Gast damit nichts um.
  Im Blueprint: *AshWummsAn*.
- Technik: `BFL_AshWorld.AshRueckstoss` (aus dem Treffer-Haken *CheckBlocking* von Bandit und Wolf) → `AC_AshKampf.RueckstossStarten`
  schiebt das Ziel selbst (ein Physik-Stoß wurde von ESRPGs Treffer-Reaktion sofort gelöscht). Bau: `Tools/archiv-altes-ash/add_kampf.mjs rueckstoss`,
  Werte: `Tools/archiv-altes-ash/rueckstoss_setup.py`.

### 43.13 Treffer-Effekte: Blut und Funken (15.10.)

Triffst du einen Banditen oder Wolf, spritzt **Blut**; blockt er gerade, sprühen **Funken**. Alle Mitspieler sehen es.
Ausgewählt auf der Vergleichskarte im Lager (`/Game/Sichtung/L_Sichtung_6_TrefferFX`, Liste `docs/reference/treffer-fx-sichtung.md`):
Blut = T1 `P_Blood_Splat_Cone`, Funken = T9 `P_Sparks_E` (beide Realistic Starter VFX Pack Vol2, in Ash unter
`Content/Vendor/Realistic_Starter_VFX_Pack_Vol2`).

- **Effekt tauschen:** `Characters/Enemies/BP_AshEnemy_Bandit_Base` (bzw. `BP_AshEnemy_Wolf`) → Funktion **AshTrefferFXSpielen** →
  im Knoten *Spawn Emitter at Location* das Feld *Emitter Template* ändern. Ein Effekt aus dem Lager muss vorher nach Ash
  (Claude kopiert ihn mit seinen Materialien/Texturen).
- **Ort:** Brusthöhe, 25 cm vor dem Gegner; Sprührichtung vom Angreifer weg.
- **Funken liefen endlos** (S7even 15.10.: „ein Funken, der nicht mehr wegging“): im Pack steht bei `P_Sparks_E` *Emitter Loops* = 0
  (= endlos). Geändert: Effekt öffnen → Modul *Required* → *Emitter Loops* **1**, *Emitter Duration* **0,3** s. Der Vendor-Ordner
  liegt nicht in Git – nach neuem Kopieren aus dem Lager wieder einstellen. Ein neuer Effekt muss ebenfalls endlich laufen.
- Bau: `Tools/archiv-altes-ash/add_kampf.mjs trefferfx` (danach `rueckstoss`), Ereignis **AshTrefferFX** = *Multicast* (`Tools/ash_rpc.mjs … --multicast`).
- Beim Block zusätzlich ein **Klingen-Klirren** (zufällig eins von drei aus *Realistic Sword Sound Effects*, `Vendor/RealisticSwordSoundEffects`).
- Bäume, Steine, Erz: weiter ESRPGs eigene Effekte.

### 43.14 Treffer-Töne, Schritte, Landen (15.10.)

- **Treffer-Ton** wählt ESRPG nach getroffener Oberfläche: mit Gegenstand aus `DT_Items` (Spalte *Sounds*, `Impact_Flesh/Rock/Wood/Grass`),
  mit leeren Händen aus `BP_AshPlayerCharacter` → *HandsImpactSounds* (Fleisch = GASP-Faustschlag, Stein = Knochen auf Stein;
  `Tools/archiv-altes-ash/treffer_toene.py`). Wolf und Bandit sind am ganzen Körper *PM_Flesh* (vorher nur die Kapsel – Wolf-Treffer klangen nach Holz).
- **Schritte**: `BP_Notify_Footstep` in den Lauf-Animationen → `DT_FootstepPresets` (Gangart × Untergrund: Gras, Sand, Stein, Holz,
  Wasser). **Metall** gibt es dort nicht – dafür braucht es Metall-Schritt-Töne (Kauf) und einen neuen Untergrund-Typ.
- **Landen**: Marke *Land* (Spur `AshLanden`) in den sechs `AS_*_Land_*`-Animationen (`Tools/archiv-altes-ash/lande_schritte.py`) – Ton je Untergrund aus
  `Audio/Sounds/Footsteps/Land/…`.
- **Blut-Decals** matter: `Vendor/BloodDecals/Materials/MI_Blood_*` → *Roughness_Mul* 2,5 (`Tools/archiv-altes-ash/treffer_material.py`, nach neuem Laden
  des Pakets wiederholen).

### 43.15 Block-Bruch (15.10.)

- **Spieler:** Reicht die Ausdauer im **Faust-Block** (Strg, von vorn) nicht mehr für einen Treffer, bricht die Deckung (eine
  **Parade** – Block ganz frisch – bricht nie, sie kostet keine Ausdauer; Waffen-Block: Waffen-Kapitel): Block aus, Treffer-Animation,
  der Treffer geht durch, und **AshBlockBruch** Sekunden (0,8, `BP_AshPlayerCharacter` → *Ash|Combat*) lässt sich nicht blocken.
- **Banditen:** Treffer gegen ihren Block werden gezählt (leicht 1, schwer = Schadens-Faktor); ab **3 Treffern, die jeweils höchstens 3 s auseinanderliegen,** bricht die
  Deckung – der Bandit taumelt AshBlockBruch Sekunden, und dieser Treffer geht durch. (Zähler `AC_AshBandit.BlockTreffer`.)
- Bau: `Tools/archiv-altes-ash/add_kampf.mjs blockbruch`, dann `rueckstoss`; Prüfung `check_gasp_bewegung.py blockbruch_bew`.

### 43.16 Ausweichen: Alt tippen = Schritt, halten = Rolle (15.10.)

**Linke Alt-Taste kurz tippen** = **kurzer Ausweichschritt** (Survival-Pack „Dodge“), **gedrückt halten** (ab 0,2 s) = **Rolle** –
überall, nicht nur in der Kampfhaltung (S7even 15.10.). Schritt: 8 Richtungen, ~1,5 m, ~0,85 s, **10 Ausdauer** (Rolle 20), ohne
Bogen um den Gegner. Ausweichen hält die Kampfhaltung wach. Die Rolle startet erst nach 0,2 s Halten (dann ist klar: kein Tippen).

- Werte: `AC_AshDodge` → *Class Defaults* → **AltHaltenSek** (0,2 = Grenze Tippen/Halten), **SchrittKosten** (10), **SchrittSekunden** (0,45 – dann ist der Weg fertig, die Animation blendet aus und die Figur reagiert sofort wieder), **SchrittAnims**
  (Zeilen `Ash_Kampf_Schritt_F/B/L/R/FL/FR/BL/BR` in `DT_AshAnimations_Player`, Tempo 1,4).
- Weg/Tempo ändern: Claude sagen – `Tools/archiv-altes-ash/kampf_setup.py schritte_kampf` (SCHRITT_WEITE 0,6 = 150 cm, SCHRITT_TEMPO 1,4).
- **Schlag bricht den Schritt ab** (S7even 15.10.: „Schlag kommt zu spät“): ab **SchrittSchlagAb** (0,2 s, `AC_AshDodge`) nach Beginn
  des Ausweichschritts; früher geklickt = gemerkt, Schlag bei 0,2 s. Das Tempo des Schritts zählt dabei nicht als Sprint/Laufen
  (kein Superman-Punch, kein Oberkörper-Schlag). Die Rolle bricht ein Schlag nicht ab.
- **Eingaben gehen nicht verloren** (S7even Handtest 15.10.): Ein Klick während der Rolle startet den Schlag, sobald sie
  fertig ist (höchstens 0,8 s gemerkt). Alt in den letzten 0,3 s einer Rolle/eines Schritts wird direkt danach ausgeführt. Wartet eine
  Rolle auf den Abbruch-Punkt eines Schlags, zählen weitere Klicks nicht (die Rolle geht vor). Ausweichen ist wieder möglich, sobald die
  laufende Bewegung fertig ist (statt fester Abklingzeit *DodgeCooldown*). Kurz nach dem schnellen Schritt meldet die Figur manchmal
  „fällt“ – bis 0,3 s danach zählt das als Boden. Prüfung `check_gasp_bewegung.py nachhol_bew`.
- Prüfung `check_gasp_bewegung.py schritte8_bew`.

### 43.17 Treffer-Reaktion je Richtung bei Banditen (15.10.)

Banditen zucken je nach Schlagseite anders: vorn, hinten, links, rechts (Survival-Pack „Hurt Light“, auf das Jess-Skelett der
Banditen umgerechnet). **Jeder Treffer** löst eine Reaktion aus; nach **3 Reaktionen**, die höchstens **2 s** auseinander liegen,
ist der Bandit **2 s standfest** (keine Reaktion, er kann zurückschlagen – S7even 15.10., vorher feste Abklingzeit 2,5 s).
Werte: `AC_AshBandit` → *StandfestNach* / *StandfestFenster* / *StandfestSekunden* (Kategorie Ash|Combat) bzw. `Tools/archiv-altes-ash/rueckstoss_setup.py`;
Bau `add_kampf.mjs standfest`, Prüfung `standfest_bew`.

- Ganzer Körper mit Wurzelbewegung (Kanal *DefaultSlot*): der Bandit stolpert in Schlagrichtung. Im Oberkörper-Kanal
  *Shooting* (ESRPG-Vorlage) sahen alle vier Richtungen fast gleich aus (S7even 15.10.).
- Animationen: `Characters/Animations/Bewegung/Jess/AS_BH_Hurt_Light_F/B/L/R_Seq_Jess`; Zeilen `Gegner_Treffer_F/B/L/R` in
  `DT_AshAnimations_Player` (tauschen: Feld *Anim* der Zeile; die Animation muss aufs Jess-Skelett).
- Technik: `BFL_AshWorld.AshTrefferRichtung` stellt vor ESRPGs Treffer-Logik *DefaultHitReactionAnim* des Banditen um.
  Bau: `bewegung_setup.py treffer_jess`, `kampf_setup.py gegner_treffer`, `add_kampf.mjs rueckstoss`; Prüfung `gegner_richtung_bew`.
- Wölfe haben eigene Richtungs-Reaktionen (ABP_AshWolf).
- **Weg beim Treffer:** Stolpern **10,5 cm** (Animation; S7even Handtest 15.10.: zweimal halbiert – ändern: `Tools/bewegung_setup.py` TREFFER_WEG,
  Teil `treffer_weg`) **plus** Rückstoß (Jab 20 cm, Tritt 72 cm). Der Rückstoß schiebt seit 15.10.
  schrittweise (`AC_AshKampf.RueckstossTick`, *Add Actor World Offset*) – vorher setzte er eine feste Position und schluckte das Stolpern.
- **Stehende Test-Banditen** (ohne KI, z. B. Kampf_Bandit_A) stolpern auch: *Character Movement → Run Physics with No Controller*
  an `BP_AshEnemy_Bandit_Base` und Kindern (`Tools/archiv-altes-ash/bandit_ohne_ki.py`). Kämpfende Banditen drehen sich zu dir – von hinten/seitlich
  triffst du sie vor allem im Koop oder nach einem Ausweichschritt.

### 43.18 Blutlache und Bluttropfen (15.10.)

Unter einem **toten** Banditen oder Wolf wächst eine Blutlache (1,5 s nach dem Tod, wenn die Leiche liegt; in ~10 s auf volle
Größe, nach 4 min ausgeblendet). Sie sieht nie gleich aus: 3 Lachen-Stücke mit zufälliger Lage, Drehung, Größe und Verzerrung
wachsen versetzt. Hat ein Gegner **unter 30 % Leben**, tropft er jede Sekunde einen kleinen Fleck (1 min sichtbar). Nur Optik, jeder
Rechner für sich; gestartet wird es beim ersten Nahkampf-Treffer (nur Pfeil-Treffer: noch kein Blut).

- Der Körper des Gegners nimmt ab dem ersten Treffer **keine Decals** an (*Receives Decals* aus) – Blut liegt unter der Leiche,
  nicht auf ihr (S7even 15.10.).
- Dateien: `Systems/Combat/Blut/M_AshBlutlache` (Ausschnitt aus der Pack-Textur ohne Fußspuren, runder Rand, keine Wände),
  `MI_AshBlutlache`, `MI_AshBluttropfen`.
- **Einstellen** (Material-Instanz öffnen): *UVStart*/*UVGroesse* = Ausschnitt der Textur, *RandHaerte* = wie weich der Rand
  (kleiner = weicher), *SteilAb* = ab welcher Neigung nichts mehr erscheint (0,7 ≈ 45°), *Opacity_Mul*, *Roughness_Mul*, *Tint*.
- Größe/Zeiten: `Tools/archiv-altes-ash/add_kampf.mjs` Schritt `blut` (Funktionen BlutLacheStarten/BlutWachsen/BlutTropfen in Bandit-Basis und Wolf).
  Nach einem Neulauf von `trefferfx` immer `blut` wiederholen (der Start hängt vorn in AshTrefferFXSpielen).
- Bau: `Tools/archiv-altes-ash/blutlache_setup.py`, `node Tools/archiv-altes-ash/add_kampf.mjs blut`; Prüfung `blut_bew` (mit Kontrollbild).

### 43.19 Schwung-Töne und Stimme (15.10., Liste A4)

- **Luftzug:** jede Faust-/Tritt-Animation hat auf der Spur **AshTon** eine *Play Sound*-Marke kurz vor dem Schwung-Moment
  (Realistic Sword Sound Effects `Sword_Swoosh` 1–6, leiser und höher als beim Schwert; Tritte/schwere Schläge etwas lauter).
  Ändern: Animation unter `Characters/Animations/Kampf/Faust` öffnen → Marke auf Spur AshTon anklicken → *Sound*, *Volume/Pitch
  Multiplier*. Neu setzen: `Tools/archiv-altes-ash/kampf_setup.py schwung` (Werte im Teil: SCHWUNG_LAUT, SCHWUNG_HOEHE, SCHWUNG_VOR).
- **Stimme** (Human Vocalizations): je Figur drei Listen **AshStimmeAnstrengung / AshStimmeSchmerz / AshStimmeTod** (Kategorie
  *Ash|Stimme*, Klassen-Standardwerte). Spieler = Mann C, Spielerin = Frau A, Nahkampf-Bandit = Mann A, Bogen = Mann B, Anführer =
  Mann D. Tauschen: `Tools/archiv-altes-ash/stimmen_setup.py` (FIGUREN/MUSTER) oder die Listen im Blueprint von Hand füllen.
- Wann: Spieler – schwerer Schlag/Tritt immer, leichter Schlag in 30 % ein Anstrengungslaut; Schmerz, wenn das Leben um ≥ 3 fällt
  (höchstens alle 0,8 s); Todesschrei. Banditen – Anstrengung bei 50 % ihrer eigenen Angriffe (`AshStimmeTick` im Tick), Schmerz bei
  60 % der nicht geblockten Treffer, Todesschrei. Alles auf jedem Rechner.
- Bau: `node Tools/archiv-altes-ash/add_kampf.mjs stimme`, danach `trefferfx` und `blut`; Prüfung `stimme_bew` (Spieler).
- **Pfeile** (und andere Verursacher, z. B. Bandit trifft Wolf) lösen seit 15.10. auch Blut/Funken, Schmerzlaut, Blutspur und das
  Richtungs-Zucken aus – Rückstoß und Block-Zählen bleiben beim Faust-/Waffen-Schaden des Spielers.
- Noch nicht: Wachen-Rufe (`Vendor/Wary_NPC_Guards_Male`, Auswahl in `docs/reference/banditen-rufe.md`, wartet auf S7evens Entscheidung).

## 44 Bewegungs-Runde B (ab 15.10.2026)

Plan: `docs/archiv/vor-umps/superpowers/plans/2026-10-15-bewegung-runde-b.md` (Reihenfolge S7even: Handlungen → Zustände → Kopf → Klettern → Schwimmen).

### 44.1 Handlungen: Essen, Trinken, Ufer, Aufheben (Free100, 15.10.)

Quelle: Free100Animations (Smartphone Poly, frei; ZIP `Downloads/Free100Animations.zip` aufheben – `Vendor/` liegt nicht in Git),
auf das MetaHuman umgerechnet nach `Characters/Animations/Bewegung/MH/AS_*_MH` (`Tools/bewegung_setup.py free100`).

| Zeile (`DT_AshAnimations_Player`) | Animation | Kanal | Tempo | wann |
|---|---|---|---|---|
| `Use_Food` | `AS_Eat_MH` | Oberkörper (weiterlaufen) | 1,15 | Essen (ESRPG, Wirkung an der Marke *BP_Notify_ItemUsed* = Hand am Mund) |
| `Use_Drink` | `AS_Drink_MH` | Oberkörper | 1,15 | Trinken aus Flasche/Schlauch/Krug |
| `Ash_Ufer_Trinken` | `AS_FillContainer_MH` | ganzer Körper | 1,3 | E kurz am Wasser (hinknien) |
| `Ash_Ufer_Fuellen` | `AS_FillContainer_MH` | ganzer Körper | 1,3 | E halten am Wasser (Behälter füllen) |
| `Ash_Aufheben_Boden` | `AS_BH_PickUp_01_Seq_MH` (Simple Survival Pack) | ganzer Körper | 1,0 | stehend, Gegenstand < 50 cm über den Füßen |
| `Ash_Aufheben_Hoch` | `AS_BH_PickUp_02_Seq_MH` | ganzer Körper | 1,0 | stehend, 50–150 cm (Tisch) |
| `Ash_Aufheben_Duck_Boden` | `AS_BH_Crouch_PickUp_02_Seq_MH` | ganzer Körper | 1,0 | geduckt, < 25 cm |
| `Ash_Aufheben_Duck_Hoch` | `AS_BH_Crouch_PickUp_01_Seq_MH` | ganzer Körper | 1,0 | geduckt, 25–150 cm; über 150 cm ohne Animation |

- **Tauschen/Tempo/Kanal:** Zeile in `DT_AshAnimations_Player` öffnen → *AnimationToPlay* → *Anim*, *InPlayRate*, *SlotName*;
  oder `Tools/bewegung_setup.py` HANDLUNGEN ändern und `handlungen` laufen lassen (setzt auch die Wirk-Marke neu).
- **Höhen-Grenzen** (50/25/150 cm): `BFL_AshWorld.AshAufheben` (S7even: Simple-Survival-Aufheben, „schleichen und stehen“, je nach Höhe). Eingehängt in ESRPGs `BP_Item` (Ereignis *TryInteract_BPI*, Zweig
  Release → `AshAufhebenHaken`). Ufer: `AC_AshWater.UferTrinkenAnim/UferFuellenAnim` vorn in *Drink*/*FillContainers*.
- **Am Ufer keine Bewegung** (S7even 15.10.): `AS_FillContainer_MH` hat *Enable Root Motion* an (Weg 0) – die Animation führt, WASD wirkt
  nicht, solange sie läuft; dazu ist die Drehung gesperrt (*IsBlockRotation*, `AC_AshWater.UferTrinkenAnim/UferFuellenAnim`,
  frei nach 3,8 s = Animationslänge ÷ Tempo – bei anderer Animation/Tempo `UFER_DAUER` in add_kampf.mjs anpassen). Flasche/Essen bleiben im Gehen möglich.
- **Kein Gleiten beim Losgehen** (S7even 19.10.): Ganzkörper-Aufheben nur im Stand (unter 60 cm/s); `AshAufheben` setzt an der Figur **AshAufhebenBis** (jetzt + 2,5 s), bis dahin bricht `BP_AshPlayerCharacter.AshAufhebenLos` (aus `AshKomboLenken`, jedes Bild) das Aufheben ab, sobald die Figur läuft (Kanal DefaultSlot, 0,2 s). Im Laufen: keine Aufheben-Animation. Bau: `node Tools/archiv-altes-ash/add_kampf.mjs aufheben`, `node Tools/archiv-altes-ash/bewegung_abp.mjs aufheben_los`; Prüfung `check_gasp_bewegung.py aufheben_lauf_bew`.
- Noch nicht: eigene Ufer-Trink-Bewegung (kein passendes Paket – beides nutzt Füllen), Truhe/Feuer/Werkbank/Tür (später).
- Bau: `bewegung_setup.py free100`, `handlungen`; `node Tools/archiv-altes-ash/add_kampf.mjs handlungen`. Prüfung `check_gasp_bewegung.py handlung_bew`.

### 44.2 Kopf schaut hin (15.10.)

Der Kopf dreht sich weich zum nächsten **Lebewesen** (Mitspieler, Banditen, Tiere) im Umkreis von **3 m** vor der Figur (S7even 15.10.,
`KOPF_WEITE` in bewegung_abp.mjs; ein angeschautes Ziel bleibt bis 4 m); das Ding, das
ESRPG gerade zum Benutzen anvisiert (Truhe, Gegenstand am Boden), hat Vorrang (S7even 15.10.). Nur Optik, jeder Rechner selbst.
Aus: Ich-Sicht, Kampfhaltung, während Montagen (Schlag, Rolle, Handlung), Sitzen, Schwimmen, tot. S7even 15.10. („viel zu übertrieben,
vor allem bei vielen Gegnern“): **halbe Stärke** (`KOPF_STAERKE` 0,5 in bewegung_abp.mjs), Grenze **40°**, das Ziel wird **gehalten**
(ein anderes muss 1,5 m näher sein), ruhigeres Einblenden.

- **Grenze/Achse:** `ABP_AshFigur` → AnimGraph ganz hinten, Knoten **Look At** (Knochen `head`, Achse Y, *Look at Clamp* 60°,
  *Interpolation Time* 0,2) – oder `Tools/bewegung_setup.py` KOPF_GRENZE (40), Teil `kopf_blick`.
- **Suche/Umkreis:** Funktionen `AshBlickUpdate` (Einblenden, 5× je s suchen), `AshBlickWesen` (Kegel ±100°), `AshBlickDing`
  in `ABP_AshFigur` (`Tools/archiv-altes-ash/bewegung_abp.mjs kopf_blick`).
- Prüfung `check_gasp_bewegung.py kopf_bew` (Schulter-Sicht, Bandit 3 m links vorn → Kopf −19°, ohne Ziel 1°).


### 44.3 Schwimmen mit Easy Swim (15.10.)

S7even 15.10.: **nur Easy Swim** (Alid0n, gekauft), keine Schwimm-Animationen aus anderen Paketen. Die Easy-Swim-*Komponente* ist
**nicht** eingebaut – Spielablauf (Ausdauer, Luft, Nässe, Kälte) bleibt `AC_AshWater`/`BP_AshWaterVolume`.

- **Woher:** Lager `/Game/Vendor/EasySwim` → Ash `Content/Vendor/EasySwim` (nur `Animations` + Übungsfigur, von Git ignoriert wie alle
  Vendor-Pakete; seit 30.10. auch `WaterVisuals/EpicContent` mit den Spritzer-Effekten). Umgerechnet aufs MetaHuman nach `Characters/Animations/Bewegung/MH/*_MH` (24 Animationen, alle auf der Stelle, dazu
  `BS_SwimLocked_MH`, `BS_Swim_MH`, `BS_VerticalSwim_MH`): `Tools/bewegung_setup.py easyswim` (darf erneut laufen, rechnet nur Fehlendes).
- **Weiche:** `ABP_AshFigur` → AnimGraph, **hinter** der Jess-Schicht (die alte Jess-Schwimm-Zustandsmaschine läuft noch, wird aber
  überdeckt): `AshSchwimmAn` ? (`AshSchwimmTief` ? (`AshSchwimmSenkrecht` ? BS_VerticalSwim : BS_Swim) : BS_SwimLocked) : bisher.
  Überblendzeit 0,3 s an allen drei Weichen. Bauen: `node Tools/archiv-altes-ash/bewegung_abp.mjs schwimmen`.
- **Werte** (Funktion `AshSchwimmUpdate`, jedes Bild nach `AshBlickUpdate`, jeder Rechner selbst):
  - *An* = schwimmt + lebt + **keine Montage** (Tod im Wasser `AM_Jess_Swim_Death_MH` und Handlungen bleiben sichtbar).
  - *Tief* = Strahl vom Kopf (+15 cm) nach oben trifft eine Wasserfläche (Kanal WaterTrace) = Kopf mindestens 15 cm unter Wasser.
  - *Tempo* = an der Oberfläche nur waagerecht (Wippen zählt nicht), unter Wasser das ganze; Raster 0–400 (200 = normal, 400 = schnell).
  - *Senkrecht* = steigt/sinkt steil (|Steiggeschwindigkeit| > 60 % des Tempos, ab 60 cm/s); *Winkel* = Steigwinkel + 77
    (0 = senkrecht runter, 77 = geradeaus, 154 = senkrecht hoch).
- **Feinstellen:** Raster-Proben im Blend-Space-Editor der drei `BS_*_MH` (nach Python-Änderungen Editor öffnen/speichern, sonst
  wirkt es nicht); Schwellen in `Tools/archiv-altes-ash/bewegung_abp.mjs` Schritt `schwimmen`.
- **Prüfung:** `check_gasp_bewegung.py schwimmen_bew` (Treiben, vorwärts, unter Wasser, Land) und `wasser_neu_bew`.
- **Auftrieb/Aufsteigen (S7even 15.10. „Auftrieb sehr stark“):** Auftrieb der Figur bleibt **1,5** (er bestimmt auch die Schwimmhöhe:
  eingetaucht = 1/Auftrieb; 1,1 und 1,25 ließen den Kopf unter Wasser). Gebremst wird über die **Reibung der Schwimm-Volumen**
  (*Fluid Friction* **12**, vorher 0,3): Aufsteigen ~1,3 statt 2,9 m/s, kein Überschießen. Damit Strg trotzdem taucht und **unten
  hält** (S7even 15.10.), gibt `AshGASPMove` (BP_AshPlayerCharacter, jedes Bild) im Wasser **Beschleunigung 1600** statt 800 – mit 800
  war ESRPGs Tauchschub schwächer als der Auftrieb (Figur blieb stehen und stieg). Abtauchen 1,4 m/s bis zum Grund.
  Einstellen: Schwimm-Volumen (`…_PV`, Kennzeichen
  AshWater) → Details → *Fluid Friction*, oder `Tools/bewegung_setup.py wasser_reibung [Wert]` (offene Karte); das Neubau-Skript
  `build_water_volumes.py` nutzt `FLUID_FRICTION`. Kein Bremsen ohne Eingabe (*Braking Deceleration Swimming* 700
  ließ die Figur 35 cm unter der Oberfläche hängen).
- **Weggelassen (S7even 15.10.):** Sprünge ins Wasser (die 7 Easy-Swim-Sprünge liegen umgerechnet ungenutzt in `MH`).
- **Noch nicht:** Ausstieg am Rand (Kapitel Klettern).
## Geh-Taste Y: Server-Ereignisse für den Koop (14.10.2026)

Die Geh-Taste Y wirkt im Einzelspiel sofort. Damit Mitspieler das Gehen auch sehen, müssen zwei Ereignisse „auf dem Server laufen“.
Das Werkzeug `Tools/ash_rpc.mjs` schaffte es am 14.10. nicht (veralteter Kamera-Baustein im Details-Fenster) – von Hand:

1. Im Inhaltsbrowser `Content/Ash/Characters/Player/BP_AshPlayerCharacter` doppelklicken.
2. Links im Bereich **My Blueprint** ins Suchfeld `AshServerGehen` tippen, den Eintrag unter *Event Graph* doppelklicken
   (der Graph springt zum roten Ereignis-Knoten) und den Knoten einmal anklicken.
3. Rechts im **Details**-Bereich unter *Graph*: **Replicates** auf **Run on Server** stellen, Haken bei **Reliable** setzen.
4. Dasselbe für `AshServerJoggen`.
5. Oben **Compile**, dann **Save**.

## 45. Werkzeuge: Beil, Spitzhacke, Messer – wo stelle ich was ein? (Werkzeug-Kapitel, 16.10.)

Entscheidungen: `docs/archiv/vor-umps/analysis/2026-10-15-kapitel-werkzeuge.md`; Bau: `Tools/archiv-altes-ash/add_werkzeug.mjs`, `Tools/archiv-altes-ash/werkzeug_setup.py`, `Tools/archiv-altes-ash/setup_haeuten.py`.
Alle Animationen kommen aus dem Simple Survival Pack, jede Zeile hat eine **eigene Kopie** in `Content/Ash/Characters/Animations/Werkzeug`.

### 45.1 Welche Animation bei welchem Hieb

In der Tabelle **DT_AshAnimations_Player** (Zeilen `Werkzeug_*`, `Haeuten*`). Animation tauschen: Zeile öffnen → Feld *Anim*; danach bei
Claude `werkzeug_setup.py marken` laufen lassen (setzt Treffer-Marke und Schwung-Ton neu).

| Zeile | Wann | Animation (Kopie von) |
|---|---|---|
| `Werkzeug_Beil_Hoch1` / `_Hoch2` | Klick, gerade (Kombo wechselt ab) | `1H_Attack_01` / `_02` |
| `Werkzeug_Beil_Tief` | Klick, Ziel nur unten (Stumpf, Stamm am Boden) | `1H_Attack_03` |
| `Werkzeug_Beil_Geduckt` | Klick geduckt | `1H_Crouch_Attack_01` |
| `Werkzeug_Beil_Halten_Start/Loop/End` | Taste halten | `Wood-Chopping` |
| `Werkzeug_Hacke_*` | wie Beil, zweihändig | `2H_Attack_01/02/03`, `2H_Crouch_Attack`, Halten `Mining_Loop` + Ende `Mining_Idle` |
| `Werkzeug_Messer_Stich` / `_Geduckt` | Messer in der Hand | `1H_Attack_01` / `1H_Crouch_Attack_01` |
| `Haeuten` / `Haeuten_Geduckt` | E am Kadaver | `Skinning` / `Crouch_Skinning` |

Tempo: Feld *InPlayRate* der Zeile (1,0 = normal).

### 45.2 Werte am Bauteil AC_AshWerkzeug

`Content/Ash/Systems/Combat/AC_AshWerkzeug` öffnen → **Class Defaults** → Kategorie **Ash|Werkzeug**:

| Wert | Bedeutung | Standard |
|---|---|---|
| `KomboFenster` | so viele Sekunden nach einem Hieb wechselt der nächste gerade Hieb Hoch1 ↔ Hoch2 | 2,8 |
| `StrahlWeite` / `KnieHoehe` | Höhen-Erkennung: Strahl so weit nach vorn; Knie-Strahl so tief unter der Hüfte | 150 / 55 cm |
| `HiebAusdauer` | Ausdauer je Hieb (wie ESRPG heute; genaue Werte im Kapitel Ausdauer-Management) | 1 |
| `HackeHaltezeit` | so lange hält die Spitzhacke nach dem Hieb die Zweihand-Haltung (Loslaufen beendet sie früher) | 8 s |
| `WerkzeugStoss` | Kamera-Stoß beim Treffer an Baum/Stein (Faustschlag = 1,0) | 0,6 |
| `HaeutenDauer` | nach so vielen Sekunden gilt das Häuten als fertig (Animationslänge − 0,3) | 2,53 |
| `MesserMesh` / `MesserLage` | Messer-Modell in der Hand beim Häuten und seine Lage | Steinschnitzmesser |

**Vorgabe im Werkzeug:** `werkzeug_setup.py werte` und `setup_haeuten.py werte` setzen diese Werte zurück – Wunschwerte bitte Claude nennen.

### 45.3 Greifen zur Hüfte, Trage-Haltung

Beil und Spitzhacke greifen beim Wählen kurz zur Hüfte (wie die Fackel, nie sichtbar am Körper), das Messer erscheint einfach. Einstellung über
die Halterung (Abschnitt 41): Art 3 in `AC_AshHolster` → `ArtNamen`/`ArtWerte` (Stellknopf `ART` in `Tools/bewegung_setup.py`).
Getragen wird mit dem Einhand-Satz des Pakets (wie die Einhand-Waffen).

### 45.4 Griff in der Hand (selbst einstellen, 16.10.)

Alle Beile und Spitzhacken haben seit 16.10. gleich lange Stiele (83 cm, `Tools/archiv-altes-ash/werkzeug_stiele.py`, Modelle `Items/<Werkzeug>/SM_Ash<Werkzeug>_Handle`).
Darum gibt es am Körper `MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh` (Knochen `hand_r`) nur vier Griff-Sockel: **`AshGrip_Hatchet`**,
**`AshGrip_Hatchet_Hold`** (beidhändiges Hacken), **`AshGrip_Pickaxe`**, **`AshGrip_Pickaxe_Hold`** (Abbau-Schleife); jedes Messer hat seinen
eigenen **`AshGrip_Knife (Kupfer/Eisen/Stahl) bzw. AshGrip_StoneKnife`**. So stellst du einen ein:

1. Eine Werkzeug-Animation öffnen (Ordner `Ash/Characters/Animations/Werkzeug`, Liste: `griff_sockel.py liste`).
2. Links im **Skeleton Tree** den Sockel `AshGriff_…` unter `hand_r` suchen (Zahnrad → *Show Mesh Sockets*), Rechtsklick → **Add Preview
   Asset** → das Modell des Werkzeugs (z. B. `StoneAxe_Mesh`).
3. Animation abspielen/anhalten (Zeitleiste), Sockel anklicken, mit **W** (verschieben) / **E** (drehen) einstellen, bis die Hand richtig greift.
4. Nächste Animation öffnen – Sockel und Vorschau bleiben, nur nachprüfen.
5. **Speichern** (der Sockel gehört zum Körper-Modell: oben *Asset* → *Save* bzw. Strg+S) und Claude Bescheid geben: `griff_sockel.py uebernehmen`
   schreibt die Lage ins Bauteil **AshMesh** des Gegenstands-BPs (`Items/<Werkzeug>/BP_Ash<Werkzeug>`).


**Linke Hand am Stiel (16.10.):** Bei Zweihand-Griffen zieht das Spiel das linke Handgelenk (`hand_l`) per IK auf einen Sockel an `hand_r`:
**`AshLeftHand_Pickaxe`** (Spitzhacke: Hiebe und Zweihand-Haltung, Animation `AS_2H_Idle_Seq_MH`), **`AshLeftHand_Pickaxe_Hold`** (Abbau-Schleife)
und **`AshLeftHand_Hatchet_Hold`** (Hack-Schleife). Das einhändige Beil hat keinen. Den Sockel verschiebst du dorthin, wo das linke Handgelenk
sitzen soll; die Drehung der Hand kommt weiter aus der Animation. In der Vorschau des Animations-Editors wirkt die IK nicht, also danach
im Spiel ansehen. Danach `Tools/archiv-altes-ash/griff_sockel.py uebernehmen`. Startlagen neu messen: `griff_sockel.py links --neu`.

### 45.5 Treffer-Rückmeldung

- Holz-/Stein-Ton: spielt ESRPG je Oberfläche (`DT_Items` → Spalte *Sounds*, `Impact_Wood/Rock`).
- Funken + Klirren (Beil/Messer am Stein/Erz): `AC_AshWerkzeug` → Funktion **WzFunkenSpielen** (Effekt `P_Sparks_E`, drei Klirr-Geräusche).
- Schwung-Ton: Spur **AshTon** in den Werkzeug-Kopien (Lautstärke/Höhe in `werkzeug_setup.py`, `SCHWUNG_*`).
- Häuten: Spur **AshHaeuten** in den Häuten-Kopien (Schnitt-Ton provisorisch, kleines Blut an der rechten Hand).
- Baum zittert, Kerbe, Staub, Kadaver ohne Fell: kommt im **Ressourcen-Kapitel** (`docs/archiv/vor-umps/analysis/2026-10-16-kapitel-ressourcen.md`).

## 46. Bäume fällen – wo was einstellen (Kapitel Ressourcen, Teil Holz, 16.10.)

Vorgabe: `docs/archiv/vor-umps/superpowers/specs/2026-10-16-baeume-faellen-design.md`; Bau: `Tools/archiv-altes-ash/baum_setup.py`, `Tools/archiv-altes-ash/add_baum.mjs`; wie ESRPGs
Baum innen arbeitet: `docs/reference/esrpg-lehren.md`. Prüfungen: Teile `baum_*_bew` in `Tools/archiv-altes-ash/check_gasp_bewegung.py`.

**So ist es aufgebaut:** Alle fällbaren Bäume sind Kinder von **`Content/Ash/Items/Resources/BP_AshTree_Base`** (selbst ein Kind von
ESRPGs `BP_Tree_Base`). Jede Baumart und -größe hat einen eigenen Baum-BP (`BP_AshTree_Oak`, `_Oak_b` … `_f`, `BP_AshTree_Spruce`,
`_Spruce_02/_03`, halbe Fichten `_Spruce_Half_01` … `_04`, junge Fichten `_Spruce_Small_05` … `_07`, `BP_AshTree_Beech_01` … `_04`,
dazu Kiefer `Pine_*` und Tanne `Fir_*`). Im Wald stehen die Bäume als Foliage
(`FT_AshTree_*`); kommt ein Spieler nahe, tauscht ESRPG die Instanz gegen den Baum-BP.

**Wo einstellen:** Baum-BP öffnen → **Class Defaults** → Kategorie **Ash|Baum** (neue Werte) bzw. die ESRPG-Felder darüber. Ein Wert in
`BP_AshTree_Base` gilt nicht automatisch für die schon vorhandenen Kinder – darum setzt `baum_setup.py werte` jeden Baum-BP einzeln.
**Wichtig:** `baum_setup.py werte` stellt die Vorgaben unten bei jedem Lauf wieder her. Willst du einen Wert dauerhaft ändern, sag Claude
die Zahl, dann kommt sie ins Skript. Nur **`RespawnTage`** bleibt so, wie du ihn je Baum-BP einträgst.

### 46.1 Hiebe und Kerbe

| Wert | Wo | Bedeutung | Standard |
|---|---|---|---|
| `MaxDurability` (ESRPG) | je Baum-BP | Leben des stehenden Baums. `werte` rechnet es aus der Baumhöhe: unter 10 m **jung** = 5 Steinbeil-Hiebe, unter 20 m **mittel** = 10, darüber **groß** = 15 (Hiebe × Holzschaden des Steinbeils 15). Hiebe und Größengrenzen stehen in `Tools/archiv-altes-ash/baum_setup.py`: `HIEBE` (5/10/15) und `JUNG_BIS`/`MITTEL_BIS` (1000/2000 cm) – andere Zahlen Claude nennen | 75 / 150 / 225 |
| Holzschaden je Beil | Tabelle `DT_Items`, Zeile des Beils → `WoodcuttingDamage` | Schaden je Hieb; besseres Beil = weniger Hiebe | Steinbeil 15 |
| `KerbeStufen` | Ash\|Baum | in so vielen Stufen wird die Kerbe im Stamm tiefer (die letzte Stufe = Knarzen) | 4 |
| `KerbeHoehe` | Ash\|Baum | Höhe der Kerbe über dem Stammfuß | 60 cm |
| `ZitternGrad` / `ZitternDauer` | Ash\|Baum | so stark und so lange zittert der Baum je Hieb | 1,5° / 0,6 s |
| `BlaetterEffekt` | Ash\|Baum | Blätter-Effekt je Hieb | `NS_FallingLeaves` |

Aussehen der Kerbe: Material `Content/Ash/Items/Resources/Baum/M_AshKerbe` (Instanz `MI_AshKerbe`, Wert *Tiefe*).

### 46.2 Fall und Fallschaden

| Wert | Wo | Bedeutung | Standard |
|---|---|---|---|
| `FallDauer` | Ash\|Baum | so viele Sekunden dauert das Kippen | 2,4 s |
| `FallSchadenAnteil` | Ash\|Baum | Schaden für jeden im Fallbereich, Anteil der vollen Gesundheit (0,25 = ein Viertel) | 0,25 |
| `FallBreite` | Ash\|Baum | Breite des Fallbereichs links und rechts vom Stamm | 150 cm |
| `UmwerfKraft` | Ash\|Baum | so stark wird man weggeschleudert | 600 |
| `KnarzTon` | Ash\|Baum | Ton vor dem Fall (Platzhalter `A_Creak_01_Cue`) | `A_Creak_01_Cue` |
| `KroneSlots` | Ash\|Baum | Material-Plätze der Krone, die beim Aufschlag verschwinden. **Nicht von Hand:** `werte` sucht sie über den Material-Namen (Blätter, leaf, branch, TwoSided, Decoration, Impostor …); bei Arten mit astlosem Stamm (§46.3a) stehen hier **alle** Plätze | je Modell |
| `StammRadius`, `StammMitte` | Ash\|Baum | Dicke und Lage des Stamms für die Kollision des liegenden Stamms (Bauteil `StammKollision`, eine Kapsel vom Stammfuß bis zur Spitze; das Baummodell selbst hat liegend keine Kollision, damit die ausgeblendete Krone keine unsichtbare Wand ist). **Nicht von Hand:** `werte` misst den Stamm 80 cm über der Kerbe (mindestens 10 cm) | je Modell |

Der Baum kippt immer vom Spieler weg, der den letzten Hieb setzt.

### 46.3 Liegender Stamm und Beute

| Wert | Wo | Bedeutung | Standard |
|---|---|---|---|
| `Stuecke` | Ash\|Baum | in so viele Stücke wird der liegende Stamm gehackt. **Nicht von Hand:** `werte` setzt sie nach der Baumgröße wie das Leben (Modellhöhe unter 10 m jung, unter 20 m mittel, sonst groß). Ändern: `Tools/archiv-altes-ash/baum_setup.py` → `STUECKE`, dann `werte` + `speichern` | jung 2, mittel 3, groß 4 |
| `StueckHaltbarkeit` | Ash\|Baum | Leben je Stück | 40 |
| `GrundHolzschaden` | Ash\|Baum | Vergleichswert für „besseres Beil = mehr Holz“: Faktor = Schaden des Hiebs ÷ diesem Wert (1 bis 2). Mit der Wahrscheinlichkeit Faktor − 1 fällt die Stück-Beute ein zweites Mal. Steinbeil ≈ 1 (selten doppelt), Stahlbeil = 2 (immer doppelt) | 15 (Holzschaden Steinbeil) |
| `StueckLootHandle` | Ash\|Baum | Beute-Zeile je fertigem Stück (setzt `werte`: Zeile `…_Hit` → `…_Stueck`) | z. B. `Ash_Tree_Oak_Stueck` |
| `DestructTopLootHandle` (ESRPG) | je Baum-BP | Beute der Krone beim Aufschlag (Äste/Stöcke am Boden) | z. B. `Ash_Tree_Oak_DestructTop` |

**Beute-Mengen ändern:** Datei `Tools/ash_tables/ash_loot_slice.csv`, Zeilen `Ash_Tree_<Art>_…` (Schreibweise `Gegenstand:Chance:Min-Max`,
z. B. `Ash_Wood_Oak:1:2-3` = immer 2 bis 3 Hartholz). Danach bei Claude `Tools/ash_tables/apply_loot.py` laufen lassen – es schreibt die
Zeilen in ESRPGs Tabelle `DT_LootLists`. Heute (Holzgruppen, Kapitel Ressourcen §8): Eiche und **Buche → Hartholz** (`Ash_Wood_Oak`, die Buche hat eigene `Ash_Tree_Beech_*`-Zeilen),
Fichte, Kiefer, Tanne → **Weichholz** (`Component_Wood`). Die internen Zeilennamen bleiben, nur die Anzeigenamen wurden geändert.

### 46.3a Liegender Stamm ohne Äste (17.10., S7even: „Äste weg“)

Bei Eiche, Buche, Kiefer und Tanne hängen die Äste am selben Rinden-Material wie der obere Stamm – Ausblenden allein ließe kahle Äste liegen.
Diese Arten zeigen beim Aufschlag (unter Staub und Blätterwolke) und beim Laden/Spätbeitritt statt des Baums einen **astlosen Stamm** aus
mehreren Stücken eines Stamm-Modells (Bauteil **StammLog** am Baum, Kind von `Stamm`, ohne Kollision – fest ist nur die Kapsel
`StammKollision`). Die Stücke liegen genau wie die Kapsel: von der Kerbe bis zur Baumspitze, durch die Stammmitte. Die Fichte hat ihre Äste auf
einem eigenen Material und zeigt weiter ihren eigenen Stamm.

| Wert | Wo | Bedeutung | Standard |
|---|---|---|---|
| `StammLiegendMesh` | Ash\|Baum, je Baum-BP | Stamm-Modell des liegenden Stamms (leer = Baum-Modell ohne Krone wie bisher). **Nicht von Hand:** `werte` setzt es aus der Tabelle `LOGS` | je Art |
| `StammLiegendTeile` | Ash\|Baum, je Baum-BP | Lage, Drehung, Größe jedes Stücks. **Nicht von Hand:** `werte` rechnet sie | je Baum |
| `LOGS` | `Tools/archiv-altes-ash/baum_setup.py` | Stamm-Modell je Art (Anfang des Baum-BP-Namens → Modell); nur für Arten, deren Äste am Rinden-Material hängen | Tabelle unten |
| `LOG_UEBERLAPP` | `Tools/archiv-altes-ash/baum_setup.py` | so weit greifen die Stücke an jedem Ende ineinander (keine Fuge) | 0,04 (4 %) |
| `LOG_VERJUENGUNG` | `Tools/archiv-altes-ash/baum_setup.py` | so viel dünner ist das letzte Stück als der Fuß; die Dicke am Fuß ist `StammRadius` (= Kapsel) | 0,35 (35 %) |
| `LOG_STRECK_MAX` | `Tools/archiv-altes-ash/baum_setup.py` | ein Stück darf höchstens so viel länger sein als das Stamm-Modell, sonst kommt ein Stück dazu | 1,15 |

| Art (Baum-BP beginnt mit) | Stamm-Modell (`LOGS`) | Stücke je Baum |
|---|---|---|
| Eiche (`BP_AshTree_Oak`) | `Vendor/MAEOakForest/Meshes/Environments/Logs/SM_Oak_Log_d` (gerade, grobe Rinde) | 8–13 |
| Buche (`BP_AshTree_Beech`) | `Vendor/BlackCherryBrokenTrunks01/2_Low/Static_Meshes/SM_BlackCherryBrokenTrunk01_LOW` (glatt, gerade) | 12 / 7 / 7 / 4 |
| Tanne (`BP_AshTree_Fir`) | `SM_Oak_Log_d` | 3 / 4 / 2 |
| Kiefer (`BP_AshTree_Pine`) | `SM_Oak_Log_d` | 5 / 3 / 3 |
| Fichte (alle) | keins – eigener Stamm, Äste auf eigenem Material | – |

Gewählt von S7even am 17.10. nach dem Vergleichsbild (`.superpowers/sdd/2026-10-16-baeume-faellen/beech-log-vergleich.png`). Nicht geeignet
waren: `SM_MossyLog` (Wurzelteller, lange Zweige), `SM_Mossy_Log_a` (krumm, Lücken), `SM_FallenFirTree`/`SM_FallenPineTree` (ganze
umgestürzte Bäume mit Gabeln und Wurzeln).

Ändern: Zahlen bzw. Tabelle in `Tools/archiv-altes-ash/baum_setup.py`, dann bei Claude `baum_setup.py werte` + `speichern`. Wie dick ein Stamm-Modell wirklich ist,
misst `werte` selbst in der Mitte des Modells (Wurzelteller und Moos an den Enden zählen nicht).

### 46.4 Nachwachsen und Verrotten

| Wert | Wo | Bedeutung | Standard |
|---|---|---|---|
| **`RespawnTage`** | Ash\|Baum, je Baum-BP | nach so vielen **Spieltagen** steht der große Baum wieder | 3 |
| `RespawnTime` (ESRPG) | je Baum-BP | dieselbe Zeit in Sekunden. **Nicht von Hand:** `werte` rechnet RespawnTage × Tageslänge × 60 | 10 800 s |
| `SetzlingAnteil` | Ash\|Baum | nach diesem Anteil der Zeit erscheint der Setzling (0,5 = nach der Hälfte, also nach 1,5 Spieltagen). Jede Stufe dauert mindestens `PruefTakt` – auch 0 (Setzling sofort) und 1 (großer Baum gleich nach dem Setzling) funktionieren | 0,5 |
| `SetzlingMesh` | Ash\|Baum | Modell des Setzlings (leer = großer Baum, ganz klein) | je Art |
| `NachwachsAbstand` | Ash\|Baum | nur wenn kein Spieler näher ist, wächst etwas nach | 6000 cm |
| `BauAbstand` | Ash\|Baum | nur wenn kein Bauteil näher steht | 800 cm |
| `VerrottReste` | Ash\|Baum | Holz und Äste am Boden verschwinden nach so vielen Sekunden **echter Zeit** ohne Spieler in der Nähe. **Entschieden 16.10.: 30 echte Minuten** (Handtest 5.3; frühere Frage: Die Vorgabe sagt „≈ 30 Spielminuten“, das wären bei 60 Minuten je Spieltag nur 75 s. Ändern: Zahl in `Tools/archiv-altes-ash/baum_setup.py` → `NACHWACHS_VORGABEN` → `VerrottReste` (Sekunden), dann `werte` + `speichern` – oder die Zahl Claude nennen) | 1800 s (30 Minuten) |
| `VerrottStamm` | Ash\|Baum | ein angefangener liegender Stamm verschwindet nach **1 Spieltag** (rechnet `werte` aus der Tageslänge) | 3600 s |
| `PruefTakt` | Ash\|Baum | so oft prüft der Baum Spielernähe und Verrotten | 30 s |

**Tageslänge geändert?** Die Tageslänge steht in `Content/Ash/Systems/Weather/BP_AshWeatherManager` → `DayLengthMinutes` (heute 60 Minuten
= 1 Spieltag). Nach jeder Änderung bei Claude `baum_setup.py werte` und danach `baum_setup.py speichern` laufen lassen, sonst stimmen
Nachwachsen und Verrotten nicht mehr.

### 46.5 Modelle je Baum-BP (Stand 16.10.)

| Art | Baum-BP | Baum (`DefaultMesh`) | Stumpf (`CuttedMesh`) | Setzling (`SetzlingMesh`) |
|---|---|---|---|---|
| Eiche | `BP_AshTree_Oak`, `_b` … `_f` | MAE `SM_Oak_Tree_a` … `_f` (21–33 m, alle „groß“) | `SM_TreeStumpB` | `SM_Oak_Sapling_a` |
| Fichte | `BP_AshTree_Spruce`, `_02`, `_03` | grüne Kopien `SM_AshTree_Spruce_Gruen(_02/_03)` von `spruce_full_01…03` (10–12 m) | `SM_FirTreeStump` | `spruce_small_03` / `_04` |
| Fichte halb (16.10.) | `BP_AshTree_Spruce_Half_01` … `_04` | grüne Kopien `SM_AshTree_Spruce_Gruen_Half_01…04` von `spruce_half_01…04` (15–17 m, „mittel“) | `SM_FirTreeStump` | `spruce_small_03` / `_04` |
| Fichte jung (16.10.) | `BP_AshTree_Spruce_Small_05` … `_07` | grüne Kopien `SM_AshTree_Spruce_Gruen_Small_05…07` von `spruce_small_05…07` (4,5–7,7 m, „jung“) | `SM_FirTreeStump` | `spruce_small_03` / `_04` |
| Buche | `BP_AshTree_Beech_01` … `_04` | `SM_EuropeanBeech_Forest_05…08_PP` (25 / 15 / 14 / 8 m) | `SM_OldStump` | `SM_EuropeanBeech_Sapling_01/02_PP` |
| Kiefer, Tanne | `BP_AshTree_Pine_*`, `_Fir_*` | Brushify (unverändert) | `SM_BrokenTreeStump` | – (kleiner Baum) |

Die Zuordnung steht im Skript (`MODELLE` in `Tools/archiv-altes-ash/baum_setup.py`). Die grünen Fichten-Kopien haben je ein eigenes Blatt-Material
`Content/Ash/World/Regions/Valley/MI_Ash_Fichte_Blatt…` (Wert *Leaf Tint*, alle gleicher Grünton wie `MI_Ash_Fichte_Blatt`); die neuen halben
und jungen Fichten legt `Tools/archiv-altes-ash/setup_foliage_resources.py baeume` an (Modell-Kopie, Blatt-Material, Baum-BP als Kopie von `BP_AshTree_Spruce`
mit Weichholz-Beute). Die Buchen-Texturen sind auf 4K begrenzt: Einstellung *Max Texture Size*
4096 (vorher 8192) an diesen sechs Texturen in `Content/Vendor/EuropeanBeech/Textures/`:
`Decoration/T_EuropeanBeech_Decoration_Albedo`, `Tileable/T_EuropeanBeech_Tileable_Albedo`, `Trunk/Trunk_02/T_EuropeanBeechTrunk_02_Albedo`,
`Trunk/Trunk_03/T_EuropeanBeechTrunk_03_Albedo`, `Trunk/Trunk_06/T_EuropeanBeechTrunk_06_Albedo`, `TwoSided/Summer/T_EuropeanBeech_Twosided_Summer_Albedo`.
Der Ordner `Vendor` ist nicht in Git – die Einstellung lebt nur im Editor auf diesem PC. `baum_setup.py werte` setzt sie bei jedem Lauf
wieder (z. B. nach neuem Herunterladen des Packs). Die 8K-Quelle bleibt; zurückstellen = Textur öffnen → *Max Texture Size* 8192.

### 46.6 Neue Baumart anlegen

1. Rechtsklick auf `BP_AshTree_Base` → **Create Child Blueprint Class**, Name `BP_AshTree_<Art>` (je Größe ein BP, z. B. `_01`, `_02`).
2. Im neuen BP: `DefaultMesh` (Baum), `CuttedMesh` (Stumpf), `SetzlingMesh` (Setzling) eintragen – oder Claude die Modelle nennen, dann
   kommen sie in `MODELLE` in `baum_setup.py`.
3. Beute: in `ash_loot_slice.csv` die Zeilen `Ash_Tree_<Art>_Hit` (leer), `_Destruct` (leer), `_DestructTop` (Äste), `_FullDestruct` und
   `_Stueck` (Holz je Stück) anlegen, `apply_loot.py` laufen lassen, im BP `HitLootHandle`/`DestructLootHandle`/`DestructTopLootHandle`/
   `FullDestructLootHandle` auf die neuen Zeilen stellen. `StueckLootHandle` setzt `werte` selbst.
4. Für den Wald: Foliage-Typ und Tausch-Teil über `Tools/archiv-altes-ash/setup_foliage_resources.py` anlegen (`FT_AshTree_<Art>` + `BP_AshInstanced_<Art>`,
   gleiches Modell wie `DefaultMesh`; Eintrag in `PLAN` im Skript, dann Teil `baeume`). Dichte, Wind und Ausblenden setzt der Teil selbst (§46.7).
5. Liegen die Äste der neuen Art auf demselben Material wie der Stamm (Probe: Claude schaut die Material-Plätze an), in `LOGS` in
   `baum_setup.py` ein Stamm-Modell für sie eintragen (§46.3a) – sonst bleiben am liegenden Stamm kahle Äste.
6. Bei Claude `baum_setup.py werte` und `baum_setup.py speichern` laufen lassen (Leben nach Größe, Krone, astloser Stamm, Zeiten).
7. Prüfen: `setup_foliage_resources.py pruefen` (nur lesen) – meldet `PASSED`, wenn jeder Foliage-Typ dasselbe Modell wie sein Baum-BP hat.

### 46.7 Wald-Foliage: Dichte, Wind, Ausblenden (S7even 16.10. nach dem Waldtest)

Jeder Baum-BP hat **einen Foliage-Typ** in `Content/Ash/Items/Resources/` mit **demselben Modell** wie sein `DefaultMesh` (sonst sieht man
den Tausch, wenn ESRPG die gemalte Instanz gegen den Baum-BP austauscht):

| Baum-BP | Foliage-Typ |
|---|---|
| `BP_AshTree_Oak`, `_b` … `_f` | `FT_AshTree_Oak`, `_b` … `_f` |
| `BP_AshTree_Beech_01` … `_04` | `FT_AshTree_Beech_01` … `_04` (seit 16.10. mit den neuen Buchen `Forest_05…08_PP`, vorher alte Buchen) |
| `BP_AshTree_Spruce` | `FT_AshTree_Spruce` (dazu der alte Tal-Typ `FT_AshTree_SpruceValley_01`, gleicher Baum-BP) |
| `BP_AshTree_Spruce_02`, `_03` | `FT_AshTree_SpruceValley_02`, `_03` (alte Namen aus dem Tal, Inhalt passt) |
| `BP_AshTree_Spruce_Half_01` … `_04`, `_Small_05` … `_07` | `FT_AshTree_Spruce_Half_01` … `_04`, `FT_AshTree_Spruce_Small_05` … `_07` (neu) |
| `BP_AshTree_Pine_*`, `_Fir_*` | `FT_AshTree_Pine_*`, `FT_AshTree_Fir_*` |

**Wo einstellen:** Foliage-Typ doppelklicken → im Details-Feld oben ins Suchfeld das Stichwort tippen:

| Wert (Suchwort) | Bedeutung | Stand 16.10. |
|---|---|---|
| **Density** | Bäume je 10 x 10 m beim Malen (wirkt nur auf neu Gemaltes) | Fichte (alle Größen) 1,0 = Grundwert; **Eiche und Buche 0,5** (halb so dicht). Kiefer/Tanne und `SpruceValley_01` (0,2) unverändert |
| **World Position Offset Disable Distance** | bis zu diesem Abstand bewegt der Wind die Blätter, weiter weg stehen sie still (spart etwas Rechenzeit) | **1500** (15 m), alle Bäume (seit 16.10. spät, vorher 4000 = 40 m) |
| **Cull Distance** (Min / Max) | ab Min beginnt der Baum zu verschwinden, ab Max ist er weg (0 / 0 = nie) | **junge Bäume 18000 / 20000** (180 / 200 m), große Bäume **0 / 0** (ohne Grenze; ferner Wald kommt später über HLOD beim Tal-Neubau) |
| Collision Profile | Kollision der gemalten Bäume | `BlockAll` (wie die ESRPG-Vorlage `FT_Palm_001`) |

„Jung“ heißt: Modell niedriger als 10 m – dieselbe Regel wie beim Leben (§46.1). Das sind heute die jungen Fichten `Small_05…07`, die kleinste
Buche (`Beech_04`, 7,6 m) und die kleinen Brushify-Bäume `Pine_02/03`, `Fir_01/03`.
Hinweis zum Ausblenden: Die Baum-Materialien haben keinen Ausblend-Knoten (*PerInstanceFadeAmount*), deshalb verschwindet ein junger Baum bei
200 m auf einmal statt weich. Bei einem 5 m kleinen Bäumchen in 200 m Entfernung fällt das kaum auf.
Die Wind-Grenze 15 m steht zusätzlich an den Bauteilen `StaticMesh`, `Stamm` und `StammLog` jedes Baum-BP (Bauteil anklicken → Suchwort wie oben),
damit ein ausgetauschter Baum genauso aussieht wie die gemalte Instanz. Der Teil `wind` erwartet alle drei Bauteile; fehlt `StammLog` an einem
Baum-BP, bricht er ab → vorher `baum_setup.py liegend_basis` laufen lassen.
**Ändern:** Zahlen oben im Skript `Tools/archiv-altes-ash/setup_foliage_resources.py` (`DICHTE_BASIS`, `DICHTE_ANTEIL`, `WIND_BIS_CM`, `JUNG_AUSBLENDEN_CM`),
dann bei Claude Teil `baeume` laufen lassen (nur Wind/Dichte/Ausblenden neu setzen: Teil `wind`) – oder im Foliage-Typ von Hand (dann beim nächsten Lauf wieder überschrieben).
Schon gemalte Bäume auf einer Karte übernehmen Modell und Einstellungen, wenn die Karte geöffnet wird; danach die Karte speichern.
Die Schatten-Reichweite der Sonne ist keine Baum-Einstellung (gilt für alle Schatten) und kommt später als Grafik-Qualitätsstufe.

**Was der Wind wirklich kostet (Waldtest-Diagnose 16.10., `docs/archiv/vor-umps/analysis/2026-10-16-waldtest.md`):** Bei Eiche und Buche geht die meiste Bildzeit in die
Schatten, weil sich bewegende Blätter ihren Schatten in jedem Bild neu zeichnen lassen. Die Wind-Grenze (15 m) hilft dabei nur wenig, denn solange der Wind an
einem Sammel-Bauteil überhaupt an ist, wird sein ganzer Schatten neu gezeichnet. Viel schneller wird es nur mit **„Schatten festhalten“**: am Bauteil bzw.
Foliage-Typ Suchwort **Shadow Cache Invalidation Behavior** = *Static* (oder *Rigid*) – dann bewegen sich die Blätter, ihr Schatten aber nicht mit
(gemessen: Buche minus 6 ms, Eiche minus 2 ms). S7even will bewegliche Schatten, darum **heute nicht eingestellt**; möglich später als Grafik-Option
„Schatten festhalten“ für schwache Rechner.

**Buchen: leichteres Ersatzmodell fürs Raytracing.** Lumen mit Hardware-Raytracing rechnet nicht mit dem feinen Nanite-Baum, sondern mit
einem Ersatzmodell (bei den Buchen 13.000 bis 119.000 Dreiecke je Baum). Seit 16.10. haben die Buchen ein eigenes, leichteres
**Ray-Tracing-Ersatzmodell** (etwa 20.000 Dreiecke); das Bild aus der Nähe (Nanite) bleibt gleich. Gemessen (vierte Waldtest-Messung): spart etwa 0,3 GB
Grafikspeicher, aber keine Bildzeit – die wirksamen Hebel bleiben Dichte und Schatten-Reichweite. Wo: Modell
`Content/Vendor/EuropeanBeech/Geometry/PivotPainter/SM_EuropeanBeech_Forest_05_PP` (ebenso `_06`, `_07`) öffnen → Suchwort
**Ray Tracing Proxy** → *Enabled* an, *Fallback Target* = *Percent Triangles*, *Fallback Triangle Percent* je Modell (Werte im Bericht
`docs/archiv/vor-umps/analysis/2026-10-16-waldtest.md`, vierte Messung). `Forest_08` bleibt aus (sein Ersatzmodell hat schon nur 13.000 Dreiecke).
Der Ordner `Vendor` ist nicht in Git – die Einstellung lebt nur auf diesem PC; `setup_foliage_resources.py buche_rt` setzt sie wieder
(z. B. nach neuem Herunterladen). Zurückstellen: *Enabled* aus.

### 46.8 Äste als Sammelgut (17.10.)

Drei Äste aus den MGE-Megascans (`SM_WoodBranchA/B/C`) liegen als Sammelobjekte am Boden – wie die Kräuter: **E drücken → 1–2 Stöcke** (`Ash_Stick`)
ins Inventar, der Ast verschwindet und wächst nach ESRPGs Sammel-Regel nach.

| Teil | Wo | Was einstellen |
|---|---|---|
| `BP_AshCollectable_Branch_A` … `_C` | `Content/Ash/Items/Resources/` | Klassen-Standardwerte: **Loot Handle** (Beute, `Ash_Branch`), **Respawn Time** (600 s), **Default Mesh** (Modell) |
| `FT_AshCollectable_Branch_A` … `_C` | ebenda | Foliage-Typ zum Malen; **Cull Distance** 6000 / 8000 (ab 60 m ausblenden, wie die Kräuter), **Density** |
| `BP_AshInstanced_Branch_*` | ebenda | Tausch-Teil (macht aus der gemalten Instanz beim Benutzen den Sammel-BP) – nichts einstellen |
| Beute `Ash_Branch` | `Tools/ash_tables/ash_loot_slice.csv` | Zeile `Ash_Branch,Ash_Stick:1:1-2` (= 100 % Chance, 1–2 Stück); ändern, dann bei Claude `apply_loot.py Ash_Branch` |

### 46.9 Holz am Boden (17.10.)

Holz, das am Boden liegt (aus einem Stamm-Stück oder fallen gelassen), zeigt jetzt **Brennholz-Scheite** statt des ESRPG-Klotzes. Jede Holzgruppe
hat eine eigene Farbe: **Weichholz hell, Eschenholz mittel, Hartholz dunkel**. Das Symbol im Inventar bleibt gleich.

| Holz (Zeile) | Boden-Modell | Material (Farbe) |
|---|---|---|
| Weichholz (`Component_Wood`) | `SM_AshHolz_Weich` (Scheit 01) | `Materials/MI_AshHolz_Weich` |
| Hartholz (`Ash_Wood_Oak`) | `SM_AshHolz_Hart` (Scheit 02) | `Materials/MI_AshHolz_Hart` |
| Eschenholz (`Ash_Wood_Ash`) | `SM_AshHolz_Esche` (Scheit 03) | `Materials/MI_AshHolz_Esche` |

**Farbe ändern:** Material-Instanz doppelklicken → Wert **_Color** (Faktor auf das Kirschholz-Bild: über 1 heller, unter 1 dunkler; heute Weich
1,5/1,35/1,0, Hart 0,5/0,42/0,36, Esche 1,05/0,97/0,82) – oder die Zahlen in `Tools/archiv-altes-ash/holzteile_setup.py` (`HOLZ_BODEN`) ändern und Teil `holz_boden` laufen lassen.
**Welches Modell am Boden liegt** steht in der ESRPG-Tabelle `DT_Items`, Spalte *Static Meshes*, Eintrag **„Drop“**. Quelle der Werte:
`Tools/ash_tables/ash_meshes.csv` (Spalte `drop`), einspielen mit `apply_meshes.py --nur-drop`.
Die Scheite stammen aus dem Lager-Paket „Black Cherry Firewood Pieces 01“ (jetzt `Content/Vendor/B3D/…`, nicht in Git).

### 46.10 Totholz (17.10.)

Liegende Stämme im Wald, die man **wie einen gefällten Stamm** mit dem Beil zerlegt: Stück für Stück, jedes Stück wirft **Weichholz** aus
(`Ash_Deadwood_Stueck`, 2–3 je Stück, besseres Beil = manchmal doppelt). Totholz fällt nicht, hat keinen Stumpf und keine Kerbe.
Ganz zerlegt (oder nach dem Verrotten) liegt nach **3 Spieltagen** neues Totholz an der Stelle – nur wenn kein Spieler in 60 m Nähe ist und
in 8 m nichts gebaut ist (gleiche Regeln wie beim Nachwachsen der Bäume). Unberührtes Totholz verrottet nie.

| Totholz-BP | Modell | Länge | Stücke |
|---|---|---|---|
| `BP_AshDeadwood_FallenFir` | MGE `SM_FallenFirTree` (umgestürzte Tanne) | 7,3 m | 3 |
| `BP_AshDeadwood_FallenPine` | MGE `SM_FallenPineTree` (Kiefer) | 3,6 m | 2 |
| `BP_AshDeadwood_CherryTrunk01` / `02` | Black Cherry Stammstück (`Content/Vendor/BlackCherryBrokenTrunks01`) | 2,0 / 1,6 m | 2 |

Alle vier sind Kinder von `BP_AshDeadwood_Base` (dort steht die Logik), das wiederum ein Kind von `BP_AshTree_Base` ist (Speichern, Koop, Verrotten kommen
von dort). Zum Malen: `FT_AshDeadwood_<Name>` (ohne Wind, **Density** 0,1 = dünn gesät, **Cull Distance** 0 / 0).

| Wert (Suchwort im BP, Kategorie Ash\|Baum) | Bedeutung | Stand |
|---|---|---|
| **Stuecke** | Stücke je Stamm (ab 5 m Länge 3, sonst 2; rechnet `holzteile_setup.py totholz_werte`) | 2–3 |
| **Stueck Haltbarkeit** | Schaden je Stück (Steinbeil ~16 je Hieb → 3 Hiebe) | 40 |
| **Respawn Tage** | Spieltage bis neues Totholz kommt (daraus *Respawn Time* in Sekunden) | 3 |
| **Verrott Reste** / **Verrott Stamm** | Holz am Boden / angefangener Stamm verschwinden nach so vielen Sekunden ohne Spieler | 1800 / 3600 |
| **Stueck Loot Handle** | Beute je Stück | `Ash_Deadwood_Stueck` |

**Ändern:** Zahlen in `Tools/archiv-altes-ash/holzteile_setup.py` (`STUECKE_AB_CM`, `TOTHOLZ_LEBEN`; die übrigen übernimmt es von `BP_AshTree_Base`), dann bei Claude
`holzteile_setup.py totholz_werte` + `speichern` – auch nach jeder Änderung der Tageslänge. Beute: `ash_loot_slice.csv` Zeile `Ash_Deadwood_Stueck`.
**Neues Totholz-Modell:** Modell muss entlang seiner X-Achse liegen (das Skript prüft es); Eintrag in `TOTHOLZ` (`holzteile_setup.py`) und in
`TOTHOLZ` (`setup_foliage_resources.py`), dann `totholz_basis`, `totholz_werte`, `setup_foliage_resources.py holz`, `speichern`.

**Testfläche „Wald“ auf `L_AshTests_V2`** (Hof 4 Rohstoffe): je Baumart und Größe ein fällbarer Baum, eine Reihe
Totholz und Äste, alles mit blauen Schildern. Der Mischwald als Foliage war nur auf der alten Karte. `holzteile_setup.py wald` läuft dort nicht mehr
(das Skript bricht ab), Änderungen direkt auf der Karte.

## 47. Bogen – wo stelle ich was ein? (Bogen-Kapitel, ab 17.10.)

Vorgabe: `docs/archiv/vor-umps/superpowers/specs/2026-10-17-bogen-kapitel-design.md`; Plan `docs/superpowers/plans/2026-10-17-bogen-kapitel.md`.
Bau: `Tools/archiv-altes-ash/add_bogen.mjs` (Logik), `Tools/archiv-altes-ash/bogen_setup.py` (Werte, Kopien, Zeilen, Speichern), Fakten aus der Vorab-Prüfung
`Tools/archiv-altes-ash/bogen_fakten.py`. Prüfungen: `Tools/check_bogen.py` (Teile `kern`, `pfeile`, `bewegung`, …).

**So ist es aufgebaut:** Der Spieler-Bogen läuft über das Bauteil **`Content/Ash/Systems/Combat/AC_AshBogen`** an der Figur
(Bauteil „AshBogen“). Das Easy Survival RPG spannt und schießt für den Spieler nicht mehr: In `BP_AshPlayerCharacter` sitzen zwei Haken –
`TryChargeInteraction` → `AshBogenSpannen` und `FindStanceInteractionsPreset` → `AshBogenOhnePreset` (sonst lief geduckt der alte Bogen).
Die Banditen schießen weiter mit dem alten Bogen (`BP_AshArrowProjectile`). Der Pfeil des Spielers ist **`Content/Ash/Items/Arrow/BP_AshPfeil`**
(ein Kind von `BP_AshArrowProjectile`: Pfeilarten, Stecken, Bruch, richtige Art beim Aufheben bleiben gleich).

**Bedienung (seit 19.10., Essential Bow):** rechte Taste halten = zielen (Stil A, Bogen oben); dabei linke Taste halten = spannen, loslassen = Schuss (unter ¼ Spannung = abbrechen, Pfeil bleibt eingelegt). Linke Taste **ohne** Zielen = Schuss-Kombo aus der Hüfte (Stil C, drei Schüsse in Folge, `AC_AshKampf` Rollen 16–18). **F** = Bogen-Nahkampf-Kette (fünf Schläge, der fünfte ein Rückwärtssalto), **T** = Fackel. Nach dem Ziehen des Bogens zieht die Figur erst einen Pfeil aus dem Köcher (Erstladen), vorher kein Schuss; ohne Pfeile liegt kein Pfeil im Bogen, neue Pfeile werden zuerst geladen.

**Tasten (18.10.):** Alle Bogen-Tasten gelten nur beim Zielen (Mausrad = Pfeilart, R = Schussart, Runde 4). Das ESRPG-Emote-Menü liegt
seit 18.10. auf **F1** statt Q (`Ash/Config/DefaultInput.ini`, Zeile `EmoteMenu`; wirkt nach Editor-Neustart), damit Q frei für die
Mana-Sicht ist. Belegung ändern: Project Settings → Input → Action Mappings → `EmoteMenu`, oder die Zeile in der ini.

| Was | Wo | Hinweis |
|---|---|---|
| Spannzeit, Kraft, Pfeil-Tempo je Bogen | `Tools/ash_tables/ash_boegen.csv` → Claude: `bogen_setup.py werte` | alle drei Bögen 1,0 s / 1,0 / 12000; Schaden kommt aus dem Bogen selbst (`DT_Items` EquipmentAttributes, Holzbogen 25, Hartholzbogen 28, legendär 60). Langbogen 19.10. abends gelöscht (`Tools/archiv-altes-ash/bogen_leiter.py langbogen`) |
| ab wann ein Schuss zählt, Tempo bei wenig Spannung | `Tools/archiv-altes-ash/bogen_setup.py` oben, `MIN_SPANN` 0,25, `TEMPO_MIN` 0,35 | Pfeil-Tempo = Bogen-Tempo × (0,35 + 0,65 × Spannung) |
| dieselben Werte im Editor | `AC_AshBogen` → Class Defaults → Kategorie **Ash|Bogen** | `bogen_setup.py werte` schreibt sie bei jedem Lauf neu |
| Bewegung mit Bogen (gesenkt) | `ABP_AshFigur`: gesenkt aufrecht spielt **`BS_Ash_BowMocap_Patrol`** („Patrouille aktiv“: Stand `Bow_Patrol_Act_Idle01`, Gehen `Bow_Patrol_Act_Walk`, Laufen `Bow_Patrol_Run`), geduckt `BS_Ash_BowMocap_Crouch`; beim Zielen sind die Beine `BS_Ash_BowMocap_Stand` ← `bogen_setup.py mocap` + `patrouille_abp` | S7even 17.10. nachmittags: Bogen tief vor dem Körper statt hochgehalten. Das Paket hat „Patrouille aktiv“ nur vorwärts – deshalb dreht die Figur ohne Zielen in Laufrichtung. Voll aus dem Mocap-Paket, keine Oberkörper-Schicht |
| Tempo mit Bogen (Mocap-Tempo) | `BP_AshPlayerCharacter` → **AshBogenTempoSt / AshBogenTempoCr** (je 0°/45°/90°/135°/180°), **AshBogenTempoPatrouille** (208), **AshBogenSprintTempo**, **AshBogenZielAnteil** (0,72) ← `bogen_setup.py mocap` | gemessen am Fuß-Tempo der Mocap-Läufe (gesenkt `Bow_Patrol_Run` ~208; beim Zielen und geduckt je Richtung: stehend vorwärts ~206, seitwärts ~172, rückwärts ~172 cm/s; geduckt ~192–287; Sprint ~560). Mit Bogen in der Hand stellt `AshBogenDrehen` die Easy-Survival-RPG-Werte RunSpeed/CrouchSpeed/SprintSpeed darauf und beim Weglegen zurück |
| Drehtempo zur Kamera | `BP_AshPlayerCharacter` → **AshBogenDrehTempo** (0 = 540 °/s) | beim Zielen/Spannen und geduckt dreht die Figur zur Kamera; aufrecht ohne Zielen läuft sie in Laufrichtung und bleibt im Stand stehen, wenn du die Kamera drehst (S7even 17.10. nachmittags); Sprint wie ohne Bogen |
| Bogenarm beim Zielen gebeugt | `ABP_AshFigur` → **AshEllbogenRot** ← `ELLBOGEN_GRAD` (20°) in `bogen_setup.py` → Claude: `ellbogen_knoten` | S7even 17.10. nachmittags: Mocap hält den Arm fast gestreckt (~150°, „wirkt künstlich“); beim Zielen/Spannen beugt ein Transform-Knoten vor der Ausgabe den linken Unterarm (jetzt ~128°), weich ein- und ausgeblendet (**AshEllbogenAlpha**). Mehr Beugung = größerer Wert |
| Spann- und Schuss-Animation | `DT_AshAnimations_Player`, Zeilen `Ash_Bogen_Spannen`, `Ash_Bogen_Schuss_St`, `Ash_Bogen_Schuss_Cr` | Kopien ohne ESRPG-Marken (`A_Ash_BowMocap_Draw`, `A_Ash_BowMocap_Shoot`) – die alten Kopien mit Marken hätten einen zweiten ESRPG-Pfeil ausgelöst |
| Pfeil-Bruch, liegen bleiben | `BP_AshPfeil` (erbt von `BP_AshArrowProjectile`) → BreakChanceWorld 0,10 / BreakChanceCharacter 0,25 / StuckLifetime 600 | |

**Runde 2 (Bewegungen mit Bogen):**

| Was | Wo | Hinweis |
|---|---|---|
| Bogen-Schlag (Linksklick ohne Zielen) | `AC_AshKampf` Rollen 11–15 = B1–B5; Werte in `Tools/archiv-altes-ash/kampf_setup.py`: `SCHLAG_RATE_BOGEN` 1,3, `WEITER_AB_BOGEN` 0,40, `ABBRUCH_AB_BOGEN` 0,45, `FAKTOR["B"]` 0,4 (B4/B5 0,8), `AUSDAUER["B"]` 6 (B4/B5 10), `SCHRITT_CM["B"]` 40 → Claude: `kampf_setup.py zeilen marken werte` | Kombo aus fünf Klicks: `Bow_Melee01`, `Bow_Melee02/03_Light`, dann hart `Bow_Melee04/05_Hard` (S7even 17.10. nachmittags); Zeilen heißen `Faust_B1..B5` (Muster des Faustkampfs) |
| Ausweichen mit Bogen | `AC_AshDodge` → **BogenAnims / BogenAnimsCr**; Weg/Zeitfenster `AUSWEICH_WEG` (150/120 cm), `AUSWEICH_FENSTER` in `bogen_setup.py` → `bogen_setup.py ausweichen` | hinten/links/rechts Bogen-Kopien mit eingerechnetem Wurzelweg, vorn normale Rolle |
| Treffer mit Bogen | `BP_AshPlayerCharacter` → **BogenTreffer / BogenTrefferCr** (Reihenfolge vorn, hinten, links, rechts), **BogenTrefferVorn** (Zufalls-Varianten von vorn: `Bow_St_Hit_Ligjt_F`, `Bow_MeleeHit06`, `Bow_MeleeHit08`) → `bogen_setup.py treffer` | Funktion `AshSetHitReaction`; die großen Taumler `Bow_MeleeHit02/03/04/09` (80–125 cm zurück) sind umgerechnet, aber noch nicht eingebaut |
| Tod mit Bogen | `BP_AshPlayerCharacter` → **BogenTod / BogenTodCr**, **AshTodNormal**; Fallrichtung `TOD_FALL` in `bogen_setup.py` | `AshHealthZero` setzt vor dem Tod ESRPGs `DeathDefaultAnim` |
| Drehen auf der Stelle | `AC_AshKampf` → **BogenDrehZeilen / BogenDrehLaenge**, Grenze **DrehAb** (60°, gilt auch für die Faust) → `bogen_setup.py drehen` | mit Bogen seit 17.10. nachmittags keine Dreh-Schritte mehr (gesenkt dreht die Figur nicht zur Kamera, beim Zielen folgt sie direkt); die Zeilen bleiben unbenutzt stehen |
| Leerlauf-Varianten | `AC_AshBogen` → **LeerlaufZeilen** / **LeerlaufZeilenCr**, **LeerlaufVon/Bis** (8/12 s) ← `bogen_setup.py mocap` | ganzer Körper: stehend `Bow_Patrol_Act_Idle02..05`, geduckt `Bow_Cr_Idle02..04` (Kanal StateSlot); Loslaufen oder Zielen beendet sie sofort |
| Sprung | `AC_AshBogen` → **SprungZeilen / LandeZeilen**, Funktion `BgSprung` ← `bogen_setup.py mocap` | Mocap-Sprung `Bow_St_Jump_Idle/Walk/Run` (Kopien ohne Wurzelweg) ab dem Absprung-Bild, auf die Flugzeit gedehnt, bei der Landung Abfedern; von einer Kante fallen: Flugpose bis zur Landung |

**Runde 3 (Gefühl, Treffer, Zeitlupe):**

| Was | Wo | Hinweis |
|---|---|---|
| starker Schuss | `AC_AshBogen` → **StarkAb** (0,9) ← `STARK_AB` in `bogen_setup.py` | ab 90 % Spannung `Bow_*_Shoot_Hard`, sonst leichter Schuss |
| Kamera-Ruck beim Loslassen | `AC_AshBogen` → **RuckLeicht / RuckStark** (0,3 / 0,7) | Stärke für `BP_AshTrefferStoss` (Faust leicht = 1,0) |
| Zittern beim langen Halten | `AC_AshBogen` → **ZitternAb / ZitternEnde** (4 / 8 s), **ZitternGrad** (1,2°) | ab 4 s voll gespannt pendelt die Zielrichtung, nach 8 s lässt die Figur ab (kein Pfeil weg) |
| Bogen-Töne (Einlegen, Sehne, Schuss, Nachschwingen) | Marken-Spur **AshTon** in den Spann-/Schuss-Animationen ← `TOENE` in `bogen_setup.py` → `bogen_setup.py toene` | Abbruch-Ton in `BgStoppOptik` |
| Treffer-Ton und -Effekt je Fläche, Abprallen | `Tools/ash_tables/ash_pfeil_treffer.csv` (Spalten `flaeche,ton,effekt,steckt`) → `bogen_setup.py werte` | `steckt = nein` (Stein, Metall): Pfeil prallt ab und liegt aufhebbar am Boden. Einkaufsliste: `docs/analysis/2026-10-17-bogen-toene.md` |
| Pfeil steckt in Figuren | `BP_AshPfeilSteckt` (Pfeil am nächsten Knochen), **SteckMax** am `BP_AshPfeil` (8) ← `STECKT_MAX` | mehr als 8: ein älterer fällt heraus (nie der neue). Gebrochen wird nur beim Aufprall (**BreakChanceCharacter** des Pfeils, 25 %); Tod: alle steckenden in den Beutesack bzw. Wolf-Kadaver, ohne Behälter nach 5 s auf den Boden |
| Wucht | `AC_AshBogen.BgSchiessen` setzt den Schadens-Faktor: halb 1,0 / stark 1,01 → `BP_AshPlayerCharacter` **AshRueckstossLeicht** (20 cm) bzw. **AshRueckstoss** (40 cm) + **AshTaumeln** (0,6 s) | gleicher Weg wie beim Faustkampf |
| Kopftreffer | Gegner → **CriticalBoneNames** (`head`), `BP_AshPfeil` → **CriticalDamageMultiplier** (2,0) | aus dem Easy Survival RPG, mit Kopftreffer-Meldung |
| Zeitlupe (allein) / Fokus (Koop) | `AC_AshBogen` → **ZeitlupeDauer / ZeitlupeFaktor / ZeitlupeAbkling** (1,5 s / 0,4 / 6 s) ← `ZEITLUPE_*` in `bogen_setup.py` | allein: globale Zeit 40 % beim vollen Spannen; mit Mitspieler nur beim Schützen Ton gedämpft (`Content/Ash/Systems/Combat/SoundMix_AshFokus`, `FOKUS_LEISER` → `bogen_setup.py fokus`) und kein Zittern |
| Bogen biegt sich | Skelett-Bögen `SK_AshBow_Wood` (`Content/Ash/Items`), `SK_AshBow_Hunter/Legend` (im Ordner des Bogens), gemeinsames Skelett `SKEL_AshBogen`; Biege-Animation `Content/Ash/Items/ABP_AshBogenBiegen` → **ArmGrad1 / ArmGrad2** (−9° / −6°, je Wurfarm-Knochen) ← `ARM_GRAD` in `bogen_setup.py` | beim Spannen biegen die Wurfarme, die Sehne geht an die rechte Hand. Neuen Bogen biegsam machen: `bogen_setup.py bogen_export` → Blender `Tools/blender/bogen_rig.py` → `bogen_import neu` → `biegen_knoten` → `bogen_einbau` |
| alte Bogen-Modelle | im Gegenstands-BP: **AshMesh** (statisch) und das Easy-Survival-RPG-Modell `SK_Bow` | beide versteckt `ABP_AshBogenBiegen` im Spiel (S7even 17.10.: „zwei Bögen“, „Farbe stimmt nicht“: der alte Bogen stand als schwarzer Umriss im Bild). AshMesh bleibt im BP, die Rücken-Halterung liest es |
| Köcher am Rücken | `BP_AshPlayerCharacter` → Bauteile **AshKoecher** (Quixel-Lederköcher `Vendor/Quixel_Quiver_Leather_01/.../SM_xjsjdis_tier_1`) + **AshKoecherPfeile**; Sockel **AshHalter_Ruecken_Koecher** am Körper `SKM_MH_Ash_M_BodyMesh` (Knochen spine_03) | S7even 17.10. nachmittags: auf den Rücken, Quixel statt des groben Archery-Köchers. Sichtbar, solange ein Bogen in der Schnellleiste liegt; zeigt so viele Pfeile der gewählten Art wie da sind, höchstens 12. Lage ausrichten: Skelett-Editor des Körpers → Sockel `AshHalter_Ruecken_Koecher` → Rechtsklick **Add Preview Asset** → `SM_xjsjdis_tier_1` → verschieben/drehen → speichern |
| Pfeile im Köcher | `AC_AshBogen` → **KoecherLagen** (12 Plätze), **PfeilModelle** (Modell je Pfeilart, aus `DT_Items` Spalte StaticMeshes „Drop“) ← `bogen_setup.py koecher` (`KOECHER_RING` 2,5 cm, `KOECHER_HOEHE` 46,5 cm, `KOECHER_MITTE`) | neue Pfeilart: Zeile in `ash_boegen.csv`, dann `werte` und `koecher` laufen lassen |
| Bogen-Rezepte mit Pflanzenschnur | `Tools/ash_tables/ash_recipes_slice.csv` Zeile `Ash_Recipe_HunterBow_Pflanzenschnur` → Claude: `apply_recipes.py`, Freischaltung `build_recipe_info.py` / `ash_recipe_info.csv` → `setup_crafting.py` | S7even 17.10.: Hartholzbogen zusätzlich aus Pflanzenschnur statt Sehnen (gleiche Mengen, Holz Stufe 2 bzw. 3). Die Stufen „gut“/„meisterhaft“ brauchen weiter Sehnen |

**Animationen:** alle aus `Vendor/Bow_MocapAnimPack`, umgerechnet nach `Content/Ash/Characters/Animations/Bewegung/MH/Bogen/*_MH`
(Übersicht `docs/reference/bogen-dateien.md`).

**Runde 4 – Archer-Bewegung (18.10., Entwurf `docs/superpowers/specs/2026-10-18-bogen-archer-bewegung-design.md`, Plan `docs/superpowers/plans/2026-10-18-bogen-archer-bewegung.md`):**
Alles mit dem Bogen kommt jetzt aus **Archer Animset Pro** (umgerechnet nach `Content/Ash/Characters/Animations/Bewegung/MH/Archer/*_MH`,
Umrechner `RTG_Archer_To_MH`). Überholt sind damit oben: Bewegung gesenkt („Patrouille aktiv“), Drehen in Laufrichtung, Ausweichen,
Treffer, Tod, Leerlauf, Spann- und Schuss-Animation, Ziehen/Wegstecken. Sprint (`Bow_Sprint`), Bogen-Schlag-Kombo und der Sprung bleiben Mocap.

| Was | Wo | Hinweis |
|---|---|---|
| Laufen/Gehen mit Bogen, alle Richtungen | `ABP_AshFigur` spielt **`BS_Ash_BowMove_Stand`** (ohne Zielen), **`BS_Ash_BowMove_Stand_Aim`** (zielend), **`BS_Ash_BowMove_Crouch` / `BS_Ash_BowMove_Crouch_Aim`** (geduckt) ← `bogen_setup.py archer_misch` | Proben = Fuß-Tempo je Richtung; **Raster-Interpolation aus** und obere Reihe bei 600 (`OBEN`) – sonst mischte UE seitwärts die Schräg-Animationen in Gegenphase dazu und die Füße rutschten |
| Tempo je Richtung | `BP_AshPlayerCharacter` → **AshBogenTempoSt / AshBogenTempoCr** (seit 18.10. morgens = normales Tempo: RunSpeed 515 in jede Richtung, geduckt CrouchSpeed 232), **AshBogenSprintTempo** (= SprintSpeed 721), **AshBogenZielAnteil** (0,72) ← `bogen_setup.py archer_tempo` | S7even: „so schnell wie die normalen Bewegungen“. Die Füße passen über die obere Probenreihe (600, schneller abgespielt); die Sprint-Animation in `ABP_AshFigur` spielt mit SprintSpeed / Fuß-Tempo (1,29). Danach immer `archer_startstopp` neu (Stopp-Einstieg hängt am Tempo) |
| Blickrichtung (Oberkörper folgt der Kamera) | `ABP_AshFigur` → Zielversätze **`AO_Ash_BowMove_Stand/StZiel/Cr/CrZiel`** (9 LookAt-Posen ±45°, additiv zu LookAt_C) | ohne Zielen über `add_bogen.mjs abp` Teil 5; Kopf zusätzlich über den Blick-Knoten |
| immer zur Kamera, Dreh-Schritte im Stand | `AshBogenDrehen` (in Bewegung und beim Zielen direkt zur Kamera), im Stand `AC_AshKampf` → **DrehAb** (60°), **BogenDrehZeilen** (8: `Bow_Rotate_90/180_L/R`, geduckt `Bow_Crouch_Turn_*`) ← `bogen_setup.py archer_drehen` | darunter folgt nur der Oberkörper |
| Anlaufen / Abstoppen | `AC_AshBogen` → **AnlaufAn / StoppAn** (an/aus), **AnlaufDauer** (0,45 s), **AnlaufZeilen** (16) / **StoppZeilen** (32), **StoppLaenge** ← `bogen_setup.py archer_startstopp` (`ANLAUF_TEMPO` 1,5 bzw. geduckt 1,0) | Root-Motion-Montagen im Kanal StateSlot; Stopp startet am Bild mit Lauf-Tempo (kein Ruck), Fuß nach Fußhöhe; neue Eingabe, fremde Montage oder Zielen/Ducken brechen ab |
| Leerlauf | `AC_AshBogen` → **LeerlaufZeilen** = `Ash_Bogen_Archer_Leerlauf` (`Bow_InPlace_Idle_02`, „B2“) | geduckt keine Variante |
| Zielen anheben / absenken | `AC_AshBogen` → **ZielAnSt / ZielAnCr / ZielAus** (`Idle_2_Aim_Fast`, geduckt `Crouch_Idle_2_Aim_Fast`, `Aim_2_Idle`) ← `bogen_setup.py archer_zielen`, Logik `BgZielWechsel` | Kanal UpperBody (Beine laufen weiter); nicht während einer fremden Montage (Treffer, Ausweichen) |
| Spannen / gespannt halten | `AC_AshBogen` → **SpannZeile** = `Ash_Bogen_Archer_Spannen` (Original `Bow_InPlace_Aim_Pull`, Tempo 1,5 = voll nach 1 s), **HaltZeile** = `Ash_Bogen_Archer_Halten` (dasselbe Original ab **HALTEN_AB** 1,45 s mit **HALTEN_TEMPO** 0,005 = ~10 s Endstand), Wechsel nach 0,6 s in `BgHalten` | keine Kopie mit neu geschriebenen Knochen mehr (die stauchte den Unterarm auf 72 %, 18.10. morgens) |
| Schuss | `AC_AshBogen` → **SchussZeileSt/Cr**, **SchussHartSt/Cr** (`Shoot_2_Aim`, stark `Shoot_2_Aim_02`, geduckt `Crouch_Shoot_2_Aim(_02)`) | Zeile startet am gemessenen Loslass-Moment (0,50 / 0,63 / 0,57 / 0,67 s); Schuss-Ton dort (Spur AshTon) |
| Ausweichen | `AC_AshDodge` → **BogenAnims** (16 Plätze: Wahl 0–7, +8 beim Zielen) ← `bogen_setup.py archer_ausweichen`; geduckt weiter **BogenAnimsCr** (Mocap) | echter Archer-Weg: vorn ~1,6 m, rechts ~1 m, hinten/links ~0,7 m |
| Treffer / Tod | `BP_AshPlayerCharacter` → **BogenTreffer / BogenTrefferCr / BogenTod / BogenTodCr** (8 Plätze: Richtung 0 vorn, 1 hinten, 2 links, 3 rechts, +4 beim Zielen), **BogenTrefferVorn** (3 Varianten) ← `bogen_setup.py archer_treffer_tod` | Treffer auf der Stelle (Rückstoß macht das Spiel); Tod nach Fallrichtung (vorn getroffen → fällt nach hinten) |
| von einer Kante fallen | `AC_AshBogen` → **SprungZeilen / LandeZeilen** Platz 3 = `Ash_Bogen_Archer_Fallen` (`Bow_Falling_Loop_Ash`, ohne Root Motion) / `Ash_Bogen_Archer_Landung` (`Bow_Landing`) ← `bogen_setup.py archer_fallen` | Plätze 0–2 (Sprung) bleiben Mocap |
| Bogen-Schlag im Laufen (nur Oberkörper) | `AC_AshKampf` → **ZeilenOben** Plätze 11–15 = `Faust_B1_Oben` … `Faust_B5_Oben` (Kopien `Bow_Melee0*_MH_Oben`, Wurzel gesperrt, Kanal UpperBody) ← `kampf_setup.py` **OBEN_BOGEN**, Teil `einstieg`; ab **ObenTempo** (150 cm/s) | Beine laufen weiter; nach `marken` die *_Oben-Kopien neu anlegen |
| Zielkamera mit Bogen (rechte Taste) | `EasySurvivalRPG/Blueprints/DataTables/DT_StanceCameraSettings` → Zeile **Player_Bow** → **AimingCameraSettings**: CameraOffset (X vor, Y rechts, Z hoch; seit 18.10. 0/40/15), **CameraLength** (Abstand, seit 18.10. 110 statt 75), **CameraLag** (Nachlauf, 30), Min/MaxPitch; ohne Zielen **CameraSettings** (0/30/55, 330, 8) | wirkt beim nächsten Play-Start; danach Claude Bescheid geben – `bewegung_setup.py kamera_haltungen` baut die Zeilen sonst aus der alten Sicherung neu |
| Bogen in der Hand (Griff) | **je Bogen ein eigener Sockel** am Knochen `hand_l` (Körper `SKM_MH_Ash_M_BodyMesh`): `AshGrip_Bow_Hunter` (Hartholzbogen – Zeilen-, Asset- und Sockel-Namen bleiben englisch Hunter), `_Wood` (Holzbogen), `_Legend` (legendärer Bogen). Der Sockel trägt die ganze Lage, die Bogen-BPs haben keinen Versatz (AshMesh/AshBogenSK auf 0); `DT_UsableItems` → SocketName je Bogen-Zeile ← `Tools/bogen_griff.py je_bogen` (18.10. abends, vorher ein gemeinsamer Sockel: „passt der vorherige nicht mehr“) | **Einstellen in der Animations-Übersicht**: `A_Ash_BowMove_IP_Aim_Pull` (1,45 s) oder `A_Ash_BowMove_IP_Idle_Aim_01` öffnen, den Bogen an **seinen** Sockel hängen (*Add Preview Asset*: `SK_AshBow_Hunter` / `_Wood` / `_Long` / `_Legend`), nur diesen Sockel mit **W**/**E** ausrichten, Strg+S – die anderen Bögen bleiben unberührt. Danach Claude: `check_bogen.py zuglinie_ausrichten` dreht jeden Hand-Sockel minimal um den Griffpunkt, bis die Linie Griff → Ruhelage der Sehne durch `AshString_R` läuft (18.10.: Hartholzbogen 7,9°, Grund-/legendärer Bogen ~4°), dann `sehne_alle` (Finger seitlich 0,0 cm). Der Grundbogen ist im Spiel auf 0,8 verkleinert, die Vorschau zeigt ihn größer. Im Spiel prüfen: `py G:/Game/Tools/bogen_vorschau.py zielen` |
| Bogen am Rücken | **je Bogen ein eigener Sockel** unter `spine_03`: `AshHalter_Ruecken_Bow_Hunter` / `_Wood` / `_Legend` ← `Tools/bogen_griff.py je_bogen`; die Halterung sucht `AshHalter_Ruecken_` + `LageName` (`Bow_Hunter` …), der Maßstab kommt aus `AC_AshHolster` → **LageXF** (Grundbogen 0,8) | Einstellen: `A_Jess_Idle_MH` öffnen, `SM_AshHunterBow` / `SM_xiwkeab_tier_1` / `SM_AshLongbow` / `SM_AshLegendBow` an den passenden Sockel hängen, ausrichten, Strg+S |
| Sehne und rechte Hand (Spannen) | Sockel **`AshString_R`** (seit 19.10. abends am Mittelfinger-Knochen `middle_02_r`, zwischen Zeige- und Mittelfinger, ← `bogen_griff.py finger`; vorher fest an `hand_r`, in der Essential-Haltung 11,5 cm daneben) (Körper `SKM_MH_Ash_M_BodyMesh`) = wo die Finger die Sehne halten und das Pfeilende sitzt. Der Knochen `sehne` des Skelett-Bogens geht dorthin, die Wurfarme biegen sich nach dem Zugweg: Abstand Finger – Ruhelage (Sockel `StringRest` an jedem `SK_AshBow_*`) ÷ **Zugweg je Bogen** = Abstand der Sockel `StringRest` → **`StringFull`** am Skelett-Bogen (18.10.: Hartholz 70,9 / Grund 72,9 / Legende 73,3 cm; Langbogen 19.10. gelöscht ← `bogen_griff.py zugweg Hunter=… Wood=…`, Werte aus `check_bogen.py sehne_alle`; ohne StringFull gilt **ZugLaenge** in `ABP_AshBogenBiegen` → Class Defaults → **Ash › Bogen**); wie stark je Glied: **ArmGrad1/ArmGrad2** ← `Tools/bogen_griff.py sehne` (`--neu` misst den Sockel neu, `--zug=<cm>` trägt die Zuglänge ein). `ABP_AshBogenBiegen` läuft zusätzlich als **Post Process Anim Blueprint** der vier Skelett-Bögen, deshalb auch in der Vorschau. Im Spiel folgt die Sehne beim Spannen (Zustand 3/4); in der Vorschau, sobald die Finger auf der Zuglinie liegen (seitlich unter 20 cm) | **Einstellen in der Animations-Übersicht**: `A_Ash_BowMove_IP_Aim_Pull` öffnen, Zeitleiste auf ~1,45 s (volle Spannung). Im Skeleton Tree `AshGrip_Bow_Hunter` → Rechtsklick → *Add Preview Asset* → **`SK_AshBow_Hunter`** (das Skelett-Modell, nicht `SM_…` – nur das biegt sich). Die Sehne springt an die rechten Finger, die Arme biegen sich. **Linke Hand / Bogenlage**: den Hand-Sockel des Bogens (`AshGrip_Bow_Hunter` …) drehen und verschieben, bis die Sehne gerade nach hinten zur rechten Hand läuft (nicht schräg zur Seite). **Rechte Hand**: `AshString_R` an die Stelle zwischen Zeige- und Mittelfinger schieben – einer für alle Bögen, nur mit dem Hartholzbogen einstellen; passt die Sehne bei einem anderen Bogen nicht, dessen Hand-Sockel verschieben. Strg+S. Danach Claude Bescheid geben: `check_bogen.py zuglinie_ausrichten` (Bögen auf die Zuglinie), `sehne_alle` (Zugwege messen), `bogen_griff.py zugweg …`, `sehne_zug` (alle vier über den Zug gleich). Im Spiel prüfen: `py G:/Game/Tools/bogen_vorschau.py spannen`. In Lauf-Animationen hält die Hand den Pfeil ~9 cm hinter der Sehne – die Vorschau zieht die Sehne dorthin, im Spiel bleibt sie dort noch in Ruhe |
| Rechter Unterarm beim Zielen (Drall) | `ABP_AshFigur` → Class Defaults → **Ash › Bogen** → **AshDrallArmRot** (Roll = −Grad) und **AshDrallHandRot** (Roll = +Grad), beide gleiche Zahl mit umgekehrtem Vorzeichen; Standard 60 ← `bogen_setup.py` **DRALL_GRAD**, Teil `drall_knoten` (Knoten: `add_bogen.mjs drall`) | die Archer-Animation dreht den rechten Unterarm beim Zielen ~161° um die eigene Achse – beim MetaHuman steht der Ellbogen dann spitz ab; der Knopf nimmt einen Teil davon zurück und gibt ihn der Hand (Hand bleibt gleich). Nach dem Ändern Kompilieren, Speichern, Play neu |
| Bogen-Schläge ohne Zielhaltung (Anfang/Ende) | `kampf_setup.py` **EINSTIEG** (Start je Schlag, Animations-s), **ZIEL_ENDE** (dort kommt die Zughand zurück zum Gesicht), **AUSBLEND_VOR** 0,2 s → Zeilen-Feld BlendOutTriggerTime und Kombo-Fenster WeiterBis; Kombo B1 `Bow_Melee01`, B2 `Bow_Melee02_Light`, B3 `Bow_Melee04_Light`, B4/B5 `Bow_Melee04/05_Hard` | Teil `einstieg`; Prüfung `schlag_kombo_ziel` |
| Bogen-Schlag (Linksklick ohne Zielen), erster Schlag | `DT_AshAnimations_Player` → Zeile `Faust_B1`, Feld **InTimeToStartMontageAt** (0,27 s) + Fenster in `AC_AshKampf` ← `kampf_setup.py` **EINSTIEG**, Teil `einstieg` | die Mocap-Schläge beginnen in der Zielhaltung; ab 0,27 s hat die Zughand das Gesicht verlassen. Nicht `werte` dafür laufen lassen (schreibt Wurzel-Spuren und Figur neu) |
| Weichen-Zeiten (Zielen, Sprint, Ducken) | `ABP_AshFigur` → die fünf Bogen-Weichen, **Pin** BlendTime_0/1 = 0,35 s ← `add_bogen.mjs weichen`; Takt-Gruppe **AshBogenBeine** (Archer-Lauf-Sätze + Bow_Sprint) ← `bogen_setup.py archer_weichen` | die Knoten-Eigenschaft blend_time wirkt nicht, nur der Pin-Wert |
| Einblenden der Bogen-Montagen | `bogen_setup.py`: **ZIEL_EIN** 0,15 (Heben), **ZIEL_AUS_EIN** 0,05 (Senken, Archer; Essential-Zeilen `Ash_Bogen_Ess_ZielAus_*` und `Ash_Bogen_Ess_Ziel_*` seit 19.10. spät 0,25 – nach dem Nachladen sprang die Hand sonst; ändern: `bogen_leiter.py zeilen_ein <Zeile>=<s>`), **SCHUSS_EIN** 0,12, **DREH_EIN** 0,15, **AUSWEICHEN_EIN** 0,15; `kampf_setup.py` **BOGEN_EIN** 0,2 (Schläge, Teil `einstieg`) | Heben/Senken spielt nur ohne Laufeingabe (`BgZielWechsel`) |
| Ausweichen mit Bogen – Dauer | `AC_AshDodge` → **BogenSekunden** 0,8, **BogenAusblend** 0,25 ← `bogen_setup.py archer_ausweichen` (**AUSWEICHEN_DAUER/_AUS**) | Weg zu 99 % nach ~0,8 s; schräg ohne Drehung |
| Bogen gerade trotz gebeugtem Bogenarm | `ABP_AshFigur` → **AshEllbogenGegenRot** (Umkehrung von AshEllbogenRot) am Transform-Knoten `hand_l` direkt hinter dem Ellbogen-Knoten (Elternraum, additiv, Anteil AshEllbogenAlpha) ← `add_bogen.mjs ellbogen_gegen` + `bogen_setup.py ellbogen_gegen_knoten`; ohne ihn drehte die 20°-Beugung den Bogen mit, der Anker lag gespannt 21 cm neben der Zuglinie | nach jeder Änderung an ELLBOGEN_GRAD/ELLBOGEN_ACHSE (`ellbogen_knoten`) auch `ellbogen_gegen_knoten` laufen lassen |
| Rechte Hand beim Zielen an der Sehne | `AC_AshBogen` → Class Defaults → **Ash › Bogen** → **SehneHand** (1 = Finger an der Ruhelage der Sehne, 0,5 = halber Weg, 0 = wie die Archer-Animation, die beim Zielen schon voll gezogen ist); Two Bone IK „Sehne“ (hand_r, ganz hinten im AnimGraph von `ABP_AshFigur`, Ziel `AshSehneZiel`, Stärke `AshSehneAlpha`) ← `add_bogen.mjs sehne_hand`, Knoten-Einstellungen `bewegung_setup.py halter_ik`; beim Spannen führt der Griff die Finger auf der Zuglinie von `StringRest` Richtung `StringFull` (Pfeil bleibt gerade), gespannt bis **SehneVoll** × Zugweg (0,927 = Anker der Animation, Messung `check_bogen.py zuglinie_spiel`); Arm darf sich dafür bis 15 % strecken ← `bogen_setup.py sehne_ik_knoten` (**SEHNE_STRECK**) (S7even 19.10.) | wirkt beim nächsten Play-Start; Prüfung `check_bogen.py sehne_hand` (zielen: Finger unter 3 cm an der Sehne; ziehen: unter 2 cm neben der Linie, Pfeil unter 2°) |
| Pfeil auf dem Bogen (eingelegt) | Modell der gewählten Pfeilart aus `AC_AshBogen` → **PfeilModelle**/**KoecherArt** (wie im Köcher), gesetzt in `BP_AshPlayerCharacter.AshBogenPfeil` (jedes Bild; seit 19.10. abends: Pfeilende **PfeilKerbe** cm hinter dem Finger-Sockel `AshString_R` (0 = genau auf der Sehne), Achse durch den **Auflage-Sockel `AshArrowRest_L`** am Zeigefinger der Bogenhand (`index_01_l`, ← `bogen_griff.py auflage`; Start 2 cm über der Mitte der Zeigefinger-Gelenke) und je Bogen **PfeilSeite** cm nach rechts neben das Holz (`Tools/ash_tables/ash_boegen.csv` Spalte `pfeil_seite`, 2/3/6 cm ← `bogen_setup.py werte`); Pfeilende an der Sehne des Skelett-Bogens (Sockel `sehne`, auch gesenkt eingelegt), Länge in der Hand × **PfeilDehnung** (1,2 = 104 cm, damit die Spitze gespannt ~17 cm über die Auflage ragt; Köcher und Flug-Pfeil bleiben 87 cm). **Selbst einstellen:** Körper-Modell `SKM_MH_Ash_M_BodyMesh` öffnen, Sockel `AshArrowRest_L` (Pfeilauflage, Spitze) und `AshString_R` (Sehne/Pfeilende) mit *Add Preview Asset* `SM_AshArrow_Wood` verschieben – nur die Lage zählt, die Drehung nicht; `PfeilKerbe`/`PfeilDehnung` in `AC_AshBogen` → Class Defaults → Ash › Bogen. Prüfungen `check_bogen.py pfeil_mass`, `rest_mass`, `finger_mass`); Grundmodell im Bauteil *Arrow* der vier Bogen-BPs `SM_AshArrow_Wood` ← `bewegung_abp.mjs bogen_pfeil` (19.10.) | Pfeil-Modelle müssen auf X liegen, 87 cm, Drehpunkt in der Mitte (Ash-Pfeile); der ESRPG-Pfeil `SM_Arrow` liegt auf Y und steht sonst quer. Prüfung `check_bogen.py pfeil_lage` |
| Rote Flugspur des Pfeils (Test, 21.10.) | `Content/Ash/Items/Arrow/BP_AshPfeil` → Class Defaults → **Ash › Pfeil** → **Spur** (an: jeder Pfeil zeichnet 20 s eine rote Linie seines Flugs per DrawDebugLine; vor einem Build abhaken). |
| Abschuss: Ausgleich der Schwerkraft (21.10., **aus**) | `AC_AshBogen` → Class Defaults → **Ash › Bogen** → **PfeilFlachBis** (cm). 0 = aus (S7even 21.10. spät: „der Pfeil soll normal fliegen, bei weiten Zielen höher zielen“ – auf 15 m kommt er ~25 cm unter dem Zielpunkt an). Wert > 0: bis zu dieser Entfernung hebt `BgPfeilAbschuss` die Richtung per SuggestProjectileVelocity so an, dass der Pfeil genau im Zielpunkt ankommt, dahinter sinkt er. Prüfung `check_bogen.py treffer_kopf`/`treffer_mitte`; Skripte `add_bogen.mjs ballistik`/`schwerkraft`. |
| Pfeil sinkt früher/später (21.10.) | `AC_AshBogen` → Class Defaults → **Ash › Bogen** → **PfeilSchwerkraft** (Vielfaches von 980 cm/s², 1,0 = normal; größer = sinkt früher). Der Pfeil bekommt den Wert beim Abschuss als ProjectileGravityScale; ist PfeilFlachBis > 0, rechnet der Ausgleich damit. Skript `add_bogen.mjs schwerkraft`. |
| Pfeilweite / Pfeiltempo (je Bogen, 21.10.) | **Im Editor selbst:** `Content/Ash/Systems/Combat/AC_AshBogen` öffnen → Class Defaults → Kategorie **Ash › Bogen** → **BogenTempo** (drei Werte in der Reihenfolge Holz, Hartholz, Legende; cm/s bei voll gespanntem Bogen, seit 21.10. abends 7000 („droppt zu früh“ bei 5500); Hüftschuss-Kombo = Wert × (0,35 + 0,65 × 0,6); mehr = weiter und flacher), speichern, Play neu starten. Endwerte Claude sagen, sonst setzt `bogen_setup.py werte` sie aus `Tools/ash_tables/ash_boegen.csv` Spalte **pfeil_tempo** zurück. Daneben **BogenKraft** (Schaden-Faktor) und **BogenSpannzeit** aus derselben Tabelle. |
| Pfeil seitlich neben dem Holz (je Bogen) | **Im Editor selbst:** `Content/Ash/Systems/Combat/AC_AshBogen` öffnen → Class Defaults → Kategorie **Ash › Bogen** → **PfeilSeite** (drei Werte in der Reihenfolge Holz, Hartholz, Legende; cm nach rechts in Blickrichtung, größer = weiter rechts vom Holz), speichern, Play neu starten; Claude die Endwerte sagen, damit sie in die Tabelle kommen (sonst setzt `bogen_setup.py werte` sie zurück). Tabelle: `Tools/ash_tables/ash_boegen.csv` Spalte **pfeil_seite** (cm nach rechts in Blickrichtung ab dem Auflage-Sockel; +1 = Achse ~1 cm weiter rechts vom Holz; seit 20.10. Holz 7,5 / Hartholz 3 / Legende 8,5, Achse dann ~2 / 2,5 / 5,5 cm neben der Bogenmitte, Kontrolle `check_bogen.py pfeil_mass <Bogen>`; alt: halbe Bogendicke + halber Pfeil; Holz 2 / Hartholz 3 / Legende 6) → `bogen_setup.py werte` → `AC_AshBogen` → **PfeilSeite** (Liste je Bogen-Index); Spalte **klasse** → **BogenKlassen** (Klassenname des Gegenstands in der Hand, damit `BgBogenIndex` den Bogen schon beim Zielen kennt) | S7even 19.10. abends: „Pfeilspitze bei Legend/Hartholz passt nicht“ – die Achse lief bei allen Bögen mitten durchs Holz (`check_bogen.py pfeil_mass <Bogen>` misst Achse gegen Bogen-Längsachse und gegen PfeilSeite, Bilder `Bild_Pfeil_<Bogen>_*`); `AshBogenPfeil` schiebt die Achse um PfeilSeite nach links (−Y der Blickdrehung Finger → Auflage). Liegt der Pfeil auf der falschen Seite: Vorzeichen in `bewegung_abp.mjs bogen_pfeil` (`(* -1.0 seite)`) |
| Bogen-Leiter: Stufe, Beruf, Zutaten je Bogen | Freischaltung: `Tools/archiv-altes-ash/build_recipe_info.py` Abschnitt ONE (`Weapon_Bow` Start, `Ash_Recipe_HunterBow` Stufe 2 / Holz 2) → `python Tools/archiv-altes-ash/build_recipe_info.py` → Claude: `apply_crafting_lists.py` (Start-Listen) + `setup_crafting.py` (Berufe); Zutaten: `Tools/ash_tables/ash_recipes_slice.csv` (Weapon_Bow 1 Weichholz + 1 Pflanzenschnur, HunterBow 2 Hartholz + 1 Sehne) → `bogen_leiter.py rezepte` (schreibt auch gut ×1,5 / meisterhaft ×2) | S7even 19.10. abends: Holzbogen von Anfang an, Hartholzbogen Stufe 2; legendärer Bogen Tier 3 mit besonderen Materialien, noch ohne Rezept |
| Nachladen nach dem Schuss (Zeiten) | `AC_AshBogen` → **NachladenAb** (0,6 s nach dem Schuss startet Reload_Back), **NachladenPfeilAb** (0,5 s später Pfeil wieder da), **NachladenDauer** (0,8 s: dann Ziel-Schleife bzw. Senken) ← `bogen_setup.py essential_werte` | NachladenAb + NachladenDauer muss ≤ 0,6 + 0,8 (Clip-Ende minus Ausblendung) bleiben, sonst zeigt der Oberkörper 0,1–0,2 s die Grundhaltung und kippt (S7even 19.10. spät, Video). Prüfung `check_bogen.py nachladen_diag`. Beim Nachladen ist der Zielversatz aus (**AshBogenNachladen** im ABP) |
| Pfeil ziehen nach dem Bogen-Ziehen | `AC_AshBogen` → **ErstladenAb** (1,6 s nach dem Bogen-in-die-Hand, = Länge des Zieh-Clips Equip_Quick; der Zieh-Clip ist keine Montage, darum feste Zeit) ← `bogen_setup.py essential_werte`; Logik in `BgTick` (`add_bogen.mjs erstladen`): **LadenNoetig** beim Bogen-in-die-Hand, dann Nachlade-Clip (Zeiten wie nach dem Schuss), vorher kein Pfeil, kein Spannen, keine Schuss-Kombo | S7even 19.10. spät. Abschalten: Schritt `erstladen` nicht mehr laufen lassen bzw. `schusskombo` neu (schreibt BgTick/BgPfeilRuhe/BgEingabe ohne LadenNoetig). Prüfung `check_bogen.py erstladen` |
| Bogen dicker/dünner | `Tools/blender/bogen_dicker.py <ein.fbx> <aus.fbx> <Faktor>` (Querschnitt um die Mitte des Körpers, Spitzen und Sehne bleiben) → festes Modell neu einspielen (Material behalten), `bogen_rig.py` → `bogen_setup.py bogen_import neu <Bogen>` → `bogen_griff.py sehne`, `check_bogen.py sehne_alle` | 19.10.: legendärer Bogen 1,25 (7,0 → 8,7 cm dick) |
| Ziehen / Wegstecken | `AC_AshHolster` → **ZiehAnims** Plätze 8–11 = `Bow_InPlace_Equip_Quick` / `Unequip_Quick` ← `ZIEH_ANIMS` in `bewegung_setup.py` → `halterung_daten`, `zieh_marken` | Griff-Moment aus der höchsten Stellung der linken Hand. **Seit 18.10. als Marke sichtbar und verschiebbar:** Spur `Bogen_Ruecken_aus_Hand_an` in `A_Ash_BowMove_IP_Equip_Quick`, `Bogen_Hand_aus_Ruecken_an` in `A_Ash_BowMove_IP_Unequip_Quick` – Raute auf das Bild ziehen, wo die Hand den Griff fasst, Strg+S, dann Claude: `bogen_griff.py wechsel` überträgt die Zeit nach `AC_AshHolster` → **ZiehGriff** (Plätze 8–11) |
| Zieh-Montage einblenden (Arm-Sprung beim ersten Ausrüsten) | `AC_AshHolster` → **ZiehEin** (0 = sofort; 20.10., Befund 2: die Grundhaltung unter der Montage springt im ersten Bild, die Montage deckt es nur bei 0 ab) ← `add_holster.mjs zieh_ein` | Zuckt es wieder: 0,05 probieren und `check_bogen.py erstladen_diag` |
| Erstladen aus der gesenkten Haltung | `AC_AshBogen` → **NachladenHipSt/Cr** = `Ash_Bogen_Ess_NachladenHip_St/Cr` (Paket Reload_Hip, Kopien `A_Ash_Bow_Reload_Hip[_Crouch]`), Merker **LadenHip**; aus dem Zielen weiter **NachladenSt/Cr** (Reload_Back) ← `bogen_setup.py nachladen_hip`, Logik `add_bogen.mjs nachladen_hip` | Einblendung der Reload-Zeilen 0,25 s (`bogen_leiter.py zeilen_ein`) |
| Laden nötig, wenn Pfeile ausgehen | `AC_AshBogen.BgPfeilRuhe` (`add_bogen.mjs laden_leer`): Bogen gesenkt/zielend ohne Vorrat → **LadenNoetig**, beim nächsten Vorrat erst der Reload-Clip | Prüfungen `nachladen_leer`, `erstladen_ohne` |
| Bogen in der Hand bei den Schlägen (Melee-Versatz) | `AC_AshBogen` → **SchlagVersatz** (−24,4 / 2,7 / 7,9 cm im Griff-Raum, gilt nur B1–B3 = Attack_01/02/05; Attack_07 und Salto halten den Leerlauf-Griff) ← `bogen_setup.py essential_werte`; messen: Paket-Bogenknochen gegen hand_l (`melee_rot.py`-Methode) | nach jeder Griff-Umstellung neu messen |
| Sehne bei der Schuss-Kombo | `ABP_AshBogenBiegen` ZiehtSoll: Sehne folgt der Zughand nur bis zum Abschuss (**SchussGetan**) ← `add_bogen.mjs biegen` | Prüfung `kombo_sehne` |
| Bogen-Nahkampf-Kette: welche Paket-Clips | `kampf_setup.py` Liste **A** (seit 20.10.: B1 = Attack_05, B2 = 02, B3 = Attack_04 – Attack_01 ist raus, es drehte die Brust 110° gegen das Becken –, B4 = 07, B5 = 09 Salto; Clip-Dateien heißen weiter nach der alten Reihenfolge, Zuordnung in anim_namen.json); im Gehen (Oberkörper-Fassung) spielt B1 den ruhigen Attack_04, B4/B5 laufen als Ganzkörper (Salto geht nicht „nur oben“): **OBEN_ERSATZ** in `kampf_setup.py` (Rolle → andere Rolle, None = Ganzkörper-Zeile), danach `einstieg`; neuer Clip: `bogen_setup.py melee_calm`-Muster (umrechnen, Name `A_Ash_Bow_Melee_*`), dann `kampf_setup.py marken` und `einstieg`, `speichern`; Verdrehung messen: `check_bogen.py schlag_drehung` | Oberkörper-Kopien heißen `…_Upper` (anim_namen.json) |
| Pfeil-Schweif, Mündungs-Effekt | `AC_AshBogen` → **SchweifFX** (P_Trail) / **MuendungFX** (P_ShootingPulse); P_Trail ist ein AnimTrail-Emitter und läuft nur mit `BeginTrails` über die Sockel **Trail_01/Trail_02** an `SM_AshArrow*` (hinten, schräg quer zur Achse; Breite = Sockelabstand × InWidth 3 in `BgSchussKombo`/gezielter Schuss, `add_bogen.mjs schweif_fx`) ← `bogen_setup.py schweif_fx`; Knoten in `BgSchiessen` und `BgSchussKombo` (`add_bogen.mjs schweif_fx`). Falle: `SpawnEmitterAttached` mit bAutoDestroy **true** zerstört das Trail-Bauteil sofort wieder – bleibt auf false (stirbt mit dem Pfeil) | Prüfung `check_bogen.py schweif_mass` |

Prüfungen dazu (`Tools/check_bogen.py`): `archer_bewegung`, `archer_geduckt`, `archer_startstopp`, `archer_zielen`, `archer_fallen`, `archer_ziehen`,
dazu `kern`, `bewegung`, `drehen`, `extras`, `ausweichen`, `treffer`, `treffer_vorn`, `tod`, `gefuehl`, `biegen`, `koecher`, `schlag_kombo`, `schlag_kombo_ziel`, `schlag_einstieg`, `schlag_lauf`, `stance_zucken`; Übergänge messen: `uebergaenge_lauf`, `uebergaenge_ziel`,
`uebergaenge_kampf` (Tabelle am Ende; Spitzen mitten in einem Schlag sind die echte Schlag-Geschwindigkeit), Bild für Bild `uebergaenge_diag`.

## 48. Einstellungen Render-Auflösung und Sprache (19.10.)

Plan: `docs/superpowers/plans/2026-10-19-einstellungen-render-sprache.md`.

**Render-Auflösung** (Einstellungen → Reiter Grafik, erste Zeile): Stufen 100 · 85 · 70 · 50 %, Standard 100 %. Die Welt wird kleiner
gerechnet und scharf hochgerechnet, HUD und Schrift bleiben scharf. Gespeichert im Slot „AshSettings“ (Feld `AshRenderScale`, Stufe 0–3),
angewendet in `BFL_AshSettings.ApplyAshValues` über den Konsolen-Befehl `r.ScreenPercentage`. Andere Stufen: Liste `RENDER_PCT` und
Zeile `set_render` in `Tools/add_menus.mjs`, Texte `opt_r*` in `Tools/setup_menus.py`. Schnell ausprobieren ohne Menü: Konsole
`r.ScreenPercentage 70`.

**Sprache** (Einstellungen → Reiter Spiel → Sprache: Deutsch · English):
- Wirkt nur im Spiel selbst (gepackt oder mit `-game` gestartet). Im Editor-Play wird die Sprache nur gespeichert, nicht umgestellt –
  sonst würde auch die Editor-Oberfläche die Sprache wechseln (sie muss Englisch bleiben). Spieltexte im Editor-Play in einer Sprache
  ansehen: Edit → Editor Preferences → General → Region & Language → **Preview Game Language**.
- Ohne diese Einstellung zeigt das Editor-Play immer Englisch: Die Engine lädt beim Play-Start die Grundsprache neu, `culture=de` davor wirkt nicht. Prüfläufe mit
  deutschen Texten: direkt vor der Prüfung `ue_remote.py "G:/Game/Tools/archiv-altes-ash/pruefung_deutsch.py" --project Ash`, das schaltet nur für diesen einen Lauf um und danach alles zurück.
- Woher die Texte kommen: Unreal-Lokalisierung, Ziel „Game“ (Grundsprache Englisch, dazu Deutsch). Dateien in
  `Ash/Content/Localization/Game/{en,de}/` (`Game.po` = Übersetzungen als Text, `Game.locres` = was das Spiel liest).
- Neue oder geänderte Texte übernehmen (ohne Editor-Fenster, Git Bash im Repo):
  1. `bash Tools/sprache/lokalisierung.sh sammeln`
  2. fehlende Übersetzungen in `Tools/sprache/uebersetzung_ui.tsv` eintragen (Anfang des Textes · Englisch · Deutsch, `=` = wie Quelle)
  3. `python Tools/sprache/po_fuellen.py` (schreibt `Tools/sprache/offen.csv` mit allem, was noch fehlt)
  4. `bash Tools/sprache/lokalisierung.sh uebersetzen`, danach Editor bzw. Spiel neu starten.
- Ändert jemand einen Ausgangstext (z. B. einen Gegenstandsnamen in `DT_Items`), zeigt das Spiel bis zum nächsten Durchlauf oben den
  neuen Ausgangstext in beiden Sprachen.

## 49. Werkbereich im Testgelände: alle Herstell-Stationen und Zutaten-Kiste (19.10.)

Ort: `L_AshTests_V2`, Hof 5 Herstellen. Werkbank und Mörser stehen im selben Hof, das Lagerfeuer in Hof 7 Essen.
Neu (Ordner `V2/Umzug/05_Herstellen/alles` im Outliner, Namen `Ash_Test_WB_*`, jedes mit Schild):
- **Schmelzofen**: ohne Stufen, Stahlklumpen direkt am Ofen ab Schmieden 3. Die Esse ist am 29.10. gestrichen.
- **Amboss** mit **Löschtrog** und **Blasebalg** daneben → Amboss-Stufe 3 (Liste `Anvil3`: Kupfer, Eisen, Stahl). Die Stufe zählt alle
  Teile im Umkreis von 5 m. Niedrigere Stufe ausprobieren: Löschtrog oder Blasebalg im Editor wegziehen (mehr als 5 m) oder im Spiel abbauen.
- **Schleifstein** (kein Herstellmenü; Schwert in die Hand, E = schärfen).
- **Kiste „Zutaten aller Stationen“**: jede Zutat, die an Werkbank, Lagerfeuer, Schmelzofen, Mörser oder Amboss gebraucht wird, als voller
  Stapel (53 Sorten, 64 Plätze). ESRPG füllt die Kiste beim ersten Öffnen; nach jedem Play-Start ist sie wieder voll.

Eisen-/Stahl-Rezepte brauchen dazu die Berufsstufe: Konsole (Taste ^) `ke * AshTestBeruf Schmieden 3`.

Ändern:
- Zutaten der Kiste: Zeile `Ash_Debug_Werkbereich` in `Tools/ash_tables/ash_loot_slice.csv` (Form `Gegenstand:1:Menge-Menge`), danach
  `Tools/ue_remote.py "G:/Game/Tools/ash_tables/apply_loot.py Ash_Debug_Werkbereich"`.
- Plätze und Orte: Stationen direkt auf der Karte im Editor verschieben, danach speichern. Das Aufstell-Skript ist gelöscht.
- Prüfung (Play, 1 Spieler): `Tools/run_check.sh Tools/archiv-altes-ash/check_werkbereich.py ASH-WBCHECK` – Kiste voll, jede Station öffnet mit der richtigen
  Liste, je Station ein Rezept hergestellt.

## 50. Schwert-Kampf – wo stelle ich was ein? (Schwert-Kapitel Teil 2, 23.10.)

Das Schwert kämpft seit 23.10. über denselben Baustein wie die Faust (`AC_AshKampf`, §43). Animationen aus dem 9CG Sword Animation
Pack (`/Game/Vendor/SwordAnimations9CG`), umgerechnet nach `Characters/Animations/Kampf/Schwert` (`A_Ash_Sword_*`).
Skript für alles hier: `Tools/archiv-altes-ash/schwert_kampf.py` (Teile `umrechnen`, `zeilen`, `marken`, `schwung`, `werte`, `ziehen`, `pruefen`).

**Tasten mit Schwert in der Hand (seit 23.10. abends, Teil 3 – Clips aus BCD CoolSword V3):** Linksklick leichte Kombo, Rechtsklick schwere Kombo (dreimal = WH → WH2 → WH3; **Aufladen durch Halten seit 24.10. aus** – S7even „wieder weg“, Schalter `LADE_AN` in `schwert_kampf.py`, dann `werte`), Strg halten Block (Parade = kurz vor dem Treffer blocken, danach Linksklick = Konter), im Sprint Linksklick = Lauf-Angriff. Hinrichtung/Schleich wie bisher (ESRPG-Weg).
Treffer blocken, danach Linksklick = Konter), im Sprint Linksklick = Lauf-Angriff. Hinrichtung/Schleich wie bisher (ESRPG-Weg).

### 50.1 Welche Animation ist welcher Schlag?
| Rolle (Index in `AC_AshKampf`) | Zeile in `DT_AshAnimations_Player` | Animation |
|---|---|---|
| W1–W4 (19–22) leichte Kombo | `Faust_W1` … `Faust_W4` (+ `_Oben` im Laufen, Kanal UpperBody) | `A_Ash_Sword_Anim_CS3_Combo_A01`, `_A02`, `_E02`, `_E03` (BCD; S7even 24.10. nach bewegten Clips, E02/E03 auf 1 m gestaucht) |
| WH, WH2, WH3 (23, 26, 27) schwere Kombo | `Faust_WH`, `Faust_WH2`, `Faust_WH3` | `A_Ash_Sword_Anim_CS3_Combo_B01`, `_B02`, `_B03` (BCD, Überkopf) |
| WLauf (24) Lauf-Angriff | `Faust_WLauf` | `A_Ash_Sword_Anim_CS3_Combo_D01` |
| WKonter (25) Konter nach Parade | `Faust_WKonter` (+ `_Oben`) | `A_Ash_Sword_Anim_CS3_Combo_D02` |
| Block-Treffer | `Faust_WBlockTreffer` (über `BlockHitReactionAnims[SWORD]` der Figur) | `A_Ash_Sword_Block_Hit` |
| Block-Schleife / Kampfhaltung | `AC_AshKampf` → Ash › Kampf → `BlockAnimSchwert` / `HaltungAnimSchwert` | `A_Ash_Sword_Block_Loop` (9CG, hängende Deckung) / `A_Ash_Sword_Anim_CS3_Idle` (BCD; Rolle `Stehen`) |
| Ziehen / Wegstecken (linke Hüfte, im Stand) | `AC_AshHolster` → `ZiehAnims` Index 12 / 13 | `A_Ash_Sword_Sword1h_Equip` / `A_Ash_Sword_Sword1h_Holster` (Kubold Sword Animset Pro seit 24.10.; Griff 0,20 / Loslassen 0,72 s – `ZIEH` in `schwert_kampf.py ziehen` und `ZIEH_GRIFF_FEST` in `bewegung_setup.py`; Kubold hält das Schwert wie BCD, das 9CG-Ziehen passte nicht zum BCD-Griff) |

Andere Kombo nehmen: in `Tools/archiv-altes-ash/schwert_kampf.py` oben im Wörterbuch `A` die Quell-Namen tauschen (z. B. `Combo_Attack_03_01`), dann
`umrechnen`, `zeilen`, `marken`, `zeilen`, `schwung`, `werte`, `pruefen` laufen lassen.

Quelle wechseln: Wörterbuch `A` in `Tools/archiv-altes-ash/schwert_kampf.py` (BCD-Namen `Anim_CS3_*` erkennt `ist_bcd`); danach `umrechnen`, `zeilen`, `marken`, `zeilen`, `schwung`, `werte`, `griffbcd`, `bewegung`, `pruefen`. Griff in der Hand = BCD-Sockel `S_SwordV3_R` (Teil `griffbcd`, vorige Lagen `Tools/ash_tables/backup/schwert_sockel_vor_bcd.json`).

### 50.2 Stellknöpfe
| Was | Wo | Wert |
|---|---|---|
| Tempo aller Schwert-Schläge | Umgebungsvariable `ASH_SCHWERT_RATE` beim Lauf von `schwert_kampf.py zeilen`/`werte` | 1,0 |
| Wie weit ein Schlag die Figur trägt (höchstens) | `SCHRITT_MAX` in `schwert_kampf.py` (dann `werte`) | leicht 100 cm, schwer 120, Lauf 330, Konter 100 |
| Schadens-Faktor | `FAKTOR` (dann `werte`) – landet in `AC_AshKampf.Faktor[19..25]` | leicht 1,0 · schwer 2,0 · Lauf 1,3 · Konter 1,5 |
| Ausdauer je Schlag | `AUSDAUER` (dann `werte`) | 8 / 15 / 10 / 0 |
| Kombo-Fenster / Abbruch-Punkt | `WEITER_AB`, `ABBRUCH_AB` (Anteil der Schlag-Länge) | 0,55 / 0,60 |
| Treffer-Moment | Marke `TraceDamage` (Spur `AshKampf`) im Animationsfenster verschieben (§43.2) | schnellste Schwerthand |
| Schwung-Ton | Marke `PlaySound` (Spur `AshTon`), Teil `schwung` | Swoosh 1–6, Lautstärke 0,8 |
| Parade-Fenster | wie Faust: `BP_AshPlayerCharacter` → `ParryWindow` (§43.5) | 0,2 s |
| Aufladen (Rechtsklick halten, **seit 24.10. aus**: `LADE_AN = False`) | `LADE_AN`, `LADE_MAX`, `LADE_BONUS` in `schwert_kampf.py` (dann `werte`) – landet in `AC_AshKampf.LadeMax`/`LadeBonus`, Haltepunkt je Rolle `LadePunkt[23/26/27]` = Scheitel des Ausholens | 1,5 s · Schaden × (1 + 1,0 × Anteil) |

**Achtung:** `Tools/archiv-altes-ash/kampf_setup.py werte` schreibt die Felder von `AC_AshKampf` nur bis Rolle 18 – danach `schwert_kampf.py werte` wiederholen.
Nach einem Neubau von `AC_AshKampf` mit `Tools/archiv-altes-ash/add_kampf.mjs` zuletzt `bogen_schuss schwert schwert2 schwert3 schwert4 schwert5` laufen lassen, danach `fix_mallet_toggle.mjs` und `schwert_kampf.py werte`.
**Kampfbewegung mit Schwert (seit 23.10. mittags; seit 24.10. BCD V3 Gehen/Joggen, Sprint vorwärts = 9CG `Run_Fast_Combat`, Rolle `Sprint` in `schwert_kampf.py`, Wahl auf der Seite „Schwert Joggen“):** Mit gezogenem Schwert kommt der ganze Körper beim Stehen, Gehen, Laufen, Seitwärts- und
Rückwärtslaufen (auch im Block) aus `BS_Ash_Sword_Combat` (`Characters/Animations/Kampf/Schwert`, 9CG `Walk_Combat`/`Run_Combat` in 8 Richtungen,
Stand `Idle_Combat`, Sprint vorwärts `Run_Fast_Combat`). Proben-Tempo: Gehen 206, Joggen 515, Sprint 721 – im Mischraum-Fenster die Punkte
verschieben oder `BEW_GANG`/`BEW_SPRINT` in `schwert_kampf.py` ändern und Teil `bewegung` laufen lassen. Schalter `AshSchwertBeine` in
`ABP_AshFigur` (Funktion `AshSchwertUpdate`: Schwert in der Hand, nicht geduckt, am Boden, nicht im Wasser), gebaut mit
`node Tools/archiv-altes-ash/bewegung_abp.mjs schwert_beine`. Geduckt bleibt das GASP-Schleichen. Play-Prüfung: `check_gasp_bewegung.py schwert_lauf_bew`.
**Griff der 9CG-Clips (24.10. abends, S7even: „repariere den Griff von Sprint und Block“):** 9CG hält das Schwert anders als der
heutige BCD-Hand-Sockel: 32° steiler, je nach Schwert 10–11 cm versetzt. Deshalb tragen die 9CG-Clips der Figur die Animationskurve
`AshGriff9CG` = 1. Das sind Sprint `Run_Fast_Combat_Loop_RM`, `Block_Loop`, `Block_Hit`, `Block_Hit_Break` und `Parry_R`.
`AC_AshKampf.GriffKurve` läuft jedes Bild über `ArmOptik` und versetzt das Schwert in der Hand um Kurve × Korrektur des Sockels.
Die Werte stehen in `Griff9Namen`/`Griff9Korr`, Grundlage ist die Sicherung `Tools/ash_tables/backup/schwert_sockel_vor_bcd.json`.
Die Kurve blendet mit der Animation über, deshalb gibt es keinen Sprung (Block an: 0 → 1 in 0,15 s, Sprint: mit dem Tempo).
Bau: `node Tools/archiv-altes-ash/add_kampf.mjs griff9cg`, dann `node Tools/archiv-altes-ash/add_kampf.mjs schwert4 --only ArmOptik`, dann
`schwert_kampf.py griffkurve`. Kommt eine 9CG-Rolle neu dazu, trägst du sie in `GRIFF9_ROLLEN` ein. Prüfung:
`check_gasp_bewegung.py schwert_griff_bew` misst Stehen, Block, Joggen, den Übergang und den Sprint, mit Bildern.
**Steh-Haltung aufgerichtet (24.10. abends, S7even: „die idle sieht aus als hat der typ einen riesen bauch“):** Der BCD-Steh-Clip lehnt den
unteren Rücken zurück (spine_01→02 −13°, ohne Waffe 0°). Am MetaHuman-Körper wölbt sich dadurch der Bauch, das Original-Mannequin hat
dieselbe Haltung. `schwert_kampf.py aufrichten` dreht spine_01 um `AUFRICHTEN` (10°) nach vorn und spine_03 genauso zurück. Danach
liegen die Lendenwirbel bei −3°/+3°, Brust, Arme und Schwert behalten ihre Richtung. Mehr oder weniger: `AUFRICHTEN` ändern und den Teil
neu laufen lassen, er geht immer vom Original aus. Rückgängig: `schwert_kampf.py becken_zurueck`. Das Original liegt in
`/Game/Ash/Dev/AnimTest/Sicherung/A_Ash_Sword_Anim_CS3_Idle_vor_becken`. Bilder: `check_gasp_bewegung.py schwert_stand_bild_bew`
zeigt Spielkamera und echtes Profil, `stand_ohne_bild_bew` zeigt dasselbe ohne Waffe zum Vergleich.
Filmstreifen einzelner 9CG-Clips ohne Play: `Tools/schwert_sichtung.py <Zielordner> Clip1,Clip2` (Bilder nach `Ash/Saved/…`).

### 50.3 Teil 4: Steuerung wie die Lager-Figur Powerful Sword (25.10.)

S7even nach dem Spielen von `BP_PS_Player` im Lager (§52.2): „genau so soll sich mein char in ash steuern wenn er ein schwert in der hand
hat“. Seitdem gilt mit gezogenem Schwert (Plan `docs/superpowers/plans/2026-10-25-schwert-ps-bewegung.md`):

| Was | Wo | Wert |
|---|---|---|
| Stehen, Gehen, Joggen | `BS_Ash_Sword_Combat` aus Combat Master Powerful Sword (`Ash/Content/Vendor/CombatMasterAnimBundle`), Teil `bewegung` in `schwert_kampf.py` (`BEW_GANG`, `BEW_SPRINT`) | Gehen 150, Joggen 350, Rate je Clip = Linie / Wurzel-Tempo (vorwärts 1,0, schräg 0,7) |
| Gehen vorn-rechts | `BEW_OHNE` in `schwert_kampf.py` | weggelassen: der PS-Clip läuft schon in der Quelle geradeaus, der Raum mischt vorn und rechts |
| Sprint | Rolle `Sprint` (9CG `Run_Fast_Combat_Loop_RM`) | 750 cm/s, Rate 0,96 |
| Glättung im Bewegungsraum | `BEW_GLAETTEN`, Richtung mit Wrap Input | Richtung 0,1 s, Tempo 0,12 s |
| Tempo, Anfahren, Bremsen | `BP_AshPlayerCharacter` → Class Defaults → Ash › Schwert: `AshSchwertTempoGehen/Joggen/Sprint`, `AshSchwertBeschl`, `AshSchwertBremsen`, `AshSchwertBremsReibung` | 150 / 350 / 750, 1200, 1000, 0 (Bremsen von 350 auf 0 in 0,38 s) |
| Drehung | Funktion `AshSchwertSteuer` (jedes Bild am Ende von `AshKomboLenken`) | zur Kamera (Desired Rotation, 540°/s aus `AshGASPMove`, im Hieb 240), im Sprint in Laufrichtung; nicht geduckt, nicht im Wasser |
| Leichte Kombo (Linksklick) | Rollen W1–W4 (19–22) | `A_Ash_Sword_Anim_PS_Combo_A1` … `A4` |
| Schwere Kombo (Rechtsklick) | Rollen WH, WH2, WH3, **WH4** (23, 26, 27, 28), Kette in `AC_AshKampf.NaechsteRolle` | `…_PS_Combo_C1` … `C4` |
| Schritt nach vorn | `SCHRITT_MAX` | leicht und schwer ohne Grenze (S7even: „ganz lassen wie im Lager“), Lauf 330, Konter 100 |
| Hand-Griff | Teil `griffps` (Sockel `AshGrip_Sword_*` aus dem PS-Sockel `S_SwordR`, vorige Lagen `Tools/ash_tables/backup/schwert_sockel_vor_ps.json`), danach `griffkurve` | Klinge 23° anders als der BCD-Griff; Versatz der 9CG-Clips jetzt 8,4 cm |

Lauf-Angriff (BCD D01), Konter (BCD D02), Block/Parade (9CG), Ziehen/Wegstecken (Kubold) und Ausweichen bleiben. Ohne Schwert gelten die
alten Werte (515 cm/s, Anfahren 800, Bremsen 2000, Drehung in Laufrichtung): `AshSchwertSteuer` merkt sich Bremsreibung und Sprint-Tempo
und setzt sie beim Wegstecken zurück. Reihenfolge beim Neubau: `schwert_kampf.py umrechnen, zeilen, marken, zeilen, schwung, werte, griffps,
griffkurve, bewegung, pruefen`, dann `node Tools/archiv-altes-ash/add_kampf.mjs schwert5 --only NaechsteRolle`, `node Tools/archiv-altes-ash/add_kampf.mjs schwert_steuer`,
`node Tools/archiv-altes-ash/bewegung_abp.mjs kombo_lenken`. Achtung: `griffbcd` und `aufrichten` gehen vom Steh-Clip aus und passen seit Teil 4 nicht mehr
ohne Weiteres. Zurück zu BCD: Wörterbuch `A` und `BEW_*` (Kommentare nennen die alten Werte), Tabellen-Sicherung
`Tools/ash_tables/backup/DT_AshAnimations_Player_vor_ps.csv`. Test-Figur: Satz 19 „Powerful Sword“ nutzt den Spiel-Bewegungsraum,
Satz 1 BCD V3 hat seit 25.10. einen eigenen (`SATZ_SPIEL` in `anim_testsaetze.py`); `SatzSetzen` trägt das Satz-Tempo auch in
`AshSchwertTempo*` ein. Play-Prüfung: `check_gasp_bewegung.py schwert_ps_bew` (Tempo, Bremsen, Drehung, beide Kombos, Werte nach dem Wegstecken).

## 51. Test-Figur für Schwert-Animationssätze (24.10.)

Wunsch von S7even: verschiedene Schwert-Animationen selbst spielen, statt sie auf Bildern zu beurteilen. Plan:
[2026-10-24-anim-testfigur.md](../superpowers/plans/2026-10-24-anim-testfigur.md).

**Im Spiel:** Play auf L_AshTests_V2, zum Tor in Hof 2 Waffen laufen (blaues Schild
„Animations-Test“). In den Kasten laufen, dann lädt die Karte neu und du spielst die Test-Figur. Das Schwert liegt in der
Schnellleiste. **Bild auf** = nächster Satz, **Bild ab** = voriger. Name und geliehene Teile stehen 5 s oben im Bild.
Tasten im Satz wie im Spiel: Linksklick = leichte Kombo, Rechtsklick = schwere Kombo, Strg = Block (Parade),
Sprint + Linksklick = Lauf-Angriff. Die Figur gilt bis zum Ende der Play-Sitzung, danach startest du wieder normal.

**Die 18 Sätze** (Liste `SAETZE` in `Tools/archiv-altes-ash/anim_testsaetze.py`):
1 BCD V3 (heute im Spiel), 2 BCD V2, 3 BCD erste Fassung, 4 Kubold Sword, 5 Kubold SnS, 6 9CG, 7 Essential Sword & Shield,
8 Simple Survival, 9 Flexible Combat (Axt-und-Schild-Satz), 10 Quaternius, 11–18 Mischungen (BCD-Hiebe mit Kubold-,
9CG- oder Simple-Survival-Bewegung, Kubold-Hiebe mit BCD-Bewegung, SnS-Hiebe mit Kubold-Bewegung, V2-Hiebe mit V3-Bewegung,
Kubold leicht + BCD schwer, kleine Pakete). Fehlt einem Paket eine Rolle, kommt sie aus Satz 1.

**Was wo liegt:**
- Clips je Paket: `/Game/Ash/Dev/AnimTest/Clips/<Paket>/A_AT_*`, Tabelle `DT_AshAnimTest` (Zeilen `<Satz>_<Rolle>`),
  Bewegungsräume `BS_AnimTest_<Satz>`. Die echte Figur nutzt nichts davon.
- Test-Figur `BP_AshAnimTestFigur` (Kind der Spielfigur): Listen `Satz*` je Satz. `SatzSetzen` kopiert den Satz in die
  eigenen Bauteile AshKampf (Rollen 19–27, Block- und Haltungs-Schleife) und AshHolster (Schwert-Ziehen 12/13). Außerdem
  stellt sie in `ABP_AshFigur` die Variable `AshSchwertBS` um. Voreingestellt ist dort BS_Ash_Sword_Combat, für die echte
  Figur ändert sich also nichts. `GriffTick` versetzt das Schwert in der Hand um `SatzGriff` (nur beim 9CG-Satz,
  9CG-Griff aus `Tools/ash_tables/backup/schwert_sockel_vor_bcd.json`).
- Tor `BP_AshAnimTestTor` (Instanz `Ash_Test_AnimTest_Tor` in L_AshTests_V2, Hof 2 Waffen): setzt die Figurenwahl der Spielinstanz auf die
  Test-Figur und lädt L_AshTests_V2 neu (Prüfung `Tools/archiv-altes-ash/check_anim_tor.py`). Startausrüstung der Test-Figur: Zeile `Ash_AnimTest` in DT_StartingEquipment (Schwert).

**Nachtrag 24.10. nachmittags (S7even: „Beine und Oberkörper bewegen sich anders“, zwei unabhängige Prüfer):**
- Ursache war die Oberkörper-Haltungs-Schleife (AshKampf, Kanal Shooting): Sie spielte mit Schwert immer den Steh-Clip, auch beim
  Laufen. Jetzt läuft sie nur noch, wenn die Schwert-Beine aus sind (geduckt, Wasser, Luft). Beim Stehen und Laufen kommt der ganze
  Körper aus dem Bewegungsraum. Das gilt **auch für die echte Figur** (`add_kampf.mjs` schwert4, `ArmOptik`).
- **Tempo je Satz:** Jeder Satz läuft im Tempo seines Pakets, die Clips in Original-Geschwindigkeit, z. B. Kubold joggt 400,
  9CG 450, ESS 300 cm/s. Die Test-Figur setzt dafür WalkSpeed, AshLaufTempo, RunSpeed und SprintSpeed (Listen `SatzTempo*`).
  Satz 1 bleibt beim Spiel-Tempo 206/515/721. Clips ohne Wurzelweg werden über den Standfuß gemessen, mal 1,1. Die eigene
  Abspielrate des Clips zählt mit.
- **Raster:** Der Bewegungsraum rechnet auf einem 50-cm/s-Raster. Jede Gangart liegt deshalb genau auf einer Rasterlinie, sonst
  mischt er den Geh-Clip ins Laufen.
- Fehlende Richtungen werden nicht mehr aus BCD aufgefüllt. Quaternius läuft mit BCD-Bewegung, die Paket-Läufe sind ohne Schwert.
- **Griff (seit 24.10. abends wie in der echten Figur):** Alle 9CG-Clips tragen die Kurve `AshGriff9CG`.
  `AC_AshKampf.GriffKurve` versetzt das Schwert danach, siehe §50 Griff der 9CG-Clips. Griff-Listen und `GriffTick` der Figur sind
  weg.
- Prüfung `animtest_alle_bew [Sätze, z. B. 5,4]`: Stehen, Laufen und Sprint gegen den Clip. Gezählt werden Mittel und größtes
  Gelenk, dazu Tempo und Griff. Außerdem 4 Laufbilder je Satz über einen Schrittzyklus. `animtest_diag_bew` zeigt Kanäle und Pose
  beim Laufen und geduckt.

**Steh-Clips aufgerichtet (24.10. abends, wie das Spiel-Stehen §50):** `anim_testsaetze.py aufrichten` misst je eigenem Steh-Clip zwei
Stellen und richtet nur auf, was zurücklehnt:
- die Lende (Abschnitt spine_01→02) auf −3°, mit spine_03 gegengedreht,
- den oberen Rücken (spine_04→05 und spine_05→neck_01) auf +3°, mit dem Hals gegengedreht.
„Vorn“ kommt aus der Zehen-Richtung. Am 24.10. wurden aufgerichtet: 9CG (Lende −19° → −3°), Quaternius (Lende −25° → −3°) und Simple Survival
(oberer Rücken −9° → 0°). Die Originale liegen in `/Game/Ash/Dev/AnimTest/Sicherung/<Clip>_original`, jeder Lauf rechnet von dort aus.
`aufrichten_messen` misst nur. Bilder: `check_gasp_bewegung.py animtest_stand_bild_bew 1,6,8,10` (echtes Profil je Satz).

**Satz ändern oder neu:** In `Tools/archiv-altes-ash/anim_testsaetze.py` die Rollen in `SAETZE` ändern (Form `Paket:Clipname`, Paket-Kürzel in
`PAKETE`), dann ohne Play: `anim_testsaetze.py liste` (prüft die Namen), `umrechnen`, `bauen`, `pruefen`.
Neubau von Grund auf: `anim_testsaetze.py anlegen` → `node Tools/archiv-altes-ash/add_animtest.mjs figur` → `node Tools/archiv-altes-ash/add_animtest.mjs abp` →
`anim_testsaetze.py abp_pin` (blendet den Eingang „Blend Space“ am Schwert-Abspieler ein)
→ Editor neu starten (erst dann ist der Eingang da) → `add_animtest.mjs abp_link` → `anim_testsaetze.py abp` (Standardwert!)
→ `bauen` → `anim_testsaetze.py tor` → `add_animtest.mjs tor` → `anim_testsaetze.py tor_setzen`.
Play-Prüfungen: `check_gasp_bewegung.py animtest_bew` (Satz-Wechsel, Hieb, Griff), `animtest_tor_bew` (Tor),
`animtest_bild_bew` (je Satz ein Stand- und ein Hieb-Bild).

**Gewinner übernehmen:** die Rollen des Satzes in `A` von `Tools/archiv-altes-ash/schwert_kampf.py` eintragen und dessen Teile laufen lassen
(§50).

## 52. Lager: BCD-Mannequin spielbar machen (24.10.)

Wunsch von S7even: Im Lager (`G:/AshLager`) die BCD-Figur in einer Karte selbst spielen. Das BCD-Paket bringt nur Modell, Skelett,
Clips und Schau-Karten mit, aber keine Spielfigur. Die Third-Person-Vorlage `ThirdPersonBP` liegt schon im Lager und liefert Figur,
Kamera und Steuerung. Die Editor-Oberfläche ist Englisch, deshalb stehen die Menünamen unten auf Englisch.

**0. Steuerung einrichten (einmal je Projekt; im Lager am 24.10. erledigt).** Die Vorlage hört auf die alten Tasten-Namen, und die fehlten im Lager.
Edit → Project Settings → Engine → Input:
- Axis Mappings: `MoveForward` (W = 1, S = −1), `MoveRight` (D = 1, A = −1), `Turn` (Mouse X = 1), `LookUp` (Mouse Y = −1).
- Action Mappings: `Jump` (Space Bar).

Die Namen müssen genau so heißen. Ob sie stimmen, siehst du in `ThirdPersonBP/Blueprints/ThirdPersonCharacter` im Event Graph
an den roten Input-Knoten.

**1. Bewegungsraum.**
1. Im Content Browser `Vendor/BCD_Anims/Animations/CoolSwordV3Anims/InPlace` öffnen, rechte Maustaste → Animation → Blend Space.
2. Als Skelett `SK_Mannequin_Skeleton_CS3` wählen, Name `BS_BCD_Bewegung`.
3. Asset Details → Axis Settings:
   - Horizontal Axis: Name `Direction`, Minimum −180, Maximum 180, Grid Divisions 8.
   - Vertical Axis: Name `Speed`, Minimum 0, Maximum 600, Grid Divisions 12. Das gibt Rasterlinien alle 50.
4. Clips aus dem Asset Browser rechts ins Raster ziehen:
   - `Anim_CS3_Idle_IP` bei Speed 0 auf Direction −180, −90, 0, 90 und 180.
   - `Anim_CS3_Walk_*_IP` bei Speed 200: F auf 0, FL auf −45, FR auf 45, L auf −90, R auf 90, BL auf −135, BR auf 135, B auf 180 **und** auf −180.
   - `Anim_CS3_Run_*_IP` genauso bei Speed 500.
5. Proben genau auf Rasterlinien setzen. Liegt eine Probe zwischen zwei Linien, mischt der Raum die Nachbar-Gangart hinein.
6. Gegen Rutschen: Walk-Proben anklicken und Rate Scale 1,15 setzen. Die BCD-Gehen-Clips sind für 170 cm/s gemacht, die
   Lauf-Clips für 523, die passen bei 500.
7. Speichern.

**2. Animations-Logik (`ABP_BCD`).** Sie rechnet in jedem Bild aus, wie schnell und in welche Richtung die Figur läuft, und gibt
das an den Bewegungsraum weiter.
1. Anlegen: rechte Maustaste auf `SK_Mannequin_CS3` → Create → Anim Blueprint, Name `ABP_BCD`, öffnen.
2. Variablen: links im Panel My Blueprint bei Variables auf „+“ klicken, Name `Speed`, rechts unter Details Variable Type `Float`.
   Genauso `Direction` (Float).
3. Event Graph:
   - **a.** `Event Blueprint Update Animation` und `Try Get Pawn Owner` stehen schon da.
   - **b.** Vom blauen Ausgang `Return Value` von `Try Get Pawn Owner` ziehen und `Is Valid` wählen. Es gibt zwei Knoten
     mit diesem Namen; gemeint ist der mit dem Fragezeichen und den Ausgängen „Is Valid“ und „Is Not Valid“. Den weißen
     Ausführungs-Pfeil von `Event Blueprint Update Animation` an seinen Eingang hängen.
   - **c.** Wieder vom `Return Value` ziehen → `Get Velocity`. Von dessen Ausgang ziehen → `Vector Length XY`, das ist das Tempo
     am Boden ohne Fallen und Springen.
   - **d.** Variable `Speed` mit **Alt** gedrückt in den Graphen ziehen, das gibt einen `Set Speed`. Wert = Ausgang von
     `Vector Length XY`. Ausführung: „Is Valid“ → `Set Speed`.
   - **e.** Rechtsklick → `Calculate Direction`, aus der Kismet Animation Library.
     - `Velocity` = Ausgang von `Get Velocity`.
     - `Base Rotation`: vom `Return Value` ziehen → `Get Actor Rotation`.
     - Ergebnis in ein `Set Direction`, Alt-Ziehen wie oben.
     - Ausführung: `Set Speed` → `Set Direction`.

     Das Ergebnis ist der Winkel zwischen Laufrichtung und Blickrichtung: 0 = vorwärts, 90 = rechts, −90 = links, ±180 = rückwärts.
4. Anim Graph (links unter Animation Graphs doppelt klicken, `Output Pose` ist schon da):
   - **a.** `BS_BCD_Bewegung` aus dem Asset Browser unten rechts hineinziehen. Das gibt einen Blend Space Player mit den Eingängen
     `Direction` und `Speed`, so wie die Achsen im Bewegungsraum heißen.
   - **b.** Variablen `Direction` und `Speed` ohne Taste hineinziehen und Get wählen, an die beiden Eingänge hängen.
   - **c.** Rechtsklick → `Slot 'DefaultSlot'`. Ausgang des Blend Space Player → `Source` des Slots, Ausgang des Slots →
     `Output Pose`. Über diesen Slot laufen später die Hieb-Montagen; ohne ihn bleiben sie unsichtbar.
5. Compile (oben links), Save.
6. Probe ohne Spiel: rechts im Anim Preview Editor `Speed` auf 500 und `Direction` auf 0 stellen, dann läuft die Figur vorwärts.
   Mit `Direction` 90 läuft sie seitlich, mit 0/0 steht sie.

Häufige Fehler:
- Gelbe Warnung „Is Valid“ ohne Ausführungs-Pfeil: Du hast die Funktion statt des Makros erwischt.
- `Speed` bleibt 0: `Set Speed` hängt nicht am Ausgang „Is Valid“.
- Figur dreht sich falsch herum: `Base Rotation` kommt nicht vom Pawn.

**3. Spielfigur.**
1. Rechte Maustaste auf `ThirdPersonBP/Blueprints/ThirdPersonCharacter` → Create Child Blueprint Class, Name `BP_BCD_Spieler`.
2. Komponente Mesh (geerbt) → Skeletal Mesh Asset `SK_Mannequin_CS3`, Anim Class `ABP_BCD`. Location Z −90 und Rotation Z −90
   sind schon gesetzt.
3. Damit die 8 Richtungen sichtbar werden:
   - Class Defaults → Use Controller Rotation Yaw an.
   - Character Movement → Orient Rotation to Movement aus.
   - Character Movement → Max Walk Speed 500.

   Ohne diese Einstellungen dreht sich die Figur immer in Laufrichtung und spielt nur „vorwärts“.
4. Schwert: Add → Static Mesh, Name `Schwert`, als Kind von Mesh.
   - Details → Parent Socket `S_SwordV3_R`.
   - Static Mesh `Vendor/BCD_Anims/Weapons/SM_CS3_LongSword`.
   - Location und Rotation 0, Collision NoCollision.
5. Gehen-Taste, optional: Event Graph → `Left Alt` Pressed → Character Movement `Set Max Walk Speed` 200; Released → 500.

**4. Hiebe (optional).**
1. Rechte Maustaste auf `Anim_CS3_Combo_A_IP` (die ganze Kombo) → Create → Create AnimMontage.
2. In `BP_BCD_Spieler`: `Left Mouse Button` Pressed → `Play Anim Montage` mit dieser Montage.
3. Für eine echte Kombo auf Klick: die Teile `Combo_A01/A02/A03_IP` als einzelne Montagen anlegen. Eine Zähler-Variable wählt beim
   Klick die nächste, sobald die laufende fast fertig ist.

**5. Karte.**
1. Rechte Maustaste auf `ThirdPersonBP/Blueprints/ThirdPersonGameMode` → Create Child Blueprint Class, Name `BP_BCD_Modus`.
   Darin Default Pawn Class `BP_BCD_Spieler`.
2. `Vendor/BCD_Anims/Maps/Map_CoolSwordV3` öffnen. Window → World Settings → GameMode Override `BP_BCD_Modus`.
3. Fehlt ein Player Start: Place Actors → Basic → Player Start. Dann Play.

**Gebaut am 25.10. (Claude, im Lager):**

Die Figur heißt `ThirdPersonBP/Blueprints/BP_BCD_Player`, der Spielmodus `BP_BCD_Modus`. Auf `Map_CoolSwordV3` steht der Startpunkt `PlayerStart_BCD`.

| Taste | Was passiert |
|---|---|
| Linksklick | leichte Kombo `M_Leicht1`–`4` (BCD A01, A02, E02, E03). Ein Klick in der zweiten Hälfte eines Hiebs leitet den nächsten ein |
| Rechtsklick | schwere Kombo `M_Schwer1`–`3` (BCD B01–B03) |
| Alt | Ausweichen in Laufrichtung (Kubold-Dodge vor, zurück, links, rechts). Ohne Richtung geht es zurück |
| Umschalt halten | Sprint 800 cm/s (9CG schnelles Kampf-Laufen im Bewegungsraum), loslassen 500 |
| Leertaste | Springen: Absprung und Fall-Schleife aus Kubold (`ABP_BCD`, Weiche `AshFaellt` / `AshSteigt` vor dem Slot) |

- Die Montagen liegen in `/Game/BCD_Spieler`. Sie nutzen die Fassungen mit Wurzelweg, die Figur macht also echte Schritte.
- Kubold- und 9CG-Clips laufen am BCD-Skelett, weil ihre UE4-Skelette dort unter **Compatible Skeletons** eingetragen sind
  (Skelett `SK_Mannequin_Skeleton_CS3` → Details).
- Bauskripte: `Tools/archiv-altes-ash/lager_bcd_spieler.py` (Teile montagen, werte, inplace) und `Tools/archiv-altes-ash/lager_bcd_spieler.mjs` (figur, abp). Der Lager-Editor
  hat dieselben Blueprint-Werkzeuge wie Ash, nur auf Port 8001.
- Die Vorlage `ThirdPersonCharacter` enthielt einen UE4-VR-Knoten (`InputAction ResetVR` → „Reset Orientation and Position“). Er ließ
  das Kompilieren scheitern, und damit kam keine Taste an. Am 24.10. wurde er gelöscht.

**Wenn etwas nicht stimmt:**
- **T-Pose:** Anim Class nicht gesetzt, oder die Animations-Logik ist für ein anderes Skelett gebaut. Es muss
  `SK_Mannequin_Skeleton_CS3` sein.
- **Figur bewegt sich nicht:** Schritt 0 fehlt, oder ein Name ist anders geschrieben.
- **Nur Vorwärts-Animation:** Schritt 3.3.
- **Füße rutschen:** Rate Scale der Probe anpassen. Faustregel: Proben-Tempo geteilt durch Clip-Tempo.
- **Schwert falsch in der Hand:** falscher Sockel. `S_SwordV3_R` gehört zum CS3-Mannequin.

### 52.1 Zwei weitere Figuren aus dem Combat-Master-Paket (25.10.)

Wunsch von S7even: aus den Teilen „Handsome Sword Combat“ (V1) und „Handsome Sword V2“ je eine spielbare Figur wie die BCD-Figur, mit den
Animationen aus dem neuen Paket. Gebaut als Kopien der BCD-Figur; Tasten und Kombo-Logik sind gleich.

| | V1 | V2 |
|---|---|---|
| Karte (Startpunkt) | `CombatMasterAnimBundle/Map/Map_HS_V1` (`PlayerStart_HS1`) | `Map_HS_V2` (`PlayerStart_HS2`) |
| Figur, Spielmodus, Logik | `/Game/BCD_Spieler/HS1/BP_HS1_Player`, `BP_HS1_Modus`, `ABP_HS1` | dasselbe unter `HS2` |
| Stehen, Gehen | eigene Clips (`Attack_Idle1`, Walk in 4 Richtungen) | eigene Clips (`Idle`, Walk in 4 Richtungen) |
| Laufen 400 cm/s | Schwert-und-Schild-Teil DSS3, 8 Richtungen | vorwärts eigenes `Run_Forward`, sonst DSS3 |
| Sprint 600 cm/s | DSS3 `Run_F`, 1,4-fach abgespielt | dasselbe |
| Linksklick | `Slash1`–`4` | `Combo2_1`–`2_3` |
| Rechtsklick | `Stab1`–`3` | `Combo1_1`, `Combo1_2`, `HeavyAttack` |
| Ausweichen (Alt) | Katana `Dodge` vor, Katana `Evade` zurück, DSS3 links/rechts | dasselbe |
| Springen | Kubold wie bei der BCD-Figur (im Paket gibt es keinen Sprung) | dasselbe |
| Schwert | `SM_CombatSword` am Sockel `hand_r插槽` | `SM_CombatSword` am Sockel `S_SwordR` |

- Die zwei Schwert-Teile haben kein Laufen, keinen Sprint und (V1) kein Ausweichen. Laufen und Sprint kommen aus dem Schwert-und-Schild-Teil
  DSS3 (Haltung mit Schild am linken Arm; kurz war es Powerful Sword, S7even 25.10. wieder zurück). Ausweichen: vor und zurück
  kommen aus dem Katana-Teil (S7even 25.10.: „Dodge vor, Evade zurück“, auch für V2 statt des eigenen `Evade_Back`), links und rechts weiter
  aus dem Schwert-und-Schild-Teil DSS3. Die Montagen heißen `M_Ausweichen_Vor_Katana` und `M_Ausweichen_Zurueck_Katana`; die alten
  `M_Ausweichen_Vor`/`_Zurueck` in `HS1`/`HS2` sind ungenutzt (nicht gelöscht).
- Laufen und Gehen sind im Bewegungsraum `BS_HS<n>_Bewegung` auf den 50er-Linien (Gehen 200, Laufen 400, Sprint 600). Die Tempo-Werte
  der Proben sind aus dem Wurzelweg jedes Clips gerechnet. Die Clips haben Root Lock, die Hieb- und Ausweich-Clips Wurzelweg.
- Am Skelett jedes Modells stehen Kubold, DSS3 und Powerful Sword unter **Compatible Skeletons**.
- Das Schwert hängt im **Construction Script** der Figur an den Paket-Sockel (`AttachComponentToComponent`). Grund: Die kopierte Figur
  hängt es an `S_SwordV3_R`, den es am Paket-Modell nicht gibt. Python kann weder den Sockel einer Komponente noch Name oder Knochen
  eines Modell-Sockels setzen.
- Die Schaukarte V1 nutzt ein `SM_Sword`, das im Paket fehlt. Deshalb trägt auch V1 das `SM_CombatSword`.
- Bauskripte: `Tools/archiv-altes-ash/lager_hs_spieler.py <1|2> vorbereiten | abp | figur | karte` und `Tools/archiv-altes-ash/lager_hs_spieler.mjs <1|2>` (Construction Script).
- Spieltest 25.10. (Skript, beide Figuren): Hieb 1 → 2, Laufen 400, Ausweichen zurück 193 cm (V1) / 217 cm (V2), Sprint 600, Sprung
  steigt und fällt. Mit Katana-Evade (V2): 292 cm zurück. Nach dem Zurückstellen auf DSS3-Laufen nicht neu im Spiel getestet (gleiche Werte wie beim ersten Test). Ob das Schwert richtig in der Hand sitzt, ist nur im Handtest zu sehen.
- Bekannt, auch bei der BCD-Figur: Beim ersten Hieb meldet das Protokoll „Accessed None … GetCurrentActiveMontage“. Das ist harmlos,
  weil die Hieb-Funktion beide Zweige auswertet, auch wenn keine Montage läuft.

### 52.2 Dritte Figur nur aus Powerful Sword (25.10.)

S7even: „einen mit den Anim_PS_ … powerfulSword“. Gleicher Bau wie §52.1, Aufruf mit `PS` statt `1`/`2`.

- Karte `CombatMasterAnimBundle/Map/DemoMap_PowerfulSword`, Startpunkt `PlayerStart_PS` bei (700, 600) zwischen den Schau-Figuren
  (bei (0, 0) stand eine Schaufigur im Weg, die Figur erschien nicht).
- Figur, Spielmodus, Logik: `/Game/BCD_Spieler/PS/BP_PS_Player`, `BP_PS_Modus`, `ABP_PS`; Modell `SK_Mannequin_PowerfulSword`,
  Schwert `SM_PowerfulSword` am Sockel `S_SwordR`.
- Stehen `PS_Idle`, Gehen 150 cm/s und Laufen (Joggen) 350 cm/s je in 8 Richtungen (`PS_Hit_Walk`, `PS_Hit_Run`). **Sprint 750 cm/s = 9CG
  `Run_Fast_Combat_Loop`** mit Schwert (S7even 25.10.; Powerful Sword hat keinen Sprint), Rate 0,96 (9CG ist für 780 cm/s gemacht);
  das 9CG-Skelett steht dafür unter Compatible Skeletons. Der 9CG-Griff kann vom Powerful-Sword-Sockel abweichen (Handtest Punkt 15).
- Linksklick `PS_Combo_A1`–`A4`, Rechtsklick `PS_Combo_C1`–`C4`. Nicht belegt: `Combo_B1`/`B2`, `NormalAttack`.
- Powerful Sword hat kein Ausweichen und keinen Sprung: Ausweichen wie §52.1 (Katana vor/zurück, DSS3 links/rechts), Springen Kubold.
- Spieltest 25.10. (Skript): Hieb 1 → 2, Laufen 350, Ausweichen zurück 278 cm, Sprint 500, Sprung steigt und fällt.
- **Feinschliff Bewegung (25.10., S7even: „die Bewegungen verbessern“):** Eine Bildserie zeigte: 0,1 s nach dem Loslassen stand die
  Figur schon (Bremsen 2048 cm/s² plus Bodenreibung 8 × 2), Richtungs- und Tempowechsel waren ungeglättet, der Körper sprang sofort in
  die Kamera-Richtung. Jetzt (`lager_hs_spieler.py PS feinschliff`):
  - Character Movement: Max Acceleration 1200 (Anfahren etwa 0,3 s), Braking Deceleration Walking 1000 und Braking Friction Factor 0
    (Bremsen 0,36 s, gemessen), Use Controller Desired Rotation an mit Rotation Rate 540°/s statt Use Controller Rotation Yaw.
  - Bewegungsraum `BS_PS_Bewegung`: Richtung mit Wrap Input und 0,1 s Glättung, Tempo 0,12 s Glättung (Axis Settings → Interpolation).
  - Nur an der PS-Figur; V1/V2 und BCD unverändert.
- **Füße rutschen beim Laufen (25.10., S7even: „Joggen/Rennen sieht nicht gut aus“, Füße rutschen, schräg/seitwärts):** Messung im Spiel
  am Fußballen je Bodenphase: Die Powerful-Sword-Laufclips haben **ungleich lange Schritte** – vorwärts sitzt bei Rate 0,85 der rechte
  Fuß sauber (~40 cm/s, so viel wie beim sauberen DSS3-Laufen), der linke gleitet über 100; bei Rate 1,05 umgekehrt. Ihr Wurzelweg
  ist außerdem zu lang (vorwärts Wurzel 352, Füße ~240 cm/s; schräg Wurzel ~500). Keine einzelne Rate passt für beide Füße.
  Versucht: Laufen 300 mit Raten als Mittel aus Wurzel- und Fuß-Tempo. S7even: „das Joggen ist so komisch“ -> wieder eigenes
  Tempo 350 mit Wurzel-Raten (der Stand, der ihm gefiel); Richtungs-Glättung bleibt 0,1 s. Ganz weg ginge es nur mit Fuß-IK (die Clips haben bewegte `ik_foot_l/r`; Stride Warping bräuchte das Plugin Animation
  Warping, im Lager aus) oder mit anderen Lauf-Clips.

## 53. Kleidung am MetaHuman – wo stelle ich was ein? (Kleidungs-Kapitel, 25.10.)

Entwurf `docs/archiv/vor-umps/superpowers/specs/2026-10-25-kleidung-design.md`, Plan `docs/superpowers/plans/2026-10-25-kleidung.md`. Alles Eigene liegt unter
`/Game/Ash/Characters/Player/Kleidung`.

**So hängt es zusammen**
- `BP_AshPlayerCharacter` → Bauteile **AshCloth_Body**, **AshCloth_Legs**, **AshCloth_Feet** (Skelett-Bauteile unter `CharacterMesh0`, ohne
  Modell) und das Bauteil **AshKleidung** (`AC_AshKleidung`). Beim Start setzt `AC_AshKleidung.Finden` die Leader Pose der drei Bauteile auf den
  Körper und legt eine dynamische Materialinstanz des Körpers an; danach liest `Aktualisieren` alle 0,5 s die ESRPG-Ausrüstung
  (Plätze Body/Pants/Feet) und zieht bei Wechsel an oder aus. Keine Replikation nötig: die Ausrüstung ist schon repliziert, jeder Rechner baut selbst.
- **Zuordnung Gegenstand → Modell** steht in `Tools/ash_tables/ash_kleidung.csv` (row, slot, mesh, mask, material, note) und wird mit
  `ue_remote.py "G:/Game/Tools/ash_tables/apply_kleidung.py" --project Ash` in die Vorgaben von `AC_AshKleidung` geschrieben (fünf Listen
  Zeilen/Plaetze/Modelle/Masken/Materialien; `--check` prüft, `--dry` zeigt nur). Im Bauteil selbst nichts von Hand ändern.
- **Körper**: `SKM_MH_Ash_M_BodyMesh` ist seit 25.10. der vollständige MetaHuman-Körper (mit Rumpf), der alte ausgeschnittene liegt daneben als
  `SKM_MH_Ash_M_BodyMesh_Ausgeschnitten`. Sockel (Griffe, Halter) sitzen am neuen Körper, gleicher Pfad wie immer.
- **Ausblenden unter der Kleidung**: Körpermaterial-Kette `MI_Body_Baked → MI_AshBody_Base → M_AshSkinBaked` (Kopie des Epic-Hautmaterials,
  Masked). Drei Textur-Parameter **AshMask_Body / AshMask_Legs / AshMask_Feet**: schwarz = Haut weg. Die Masken liegen als
  `T_AshClothMask_<Bereich>` im Kleidungs-Ordner (Forearms, UpperArms, Torso, Thighs, Calves, Feet, dazu Kombinationen TorsoUpperArms,
  TorsoArms, Legs; White = nichts weg). Sie kommen aus Blender nach Knochen-Bereichen: `blender -b -P Tools/blender/kleidung_masken.py --
  <Körper-FBX> <Ausgabeordner>`, dann `ue_remote.py "G:/Game/Tools/archiv-altes-ash/kleidung_setup.py masken_import"`. Kombinationen rechnet man mit PIL
  (Multiplikation) zusammen, siehe Plan-Stand.
- **Unterkleidung**: Bauteil `MH_Outfit` trägt seit 27.10. `SK_AshBruche_Knie_MH`: die Cultist-Stoffhose `caster_pants_02` (MetaHuman-Maß)
  in Blender unter dem Knie geschnitten, an das MetaHuman-Skelett gebunden und mit den Skin-Gewichten der Haut versehen (Paket-Skelett und
  -Gewichte ließen sie in der Spielhaltung nach vorn wandern und am Bund gegen die Haut rutschen), Bund 2 cm höher und auf die Haut gelegt (vorn/seitlich 3 mm, hinten 12 mm; Körper-FBX nötig)
  (`Tools/blender/kleidung_bruche_knie.py`, Einbau `kleidung_setup.py bruche_knie`). Material `MI_AshBruche_Leinen`: Albedo neutral weiß +
  „R: Primary“ = Leinen linear 0,50/0,37/0,21 (die Paket-Albedo ist fast schwarz, Tönung darauf gäbe nur Schlamm). Bei angelegter Hose
  schaltet `AC_AshKleidung` Platz 0 auf `M_AshUnsichtbar`; ohne Hose liegt die Maske `T_AshClothMask_Knee` (Becken, Oberschenkel, Bauch
  z 49 bis vorn 110 / seitlich 111,5 / hinten 113 der Ruhelage, je 1 cm unter der Bundkante) auf `AshMask_Legs`. Ungenutzt daneben: `SK_AshBruche` (Epic-Umbau), `MI_AshBruche_Cultist`.
- **Hautfarbe ohne gemalte Unterwäsche**: `MI_Body_Baked` → „Basecolor Baked“ = `T_AshBody_BC` (Kopie von `T_Body_BC`, Unterwäsche mit
  Hautfarbe übermalt: `kleidung_setup.py haut_export` → `python Tools/archiv-altes-ash/kleidung_haut_unterwaesche.py` → `kleidung_setup.py haut_import`).
  Das Epic-Original bleibt unangetastet. Die Bereichsmasken bleiben für richtige Kleidung und Rüstung.
- **Körper nicht in der Strahlverfolgung**: `CharacterMesh0` in beiden Spieler-BPs hat `Visible in Ray Tracing` aus (`kleidung_setup.py
  koerper_rt`). Sonst nimmt Lumens Hardware-Strahlverfolgung per Maske ausgeblendete Haut als festen Körper und Kleidung direkt davor
  (der Bund der Bruche) wird dunkel.

**Neues Kleidungsstück in sechs Schritten**
1. Modell als Skelett-Modell mit MetaHuman-Knochennamen (ROG-Teile vom UE5-Manny gehen direkt; Prüfung `kleidung_setup.py skelett`). Liegt es
   als FBX mit mehreren Skeletten vor (Lederrüstung), erst in Blender zerlegen (`Tools/blender/kleidung_leder_export.py` als Muster) und per
   Interchange mit `metahuman_base_skel` importieren (`kleidung_setup.py leder_import` als Muster).
2. Gegenstand in `ash_items_slice.csv` (Vorlage mit passendem ESRPG-Platz: Equipment_TShirt/Body, Equipment_Pants, Equipment_LeatherShoes),
   Rezept in `ash_recipes_slice.csv` + `ash_recipe_info.csv`, Beute in `ash_loot_slice.csv`; `apply_items.py Zeile`, `apply_recipes.py Zeile`,
   `apply_loot.py Ash_Debug_Kleidung`, `apply_crafting_lists.py`.
3. Zeile in `ash_kleidung.csv`: Platz, Modell, Maske (welche Körperbereiche das Stück bedeckt), eigene Materialinstanz, falls Farbe abweicht.
4. `apply_kleidung.py`, dann `--check`.
5. Play-Prüfung `ue_remote.py "G:/Game/Tools/archiv-altes-ash/check_kleidung.py alle" --project Ash` (Ergebnis in `Ash/Saved/Logs/Ash.log`, Zeile
   `ASH-KLEIDUNGCHECK PASSED alle`). Falle: direkt nach neuen DT_Items-Zeilen kennt der erste Play-Lauf die Zeile noch nicht – zweiter Lauf.
6. Bild im Spiel (Vorlage `scratchpad/play_bild.py` im Plan-Stand) und Eintrag in STAND.

**Fallen**
- Der einzelne Opacity-Mask-Pin des Epic-Hautmaterials wirkt nicht (Materialattribute gebündelt); `M_AshSkinBaked` bündelt mit Break/Make neu.
- Masken-Texturen als TC_MASKS, Sampler „Masks“, sonst nimmt UE die Standardtextur. Körper-UV liegt in Kachel 1002.
- `SkeletalMesh.skeleton` und `sockets` sind per Python nicht schreibbar; Sockel kopieren über `new_object` + `set_socket_parent` + `add_socket`
  + `rename_socket` + `set_socket_local_transform`.
- `export_geometry` des MetaHuman-Plugins immer mit `project_path`, sonst schreibt es nach `/Game/MetaHumans` und überschreibt.
- Dunkle Kleidung dicht vor maskierter Haut = Lumen-Hardware-RT (Probe: `r.Lumen.HardwareRayTracing 0` oder `r.RayTracing.Geometry.SkeletalMeshes 0`
  im Play, dann ist es hell). Nicht Material, Normalen, AO oder Tiefen-Vorlauf; `r.EarlyZPass` wirkt erst bei neuer Szene.
- In Play lädt `EditorAssetLibrary.load_asset` nichts (gibt None zurück, ohne Fehler): für Proben `unreal.load_object(None, "Pfad.Name")` nehmen.


## 54. Charakter-Erstellung – Köpfe im MetaHuman Creator backen (25.10.)

Die Figur-Erstellung wählt aus fertigen Köpfen (Plan `docs/superpowers/plans/2026-10-25-charakter-erstellung-teil1.md`). Jeder Kopf ist ein
eigenes MetaHuman-Character-Asset mit dem Körper von `MH_Ash_M` und wird **ohne Haar, Brauen, Bart und Schnurrbart** gebacken, weil Epic die
Frisur sonst ab Detailstufe 2 in die Hauttexturen malt (Lehre 30.09., §… Haare). Köpfe backt S7even von Hand, nicht per Skript: das Laden einer
Vorlage per Skript hat den Editor am 25.10. abstürzen lassen (Speicher).

**Vorher:** alles speichern, keine Play-Sitzung, Lager-Editor zu (Speicherlast).

**Je Kopf (K1 = heutiger Kopf, K2–K4 = neue):**
1. Content Browser `/Game/Ash/Characters/MetaHumans/` → Rechtsklick auf `MH_Ash_M` → *Duplicate* → nach `Koepfe/` ziehen, Name `MH_Ash_M_K2`
   (für K1 ebenfalls duplizieren: `MH_Ash_M_K1`, Kopf unverändert lassen).
2. Doppelklick öffnet den MetaHuman Creator (lädt ~30 s die Textur-Synthese).
3. Reiter **Head** → Galerie *Presets* → Vorlage anklicken → nur den Kopf übernehmen (Body bleibt wie er ist; wenn der Creator fragt, „Head only“).
   Feinheiten (Blend, Hauttextur, Alter) nach Geschmack; Hautton auf dem Mittelwert lassen, den stellt das Spiel über `AshSkinTint` ein.
4. Reiter **Hair**: Hair = *None*, Eyebrows = *None*, Beard = *None*, Mustache = *None*. Eyelashes bleiben.
5. **Assemble** (oben rechts) → Qualität *Optimized* (wie `MH_Ash_M`), Ziel `Content/MetaHumans/MH_Ash_M_K2/`. Warten, bis das Protokoll
   „MetaHuman … assembled“ meldet. Speichern (Strg+Shift+S).
6. Creator schließen, nächsten Kopf.

**Danach (Claude):** `Tools/archiv-altes-ash/figur_bindungen.py` baut je Kopf die Groom-Bindungen, `apply_figur.py` spielt die Köpfe in die Listen ein,
`check_player_hair.py` prüft, dass auf keiner Stufe gebackene Frisur sichtbar ist. Die Gesichts-Meshes liegen unter
`/Game/MetaHumans/MH_Ash_M_K<n>/Face/SKM_MH_Ash_M_K<n>_FaceMesh`; in `ash_figur_teile.csv` steht je Kopf eine Zeile `Kopf_K<n>`.

## 55. Charakter-Erstellung – wo stelle ich was ein? (25./26.10.)

- **Teile und Farben:** `Tools/ash_tables/ash_figur_teile.csv` (Kopf/Haar/Bart/Brauen; Reihenfolge = Index, 0 = Standardfigur),
  `ash_figur_farben.csv` (Hautton p1 Rot/p2 Helligkeit als Multiplikator „Basecolor Global Multiply Post-Bake“; Haarfarbe p1 = `hairMelanin`, p2 = `hairRedness` von Epics `M_hair_v4`, dieselben Werte gehen auf Ombre/Highlights/Region; Augen p1 = „Iris Primary Color Hue“ auf den eigenen Instanzen `Player/Figur/MI_AshEye_L/R` (Epics gebackene Augen ignorieren Hue; Skala: 0,05 Blau, 0,2 Graublau, 0,4 Grün, 0,6 Bernstein, 0,8 Braun), p2 = „Iris Primary Color Value“), `ash_figur_grooms.csv` und
  `ash_figur_bindungen.csv` (von `figur_grooms_build.py` geschrieben). Einspielen: `ue_remote.py "Tools/ash_tables/apply_figur.py"`, prüfen `--check`.
- **Neue Frisur/Bart/Brauen:** Zeile in `ash_figur_teile.csv` (Plugin-Groom `/MetaHumanCharacter/Optional/Grooms/GroomAssets/…`), dann je Kopf
  `ue_remote.py "Tools/archiv-altes-ash/figur_grooms_build.py K1 Haar_Neu" --timeout 900` (Creator-Build ≈ 2 min, Editor-Speicher beachten), dann `apply_figur.py`.
- **Neuer Kopf (DNA-Weg, 26.10.):** Im Creator bringt eine Vorlage ihren **Körper** mit, der Hals des gebackenen Gesichts passt dann nicht an den
  gemeinsamen Körper (Absatz/Kragen an der Schulter). Deshalb: Vorlagen-Kopie `Koepfe/MH_Ash_M_K<n>_alt` (Gesicht im Creator wählen: Remove Rig →
  Presets → Create Full Rig → speichern), dann `ue_remote.py "Tools/archiv-altes-ash/figur_kopf_dna.py K<n>_alt K<n>"` (exportiert die Kopf-DNA, legt K<n> als Kopie von K1
  an, importiert nur die Gesichtsform, riggt automatisch). Prüfmaß: `SKM_…_FaceMesh` Halsansatz (Bounds unten) = 146,79 wie K1. Danach wie bisher:
  `figur_koepfe.py K<n>` (Optimized/High, ohne Haar; schreibt die Wimpern-Zeile „Kopf_K<n>+Wimpern“ in Bindungs- und Groom-Tabelle), Zeile `Kopf_K<n>` in die Teile-Tabelle,
  alle Grooms per `figur_grooms_build.py K<n>` (15 Builds ≈ 22 min). **Höchstens ~15 Creator-Builds je Editor-Sitzung**, danach Editor neu starten: bei Build 28 war am 26.10.
  der Grafik- und virtuelle Speicher voll (Absturz). Vorher Opera/Lager-Editor schließen. Der Schnurrbart der Standardfigur bleibt K1-gebunden und wird bei jeder Wahl abgeschaltet.
- **Standardfigur:** `Tools/archiv-altes-ash/figur_standard_kahl.py` (K1-Gesicht, Grooms aus `MH_Ash_M/Grooms` mit Bindungen `Std_*_K1`).
- **Fenster:** `Tools/add_figur_menu.mjs alles` (Elemente, Bauteil-Helfer, Funktionen) + `setup_figur.py speichern_menu`; Bühne in der
  Menü-Karte `setup_figur.py buehne` (FigurPlatz, CamFigur, Lichter). Kamera-Stellungen stehen in `FigurGesicht` (Ganz −420/−110/10 FOV 50, Gesicht −150/−16/84 FOV 30; Kopfknochen z ≈ 72); feste Belichtung EV100 0,5 über `BelichtungFigur` in der Menü-Karte.
- **Übergabe ins Spiel:** keine eigene Replikation. Das Fenster schreibt die Wahl in ESRPGs `UI_MainMenu.HairTypeIndex/HairColorIndex/PantsColorIndex/SkinColorIndex`
  (je zwei Felder: Index·100+Index), ESRPG trägt sie in die Spielerdaten, repliziert und speichert sie; `AC_AshFigur.Abgleich` liest sie alle 0,5 s.
  Die vier ESRPG-Listen an `BP_AshPlayerCharacter` haben 800 Einträge (`figur_esrpg_listen.py`), sonst verwirft ESRPG die Indizes.
- **Prüfungen:** `bash Tools/run_check.sh "Tools/check_figur.py <standard|teile|unbekannt|ich_sicht|datei|respawn>" ASH-FIGURCHECK`,
  `bash Tools/run_check.sh Tools/archiv-altes-ash/check_figur_menu.py ASH-FIGURMENU` (lädt die Menü-Karte, danach zurück), `check_player_hair.py`.
- **Server-Ereignis von Hand (Teil 2, 26.10.):** Werkzeuge und DSL können kein Custom Event mit typisierten Pins oder Server-Flag anlegen. Einmalig im
  Editor: `AC_AshFigur` öffnen (Content Browser `/Game/Ash/Characters/Player/Figur/`, Doppelklick) → Reiter *Event Graph* → Rechtsklick auf freie
  Fläche → *Add Custom Event…* → Name `ServerSetzeFigur` → Knoten anklicken, rechts im *Details*-Fenster: unter *Inputs* mit **+** zwei Eingänge:
  `NeueWahl` Typ **Name**, Container auf **Array** (Symbol neben dem Typ), und `NeuerName` Typ **String**; unter *Graph*: **Replicates = Run on Server**,
  **Reliable** anhaken. Oben *Compile*, dann *Save*. Den Knotenkörper leer lassen, den füllt `add_figur.mjs rpc`. **Danach Blueprint-Fenster
  schließen und den Editor neu starten (`Tools/archiv-altes-ash/editor_neustart.sh`), erst dann die Werkzeuge laufen lassen:** nach einem Handgriff mit Speichern
  halten die Werkzeuge das alte Objekt, können keine Knoten mehr anlegen und leeren dabei die Funktion, die sie neu schreiben wollten (26.10.,
  Ereignisgraph und Abgleich verloren, Datei aus dem Commit geholt). Außerdem muss das Bauteil replizieren (Class Defaults → *Component
  Replicates*, `setup_figur.py replikation`), sonst kommen weder Wahl noch Server-Aufruf beim anderen an. Koop-Prüfung: `check_figur_koop.py`.
- **Teil 2, Auflagen (26.10.):** Gesichtsmaterial `Figur/Material/M_AshFaceBaked` (Kopie von Epics `M_skin_unified_baked`, Ash-Schicht nach Break/Make:
  Masken `AshFreckles/AshTattoo/AshScar/AshDirt` + Stärken, `AshTattooColor`, `AshAge`), je Kopf `MI_AshFace_K<n>` (Spalte `material` in der Teile-Tabelle);
  Körper `M_AshSkinBaked` hat `AshDirt`. Masken: `Tools/archiv-altes-ash/figur_masken.py export` (Epics Regionen/Rauschen/Sommersprossen als PNG), `Tools/archiv-altes-ash/figur_masken_bauen.py`
  (PIL; feste UV-Lagen, Epics Regionsbilder haben weiße Eckmarken), `figur_masken.py import` nach `Figur/Masken` (TC_Masks). Material bauen:
  `Tools/archiv-altes-ash/figur_material.py gesicht|koepfe|koerper|check`. Zeilen Narbe/Tätowierung/Sommersprossen/Alter/Schmutz = Teile-Tabelle (`asset` = Maske,
  `staerke`); `Anwenden` setzt Texturen über die dynamischen Instanzen (`SetzeMaske`), weil es `SetTextureParameterValueOnMaterials` am Mesh nicht gibt.
  Alter: Haar-Melanin/Rötung aller Schichten mit Stufe³ Richtung 0,12/0 (halbe Werte wirken blond), Haut `AshAge` + „Micro Skin Normal Strength“.
  Die Geschlechts-Zeile heißt im Fenster `FRowG` (Zeile 8 ist Narbe).
- **Texte des Figur-Fensters:** `python Tools/archiv-altes-ash/figur_texte.py` schreibt `fig_*` (Beschriftungen, Knöpfe) und `figv_<row>` (alle Teile-/Farben-Zeilen, name_de/name_en)
  nach `ash_ui_strings.csv`; dann `setup_ui_style.py`, `lokalisierung.sh sammeln`, `po_fuellen.py`, `lokalisierung.sh uebersetzen`. Neue Zeile in der
  Teile-/Farben-Tabelle = figur_texte.py erneut laufen lassen, sonst zeigt das Fenster „MISSING STRING TABLE ENTRY“.
- **DSL-Lehren:** Funktionen mit Ablauf-Pin immer `bind`en, nie inline; eine positionale Rückgabe-Liste; `MakeArray` nur ein Pin (Clear+Add);
  kein `%` (Floor + Differenz); eigene Ereignisse ohne typisierte Parameter; `Set*ParameterValueonMaterials` statt MID-Casts.

## 56. Himmel und Wetter (UDS) – wo stelle ich was ein? (Kapitel 12, 27.10.)

- **Wer führt:** Unser Wettermanager (`BP_AshWeatherManager`) bestimmt Uhrzeit und Wetter und blendet über. Ultra Dynamic Sky zeigt nur, was er sagt. Wetter-Vorlagen, Zufallswetter und die eigene Uhr von UDS bleiben aus.
- **Auf eine Karte bringen:** `Ultra_Dynamic_Sky`, `Ultra_Dynamic_Weather` und `BP_AshSkyDriver_UDS` setzen und die alten Himmel-Actors (DVS, `BP_AshSkyDriver_DVS`, Höhennebel) entfernen. Probekarte: `L_AshTests_UDS`.
- **Stärke der Umrechnung:** `BP_AshSkyDriver_UDS` → Klassenstandard, Kategorie Ash|Tuning:
  - `CloudScale` (Bewölkung → UDS 0–10, Standard 10)
  - `PrecipScale` (Regen und Schnee → 0–10, Standard 10)
  - `FogScale` (Wetter-Nebel → 0–10, Standard 100)
  - `FogBase` (Dunst bei klarem Wetter, Standard 0,5)

  Werte setzt `Tools/archiv-altes-ash/setup_uds_driver.py`.
- **Nicht in UDS umstellen:** „Animate Time of Day“ und die „Manual Override“-Haken an Ultra Dynamic Weather. Beides stellt der Treiber beim Start selbst ein.
- **Prüfen:** `Tools/run_check.sh Tools/archiv-altes-ash/check_weather_uds.py ASH-UDSCHECK` (Host und Mitspieler). Bildzeit je Wetter: `Tools/archiv-altes-ash/probe_uds.py`.
- **Echte Sonne (27.10.):** Ultra Dynamic Sky läuft mit „Simulate Real Sun/Moon/Stars“ (51° N, 10° O, Zeitzone +1, Sommerzeit an). Werte setzt `Tools/archiv-altes-ash/setup_uds_sky.py`. Das Datum je Jahreszeit stellt der Treiber ein (`SeasonMonth` 4/7/10/1, `SeasonDay` 15).
- **Tag und Nacht im Wettermanager:** `BP_AshWeatherManager` → Ash|Tuning:
  - `SeasonSunrise` / `SeasonSunset` (Frühling, Sommer, Herbst, Winter; Herbst 7,69 / 18,5)
  - `NightAfterSunset` / `NightBeforeSunrise` (Dämmerung, 0,6 h)
  - `MorningLength` / `EveningLead` (Tagesabschnitte für den Wetterwechsel)
  - `SleepAfterSunset` (Schlafen ab 1 h nach Sonnenuntergang)

  Aufwachen ist bei Sonnenaufgang. Ändert sich Breite oder Datum, die Sonnenzeiten neu berechnen (Formel im Kommentar von `Tools/archiv-altes-ash/setup_sun_times.py`) und beide Stellen gleich halten.
- **Bilder:** `Tools/run_check.sh Tools/archiv-altes-ash/shots_uds.py ASH-UDSSHOTS` → `Ash/Saved/UdsShots`.
- **Lange Dämmerung:** `BP_AshWeatherManager` → `TwilightSlowdown` (Uhr in der Dämmerung langsamer, 1,35) und `TwilightSunSide` (wie weit die Dämmerung in den Tag reicht, 0,5 h).
- **Polarlicht:** `BP_AshSkyDriver_UDS` → `AuroraChance` (0,125 ≈ jede zwölfte Nacht), `AuroraStrength`, `AuroraMaxOvercast`. An Ultra Dynamic Sky muss „Use Auroras“ an sein. Stand 27.10.: Der Wert kommt an, das Polarlicht ist aber noch nicht zu sehen.
- **Wolken und Nebel:** immer Stufe „hoch“ (Volumenwolken, Volumennebel; S7even 27.10.: keine eigene Einstellung). Auf einer neuen Karte mit `Tools/archiv-altes-ash/set_uds_quality.py` stellen.
- **Morgennebel:** `BP_AshSkyDriver_UDS` → `MorningFogUDS` (Stärke auf dem UDS-Nebel 0–10, 5) und `MorningFogRainCut`. Zeitfenster und Häufigkeit erbt er vom Grund-Treiber (`MorningStart`, `MorningFullFrom`, `MorningFullTo`, `MorningEnd`, `MorningChance`, `MorningSeason` in `BP_AshSkyDriver`).
- **Nebelbank am Boden:** Ultra Dynamic Sky → „Render Ground Fog (Fog Above Distance Fields)“ an, „Ground Fog Extinction (Foggy)“ 3,5 (Dichte der Bank bei vollem Nebel), „Foggy Height Fog Falloff“ 0,03. **„Ground Fog Extinction (Manual)“ muss 0 bleiben:** Weil der Treiber den Nebel von Hand vorgibt, läge die Bank sonst immer da. Werte setzt `Tools/archiv-altes-ash/setup_uds_sky.py`.
- **Abendnebel:** `BP_AshSkyDriver_UDS` → `EveningFogUDS` (Stärke, 4), `EveningFogChance` (0,4 × Jahreszeit-Faktor `MorningSeason`), `EveningFogRise`, `EveningFogEnd`, `EveningFogFade` (Stunden ab Sonnenuntergang).
- **Ferne Gewitterzellen** (Ultra Dynamic Weather → „Enable Radial Storm Spawning“) bleiben aus. Sie ziehen auf den Spieler zu, und jeder Rechner würfelt eigene (Probe 27.10.).

## 57. Testgelände: Essens-Bereich „Essen und Feld“ (27.10.)

Ort: `L_AshTests_V2`, Hof 7 Essen. Im Outliner Ordner
`V2/Umzug/07_Essen/Ash_Test_Essen`, alle Namen `Ash_Test_Essen_*`. Blick vom Hoftor in den Hof, alles liest sich von links nach rechts:
- **Drei Tische** mit echten Gegenständen (aufheben möglich, beim nächsten Play-Start wieder da): Fleisch 729/730/748/752, Fisch 556/701/558/754,
  Ei 749, gekochtes Ei 172, Mais 199. Die Nummern (Lager-Karte Essen) stehen an der Tischkante.
- **Dahinter am Boden:** Rübe, Paprika, Kohl in Körben, Kürbis auf einer Kiste, Maisschrot-Sack.
- **Feld:** je Pflanze eine Reihe (vorn Paprika, Rübe, Kohl, Kürbis, hinten Mais), von links Stufe 1, Stufe 2, reif, geerntet. Die Spalte **„reif (ernten)“**
  sind echte **wilde Sammelpflanzen** (`BP_AshCollectable_Crop_*`, E erntet, nach 20 min wieder da); die übrigen Spalten sind feste Modelle zum
  Vergleichen, sie wachsen nicht. Rübe und Kohl haben kein Geerntet-Modell („verschwindet“).
- **Kochen und Anbau** (28.10., Ostseite des Bereichs): Lagerfeuer, Kiste „Zutaten, Samen, Dünger, Beete“ (Beute-Zeile `Ash_Debug_Essen` in `Tools/ash_tables/ash_loot_slice.csv`, nach jedem Play-Start wieder voll) und drei leere Beete klein/mittel/groß. Säen: Samen in die Hand, auf das Beet zielen. Pflanzen wachsen 5 min; mit Dünger 20-mal schneller (3 min lang). Vorab pflanzen geht im Editor nicht (ESRPG gibt Wachstum und Beet-Verweis nur im Blueprint frei).

Ändern: direkt auf der Karte im Editor, danach speichern. `Tools/archiv-altes-ash/place_essen_bereich.py` bricht ab, es läuft nur noch auf einer Karte, die es nicht mehr gibt.
Die rote Linie über jedem Gegenstand ist die Bodensuche von ESRPG `BP_Item` im Editor.

**Wilde Feldfrüchte** (Mais, Rübe, Kürbis, Paprika, Kohl) sind Sammelpflanzen wie Flachs und Hanf: `Tools/archiv-altes-ash/pflanzen_setup.py` (Einträge `Crop_*`;
`bauen Crop_Corn,…` baut nur diese), Beute `Ash_Wild_*` in `Tools/ash_tables/ash_loot_slice.csv` (wie ESRPG-Wildmais: 1–2 bzw. 2–4 Stück, 33 % Samen).
Fürs Tal: Foliage-Typen `FT_AshCollectable_Crop_*` in `Ash/Items/Resources` mit dem Foliage-Werkzeug malen; beim Spielen werden sie zu Sammelpflanzen.

**Leistung der Feldpflanzen fürs Tal** (gemessen 28.10.): alle Ultimate-Farming-Pflanzen sind Nanite, ein LOD, 540–990 Eckpunkte, 1–3 Materialien. Foliage-Typen ohne Schatten, Ausblenden Mais/Kürbis 80–100 m, Rübe/Paprika/Kohl 60–80 m, Dichte 15. Das ist günstig; mehr sparen nur kleinere Ausblend-Abstände (Foliage-Typ öffnen → Cull Distance). Größe der Modelle: Mais 3,6 m hoch, Kürbis 2,8 m breit, Kohl 2 m breit, Rübe 1,1 m, Paprika 0,6 m.

**Abstand wilde Tiere (02.11.):** `BFL_AshWorld` → Funktion `AshFernAbstand` (100 m, Erscheinen beim 0,8-fachen = 80 m), oder Wert in `Tools/archiv-altes-ash/setup_fern_abstand.py` ändern und das Skript laufen lassen. Herden und Reviere übernehmen ihn beim Start, die Radien an einzelnen Herden wirken nicht mehr. Banditenlager: eigene Werte am Lager.

## 58. Bauteile House Forge – wo stelle ich was ein? (Kapitel 6 Bauen, 28.10.)

Alle 125 Bauteile (Stroh/Primitiv 47, Holz 39, Stein 39) kommen aus **einer** Quelle: `Tools/hausteile_plan.py` (Formen, Kosten, Gewicht, Haltbarkeit, Aufwerten, Korrektur, Andockpunkte). Plan: `docs/superpowers/plans/2026-10-27-bauteile-house-forge.md`, Messwerte: `docs/analysis/2026-10-28-bauteile-vorabpruefung.md`.

| Was | Wo | Hinweis |
|---|---|---|
| Modelle | `Content/Vendor/HouseForge_01/Meshes/{Primitive,Wood,Stone}` | Drehpunkt an der Rasterecke; nicht verschieben, die Korrektur steht in der Tabelle |
| Klassen (je Form eine, alle Stufen teilen sie) | `Content/Ash/Systems/Building/BP_AshBuild_<Teil>` | Kind der ESRPG-Bauklasse; Andockpunkte `Ash…Socket<n>` (Tags `BuildComponent` + Dockname) und `SnapSettings`; Modell-Bauteil repliziert |
| Modell, Korrektur, Haltbarkeit, Aufwerten je Stufe | `DT_BuildingObjects`, Zeile `Building_Modular_<Teil>` (alte Holz-/Steinteile) bzw. `Building_Ash_<Stufe>_<Teil>` | **CorrectMeshTransform nie neutral** (ESRPG setzt sie sonst beim Aufwerten nicht neu) |
| Aufwertkosten | `DT_Blueprints`, `Modular_Stone_<Teil>` bzw. `Ash_Upgrade_<Stufe>_<Teil>` | Unterschied der Herstellkosten |
| Herstellen | Rezepte `Ash_Recipe_Build_[Prim_|Stone_]<Teil>` | Stroh aus der Hand (Liste Character), Holz Werkbank, Stein Steinmetzbank (Liste MasonBench) ab Beruf Holz 2 |
| Fenster-Gruppen | `Tools/add_windows.mjs` `GROUPS`/`GroupOf` | 11 „Treppen und Rampen“, 12 „Kleinteile“; nur `ONLYFN=EnsureFrames,GroupOf,RegroupRecipes … add_windows.mjs hud` |
| Prüffeld „Platz frei?“ (Bauteil `BuildCollision` der Klasse) | `KOLLISION` in `Tools/hausteile_plan.py` → `setup_hausteile.py` | Wände, Fensterwände, Türrahmen, Schrägwände, Balkenrahmen: 95 × 5 × 80 (halbe Maße); größer, und die dicken Nachbarwände sperren Ecke und Stapel. Treppen 95 × 95 × 145 – Höhe wie ESRPG, darum keine Treppe unter einer Decke (Deckenfeld frei lassen) |
| Teil bleibt beim Abriss seines Halters stehen | `NACHBARBOX` in `Tools/hausteile_plan.py` → Bauteil `AshNachbarBox` (`setup_hausteile.py <form>`) | ESRPG sucht beim Abriss Nachbarn nur in einer Box um die Grenzen des Halters (`GetSnappedObjects`). Hat das Modell darin keine Fläche, wird das Teil nicht neu geprüft. Die Kiste ignoriert alle Kanäle, stört also weder Prüffeld noch Strahl. Prüfung: `check_hausteile.py formen <Stufe> 1/2` und `2/2` |
| Überstand neben Decke und Dachende | `ignoriert` der Form in `FORMEN` (`Tools/hausteile_plan.py`) → `IgnoredBuildingTypes` | Die Decke ragt durch die Wand ins Prüffeld, das Stein-Dachende ebenso; beide stören den Überstand nicht mehr |
| Strohbüschel auch auf der Landschaft | `PlacedOnLandscape` an der Klasse, setzt `Tools/setup_hausteile.py` für alle Bodenobjekte der Bauteile | ESRPG erlaubt Bodenobjekte sonst nur auf gebautem Boden |
| Name im Setz-Hinweis | Spalte `Name` der Bauzeile in `DT_BuildingObjects` | `WBP_AshPlaceHint.Refresh` (`Tools/add_windows2.mjs`) |
| Läden und Fenster mit E: Winkel und Griff | `LADEN` in `Tools/hausteile_plan.py` → `setup_hausteile.py <form>`; oder direkt am Bauteil `AshLaden` (Standardwert `Weg`, Grad nach außen) und `AshGriff` der Klasse | `AshGriff` ist die unsichtbare Kiste für den E-Strahl (Visibility und Kamera: Die Schulterkamera stoppt davor, sonst träfe mit dem Rücken zur Wand jeder Strahl den Laden). `Spiegeln` kehrt den Winkel um, wenn das Modell um 180 Grad korrigiert ist (Stroh-Fenster) |
| Schnittstelle einer neuen Laden-Klasse | `Tools/archiv-altes-ash/add_schnittstelle.mjs BPI_InteractionObject <Pfad>` oder von Hand: Blueprint öffnen, Class Settings, Implemented Interfaces, Add | Python kann sie nicht eintragen; `setup_hausteile.py` legt sie beim Neuanlegen nicht an, `check_hausteile.py klassen` meldet es. Danach `Tools/add_laden.mjs laden` |
| Stall: Türen und Läden | `AC_AshStallTuer` (Bauteil `AshTueren` in `BP_AshStall`), `Weg` je Teil in der Reihenfolge `Beweg0..9` | Doppeltüren 6/7 und 8/9 schalten zusammen (`AshStallE`). Obere Läden tragen den Merker `AshWeit`: E reicht dort 6 m (`BP_InteractionComponent.AshReichweite`), sonst 3 m |
| Treppe außen am Fundament | `ANDOCK` in `Tools/hausteile_plan.py`: `AshStairsSocket` (Treppe) und `AshStairsHalfSocket` (halbe Treppe) am Fundament (Mitte + je Seite ein Feld davor), am Dreieck-Fundament (je Seite ein Feld davor, keine Mitte) und an der Decke (Mitte) | außen oben bündig mit der Fundament-Oberkante (ganze Treppe 300, halbe 150 unter der Mitte), Rest steckt im Boden; ESRPG nimmt den Punkt, der dem Zielpunkt am nächsten liegt: auf die Seitenfläche zielen = außen, auf die Oberseite = innen; doppelte und lange Treppe nur innen (ESRPG-`StairsSocket`) |
| Treppe nach unten (02.11.) | `ANDOCK` in `Tools/hausteile_plan.py`: `AshStairsSocket`, `AshStairsHalfSocket`, `StairsSocket` an `ceiling`, `ceilingtri` (je Seite ein Feld davor) und am unteren Ende von `stairs`, `stairshalf`, `stairsdouble`, `stairslong`; danach `setup_hausteile.py <form>` | Auf der Decke zählt der waagerechte Abstand zur Mitte doppelt (`Tools/archiv-altes-ash/setup_treppe_decke.py`, überschreibt `GetNearestSocketTransform`): ab rund 70 cm von der Mitte hängt die Treppe an der Seite, davor steht sie auf der Decke. Allein die Lage entscheidet über die Stütze, darum zwei Sperren gegen Kreise nach einem Abriss: Hängepunkte an der Decke 3 cm tiefer (−143 statt −140), Fußpunkte an der Treppe 3 cm höher (−297 statt −300), und eine Treppe trägt eine Decke nur, wenn sie selbst auf einem Fundament oder einer Deckenmitte steht (`AshTreppeSteht` in `Tools/setup_decke_stuetze.py`). Nachrechnen ohne Editor: alle Bauten aus wenigen Teilen auf Kreise prüfen, Prüfung im Spiel `treppe2`. Treppen lesen ihre Andockpunkte frisch aus den Bauteilen (`GetSocketTransforms`), sie folgen also dem Hammer |
| Tür: Seite und Drehen (02.11.) | `KORREKTUR` und `VERSCHIEBEN` für `doorway`, `doorwayarc`; `drehen` für `door`, `doorarc` in `Tools/hausteile_plan.py`; Logik `Tools/archiv-altes-ash/setup_tuer_drehen.py` | Alle Wandsockel zeigen mit +y nach außen, die Rahmen-Korrektur dreht das Modell darum um 180 Grad: Die Tür öffnet nach innen wie in den Fertighäusern. Seit 03.11. bleibt der Rahmen stehen: Mausrad (Vorschau), Setzen von hinten und Hammer auf die Tür stellen nur die Tür auf die andere Seite. Dazu die Variable `AshGedreht` (RepNotify) im ESRPG-Rahmen `BP_Building_DoorFrame`, `OnRep_AshGedreht` legt `DoorAxis` auf die andere Seite der Öffnung und dreht `DoorSocket` um 180 Grad. Die Seite liest die Tür beim Anhängen (auch nach dem Laden) aus ihrer gespeicherten Lage. Hammer auf den Rahmen dreht weiter den Rahmen, angehängte Teile (Wand darauf) bleiben stehen. `DoorAxis` setzt die Zeitleiste fest auf 180 bis 80, darum dreht `DoorSocket` die Tür zurück. Nach Änderung auch `apply_hausteile.py` (Spalte CorrectMeshTransform) |
| Treppe begehbar | `LAUFRAMPE` in `Tools/hausteile_plan.py` → Bauteil `AshLauframpe1` in `BP_AshBuild_Stairs` | House-Forge-Kollision der ganzen Treppe ist 45°, die Figur läuft nur bis 44,8° (`BP_AshPlayerCharacter` → Character Movement → Walkable Floor Angle); Modell ignoriert Pawn, unsichtbare Kiste mit knapp 44,5° trägt die Figur (seit 03.11., am Übergang zwischen zwei Treppen bleibt so kein Absatz). Halbe, doppelte, lange Treppe sind flacher |
| Neue Andockpunkte (03.11.) | `ANDOCK` in `Tools/hausteile_plan.py` → `setup_hausteile.py <form>` | Treppe oben an jeder Treppe (3 cm höher als bündig), Kopfband an vier Pfeilerseiten (je 1 cm versetzt, sonst gewinnt immer die erste), Dachüberstand unter beiden Traufen der Dachecke außen, Wand unter jeder Wand (3 cm tiefer), Rampe an beiden Wandseiten oben, an allen Seiten von Decke und Dreieck-Decke und oben an jeder Rampe. Die 3 cm brechen Kreise: Zwei Teile halten sich sonst gegenseitig. `setup_hausteile` legt Punkte an, entfernt aber keine: Wird eine Liste kürzer, die übrigen Bauteile (`<Dock><n>`) von Hand löschen |
| Pfosten und Balken (03.11.) | `FORMEN` `pillar01`, `beam1/2/3`, `KORREKTUR`, `BALKEN_LAENGE` in `Tools/hausteile_plan.py` | Balken = Pfeiler-Modell gestaucht, Ursprung am Fuß, Länge nach +z; waagrecht = Andockpunkt mit Neigung −90 (5. Wert). Je Kind-Andockart ein Punkt am Ende und einer darunter (3 cm Luft), am Pfeilerkopf vier waagrechte Richtungen (5 cm versetzt). Kopf-Richtungen nur am Pfeiler, keine Fuß-Punkte (03.11. abends gestrichen). Balken auch an Fundament-/Decken-Ecken (Punkte wie der Pfeiler), an Wänden (Enden oben, Oberkante, Stütze an der Fläche an Enden und Mitte). `setup_hausteile.py` entfernt überzählige eigene Andockpunkte `<Dock><n>`. Prüffelder (`KOLLISION`): Pfeiler 150–255 cm, Balken 30 cm nach dem Fuß bis 45 cm vor dem Ende, sonst träfe ein liegendes Teil den Gegenpfosten. Modell reicht 5 cm über beide Enden (Stöße ohne Fuge), Punkte bleiben auf ganzen Metern. Kopfbänder, Pfeiler Variante 2 und 3-m-Balken seit 03.11. gestrichen (Klassen liegen noch auf der Platte). Prüfung `check_hausteile.py pfosten <Stufe>` |
| Platz im Gelände (03.11.) | `Tools/archiv-altes-ash/setup_dach_andock.py` `AshPlatzGelaende` (Wandfamilie, Pfeiler, Balken) | ESRPG sperrt Gelände im Prüffeld; jetzt grün, wenn außer Gelände nichts sperrt. Fundament sperrt die Wand weiter; Balken ignorieren Fundamente (Bautyp in `ignoriert`) |
| Rampen auf der Fläche, halbe Rampe (03.11.) | `ANDOCK` `RampSocket`/`AshRampHalfSocket` an Fundament, Decke, Wand, Rampen; `AshRampeDrehen` (Mausrad in der Mitte des Halters) | Halbe Rampe hat eine eigene Andockart; am Fundament stehen die vier ESRPG-Kantenpunkte vorn in der Liste (geerbte Bauteile `RampSocket1`–`4`) |
| Kisten: Beuteliste nach dem Laden (03.11.) | `Tools/setup_kiste_beuteliste.py` → ESRPG `BP_Container_Base` (`GetFormattedVariables_BPI`, `LoadData_BPI`) | Die Zeile der Beuteliste wird als `AshLootRow` mitgespeichert. Nötig, weil ESRPG beim Laden jeden Actor ohne eigene negative SaveID neu erzeugt; die Testkarte hat keinen `BP_LevelUpdater`, das Tal einen ohne Init |
| Halt an Dachecke und für Rampen in der Luft (03.11.) | `Tools/archiv-altes-ash/setup_dach_andock.py` | Überstand und Rampen: `CheckSupport` bleibt der ESRPG-Ablauf, danach `AshUeberstandHalt`: gestützt auch an einem bekannten Punkt eines Nachbarn (Lage auf 2 cm, Liste aus `ANDOCK`). ESRPG-Rampen verlangen sonst Bodenkontakt. Dreiecksdach: `GetSnapTransform` + `AshDreieckDrehen`, am Dach dreht das Mausrad in 90-Grad-Schritten |
| Decke als Balkon (Stützbereich) | `DECKE_STUETZBEREICH` in `Tools/hausteile_plan.py` (610 cm Mitte zu Mitte = geradeaus 2 Felder, schräg 1) → `Tools/setup_decke_stuetze.py` (Funktionen `CheckSupport`, `AshNichtDeckenHalter`, `AshImStuetzBereich`, `RemoveAttachedObjects` in `BP_AshBuild_Ceiling`) | gestützt = Wand, Pfeiler oder Treppe darunter, sonst drei Nachbardecken (ESRPG), sonst höchstens 2 Felder von einer Decke mit eigenem Halter; Abriss nimmt freie Decken mit. Dreieck-Decken behalten die ESRPG-Regel |
| Decke an Pfeiler und Treppe | `ANDOCK` `CeilingSocket` an `pillar01/02` (vier Felder um die Spitze), `stairs`, `stairsdouble`, `stairslong` (Felder rund ums obere Geschoss) | Pfeiler und Treppe zählen als Halter |
| Dach die Schräge hinauf/hinunter | `ANDOCK` `RoofSocket` an `roof`/`roofv2` → `Tools/setup_hausteile.py`, Stützregel `Tools/archiv-altes-ash/setup_dach_stuetze.py` | Dach darunter hält immer, Dach darüber nur mit eigener Wand |
| Bauvorschau: Deckkraft Grün/Rot | `DECKKRAFT` in `Tools/setup_bauvorschau.py` (Parameter `Opacity` in `MI_Can_Build`, `MI_Cant_Build`) | 0,35 = Modell gut sichtbar |
| Bauvorschau vor Haaren | `MM_Build_T` → Details → Translucency Pass = Before DOF (`Tools/setup_bauvorschau.py`) | After DOF malt über die Haare der Figur |
| Test-Kisten Bauteile (`L_AshTests_V2`, Hof 6 Bauen) | Inhalt `Tools/gen_build_items.py` (`kiste()`), Aufstellen direkt auf der Karte | je Stufe alle Teile: Boden/Wände/Dach 20, Rest 10; „Stationen“ = Werkbank, Lagerfeuer, Schmelzofen …; ESRPG füllt eine Kiste erst beim ersten Öffnen |

**Neues Teil oder Wert ändern:** 1. `Tools/hausteile_plan.py` ändern, `python Tools/hausteile_plan.py --pruefen`. 2. Klassen: `ue_remote.py "G:/Game/Tools/setup_hausteile.py [form]"`, Prüfung `check_hausteile.py klassen`. 3. Symbol: `render_icons.py "<Gegenstand>=<Modellpfad>"`. 4. `python Tools/gen_build_items.py` und `python Tools/archiv-altes-ash/build_recipe_info.py` (vorher `export_tables.py` im Editor). 5. Einspielen: `apply_items.py <Zeilen>` → `apply_hausteile.py` → `apply_recipes.py <Rezepte>` → `apply_crafting_lists.py` → `setup_crafting.py` → `apply_loot.py Ash_Debug_Bauteile,Ash_Debug_Bauteile_Prim,Ash_Debug_Bauteile_Holz,Ash_Debug_Bauteile_Stein` → `apply_build_items.py` → `setup_build_refund.py` → `export_tables.py`. 6. Prüfen: `check_hausteile.py tabelle`, `check_hausteile.py kisten` (Play), `check_build_items.py`, `check_recipe_info.py`, `node Tools/archiv-altes-ash/check_disabled.mjs`.

**Form streichen (02.11., Dachende Variante 2):** Zeilen aus `Tools/hausteile_plan.py` nehmen, `--pruefen`. Listen leeren (`apply_streichen.py <csv>`, Muster `ash_dachv2_streichen.csv`), Tabellenzeilen löschen (Muster `Tools/ash_tables/dachende_v2_weg.py`), Zeilen aus den `ash_*`-Quellen nehmen, `export_tables.py`. Erst danach `gen_build_items.py` (holt sonst gelöschte Zeilen aus dem alten Export zurück; schreibt in `ash_items_slice.csv` je Teil ein Komma mehr, dieses Rauschen nicht committen), `build_recipe_info.py`, `build_crafting_list.py`, `setup_build_refund.py`, `setup_crafting.py` (Berufe-Bauteil `AC_AshProfessions`, sonst lernt der Spieler die gestrichenen Rezepte weiter). Prüfen wie oben. Klassen und Symbole bleiben auf der Platte, Löschen nur nach Ja von S7even: Verweise mit `get_referencers` prüfen, dann ohne Play `EditorAssetLibrary.delete_asset` (läuft der Editor seit vor dem Streichen, sind die Pakete noch geladen; 02.11. rund 5 s je Symbol, 25 s je Klasse), danach `git rm` für den Index.

**Play-Prüfungen, je ein kurzer Lauf** (`bash Tools/run_check.sh "Tools/check_hausteile.py <Teil>" ASH-HAUSTEILE`): `treppe Prim|Holz|Stein` (Decke und Treppe nach unten, Zielen, Abriss), `tuer Prim|Holz|Stein [bogen] [koop]` (öffnet nach innen, Mausrad, Hammer, gedreht setzen, Rahmen bleibt), `andock Prim|Holz|Stein` (neue Andockpunkte 03.11.), `kistenladen` (Kisten behalten nach Speichern und Laden Liste und Inhalt), `nachtest Prim|Holz|Stein` (zweiter Nachtest 03.11., echtes Setzen), `pfosten Prim|Holz|Stein` (jeder Andockpunkt der Pfosten und Balken), `steinbank [leer]` (Stein-Weideteile ab Holz 2, Kontrollbild), `kette Prim|Holz|Stein` (Fundament, Wand, Decke, Dach, je Andockart ein Teil, Abriss, Rückgabe), `formen Prim|Holz|Stein 1/2` und `2/2` (jede Form an ihrem Punkt, der Halter findet sie), `aufwerten`, `rueckgabe`, `koop`, `koopbau`, `laden`, `leistung Holz|Stein`, dazu `setzen`, `decke`, `zielen`, `einrasten`, `leiste`, `kisten`.

**Fallen:** `setup_crafting.py` speichert betroffene Blueprints mit, auch fremde ungespeicherte (28.10.: `BP_AshPlayerCharacter`) – vorher die Liste ungespeicherter Pakete prüfen. Teile, die beim Abriss mitfallen, geben seit 28.10. ihre Rohstoffe zurück wie beim Zerstören – an den Spieler, der abgerissen hat (auch bei Abreißen ohne Zerstören; Einsturz durch Schaden gibt nichts): `BP_Building_BaseObject.AshEinsturzErstatten` am Anfang von `CompleteRemove`, `Tools/archiv-altes-ash/setup_einsturz_erstattung.py`, nach `add_build_refund.mjs` erneut laufen lassen. Alte Spielstände laden ihre Bauteile mit den alten ESRPG-Klassen. House-Forge-Wände sind bis 47 cm dick und ragen bis 62 cm unter ihr Feld; das geerbte ESRPG-Prüffeld (130 × 5 × 130) traf deshalb die Nachbarwand (28.10. Handtest, Prüfung `check_hausteile.py setzen` „über Eck/auf der Wand/doppelt“).

**Abstand der Bauvorschau großer Bauten (02.11.):** Werte in `Tools/archiv-altes-ash/setup_bau_abstand.py`: `GROSS` (700 cm Radius, ab da gilt die Regel), `RAND` (250 cm zusätzlich zum Radius), `REICHWEITE` (3000 cm Blickstrahl). Ändern und das Skript im Editor neu laufen lassen, Prüfung `Tools/archiv-altes-ash/check_bau_abstand.py`.

## 59. Kleidung aus dem Lager übernehmen – welcher Weg für welches Paket? (28.10.)

**Grundregel (S7even 28.10.):** Was schon zu MetaHuman passt, kommt **unverändert** ins Spiel. Die eigene Umbinde-Kette ist nur für Teile, die nicht passen.

| Paket | Weg |
|---|---|
| Polyphoria (Modular Rogue, Cultist, Paladin, Asian Armour, Ordner `UE5_Mannequin_meta`), Moore (`*_MH`) | **Original übernehmen** (Schritte unten) |
| ROG, Teil 650 (CGTrader), Fantasy Warriors/Enemies | `Tools/blender/kleidung_umbinden.py`, jedes Teil einzeln prüfen |

**Starre Teile mit vielen Inseln (Teil 650, 02.11.):** `kleidung_umbinden.py … feld` drückt alle Lagen gemeinsam aus der Haut (Feld im Raum statt je Punkt), sonst reißt der Stoff. Leinenhemd: `teile=shirt,bend drehen=180 weite=1.1 seil=1.12 ueber=<Bruche> ueber_bis=1.1 hals=0.008 abstand=0.007 aermel_spiegeln aermel_eng=0.3 feld`. Maske: `kleidung_maske_aus_stueck.py <fbx> <png> 1024 2 gross=1000 hand_frei=0.10 bis_z=1.5 offen=0.07,1.22,1.5`.

**Original übernehmen:**
1. Abhängigkeiten der gewählten Teile im Lager ermitteln (Lager geschlossen, `-run=pythonscript`): Asset-Registry `get_dependencies`, rekursiv, nur harte Verweise. Ergebnis `AshLager/Saved/<paket>_huelle.json`.
2. Diese Dateien **pfadgleich** nach `Ash/Content/` kopieren, dann im laufenden Ash-Editor `EditorAssetLibrary.rename_directory("/Game/<Paket>", "/Game/Vendor/<Paket>")`. Am alten Ort bleiben Doppel liegen: nur löschen, wenn nichts darauf zeigt und das Gegenstück in Vendor existiert.
3. Prüfen: alle Material-Instanzen haben ihre Texturen (kein `None`, alle Pfade in Vendor).
4. Die Teile behalten **ihr Material** (Farben über die Instanzen des Pakets einstellbar) und **ihre Gewichte**. In `Tools/ash_tables/ash_kleidung.csv` direkt auf das Vendor-Modell zeigen, Spalte Material leer lassen.
5. Braucht ein Platz zwei Teile (z. B. Handschuhe + Armschienen auf Hände): in Blender **nur zusammenlegen** (keine Punkte verschieben, keine Gewichte neu rechnen, Normalen behalten), mit dem Skelett des Pakets importieren, Original-Instanzen je Platz zuweisen.
6. Haut-Maske aus dem Original mit `Tools/blender/kleidung_maske_aus_stueck.py` – Blender nur für die Maske, nie für das Modell. Fertige Teile stehen in ihrer eigenen Haltung (Finger!), der Abstandstest allein lässt dann Haut durchstechen: Handschuhe mit `haende`, Hosen mit `knochen=thigh,calf,pelvis` (Haut mit diesem Knochengewicht wird immer ausgeblendet). Prüfung: im Play das Stück ausblenden – darunter darf keine Haut zu sehen sein.

**Prüfen, bevor es „fertig“ ist:** im Spiel Nahbilder von vorn, Seite, hinten, dazu Kopf, Hände, Füße, neben das Lager-Foto legen. Weg für eigene Kamerabilder im Play: im Editor einen `CameraActor` mit Namen `AshFotoKamera` setzen, im Play per Skript vor die Figur stellen und `set_view_target_with_blend` darauf; danach den Kamera-Actor im Editor wieder löschen. (Federarm drehen klappt nicht, die Kamera-Logik überschreibt ihn.)

## 60. Testkarte V2 – wo stelle ich was ein? (28.10.)

Karte `/Game/Ash/Dev/Maps/L_AshTests_V2`: kleines Dorf mit Marktplatz in der Mitte und 15 Räumen. Grundriss, Formen und Umzugsziele stehen in `Tools/testkarte_v2/umzug.json`, die Zeichnung auf der Raum-Seite https://claude.ai/artifact/StH9PxVmaAraMvuFerv1Cu. Entwurf: `docs/archiv/vor-umps/superpowers/specs/2026-10-28-testkarte-v2-design.md`.

| Was | Wo |
|---|---|
| Landschaft neu anlegen (Python kann das nicht) | Landscape-Modus (**Shift+2**) › **Manage › New › Create New**: Material `MI_Landscape_2041` (`Vendor/Brushify/Maps/Fantasy/MaterialOverrides`), Location X −16700 / Y −27700 / Z 0, Scale 100, Section Size 63×63, Sections Per Component 1×1, Components 6 × 7, bei jeder Schicht **+** › Weight-Blended Layer (normal), **Create**, speichern |
| Landschaft vergrößern, von Hand (02.11., rund 100 m nach Westen, Norden, Süden) | Landscape-Modus (**Shift+2**) › **Manage › Add** (Werkzeug „Add Component“): am Rand erscheinen grüne Felder, jeder Klick fügt ein Bauteil 63 × 63 m an (Brush Size größer = mehrere je Klick). Je zwei Reihen an West-, Nord- und Südrand samt Ecken, Ostrand (Meer) nicht: aus 6 × 7 werden 8 × 11 Bauteile. Neue Bauteile liegen flach auf 0, Form und Abfall macht danach `landschaft.py`. Speichern nur die Karte (**Save Current Level**), nicht Save All |
| Teich-Mulde und Malschichten (Gras, Sand, Wald, Erdwege, kein Gras unter Häusern) | `Tools/testkarte_v2/landschaft.py` (wiederholbar; Höhe wird als Rot/Grün-Bytes importiert, flach = 128/0) |
| Häuser, Pflaster, Schilder, Start- und Prüfpunkte `V2_<Raum>_P1`, Himmel | `Tools/testkarte_v2/rohbau.py` (ersetzt nur seine eigenen Teile im Ordner `V2/`, bricht bei fremden Teilen ab) |
| **Feste SaveIDs (03.11.): nach JEDEM Aufstell-Skript** | `Ash_LevelUpdater` (ESRPG `BP_LevelUpdater`) auf der Karte; `ue_remote.py "G:/Game/Tools/testkarte_v2/saveids.py"` (Init, speichert nur die Karte), Prüfung `saveids.py --pruefen` → `ASH-SAVEIDS PASSED` | ESRPG erzeugt beim Laden jeden Actor ohne feste negative SaveID aus Klasse und Lage neu, alles nur am Actor Eingestellte (Herde, Station, Kiste, Sammelpflanze) fällt dann auf den Standard. Neue Actors bekommen erst beim nächsten Init eine Nummer, vergebene bleiben. Vorher 1931 von 1933 ohne Nummer (`saveids_vorher.json`). Play-Prüfung `check_hausteile.py kartenladen` (dieselben Objekte, nichts doppelt, Geerntetes bleibt weg, Gebautes kommt einmal zurück) |
| Häuser aus House Forge (ohne Metall) und Holzgeländer neu setzen | erst `python Tools/testkarte_v2/houseforge_haeuser.py` (Vorlage je Haus, Tür zum Hoftor, schreibt `houseforge_haeuser.json` und die Umrisse in `umzug.json`), dann im Editor `rohbau.py pruefen` (meldet Teile in den Hausumrissen) und `rohbau.py haeuser` (ersetzt nur Häuser und Zäune) |
| Treppen der Fertighäuser begehbar (04.11., „kann nicht in die Häuser laufen“) | Kollision der House-Forge-Treppen ist 45° steil, die Figur läuft nur bis 44,8°. Treppe auf der Karte anklicken › Details › **Collision › Walkable Slope Override**: Behavior **Increase Walkable Slope**, Angle **50**. `rohbau.py haeuser` setzt das bei jedem `*Stairs*`-Teil selbst (10 Treppen auf V2). Prüfung `check_hausteile.py durchgang` (vier Fertighäuser in beide Richtungen, eigenes Haus mit Rampe) |
| Alte Test-Beschriftungen (V2/Umzug) auf Holztäfelchen setzen | `Tools/testkarte_v2/taefelchen.py` (versetzt jede Schrift nur einmal, Merkmal `AshTaefelchen`; neuer Lauf baut nur die Tafeln `V2_Taefelchen_*` neu) |
| Laternen an den Hauptstraßen und am Marktplatz neu setzen | `Tools/testkarte_v2/laternen.py` (Ordner V2/Neu/Laternen; Licht 30 cd, 13 m, ohne Schatten; belegte Plätze werden übersprungen) |
| Torpfosten (zwei Pfähle 2,4 m an den Enden jeder Torlücke) neu setzen | `rohbau.py torpfosten` (ersetzt nur `V2_Torpfosten_*`; Lücke wird wie in `zaun()` aus den ausgelassenen Zaunfeldern berechnet) |
| Raumschilder als Holztafel auf Pfahl (statt schwebender Schrift) neu setzen | `rohbau.py schilder` (ersetzt nur die Schilder aus rohbau.py; Pfahl Medieval Game Environment, Tafel mit Brushify `MI_Wood_DarkBrown`, Schrift auf beiden Seiten) |
| Marktplatz (baubarer Brunnen BP_AshWell, Bänke, 4 Stände mit Fässern, Kiste, Heu) neu setzen | `Tools/testkarte_v2/marktplatz.py` (Ordner V2/Neu/Marktplatz; Stände am Straßenrand, Hofecken liegen bei ±8 m) |
| Waldrand (278 fällbare Bäume am West- und Nordrand) neu setzen | `Tools/testkarte_v2/waldrand.py` (Ordner V2/Neu/Waldrand, Höhe aus `huegel_h` in landschaft.py; erst landschaft.py, dann waldrand.py) |
| Höfe beleben (Requisiten vor den Häusern, Grün außen an den Zäunen) neu setzen | `Tools/testkarte_v2/hofleben.py` (Ordner V2/Neu/Hofleben; setzt nur, was kein vorhandenes Teil berührt, und listet den Rest unter „übersprungen“) |
| Inhalte der alten Karte | Einmalig umgezogen mit `Tools/testkarte_v2/umziehen.py`. Skript und alte Karte sind am 01.11. gelöscht und stehen im Git-Verlauf |
| Kleiderständer, Set-Kisten, Spiegel-Ecke, Kletterstrecke | `Tools/testkarte_v2/neues.py`, Beute-Zeilen `Ash_V2_Kleidung_<Set>` per `Tools/testkarte_v2/beute_kleidung.py` |
| Wasser, Schwimm-Volumen | `Tools/testkarte_v2/teich.py` (Fläche und Volumen 40 × 40 m; Skript am 02.11. gelöscht, der Teich ist jetzt ein Kreis) |
| Übungsplatz (Boden, Navigation, Angreifer, Schild) verschieben | `Tools/testkarte_v2/uebungsplatz_umzug.py` (Ziel `ZIEL` in Metern; steht im Hof „Tod und Grab“, weil die Kampf-Puppen im Kampf-Hof als Feinde dazwischengingen) |
| Esse (gestrichen 29.10.) samt Schild und Täfelchen von der Karte nehmen | `Tools/testkarte_v2/esse_weg.py` (wiederholbar, lässt „Essen“ in Ruhe) |
| Prüfskripte und Startkarte | Alle `Tools/check_*.py` laden V2 selbst (`MAP = …L_AshTests_V2`); Startkarte des Editors in `Ash/Config/DefaultEngine.ini` › `EditorStartupMap`. Koop-Prüfungen brauchen Play mit 2 Spielern (Play-Menü › Number of Players 2, Listen Server) |
| Kameras für Kleidungs-Nahbilder | Weltordner `V2/Neu/Kleidung/Spiegel`: `V2_Kleidung_Kamera_vorn/seitlich/hinten`, im Play per Rechtsklick › Pilot |

Ein Schild pro Raum, die Schrift schaut zum Marktplatz. Zwei Schilder Rücken an Rücken wirken doppelt (S7even 28.10.).

## 61. Wasser-Plugins Riverology und Oceanology – wo stelle ich was ein? (29.10.)

Beide Plugins liegen im Engine-Plugin-Ordner (`Engine/Plugins/Marketplace`) und sind in `Ash.uproject` eingeschaltet. Sichtbares Wasser kommt ab jetzt aus den Plugins, die Spielregeln (Schwimmen, Luft, Trinken, Nässe, Kälte) aus dem Ash-Wassersystem. Bericht: `docs/archiv/vor-umps/analysis/2026-10-29-wasser-plugins-bericht.md`.

| Was | Wo |
|---|---|
| Fluss, Meer, Badeteich-See auf V2 neu setzen | `Tools/archiv-altes-ash/wasser_plugins.py` (wiederholbar, ersetzt `Ash_Fluss`, `Ash_Meer`, `Ash_Badeteich`) |
| Schwimm- und Trink-Volumen dazu | `Tools/archiv-altes-ash/build_water_volumes.py /Game/Ash/Dev/Maps/L_AshTests_V2` (nach jeder Änderung an Fluss oder Meer) |
| Flussbett und Strand in der Landschaft | `Tools/testkarte_v2/landschaft.py` (Konstanten `KUESTE_*`, `fluss_y`, `fluss_h`) |
| Fluss-Breite | Spline-Punkte von `Ash_Fluss`, Maßstab Y × 1,024 m |
| Fluss-Aussehen unter Wasser (Nebel, Farbe) | `Ash_Fluss` › Details › **Underwater** (Fog, Fog Scatter Color, Fog Ambient Color) |
| Dunkle Kleckse auf dem Fluss | `Ash_Fluss` › **DistanceField** › DistanceFields aus lassen |
| Wellen des Meeres | `Ash_Meer` › **Preset** (Beaufort-Stufen unter `/Oceanology_Plugin/Presets/Beaufort`), danach Knopf **Reload Settings** |
| Größe des Meeres oder Sees | **Quad Tree Settings**: halbe Kante = Tile Size × Extent In Tiles; die Mitte rastet auf die Kachelgröße ein |
| Unterwasser-Bereich des Meeres oder Sees | Bauteil `UnderwaterBoxVolume` (Lage und Größe bleiben erhalten, solange Infinity aus ist) |
| Unterwasser-Bild: Plugin oder eigenes | Wasserfläche `BP_AshWaterVolume` › **bPluginUnderwater** (an = Bild vom Plugin, aus = eigenes nach Wassertyp) |
| Salzwasser-Durst | `AC_AshWater` › Class Defaults › **SaltThirst** (−10) |
| Strömung im Fluss (Schwimmer und Gegenstände) | Wasserfläche `BP_AshWaterVolume` › **FlowInput** (Fluss 0,35 aus `Tools/archiv-altes-ash/water_presets.py`) |
| Auf den Wellen treiben (nur Bild, eigener Spieler) | `AC_AshWater` › **WaveBobMax** (40 cm), **WaveBobMaxDepth** (120 cm), **WaveBobSpeed** (6); welches Gewässer Wellen gibt: Wasserfläche › **WaveSource** (Meer = `Ash_Meer`) |
| Spritzer, Tauchblasen | `AC_AshWater` › **EntrySplashSpeed** (300 cm/s), **EntryFxScale**, **StrokeFxScale**, **BubbleDepth** (10 cm); Effekte Easy Swim `P_BigSplash`/`P_SmallSplash`, Blasen Oceanology `NS_Head_Bubbles` |
| Nasse Haut | `AC_AshWater` › **WetSkinRoughness** (0,15), **WetSkinSpecular** (2,5) bei 100 % Nässe |
| Gegenstände treiben | `/Game/Ash/Systems/Water/AC_AshFloat` › **FloatBuoyancy**, **FloatDepth**, **FloatDrag**, **FloatFlowGain**, **FlowSpeed**; Riverology-Auftrieb am Fluss bleibt aus (`Ash_Fluss` › **Enable Buoyancy**) |
| Ufer (ruhige Wellen im Flachen, Schaum bei Wind) | Actor `Ash_OceanManager` (Ordner Ash/Wasser), neu setzen mit `Tools/archiv-altes-ash/wasser_ufer.py`; Schaum: `Ash_Meer` › Foam › **DistanceFields** |
| Wasser-Töne | `Tools/archiv-altes-ash/wasser_toene.py` (AmbientSounds `AshTon_*`) |
| Prüfungen | `Tools/run_check.sh "Tools/archiv-altes-ash/check_water.py v2_fluss" ASH-WATERCHECK` (ebenso `v2_meer`, `v2_see`, `v2_koop`, `v2_stroemung`, `v2_ton`, `v2_welle`, `v2_fx`, `v2_nass`, `v2_treiben`, `v2_ufer`, `v2_leistung`) |

Infinity am Meer immer aus lassen: Ein unendliches Meer läge auch im Teich und im Flussbett.

## 62. H:\ASH (UMPS-Grundlage): Kollision, Umleitungen, Temperatur – wo stelle ich was ein? (04.11., Kapitel U2)
- **Kollisions-Kanäle:** Projekt-Einstellungen › Engine › Collision. Die UMPS-Kanäle haben feste Nummern:
  - 1 Projectile, 2 Water, 3 Interactable, 4 Projectiles, 5 Foliage
  - Nicht umsortieren. Neue Ash-Kanäle kommen ab Nummer 6 dazu.
  - Das alte Ash in G:\Game nummeriert anders (2 FoliageChecker, 6 Water). Wer Teile von dort holt, ordnet ihre Kanäle neu zu.
- **Preset `WaterBodyCollision`** (gleiche Seite, Presets): Interactable, Projectile und Projectiles stehen auf Overlap. Nur so erkennt UMPS Wasser vom Water-Plugin, davon hängen Schwimmen und Wasser-Temperatur ab. Nicht zurückstellen.
- **Umleitungen alter Pfade:** In `Config/DefaultEngine.ini` stehen unter `[CoreRedirects]` die Pfade aus dem U2-Umzug (Dreamrise_UMSE → Ash) und die alten UM-Namen. Erst entfernen, wenn alle Verweise neu gespeichert sind.
- **Temperatur:**
  - Sie wirkt nur, wenn an der Spieler-Komponente `BPC_PlayerStatsComponent` „Enable Toxicity“ an ist. Die Prüfung sitzt im Gift-Zweig.
  - Jede Karte braucht `BP_WeatherManager`, verbunden mit Directional Light, Skylight, Height Fog und Skybox. Dazu gehören `SurvivalGamemode` als GameMode Override, `BP_MapData` und ein Nav Mesh Bounds Volume mit RecastNavMesh auf Dynamic.
- **Play fragt bei jedem Start nach „Blueprint Compilation Errors“** (BP_AIBase, Zeitlupe): Das ist ein Fehler aus dem Original-UMPS. „Play in Editor“ klicken.
- **Aussehen-Listen und Vorgaben liegen in `BFL_Ash` als lokale Funktionsvariablen (U5 u3, 09.11.):** „Get Default Torso/Bottom/Boots Mesh“ und „Get Face/Hair/Beard/Eyebrows Customization“ halten ihre Maps in lokalen Variablen (`Default Torso`, `Default Bottom`, `Face Items`, `Hair Items`, `Beard Items`, `Eyebrows Options`). Von Hand: Funktion öffnen → My Blueprint → Local Variables → Standardwert. Per Python/Blueprint-Werkzeug unerreichbar; darum liefern die Funktionen den Eintrag „Metahuman“ seit u3 über feste Knoten (Switch bzw. Map Add + Make Array; Make Array per Pin-Ergänzung, benannte Pins an Make-Struct werden verworfen). **Für u6 gilt:** Listen aus `AC_AshFigur`/CSV, nicht aus `BFL_Ash`. Die Lobby-Auswahl Male/Female wird in u6 ausgeblendet (Ash hat nur MetaHuman-Spieler; Rückfall „Get Gender Value“ und die Vorgaben stehen auf Metahuman).
- **Lehren U5 u3 (09.11.):** 1) Nach jedem Neukompilieren von `ThirdPersonCharacter` oder `BPC_PlayerComponent` flutet `ABP_SPFP_Manny_FirstPerson` das Log mit „TRASH_BPC_PlayerComponent“ (≈1200 je Prüflauf): die ABP ohne Graph-Änderung neu kompilieren und speichern, danach Editor-Neustart und ein Prüflauf mit 0 als Beleg. 2) Blueprint-Werkzeug: `write_graph_dsl` setzt Make-Struct-Argumente positional in Pin-Reihenfolge (`S_CustomizationItem`: ItemName, ItemMesh, BindingAsset, ItemColor), benannte Pins werden verworfen, Make Array nur per `add_node_pin`; Pin-Werte nach dem Schreiben gegenlesen (`get_node_infos` → `input_pins.value`). `read_graph_dsl` markiert das Blueprint als ungespeichert. `break_pins(Ausgang, Eingang)` braucht beide Pins. 3) UMPS entfernt beim eigenen Spieler Gesicht und Grooms, sobald die Kamera vor der Figur steht, und setzt Kamera-Arm und Blickwinkel jeden Tick zurück („Update Camera“). Nahaufnahmen des Kopfes nur aus der Sicht eines anderen Spielers (Koop) oder über feste Kameras/Spiegel. 4) Haarsträhnen lehnen `M_Facial_Hair` (Translucent) ab → HairDefaultMaterial; am Groom-Asset das Strähnen-Material (`MI_WI_*_Hair`) auf den Slot `MI_Facial_Hair` legen. 5) UMPS-Inventar: `BPC_PlayerInventoryComponent` sitzt am Spieler-Controller; `Add Item or Drop`(Item ID, Amount, Drop Location), in die Hand über das Ereignis `Async Load Holdable`(At Index, In Inventory).
- **Lehren U5 u4 (10.11.):** 1) Knotennamen in `connected_pins` tragen einen Adress-Anhang – vor jedem Vergleich mit `K2Node_\w+?_\d+` herauslösen, sonst löscht ein Aufräumskript fremde Knoten (so verschwand der UMPS-Getter „Get First Person View“). 2) `read_graph_dsl` zeigt im EventGraph eigene Funktionsaufrufe nicht; Knoten über `find_nodes(g, "")` und `type_id` suchen. 3) `HighResShot` nimmt das nächste Bild auf: Sicht- oder Blickwechsel mindestens 0,4 s vor dem Bild setzen. 4) UMPS-Ich-Sicht: Kamera-Arm hängt am Sockel; ein eigener Sockel übernimmt die Knochendrehung (MetaHuman-Kopf dreht steil) → Sockel-Gegendrehung aus dem IK-Rig (`IKRigController.get_ref_pose_transform_of_bone`). 5) FOV Ich-Sicht = Video-FOV × 0,85 aus `Get Camera FOV`.
- **Lehren U5 u6 (10.11., Blueprint-DSL des Toolsets):** 1) `bind` ist einmalig und braucht einen Knoten-Ausdruck (kein `(bind n 0)`, kein Neu-Binden in Schleifen); Zähler über Mitgliedsvariablen Set/Get. 2) Negative Zahlen nur als `(- 0 1)`. 3) Gleichheit mit `==` (wählt den Typ); `Utilities|Name|Equal(Name)` existiert nicht. 4) Bei Aufrufen eigener Funktionen ist der erste Pin `self` → benannte Pins (`(CallFunction|F :A x :B y)`); Engine-Funktionen nehmen das Ziel positional als erstes. 5) Ein Regelbruch verwirft den ganzen Funktionsrumpf ohne Python-Ausnahme; die Ursache steht in Ash.log als `LogScript: Warning: … in: (…)`. 6) `remove_function_graph` lässt den Namen kurz belegt (Neuanlage heißt `_0`); `BlueprintEditorLibrary.rename_graph(graph, name)`. 7) `container_type`-Parameter der Blueprint-Toolset-Funktionen brauchen `editor_toolset.toolsets.blueprint.ContainerType`; der 4. Positionsparameter von `add_variable` ist `graph`. 8) User-Defined-Struct-Felder lassen sich weder per Python noch per MCP-Toolset anlegen, nur von Hand im Struktur-Editor. 9) Der Schreiber bindet Funktionsaufrufe nur über den Namen, auch mit `Class|…`-Vorsilbe: gleichnamige Funktionen anderer Blueprints (Anwenden, Anzeigen) werden erwischt → eigene Funktionen eindeutig benennen (Figur…, Fenster…). 10) Bauteile an einen Blueprint hängen: `SubobjectDataSubsystem.add_new_subobject` (Muster `u5_u6_05d_pod_bauteil.py`); `Game|AddComponentbyClass` in der DSL hat nur self/Class. 11) Vektor × Zahl: `(* v (Math|Vector|MakeVector d d d))`; Richtung Pod → Kamera mit `Math|Vector|Normalize2D(Vector)`. 12) Play-Bilder mit Oberfläche: HighResShot und „Shot showui“ nehmen in PIE keine Slate-Oberfläche mit; `Tools/pie_fenster_bild.ps1` zeichnet das Play-Fenster per PrintWindow, aus dem Prüfskript per `subprocess.Popen` ohne Warten (mit Warten verklemmt der Editor-Thread). Mit PlayNumberOfClients=2 läuft der Host im Editor-Viewport, nur „Client 1“ hat ein Fenster (Titel „… NetMode: Client 1“). 13) Python kann keine Widgets anlegen; in der Lobby legt beim Gast `LagerPruefen` das Lager-Band selbst an, beim Host `WBP_AshCoop.LagerAuf` nach Hauptmenü `KoopAuf`. 14) Lobby-Pods zeigen mit „vorn“ von der Lobby-Kamera weg. 15) UMG-Toolset `ToggleWidgetAsVariable` schaltet um – bei schon gesetzten Variablen nicht erneut rufen (vorher `GetWidgets` → `bIsVariable` prüfen), sonst verwaisen alle Getter. 16) Play mit einem Blueprint, der nicht kompiliert, öffnet den modalen Dialog „Blueprint Asset Compilation Error“: Python antwortet nicht mehr, Windows meldet „antwortet“; schließen per Esc/WM_CLOSE auf das Fenster (Klasse `UnrealWindow`, `Tools/…/dialog_zu.ps1`-Muster); Prüfskripte kompilieren vorher und brechen bei Fehlern ab.
- **MetaHuman ohne Plugin (U5 u2, 09.11.):** Der Ash-MetaHuman kommt aus dem MetaHuman Creator in G:\Game und verweist auf Inhalte des Engine-Plugins `MetaHumanCharacter` (Skelette, Haar-Materialien, Groom-Texturen, Körper-Physik). H:\ASH lädt das Plugin nicht. Darum steht in `Config/DefaultEngine.ini` unter `[CoreRedirects]` die Zeile `+PackageRedirects=(OldName="/MetaHumanCharacter/...",NewName="/Game/MetaHumans/Common/",MatchWildcard=true)`, und alle 74 verwiesenen Pakete liegen gespiegelt unter `/Game/MetaHumans/Common` (40 davon aus dem Plugin kopiert, `Tools/u5_plugin_common.py`). `MatchWildcard` mit `...` ist in 5.8 die gültige Schreibweise (`MatchSubstring` ist veraltet, Warnung im Log). Nach dem ersten Speichern der Meshes in H:\ASH zeigen sie fest auf Common; die Umleitung bleibt als Sicherung. Aussehen des MetaHuman ändern: im G:\Game-Creator, dann neu exportieren und mit `Tools/u5_deps_offline.py --kopieren` übernehmen.

### Lehren U5 u4.8 (10.11. nachts, Blick nach unten)
17. `(if Bedingung A B)` in der Blueprint-DSL hat **keinen Sonst-Zweig**: B wird hinter A in denselben Zweig gehängt (Branch-Knoten else = 0 Verbindungen). Für dann/sonst in einem Setter `select` benutzen oder zwei `if`.
18. Setter-Knoten wie `Class|SpringArmComponent|SetTargetOffset` haben die Pins in der Reihenfolge TargetOffset, self – positional fällt der Rumpf still weg, also benannt schreiben (`:TargetOffset … :self boom`).
19. Ein Name-Vergleich mit Literal (`(== (GetAttachSocketName …) "AshEyes")`) war im Play immer falsch; stattdessen Objekte vergleichen (`GetAttachParent` == `GetBodyMesh`).
20. Eine Variable mit Kategorie liegt in der DSL unter `Variables|<Kategorie>|Get…`; ohne Kategorie `Variables|Default|Get…`. `set_variable_category` auf „Default“ greift nicht nachträglich.
21. Ein fest angehängter Boom (Attach an Sockel) lässt sich nicht per `SetWorldLocation` je Tick versetzen – die Animation schiebt ihn im selben Bild zurück. Weg: TargetOffset des Federarms, Tick-Gruppe des Bauteils auf Post-Physik (`primary_component_tick.tick_group`).
22. `BT.remove_function_graph(bp, name)` nimmt den Namen, nicht den Graphen. Ein Bauteil tickt am Spieler nur, wenn es dort auch angehängt ist (`AC_AshFigur` saß bis u4.8 nur am Lobby-Pod).

## 63. Speicher-Umbau: Netzereignisse mit Parametern von Hand anlegen (10.11., Plan Speicher-Umbau, Aufgabe 1 Schritt 2)
Nur nötig, weil die Werkzeuge Ereignisse keine Parameter geben. Danach prüft Claude die Ereignisse über die Werkzeuge.

**Vorab:** Editor offen, kein Play. `BP_SpeicherProbe` (Ordner `/Game/Ash/Dev/SpeicherProbe/`) öffnen. Die Oberfläche ist englisch.

**A. Fehlerhaftes Ereignis aufräumen**
1. Im Graphen (EventGraph) den Ereignis-Knoten `SERVERProbe` anklicken.
2. Im Details-Bereich unter „Inputs“ die fehlerhafte Zeile („NewParamIdIdId“) mit dem Papierkorb-Symbol löschen.

**B. Ereignis `SERVERProbe` mit Parametern (Probe)**
1. Knoten `SERVERProbe` anklicken. Im Details-Bereich bei „Inputs“ auf das **+** klicken. Es erscheint eine Zeile „NewParam“.
2. Name: Feld anklicken, alles löschen, `Id` eintragen, Enter.
3. Typ: Auswahl öffnen, **Text** wählen.
4. Nochmal **+** klicken, Name `Daten`, Typ **Struct**, dann in der zweiten Auswahl **S_PlayerSave** wählen (Ordner `Ash/Core/Structs`).
5. Bei „Replicates“ (Details) **Run on Server** wählen. „Reliable“ anhaken.
6. Kompilieren (Compile), dann speichern (Strg+S).

**C. Ereignis `SERVERCharakterMelden` (Aufgabe 4 Schritt 1)**
1. Diesen Ereignis-Knoten nicht im Probe-Blueprint anlegen, sondern im Blueprint `AC_AshCharakterClient`, sobald Aufgabe 2 es angelegt hat. Vorher nicht möglich.
2. Dort per Rechtsklick auf den Graphen „Add Custom Event“, Name `SERVERCharakterMelden`.
3. Parameter per **+** in dieser Reihenfolge: `CharacterId` (Text), `CharacterName` (Text), `SaveNr` (Integer), `PlayerData` (Struct `S_PlayerSave`).
4. Replicates: **Run on Server**, Reliable an.
5. Kompilieren, speichern.

**Prüfung:** Claude liest die Ereignisse danach aus und meldet Name, Parameter, Typen und die Flags.

**Offen:** Aufgabe 5 nennt im Plan kein Ereignis, nur Variablen. Die dritte Ereignis-Anlage aus dem Plan ist deshalb unklar; bitte S7even klären, bevor sie gemacht wird.

## 64. Lager-Karte `L_AshLobby` – wo steht was, was darf ich verschieben? (Hauptmenü-Umbau 9a, 11.11.)
Der Bau-Chat hat nur das Gerüst gebaut. Haus, Bäume, Feuerstelle und alles Schmückende setzt du von Hand. Alles, was der Bau-Chat angelegt hat, liegt im Outliner im Ordner **`Lager-Geruest`** und ist **nur im Editor sichtbar** (im Spiel ausgeblendet, „Hidden in Game“).

**Karte öffnen:** Content Browser → `Ash/World/Maps/L_AshLobby` doppelklicken.

| Was | Name im Outliner | Wo | Darfst du |
|---|---|---|---|
| Vier Lager-Plätze (Figuren) | `BP_LobbyPod2`, `3`, `4`, `5` (nicht umbenennen, das Spiel sucht sie nach der Klasse) | Halbkreis um das Feuer, 3,3 m Abstand, südlich vom Feuer, offen nach Norden (zur Kamera) | verschieben und drehen. Die Figur schaut **gegen** den Pfeil des Pods (Pfeil zeigt nach hinten). Füße auf den Boden, Namensschilder dürfen sich nicht überdecken |
| Markierungen der Plätze | `Marke_Lager_Platz1` … `4` (goldene Scheibe) und `Text_Lager_Platz1` … `4` | unter und über den Pods | mitverschieben oder liegen lassen |
| Lager-Kamera | `CameraActor` (Sichtfeld 40) | etwa 16 m nördlich vom Feuer, Blick nach Süden, so gedreht, dass der Halbkreis **rechts vom linken Band** steht | verschieben. Rechtsklick auf die Kamera → „Pilot“ lässt dich durch sie schauen. Das Band links verdeckt die linke Bildhälfte bis etwa ein Drittel der Breite |
| Zweite, unbenutzte Kamera | `CameraActor2` | alter Platz | liegen lassen (wird nicht gebraucht) |
| Editor-Platz (Aussehen) | `Marke_Editor_Platz`, `Text_Editor_Platz` | etwa 7,6 m östlich vom Feuer. Die Figur schaut nach Westen zur Kamera, Feuer und Lager liegen hinter der Kamera | Platz und Kameras **zusammen** verschieben. Hinter der Figur (Osten) soll deine Kulisse stehen (Haus, Bäume) |
| Editor-Kameras | `Kamera_Editor_Ganz` (Sichtfeld 50, 4,2 m Abstand, Figur links der Mitte), `Kamera_Editor_Gesicht` (Sichtfeld 30, 1,5 m Abstand) | westlich vom Editor-Platz | feinschieben, Abstand und Sichtfeld lieber lassen (stammen aus dem alten Editor) |
| Himmel | `Himmel (Ultra Dynamic Sky)` | irgendwo, die Lage spielt keine Rolle | Uhrzeit: im Details-Fenster **Time of Day** (1400 = 14:00 Uhr, früher Nachmittag), **Animate Time of Day** bleibt aus |
| Ausgeblendete alte Lichter | `Light Source2` (Sonne), `SkyLight`, `BP_Sky_Sphere_Modulated` (alter Himmel), `VolumetricCloud` | stehen noch auf der Karte | **nicht löschen**, sie sind nur ausgeblendet (Details → „Actor Hidden In Game“). Sie kommen auf die Löschliste |
| Feuer und seine Lichter | `SM_Real_Campfire`, `P_Fire`, `PointLight`, `SpotLight`, `SpotLight2` | am Feuer | bleiben, das Feuer wirkt nur als Farbtupfer |

**Wenn du fertig bist:** im Chat „Lager fertig“ sagen. Dann richtet der Bau-Chat Kameras und Belichtung nach (Gesichter und Kleidung klar zu sehen, kein Gegenlicht auf die Figuren), stellt den Editor-Platz mit der Figur ein und macht die Bilder bei 1280 und 1920.

**Gelernt (Bau-Chat):** Änderungen an vorhandenen Actors per Skript speichern nur, wenn vorher `actor.modify()` aufgerufen wurde; sonst gilt die Karte als unverändert und `save_current_level()` schreibt nichts. Ein Strahl von oben trifft auch die Mausfläche der Pods (Kollisionsbox) und liefert eine falsche Bodenhöhe: Pods vorher übergehen. In Unreal heißt Yaw plus „nach rechts drehen“.

## 65. Lager: Netzereignisse für das Aussehen der Mitspieler von Hand anlegen (12.11.)
Warum von Hand: Werkzeuge können bei Ereignissen „Replicates“ nicht setzen. Ohne diese zwei Ereignisse zeigen die Lager-Plätze der Mitspieler nur die Standardfigur. Der eigene Platz geht schon.

**Blueprint öffnen:** Content Browser → `BPC_LobbyComponent` doppelklicken → Reiter EventGraph.

**A. Ereignis `SERVERFigurCode`**
1. Rechtsklick in eine freie Fläche → „Add Custom Event“ → Name `SERVERFigurCode`, Enter.
2. Knoten anklicken. Details → „Inputs“ → **+**. Name `Code`. Typ **Integer**. Rechts neben dem Typ auf das Symbol klicken und **Array** wählen.
3. Bei „Replicates“ **Run on Server** wählen, „Reliable“ anhaken.

**B. Ereignis `CLIENTFigurCode`**
1. Rechtsklick → „Add Custom Event“ → Name `CLIENTFigurCode`.
2. **+** → Name `Player Unique ID`, Typ **String**.
3. **+** → Name `Code`, Typ **Integer**, als **Array**.
4. „Replicates“: **Run on owning Client**, „Reliable“ anhaken.

**Zum Schluss:** Kompilieren (Compile), speichern (Strg+S). Die Knoten dürfen leer bleiben. Claude verbindet sie danach so wie die vorhandenen `SERVERUpdateCustomization` und `CLIENTUpdateCustomization` und prüft das mit zwei Spielern.

## 66. Spielfigur: Netzereignis für das Aussehen des Gasts von Hand anlegen (12.11.)
Warum: Im Spiel (nicht im Lager) kommt das Aussehen eines Gasts sonst nicht beim Host an. Der Host sieht den Gast dann mit der Standardfigur.

**Blueprint öffnen:** Content Browser → `AC_AshFigur` doppelklicken → Reiter EventGraph.
1. Rechtsklick in eine freie Fläche → „Add Custom Event“ → Name `SERVERFigurCode`.
2. Knoten anklicken. Details → „Inputs“ → **+**. Name `Code`, Typ **Integer**, mit dem kleinen Symbol neben dem Typ auf **Array** umstellen.
3. Bei „Replicates“ **Run on Server** wählen, „Reliable“ anhaken.
4. Compile, dann Strg+S. Kommt die Speicher-Abfrage, nur `AC_AshFigur` anhaken.

Der Knoten darf leer bleiben. Claude verbindet ihn danach.

## 67. UI-Größe einstellen (14.11., ed69)
**Im Spiel:** Pause (Esc) → Einstellungen → Reiter Anzeige → Zeile „UI-Größe“ (EN: „UI scale“) → Pfeile links/rechts, 75 bis 110 % in 5er-Schritten, Standard 100 % → Übernehmen. Gespeichert; beim Spielstart wird der Wert angewendet. Offene Fenster ziehen erst beim nächsten Öffnen nach.
**Grundwert:** 100 % sieht bei 1920x1080 aus wie früher; ab größeren Auflösungen wird das UI automatisch etwas kleiner gerechnet (bei 2560x1440 1,1 statt 1,33).
**Im Editor ändern:** Wert- oder Zeilenliste: `WBP_AshSettings` → Class Defaults → Arrays `DKey`/`DWerte` (Eintrag `ui:groesse`). Rechenweg (Kurve 1080p/1440p): `BPC_AshEinstellungen` → Funktion `UiGroesseE` (Faktor 0.3 = Anteil, den ScaleToFit über 1080p hinaus noch wachsen darf).
**Nicht ändern:** `UIScaleRule=ScaleToFit` in DefaultEngine.ini (sonst brechen schmale Formate); Werte über 110 % sprengen das Einstellungsfenster bei 1080p.

## 68. Tageszeit: Im Spiel ist es dunkel, wie bekomme ich wieder Tag? (13.11.)
- **Ursache:** Der Spielstand speichert die Uhrzeit und stellt sie beim Laden wieder ein. Auf der Testkarte `L_AshTests` läuft die Uhr nicht weiter (am Himmel ist „Animate Time of Day“ aus, ein Wettermanager liegt dort nicht). Wer abends gespeichert hat, lädt immer wieder Abend.
- **Für eine neue Welt:** Outliner → `Ultra_Dynamic_Sky` → Details → „Time of Day“ (0 bis 2400, 1200 ist Mittag) → Karte speichern.
- **Für einen bestehenden Spielstand:** Play starten, Spielstand laden, dann am Himmel der Play-Welt „Time of Day“ auf 1200 setzen (per Python `set_editor_property("Time of Day", 1200.0)` an `Ultra_Dynamic_Sky_C`, bei zwei Spielern in jeder Play-Welt) und im Spiel speichern.
- **Karten mit Wettermanager:** Dort führt `BP_WeatherManager` die Uhr, Variable „Current Time“ (0 bis 2400), Schalter „Animate Day/Night Cycle“.
