# Bericht: Essen-Umzug vom Lager nach Ash (27.–28.10.2026)

Plan: [`docs/superpowers/plans/2026-10-27-essen-umzug.md`](../superpowers/plans/2026-10-27-essen-umzug.md). Handtest: [`docs/tests/2026-10-27-essen-umzug-handtest.md`](../tests/2026-10-27-essen-umzug-handtest.md),
Seite https://claude.ai/artifact/5YtwT3BhUmBP11xbhdcnGa. Werte: [`docs/reference/essen-werte.md`](../reference/essen-werte.md). Bedienung: Anleitung §57.
Am 28.10. lief die Fortsetzung A–E ohne S7even. Alles daraus ist ein **Vorschlag**, den S7even ändern kann.

## Gebaut

**27.10. mit S7even (Aufgaben 1–6)**
- Modelle aus dem Lager nach Ash, 101 Dateien, Ordner `Ash/Items/Food/<Gegenstand>/` (76fa8c496).
- Bodenmodelle in `DT_Items`, neuer Gegenstand gekochtes Ei, Fisch verdirbt zu verdorbenem Fleisch, Sperrliste (1f372fa3a).
- Rezepte, Beute und Händler (ba70ecb74).
- Wachstumsstufen der fünf Feldpflanzen auf Ultimate Farming (5b5b57851). Mais und Kürbis wachsen nach (94007cc8e).
- Handtest-Seite (5ed9c2ca1) und Bereich „Essen und Feld“ auf `L_AshTests` (6535aba76, fc72aa3b9).
- Eigene Symbole (48ec93e6c), Pflanzen-Kollision „Complex as Simple“ (d88da9b1c).
- Wilde Feldfrüchte als Sammelpflanzen fürs Tal (0e95b72d4).

**28.10. ohne S7even (Fortsetzung A–E)**
- **A1:** Bodenmodelle auf echte Größe: Mais 22 cm, Kürbis 35, Rübe 18, gekochtes Ei 13, Maisschrot-Sack 40 (fb52efcaa, 9582f169c). Mais und Rübe liefen über Blender (ce178d526).
- **A2:** fünf Samensäcke, 15 cm, je eigene Kornfarbe (ce178d526).
- **A3:** Beete klein, mittel und groß aus dem Ultimate-Farming-Pflanzkasten mit Holzrahmen. Die Erde liegt auf Höhe der Pflanzsockel, dazu eine dunklere Dünger-Schicht (5d556ecb5).
- **A4:** Futterstellen als Holztrog, leer und voll: beim Schwein mit Rüben, beim Huhn mit Körnern. Dünger ist ein Jutesack, die Gießkanne am Boden eine Tonkanne (0d69ba9a4).
- **A5:** Bau-Symbole der Feldpflanzen (f62b99d20).
- **B6:** Verderben: roh 20 min, gebraten 40 min (bac0a3539).
- **B7/B8:** Nährwert-Tabelle, Forelle und Barsch, Texte zu Kohl, Kürbis und verbranntem Fleisch, Wirkungstexte auf Deutsch, Übersetzung neu gebaut (4347276ed, bac0a3539).
- **C:** Ecke „Kochen und Anbau“ mit Lagerfeuer, Kiste `Ash_Debug_Essen` und drei Beeten. Beete und Futterstellen zeigen das neue Modell auch im Editor (2b52cae74).
- **D11/D12:** `Tools/check_essen.py` PASSED, Leistung gemessen (edcdc6fd7). **D13:** Lizenzen (863d41554).
- **E15:** drei neue Reihen auf der Lager-Karte Essen (Commit siehe STAND).

## Entscheidungen

- **Von S7even (27.10.):**
  - Modell je Gegenstand nach Nummern der Lager-Karte.
  - Nur zwei Fischsorten.
  - Umfang nur, was ESRPG schon hat, plus Ash-Eigenes.
  - Ordner `Ash/Items/Food/<Gegenstand>/`.
  - Fisch verdirbt zu verdorbenem Fleisch.
  - Mais und Kürbis wachsen nach.
  - Scavengers-Fleisch und -Getränke dürfen nach Ash.
- **Vorschläge vom 28.10. (S7even kann ändern):**
  - **Größen:** Bodenmodelle wie oben, Samensäcke 15 cm. Beete im Pflanzkasten D_02, Grundfläche wie bei ESRPG. Tröge 122 cm (Schwein) und 68 cm (Huhn, am Boden statt Hängekasten).
  - **Werte:** Nährwerte bleiben wie bei ESRPG. Verderben roh 20 min, gebraten 40 min. Ei und Gemüse verderben nicht.
  - **Texte:** Forelle und Barsch. Verbranntes Fleisch heißt „Verkohlt. Stillt kaum den Hunger und schadet dem Magen.“
  - **Ablage:** Beete, Futterstellen und Dünger lagen erst unter `Ash/Items/Food/`. S7even hat am 28.10. einen eigenen Ordner Farming entschieden: Beete, Futtertröge, Dünger und Samen liegen jetzt unter `Ash/Items/Farming/<Gegenstand>/` (die zwei Beet-Materialien folgen, siehe Offen).
  - **Gießkanne:** In der Hand bleibt die ESRPG-Kanne (Skelett-Modell mit eigener Halte-Lage).

## Gelernt

