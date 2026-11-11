# Wasser-Plugins Riverology und Oceanology – Bericht (29.10.2026, Nachtbau)

Auftrag von S7even (28./29.10.): Riverology und Oceanology aus dem Download-Ordner einbauen, „wir benutzen das ab jetzt“. Voll funktionsfähig mit allen Spielerfunktionen, ohne Unterbrechung, Entscheidungen selbst treffen, die Abstimmung mit den anderen Chats läuft über diesen Chat. Zusatz: Auch der Fluss soll das Unterwasser-Bild des Plugins zeigen, weil „das Design der Packs halt gut ist“.

Handtest: [Liste](../../../archiv/vor-umps/tests/2026-10-29-wasser-plugins-handtest.md), Seite mit Urteils-Knöpfen https://claude.ai/artifact/PvLTn4LKkgK7PDZezUNXXW

## Gebaut

- **Einbau** (e83e81d74): Beide Plugins sind Code-Plugins mit fertigen 5.8-DLLs. Sie liegen deshalb nicht im Lager, sondern im Engine-Plugin-Ordner `G:/Unreal Engine/UE_5.8/Engine/Plugins/Marketplace/` (`Riverolo81465b9d4659V11`, `Oceanoloaa8f47f50db8V11`) und sind in `Ash.uproject` eingeschaltet. Nicht im Repo. Herkunft in `reference/lager-lizenzen.md` (❓, vor dem Release klären).
- **Testkarte V2, Landschaft** (c36c1922b, e83e81d74): `Tools/testkarte_v2/landschaft.py` formt ein Flussbett im Südstreifen (S-Kurve um y 138 m, Bett −3 m, Wasserspiegel −0,5 m) und einen Strand am Ostrand (ab x 160 m weich bis −8 m). Süd- und Nordrand fallen ab x 144 m ins Meer ab. Sand am Strand, Schlamm im Bett, kein Gras unter Wasser. Dorf und Teich sind gemessen unverändert.
- **Sichtbares Wasser** `Tools/archiv-altes-ash/wasser_plugins.py`:
  - `Ash_Fluss`: Riverology, 315 m, 30 Flächenstücke. Unterwasser-Nebel klar und grünlich statt trüb oliv, Distanzfeld-Masken aus.
  - `Ash_Meer`: Oceanology, begrenzt, Fläche x 144–3216 m. Unterwasser-Box an der Küste, Wellen „Light Breeze“.
  - `Ash_Badeteich`: Oceanology-See, 44 m. Die alte ESRPG-Fläche ist ausgeblendet.
- **Spielregeln** `Tools/archiv-altes-ash/build_water_volumes.py`:
  - 35 Paare aus Schwimm-Volumen und Wasserfläche entlang des Riverology-Flusses.
  - Ein Paar über dem Meer (1,6 × 1,6 km, Typ Meer).
  - Ein unsichtbarer Meeresboden `AshWater_Meer_Boden` auf −8 m, damit hinter der Landschaft niemand ins Leere fällt.
- **AC_AshWater** (`Tools/archiv-altes-ash/add_water.mjs`, neu mit `--only` für einzelne Funktionen):
  - Meerwasser macht durstiger: −10 Durst und die Meldung „Salzwasser – davon wirst du nur durstiger.“
  - Füllen mit Meerwasser geht nicht: „Meerwasser taugt nicht für deine Behälter.“
  - Bei Plugin-Wasser zeigt das Plugin sein Unterwasser-Bild, unser Bild bleibt aus, der Unterwasser-Ton läuft weiter. Das steuert `bPluginUnderwater` an `BP_AshWaterVolume`.
- **Prüfungen** `Tools/archiv-altes-ash/check_water.py`:
  - `v2_fluss`: schwimmen, tauchen, Plugin-Bild, nass, watend trinken +25, Trinkschlauch füllen.
  - `v2_meer`: Meeresboden, schwimmen, tauchen, Salzwasser −10, nicht füllbar.
  - `v2_see`: schwimmen, tauchen, Plugin-Bild, Gegenprobe ohne Kennzeichen zeigt das eigene Bild.
  - `v2_koop`: Der Mitspieler schwimmt im Meer und trinkt Salzwasser, Server und sein Fenster stimmen überein.
  - Alle **PASSED**.
