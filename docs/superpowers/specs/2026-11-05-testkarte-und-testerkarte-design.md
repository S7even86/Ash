# Entwurf: Testkarte und Tester-Karte (H:\ASH)

Datum: 2026-11-05 (ohne Editor, aus den Plänen und Dateigrößen in H:\ASH) · Bezug: [U3-Umrechnung](../plans/2026-11-05-u3-umrechnung.md), [U3b-Schritte](../plans/2026-11-05-u3b-bauen-schritte.md), [U4-Plan](../plans/2026-11-05-u4-fenster.md), [U4b-Schritte](../plans/2026-11-05-u4b-schritte.md), [U5-Schritte](../plans/2026-11-05-u5-schritte.md), [U6-Plan](../plans/2026-11-05-u6-ash-eigenes.md), [U6a-Schritte](../plans/2026-11-05-u6a-schritte.md), [Tester-Build](../plans/2026-11-05-tester-build.md), Raum-Übersicht [`Tools/testkarte_v2/umzug.json`](../../../Tools/testkarte_v2/umzug.json)

## Ziel
Es gibt zwei getrennte Karten in H:\ASH:
- **Testkarte `L_AshTests`:** Hier prüfen wir. Jedes U-Kapitel hat einen Platz mit blauem Schild, Prüfpunkt und Kiste oder Tisch. Die Nummern kommen aus einer einzigen Liste.
- **Tester-Karte (neu, Vorschlag `L_AshWelt`):** Hier spielen die Tester. Es ist eine kleine Welt für Koop ohne Schilder, Prüfpunkte und Testkisten.

## Vorgaben von S7even
- „Testkarte neu planen. Wir brauchen eine Testkarte und eine Karte für die Tester.“
- Die Testkarte wird mitgezogen: Neues bekommt einen Platz, Geändertes wird nachgezogen, Entferntes kommt weg (CLAUDE.md).
- Schilder sind blau. Auf den Schildern stehen die englischen Spielnamen.
- Nirgends dürfen UMPS, Dreamrise oder UMSE in Namen stehen (Gedächtnis „Keine Paket-Spuren“).
- Gegner und Tiere erscheinen nur in Spielernähe.
- Das Tal wird erst am Schluss neu gebaut (Gedächtnis „Tal am Schluss“).

## Lage heute
| Karte | Ort | Größe | Stand |
|---|---|---|---|
| `L_AshTests` | H:\ASH `/Game/Ash/World/Maps` | 11 MB | Kopie von `L_Showcase` mit Wüste (U2). Plätze 1–6 stehen. Seit 1875013 ist sie auch `ServerDefaultMap`, laut Tester-Build-Plan ist sie die Tester-Welt. |
| `L_Lobby` | H:\ASH `/Game/Ash/World/Maps` | 2,9 MB | Menükarte mit 3D-Figur (`BP_LobbyPod`), Frage 7 aus U4b |
| `L_Redirector` | H:\ASH `/Game/Ash/World/Maps` | 26 KB | Startkarte, öffnet `L_Lobby` über den Namen |
| `L_Showcase`, `L_Demo` | H:\ASH `/Game/Dreamrise_UMSE/Levels` | 11 MB, 6,9 MB | UMPS-Vorführkarten, stehen auf der Löschliste von U4b Schritt 12 |
| `L_AshTests_V2` | G:\Game `/Game/Ash/Dev/Maps` | 19 MB | altes Testdorf, Grundriss in `umzug.json` (15 Räume) |
| `L_AshValley` | G:\Game, dazu `World/Regions/Valley` 49 MB | – | Brushify-Tal, World Partition |

## Lösung

### 1. Testkarte `L_AshTests`: eine Nummernliste
Die Nummern sind schon in Commits, Handtest-Listen und Plänen vergeben. Deshalb bleiben alle schon gebauten Nummern. Neue Nummern kommen nur noch aus dieser Liste. Wer einen Platz braucht, nimmt die nächste freie Nummer und trägt sie hier ein.

