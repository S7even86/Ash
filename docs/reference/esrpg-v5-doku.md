# ESRPG V5 Dokumentation – Lesenotizen im Frage-Antwort-Verfahren

Stand: 06.10.2026. Quelle: die offizielle Dokumentation zu Easy Survival RPG V5 (PDF, 335 Seiten), die S7even als persönliche, mit Wasserzeichen versehene Kopie vom Entwickler erhalten hat.

**Wasserzeichen:** Die persönliche Signatur der Doku besteht unter anderem aus einzelnen Buchstaben, die mitten in Wörter eingestreut sind. Jede wörtliche Übernahme wäre damit auf den Besitzer zurückführbar. Noch ein Grund, hier nur in eigenen Worten zu schreiben und Bezeichner (Klassen, Variablen, Tabellen) ohne solche Einsprengsel zu notieren.

**Regeln für diese Datei:** Die Doku ist nur für den persönlichen Gebrauch lizenziert und darf nicht weitergegeben werden. Deshalb stehen hier ausschließlich eine Kapitelkarte und Erkenntnisse in eigenen Worten. Keine Zitate, keine übernommenen Passagen. S7even liest, Claude fragt, S7even antwortet frei formuliert. Seitenzahlen beziehen sich auf die PDF.

## Kapitelkarte

| Kapitel | Inhalt | Seite |
|---|---|---|
| 1 | Grundkonzepte: Hauptklassen 12, Interfaces 15, Datentabellen 16, Libraries 18, Gameplay Tags 19, Networking 21 | 12–22 |
| 2 | Hauptklassen: GameInstance 23, PlayerController 28, HUD 30, GameSave_Settings 35, GameSave_Session 37, PlayerManagerComponent 38 | 23–43 |
| 3.1 | Objekt-Interaktion: BPI_InteractionObject 45, InteractionComponent 47 | 44–48 |
| 3.2 | Items: Structs 50, Item-Infos 51, Klassifikation 53, Map-List-Kennungen 56, Weltitems 61, benutzbare Items 63, ContainerComponent 65, EquipmentComponent 69, HotbarComponent 71, CraftingComponent 72, FuelGeneratorComponent 74, TradeComponent 76, Spieler ↔ Inventar/Ausrüstung 77, ↔ Container 78, ↔ Crafting 79, ↔ Generator 80, ↔ Handel 81, ↔ Hotbar 82 | 49–83 |
| 3.3 | Bausystem: BaseObject 86 (Interfaces 87, Variablen 88, Einstellungen 91, Funktionen 92, Baukollisionen 95, Baukomponenten 97, Sockel 98), Bodenobjekt 100, Wandobjekt 101, BuildingComponent 102 (Variablen 102, Funktionen 105, Dispatcher 108), modulare Teile Fundament bis Dach 109–123 | 84–123 |
| 3.4 | Austauschbare Instanzen (Foliage): FoliageCheckerComponent 125, InstancedComponent_Base 126, FoliageHideComponent 127, FoliageManagerComponent 128, Einrichtung 129 | 124–129 |
| 3.5 | Dialoge: Structs 132–133, Dialogue_Base 134, Antwortbedingungen 135, Antwortereignisse 136, Schema 137 | 130–137 |
| 3.6 | Quests: Quest_Base 139, QuestTaskComponent_Base 142, Tagebuch 144 | 138–145 |
| 3.7 | Speichern & Laden: Player-Struct 147, Level-Struct 149, Settings 151, Session 153, BPI_SaveData 155, Objekt speichern/laden 158, Level speichern/laden 165 | 146–166 |
| 3.8 | Attribute: AttributesComponent 169, Charakter 170, Fähigkeiten 171, Status-Effekte 172, Schaden 173 | 167–173 |
| 3.9 | Schadenssystem: DamageSystemComponent 175, Schaden anwenden 177 | 174–178 |
| 3.10 | Fähigkeitensystem: AbilitySystemComponent 180, Fähigkeits-Blueprints 182, Status-Effekte 185, Projektile 189 | 179–190 |
| 3.11 | Fußschritte: Komponente 193, Einstellungen 197–200 | 191–200 |
| 3.12–3.14 | Skilltree 201, Zauberbuch 204, Schwimmen 206 | 201–208 |
| 4.1 | Basis-Charakterklasse: Komponenten 210, Variablen 211–216, Funktionen 217–221 | 209–221 |
| 4.2 | Charakter-Komponenten: Attribute 222, Fußschritte 223, FoliageChecker 224, Schaden 225, Fähigkeiten 227, Navigation Invoker 228 | 222–228 |
| 4.3 | Spielerklasse: Komponenten 230, Variablen 231–240 (Kamera 235, Sauerstoff/Hunger/Durst 238–239, Ducken 240), Funktionen 241–249, Spieler-Interaktionssystem 250–253 | 229–253 |
| 4.4 | Animationen: Anim Notifies 254, Projekt-Notifies 255, Anim Blueprint 261, Charakteranimationen 270 | 254–271 |
| 4.5 | KI: Blackboard 274, Patrouillenpunkte 275, Spawnpunkte 276, Wahrnehmung 279, Behavior Trees 281 (Tasks 282, Decorators 284, Services 286, Verhalten 288–297) | 272–297 |
| 5 | Projekteinstellungen: Kollision 298, Steuerung 299, KI-Navigation 300, Plugins 301, Steam 302 | 298–302 |

## Erkenntnisse (eigene Worte)

Hinweis zu Seitenzahlen: Die gedruckte Seitenzahl unten auf der Seite liegt höher als die Zahl im Inhaltsverzeichnis, und der Versatz wächst nach hinten (3.2.11: IV 72 → S. 80; 3.2.16: IV 79 → S. 89). Unten stehen beide: „IV 72 / S. 80“. Der Versatz wächst bis Kapitel 4 auf fast 30 Seiten (4.3.5: IV 250 → S. 279). Zum Suchen in der PDF besser nach der Überschrift suchen als nach der Seitenzahl.

### 3.2.11 BP_CraftingComponent (IV 72 / S. 80) – Beschreibung und Variablen

