# Entwurf: Testkarte und Tester-Karte (H:\ASH)

Datum: 2026-11-05 (ohne Editor, aus den Plänen und Dateigrößen in H:\ASH; umgeschrieben am 05.11. nach S7evens Entscheidung, Stationsliste aus dem Editor) · Bezug: [U3-Umrechnung](../plans/2026-11-05-u3-umrechnung.md), [U3b-Schritte](../plans/2026-11-05-u3b-bauen-schritte.md), [U4-Plan](../plans/2026-11-05-u4-fenster.md), [U4b-Schritte](../plans/2026-11-05-u4b-schritte.md), [U5-Schritte](../plans/2026-11-05-u5-schritte.md), [U6-Plan](../plans/2026-11-05-u6-ash-eigenes.md), [U6a-Schritte](../plans/2026-11-05-u6a-schritte.md), [Tester-Build](../plans/2026-11-05-tester-build.md), Raum-Übersicht [`Tools/testkarte_v2/umzug.json`](../../../Tools/testkarte_v2/umzug.json)

## Ziel
Es gibt zwei getrennte Karten in H:\ASH:
- **Testkarte `L_AshTests`:** Hier prüfen wir. Sie ist eine frische Kopie von `L_Demo`, der UMPS-Vorführkarte. Jedes Kapitel ersetzt dort eine UMPS-Station durch die Ash-Fassung, mit blauem Schild und Prüfpunkt.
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
| `L_AshTests` | H:\ASH `/Game/Ash/World/Maps` | 6,9 MB | seit 119980a eine frische Kopie von `L_Demo`, die neue Testkarte. Weil sie den Namen trägt, zeigt `ServerDefaultMap` (1875013) jetzt auf sie. |
| `L_Lobby` | H:\ASH `/Game/Ash/World/Maps` | 2,9 MB | Menükarte mit 3D-Figur (`BP_LobbyPod`), Frage 7 aus U4b |
| `L_Redirector` | H:\ASH `/Game/Ash/World/Maps` | 26 KB | Startkarte, öffnet `L_Lobby` über den Namen |
| `L_Showcase`, `L_Demo` | H:\ASH `/Game/Dreamrise_UMSE/Levels` | 11 MB, 6,9 MB | UMPS-Vorführkarten, stehen auf der Löschliste von U4b Schritt 12 |
| `L_AshTests_V2` | G:\Game `/Game/Ash/Dev/Maps` | 19 MB | altes Testdorf, Grundriss in `umzug.json` (15 Räume) |
| `L_AshValley` | G:\Game, dazu `World/Regions/Valley` 49 MB | – | Brushify-Tal, World Partition |

## Lösung

### 1. Testkarte `L_AshTests`: die Demo-Stationen, Station für Station ersetzt
**Entschieden (S7even 05.11.):** „Wir nehmen eine neue Kopie [der Demo-Karte] als unsere Testmap und die aktuelle als Testmap für die Tester.“ Dazu: „Lass sie von der Struktur ähnlich oder fast gleich, so sehen wir auch, was noch von UMPS ist oder was wir neu gemacht haben. Wir ersetzen da Station für Station.“

- **Stand (05.11., H:\ASH 119980a):** `L_AshTests` ist eine frische Kopie von `L_Demo`, der UMPS-Vorführkarte, und kommt mit 1.484 Actors (460 Blueprints, 204 Texte, 41 `BP_Tutorial`). Ein erster Versuch am selben Tag mit `L_Showcase` (7ed5acd) war ein Missverständnis und ist zurückgenommen. Die alte Testkarte heißt jetzt `L_AshWorld` (Abschnitt 2).
- **Kein neuer Lageplan.** Der Aufbau der Demo-Karte bleibt. Jede Station hat ein Schild am Boden (Text in etwa 1,1 m Höhe) und Vorführteile daneben. Jedes Kapitel ersetzt seine UMPS-Station an Ort und Stelle durch die Ash-Fassung. Das UMPS-Original bleibt stehen, bis es ersetzt wird.
- **Erkennbar:** Eine ersetzte Station bekommt das blaue Ash-Schild neben oder statt dem UMPS-Schild, den Prüfpunkt `AshT_S<n>_<Name>_P` und den Outliner-Ordner `AshTests/S<n>_<Name>`. Eine Station ohne blaues Schild ist noch UMPS.
- **Die Nummern zeigen jetzt auf Stationen.** Die Platznummern 1–17 und B1–B9 aus den Plänen bleiben als Namen der Prüfungen. Beim Neuaufbau kommt jeder Platz an die passende Station. Was keine passende Station hat, kommt an den Rand der Halle, nicht in eine Reihe.

