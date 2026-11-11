# Wasser im Tal: Schwimmen, Trinken, Nässe, Angeln – Design

Stand 04.10.2026. Grundlage: Fragerunde mit S7even (`docs/archiv/vor-umps/analysis/2026-10-04-brainstorm-wasser.md`) und Gutachten zu Ansatz C (dort, Abschnitt „Gutachten“). Ersetzt die Aufgaben 3–6 des Plans `docs/archiv/vor-umps/superpowers/plans/2026-10-03-flusstal-wasser-material.md`.

## 1. Ziel

Fluss und Teich im neuen Tal (`/Game/Ash/World/Maps/L_AshValley`) sind heute nur Optik. Nach diesem Vorhaben kann der Spieler dort schwimmen, tauchen und ertrinken, am Ufer trinken und einen Krug füllen, wird nass und kühlt aus, und kann an festen Plätzen angeln. Alles funktioniert im Koop. Wasserzonen und gefüllte Krüge überleben Speichern und Laden; der Nässe-Wert wird erst mit Paket 8 gespeichert (zusammen mit Temperatur und Müdigkeit) und startet bis dahin nach dem Laden bei 0.

**Erfolg heißt:** Ein Spieler geht im Tal in den Fluss, schwimmt hinüber, taucht, bis die Luft knapp wird, trinkt am Ufer, füllt einen Krug, friert danach nass am Ufer und trocknet am Feuer. Ein zweiter Spieler sieht dabei dieselben Werte.

## 2. Abgrenzung

Nicht Teil: Strömung, Boote, Regen-Nässe (kommt mit Wetter Schritt 4 an denselben Nässe-Wert), Regenfass, verdorbenes oder krank machendes Wasser (nur die Datenstelle dafür), Angeln nach Ort und Tageszeit, Meer. Die Fluss-Optik (Water-Plugin `WaterBodyRiver`) gehört der Session „Mapbau“ und wird hier nicht verändert.

## 3. Entscheidungen

| Thema | Entscheidung |
|---|---|
| Spielwasser | Variante **C2**: Blueprint `BP_AshWaterVolume` plus je ein natives Physics Volume mit „Water Volume“, als Paar |
| Fluss | Viele kleine Paare per Werkzeug entlang der sichtbaren Fluss-Spline. Von Hand geht es nicht (8,5 m Gefälle, S-Kurve) |
| Teich | Ein Paar von Hand; `Ash_Teich` ist schon ein ESRPG-`BP_WaterPlane` |
| Trinkwasser | Im Slice überall sicher. Jedes Wasser-Blueprint trägt eine Qualität (Sauber, Stehend, Verdorben), die im Slice keine Wirkung hat |
| Krug | Einzeln füllen, leerer Krug kommt nach dem Trinken zurück (`Component_Jar` ↔ `Usable_WaterJar`) |
| Schwimmen | Kostet Ausdauer; Tauchen wie ESRPG (Sauerstoff) |
| Strömung | Keine |
| Nässe | Neuer Wert am Spieler, jetzt gebaut; Regen dockt später an |
| Angeln | ESRPG-Fischplätze an 3–4 festen Stellen |
| Ordner | `Ash/Systems/Water` |

## 4. Warum ein Paar

Ein Blueprint kann nicht von `APhysicsVolume` erben (`ABrush` ist `NotBlueprintable`, Ash hat kein C++-Modul). Das Schwimmen hängt aber zwingend an `GetPhysicsVolume()->bWaterVolume` des Charakters. ESRPG braucht zusätzlich eine Fläche vom Objekttyp „Water“ (`ECC_GameTraceChannel6`) für Sauerstoff, Platscher und Wasser-Schritte, und das Trinken braucht ein Blueprint mit `BPI_InteractionObject`. Darum:

- **Physics Volume** (nativ): löst `MOVE_Swimming` aus.
- **`BP_AshWaterVolume`** (Actor-Blueprint mit Box): Wasserfläche für ESRPG, Daten, Trink-Interaktion, Kälte/Nässe-Zone.