- **Zweck:** Die Komponente stellt Gegenstände nach Rezepten (im ESRPG-Wortschatz „crafting blueprints“) her und legt sie in einen Behälter, der ihr beim Start zugewiesen wird. Zutaten kommen aus demselben Behälter.
- **Warteschlange:** Rezepte werden in eine Warteschlange gestellt und der Reihe nach abgearbeitet. Je nach Einstellung der Komponente laufen mehrere Rezepte gleichzeitig. Welche Variable die Anzahl bestimmt, stand nicht auf dieser Seite (vermutlich bei den Funktionen oder weiter unten).
- **Automatik:** Der Herstellvorgang läuft von selbst weiter und lässt sich anhalten (pausieren).
- **Netzwerk:** Die Komponente ist repliziert und muss **auf dem Server** initialisiert werden. Vorbild im Buch: unter einem Autoritäts-Switch erst den Behälter initialisieren, dann die CraftingComponent mit diesem Behälter als Parameter.
- **Variablen laut Doku (Namen wie im Blueprint):**
  - `Container` – der Behälter, aus dem Zutaten genommen und in den fertige Sachen gelegt werden
  - `CraftingTickTimerHandle` – Timer-Kennung des Fortschritts-Tick
  - `ActivePlayers` – Spieler, die gerade mit der Komponente arbeiten (die Beschreibung in der Doku wiederholt an dieser Stelle den Warteschlangen-Text)
  - `BlueprintsQueue` – die Warteschlange der laufenden Rezepte
  - `SaveID` – Kennung für Speichern/Laden
  - `CraftingListHandle` – Zeilenname in `DT_CraftingLists`, bestimmt also, welche Rezeptliste die Station anbietet
  - `CraftingEnabled` – Schalter, ob die Station überhaupt herstellt
  - `Autocrafting` – wenn an, startet die Station von selbst, sobald für irgendein Rezept der Liste Zutaten im Behälter liegen
  - `CraftingTickTime` – Intervall des Fortschritts-Timers
- **Für Ash interessant:** `Autocrafting` ist eine fertige Grundlage für Stationen, die wie ein ARK-Schmelzofen ohne Zutun arbeiten (Erz rein, Barren raus). `CraftingEnabled` eignet sich als Schalter für „Station braucht Brennstoff/Strom“. Beides vor Nutzung im Blueprint gegenprüfen, Stand der Doku kann vom Projektstand abweichen.
- **Weitere Einstellungen (S. 81):**
  - `MulticraftCount` – wie viele Rezepte gleichzeitig laufen dürfen (das ist die Einstellung für die Parallelverarbeitung)
  - `CompleteEventBinds` – nur wenn an, feuert die Komponente das Ereignis `OnCraftingCompleted`
- **Aufteilung im Blueprint:** Privat sind `Container`, `CraftingTickTimerHandle`, `ActivePlayers`, `BlueprintsQueue`, `SaveID`. Als Einstellungen (im Editor sichtbar) gelten `CraftingListHandle`, `CraftingEnabled`, `Autocrafting`, `CraftingTickTime`, `MulticraftCount`, `CompleteEventBinds`.
- **Ereignisse (Event Dispatcher):**
  - `OnCraftingStarted` – ein Rezept beginnt
  - `OnCraftingEnded` – ein Rezept endet (auch bei Abbruch, so lese ich die Trennung von „Completed“)
  - `OnOpened` – der erste Spieler öffnet die Station
  - `OnClosed` – der letzte Spieler schließt sie
  - `OnCraftingCompleted` – ein Rezept wurde fertig; nur mit `CompleteEventBinds`
- **Keine Funktionsliste:** Das Kapitel beschreibt nur Variablen und Ereignisse. Wie man ein Rezept in die Warteschlange stellt, steht vermutlich in 3.2.16 (Spieler ↔ Crafting).

### 3.2.16 Spieler ↔ Crafting-Komponente (IV 79 / S. 89–90)

- **Öffnen:** Eine Station öffnet man über die Interface-Funktion `OpenCraftingPlace_BPI` aus `BPI_Player`, aufgerufen am Spieler. Eingaben: die CraftingComponent, der zugehörige Behälter und der Schalter `OnlyCraftingQueue`. Vorbild im Buch: im Interaktionsobjekt auf `TryInteract_BPI` (aus `BPI_InteractionObject`) reagieren, über den mitgelieferten PlayerController den Spieler ansprechen und die beiden Komponenten übergeben.
- **Schließen:** Inventar und Station schließen gemeinsam mit [Tab].
- **Fenster:** links Rezeptname, Beschreibung, benötigte und erzeugte Gegenstände, Dauer, Stückzahl mit Plus/Minus, Knopf „Craft“ und darunter die Warteschlange; rechts die Rezeptliste mit Kategorie-Reitern und Zähler.
- **`OnlyCraftingQueue`:** Ist der Schalter beim Öffnen gesetzt, zeigt das Fenster nur die Warteschlange, keine Rezeptliste und keine Rezeptinfo. Gedacht für Stationen, die von selbst arbeiten.
- **Ablauf:** „Craft“ startet den Vorgang nur, wenn die Zutaten vorhanden sind; die Arbeit läuft dann in der CraftingComponent. Ein Kreuz-Knopf in der Warteschlange bricht ab.
- **Wo die Steuerung liegt (S. 90):** Alle Crafting-Steuerfunktionen sind im Interface `BPI_Player` deklariert, im `BP_PlayerController` implementiert, und die eigentliche Logik steckt in `BP_PlayerManagerComponent`. Wer das Herstellen erweitert (Berufe, Qualität, Freischaltung), setzt also in der PlayerManagerComponent an, nicht im Controller und nicht im Widget. Das deckt sich mit unseren Umbauten der Crafting-Tasks.
- **Für Ash:** Schmelzofen nach ARK-Art = CraftingComponent mit `Autocrafting` an plus Öffnen mit `OnlyCraftingQueue`. Dann sieht der Spieler nur, was gerade schmilzt, und wählt nichts aus.

- **Für Ash:** `OnCraftingCompleted` plus `CompleteEventBinds` ist der saubere Anknüpfpunkt für Berufserfahrung beim Herstellen und für Quest-Zähler, statt in die Komponente selbst zu greifen. `OnOpened`/`OnClosed` eignen sich für Stationsgeräusche und -licht (Werkbank „in Benutzung“).

### 3.2.5 Map-List-Kennungen der Itemdaten (IV 56 / S. 62 ff.)

- **Grundidee:** Vier Felder der Itemdaten sind Maps mit Namensschlüsseln: `StaticMeshes`, `SkeletalMeshes`, `Sounds`, `Handles`. Die Schlüssel sind **im Projekt fest verdrahtet**. Ein eigener Schlüsselname wird von keiner Funktion gefunden; neue Items müssen also genau diese Namen verwenden.
- **Static Meshes (S. 62):** dienen der Darstellung in der Welt und als Standard-Handgegenstand. Abfrage über die Library-Funktion `GetItemStaticMesh(Item, MeshName)`, liefert das Mesh nur, wenn der Schlüssel belegt ist.
  - `Drop` – Mesh in der Welt (fallengelassen, platziert)
  - `Usable` – Mesh als Standard-Handgegenstand (Werkzeug, Waffe)
  - `Dummy` – Mesh für Ausrüstung auf der Schaufensterpuppe
