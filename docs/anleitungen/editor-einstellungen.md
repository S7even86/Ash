# Ash – Einstellen im Editor

Sammlung kurzer Anleitungen: Wo stelle ich was ein, und welcher Regler bewirkt was. Claude ergänzt diese Datei laufend,
sobald etwas Neues einstellbar wird. Stand: 06.10.2026 (Abschnitt 16 Werkbank-Knopf ergänzt).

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
4. [Testbecken und Test-Kisten](#4-testbecken-und-test-kisten-karte-l_ashtests)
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

**Vorgabe im Werkzeug:** Startwerte je Wassertyp stehen in `Tools/water_presets.py`.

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

**Vorgabe im Werkzeug:** `Tools/setup_water.py` (Abschnitt `DEFAULTS`) setzt diese drei Werte bei jedem Lauf zurück.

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
- **Testbecken:** Seit du es am 05.10. von Hand umgebaut hast, baut Claude es nicht mehr neu auf (`Tools/setup_water_test.py` bricht ab). Kleine Nachstellungen macht `Tools/adjust_water_test.py`, ohne Material oder Lage anzufassen.
- Seen auf der Brushify-Karte (Brushify-Wassermaterial) und der Fluss (Water-Plugin) haben andere Regler; der Abschnitt
  wird ergänzt, sobald dort Wasser steht.

## 3. Wasser: Eintauchen, Schwimmlage, Luft

| Was | Wo | Regler | Wert |
|---|---|---|---|
| Eintauchtiefe beim Sprung | `AC_AshWater` › Class Defaults › Ash › Tuning | `EntryMaxSinkSpeed` – höchste Sinkgeschwindigkeit beim Eintauchen in cm/s. Größer = tieferes Eintauchen. | 150 |
| Schwimmlage (Höhe der Figur im Wasser) | Wert `SWIM_SINK` in `Tools/adjust_water_test.py` (Testbecken, ohne Neuaufbau) und `Tools/build_water_volumes.py` (Fluss/Teich, Neuaufbau) | cm, die das unsichtbare Schwimm-Volume unter dem Wasserspiegel endet. Größer = Figur liegt tiefer. Von Hand: `AshWater_Test_PV` in der Höhe verschieben (Oberkante = Spiegel minus Wert). | 12 |
| Luft beim Tauchen | nur über Claude: `DIVE_AIR_SECONDS` in `Tools/setup_water.py` | Sekunden bis die Luft leer ist | 45 |
| Ausdauer beim Schwimmen | `AC_AshWater` › Class Defaults › Ash › Tuning | `SwimStaminaPerSecond` (normal; 1,25 = rund 80 s Schwimmen), `FastSwimStaminaPerSecond` (schnell, mit Shift) | 1,25 / 6 |
| Trinken | ebenda | `DrinkThirst` (Durst je Schluck), `DrinkSeconds` (Sperre danach), `HoldToFill` (E halten bis Krug füllen) | 25 / 2 s / 0,5 s |
| Nässe und Trocknen | ebenda | `WadeWetnessMax` (Nässe beim Waten), `DrySeconds` (trocken an der Luft), `DrySecondsAtFire` (am Feuer) | 50 / 360 s / 60 s |

**Vorgabe im Werkzeug:** Alle Werte in `AC_AshWater` setzt `Tools/setup_water.py` bei jedem Lauf zurück – Wunschwerte bitte Claude nennen.

## 4. Testbecken und Test-Kisten (Karte L_AshTests)

- **Becken verschieben oder umbauen:** alle Actors `AshWater_Test…` zusammen bewegen. Wichtig ist nur: `AshWater_Test` (Fläche,
  Trinken, Unterwasser-Bild) und `AshWater_Test_Optik` (sichtbares Wasser) liegen auf Spiegelhöhe, `AshWater_Test_PV`
  (Schwimmen) endet 12 cm darunter. Die Marker `AshWater_Test_Mitte` (tiefer Teil) und `AshWater_Test_Flach` (über der
  Flachzone, 0,5 m Wasser) braucht Claude für die automatischen Prüfungen.
- **Kiste „Krüge“** (leere Krüge und Wasserkrüge) steht neben der Kiste „Kleidung“. Inhalt: Zeile `Ash_Debug_Wasser` in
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

Prüfung: `Tools/check_sun_path.py` (Claude).

## 7. Markierungen für Claude (Notes)

So zeigst du Claude, wo etwas hin soll:

1. **Place Actors** › Suchfeld `Note` › an die Stelle ziehen.
2. Umbenennen (F2), z. B. `POI_Banditenlager`, `POI_Fluss_Ende`, `POI_See1`.
3. In den Details im Feld **Text** beschreiben, was dort hin soll (optional, hilft aber).
4. Speichern (Strg+S) und Claude Bescheid sagen. Claude liest alle Notes mit `Tools/read_map_notes.py` aus.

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
Landschaft neu und speichert sie (Teil von `Tools/build_valley_water.py`).

**Bett gräbt sich nach Punkt-Änderung nicht neu?** Das Water-Plugin rechnet nur neu, wenn sich am Fluss eine Eigenschaft ändert.
Abhilfe: Details › Terrain › `Affects Landscape` einmal aus- und wieder einschalten.

**Nur einen Abschnitt tiefer legen** (ohne Neubau, Seen bleiben wie sie sind): `Tools/lower_river_section.py <von_m> <bis_m> <Meter>`
senkt die Fluss-Punkte in diesem Abschnitt (Meter entlang des Flusses), gräbt das Bett neu und speichert nur, was es geändert hat.
Mit `0` Metern gräbt es nur neu. 05.10. nachts: 520–660 m um 1,2 m, 639 m um weitere 1,0 m (Damm-Hinweise).
**Damm-Hinweis** der Prüfung `check_valley_river.py` = Land 6–15 m neben dem Ufer liegt tiefer als der Spiegel, der Fluss läuft
dort wie auf einem Wall. Kein Fehler (keine Wasserwand), nur Optik; heute noch 4 Stellen mit 0,4–1,0 m bei 490–680 m und am
Ostufer von See 1.

**Vorgabe im Werkzeug:** `Tools/build_valley_water.py` baut Fluss und Seen komplett neu (Verlauf aus deinen Notes, Gefälle,
Breite 12 → 20 m, Tiefe 1,4 → 2,4 m, Seen aus den Mulden im Gelände). Von Hand gezogene Punkte gehen dabei verloren –
Änderungen am Verlauf besser per Notes beschreiben. Danach immer Schwimmbereiche (Abschnitt 9) und Kartenbild (Abschnitt 11)
neu bauen lassen.

## 9. Schwimmen und Trinken im Tal

Unsichtbare Bereiche `AshWater_Fluss_###` (382 Stück, an Kurven und Stromschnellen kürzer, bis 1 m) und `AshWater_See_<See>_##`
(10-m-Streifen) im Outliner › Ash/Wasser. Je Bereich: Fläche (Trinken, Unterwasser-Bild, Wassertyp) und `…_PV` (Schwimmen).

- Unterwasser-Aussehen je Bereich wie in Abschnitt 1 (`UnderwaterTint` …). Flüsse haben Typ „Fluss“, Seen Typ „See“.
- **Vorgabe im Werkzeug:** `Tools/build_water_volumes.py /Game/Ash/World/Maps/L_AshValley` setzt alle neu, sobald sich Fluss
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
Unterordnern „Banditen“. Verschieben oder neue mit diesen Namensanfängen anlegen, dann Claude `Tools/place_bandit_camp.py`
laufen lassen (übernimmt die Punkte in den Verwalter). Prüfung: `check_bandit_camp.py`.

**Vorgabe im Werkzeug:** `Tools/build_valley_pois.py banditenlager,banditendorf,ruine` baut Lager und Ruine komplett neu (deine
Handarbeit in diesen Ordnern ginge verloren) – nur auf ausdrücklichen Wunsch.

## 11. Karte und Minikarte

Die Karte zeigt nicht die echte Welt, sondern ein Foto des Tals von oben.

- `Ash_Karte_Tal` (Ash/System, Kartenvolumen über das ganze Tal): `MapEnabledInVolume` / `MinimapEnabledInVolume` schalten Karte
  bzw. Minikarte in diesem Bereich an oder aus. `MapSprite` zeigt auf das Kartenbild.
- `Ash_Kartenbild_Tal` (Ash/System) ist das Kartenbild. Es liegt flach 60 m unter dem Gelände (für Spieler unsichtbar) – nicht verschieben.
- **Nach Änderungen an Gelände, Wasser oder großen Bauten:** Claude `Tools/build_valley_minimap.py` laufen lassen (fotografiert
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

**Vorgabe im Werkzeug:** `Tools/tune_brushify_atmosphere.py` setzt Nebelfarben und Belichtung.

## 13. Streaming (was um den Spieler geladen wird)

Bisher lädt das Tal immer die ganze Karte. Einschalten geht nur von Hand:

1. **Window › World Settings** › Bereich **World Partition Setup** › Haken **Enable Streaming**.
2. **Runtime Settings › Grids › Index 0 › Loading Range** = `50000` (500 m um jeden Spieler).
3. Speichern.

Immer geladen bleiben (Details › **Is Spatially Loaded** = aus): Landschaft (4 Teile), Fluss und Seen, Hintergrundberge, Himmel,
Nebel, Schwimmbereiche, Lager-Verwalter, Kartenvolumen und -bild, Startpunkte. Soll ein neues Objekt von weitem sichtbar
bleiben: dort den Haken bei `Is Spatially Loaded` entfernen. Fernmodelle (HLOD) kommen, wenn die Ressourcen feststehen.
Werkzeug: `Tools/prepare_valley_streaming.py`.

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
- **Wohin die Bildzeit geht (gemessen 05.10. nachts, 1 Spieler, Start, 13 Uhr, `Tools/profile_valley_frame.py` = Unreals
  CSV-Profiler, Datei `Ash/Saved/Profiling/CSV/`):** Bild 18,5 ms (52 fps); Zeichen-Thread 18,5 ms (davon 9 ms Sichtbarkeit von
  130.000 Objekt-Instanzen), Grafikkarte 15,9 ms, Spiellogik 12 ms (davon 5,4 ms Oberfläche – im Editor zählt dessen eigene
  Oberfläche mit). Gegenproben (`brush_bench.py <Name> 13 <Befehl>`): halbe Auflösung 64 fps, ohne Hardware-Raytracing 53,
  ohne virtuelle Schatten ~57, ohne Volumennebel 51 – keine einzelne Grafik-Einstellung ist der Bremsklotz.
- **Größter Einzelposten war die ESRPG-Kartenkamera** (`BP_MapRenderActor` › `MapSceneCapture`, rendert jedes Bild für die
  Minikarte). Seit 05.10. nachts zeichnet sie ohne Schatten/Lumen/Spiegelungen/Nachbearbeitung: 52 → 59 fps. Wieder einschalten:
  Blueprint öffnen › Komponente `MapSceneCapture` › Details › Show Flags. Messen: `Tools/check_capture_cost.py`.
- **Nächste Hebel:** Streaming (Abschnitt 13) und Fernmodelle (HLOD) senken die 130.000 Instanzen; im fertigen Spiel fällt die
  Editor-Oberfläche weg.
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
| Was der Knopf tut | Graph › Funktion `AshRepairClicked` | ruft `AC_AshProfessions.RequestRepair` (Server repariert) |
| Welches Fach die Werkbank zeigt | ESRPG `BP_Building_Workbench` › Komponente `ContainerComponent` › **Container Widget Class** | leer = ESRPG-Original ohne Knopf |
| Wie viel die Reparatur kostet | `Content/Ash/Systems/Crafting/AC_AshProfessions` › Class Defaults › **Ash › Tuning › Repair Share** (0,5) | Anteil der Rezept-Zutaten für den fehlenden Haltbarkeits-Anteil |

Wichtig: Nach Änderungen im Widget **Compile** und **Save**, aber nicht während Play.
Baut Claude das Fenster neu (`Tools/add_crafting.mjs`), setzt das Skript Titel, Knopf-Text, Breite und Abstand wieder auf
die Werte oben – eigene Änderungen daran bitte Claude sagen, dann trägt es sie im Skript ein.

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
