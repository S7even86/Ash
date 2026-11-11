# Brushify-Doku: was davon für Ash zählt

Quelle: https://www.brushify.io/docs, gelesen am 07.10.2026. In eigenen Worten zusammengefasst.
Brushify liegt in Ash unter `/Game/Vendor/Brushify` (Pfade in der Doku beginnen mit `Content/Brushify`).

## 1. Direkt nützlich

| Thema | Was die Doku sagt | Was es für Ash heißt |
|---|---|---|
| **Wind** | Alle Brushify-Pflanzen hängen an `Materials/Wind/MPC_Wind` (Stärke). Die Richtung steht fest in `MF_GlobalWind` (Vorgabe 75,0,0). Man kann sie als Vektor `WindDirection` ins MPC legen und zur Laufzeit per Blueprint setzen. Die Kopplung an einen `WindDirectionalSource`-Actor ist beschrieben (Beispiel UDW). | **Lücke:** Bisher setzt nur der Level-Blueprint von `L_AshValley` (aus der Demo) `MPC_Wind`, und zwar einmal beim Start. Unser Wetter (`BP_AshSkyDriver_DVS`) treibt es nicht. Bei Sturm biegen sich die Brushify-Bäume also nicht stärker. → Beim nächsten Wetter-Schritt den Sturm-Wert in `MPC_Wind` schreiben und die Richtung aus dem vorhandenen `WindDirectionalSource` übernehmen. |
| **Wasser** | Ein einfacher Ozean- und See-Shader ist dabei. Der Artikel selbst ist nur ein Video. | Bestätigt die Entscheidung vom 04.10.: `Materials/Water/Ocean/MI_Forest_Inst` für den See, `MI_Ocean_Inst` später fürs Meer. |
| **Nässe/Pfützen** | Ebenen bekommen eigene Roughness-Karten (nasser Schlamm, Pfützen). Nur als Video. | **Schon eingebaut** (siehe §4): `M_Landscape` und `M_Foliage_Master` lesen Regen und Schnee aus dem DVS-`MPC_SnowandRain`, und unser `BP_AshSkyDriver` schreibt es. Pfützen gibt es als eigene Malebene (`Puddles_LayerInfo`). |
| **Triplanar** | In `MI_Landscape` gibt es den Schalter „Reduce Texture Stretching on Slopes (Triplanar)“. Er nimmt das Verziehen an Steilhängen. | Kostet Shader-Leistung. Nur einschalten, wenn im Tal sichtbare Streifen an Hängen stören. Vorher und nachher fps messen. |
| **Klippen** | Steile Hänge mit Klippen-Meshes zustellen statt mit dem Landschaftsshader. Mit Nanite, World Partition und HLOD ist das günstig. | Deckt sich mit unserer Linie „Detail durch Meshes“. |
| **Glatte Landschaft** | Spielbare Flächen glatt halten. Details kommen über Material und Meshes, nicht über Polygone. Grund: Kapsel bleibt nicht hängen, Gras und Prozedural-Foliage setzen sauberer. | Regel für den Talbau: Hänge, auf denen man läuft, glätten. |
| **Eigene Ebenen** | Neue Malebene: `MF_Mud` (+ `_Normals`, `_Roughness`) kopieren, Texturen tauschen, in `MF_LandscapeLayers` am Layer Blend anhängen. Ab Werk gibt es 11 Ebenen. | Weg für die „Mehrschicht-Materialien“ (Abend-Levelbau 03.10.). Erweitern statt ersetzen, so wie am 06.10. entschieden. |
| **Gras** | Dichte, Größe und eigene Gras-Meshes über die Grasstype-Dateien, die an den Malebenen hängen. | Stellschraube für fps (Dichte) und für eigenes Gras. |
| **Schritt-Geräusche** | Brushify selbst erkennt keinen Untergrund. Die Doku verweist auf ein Fremd-Framework. | Bei uns erledigen das die Phys-Materialien der Ebenen (gemappt auf die 6 ESRPG-Oberflächen). Kein Kauf nötig. |
| **Packs zusammenlegen** | Mehrere Brushify-Packs teilen Shader. „Add to project“ mit Überschreiben führt sie zusammen. | Ein weiteres Brushify-Biom später erst ins Lager holen, dort zusammenführen und dann nach `Vendor/Brushify` migrieren. |