- **Für Ash:** Für jedes neue Werkzeug und jede Waffe mindestens `Drop` und `Usable` setzen, für Kleidung zusätzlich `Dummy`, sonst bleibt die Puppe leer. Qualitätsvarianten (gut/meisterhaft) teilen sich die Meshes, da reicht Kopieren der Map.
- **Skeletal Meshes (S. 63):** für Ausrüstung am Charakter und für Handgegenstände mit Skelett. Abfrage über `GetItemSkeletalMesh(Item, MeshName)`.
  - `Usable` – Skelett-Mesh als Handgegenstand
  - `Jess` – Kleidungs-Mesh für die Spielfigur; der Schlüssel ist nach der ESRPG-Standardfigur „Jess“ benannt
- **Stolperstein für Ash:** Unsere Spielfigur ist ein MetaHuman mit eigenem Skelett. Kleidungs-Meshes unter `Jess` passen nur auf das ESRPG-Skelett. Zwei Wege: (a) den Schlüssel `Jess` beibehalten und dort MetaHuman-taugliche Meshes eintragen, oder (b) im Spieler-Blueprint die Stelle suchen, die den Schlüsselnamen fest einsetzt, und einen eigenen Schlüssel (etwa `MetaHuman`) einführen. Weg (a) ist weniger Arbeit, Weg (b) hält Standard- und MetaHuman-Kleidung nebeneinander. Entscheidung gehört ins Animations-/Ausrüstungskapitel, siehe auch Discord-Notiz zu „Modular Equipment Handle Config“.
- **Sounds (S. 64):** für Aufheben, Fallen auf Untergründe und Treffer. Abfrage über `GetItemSound(Item, SoundName)`.
  - `Take` – beim Aufheben
  - `Drop_Grass`, `Drop_Sand`, `Drop_Rock`, `Drop_Wood`, `Drop_Flesh`, `Drop_Splash` – wenn das Item auf den jeweiligen Untergrund fällt
  - `Impact_Grass`, `Impact_Sand`, `Impact_Rock`, `Impact_Wood`, `Impact_Flesh` – wenn der Spieler mit dem Item den jeweiligen Untergrund trifft (Werkzeug/Waffe)
  - `Whoosh` – in Angriffsanimationen
  - `Shoot` – in der Schussanimation
  - `DryShoot` – Schussanimation ohne Munition
- **Für Ash:** Die Untergrund-Namen sind die festen Oberflächentypen von ESRPG (Gras, Sand, Fels, Holz, Fleisch, Wasser). Landschafts- und Mesh-Materialien aus Brushify und den Realismus-Paketen brauchen Physik-Materialien, die auf genau diese Typen abbilden, sonst fehlen Treffer-, Fall- und vermutlich auch Schrittgeräusche (vgl. Kapitel 3.11 Fußschritte und 5.1 Kollisionseinstellungen). Das gehört auf die Liste fürs Tal: „Physik-Materialien auf ESRPG-Oberflächen prüfen“.
- **Handles (S. 65 ff.):** Die Map `Handles` am Item verknüpft das Item mit Zeilen anderer Datentabellen (Wert ist ein DataTableRowHandle: Tabelle plus Zeilenname). Beispiel: Item → Bauobjekt in `DT_BuildingObjects`.
  - Die Schlüsselnamen sind in `BP_ItemsLibrary` fest verdrahtet. Für jeden Schlüssel gibt es dort eine Abfragefunktion, gezeigt werden `GetItemBuildingHandle`, `GetItemBuildingListHandle`, `GetItemAbilityHandle`.
  - **Eigene Handles:** Ein neuer Schlüsselname wirkt erst, wenn in `BP_ItemsLibrary` eine passende Abfragefunktion dazugebaut wird. Nur die Map zu füllen reicht nicht.
  - `Building` – Verweis auf das Bauobjekt, das ein Item mit dem Tag „Building“ in die Welt setzt (Tabelle `DT_BuildingObjects`, Zeile z. B. `Building_Dummy`)
- **Für Ash:** Unsere Baupläne (Ash_Plan_…) und Qualitätsstufen hängen genau an dieser Stelle; `BP_ItemsLibrary` ist im Projekt bereits geändert. Für die Flagge als Baubedingung: Item mit Tag „Building“ plus Handle `Building` auf eine eigene Zeile in `DT_BuildingObjects`, so wie es die Discord-Notiz zum neuen Bauobjekt beschreibt.
  - `BuildingList` – Verweis auf eine Bauliste in `DT_BuildingLists` (z. B. Zeile `Items_BuildingPlan`); das Item öffnet damit das Baumenü mit dieser Liste und braucht den Tag `Building.BuildingPlan` (S. 66)
  - `Usable` – Verweis auf `DT_UsableItems` für „erweiterte“ Handgegenstände mit eigener Logik, Meshes, Partikeln, Animationsübergängen (Bogen, Gewehr, Fackel); überschreibt den Standard-Handgegenstand des Items (S. 66)
  - `Ability` – Verweis auf `DT_Abilities`; überschreibt die Fähigkeit aus der Item-Variable `UseAbilityClass` und erlaubt Attribute und Effekte je Item einzustellen (S. 66)
- **Abgleich mit V4:** Das ganze Kapitel 3.2.5 ist in V5 textgleich mit V4 (dort S. 59–63). Alle Schlüssel oben gelten für beide Fassungen.
- **Für Ash:** Unser Bauplan-Item (Baumenü öffnen) ist der `BuildingList`-Weg mit Tag `Building.BuildingPlan`. Für die Flagge: eigene Bauliste in `DT_BuildingLists` oder Eintrag in der bestehenden, je nachdem, ob die Flagge im normalen Baumenü auftauchen soll.

### 3.4 Austauschbare Instanzen – nur in V5 (IV 124–129 / S. 139 ff.)

- **Vorlauf (Ende 3.4.3, S. 141 oben):** Die Instanz-Basiskomponente kann ihre Instanzen auch verstecken und wieder zeigen. Ob und auf welcher Stufe ein Foliage-Typ versteckt werden darf, legen `CanBeHidden` und `HideLevel` fest.
- **3.4.4 BP_FoliageHideComponent (S. 141):** eine Komponente, die man an einen Actor hängt, damit er Foliage-Instanzen und dynamische Foliage-Actors in seiner Nähe ausblendet. Pro Versteck-Stufe (HideLevel) ein eigener Radius. Beispiel der Doku: am Fundament-Bauobjekt, damit hohes Gras und Farne unter dem Fundament verschwinden.
  - Einstellungen: `HideOnBeginPlay` (beim Start verstecken), `ShowOnEndPlay` (beim Entfernen wieder zeigen), `HideLevelRadiuses` (Map Stufe → Radius), `CollisionComponentTag` (statt Radius die Ausdehnung einer bestimmten Kollisionskomponente nutzen; derselbe Tag muss an dieser Komponente stehen), `DynamicFoliageObjectTypes` (welche Objekttypen als dynamische Foliage-Actors gelten).
  - Funktionen für manuelles Steuern, alle mit `Success`-Ausgang: `TryHideFoliage`, `TryShowFoliage`, `TryHideDynamicFoliage`, `TryShowDynamicFoliage`.
  - Standardverhalten: verstecken bei BeginPlay, zeigen bei EndPlay, ohne weiteres Zutun.
