# Handtest Schmelzofen als Rennofen, Esse gestrichen (Kapitel 16, 29.10.)

Der Schmelzofen hat ein neues Modell (S7even 29.10. „Passt so“): ein Rennofen aus Lehm, 1,75 m hoch, mit Steinsockel, Schlackenbogen vorn, Schlacke davor, Tonrohr für den Blasebalg und einem Holzkohlehaufen (`Tools/blender/make_rennofen.py`, `Tools/archiv-altes-ash/build_rennofen.py`, eingesetzt mit `Tools/archiv-altes-ash/setup_rennofen.py`). Feuer und Licht sitzen jetzt im Bogen, aus der Gicht steigt Rauch, solange der Ofen arbeitet. Die Esse ist gestrichen (S7even: „Esse weglassen und Stahl über Spieler-Level freischalten“): Der Schmelzofen hat keine Stufen mehr, den Stahlklumpen (2 Eisenklumpen + 2 Holzkohle) gibt es direkt am Ofen ab Schmieden 3. Der Amboss bleibt unverändert (Löschtrog → Stufe 2, Blasebalg → Stufe 3). Ohne Play geprüft: Rezept-Info, Rezeptlisten. Mit Play geprüft: `check_station_level.py` PASSED (Ofen allein auf „Furnace“, Amboss-Stufen wie bisher, Server und Mitspieler).

Ort: Testkarte `L_AshTests_V2`, Hof „Herstellen“, Schmelzofen `Ash_Test_WB_Schmelzofen`; Erz, Holzkohle und Brennstoff aus den Kisten im Hof. Punkt 6 zu zweit.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Aussehen | Zum Schmelzofen gehen, rundherum ansehen | Lehmschacht mit Steinsockel, Bogen vorn, Schlacke, Tonrohr, Kohlehaufen; nichts schwebt, keine Reste des alten Ofens (keine Klappe) |
| 2 | Setzen | Einen neuen Schmelzofen bauen und setzen | Vorschau zeigt den Rennofen, er steht gerade; Symbol im Inventar zeigt den Rennofen |
| 3 | Brennen | Holzkohle als Brennstoff einlegen, 2 Kupfererz → Kupferklumpen herstellen | Feuer und Licht brennen im Bogen, Rauch steigt aus der Gicht; nach dem Herstellen ist der Rauch weg |
| 4 | Stahl ohne Esse | Mit Schmieden 3: Schmelzofen öffnen, 2 Eisenklumpen + 2 Holzkohle | „Stahlklumpen“ steht in der Liste, ohne dass eine Esse daneben steht; unter Schmieden 3 fehlt er |
| 5 | Esse ist weg | Werkbank und Stationen-Kiste ansehen | Kein Rezept und kein Bau-Gegenstand „Esse“ mehr |
| 6 | Koop | Zu zweit: einer lässt den Ofen arbeiten, der andere schaut zu | Beide sehen Feuer und Rauch kommen und gehen |
