# Brushify-Doku: was davon für Ash zählt

Quelle: https://www.brushify.io/docs, gelesen am 07.10.2026. In eigenen Worten zusammengefasst.
Brushify liegt in Ash unter `/Game/Vendor/Brushify` (Pfade in der Doku beginnen mit `Content/Brushify`).

## 1. Direkt nützlich

| Thema | Was die Doku sagt | Was es für Ash heißt |
|---|---|---|
| **Wind** | Alle Brushify-Pflanzen hängen an `Materials/Wind/MPC_Wind` (Stärke). Die Richtung steht fest in `MF_GlobalWind` (Vorgabe 75,0,0). Man kann sie als Vektor `WindDirection` ins MPC legen und zur Laufzeit per Blueprint setzen. Die Kopplung an einen `WindDirectionalSource`-Actor ist beschrieben (Beispiel UDW). | **Lücke:** Bisher setzt nur der Level-Blueprint von `L_AshValley` (aus der Demo) `MPC_Wind`, und zwar einmal beim Start. Unser Wetter (`BP_AshSkyDriver_DVS`) treibt es nicht. Bei Sturm biegen sich die Brushify-Bäume also nicht stärker. → Beim nächsten Wetter-Schritt den Sturm-Wert in `MPC_Wind` schreiben und die Richtung aus dem vorhandenen `WindDirectionalSource` übernehmen. |
| **Wasser** | Ein einfacher Ozean- und See-Shader ist dabei. Der Artikel selbst ist nur ein Video. | Bestätigt die Entscheidung vom 04.10.: `Materials/Water/Ocean/MI_Forest_Inst` für den See, `MI_Ocean_Inst` später fürs Meer. |
| **Nässe/Pfützen** | Ebenen bekommen eigene Roughness-Karten (nasser Schlamm, Pfützen). Nur als Video. | Passt zu Regen und Nässe aus dem Wetter. Für später merken: Regen macht den Boden glänzend. |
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

## 3. Für Ash nicht relevant

Voxel- und Kugelwelten, SmartBrush-Riesenwelten (bis 256 km²), Hemisphere Skies, Ultra Dynamic Sky/Weather (wir haben DVS und eigenes Wetter).