- **Strömung im Fluss** (29.10. abends): `BP_AshWaterVolume.FlowInput` (Anteil der Schwimm-Eingabe, Vorgabe je Wassertyp in `Tools/archiv-altes-ash/water_presets.py`, Fluss 0,35, sonst 0). `AC_AshWater.RiverCurrent` (aus `EntryBrake`, jedes Bild, nur beim steuernden Spieler) gibt beim Schwimmen über so einer Fläche eine Bewegungs-Eingabe in Blickrichtung der Fläche dazu, also flussabwärts. Ohne Taste treibt man 0,5 m/s, gegen den Strom kommt man langsamer voran. Prüfung `v2_stroemung`: Fluss 0,52 m/s, Badeteich 0, Mitspieler 0,53 m/s, Server und sein Fenster 3 cm auseinander, **PASSED**. Schild und Prüfpunkt am Nordufer: `Tools/testkarte_v2/fluss.py`.
- **Wasser-Töne** (29.10. abends): Der Riverology-Fluss rauscht schon selbst (sein Ton wandert am Ufer mit). Oceanology schaltet sein Wellen-Bauteil nie ein, deshalb `Tools/archiv-altes-ash/wasser_toene.py`: drei Brandungs-Quellen an der gemessenen Uferlinie (Tonhöhe 0,96/1,0/1,04 gegen Überlagerung) und eine am Badeteich, Label `AshTon_*`. Schwimm-Platschen: `AC_AshWater.WaterFx` (aus `EntryBrake`, jedes Bild auf jedem Rechner, nur Ton) spielt an der Oberfläche alle 0,9 s den Riverology-Platscher, schneller geschwommen öfter, ab 0,8 m/s (Treiben in der Strömung bleibt still), getaucht nicht. Den Platscher beim Hineinfallen spielt weiter ESRPG (ab 3 m/s). Prüfung `v2_ton` **PASSED**.
- **Wasser-Feinschliff (30.10. nachts, S7even „Ja mach das alles“)**, alles in `Tools/archiv-altes-ash/add_water.mjs` (Abschnitt 5 und neu 8), Werte in `Tools/archiv-altes-ash/setup_water.py`:
  - **Auf den Wellen treiben** (`AC_AshWater.WaveBob`/`GetWaveOffset`): Beim steuernden Spieler folgt der Körper (und mit ihm die Kamera an den Augen) weich der Oceanology-Wellenhöhe, bis 1,2 m unter dem Spiegel, höchstens ±40 cm. Nur das Bild; Kapsel, Schwimmen und Netz bleiben unberührt. Welches Gewässer Wellen gibt, sagt `BP_AshWaterVolume.WaveSource` (Meer = `Ash_Meer`). Meer gemessen ±25 cm, Teich ±5 cm.
  - **Spritzer und Blasen** (`EntrySplash`, `WaterFx`, `DiveBubbles`): Sprung ins Wasser ab 3 m/s Easy Swim `P_BigSplash`, Schwimmzüge `P_SmallSplash` im Takt des Platschens, getaucht Oceanology-Kopfblasen `NS_Head_Bubbles`. Auf jedem Rechner. Die Easy-Swim-Effekte kamen aus dem Lager an denselben Pfad (`Vendor/EasySwim/WaterVisuals/EpicContent`, 9 MB, nur Engine-Verweise).
  - **Waten**: Die ESRPG-Schritte erkennen Wasser über unsere Wasserflächen schon selbst und spielen Wasserschritte – nichts zu bauen, nur geprüft.
  - **Nasse Haut** (`WetLook`): MetaHuman-Haut (Körper `M_AshSkinBaked`, Gesicht `M_AshFaceBaked`) mit der Nässe glatter und glänzender (Rauheit × 0,15, Glanz × 2,5 bei 100 %), trocknet mit der Nässe zurück, auf jedem Rechner.
  - **Gegenstände treiben** (neues Bauteil `AC_AshFloat` an ESRPG `BP_Item`, Eintrag `docs/reference/esrpg-lehren.md`): Auftrieb nach Eintauchtiefe, gedämpft, im Fluss mit der Strömung (0,35 m/s), im Meer mit den Wellen. Riverologys eigener Auftrieb ist am Fluss aus (`Enable Buoyancy`), er trieb mit 4 m/s.
  - **Ufer** (`Tools/archiv-altes-ash/wasser_ufer.py`): Oceanology-Manager `Ash_OceanManager` über der Landschaft, die Landschaft trägt die Oceanology-Höhentextur. Beim Spielstart bekommen Meer und See die Höhenaufnahme: im Flachen ruhige Wellen, Schaum über Distanzfelder. Bei der leichten Brise (Beaufort 2) bleibt es ruhig; Brandung zeigt sich ab starkem Wind (Probe Beaufort 6).
  - **Testkarte**: Schild und Prüfpunkt am Strand (`Tools/testkarte_v2/meer.py`, `V2_wasser_Meer_Wellen_P`).
  - **Prüfungen** (alle PASSED): `v2_welle`, `v2_fx`, `v2_nass`, `v2_treiben`, `v2_ufer`, `v2_leistung`; dazu erneut `v2_fluss`, `v2_meer`, `v2_see`, `v2_koop`, `v2_stroemung`, `v2_ton`, `aufheben`, `check_item_sync`.
  - **Leistung** (`v2_leistung`, Blick vom Strand über Meer und Dorf): alle Gewässer zusammen unter 1 ms je Bild, im Rauschen. Nichts zu verkleinern.