- **Für Ash:** Beim Umbau der Bauteile auf realistische Meshes die Komponente an Fundament, Flagge und Lagerfeuer prüfen; `HideLevel` der Brushify-Gras- und Farntypen passend setzen, sonst wächst Gras durch den Boden. Bäume sollen dagegen nie „versteckt“, sondern gefällt werden, also für Baum-Typen `CanBeHidden` aus lassen.
- **3.4.5 BP_FoliageManagerComponent (S. 143):** eine replizierte Komponente, die an den **GameState** gehört. Sie bietet schnellen Zugriff auf den Instanced-Foliage-Actor der Karte und kann Foliage-Instanzen im Mehrspieler hinzufügen und entfernen. Muster im Graphen: ein Ereignis `TryAddInstanceInTransform` (Eingaben: Instanz-Klasse, Transform) ruft ein zuverlässiges Multicast-Ereignis `AddInstanceInTransform` auf, das auf allen Maschinen die gleichnamige Funktion mit `Success`-Ausgang ausführt. Das Hinzufügen passiert also auf Server und allen Clients gleichzeitig, damit die Instanzen überall übereinstimmen.
- **Für Ash:** Das ist der vorgesehene Weg, um Foliage zur Laufzeit synchron zu verändern. Anwendungsfälle: nachwachsende Bäume nach dem Fällen, gepflanzte Setzlinge, Entfernen von Büschen beim Bauen. Prüfen, ob unser GameState die Komponente schon trägt (V5-Projektstand), bevor wir eigene Multicasts für Foliage bauen.
- **3.4.6 Einrichtung eines austauschbaren Foliage-Typs (S. 144):** drei Schritte wie in V4.
  1. Den Actor anlegen, der die Instanz ersetzt (bei uns BP_AshTree_…).
  2. Eine Kindklasse von `BP_InstancedComponent_Base` anlegen und darin die Funktion `Spawn` überschreiben. Zwei Schalter steuern, wo gespawnt wird: `SpawnOnServerOnly` auf wahr, wenn der Ersatz-Actor repliziert ist; `SpawnOnDedicatedServer` auf falsch, wenn er nicht repliziert ist. (V4 kannte nur einen Schalter `OnlyServerSpawn`; V5 trennt also „nur Server“ und „auch auf dediziertem Server“.)
  3. Einen Foliage Type anlegen, als Component Class die eigene Kindklasse eintragen und als Kollisionsvorgabe `StaticFoliage` wählen. Im Beispiel der Doku: Mobility Stationary, Cull Distance bis 6000, keine Navigationsgeometrie.
- **Für Ash:** Unsere Baum-Foliage-Typen (FT_AshTree_…) gegen diese drei Punkte prüfen, besonders die beiden Spawn-Schalter, damit es im Koop nicht zu doppelten Bäumen kommt (Server und Client spawnen beide). Cull Distance für große Bäume höher setzen als die 6000 des Farn-Beispiels, sonst verschwinden Bäume im Tal sichtbar.

### 4.3.5 Spieler-Interaktionssystem – nur in V5 (IV 250–253 / S. 279 ff.)

Seitenversatz hier: IV 250 → gedruckt 279, also +29. Das Inhaltsverzeichnis der V5-PDF ist veraltet.

- **4.3.5.1 Basis-Interaktionen (S. 279):** Was die Spielfigur tun kann, hängt vom gewählten Item ab: Schwert → angreifen und blocken, Pistole → schießen und nachladen. Je Interaktionsart gibt es eine eigene Funktion in der Spielerklasse:
  - `CanInteract` – Vorprüfung für alles: die Figur muss am Boden sein und darf gerade keine Ganzkörper- oder Oberkörper-Animation abspielen.
  - `TryAttack` – prüft `CanInteract`, spielt die Angriffsanimation passend zum Nahkampfwaffentyp. Läuft schon ein Angriff, wird die nächste Kombo-Animation versucht. Welche das ist, legt ein „continue attack“-Notify in der laufenden Angriffsanimation fest.
  - `TryToolInteraction` – prüft `CanInteract`, spielt die Werkzeug-Animation passend zum Werkzeugtyp (Hacken, Fällen, Graben).
  - `TryStartShooting` – prüft `CanInteract` und Munition in der Waffe oder im Inventar, spielt die Schussanimation passend zu Waffentyp und Zielzustand. Dauerfeuer läuft über ein „continue shoot“-Notify in der Schussanimation.
  - `TryReload` – prüft `CanInteract` und ob nachgeladen werden kann, spielt die Nachladeanimation passend zum Waffentyp.
  - `TryUseItem` – prüft `CanInteract` und ob die Fähigkeit des gewählten Items nutzbar ist, spielt die Benutz- oder Zauberanimation passend zu Item oder Zauber (S. 280).
  - `TryThrowItem` – wie `TryUseItem`, aber mit Wurfanimation passend zu Item und Zielzustand.
  - `TryChargeInteraction` – prüft `CanInteract` und Munition, spielt die Spann- bzw. Ladeanimation passend zum Itemtyp (Bogen spannen).
  - `TryMainInteraction` – wählt anhand des Itemtyps, welche der obigen Funktionen dran ist.
  - `ItemMainInteraction` – Einstieg für die **linke Maustaste**: wählt die Hauptinteraktion nach den Item-Einstellungen. Vorher prüft sie, ob das Item einen „advanced interaction“-Handle hat; wenn ja, läuft stattdessen die eigene Interaktion mit ihren Bedingungen und Aktionen über `TryStartInteraction`.
  - `ItemSubInteraction` – dasselbe für die **rechte Maustaste** (Nebeninteraktion, z. B. Blocken oder Zielen).
