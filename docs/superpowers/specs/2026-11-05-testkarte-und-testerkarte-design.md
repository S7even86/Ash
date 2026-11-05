# Entwurf: Testkarte und Tester-Karte (H:\ASH)

Datum: 2026-11-05 (ohne Editor, aus den Plänen und Dateigrößen in H:\ASH; umgeschrieben am 05.11. nach S7evens Entscheidung, Stationsliste aus dem Editor) · Bezug: [U3-Umrechnung](../plans/2026-11-05-u3-umrechnung.md), [U3b-Schritte](../plans/2026-11-05-u3b-bauen-schritte.md), [U4-Plan](../plans/2026-11-05-u4-fenster.md), [U4b-Schritte](../plans/2026-11-05-u4b-schritte.md), [U5-Schritte](../plans/2026-11-05-u5-schritte.md), [U6-Plan](../plans/2026-11-05-u6-ash-eigenes.md), [U6a-Schritte](../plans/2026-11-05-u6a-schritte.md), [Tester-Build](../plans/2026-11-05-tester-build.md), Raum-Übersicht [`Tools/testkarte_v2/umzug.json`](../../../Tools/testkarte_v2/umzug.json)

## Ziel
Es gibt zwei getrennte Karten in H:\ASH:
- **Testkarte `L_AshTests`:** Hier prüfen wir. Sie ist eine frische Kopie von `L_Showcase`. Jedes Kapitel ersetzt dort eine UMPS-Station durch die Ash-Fassung, mit blauem Schild und Prüfpunkt.
- **Tester-Karte `L_AshWorld` (die bisherige Testkarte):** Hier spielen die Tester. Es ist eine kleine Welt für Koop ohne Schilder, Prüfpunkte und Testkisten.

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
| `L_AshWorld` | H:\ASH `/Game/Ash/World/Maps` | 11 MB | bis 05.11. `L_AshTests`: Kopie von `L_Showcase` mit Wüste (U2), Plätze 1–6 aus U3a. Seit 7ed5acd unter dem neuen Namen. |
| `L_AshTests` | H:\ASH `/Game/Ash/World/Maps` | 11 MB | seit 7ed5acd eine frische Kopie von `L_Showcase`, die neue Testkarte. Weil sie den Namen trägt, zeigt `ServerDefaultMap` (1875013) jetzt auf sie. |
| `L_Lobby` | H:\ASH `/Game/Ash/World/Maps` | 2,9 MB | Menükarte mit 3D-Figur (`BP_LobbyPod`), Frage 7 aus U4b |
| `L_Redirector` | H:\ASH `/Game/Ash/World/Maps` | 26 KB | Startkarte, öffnet `L_Lobby` über den Namen |
| `L_Showcase`, `L_Demo` | H:\ASH `/Game/Dreamrise_UMSE/Levels` | 11 MB, 6,9 MB | UMPS-Vorführkarten, stehen auf der Löschliste von U4b Schritt 12 |
| `L_AshTests_V2` | G:\Game `/Game/Ash/Dev/Maps` | 19 MB | altes Testdorf, Grundriss in `umzug.json` (15 Räume) |
| `L_AshValley` | G:\Game, dazu `World/Regions/Valley` 49 MB | – | Brushify-Tal, World Partition |

## Lösung

### 1. Testkarte `L_AshTests`: die Showcase-Stationen, Station für Station ersetzt
**Entschieden (S7even 05.11.):** „Wir nehmen eine neue Kopie [der Demo-Karte] als unsere Testmap und die aktuelle als Testmap für die Tester.“ Dazu: „Lass sie von der Struktur ähnlich oder fast gleich, so sehen wir auch, was noch von UMPS ist oder was wir neu gemacht haben. Wir ersetzen da Station für Station.“

- **Stand (05.11., H:\ASH 7ed5acd):** `L_AshTests` ist eine frische Kopie von `L_Showcase` mit 1.747 Actors, davon 1.012 Blueprints. Es gibt keine Ordner im Outliner, die Karte reicht von x −19.821 bis 22.517 und von y −30.799 bis 27.726. Die alte Testkarte heißt jetzt `L_AshWorld` (Abschnitt 2).
- **Kein neuer Lageplan.** Der Aufbau der Showcase-Karte bleibt. Jedes Kapitel ersetzt eine UMPS-Station an ihrem Ort durch die Ash-Fassung. Das UMPS-Original bleibt stehen, bis es ersetzt wird.
- **Erkennbar:** Eine ersetzte Station bekommt das blaue Ash-Schild mit Prüfpunkt `AshT_S<n>_<Name>_P` und den Outliner-Ordner `AshTests/S<n>_<Name>`. Eine Station ohne Schild ist noch UMPS.
- **Die Nummern zeigen jetzt auf Stationen.** Die Platznummern 1–17 und B1–B9 aus den Plänen bleiben als Namen der Prüfungen. Beim Neuaufbau kommt jeder Platz an die passende Station. Was keine passende Station hat, kommt an den Rand der Insel, nicht in eine Reihe.

