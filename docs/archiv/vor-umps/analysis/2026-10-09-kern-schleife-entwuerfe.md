# Kern-Schleife: Entwürfe für die Detailpläne 7c, 7d, 7e und 8 (09.10.2026)

**Status:** Vorbereitung, nichts gebaut, nichts entschieden. Grundlage für die vier Detailpläne von Schritt E der Roadmap
(`docs/analysis/2026-10-08-gesamtueberblick-roadmap.md`). Ziel am Ende: Tag `slice-loop`.

**Gilt für alle vier Pakete:**
- Gebaut und getestet wird nur auf dem Testgelände `L_AshTests`; das Tal kommt am Schluss (Schritt H). Was später einen festen Ort
  hat (Wolfsrevier, Dorf-Sperrzone), wird ein verschiebbarer Baustein.
- Keine neuen Animationen: nur vorhandene oder schon übertragene (Zeilen in `DT_AshAnimations_Player`, Wolf aus dem Animal Variety
  Pack). Alles Weitere sammelt das Animations-Kapitel. Nichts Neues, das an der alten ESRPG-Figur Jess hängt (Menschen werden später
  MetaHumans).
- Höchstens drei Play-Läufe mit zwei Spielern je Sitzung.
  Prüfskripte mit einem Spieler, zwei Spieler nur zum Paket-Abschluss.
- Netz-Regeln aus dem Interface-Gesamtreview (`.superpowers/sdd/2026-10-07-ash-interface-paket13/final-review.md`, Befunde 1, 2, 4):
  Actor-Tags kommen beim Mitspieler nicht an; Anzeigen, die der Server auslöst, laufen als replizierter Wert mit Serverzeit, den das
  HUD selbst liest (Vorbild `SleepFadeStart`), nicht als Funktionsaufruf auf einem Rechner. Vorhandene Widgets unter
  `/Game/Ash/UI/Windows/` werden nur angebunden, nicht neu gebaut.

---

## Paket 7c – Waffen und Pfeil

**Ziel:** Schwert, Axt, Speer und Bogen mit Pfeil sind an der Werkbank herstellbar, nutzen sich ab, lassen sich dort reparieren und
fallen bei Banditen als Beute. Jede Waffe ist ein eigener Gegenstands-BP wie die Werkzeuge aus Schritt D.

**Steht schon fest:**
- Vier Waffen: Schwert, Axt, Speer, Bogen; kein Schild, keine zwei Waffen, kein Dolch (Spec §4.2, Gedächtnis „kein Schild“).
- Haltbarkeit nach ESRPG, Reparatur an der Werkbank kostet Material (Spec §4.2, Fragerunde Kampf).
- Rezepte an der Werkbank, Banditen-Beute (Plan Teil 1, Task 7 „7c“).
- Bogen und Holzspeer sind Hand-Gegenstände mit eigenem BP; ein BP für alle drei Qualitätsstufen; Tabelle nur Daten
  (`docs/superpowers/specs/2026-10-08-eigene-gegenstands-bps-design.md` §3–4).

**Seitdem geändert:**
- Schritt D liefert `BP_AshBow` und den Speer-BP fertig; 7c baut darauf auf und legt Schwert (und ggf. Kampfaxt) nach demselben Muster an.
- Reparatur-Knopf im Werkbank-Fenster ist gebaut (Crafting Stufe 1); Qualitätsstufen einfach/gut/meisterhaft gibt es als eigene Zeilen.
- Rezeptzeilen `Weapon_Sword`, `Weapon_Metal_Axe`, `Weapon_Bow`, `Weapon_WoodenSpear`, `Ammo_Arrow` stehen schon in `DT_Blueprints`;
  zu prüfen ist, welche in den Start-Listen freigeschaltet sind.
- Pfeil-Modell und Köcher sind offen (Asset-Leiter Block C: Pfeil per Blender; Köcher gekauft). Bogen-Sehne bleibt starr bis zum
  Animations-Kapitel.