## 5. Bausteine

### 5.1 `BP_AshWaterVolume` (`Ash/Systems/Water`)
- **Aufgabe:** das eine Objekt, das im Level „Wasser“ darstellt und angefasst wird.
- **Daten (im Details-Fenster):** `WaterType` (Fluss, Teich), `WaterQuality` (Sauber, Stehend, Verdorben; Vorgabe Fluss = Sauber, Teich = Stehend), `bDrinkable` (Vorgabe an), `SurfaceZ` (aus der Lage berechnet).
- **Komponenten:** Box in der Größe des Wasserkörpers (Overlap für Nässe und Wassertemperatur); Wasserfläche auf Spiegelhöhe mit Objekttyp „Water“ und Antwort auf `WaterTrace`.
- **Offen bis zum Teich-Test:** ob ESRPG jede Fläche vom Typ „Water“ akzeptiert oder nur `BP_WaterPlane`. Im zweiten Fall wird `BP_AshWaterVolume` ein Kind von `BP_WaterPlane` oder enthält eines. Die Schnittstelle nach außen bleibt gleich.
- **Trinken:** implementiert `BPI_InteractionObject` (Muster ESRPG `BP_Well`, Tutorial „Drinking Zone“).

### 5.2 Physics Volume (nativ)
- `bWaterVolume = true`, alle mit gleicher Priority, Label `AshWater_<Typ>_<Nr>_PV`, Tag `AshWater`.
- Erzeugung nur im Editor per `spawn_actor_from_class(unreal.PhysicsVolume)` plus Actor-Scale (Muster `Tools/archiv-altes-ash/setup_new_valley_basics.py:42-45`), nie zur Laufzeit.
- `is_spatially_loaded = False`, damit ein stehender Charakter nicht in ein nachgeladenes Volume gerät.

### 5.3 `AC_AshWater` (Spieler-Komponente)
Hängt an `BP_AshPlayerCharacter` wie `AC_AshTemperature` und `AC_AshFatigue`. Rechnet auf dem Server, repliziert die Anzeige.
- **Nässe** 0–100.
- **Schwimm-Ausdauer:** Abzug solange `IsSwimming`.
- **Trinken/Füllen:** Server-Ereignisse `ServerDrink`, `ServerFillJar`.
- **Schnittstelle zu `AC_AshTemperature`:** liefert `GetWetness()` und, solange der Spieler in einer Wasser-Box ist, `GetWaterTemperature()`.

### 5.4 Werkzeug und Prüfung
- `Tools/archiv-altes-ash/build_water_volumes.py`: liest die sichtbare Fluss-Spline (`get_water_spline()`, `get_river_width_at_spline_input_key`; Muster `Tools/archiv-altes-ash/place_reeds.py:110-116`, `Tools/archiv-altes-ash/setup_valley_river.py`), setzt Paare. Neu ausführbar: entfernt alte Paare mit Tag `AshWater` und Typ Fluss, setzt neue.
- `Tools/archiv-altes-ash/check_water_volumes.py`: prüft ohne Play (siehe 8.1).
- `Tools/archiv-altes-ash/check_water.py`: prüft im Spiel (siehe 8.2).

## 6. Geometrie am Fluss

- Länge der Flusslinie 2.923 m, Abschnitt höchstens 20 m, Überlappung mindestens 3 m → rund 150 Paare.
- Breite höchstens die sichtbare Wasserbreite (20 m), damit kein unsichtbares Wasser auf dem Ufer liegt.
- Jede Box folgt der Fließrichtung (Yaw) und ist um das Gefälle geneigt (ca. 0,3 cm je Meter), damit die Oberkanten ohne Stufe anschließen.
- Oberkante = Spline-Z (Wasserspiegel), Unterkante = Rinnensohle minus 0,5 m.
- Schwimmen beginnt, sobald die Mitte der Kapsel im Volume liegt, also bei etwa 0,9 m Wassertiefe. Flacher wird gewatet.
- Lücken sind verboten (sie schalten auf Fallen), Überlappungen sind harmlos (kein Wechsel des Modus von Wasser zu Wasser).