**Stationsliste** (aus dem Editor ohne Play gelesen: die Stations-Schilder, also die TextRender-Überschriften auf Bodenhöhe. Lage in Unreal-Einheiten x / y. Kapitel = Vorschlag, wer die Station ersetzt):

| Station | UMPS-Schild | Lage | Kapitel | Stand |
|---|---|---|---|---|
| S1 | Armor & Customization System | -10066 / 2775 | U5 | UMPS |
| S2 | Holstering System | -9250 / 1884 | U5 | UMPS |
| S3 | Lootables & Destructables | -9034 / 3841 | U3a | UMPS |
| S4 | Toxic Zone | -10230 / 3892 | U4a | UMPS |
| S5 | Safe Zone | -9679 / 4752 | später | UMPS |
| S6 | Airdrop | -10337 / 5448 | raus (passt nicht zu Ash) | UMPS |
| S7 | Shop & Traders | -9882 / 5723 | U4b | UMPS |
| S8 | Dialogue NPCs | -9551 / 5723 | U5 | UMPS |
| S9 | Wandering NPCs | -9207 / 5725 | U6b | UMPS |
| S10 | Enemy Camp System | -7615 / 1154 | U6b | UMPS |
| S11 | Crafting & Processing Stations System | -8248 / 1618 | U3a | UMPS |
| S12 | Weapons & Attachments | -8248 / 2974 | U6b (Feuerwaffen raus) | UMPS |
| S13 | Perception & Suspicious System | -6871 / 1392 | U6b | UMPS |
| S14 | Limb & Gore System | -6872 / 1815 | U6b | UMPS |
| S15 | Loot & Lockpick System | -6950 / 2967 | U3a | UMPS |
| S16 | Procedural First & Third Person System | -5264 / 3397 | U5 (Ich-Sicht zurückgestellt) | UMPS |
| S17 | Inventory System | -4073 / 3470 | U4a | UMPS |
| S18 | Buildings | -4051 / 3915 | U3b | UMPS |
| S19 | Temperature System | -2094 / 3130 | U4a | UMPS |
| S20 | Vehicles & Passengers | -494 / -1195 | raus (keine Fahrzeuge) | UMPS |
| S21 | Weather System | -277 / 3131 | am Schluss (Wetter) | UMPS |
| S22 | Audio Manager | 28 / 3555 | später | UMPS |
| S23 | Parachute | 761 / 316 | raus (Fallschirm aus) | UMPS |
| S24 | Climbing | 870 / 2705 | UMPS bleibt (Bewegung) | UMPS |
| S25 | Building Mode: Upgrade, Storages, Cupboards, Code-locks | 1904 / 7272 | U3b | UMPS |
| S26 | Mission System | 2955 / 2917 | später | UMPS |
| S27 | Skill System | 3740 / 2917 | später (Fertigkeitsbaum) | UMPS |
| S28 | Farming System | 3369 / 7399 | U6a | UMPS |
| S29 | Stat & Effect System | 4742 / 2916 | U3a, U4a | UMPS |
| S30 | Teaming & Social System | 5735 / 2917 | U4b | UMPS |
| S31 | Animals & Farming System | 6977 / 3931 | U6a | UMPS |
| S32 | Zombies & Bandits | 6978 / 4706 | U6b | UMPS |
| S33 | Interaction System | 8123 / 2361 | U4a | UMPS |
| S34 | Minimap System | 8123 / 3144 | U4b | UMPS |
| S35 | Leveling System | 8123 / 3922 | später | UMPS |
| S36 | Audio (Underwater, Explosion) | 8452 / 4478 | später | UMPS |

Dazu der Eingangsbereich mit „Welcome to Ultimate Multiplayer Survival Engine“ bei −4970 / 1914, in 8 m Höhe. Das gehört zu U2 (Spuren): Es kommt raus oder bekommt Ash-Text. Weitere Spuren: 3 `BP_CarSpawner`, 2 `BP_GasSource`, Spinnen-Boss-Hinweis bei 2560 / 4850.