**Fragen an S7even:**
1. *Axt:* (a) das Eisen-Beil ist zugleich Werkzeug und Waffe, (b) eigene Kampfaxt mit mehr Schaden, kein Fällen.
   **Empfehlung (a):** ein Gegenstand weniger, passt zu Überleben; Kampfaxt später mit dem Animations-Kapitel.
2. *Pfeil-Modell:* (a) Pfeil aus einem vorhandenen Paket (erst prüfen, ob Third Person Archery oder der gekaufte Bogen einen Pfeil mitbringt),
   (b) eigener Pfeil in Blender, (c) ESRPG-Pfeil mit Ash-Material als Platzhalter. **Empfehlung (a), sonst (b);** (c) widerspricht der
   Regel „keine sichtbaren ESRPG-Modelle“.
3. *Pfeile nach dem Schuss:* (a) verloren, Pfeile billig, (b) steckende Pfeile aufsammelbar, ein Teil bricht.
   **Empfehlung (a)** für den Slice; (b) braucht einen eigenen Pfeil-BP mit Speichern.
4. *Speer:* (a) nur stechen, (b) auch werfen. **Empfehlung (a);** Werfen braucht eigene Animation.

**Umfang:** 5 Aufgaben (Schwert-BP, Rezepte/Freischaltung, Pfeil + Bogen-Schuss im Koop, Banditen-Beute und Haltbarkeit, Prüfung + Handtest),
etwa 8–12 Stunden. Hängt an Schritt D (Gegenstands-BPs) und der Abnahme von 7a/7b (Schritt C).

**Testgelände:** Ausrüstung (anlegen), Herstellen (Rezepte, Reparatur), Kampf und Kampfecke (Banditen-Beute, Schießbahn für den Bogen
auf dem Übungsplatz östlich).

---

## Paket 7d – Wolf

**Ziel:** Nachts kommen Wölfe im Rudel zu zwei bis drei, kreisen den Spieler ein, fliehen verletzt und lassen sich nach dem Tod mit dem
Messer zerlegen. Sie entstehen nur, wenn ein Spieler in der Nähe ist.

**Steht schon fest:**
- Rudel 2–3, nur nachts (21–5 Uhr), einkreisen, verletzt fliehen; Tod → Kadaver `BP_AshCarcass` (Spec §4.4, Plan Teil 1 „7d“).
- Modell und Animationen aus dem Animal Variety Pack, liegt schon unter `Vendor/AnimalVarietyPack/Wolf` (Beißen, Sprungbiss, Laufen,
  Treffer vorn/links/rechts, Tod, Heulen).
- Werte in `DT_AshCombatTuning`: Wolf 80 Leben, 20 Schaden (Plan Teil 1, Task 7).
- Annäherungs-Regel: Spawner weckt Gegner nur in der Nähe eines Spielers und entfernt sie bei Abstand; Zustand liegt im Spawner
  (Gedächtnis „KI nur in Spielernähe“).

**Seitdem geändert:**
- Das Banditenlager (`BP_AshBanditCamp`, 7b) zeigt, wie ein Spawner mit Speichern und Neubesetzung gebaut wird; der Wolfs-Spawner
  übernimmt das Muster.
- Wolf hat ein eigenes Skelett und braucht keine Jess- oder MetaHuman-Arbeit.

**Fragen an S7even:**
1. *Wen greifen Wölfe an?* (a) nur Spieler, (b) auch Banditen, (c) auch andere Tiere.
   **Empfehlung (a):** einfach zu prüfen; (b) später, wenn das Tal belebt wird.
2. *Wie oft kommt ein Rudel?* (a) jede Nacht neu, solange ein Spieler in der Nähe ist, (b) ein Rudel pro Spawner, Neubesetzung nach
   ein paar Spieltagen wie das Banditenlager. **Empfehlung (b)** mit 2 Tagen: Nächte bleiben gefährlich, aber nicht endlos.