## 7. Abläufe und Startwerte

Alle Werte sind Startwerte für den Handtest und liegen als Variablen in `AC_AshWater` bzw. `BP_AshWaterVolume`.

### 7.1 Trinken und Füllen
- Bedingung: Spieler steht oder watet (nicht `IsSwimming`), Blick auf die Wasserfläche, Abstand höchstens 2 m, `bDrinkable`.
- **Trinken:** Animation `A_Jess_Drink_MH`, Ton `SC_Drink_001`, Dauer 2 s, Durst +25 von 100 (`ChangeThirst_BPI`), beliebig wiederholbar.
- **Krug füllen:** nur wenn `Component_Jar` im Inventar. Eine Aktion = ein Krug, 2 s, entfernt 1 `Component_Jar`, gibt 1 `Usable_WaterJar`.
- **Krug zurück:** Trinken aus `Usable_WaterJar` gibt 1 `Component_Jar` zurück. Änderung an `BP_Ability_ChangeState_WaterJar` oder der Item-Zeile, Eintrag in `docs/reference/esrpg-lehren.md`.
- Ist das Inventar voll, schlägt Füllen mit Hinweistext fehl und der leere Krug bleibt.

### 7.2 Nässe
- Waten (in Wasser-Box, nicht schwimmend): steigt mit 10 je Sekunde bis 50.
- Schwimmen: sofort 100.
- Trocknen außerhalb des Wassers: 100 → 0 in 6 min; in Reichweite einer Wärmequelle (`BPI_AshHeatSource`) in 1 min.
- Wirkung: Isolation der Kleidung × (1 − 0,5 × Nässe/100).
- HUD: Tropfen-Symbol ab 10, neben den vorhandenen Status-Symbolen.
- Regen ändert die Nässe in diesem Vorhaben nicht.

### 7.3 Kälte im Wasser
- Wassertemperatur je Jahreszeit: Sommer 16 °C, Frühling/Herbst 9 °C, Winter 3 °C (Jahreszeit aus dem Wettermanager).
- Solange der Spieler in einer Wasser-Box ist, nutzt `AC_AshTemperature` die Wassertemperatur als Umgebung und gleicht dreimal so schnell an.

### 7.4 Schwimmen und Ausdauer
- Schwimmen: −2 Ausdauer je Sekunde; schnelles Schwimmen: −6 je Sekunde; keine Regeneration im Wasser.
- Ausdauer 0: schnelles Schwimmen gesperrt, Figur sinkt langsam, Sauerstoff läuft wie beim Tauchen ab.
- Tauchen, Sauerstoff, Ertrinken, Schwimm-Animationen: ESRPG unverändert.
- Ausweichrolle im Wasser bleibt gesperrt (seit `27049d6b`).
- Unterwasser-Optik: eigenes `PostProcessVolume` je Gewässer nach ESRPG-Muster („UnderwaterPostProcess“, `PI_LocalFog_UnderWater`), Ton `SC_Underwater_Loop`.

### 7.5 Angeln
- 3–4 `BP_FishingPlace_Sphere`: zwei im Fluss (ruhige Außenkurven), ein bis zwei im Teich. Beute aus den vorhandenen `Fishing_*`-Listen.
- Kennzeichnung: Ringe auf dem Wasser (ESRPG `SM_WaterRing` / `MI_WaterRing_001`).
- Angel und Würmer wie in ESRPG. Die Angel bleibt vorerst das ESRPG-Mesh (kein Ersatz im Bestand).

## 8. Prüfung

### 8.1 Ohne Play (`check_water_volumes.py`)
- Alle 2 m entlang der Spline: Punkt liegt in mindestens einem Physics Volume; dessen Oberkante weicht höchstens 2 cm vom Spline-Z ab.
- Kein Volume ist breiter als die sichtbare Wasserbreite.
- Jedes `BP_AshWaterVolume` hat genau ein Physics Volume und umgekehrt; Lage und Größe stimmen überein.
- Alle Volumes: `bWaterVolume`, gleiche Priority, nicht räumlich geladen.

