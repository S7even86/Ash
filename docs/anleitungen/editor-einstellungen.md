# Ash – Einstellen im Editor

Sammlung kurzer Anleitungen: Wo stelle ich was ein, und welcher Regler bewirkt was. Claude ergänzt diese Datei laufend,
sobald etwas Neues einstellbar wird. Stand: 05.10.2026.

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