- **Mesh neu aufbauen:** Der Neuaufbau aus der Modellbeschreibung (`build_from_static_mesh_descriptions`) verliert bei manchen Ultimate-Farming-Modellen die Farbe. Die Bau-Skalierung wirkt bei Nanite-Modellen nicht. Sicherer Weg: FBX nach Blender, dort skalieren, zurück.
- **Maßstab beim Blender-Rückweg:** Wird in Blender der Objekt-Maßstab eingerechnet, kommt das FBX in Zentimetern richtig an. Bleibt der Maßstab 0,01 stehen, braucht der Import den Faktor 100.
- **UV-Kanäle beim Zusammenfügen:** Blender übernimmt beim Zusammenfügen UVs nur aus Kanälen mit gleichem Namen. Sonst landen die Teile auf UV 0,0 und werden bunt oder einfarbig.
- **Materialien der ESRPG-Beete:** Die Beete bauen ihre Materialien zur Laufzeit aus `MainSourceMaterial` (Nässe beim Gießen) und `FertilizedSourceMaterial` (Dünger). Ein neues Modell braucht darum Kinder dieser zwei Materialien, sonst kommt die ESRPG-Farbpalette (bunte Felder).
- **Pflanzkasten-Material:** `MI_Planter_D` von Ultimate Farming hebt die Erde über World Position Offset zu Spitzen an. Für die Beete taugt es nicht.
- **Editor und Spiel:** Bau-Objekte zeigen im Editor ihre Blueprint-Vorlage, im Spiel das Tabellenmodell. Beide sollten gleich sein.
- **Was ESRPG je Objekt freigibt:** Wachstumszeit, Beet-Verweis und Gieß-Stand sind nur im Blueprint einstellbar. Eine Pflanze lässt sich nicht im Editor vorab ins Beet setzen. Dünger beschleunigt das Wachstum 20-fach.
- **Bau-Skalierung prüfen:** `get_lod_build_settings(...).build_scale3d` muss 1 sein. Ein Versuch, der „nichts bewirkt“, kann trotzdem im Modell bleiben und beim Zeichnen wirken. Beim Ersetzen per Import bleibt er erhalten.
- **Probeobjekte:** Wer im Editor ein Objekt setzt und wieder löscht, markiert `L_AshTests` als geändert, obwohl sich nichts geändert hat.

## Fehler

- Nach dem Handtest (S7even: Maiskolben „etwas zu klein“): Mais und Rübe waren im Spiel nur 9 bzw. 10 cm groß. Grund war ein Rest vom Versuch mit der Bau-Skalierung (0,42 bzw. 0,56) im Modell. Beim Zeichnen wirkte er, `get_bounding_box` zeigte ihn nicht, und der Neu-Import übernahm ihn. Deshalb zielte auch die Symbol-Kamera daneben. Behoben 28.10.: Bau-Skalierung 1, Mais 22 cm, Rübe 18 cm. Danach ließ sich der Kolben nicht aufheben (S7even: „war auch vorher schon“): Die Kollisionskiste saß 15 cm über dem Kolben, bei der Rübe 7 cm, weil sie unter dem alten Faktor entstanden war. `add_simple_collisions` legte sie immer wieder falsch an. Sie ist jetzt direkt aus den Modellgrenzen gesetzt, S7even bestätigt: geht. `check_essen.py` prüft seitdem Bau-Skalierung und Kistenlage.

- A1: Mais und Rübe waren nach dem Verkleinern grau, erst der Weg über Blender half.
- A3: Beete kamen erst 100-mal zu groß an. Die Dünger-Schicht war bunt (ESRPG-Palette). Im Editor war zuerst noch das ESRPG-Modell zu sehen.
- A4: Erst fehlten in den vollen Trögen die Körner (Innenboden falsch erkannt), dann waren die Rüben bunt (UV-Kanal).
- C10: Vorab gepflanzte, schnell reifende Beete gingen nicht (siehe Gelernt). Es stehen nur leere Beete dort.

## Offen

- **Beet-Materialien umziehen:** `MI_AshCropPlot_Soil` und `MI_AshCropPlot_Fertilized` liegen noch in `Food/CropPlot`, weil `L_AshTests` auf sie verweist. Umzug mit `Tools/essen_farming_umzug.py --materialien`, sobald die Karte ohne fremde Änderungen gespeichert werden kann.

**Handtest 28.10. (S7even):** 17 Punkte passt, G2 falsch (Gießkanne in der Hand verdreht → Kapitel 4), C1/E1/F1/G4 später (G4 gehört zum Kapitel Tiere). Pflanzengröße im Beet passt.


- **Handtest im Spiel (S7even):** alle Punkte der Handtest-Seite, dazu:
  - Beete: säen, gießen, Nass-Aussehen, Dünger-Einblendung
  - Futterstellen: Finden Hühner und Schweine den Trog?
  - Größe der Bodenmodelle
  - Nährwerte und Verderben
- **Gießkanne in der Hand:** noch das ESRPG-Modell.
- **Kein Mörser:** Im Lager liegt kein Mörser-Modell, Station Mörser bleibt ESRPG.
- **Food and Feast:** Lizenz ❓, Ash nutzt nichts daraus.
- **Neue Reihen auf der Lager-Karte Essen:** S7even wählt Getränke, Stationen und Kochstelle aus.
- **Später:** wilde Feldfrüchte ins Tal malen (Tal am Schluss).