## 2. Vorsicht

- **Nanite plus Displacement:** Die Doku nennt `r.Nanite.Tessellation=1` und `r.NaniteAllowTesellation=1`. Ash hat nur `r.Nanite.AllowTessellation=1`. Mit RVT flacht die Landschaft ab, wenn man den Displacement-Kanal nicht durch `MF_RVT_Blending`, `MF_RVT_Landscape` und `M_Landscape` reicht. **Wichtig:** Malen bei aktivem Nanite auf der Landschaft kann den Editor abstürzen lassen. Also vor dem Malen Nanite ausschalten. Für den Slice nicht anfassen, weil es Leistung kostet.
- **Movie Render Queue** stürzt mit Brushify oft ab (bekannter Fehler). Für Trailer später beachten.
- **World Composition** ist veraltet. Wir nutzen World Partition.

## 3a. Weitere Punkte aus den restlichen Artikeln

- **Movie Render Queue:** Der Absturz kommt daher, dass beim Rendern das Gras der ganzen Karte auf einmal geladen wird. Abhilfe: in den Game Overrides „Flush Grass Streaming“ aus und 100 Warm-Up-Frames, notfalls `grass.CullDistanceScale 4` nur für die Aufnahme.
- **Raytracing:** Brushify warnt, dass Hardware-Raytracing das Unreal-Gras sehr teuer macht. Ash hat seit dem 04.10. abends HW-RT an, für den Brushify-Look. → Mit der Messung unten prüfen.
- **Alpha-Pinsel** (`Brushify/AlphaBrushes`): Jede Textur enthält 4 Pinsel in den Kanälen R, G, B und A. Auto Rotate ausschalten und den Winkel selbst setzen. „Use Clay Brush“ verhindert, dass der Pinsel auf Höhen aufbaut. Gut für S7evens Handarbeit an Bergen und Hängen.
- **Große Welten:** Grobe Höhen erst als Blöcke (Planung), dann Details mit Alpha-Pinseln. 1 Pixel entspricht 1 m bei Skalierung 100. Die Landschaft lieber flach und niedrig aufgelöst halten. Für unser 2-km-Tal passt der 2041er Preset.
- **SmartBrush** (nicht-destruktive Pinsel): Funktioniert nur bei quadratischer Landschaft mit Mitte im Nullpunkt. Unser Tal ist so nicht aufgebaut, also nicht nutzen.
- Die Videos (14 Stück, meist aus UE4-Zeiten) ließen sich nicht auslesen: YouTube gibt mir keine Transkripte.

## 4. Nachgeschaut in den Ash-Dateien (07.10., nur gelesen, `Tools/archiv-altes-ash/probe_brushify.py`, `probe_brushify2.py`)

Das Tal nutzt `Vendor/Brushify/Maps/Fantasy/MaterialOverrides/MI_Landscape_2041`. Darin sind Tessellation, RVT, POM und Triplanar aus. Gut für die Leistung.

**Leistung: Stellschrauben, die wir haben (alle erst messen, dann setzen)**

Zur Erinnerung: Das Tal ist auf der Render-Seite begrenzt (130.000 Instanzen, 9 ms Sichtbarkeit), und der Grafikspeicher ist knapp.

1. **Gras-Schatten.** Langes Gras (`LG_Grass` → `S_LongGrass`, Dichte 140, bis 33 m) und Kiesel (Dichte bis 400) werfen Schatten. Mit Virtual Shadow Maps und Wind-Bewegung ist das teuer, weil die Schattenseiten jedes Bild neu gerechnet werden. Kleeblätter und Blumen haben bereits keine Schatten.
   → Probe: Schatten für Kiesel aus, langes Gras nur bis etwa 15 m mit Schatten.