| Nr. | Name (Schild) | Kapitel | Stand | Prüfpunkte |
|---|---|---|---|---|
| 1 | Timber Wall + Werkbank | U2 | gebaut | `AshT_1_TimberWall_P` |
| 2 | Resources → Hof „Waldstück“ | U3a, Ausbau U6a | gebaut / geplant | `AshT_2_Holzgruppen_P`, `_Felsen_P`, `_Tierbeute_P`, `_Sammelpflanzen_P` |
| 3 | Tools and Weapons | U3a | gebaut | – |
| 4 | Clothing → Hof „Kleidung“ | U3a, Ausbau U5 | gebaut / geplant | `AshT_4_Kleidung_P` |
| 5 | Food and Potions → Hof „Bauernhof“ | U3a, Ausbau U6a | gebaut / geplant | `AshT_5_Stall_P` |
| 6 | Crafting Stations | U3a | gebaut | `AshT_6_Stationen_P` |
| 7 | Figur (Spiegel-Ecke) | U5 | geplant | `AshT_7_Figur_P` |
| 8 | Inventory | U4a | geplant | `AshT_8_Inventory_P` |
| 9 | Crafting | U4a | geplant | `AshT_9_Crafting_P` |
| 10 | Chest | U4a | geplant | `AshT_10_Chest_P` |
| 11 | HUD | U4a | geplant | `AshT_11_HUD_P` |
| 12 | Fire | U4a | geplant | `AshT_12_Fire_P` |
| 13 | Trade | U4b | geplant | `AshT_13_Trade_P` |
| 14 | Map | U4b | geplant | `AshT_14_Map_P` |
| 15 | Werkstatthof (Baupläne, Stationsstufen) | U6b | geplant | `AshT_15_*` |
| 16 | Waffenhof (Pfeilarten, Waffengruppen) | U6b | geplant | `AshT_16_*` |
| 17 | Arena | U6b | geplant | `AshT_17_*` |
| B1–B9 | Boden, Wände, Dach, Treppen, Türen und Fenster, Aufwerten, Fahne, Platzierbares, Sonderformen | U3b | geplant | `AshT_B<n>_*_P` |

- **Widerspruch, der hier aufgelöst wird:** U4b Schritt 13 nennt „Platz 7 Trade“ und „Platz 8 Map“. Beide sind schon vergeben (7 an U5, 8 an U4a). Neu sind es 13 und 14.
- **U6b** schreibt bisher `AshT_<Nr>_…`. Neu sind es 15, 16 und 17. Verderben (Bauernhof) gehört zu Platz 5.
- **Lage:** Die Plätze 1–17 liegen als Reihe vom Startpunkt weg. Die Höfe 2, 4 und 5 bekommen eine Fläche hinter der Reihe. Das Bauviertel B1–B9 liegt als eigener Block daneben, weil Bauen viel freie Fläche braucht. Der Grundriss von `umzug.json` dient als Vorbild für Hofgrößen und Zäune, nicht als Karte. Ob die Fläche frei ist, wird im Editor geprüft (Vermutung: die Wüste der Showcase-Kopie hat Platz).
- **Ordner im Outliner:** `AshTests/<Nr>_<Name>`, zum Beispiel `AshTests/13_Trade`.

### 2. Tester-Karte `L_AshWelt`
- **Grundlage:** eine neue Kopie von `L_Showcase` unter `/Game/Ash/World/Maps/L_AshWelt`. Landschaft, Wasser, Rohstoffe, Tiere und Gegner hat UMPS dort schon für Koop gesetzt. Die Kopie ist 11 MB groß.
- **Raus:** Vorführ-Schilder, Demo-Dialog `Dialogue_MissionDemo_Dave`, Wasserzeichen und Werbetafeln, alle Testplätze.
- **Rein:**
  - vier Startpunkte nebeneinander und eine Startkiste mit Grundausstattung (Vorschlag: Stone Hatchet, Linen Shirt, Cooked Meat; Liste im Editor nach den U3a-Namen festlegen)
  - Ash-Bäume, Ash-Felsen, Sammelpflanzen und Tiere, sobald U6a sie umgestellt hat; bis dahin bleibt die UMPS-Beute
  - Gegner nur über Spawner, die in Spielernähe auslösen