3. *Was gibt der Kadaver?* (a) Fleisch und Fell, (b) dazu Knochen und Sehne (für Bogen/Pfeil). **Empfehlung (b),** wenn die Rezepte aus 7c
   Sehne brauchen, sonst (a).

**Umfang:** 5 Aufgaben (Wolf-BP mit Fraktion Wildtiere, Rudel-Verhalten, Spawner mit Nacht- und Annäherungs-Regel, Kadaver, Prüfung +
Handtest), etwa 8–12 Stunden. Hängt an 7b (KI-Grundlage) und dem Wettermanager (Uhrzeit). Unabhängig von 7c.

**Testgelände:** Raum „Später: Tiere“ für den einzelnen Wolf; das Rudel im freien Gelände bei der Kampfecke (der Raum ist für Einkreisen
zu klein). Nacht per Konsole `ke * SetTimeOfDay 22`.

---

## Paket 7e – Tod, Grab, Wiederbeleben

**Ziel:** Wer stirbt, lässt Inventar und Schnellleiste in einem Grab am Todesort und behält seine Ausrüstung; er wacht am eigenen Bett auf.
Im Koop liegt man vorher 30 Sekunden am Boden und kann von einem Mitspieler aufgehoben werden.

**Steht schon fest:**
- Grab-Regel: Inventar + Schnellleiste ins Grab, Ausrüstung bleibt (Spec §4.2 „Tod“, Fragerunde Kampf).
- Am Boden 30 s, Wiederbeleben durch 3 s Halten, steht mit 25 % Leben auf; allein sofort Tod; kein Schaden unter Mitspielern
  (Spec §4.2, Werte in `DT_AshCombatTuning`).
- ESRPG legt heute alles ins Grab, auch die Ausrüstung, und weckt am ersten eigenen Bett, sonst am Startpunkt (`docs/archiv/esrpg/esrpg-intern.md`
  §7 „Tod“). Die Tod-Funktion wird im Ash-Spieler überschrieben.

**Seitdem geändert:**
- Interface ist da: Todesbildschirm (Aufwachen nach 13 s), Am-Boden-Anzeige `WBP_AshDowned`, Grab-Marke auf Kompass und Karte.
  7e baut nur noch die Logik und schließt an.
- Netz-Befunde müssen hier gelöst werden:
  - Die Grab-Marke sucht heute Actor-Tags `AshGrave` und `AshGraveOf:<Spielername>`. Tags kommen beim Mitspieler nicht an, der Name
    ist kein eindeutiger Schlüssel. Neu: der Server schreibt einen replizierten Grab-Ort am Spieler, Kompass und Karte lesen ihn.
  - „Am Boden“ wird als replizierter Zustand plus Startzeit am Spieler geführt; `WBP_AshDowned` liest das selbst (Muster
    `SleepFadeStart`), statt dass jemand `ShowDowned` aufruft.
  - Sichtweite des Spielers ist auf 5 km gestellt; der Nachweis mit zwei Spielern auf 300 m Abstand steht aus und gehört in den Abschluss.
- Offene Interface-Reste mit Bezug: Entsättigung beim Tod wirkt nicht, Aufwach-Text soll den echten Ort nennen.
- Spec und Plan widersprechen sich bei der Schlafrolle (Spec §4.2 Camping: „keine Bindung“, Spec „Tod“ und Plan Teil 1: Bett oder Schlafrolle).
- Kein Dorf auf dem Testgelände: Ersatz-Aufwachpunkt ist der Startpunkt des Raums „Start“.

**Fragen an S7even:**
1. *Wo wacht man auf?* (a) nur am Bett, (b) am zuletzt benutzten Bett oder Schlafrolle, (c) dazu an der Flagge.
   **Empfehlung (b):** steht so in zwei von drei Quellen und in der Spielschleifen-Checkliste; Schlafrolle bleibt trotzdem schlechter beim Schlafen.