- **Für Ash:** Beim Retargeting der Schwert- und Werkzeuganimationen auf den MetaHuman müssen die Notifies erhalten bleiben, sonst bricht die Kombo nach dem ersten Schlag ab und Werkzeuge treffen nicht. `CanInteract` erklärt auch, warum im Wasser und während Oberkörper-Animationen (Trinken) nichts geht: Für Schwimmen-Angriffe oder Werkzeuge im Wasser müsste diese Prüfung erweitert werden, nicht die einzelnen Try-Funktionen.
- **Für Ash (Eingaben):** Eigene Item-Aktionen (Trinkgefäß füllen, Fackel schwenken, Setzling pflanzen) gehören als „advanced interaction“ ans Item und nicht als neue Abzweige in `ItemMainInteraction`. Dann bleiben Maustasten-Logik und Ich-Sicht-Umschaltung unangetastet.
- **4.3.5.2 Erweitertes Interaktionssystem (S. 281 ff.):** Damit lassen sich für bestimmte Items eigene Interaktionen mit eigenen Bedingungen festlegen. Beispiele der Doku: Angriff in der Luft oder **im Wasser** erlauben, Angriffskombinationen über verschiedene Tasten (links/rechts gemischt).
  - Einstieg ist `TryStartInteraction(PresetHandle, InteractionName)` an der Spielerklasse, mit `Success`-Ausgang. Ablauf: Über den Preset-Handle wird die Voreinstellung der Haltung (Struct `STR_PlayerInteractionsPreset`) aus einer Datentabelle geholt; darin wird die Interaktion mit dem angegebenen Namen gesucht (Struct `STR_PlayerInteractionData`, z. B. „Attack“); wenn gefunden und alle Bedingungen erfüllt, wird sie nach ihren Einstellungen abgespielt.
  - Den Preset-Handle liefert `FindStanceInteractionsPreset`; die Funktion versucht, ihn aus dem gewählten Item zu holen (Fortsetzung auf S. 282).
- **Für Ash:** Hier entsteht Kampf und Werkzeugnutzung im Wasser ohne Eingriff in `CanInteract`: eigenes Preset für die Schwimm-Haltung, Bedingungen auf „im Wasser“, und das Schwert darf stechen. Auch Kombos mit links/rechts für den Schwertkampf (Paket 7a) lassen sich hier datengetrieben bauen statt im Blueprint.
- **Woher der Preset-Handle kommt (S. 282):** `FindStanceInteractionsPreset(Item)` liefert `HandleFound` und `PresetHandle`. Gesucht wird zuerst am Item über den Schlüssel `StanceInteractionsPresetKey`, sonst in der Spieler-Variable `StanceInteractionsPresets` (Voreinstellungen je Haltung).
- **Struct `STR_PlayerInteractionData`** (eine einzelne Interaktion; Tabelle `DT_PlayerStanceInteractions` oder eigene Tabelle auf diesem Struct):
  - `InteractionName` – Name, unter dem sie gesucht wird (z. B. Attack, MainPressed, SubPressed)
  - `InteractionTypes` – Liste, was passieren soll (Default, StartBlocking, …)
  - `MontageToPlay`, `AnimationToPlay` – Abspieleinstellungen für Montage bzw. Animation
  - Bedingungsschalter, jeder einzeln an/aus: `CheckRootMotion`, `CheckUpperBody`, `CheckTiredState`, `CheckFalling`, `CheckSwimming`
  - `RequiredEnergy` (Ausdauerkosten, im Beispiel 3) und `RequiredEnergyPercent` (Kosten als Prozent statt absolut)
  - Item-Bedingungen: `CheckItem`, `CheckItemAmmo`, `CheckItemAbility`
- **Struct `STR_PlayerStancePreset`** (Voreinstellung einer Haltung; Tabelle `DT_PlayerStancePresets` oder eigene): `PresetName`, `Interactions` (Liste von `STR_PlayerInteractionData`) und `InteractionsMapped` (Map Eingabename → Handle auf eine Zeile der Interaktionstabelle; im Beispiel MainPressed). So kann eine Haltung Interaktionen direkt enthalten oder auf gemeinsame Zeilen verweisen.
- **Für Ash:** Wasserkampf und Werkzeuge im Wasser = eigene Preset-Zeile mit `CheckSwimming` aus und angepasster `RequiredEnergy` (Schwimmen kostet schon Ausdauer). Blocken liegt als `StartBlocking` auf SubPressed, also der rechten Maustaste; für den Schild später (P1) ist das die Stelle. Alles datengetrieben in Tabellen, keine Blueprint-Änderung an der Spielerklasse nötig.
- **Reihenfolge (S. 283):** `ItemMainInteraction` und `ItemSubInteraction` suchen zuerst ein erweitertes Preset; nur wenn keins gefunden wird, laufen die Basis-Interaktionen von S. 279–280. Das Erweiterte ist also ein Vorrang-Überbau, kein Ersatz.
- **Eingabe → Interaktionsname:** Sechs Namensvariablen an der Spielerklasse legen fest, unter welchem Namen im Preset gesucht wird: `StanceMainPressedInteractionName` (MainPressed), `StanceMainPressedAimInteractionName` (MainPressedAim), `StanceMainReleasedInteractionName` (MainReleased), `StanceMainReleasedAimInteractionName` (MainReleasedAim), `StanceSubPressedInteractionName` (SubPressed), `StanceSubReleasedInteractionName` (SubReleased). Drücken und Loslassen sind getrennte Interaktionen, Zielen hat eigene Namen.
- **Für Ash:** Ein Preset für die Schwimm-Haltung muss nur die Namen belegen, die im Wasser erlaubt sein sollen (etwa MainPressed für den Stich). Alles Unbelegte fällt auf die Basis zurück und bleibt im Wasser gesperrt. Aufgeladene Schläge wären MainPressed plus MainReleased mit zwei Zeilen.

### 4.5 Künstliche Intelligenz – V5-Änderungen (IV 272 ff. / S. 305 ff.)

Seitenversatz hier +33 (IV 272 → S. 305).

- **4.5.1 Überblick (S. 305):** Die KI läuft über Behavior Trees, die den Zustand der Figur bestimmen und ihr Aufgaben zuweisen. Alle NPCs werden von einer von zwei Controller-Klassen gesteuert: `BP_AIController_Base` oder `BP_AIController_Detour`. Der Controller legt das Blackboard `BB_Base` an; den Behavior Tree startet danach die Figur selbst in ihrer Funktion `RunAI`.
  - **Wahrnehmung (neu in V5 am Controller, in V4 noch Komponente der Figur):** Der Controller trägt eine Perception Component mit mehreren Sinnen. Beispielwerte der Doku: Sehen mit Sichtradius 1000, Verlieren bei 1100, halber Blickwinkel 70°, Erinnerungsdauer 15 s; Hören mit Reichweite 300 und Erinnerungsdauer 3 s; kein dominanter Sinn.
  - **Falle Detour:** Die Detour-Klasse weicht Hindernissen und anderen Agenten aus, aber die Engine begrenzt die Zahl solcher Agenten über die Projekteinstellung „Max Agents“. Ist sie überschritten, bleiben Figuren an Ort und Stelle stehen. Wer das Ausweichen nicht braucht, stellt in den Klassenvorgaben der Figur die Basis-Klasse ein.