**Stationsliste** (aus dem Editor ohne Play gelesen. Gruppiert sind Blueprints im Umkreis von 45 m, ohne Bäume, Felsen, Sammelpflanzen, Fässer und Schilder. Lage in Unreal-Einheiten x / y / z. Kapitel = Vorschlag, wer die Station ersetzt):

| Station | Lage | Inhalt (Klasse Anzahl) | Kapitel | Stand |
|---|---|---|---|---|
| S1 | 2930 / 16423 / 1635 | ItemSpawner 20, Spawner 5, CarSpawner 2, AISpawner 1, ToxicZone 1, Treasure_HoodRuin_02 1, Treasure_TrunkRuin_02 1, Treasure_TrunkRuin_03 1, EnemyCamp 1 | U4a | UMPS |
| S2 | 12394 / 7115 / 498 | ItemSpawner 8, Spawner 5, AISpawner 4, Treasure_TrunkRuin_02 3, GasSource 2, Treasure_HoodRuin_02 2, CarSpawner 1, LootSpawner_Box 1, LootSpawner_ToolBox 1, LootSpawner_WeaponBox 1, Recycler 1, Treasure_TrunkRuin_03 1, EnemyCamp 1 | U3a | UMPS |
| S3 | -15016 / 13589 / 3715 | Spawner 8, LootSpawner_WeaponBox 3, Treasure_TrunkRuin_03 3, LootSpawner_Box 2, Treasure_TrunkRuin_02 2, TreasureBase_Searchable 2, CarSpawner 1, GasSource 1, LootSpawner_ToolBox 1, Treasure_HoodRuin_02 1, Recycler 1, EnemyCamp 1 | U3a | UMPS |
| S4 | 16011 / 18048 / 1974 | ItemSpawner 15, Spawner 3, CarSpawner 1, GasSource 1, Rafinery_Campfire 1 | U3a | UMPS |
| S5 | 12252 / -19871 / 1330 | ItemSpawner 11, Spawner 7, EnemyCamp 1 | U6b | UMPS |
| S6 | 17824 / -467 / 2026 | ItemSpawner 8, Spawner 2, AISpawner 2, Treasure_HoodRuin_02 1, Treasure_TrunkRuin_02 1, Treasure_TrunkRuin_03 1, EnemyCamp 1 | U6b | UMPS |
| S7 | -9248 / 16961 / 3508 | Spawner 3, GasSource 2, LootSpawner_WeaponBox 2, CarSpawner 1, AISpawner 1, LootSpawner_Box 1, LootSpawner_ToolBox 1, Treasure_HoodRuin_02 1, Treasure_TrunkRuin_02 1, Recycler 1 | U3a | UMPS |
| S8 | 3015 / 6010 / 508 | ItemSpawner 5, AirdropWorldSpawner 1, MapData 1, CarSpawner 1, Safezone 1, LootSpawner_ToolBox 1, Rafinery_Campfire 1, NPC_Joe 1 | U4b, U5 | UMPS |
| S9 | -520 / -1930 / 1173 | LootSpawner_Box 2, Treasure_HoodRuin_02 2, Treasure_TrunkRuin_02 2, CarSpawner 1, AISpawner 1, Ladder 1, LootSpawner_ToolBox 1, LootSpawner_WeaponBox 1, Treasure_TrunkRuin_03 1 | U6b | UMPS |
| S10 | -2723 / -28083 / 2819 | Spawner 4, ItemSpawner 3, LootSpawner_Box 1, LootSpawner_WeaponBox 1, EnemyCamp 1 | U6b | UMPS |
| S11 | -12708 / 21893 / 3444 | Spawner 3, Treasure_HoodRuin_02 2, Treasure_TrunkRuin_02 2, AISpawner 1, ToxicZone 1, Treasure_TrunkRuin_03 1 | U4a | UMPS |
| S12 | -12654 / 4080 / 2945 | LootSpawner_Box 1, LootSpawner_WeaponBox 1, Treasure_HoodRuin_02 1, Treasure_TrunkRuin_02 1 | U6b | UMPS |
| S13 | -2079 / 10631 / 1213 | AISpawner 2, Treasure_TrunkRuin_03 1 | U6a | UMPS |
| S14 | -6040 / 2662 / 1799 | AISpawner 2, FoundationPart 1 | U3b | UMPS |
| S15 | 7780 / 1708 / 560 | AISpawner 2 | U6a | UMPS |
| S16 | 7736 / 14008 / 1152 | AISpawner 1, LootSpawner_Box 1 | U6a | UMPS |
| S17 | 3546 / -26674 / 2673 | TemperatureZone 1, LootSpawner_Box 1 | U4a | UMPS |
| S18 | 1533 / -7659 / 1619 | LootSpawner_Box 1, LootSpawner_WeaponBox 1 | U6b | UMPS |
| S19 | -10136 / 7836 / 2764 | Treasure_HoodRuin_02 1, Treasure_TrunkRuin_02 1 | U3a | UMPS |
| S20 | -1954 / 5135 / 936 | Treasure_HoodRuin_02 1, Treasure_TrunkRuin_02 1 | U3a | UMPS |
| S21 | 18448 / 22175 / 2539 | TemperatureZone 1 | U4a | UMPS |