2. *Zweiter Tod, bevor das Grab geleert ist:* (a) neues Grab, das alte bleibt, (b) altes verschwindet, Inhalt wandert ins neue,
   (c) altes bleibt nur einige Spieltage. **Empfehlung (a)** für den Slice; die Marke zeigt das neueste Grab.
3. *Wer darf das Grab öffnen?* (a) nur der Besitzer, (b) alle Mitspieler. **Empfehlung (b):** im Koop kann der Freund die Sachen zurücktragen.
4. *Taste zum Aufheben:* (a) E halten (wie jede Interaktion), (b) eigene Taste. **Empfehlung (a).**

**Umfang:** 6 Aufgaben (Tod-Funktion mit Grab-Regel, Aufwachpunkt, Am-Boden-Zustand + Wiederbeleben, Netzweg für Grab-Ort und
Am-Boden-Anzeige, kein Eigenschaden prüfen, Prüfung + Handtest), etwa 12–16 Stunden. Hängt an 7a (Schadensweg) und dem Interface
(Widgets vorhanden). Unabhängig von 7c/7d.

**Testgelände:** Raum „Später: Tod / Grab“ (Sterben, Grab, Wiederbeleben), Raum „Schlafen“ (Bett und Schlafrolle als Aufwachpunkt),
Kampfecke für den Tod durch Banditen.

---

## Paket 8 – Bauen mit Flagge, Speicher-Sperre, Koop-Laden, Werte je Spieler

**Ziel:** Gebaut wird nur im Bereich einer eigenen Flagge (Schlafrolle und Lagerfeuer überall), im Dorf gar nicht. Speichern geht nur am
Bett, an der Schlafrolle oder im Dorf; der Host lädt im Koop, ohne dass der Mitspieler herausfliegt; Temperatur, Müdigkeit und Nässe
bleiben je Spieler erhalten. Danach Spielschleifen-Test und Tag `slice-loop`.

**Steht schon fest:**
- Flagge statt ESRPG-Totem, nötig überall, auch in der Wildnis; Schlafrolle und Lagerfeuer ohne Flagge; Dorf ist Sperrzone
  (Gedächtnis „Flagge“, Spec §4.4).
- `BFL_AshSave.CanSaveHere`: 300 cm um eigenes Bett/Schlafrolle oder in der Dorf-Zone; Pausemenü sperrt sonst den Knopf (Plan Teil 1, Task 8 Schritt 3).
- Koop-Laden: Aufruf mit Mehrspieler-Kennzeichen; Rückfall „Host lädt, Mitspieler treten neu bei“ (Plan Teil 1, Schritt 4; Spec §7).
- Meldung „LoadData_BPI“ beim Spawnpunkt klären (Plan Teil 1, Schritt 5).
- Spielschleifen-Checkliste mit 10 Punkten (Plan Teil 1, Schritt 6).

**Seitdem geändert:**
- Bauteile sind Gegenstände (07.10. gebaut, 15 Holz + 15 Stein); Schritt 1 des alten Plans (sechs Holzteile, Bauplan-Rad) entfällt.
  Offen bleibt nur Gewicht und Stapelgröße je Teil.
- `BP_AshFlag` steht mit neuem Modell; die Flaggen-Logik (Gebiet, Besitz) fehlt noch. Der Setz-Hinweis `WBP_AshPlaceHint` wartet auf
  `CanBuildHere`; das Pausemenü wartet auf `CanSaveHere` (beides Interface-Vertrag).
- Kompass-Marke der Flagge läuft über den Tag `AshFlag` – wie beim Grab durch einen replizierten Flaggen-Ort am Spieler ersetzen.
- Werte je Spieler: Temperatur, Müdigkeit (Paket 6), Nässe (Wasser), bekannte Orte der Karte (Interface) werden nicht gespeichert.
  Weg laut `esrpg-intern.md` §1: Spielerwerte im Spieler-Spielstand (`ChangePlayerAttribute_Server`), nicht in der Figur.