- **Für Ash:** Wenn Gegner im Lager oder in der Kampfecke „festfrieren“, zuerst prüfen, welche Controller-Klasse die Figur hat und wie hoch Max Agents steht (Projekteinstellungen → Crowd Manager). Sicht- und Hörradien liegen am Controller, nicht an der Figur; für die Nähe-Regel (nur nahe Spielern aktiv) sind sie unabhängig von den Spawnpunkten einzustellen.
- **Rest von 4.5.1 (S. 306, wie V4):** Der Standard-Verhaltensbaum steht in der Figur-Variable `DefaultBehaviorTree` (Einstellungsgruppe AI, Standard `BT_Base`); ein Spawnpunkt kann ihn über seine Spawn-Einstellungen überschreiben. Die Grundlogik sitzt in `BP_Character_Base`: Andere Figuren gelten als neutral, Bedrohung oder Feind. Mit `IsAgressive` und `CanAttack` greift die Figur eine erkannte Bedrohung von selbst an; kann sie nicht angreifen und ist `CanBeScared` gesetzt, flieht sie. Ein erster Patrouillenpunkt lässt sich an der Figur eintragen, den sie bei Spielstart oder nach dem Spawn ansteuert.
- **4.5.5 KI-Wahrnehmung (S. 312):** Die Perception-Komponente gehört ausschließlich in KI-Controller-Klassen, nicht an Figuren. Komponenten von `BP_AIController_Base`: PathFollowing, `ActionsComp`, `AIPerceptionComponent`. Konfiguriert sind zwei Sinne, Sehen und Hören, kein dominanter Sinn.
  - **Sehen (AI Sight config):** Sichtradius = größte Entfernung, in der ein Ziel bemerkt wird. Der Radius zum Verlieren des Ziels soll etwas größer sein als der Sichtradius. **Pflicht:** „Detect Neutrals“ und „Detect Friendlies“ immer an, sonst funktioniert das ESRPG-Freund-Feind-System nicht. „Max Age“ (Erinnerungsdauer) muss größer als 0 sein.
  - **Hören (AI Hearing config, S. 313):** Hörreichweite = größte Entfernung, in der ein Geräusch bemerkt wird. Dieselben Pflichten wie beim Sehen: „Detect Neutrals“ und „Detect Friendlies“ an, „Max Age“ größer 0. Standardwerte der Doku: Sehen 1000 / Verlieren 1100 / halber Winkel 70° / Erinnerung 15 s; Hören 300 / Erinnerung 3 s. Beide Sinne starten aktiviert.
- **Für Ash:** Beim Anlegen eigener Controller-Kinder für Lager-Gegner (Paket 7b) die vier Pflichtwerte nie antasten: Verlieren-Radius > Sichtradius, Neutrals an, Friendlies an, Max Age > 0. Für die Nähe-Regel die Radien je Gegnertyp am Controller setzen (Wolf weit, Plünderer kürzer), nicht pauschal.
- **4.5.6.4 Hauptverhalten `BT_Base` (S. 321):** Der Standardbaum aller gewöhnlichen Figuren. Neu in V5: Er besteht aus einem festen Gerüst mit **dynamischen Teilbäumen** (Knoten „Run Behavior Dynamic“), die eine Figurklasse zur Laufzeit durch eigene Unterbäume ersetzen kann. Das Gerüst von oben nach unten:
  1. Nur wenn die KI aktiviert ist, geht es weiter (Auswahl zwischen 2, 3 und 7).
  2. Hat die Figur einen aktiven Befehl, läuft der dynamische Teilbaum **Orders**.
  3. Hat die Figur eine Bedrohung, Auswahl zwischen 4, 5 und 6.
  4. Ist die Bedrohung zugleich das Ziel, läuft der Teilbaum **Combat**.
  5. Ist die Figur verängstigt, läuft der Teilbaum **IsScared**.
  6. Sonst prüft eine Aufgabe die Bedrohungen neu und bricht das laufende Verhalten ab, wenn keine mehr in der Nähe ist.
  7. Ohne Bedrohung läuft der Teilbaum **NoThreat** (das Alltagsverhalten).
- **Für Ash:** Eigene Gegner- und Tierverhalten nicht als Kopie von `BT_Base` bauen, sondern nur die vier Teilbäume austauschen (Figurklasse → Unterbäume für Orders/Combat/IsScared/NoThreat). Dann bleiben Bedrohungsprüfung und Befehle von ESRPG erhalten, und ein Wolf unterscheidet sich vom Plünderer nur in Kampf und Alltag. Das Verschwinden bei Entfernung (Nähe-Regel) gehört in den Spawnpunkt, nicht in den Baum.
- **4.5.6.5 Dynamischer Befehls-Teilbaum (S. 322):** `BT_Sub_Dynamic_Orders` ist nur ein Zwischenstück: Wurzel auf `BB_Base`, eine Sequence, darin die Aufgabe `BP_AI_Task_InjectBehaviorTree` mit dem Injektions-Tag `EasyRPG.BehaviorTree.Orders`. Die Aufgabe sucht in der Figur-Variable `SubBehaviorTrees` (Map Gameplay-Tag → Behavior Tree) den Eintrag zu diesem Tag und hängt den gefundenen Baum ein. Standard für Orders: `BT_Sub_Orders_Base`.
  - Muster für alle vier Einhängepunkte: Tag `EasyRPG.BehaviorTree.<Name>` im Zwischenbaum, passender Eintrag in `SubBehaviorTrees` der Figur. Fehlt der Eintrag, läuft an der Stelle nichts.