### 8.2 Im Spiel (`check_water.py`, je Teil eigene Play-Sitzung wie `check_bandits_all.sh`)
- Schwimmen: am Ufer `Walking`, in tiefem Wasser `Swimming`; Umschalttiefe gemessen.
- Nähte: Strecke längs an der Oberfläche und getaucht, Modus bleibt `Swimming`.
- Tauchen: Sauerstoff sinkt, bei 0 Schaden, Auftauchen füllt auf.
- Trinken: Durst +25 auf Server und Client; schwimmend kein Trinken.
- Krug: `Component_Jar` → `Usable_WaterJar` → trinken → `Component_Jar` zurück.
- Nässe: Waten bis 50, Schwimmen 100, Trocknen, schneller am Feuer.
- Kälte: Körpertemperatur fällt im Winterwasser schneller als an der Luft.
- Ausdauer: fällt beim Schwimmen, bei 0 Sinken und Luftverlust.
- Zwei Spieler: Client schwimmt, Server und Client stimmen überein.
- Laden eines Spielstands im Wasser: Modus `Swimming`.

### 8.3 Handtest
Seite „Ash Testlauf Wasser“ nach dem Muster der bisherigen Testseiten, Kopie in `docs/tests/`.

## 9. Reihenfolge

1. **Teich:** `BP_AshWaterVolume` anlegen, ein Paar von Hand. Klärt, ob ESRPG mit Volume + Fläche schwimmt, taucht und Sauerstoff zählt, und wie die Fläche eingestellt sein muss.
2. **Teststrecke Fluss:** 100 m mit Kurve per Werkzeug. Prüft Nähte, Gefälle, Ufer, Bausystem am Ufer, Banditen im Wasser, Aufsammeln am Grund, Unterwasser-Kamera.
3. **Ganzer Fluss.**
4. Trinken und Krug.
5. Nässe und Kälte.
6. Schwimm-Ausdauer.
7. Angelplätze.
8. Handtest-Seite, Doku, Abnahme.

Scheitert Schritt 2, werden die Paare am Fluss von Hand gesetzt; Blueprint und Prüfskripte bleiben.

## 10. Risiken

| Risiko | Einschätzung | Klärung |
|---|---|---|
| Sauerstoff/Platscher brauchen genau `BP_WaterPlane` | hoch | Schritt 1 |
| Fläche blockiert Blick-Traces (Aufsammeln am Grund, Boden-Traces der Tools) | mittel | Schritt 1–2 |
| Bausystem wertet das Volume als Hindernis | mittel | Schritt 2 |
| Banditen-KI im Wasser (Navmesh auf der Sohle) | mittel | Schritt 2 |
| Ufer: Schwimmen zu früh oder zu spät | mittel | Schritt 2 |
| Unterwasser-Kamera in Dritter Person | mittel | Schritt 1 |
| Paar läuft nach Handverschieben auseinander | mittel | Prüfskript 8.1, Werkzeug neu ausführen |
| Nähte, Koop-Abweichung, Laden im Wasser | niedrig | Schritt 2 |

Nicht ausgeführt geprüft (Editor war gesperrt): Python-Name von `bWaterVolume`, Spawn eines Physics Volume per Skript, die ESRPG-Graphen `CheckSwimming`/`ConsumeOxygen` (nur aus Dateiinhalten erschlossen).

## 11. Abstimmung

- Vor jedem Schreiben in `L_AshValley`: Meldung an „Mapbau“ und „P6“, Schreibsperren beachten.
- Ändert Mapbau den Fluss: `build_water_volumes.py` neu, danach `check_water_volumes.py`.
- Blueprint-Arbeit braucht die englische Editor-Oberfläche.
- Änderungen an ESRPG-Assets kommen in `docs/reference/esrpg-lehren.md`.
- Nässe, Temperatur und Müdigkeit je Spieler werden gemeinsam in Paket 8 gespeichert.
