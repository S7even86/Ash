# Wasser-Plugins Riverology und Oceanology – Bericht (29.10.2026, Nachtbau)

Auftrag von S7even (28./29.10.): Riverology und Oceanology aus dem Download-Ordner einbauen, „wir benutzen das ab jetzt“. Voll funktionsfähig mit allen Spielerfunktionen, ohne Unterbrechung, Entscheidungen selbst treffen, die Abstimmung mit den anderen Chats läuft über diesen Chat. Zusatz: Auch der Fluss soll das Unterwasser-Bild des Plugins zeigen, weil „das Design der Packs halt gut ist“.

Handtest: [Liste](../tests/2026-10-29-wasser-plugins-handtest.md), Seite mit Urteils-Knöpfen https://claude.ai/artifact/PvLTn4LKkgK7PDZezUNXXW

## Gebaut

- **Einbau** (e83e81d74): Beide Plugins sind Code-Plugins mit fertigen 5.8-DLLs. Sie liegen deshalb nicht im Lager, sondern im Engine-Plugin-Ordner `G:/Unreal Engine/UE_5.8/Engine/Plugins/Marketplace/` (`Riverolo81465b9d4659V11`, `Oceanoloaa8f47f50db8V11`) und sind in `Ash.uproject` eingeschaltet. Nicht im Repo. Herkunft in `reference/lager-lizenzen.md` (❓, vor dem Release klären).
- **Testkarte V2, Landschaft** (c36c1922b, e83e81d74): `Tools/testkarte_v2/landschaft.py` formt ein Flussbett im Südstreifen (S-Kurve um y 138 m, Bett −3 m, Wasserspiegel −0,5 m) und einen Strand am Ostrand (ab x 160 m weich bis −8 m). Süd- und Nordrand fallen ab x 144 m ins Meer ab. Sand am Strand, Schlamm im Bett, kein Gras unter Wasser. Dorf und Teich sind gemessen unverändert.
- **Sichtbares Wasser** `Tools/wasser_plugins.py`:
  - `Ash_Fluss`: Riverology, 315 m, 30 Flächenstücke. Unterwasser-Nebel klar und grünlich statt trüb oliv, Distanzfeld-Masken aus.
  - `Ash_Meer`: Oceanology, begrenzt, Fläche x 144–3216 m. Unterwasser-Box an der Küste, Wellen „Light Breeze“.
  - `Ash_Badeteich`: Oceanology-See, 44 m. Die alte ESRPG-Fläche ist ausgeblendet.
- **Spielregeln** `Tools/build_water_volumes.py`:
  - 35 Paare aus Schwimm-Volumen und Wasserfläche entlang des Riverology-Flusses.
  - Ein Paar über dem Meer (1,6 × 1,6 km, Typ Meer).
  - Ein unsichtbarer Meeresboden `AshWater_Meer_Boden` auf −8 m, damit hinter der Landschaft niemand ins Leere fällt.
- **AC_AshWater** (`Tools/add_water.mjs`, neu mit `--only` für einzelne Funktionen):
  - Meerwasser macht durstiger: −10 Durst und die Meldung „Salzwasser – davon wirst du nur durstiger.“
  - Füllen mit Meerwasser geht nicht: „Meerwasser taugt nicht für deine Behälter.“
  - Bei Plugin-Wasser zeigt das Plugin sein Unterwasser-Bild, unser Bild bleibt aus, der Unterwasser-Ton läuft weiter. Das steuert `bPluginUnderwater` an `BP_AshWaterVolume`.
- **Prüfungen** `Tools/check_water.py`:
  - `v2_fluss`: schwimmen, tauchen, Plugin-Bild, nass, watend trinken +25, Trinkschlauch füllen.
  - `v2_meer`: Meeresboden, schwimmen, tauchen, Salzwasser −10, nicht füllbar.
  - `v2_see`: schwimmen, tauchen, Plugin-Bild, Gegenprobe ohne Kennzeichen zeigt das eigene Bild.
  - `v2_koop`: Der Mitspieler schwimmt im Meer und trinkt Salzwasser, Server und sein Fenster stimmen überein.
  - Alle **PASSED**.