Außerdem in der ganzen Karte verteilt (Kapitel U6a, Stand UMPS): 83 + 48 + 30 + 21 + … Bäume `BP_Environmental_Tree*`, 39 Felsen `BP_Environmental_Rock`, Sammelpflanzen `BP_Harvestable_Environment_*` (Log 52, Sticks 51, Stones 34, Bark 27, Herb 27, Beeren 14, Pilze 17) und 89 Kakteen. Zu U2 (Spuren) gehören 8 `BP_CarSpawner`, 6 `BP_GasSource`, 10 Sprengfässer und 13 Straßenschilder: Sie passen nicht zu Ash und werden beim Ersetzen der jeweiligen Station entfernt.

**Plätze 1–6 aus U3a:** Sie stehen bis zum U3a-Handtest auf `L_AshWorld`. Danach ziehen sie an diese Stationen: 1 Timber Wall und 6 Crafting Stations → S8 (Startlager mit Rafinery_Furnace), 2 Resources → S2, 3 Tools and Weapons → S9, 4 Clothing und 5 Food → S1. Das ist ein Vorschlag und wird beim Umzug im Editor geprüft.

### 2. Tester-Karte `L_AshWorld`
- **Grundlage (entschieden):** die bisherige Testkarte aus U2, eine Showcase-Kopie, aus der die Autos, Strommasten und Militärzelte schon entfernt sind. Am 05.11. von S7even im Content Browser umbenannt, Redirectors aufgelöst, H:\ASH 7ed5acd. Der Name `L_AshWorld` ist vorläufig vom Koordinator gewählt und lässt sich ändern.
- **Raus:** die Plätze 1–6 mit Schildern, Kisten und Prüfpunkten (erst nach dem U3a-Handtest), Vorführ-Schilder, Demo-Dialog `Dialogue_MissionDemo_Dave`, Wasserzeichen und Werbetafeln, alle Testplätze.
- **Rein:**
  - vier Startpunkte nebeneinander und eine Startkiste mit Grundausstattung (Vorschlag: Stone Hatchet, Linen Shirt, Cooked Meat; Liste im Editor nach den U3a-Namen festlegen)
  - Ash-Bäume, Ash-Felsen, Sammelpflanzen und Tiere, sobald U6a sie umgestellt hat; bis dahin bleibt die UMPS-Beute
  - Gegner nur über Spawner, die in Spielernähe auslösen
- **Wächst mit:** Jedes Kapitel, das etwas Spielbares bringt, stellt es auch in die Tester-Welt (ohne Schild). Die Testkarte prüft es, die Tester-Welt zeigt es im Spiel.
- **Kochen und Start:** Der Tester-Build kocht `L_Redirector`, `L_Lobby` und `L_AshWorld`, aber nicht `L_AshTests`. `ServerDefaultMap`, „New Game“, „Host“ und das Spielstand-Fenster öffnen `L_AshWorld`. Im Editor bleibt `L_AshTests` die Startkarte.