- **Wächst mit:** Jedes Kapitel, das etwas Spielbares bringt, stellt es auch in die Tester-Welt (ohne Schild). Die Testkarte prüft es, die Tester-Welt zeigt es im Spiel.
- **Kochen und Start:** Der Tester-Build kocht `L_Redirector`, `L_Lobby` und `L_AshWelt`, aber nicht `L_AshTests`. `ServerDefaultMap`, „New Game“, „Host“ und das Spielstand-Fenster öffnen `L_AshWelt`. Im Editor bleibt `L_AshTests` die Startkarte.

### 3. Fallen
- **Landschaftsdaten im alten Paketordner:** `L_Lobby` und `L_AshTests` brauchen aus `/Game/Dreamrise_UMSE` die Ebenen `Levels/ShaderAssets/*_LayerInfo`, die Grasarten `Levels/GrassType` und `VT_LandscapeMask`. Die Kopie `L_AshWelt` braucht sie auch. Kopien teilen diese Dateien, sie bekommen keine eigenen.
  - Vor dem Löschen von `L_Showcase` und `L_Demo` (U4b Schritt 12) müssen sie umziehen: im Editor mit „Move“ nach `/Game/Ash/World/Landscape/` verschieben, danach „Fix Up Redirectors“. Nie per Datei-Kopie oder Python-Umbenennen ohne Redirector-Fix.
  - Danach dürfen ihre Namen kein UMSE mehr tragen.
- **Kartennamen als Text:** Kartennamen stehen in 7 Blueprints als Text (`BP_PlayerController`, `BFL_Ash`, `BFL_Shortcuts`, `S_SaveSelectorData`, `W_LevelChooser`, `W_SaveSelector`, `W_SaveSelectorItem`) und in `DefaultEngine.ini`. `L_AshWelt` muss dort überall eingetragen werden, sonst landet „New Game“ wieder auf der Testkarte. Das passiert in U4b Schritt 2.
- **Spielstände hängen an der Karte:** Ein Spielstand von `L_AshTests` lädt nicht in `L_AshWelt`. Wenn die Karte für die Tester wechselt, sind alte Tester-Spielstände weg. Den Wechsel deshalb vor der ersten Tester-Runde machen.
- **Kisten leeren sich beim Spielstart:** UMPS legt das Inventar gesetzter Kisten neu an (U3b, U6a). Die Startkiste der Tester-Welt braucht denselben Weg wie die Testkisten.
- **Kopie zieht Fremdes mit:** Die Showcase-Kopie trägt Demo-Huhn, Demo-Wildschwein, Palme `BP_Environmental_Tree_Desert_01` und Missions-Teile. Nach dem Kopieren gibt es eine Byte-Suche nach `Demo`, `Dave`, `UMSE` und `Dreamrise` in `L_AshWelt.umap`.
- **Brushify-Tal nicht als Grundlage:** `L_AshValley` hängt an Brushify-Materialien, 49 MB Landschaftsdaten und World Partition (`get_all_level_actors` sieht nur geladene Zellen). Ein Umzug kostet LFS-Platz und Tage, und das Tal wird am Schluss ohnehin neu gebaut.
- **`L_AshTests_V2` nicht umziehen:** Die Karte in G:\Game trägt ESRPG-Actors. Nur ihr Grundriss in `umzug.json` dient als Vorbild.
- **LFS:** Jede gespeicherte Fassung einer Karte ist eine neue LFS-Datei mit etwa 11 MB. Karten nur am Ende eines Schritts speichern und committen, nicht nach jeder Kleinigkeit.
- **Editor:** Vor jedem Skript prüfen, ob Play läuft. Beim Beenden das Fenster „Save Content“ prüfen.