- **Strömung im Fluss** (29.10. abends): `BP_AshWaterVolume.FlowInput` (Anteil der Schwimm-Eingabe, Vorgabe je Wassertyp in `Tools/water_presets.py`, Fluss 0,35, sonst 0). `AC_AshWater.RiverCurrent` (aus `EntryBrake`, jedes Bild, nur beim steuernden Spieler) gibt beim Schwimmen über so einer Fläche eine Bewegungs-Eingabe in Blickrichtung der Fläche dazu, also flussabwärts. Ohne Taste treibt man 0,5 m/s, gegen den Strom kommt man langsamer voran. Prüfung `v2_stroemung`: Fluss 0,52 m/s, Badeteich 0, Mitspieler 0,53 m/s, Server und sein Fenster 3 cm auseinander, **PASSED**. Schild und Prüfpunkt am Nordufer: `Tools/testkarte_v2/fluss.py`.
- **Wasser-Töne** (29.10. abends): Der Riverology-Fluss rauscht schon selbst (sein Ton wandert am Ufer mit). Oceanology schaltet sein Wellen-Bauteil nie ein, deshalb `Tools/wasser_toene.py`: drei Brandungs-Quellen an der gemessenen Uferlinie (Tonhöhe 0,96/1,0/1,04 gegen Überlagerung) und eine am Badeteich, Label `AshTon_*`. Schwimm-Platschen: `AC_AshWater.WaterFx` (aus `EntryBrake`, jedes Bild auf jedem Rechner, nur Ton) spielt an der Oberfläche alle 0,9 s den Riverology-Platscher, schneller geschwommen öfter, ab 0,8 m/s (Treiben in der Strömung bleibt still), getaucht nicht. Den Platscher beim Hineinfallen spielt weiter ESRPG (ab 3 m/s). Prüfung `v2_ton` **PASSED**.
- **Bilder**: `Tools/wasser_plugins_bilder.py` (Editor-Kamera) und `Tools/wasser_plugins_spielbilder.py` (aus dem Spiel, unter Wasser).

## Entscheidungen

- **Kein Lager-Umweg.** Das Lager ist für `/Game`-Pakete gebaut. Code-Plugins haben einen eigenen Speicherort, dort gibt es nichts einzusortieren.
- **Alle Spielregeln bleiben beim Ash-Wassersystem.** Das Plugin-Schwimmen bleibt aus, damit ESRPG-Ausdauer und Luft nicht doppelt laufen.
- **Meeresspiegel −0,5 m** wie Teich und Fluss. Dazu ist das Meer begrenzt (`EnableInfinity` aus), denn ein unendliches Meer läge auch im Teich und im Flussbett.
- **Unterwasser-Bild überall vom Plugin** (seit 29.10. vormittags auch im Meer, siehe Fehler).
- **Fluss ohne Distanzfeld-Masken.** Im flachen Bett zeichneten sie scharfe dunkle Kleckse. Ohne sie wirkt der Fluss gleichmäßig dunkelgrün.
- **Strömung als Eingabe, nicht als Kraft.** Eine Eingabe geht mit der Bewegung an den Server und läuft im Koop ohne Korrekturen. Eine Kraft oder ein Geschwindigkeits-Schub auf beiden Seiten weicht je nach Bildrate ab. Grenze: Mit dem Strom wird man nicht schneller als das volle Schwimmtempo.
- **Angeln und Boote** sind nicht Teil dieses Baus (später).

## Gelernt