### 3. Fallen
- **Landschaftsdaten im alten Paketordner:** `L_Lobby` und `L_AshTests` brauchen aus `/Game/Dreamrise_UMSE` die Ebenen `Levels/ShaderAssets/*_LayerInfo`, die Grasarten `Levels/GrassType` und `VT_LandscapeMask`. Die Kopie `L_AshWorld` braucht sie auch. Kopien teilen diese Dateien, sie bekommen keine eigenen.
  - Vor dem Löschen von `L_Showcase` und `L_Demo` (U4b Schritt 12) müssen sie umziehen: im Editor mit „Move“ nach `/Game/Ash/World/Landscape/` verschieben, danach „Fix Up Redirectors“. Nie per Datei-Kopie oder Python-Umbenennen ohne Redirector-Fix.
  - Danach dürfen ihre Namen kein UMSE mehr tragen.
- **Kartennamen als Text:** Kartennamen stehen in 7 Blueprints als Text (`BP_PlayerController`, `BFL_Ash`, `BFL_Shortcuts`, `S_SaveSelectorData`, `W_LevelChooser`, `W_SaveSelector`, `W_SaveSelectorItem`) und in `DefaultEngine.ini`. `L_AshWorld` muss dort überall eingetragen werden, sonst landet „New Game“ wieder auf der Testkarte. Das passiert in U4b Schritt 2.
- **Kartennamen zeigen bis U4b Schritt 2 auf die neue Testkarte:** `ServerDefaultMap`, `EditorStartupMap`, die Kartenwahl und die 7 Blueprints nennen `L_AshTests` als Text. Seit 7ed5acd ist das die neue Showcase-Kopie. „New Game“ und Standalone landen also auf der Testkarte, bis U4b Schritt 2 sie auf `L_AshWorld` stellt.
- **U3a-Handtest auf `L_AshWorld` öffnen:** Die Plätze 1–6 liegen jetzt dort. Die U3a-Handtest-Seite nennt noch `L_AshTests`.
- **Gebautes wandert mit dem Namen:** `BPC_ServerSaveSystem` speichert Bauteile mit dem Kartennamen (`GetCurrentLevelName`). Was auf der alten Karte unter dem Namen `L_AshTests` gebaut und gespeichert wurde, erscheint beim Laden auf der neuen `L_AshTests` an denselben Koordinaten, und auf `L_AshWorld` fehlt es. Vor dem nächsten Play den Spielstand beiseitelegen, wie in U3a mit `DefaultServerSave.sav.u2_beiseite`.
- **Umbenennen von Karten geht nicht per Skript:** Unreal fragt „Source code, config INI … Continue with rename?“. Python beantwortet das immer mit Abbrechen, auch nach einer Änderung der Ini und einem Neustart (der Name steht auch in den zuletzt geöffneten Karten). Umbenennen macht S7even im Content Browser. „Update Redirector References“ gibt es nur dort, nicht in Python 5.8.
- **Spielstände hängen an der Karte:** Ein Spielstand von `L_AshTests` lädt nicht in `L_AshWorld`. Wenn die Karte für die Tester wechselt, sind alte Tester-Spielstände weg. Den Wechsel deshalb vor der ersten Tester-Runde machen.
- **Kisten leeren sich beim Spielstart:** UMPS legt das Inventar gesetzter Kisten neu an (U3b, U6a). Die Startkiste der Tester-Welt braucht denselben Weg wie die Testkisten.
- **Kopie zieht Fremdes mit:** Die Showcase-Kopie trägt Demo-Huhn, Demo-Wildschwein, Palme `BP_Environmental_Tree_Desert_01` und Missions-Teile. Nach dem Kopieren gibt es eine Byte-Suche nach `Demo`, `Dave`, `UMSE` und `Dreamrise` in `L_AshWorld.umap`.
- **Brushify-Tal nicht als Grundlage:** `L_AshValley` hängt an Brushify-Materialien, 49 MB Landschaftsdaten und World Partition (`get_all_level_actors` sieht nur geladene Zellen). Ein Umzug kostet LFS-Platz und Tage, und das Tal wird am Schluss ohnehin neu gebaut.
- **`L_AshTests_V2` nicht umziehen:** Die Karte in G:\Game trägt ESRPG-Actors. Nur ihr Grundriss in `umzug.json` dient als Vorbild.
- **LFS:** Jede gespeicherte Fassung einer Karte ist eine neue LFS-Datei mit etwa 11 MB. Karten nur am Ende eines Schritts speichern und committen, nicht nach jeder Kleinigkeit.
- **Editor:** Vor jedem Skript prüfen, ob Play läuft. Beim Beenden das Fenster „Save Content“ prüfen.