### 4. Aufgaben und Aufwand
| Nr. | Aufgabe | Editor | Aufwand | Wann |
|---|---|---|---|---|
| t1 | Diese Nummernliste in die Pläne übernehmen: U4b Schritt 13 (7, 8 → 13, 14), U6-Plan g4–g7 (15–17) | nein | 20 min | sofort |
| t2 | Landschaftsdaten aus `/Game/Dreamrise_UMSE` nach `/Game/Ash/World/Landscape/` verschieben, Redirectors reparieren, ohne UMSE benennen; `Dialogue_MissionDemo_Dave` aus `L_AshTests` | ja | 1 h | vor U4b Schritt 12 und vor t4 |
| t3 | Lageplan auf `L_AshTests`: Reihe 1–17, Hof-Flächen, Bauviertel B; vorhandene Plätze 1–6 bleiben stehen, nur Schild-Ordner nach `AshTests/<Nr>_<Name>` | ja | 1,5 h | vor U3b und U4a |
| t4 | `L_AshWelt` anlegen: Kopie von `L_Showcase`, Fremdes raus, vier Startpunkte, Startkiste, Byte-Suche | ja | 2,5 h | nach t2 |
| t5 | `L_AshWelt` eintragen: `MapsToCook`, `ServerDefaultMap`, die 7 Blueprints (zusammen mit U4b Schritt 2), Tester-Build-Plan nachziehen | ja | 1 h | mit U4b Schritt 2 |
| t6 | `L_AshWelt` füllen: Ash-Beute, Pflanzen und Tiere aus U6a, Gegner-Spawner in Spielernähe | ja | 3 h | nach U6a |
| t7 | Handtest beider Karten mit zwei Spielern: Testkarte Plätze 1–6 vollständig, Tester-Welt Start, Host, Beitreten, Startkiste, 10 Minuten spielen, Speichern und Laden | ja | 1 h | nach t5 |
| t8 | CLAUDE.md-Regel „Testkarte mitziehen“ auf `L_AshTests` (H:\ASH) und `L_AshWelt` umstellen | nein | 10 min | nur mit Ja von S7even |

Zusammen etwa 10 Stunden, davon 3 Stunden erst nach U6a.

## Was nicht dazugehört
- das neue Tal (am Schluss)
- Wetter (am Schluss)
- `L_Lobby` und `L_Redirector` umbenennen, das ist U4b Frage 7
- das Löschen von `L_Showcase` und `L_Demo`, das bleibt in U4b Schritt 12 mit Ja von S7even

## Offene Fragen
1. **Grundlage der Tester-Karte:** Soll sie eine neue Kopie von `L_Showcase` werden, `L_Demo` (kleiner, Inhalt noch nicht angesehen) oder das Brushify-Tal aus dem alten Ash?
   - Vorschlag: **Kopie von `L_Showcase`**. Landschaft, Rohstoffe, Tiere und Gegner stehen dort schon für Koop. Das Tal kostet Tage und wird am Schluss sowieso neu gebaut.
2. **Wann kommt die Tester-Karte?** Jetzt mit UMPS-Beute oder erst nach U6a mit Ash-Beute?
   - Vorschlag: **Gerüst jetzt** (t2, t4 und t5, rund 4,5 Stunden), damit die erste Tester-Runde nicht auf der Testkarte mit Schildern läuft und keine Spielstände verloren gehen. Gefüllt wird sie nach U6a (t6).
3. **Name der Tester-Karte:** `L_AshWelt`, `L_AshWorld` oder ein Ortsname aus der Lore?
   - Vorschlag: **`L_AshWorld`**. Dateinamen in H:\ASH sind englisch wie die Spielnamen, und der Ortsname kommt später mit dem Tal. Im Entwurf steht bis zur Antwort `L_AshWelt`.