- Python kennt `RerunConstructionScripts` nicht. `EditorActorSubsystem.set_actor_transform(a, a.get_actor_transform())` lässt das Construction Script laufen. Eigenschaft neu setzen reichte bei Riverology nicht.
- Oceanology-Gitter: ein Quadrat um die auf die Kachelgröße eingerastete Actor-Lage, halbe Kante = Kachelgröße × Kachelzahl. Die gemeldeten Bounds des Wasser-Meshes sind fest (±2 km) und taugen nicht zum Messen.
- Oceanology setzt die Unterwasser-Box nur im Konstruktor. Eigene Lage und Größe bleiben erhalten, solange das Meer nicht unendlich ist.
- Riverology-Unterwasser-Werte stecken in der Blueprint-Struktur `Underwater`. Die Feldnamen tragen Kennungen, deshalb per `export_text`/`import_text` ändern.
- `TraceTypeQuery` kennt in Python nur die Kanäle 1 und 2. Eigene Kanäle (WaterTrace) gehen nicht.
- Kontrollbilder: `take_high_res_screenshot` mit Kamera-Actor und Szenen-Kamera lieferten vertauschte oder veraltete Bilder. Zuverlässig ist Editor-Kamera per `set_level_viewport_camera_info` + `take_high_res_screenshot` ohne Kamera, im Zeittakt.

## Fehler

- Die Prüfung füllte zuerst innerhalb der 2-Sekunden-Sperre nach dem Trinken. Das war ein Fehler der Prüfung, nicht des Spiels.
- Fleckiger Fluss (gemeldet 29.10. morgens): Oceanology legt um das Meeres-Gitter einen 2 km breiten Fernring (`bUseFarMesh`), standardmäßig 10 cm unter dem Spiegel. Er lag im Flussbett fast auf Flusshöhe und stach fleckig türkis durch. Behoben: Fernring auf −10 m (`quad(..., fern=-950)`), unter dem tiefsten Landschaftspunkt, nur noch als Horizont hinter dem Kartenrand sichtbar. Der See hat keinen Fernring.
- Kante unter Wasser im Badeteich (S7even, 29.10.): Das Lichtflecken-Decal des Oceanology-Sees (19 m) war kleiner als der Teich (40 m), dahinter zeichnete noch das alte ESRPG-Decal (ein Decal ist kein Primitive und blieb beim Ausblenden an). Behoben: Decal und Nebel-Würfel des Sees auf die Unterwasser-Box (44 m) gezogen, ESRPG-Decal aus.
- Meer ohne Oceanology-Unterwasserbild im Spiel: Oceanology schaltet die Unterwasser-Box des Meeres ohne Kollision. Der begrenzte Postprozess prüft „Kamera in der Box“ über die Physik und findet ohne Kollision nichts (Engine `UPostProcessComponent::EncompassesPoint`). Beim See ist die Kollision an, deshalb ging es dort. Behoben: Box „nur Abfrage“, alle Kanäle ignoriert (`wasser_plugins.py`), `AshWater_Meer` zeigt jetzt das Plugin-Bild (`build_water_volumes.py`, `check_water.py`). Gefunden per Spiel-Probe: begrenzt kein Bild, unbegrenzt Bild, kleine Box kein Bild, mit Kollision Bild.
- Dunkler Fluss, harte Mündung: Riverology-`Surface_Light.Absorption` ist eine Sichtweite je Farbkanal (größer = klarer, nicht stärker schluckend). Von (200, 250, 180) auf (150, 420, 380): klar und blaugrün wie das flache Meer.
- Der erste Lauf von `build_water_volumes.py` brach an der noch nicht instanz-bearbeitbaren Variable ab. `setup_water.py` führt sie jetzt in `INSTANCE_EDITABLE`.

## Offen

- **Alte Wasser-Prüfungen auf `L_AshTests`** (unterwasser, trinken, behaelter, krug, trinken_koop) schlagen mit „Testbecken: keine Stelle mit 2,5 m Tiefe“ fehl. Die Karte wurde am 28.10. um 20:38 von einem anderen Chat geändert (Becken-Umzug nach V2). Die neuen V2-Teile decken dieselben Funktionen ab. Der Testkarten-Chat ist informiert.
- **Packen fürs Spiel:** Die Plugins bringen nur Editor-DLLs mit. Beim ersten Packen klären, ob Ash dafür ein C++-Projekt braucht.
- **Tal (`L_AshValley`):** bleibt beim Engine-Wasser bis „Tal am Schluss“. Neue Gewässer kommen ab jetzt aus den Plugins.