- **Bilder**: `Tools/archiv-altes-ash/wasser_plugins_bilder.py` (Editor-Kamera) und `Tools/archiv-altes-ash/wasser_plugins_spielbilder.py` (aus dem Spiel, unter Wasser).

## Entscheidungen

- **Kein Lager-Umweg.** Das Lager ist für `/Game`-Pakete gebaut. Code-Plugins haben einen eigenen Speicherort, dort gibt es nichts einzusortieren.
- **Alle Spielregeln bleiben beim Ash-Wassersystem.** Das Plugin-Schwimmen bleibt aus, damit ESRPG-Ausdauer und Luft nicht doppelt laufen.
- **Meeresspiegel −0,5 m** wie Teich und Fluss. Dazu ist das Meer begrenzt (`EnableInfinity` aus), denn ein unendliches Meer läge auch im Teich und im Flussbett.
- **Unterwasser-Bild überall vom Plugin** (seit 29.10. vormittags auch im Meer, siehe Fehler).
- **Fluss ohne Distanzfeld-Masken.** Im flachen Bett zeichneten sie scharfe dunkle Kleckse. Ohne sie wirkt der Fluss gleichmäßig dunkelgrün.
- **Strömung als Eingabe, nicht als Kraft.** Eine Eingabe geht mit der Bewegung an den Server und läuft im Koop ohne Korrekturen. Eine Kraft oder ein Geschwindigkeits-Schub auf beiden Seiten weicht je nach Bildrate ab. Grenze: Mit dem Strom wird man nicht schneller als das volle Schwimmtempo.
- **Angeln und Boote** sind nicht Teil dieses Baus (später).
- **Wellen nur im Bild des eigenen Spielers** (30.10.): Bei Mitspielern glättet Unreal die Lage des Körpers selbst. Ein zusätzlicher Versatz dort hätte geruckelt. Mitspieler sehen die Figur auf ruhiger Höhe.
- **Eigenes Treib-Bauteil statt Oceanology-Auftrieb** (30.10.): Es wirkt in allen drei Gewässern gleich (auch im Riverology-Fluss), kennt unsere Strömung und kommt ohne Plugin-Bauteile an ESRPG-Gegenständen aus.
- **Wind bleibt bei Beaufort 2** (30.10.): Stärkerer Wind ändert das Schwimmen (Wellenhöhe). Er gehört zum Wetter am Schluss.

## Gelernt

- Python kennt `RerunConstructionScripts` nicht. `EditorActorSubsystem.set_actor_transform(a, a.get_actor_transform())` lässt das Construction Script laufen. Eigenschaft neu setzen reichte bei Riverology nicht.
- Oceanology-Gitter: ein Quadrat um die auf die Kachelgröße eingerastete Actor-Lage, halbe Kante = Kachelgröße × Kachelzahl. Die gemeldeten Bounds des Wasser-Meshes sind fest (±2 km) und taugen nicht zum Messen.
- Oceanology setzt die Unterwasser-Box nur im Konstruktor. Eigene Lage und Größe bleiben erhalten, solange das Meer nicht unendlich ist.
- Riverology-Unterwasser-Werte stecken in der Blueprint-Struktur `Underwater`. Die Feldnamen tragen Kennungen, deshalb per `export_text`/`import_text` ändern.
- `TraceTypeQuery` kennt in Python nur die Kanäle 1 und 2. Eigene Kanäle (WaterTrace) gehen nicht.
- Reine Blueprint-Knoten rechnen bei jeder Abfrage neu: Wer einen geglätteten Wert erst speichert und danach noch einmal benutzt, ist einen Schritt voraus (Körper lag 1–2 cm vor dem Sollwert). Erst benutzen, dann speichern.
- Oceanology-Wasserflächen haben „BlockAll“, aber ohne Kollisions-Geometrie: Gegenstände fallen durch. Riverology-Flussstücke sind „OverlapAll“; Riverology treibt überlappende Physik-Körper mit eigenem Auftrieb (`Enable Buoyancy`).
- Python kann nicht instanz-bearbeitbare Blueprint-Variablen nicht setzen; für Prüfungen kleine `Debug…`-Funktionen (z. B. `DebugSetWetness`).
- Ein Auftrieb mit kurzem Eintauchbereich federt stark (Gegenstand sprang aus dem Wasser); Dämpfung etwa kritisch wählen und je Bild auf die ganze Geschwindigkeit begrenzen.
- Kontrollbilder: `take_high_res_screenshot` mit Kamera-Actor und Szenen-Kamera lieferten vertauschte oder veraltete Bilder. Zuverlässig ist Editor-Kamera per `set_level_viewport_camera_info` + `take_high_res_screenshot` ohne Kamera, im Zeittakt.