- Kein Tal, kein Dorf: die Dorf-Sperrzone wird ein Baustein (`BP_AshNoBuildZone`), auf dem Testgelände im Raum „Später: Dorf“.
- ESRPG speichert nur, wenn das Spiel über das Hauptmenü gestartet wurde. Das Hauptmenü führt heute ins Tal – für die Tests braucht es
  einen Weg ins Testgelände.

**Fragen an S7even:**
1. *Wer darf im Flaggen-Gebiet bauen?* (a) nur der Besitzer, (b) alle Mitspieler der Sitzung. **Empfehlung (b):** Koop-Spiel, Fremde gibt es im Slice nicht.
2. *Größe und Anzahl:* (a) 15 m Radius, eine Flagge je Spieler, (b) 25 m, drei je Spieler, (c) 40 m, unbegrenzt.
   **Empfehlung (b):** Platz für Hütte und Werkstatt, ohne das Tal zuzupflastern; Werte in einer Tabelle, später leicht zu ändern.
3. *Testgelände mit Speichern starten:* (a) Knopf „Testgelände“ im Hauptmenü, nur im Editor sichtbar, (b) Kartenwahl in „Welt eröffnen“,
   (c) Konsolenbefehl. **Empfehlung (a).**
4. *Wenn Koop-Laden die Verbindung doch trennt:* (a) Mitspieler treten automatisch neu bei, (b) Hinweis „bitte neu beitreten“.
   **Empfehlung:** erst das Kennzeichen-Problem beheben; reicht das nicht, (b) für den Slice, (a) in Paket 14.
5. *Gewicht der Bauteile:* (a) leicht (Wand 3 kg), man trägt eine Hütte, (b) schwer (Wand 10 kg), mehrere Wege. **Empfehlung (a)** für den Slice.

**Umfang:** 7 Aufgaben (Flaggen-Gebiet + `CanBuildHere`, Sperrzonen-Baustein, Speicher-Sperre, Testgelände-Start mit Speichern,
Koop-Laden, Werte je Spieler + LoadData-Meldung, Spielschleifen-Test + Tag), etwa 14–20 Stunden. Hängt an 7e (Aufwachpunkt, Grab muss
Speichern/Laden überleben) und Schritt D (Flagge, Bett, Schlafrolle als eigene BPs).

**Testgelände:** Bauen (Flagge, Rampe 15°), „Später: Dorf“ (Sperrzone), Schlafen (Speichern am Bett/Schlafrolle), Start (Laden im Koop),
Wasser und Klima (Nässe, Temperatur nach dem Laden).

---

## Empfohlene Reihenfolge

1. **7c Waffen** direkt nach Schritt D (gleiche Gegenstände, kein Doppelbau).
2. **7d Wolf** (unabhängig, kleiner Schritt, liefert Gegner für den Tod-Test).
3. **7e Tod, Grab, Wiederbeleben** (löst die Netz-Befunde für Grab und Am-Boden).
4. **8 Bauen und Speichern** (braucht Grab und Aufwachpunkt), dann Spielschleifen-Test und Tag `slice-loop`.

Rund 42–60 Stunden, bei drei Zwei-Spieler-Läufen je Sitzung etwa sechs bis acht Sitzungen. Je Paket zuerst der Detailplan, dann bauen.

## Zuerst fragen (einzeln, in dieser Reihenfolge)

1. 7e: Wo wacht man auf – nur Bett, oder Bett und Schlafrolle? (klärt den Widerspruch in der Spec)
2. 8: Wer darf im Flaggen-Gebiet bauen, wie groß, wie viele Flaggen?
3. 7c: Axt – Eisen-Beil auch als Waffe oder eigene Kampfaxt?
4. 7c: Pfeil-Modell – aus vorhandenem Paket, Blender oder Platzhalter?
5. 8: Testgelände mit Speichern über einen Hauptmenü-Knopf starten?

Die übrigen Fragen werden im jeweiligen Detailplan bestätigt.