2. **Gras-Dichte und Reichweite** global per Konsole: `grass.DensityScale` und `grass.CullDistanceScale`. Damit lässt sich vorher und nachher sauber messen. Später gehört das in die Grafik-Einstellung „Vegetation“.
3. **Ungenutzte Grastypen ausschalten.** `MI_Landscape_2041` hat 13 Gras-Schalter an, auch Wüste, Schnee, Strand und Krater. Malebenen, die das Tal nicht nutzt, erzeugen zwar kein Gras, kosten aber Shader-Arbeit beim Gras-Aufbau.
   → Nur Gras, Trockengras, Wald, Felsen und Schlamm anlassen. Das ist eine Material-Änderung im Vendor-Ordner, der nicht in git liegt, also vorher eine Kopie anlegen.
4. **RVT (Runtime Virtual Texture).** Der Schalter „Use Runtime Virtual Texture“ und `VT_Landscape_Example` sind vorhanden. Damit wird das teure Mehrschicht-Material einmal in eine Textur gerechnet. Das spart GPU-Zeit, hilft aber wenig, solange die Render-Seite der Engpass ist. Achtung: Mit Nanite-Displacement wird die Landschaft dann flach (siehe §2).
5. **HLOD.** Die Fantasy-Karte bringt zwei fertige HLOD-Ebenen mit, `Fantasy_HLODLayer_Instanced` und `Fantasy_HLODLayer_Merged`. Die können wir für den offenen HLOD-Bau im Tal nehmen, statt eigene anzulegen.
6. **Fernberge.** `DistanceMeshes/FantasyMountain_01–04` sind als billige Kulisse gedacht. Im Tal werden alle Hintergrundberge (70 km) immer mitgeladen. Das gehört zum offenen Streaming-Thema.

**Weitere Funktionen, die schon im Projekt liegen**

| Was | Wo | Wofür |
|---|---|---|
| **Gras biegt sich um den Spieler** | `Materials/Landscape/Collections/PlayerPosition` (Vektor `PlayerPosition`, Wert `BendAmount` = 0, also aus) | Jeder Client schreibt seine eigene Position ins MPC, das funktioniert auch im Koop lokal. Kleiner Blueprint-Tick, eventuell nur alle paar Bilder. Schönes Detail für später. |
| **Wind** | `MPC_Wind` hat nur `GlobalWindAmount` (1.0), keinen Richtungs-Vektor | Für die Sturm-Kopplung (§1) einen `WindDirection`-Vektor ergänzen, so wie in der Doku beschrieben. |
| **Regen-Effekte** | `Maps/Fantasy/Assets/PFX/Rain/NS_Rain`, `PFX/PFX_Mist` (Nebelschwaden), `MaterialOverrides/MI_WetnessDecal`, `Decals/MI_PuddleDecal` | Bodennebel in Senken, nasse Flecken und Pfützen als Decals. Prüfen, ob sie besser aussehen als der DVS-Regen. |
| **Schlammweg** | `Maps/Fantasy/Assets/Mudroad/S_Mudroad` + `MI_Mudroad` | Für Feldwege (offener Punkt Acker/Feldweg). |
| **Boden-Decals** | `Materials/Landscape/Decals` | Detail an Wegrändern und Lagerplätzen, ohne neue Malebene. |
| **Billig-Nebel** | `Maps/Fantasy/Assets/FakeFog` (7 Wolken-Karten) | Nebelbänke ohne Volumen-Nebel-Kosten. Stil prüfen. |

## 5. Für Ash nicht relevant

Voxel- und Kugelwelten, SmartBrush-Riesenwelten (bis 256 km²), Hemisphere Skies, Ultra Dynamic Sky/Weather (wir haben DVS und eigenes Wetter).