## Fehler

- Die Prüfung füllte zuerst innerhalb der 2-Sekunden-Sperre nach dem Trinken. Das war ein Fehler der Prüfung, nicht des Spiels.
- Fleckiger Fluss (gemeldet 29.10. morgens): Oceanology legt um das Meeres-Gitter einen 2 km breiten Fernring (`bUseFarMesh`), standardmäßig 10 cm unter dem Spiegel. Er lag im Flussbett fast auf Flusshöhe und stach fleckig türkis durch. Behoben: Fernring auf −10 m (`quad(..., fern=-950)`), unter dem tiefsten Landschaftspunkt, nur noch als Horizont hinter dem Kartenrand sichtbar. Der See hat keinen Fernring.
- Kante unter Wasser im Badeteich (S7even, 29.10.): Das Lichtflecken-Decal des Oceanology-Sees (19 m) war kleiner als der Teich (40 m), dahinter zeichnete noch das alte ESRPG-Decal (ein Decal ist kein Primitive und blieb beim Ausblenden an). Behoben: Decal und Nebel-Würfel des Sees auf die Unterwasser-Box (44 m) gezogen, ESRPG-Decal aus.
- Meer ohne Oceanology-Unterwasserbild im Spiel: Oceanology schaltet die Unterwasser-Box des Meeres ohne Kollision. Der begrenzte Postprozess prüft „Kamera in der Box“ über die Physik und findet ohne Kollision nichts (Engine `UPostProcessComponent::EncompassesPoint`). Beim See ist die Kollision an, deshalb ging es dort. Behoben: Box „nur Abfrage“, alle Kanäle ignoriert (`wasser_plugins.py`), `AshWater_Meer` zeigt jetzt das Plugin-Bild (`build_water_volumes.py`, `check_water.py`). Gefunden per Spiel-Probe: begrenzt kein Bild, unbegrenzt Bild, kleine Box kein Bild, mit Kollision Bild.
- Dunkler Fluss, harte Mündung: Riverology-`Surface_Light.Absorption` ist eine Sichtweite je Farbkanal (größer = klarer, nicht stärker schluckend). Von (200, 250, 180) auf (150, 420, 380): klar und blaugrün wie das flache Meer.
- 30.10.: Die Spieler-Anzahl für Play stand auf 1 (vermutlich nach `Tools/archiv-altes-ash/shots_uds.py`); Koop-Prüfungen schlugen mit „kein Mitspieler“ fehl. `check_water.py` stellt für Koop-Teile jetzt selbst auf 2 und danach zurück.
- 30.10.: Der kleine Spritzer war mit halber Größe kaum sichtbar, jetzt volle Größe. Der Nässe-Glanz war mit Rauheit × 0,4 kaum zu sehen, jetzt × 0,15.
- Der erste Lauf von `build_water_volumes.py` brach an der noch nicht instanz-bearbeitbaren Variable ab. `setup_water.py` führt sie jetzt in `INSTANCE_EDITABLE`.

## Offen

- **Alte Wasser-Prüfungen auf `L_AshTests`** (unterwasser, trinken, behaelter, krug, trinken_koop) schlagen mit „Testbecken: keine Stelle mit 2,5 m Tiefe“ fehl. Die Karte wurde am 28.10. um 20:38 von einem anderen Chat geändert (Becken-Umzug nach V2). Die neuen V2-Teile decken dieselben Funktionen ab. Der Testkarten-Chat ist informiert.
- **Packen fürs Spiel (30.10. geklärt):** Beide Plugins bringen ihren Quellcode für Windows mit, aber keine fertigen Teile fürs gepackte Spiel. Ash ist ein Blueprint-Projekt; beim Packen übersetzt Unreal die Plugins dann selbst und braucht dafür Visual Studio (Build Tools mit C++). Auf dem Rechner ist keins installiert. Entscheidung S7even: vor dem ersten Packen installieren.
- **Kleidung glänzt nicht nass** (die Kleidungs-Materialien haben keinen gemeinsamen Regler).
- **Leichen und gefällte Stämme treiben nicht** (nur herausgefallene Gegenstände).
- **Tal (`L_AshValley`):** bleibt beim Engine-Wasser bis „Tal am Schluss“. Neue Gewässer kommen ab jetzt aus den Plugins.