**Plätze 1–6 aus U3a:** Sie stehen bis zum U3a-Handtest auf `L_AshWorld`. Danach ziehen sie an diese Stationen (Vorschlag, beim Umzug im Editor zu prüfen):
- 1 Timber Wall → S18 Buildings
- 2 Resources → S3 Lootables & Destructables
- 3 Tools and Weapons → S12 Weapons & Attachments
- 4 Clothing → S1 Armor & Customization
- 5 Food and Potions → S29 Stat & Effect
- 6 Crafting Stations → S11 Crafting & Processing Stations

**Landschaftsdaten:** `L_AshTests` braucht dieselben Dateien aus `/Game/Dreamrise_UMSE/Levels` wie `L_AshWorld`: 7 `*_LayerInfo`, 5 `LGT_*`-Grasarten und `VT_LandscapeMask`. Dazu verweist sie auf Dateien, die `L_AshWorld` nicht braucht: `Dialogue_Demo`, `Dialogue_MissionDemo` 1–3 und `_Dave`, `BP_UMSEVehicle`, `BP_UMSEHelicopter`, `/Game/Dreamrise_UMSE/Demo/Levels/L_Demo1` und `/Game/UMSE_SpiderBossIntegration/…/BP_AI_Spider_Boss`. Vor dem Löschen von `L_Demo` (U4b Schritt 12) müssen sie umziehen oder diese Verweise aus `L_AshTests` raus.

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
- **Kartennamen zeigen bis U4b Schritt 2 auf die neue Testkarte:** `ServerDefaultMap`, `EditorStartupMap`, die Kartenwahl und die 7 Blueprints nennen `L_AshTests` als Text. Seit 119980a ist das die Kopie von `L_Demo`. „New Game“ und Standalone landen also auf der Testkarte, bis U4b Schritt 2 sie auf `L_AshWorld` stellt.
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
| t3 | Stationen auf `L_AshTests` ersetzen: je Kapitel seine Stationen aus der Liste oben, blaues Schild, Prüfpunkt, Ordner `AshTests/S<n>_<Name>`, UMPS-Original erst beim Ersetzen weg; Plätze 1–6 von `L_AshWorld` an S1, S3, S11, S12, S18, S29 umziehen | ja | 2 h für 1–6, danach je Kapitel | Umzug nach dem U3a-Handtest, dann mit jedem Kapitel |
| t4 | `L_AshWorld`: **erledigt** Umbenennen (7ed5acd) und neue `L_AshTests` aus `L_Demo` (119980a). Offen: Plätze 1–6 raus (nach dem U3a-Handtest und t3), Fremdes raus, vier Startpunkte, Startkiste, Byte-Suche | ja | 2 h | nach t2 und t3 |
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
1. **Entschieden 05.11.:** Die bisherige Showcase-Kopie wird die Tester-Karte, eine neue Kopie von `L_Demo` die Testkarte (Abschnitt 1). Die Frage war: **Grundlage der Tester-Karte:** Soll sie eine neue Kopie von `L_Showcase` werden, `L_Demo` (kleiner, Inhalt noch nicht angesehen) oder das Brushify-Tal aus dem alten Ash?
   - Vorschlag: **Kopie von `L_Showcase`**. Landschaft, Rohstoffe, Tiere und Gegner stehen dort schon für Koop. Das Tal kostet Tage und wird am Schluss sowieso neu gebaut.
2. **Wann kommt die Tester-Karte?** Jetzt mit UMPS-Beute oder erst nach U6a mit Ash-Beute?
   - Vorschlag: **Gerüst jetzt** (t2, t4 und t5, rund 4,5 Stunden), damit die erste Tester-Runde nicht auf der Testkarte mit Schildern läuft und keine Spielstände verloren gehen. Gefüllt wird sie nach U6a (t6).
3. **Vorläufig entschieden (Koordinator 05.11.): `L_AshWorld`.** Die Frage war: **Name der Tester-Karte:** `L_AshWorld`, `L_AshWorld` oder ein Ortsname aus der Lore?
   - Vorschlag: **`L_AshWorld`**. Dateinamen in H:\ASH sind englisch wie die Spielnamen, und der Ortsname kommt später mit dem Tal. Im Entwurf steht bis zur Antwort `L_AshWorld`.