- **Für Ash:** Eigene Verhalten anlegen = Kind von `BT_Sub_Orders_Base` bzw. den anderen Basis-Unterbäumen bauen und in der Figurklasse unter dem passenden Tag eintragen. Für neue Verhaltensarten (z. B. „Flieht vor Feuer“) ließe sich ein eigener Tag unter `EasyRPG.BehaviorTree` plus ein eigener Zwischenbaum ergänzen, ohne `BT_Base` zu ändern.
- **`BT_Sub_Orders_Base` (S. 323, Befehle wie in V4):** sechs Zweige, je nach aktivem Befehl: `MoveToLocation` (zum Ort gehen), `FollowTarget` (Ziel-Actor folgen), `AttackLocation` (zum Ort gehen, bei Feindkontakt Kampf-Teilbaum), `AttackTarget` (zum Ziel gehen, nur dieses Ziel bekämpfen, andere Bedrohungen ignorieren), `GuardTarget` (Ziel folgen, bei Feindkontakt kämpfen), `HoldPosition` (Stellung halten, bei Feindkontakt kämpfen, aber nicht verfolgen). Der Kampf läuft auch hier über den dynamischen Combat-Teilbaum.
- **Für Ash:** Die Befehle sind das Gerüst für Begleiter oder Wachen im Koop (zum Beispiel ein angeheuerter NPC am Lager mit `GuardTarget` auf die Flagge). Für reine Gegner und Tiere ist dieser Teilbaum unwichtig.
- **4.5.6.6 Dynamischer Kampf-Teilbaum (S. 324):** `BT_Sub_Dynamic_Combat` injiziert über den Tag `EasyRPG.BehaviorTree.Combat`. Zwei mitgelieferte Unterbäume zur Wahl in `SubBehaviorTrees`: `BT_Sub_Combat_Melee_Base` für Nahkämpfer, `BT_Sub_Combat_Ranged_Base` für Figuren mit Schusswaffen.
- **Für Ash:** Im Slice (nur Schwert) bekommen alle Lager-Gegner den Nahkampf-Unterbaum; Wölfe und Wild ebenfalls, mit eigenen Angriffsabständen. Der Fernkampf-Baum ist für Bogenschützen später nützlich, auch wenn er für Feuerwaffen gedacht ist.
- **Dritter Kampfbaum und Verfolgung (S. 325):** Zusätzlich gibt es `BT_Sub_Combat_Bow_Base` für Bogenschützen. Allgemein gilt: Ist die Figur `IsAggressive` und `CanAttack`, wird die Bedrohung zum Ziel und wird verfolgt, bis sie stirbt. Die Verfolgung bricht ab, wenn das Ziel sich zu weit entfernt oder die Figur zu weit von ihrem `GuardLocation` weggelockt wurde (eingebaute „Leine“).
  - Aufbau des Nahkampf-Baums: (1) bei Ziel in bestimmter Entfernung und freier Abklingzeit eine Spott-Animation; (2) mit Befehl `HoldPosition` Stellung halten und angreifen, wann immer möglich; (3) bei Ziel in Nahdistanz vom Laufen ins Gehen wechseln und angreifen, wann immer möglich; (4) sonst rennend zum Ziel bewegen.
- **4.5.6.7 Dynamischer Angst-Teilbaum (S. 326):** `BT_Sub_Dynamic_IsScared` injiziert über `EasyRPG.BehaviorTree.Scared`; Standard-Unterbaum `BT_Sub_IsScared_Base`.
- **Für Ash:** Die Leine (Abstand zum Ziel, Abstand zum Wachort) ist genau der Mechanismus, der Lager-Gegner am Lager hält und Spieler nicht quer durchs Tal verfolgen lässt. Die Grenzwerte liegen in der Figur bzw. im Kampfbaum, dort je Gegnertyp einstellen. Für Bogenschützen später den Bogen-Baum nehmen, nicht den Feuerwaffen-Baum.
- **`BT_Sub_IsScared_Base` (S. 327; die Doku nennt ihn im Fließtext falsch nach dem Befehlsbaum):** Greift, wenn die Figur nicht angreifen kann und `CanBeScared` gesetzt ist. Aufbau: eine Sequence mit dem Dienst `BP_AI_Service_ShouldRun` (prüft alle 10 s, ob gerannt werden soll), darunter die Aufgabe `BP_AI_Task_RunAway` (Ziel = Bedrohungs-Actor, Fluchtdistanz zwischen 400 und 500, Ankunftsradius 10) und danach `BP_AI_Task_UpdateThreat` (Bedrohungsradius 300). Also: ein Stück wegrennen, Bedrohungen neu bewerten, bei Ruhe das Verhalten beenden.
- **Für Ash:** Rehe, Hasen und flüchtende Dorfbewohner brauchen nur `CanBeScared` und einen Kindbaum mit größeren Fluchtdistanzen; der Rhythmus von 10 s im Dienst erklärt, warum ESRPG-Tiere nach der Flucht kurz stehen bleiben. Für Jagd-Gameplay die Werte senken.
- **4.5.6.8 Dynamischer Ruhe-Teilbaum (S. 328):** `BT_Sub_Dynamic_NoThreat` injiziert über `EasyRPG.BehaviorTree.NoThreat`; Standard-Unterbaum `BT_Sub_NoThreat_Base`. Das ist das Alltagsverhalten ohne Bedrohung (Patrouille, Herumstehen).
- **Übersicht der vier Einhängepunkte:** `…Orders` → `BT_Sub_Orders_Base`; `…Combat` → `BT_Sub_Combat_Melee_Base` / `_Ranged_Base` / `_Bow_Base`; `…Scared` → `BT_Sub_IsScared_Base`; `…NoThreat` → `BT_Sub_NoThreat_Base`. Alle Tags liegen unter `EasyRPG.BehaviorTree`.
- **`BT_Sub_NoThreat_Base` (S. 329):** (1) Hat die Figur einen `PatrolPoint`, Auswahl zwischen 2 und 3: (2) in Reichweite des Punkts umherlaufen (Patrouillenpunkt-Bewegung), (3) zu weit weg → zurück zum Punkt. (4) Ohne `PatrolPoint` Auswahl zwischen 5 und 6: (5) in Reichweite des `GuardLocation` umherlaufen (warten, zufälliger Ort in der Nähe), (6) zu weit weg → zurück zum Wachort.
- **Für Ash:** Lager-Gegner ohne Patrouillenpunkt bleiben also von selbst in der Nähe ihres Spawn-/Wachorts, auch nach einem abgebrochenen Kampf. Für lebendigere Lager Patrouillenpunkte setzen (Wache läuft Runden), für Tiere reicht der Wachort. Die Reichweiten „in Reichweite“ sind Aufgaben-Parameter im Baum, nicht an der Figur.

- **4.5.6.9 Einzigartige Verhalten (S. 330, wie V4):** Komplexere Figuren bekommen eigene Bäume, die aus abgewandelten Basis-Unterbäumen bestehen. Beispiel `BT_Rooster` (Hahn): zusätzliche Zweige für Futtersuche und Paarung, dazu eigene Kampf- und Befehlsbäume. Für Ash das Vorbild für Wild mit Tagesablauf (Äsen, Tränke, Flucht).

**Stand KI-Kapitel:** 4.5.1, 4.5.5, 4.5.6.4–4.5.6.9 aus V5 gelesen; 4.5.2–4.5.4 und 4.5.6.1–4.5.6.3 (Tasks, Decorators, Services) stehen im V4-Digest.

### 5.1 Kollisionseinstellungen (S. 331) – in der V4-Textfassung nur als Bild vorhanden

ESRPG legt eigene Kollisionskanäle an (Project Settings → Engine → Collision, gespeichert in DefaultEngine.ini). Alle mit Standardantwort „Ignore“:

- **Objektkanäle:** `StaticFoliage` (Foliage-Instanzen, die getauscht werden können), `FoliageChecker` (Prüfer an Figuren und Bauteilen), `DynamicFoliage` (bereits getauschte Foliage-Actors), `SurfaceOverride` (Oberflächen-Überschreiber für Fußschritte), `Water`, `Projectile`, `SpawnPoint`, `SpawnChecker`
- **Trace-Kanal:** `WaterTrace`
- Dazu passende Kollisions-Presets gleichen Namens (StaticFoliage, FoliageChecker, DynamicFoliage, SurfaceOverride, Projectile, SpawnPoint, SpawnChecker) neben den Engine-Standards.
- **Für Ash:** Jedes eigene Wasser-Objekt (Teich, See, Fluss-Volumen) muss den Objekttyp `Water` tragen und auf `WaterTrace` antworten, sonst greifen Schwimmen, Trinken und Wassergeräusche von ESRPG nicht. Neue Baum-Foliage braucht `StaticFoliage`, der Baum-Actor danach `DynamicFoliage`. Bei einer Projektmigration oder einem neuen Projekt die Kanäle zuerst anlegen, sie stecken in der Ini, nicht in den Assets. Die Abschnitte 4.5.2–4.5.4 (Blackboard, Patrouillen-, Spawnpunkte) stehen gleichlautend im V4-Digest._

### 5.2–5.5 Übrige Projekteinstellungen (V5 S. 332–335; laut S7even gleich wie V4 S. 303–306, gelesen aus den V4-Bildern)

- **Kollisions-Presets (Ergänzung zu 5.1):** `StaticFoliage`, `FoliageChecker`, `DynamicFoliage` und `Projectile` haben Kollision mit Abfrage und Physik; `SurfaceOverride`, `SpawnPoint` und `SpawnChecker` nur Abfrage ohne Physik. Jedes Preset nutzt den gleichnamigen Objekttyp.
- **5.2 Steuerung:** klassische Action- und Axis-Mappings unter Project Settings → Input (DefaultInput.ini), kein Enhanced Input in der Doku.
  - Aktionen: `BuildingModifier`, `Dive`, `PopUp`, `Hotbar1`–`Hotbar6` (zugleich Dialogantworten `Answer1`–`Answer6`), `HotbarMainAction`, `HotbarSubAction`, `Interact`, `Jump`, `PauseMenu`, `Sprint` (zugleich `FastSwim`), `ToggleJournal`, `ToggleHUD`, `ToggleInventory`, `ToggleMap`, `ToggleChat`, `Reload` (Liste im Bild möglicherweise unten abgeschnitten)
  - Achsen: `BuildingInput`, `LookUp`, `MoveForward`, `MoveRight`, `Turn`, `MapNavigationUp`, `MapNavigationRight`, `MapNavigationZoom`
  - **Für Ash:** Neue Tasten (Ich-Sicht umschalten, Trinken, Lagerfeuer) als eigene Action-Mappings anlegen und in `BP_PlayerController` abgreifen, nicht bestehende umdeuten; `Dive` und `FastSwim` sind die Haken fürs Wassersystem. Das erklärt auch den Befund aus dem Crafting-Kapitel, dass Tasten bei offenen ESRPG-Fenstern nicht greifen: Die Fenster schlucken die Eingabe, deshalb dort UI-Knöpfe.
- **5.3 KI-Navigation:** Navigation Mesh → Runtime Generation auf **Dynamic**, Observed Paths Tick Interval 0,5, kein erzwungener Neubau beim Laden. Navigation System → Navigation Enforcing: **Navigation nur um Navigation Invokers erzeugen** an, Active Tiles Update Interval 1,0.
  - **Für Ash:** Genau dieser Modus macht das große Brushify-Tal mit World Partition überhaupt begehbar für KI: Das Navmesh entsteht nur um Figuren mit `NavigationInvoker`-Komponente (siehe 4.2). Gegner, die weit weg stehen, haben kein Navmesh und laufen nicht, was zur Nähe-Regel passt. Bei Spawn-Problemen im Tal zuerst prüfen, ob diese beiden Einstellungen im Projekt noch so stehen.
- **5.4 Plugins:** Die Doku verlangt das Plugin „Apex Destruction“ (zerstörbare Objekte). **Vorsicht:** Das ist UE4-Technik; in UE 5.8 ist Apex durch Chaos Destruction abgelöst. Im Projekt prüfen, welches Plugin tatsächlich aktiv ist und ob zerstörbare ESRPG-Objekte (Fässer, Kisten) noch funktionieren.
- **5.5 Steam:** Für Sitzungssuche über Steam das Plugin „Online Subsystem Steam“ aktivieren, dazu die Steam-Einträge in der DefaultEngine.ini (Details im V4-Digest Teil E). Für Ash erst relevant, wenn der Koop über Steam statt über LAN/IP laufen soll.
- **Für Ash (allgemein):** Alle Einstellungen aus Kapitel 5 liegen in Ini-Dateien, nicht in Assets. Bei einem neuen Projekt oder einer Migration (AshLager) müssen sie von Hand übernommen werden, sonst fehlen Kanäle, Tasten und Navmesh-Verhalten ohne Fehlermeldung.

## Was wir schon wissen

- **V4-Digest:** `esrpg-v4-doku.md` fasst die komplette V4-Doku in eigenen Worten zusammen (fünf Teile, rund 20.000 Wörter, mit V4-Seitenzahlen). V5 ist in den geprüften Kapiteln wortgleich mit V4; zuerst dort nachschlagen.
- **Blueprint-Befunde:** `esrpg-intern.md` (Speichern/Laden, Status-Effekte, Kampf, KI, Wasser) und `esrpg-community-wissen.md` (Discord- und Tutorial-Digest).

## Fragenliste – Rest

Nur noch zwei V5-Neuerungen offen, beide niedrig:

1. **3.10.5 Projektile** (IV 189–190, gedruckt ca. S. 210–215) – erst mit Bogen oder Wurfwaffen relevant
2. **Ducken** 4.3.3.11 und 4.3.4.8 (IV 240, 248, gedruckt ca. S. 268 und 277)

Erledigt aus V5: 3.2.11 CraftingComponent (S. 80–81), 3.2.16 Spieler ↔ Crafting (S. 89–90), 3.2.5 Kennungen (S. 62–66), 3.4.4–3.4.6 Foliage (S. 141–144), 4.3.5 Spieler-Interaktionssystem (S. 279–283), 4.5.1 KI-Überblick (S. 305–306), 4.5.5 Wahrnehmung (S. 312–313), 4.5.6.4–4.5.6.8 dynamische Verhaltensbäume (S. 321–329).