### 4. Aufgaben und Aufwand
| Nr. | Aufgabe | Editor | Aufwand | Wann |
|---|---|---|---|---|
| t1 | Diese Nummernliste in die Pläne übernehmen: U4b Schritt 13 (7, 8 → 13, 14), U6-Plan g4–g7 (15–17) | nein | 20 min | sofort |
| t2 | Landschaftsdaten aus `/Game/Dreamrise_UMSE` nach `/Game/Ash/World/Landscape/` verschieben, Redirectors reparieren, ohne UMSE benennen; `Dialogue_MissionDemo_Dave` aus `L_AshTests` | ja | 1 h | vor U4b Schritt 12 und vor t4 |
| t3 | Stationen auf `L_AshTests` ersetzen: je Kapitel seine Stationen aus der Liste oben, blaues Schild, Prüfpunkt, Ordner `AshTests/S<n>_<Name>`, UMPS-Original erst beim Ersetzen weg; Plätze 1–6 von `L_AshWorld` an S1, S2, S8, S9 umziehen | ja | 2 h für 1–6, danach je Kapitel | Umzug nach dem U3a-Handtest, dann mit jedem Kapitel |
| t4 | `L_AshWorld`: **erledigt** Umbenennen und neue `L_AshTests` (7ed5acd). Offen: Plätze 1–6 raus (nach dem U3a-Handtest und t3), Fremdes raus, vier Startpunkte, Startkiste, Byte-Suche | ja | 2 h | nach t2 und t3 |
| t5 | `L_AshWorld` eintragen: `MapsToCook`, `ServerDefaultMap`, die 7 Blueprints (zusammen mit U4b Schritt 2), Tester-Build-Plan nachziehen | ja | 1 h | mit U4b Schritt 2 |
| t6 | `L_AshWorld` füllen: Ash-Beute, Pflanzen und Tiere aus U6a, Gegner-Spawner in Spielernähe | ja | 3 h | nach U6a |
| t7 | Handtest beider Karten mit zwei Spielern: Testkarte Plätze 1–6 vollständig, Tester-Welt Start, Host, Beitreten, Startkiste, 10 Minuten spielen, Speichern und Laden | ja | 1 h | nach t5 |
| t8 | CLAUDE.md-Regel „Testkarte mitziehen“ auf `L_AshTests` (H:\ASH) und `L_AshWorld` umstellen | nein | 10 min | nur mit Ja von S7even |

Zusammen etwa 10 Stunden, davon 3 Stunden erst nach U6a.

## Was nicht dazugehört
- das neue Tal (am Schluss)
- Wetter (am Schluss)
- `L_Lobby` und `L_Redirector` umbenennen, das ist U4b Frage 7
- das Löschen von `L_Showcase` und `L_Demo`, das bleibt in U4b Schritt 12 mit Ja von S7even

## Offene Fragen
1. **Entschieden 05.11.:** Die bisherige Showcase-Kopie wird die Tester-Karte, eine neue Kopie die Testkarte (Abschnitt 1). Die Frage war: **Grundlage der Tester-Karte:** Soll sie eine neue Kopie von `L_Showcase` werden, `L_Demo` (kleiner, Inhalt noch nicht angesehen) oder das Brushify-Tal aus dem alten Ash?
   - Vorschlag: **Kopie von `L_Showcase`**. Landschaft, Rohstoffe, Tiere und Gegner stehen dort schon für Koop. Das Tal kostet Tage und wird am Schluss sowieso neu gebaut.
2. **Wann kommt die Tester-Karte?** Jetzt mit UMPS-Beute oder erst nach U6a mit Ash-Beute?
   - Vorschlag: **Gerüst jetzt** (t2, t4 und t5, rund 4,5 Stunden), damit die erste Tester-Runde nicht auf der Testkarte mit Schildern läuft und keine Spielstände verloren gehen. Gefüllt wird sie nach U6a (t6).
3. **Vorläufig entschieden (Koordinator 05.11.): `L_AshWorld`.** Die Frage war: **Name der Tester-Karte:** `L_AshWorld`, `L_AshWorld` oder ein Ortsname aus der Lore?
   - Vorschlag: **`L_AshWorld`**. Dateinamen in H:\ASH sind englisch wie die Spielnamen, und der Ortsname kommt später mit dem Tal. Im Entwurf steht bis zur Antwort `L_AshWorld`.
