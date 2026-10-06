# ESRPG V4 Dokumentation – Digest in eigenen Worten

Stand: 06.10.2026. Quelle: die offizielle Dokumentation zu Easy Survival RPG v4.0 (PDF, 306 Seiten, persönliche Kopie von S7even). Fünf Teile, jeder von einem eigenen Lesedurchgang erstellt und danach gesichtet. Ausschließlich eigene Worte plus Bezeichner (Klassen, Variablen, Funktionen, Tabellen, Tags); keine Zitate. Seitenangaben stehen als „V4 S. n“ (gedruckte Seitenzahl).

**Warum V4, obwohl Ash auf V5 läuft:** Die V5-Doku ist in den Inhaltsverzeichnissen fast deckungsgleich und in den geprüften Kapiteln (3.2.5 Kennungen, 3.2.11 CraftingComponent, 3.2.16 Spieler ↔ Crafting) wortgleich mit V4. V5 ergänzt nur wenige Abschnitte. Diese werden im Frage-Antwort-Verfahren aus der V5-Doku nachgetragen, siehe `esrpg-v5-doku.md`.

**Nur in V5 (nicht in diesem Digest):**
- 3.4.4 BP_FoliageHideComponent, 3.4.5 BP_FoliageManagerComponent und die geänderte Einrichtung 3.4.6
- 3.10.5 Arbeiten mit Projektilen
- 4.3.3.11 Ducken (Zustandsvariablen) und 4.3.4.8 Duck-Interaktionsfunktionen
- 4.3.5 Spieler-Interaktionssystem (Basis und „advanced“)
- 4.5.5 KI-Wahrnehmung (in V4 noch unter 4.2.6) und die umbenannten „dynamischen“ Verhaltensbäume 4.5.6.4–4.5.6.8

**Grenzen dieses Digests:** Die Quelle besteht zu einem guten Teil aus Screenshots von Blueprint-Graphen und Einstellungen. Deren Inhalt fehlt in der Textgrundlage, einzelne Seiten bestehen nur aus Bildern (z. B. V4 S. 103, 113, 117, 148, 192, 226, 239, 247, 278, 282, 296, 300, 302–304). Wo ein Teil Abläufe aus dem Text gefolgert statt gelesen hat, ist das als Ableitung gekennzeichnet. Offensichtliche Tippfehler der Quelle wurden korrigiert und am Anfang des jeweiligen Teils vermerkt. Vor dem Umsetzen immer gegen die Blueprints im Projekt prüfen; Befunde aus den Blueprints stehen in `esrpg-intern.md`.

**Wasserzeichen:** Die Quelle trägt eine persönliche Signatur, unter anderem als einzelne Buchstaben in Wörtern und Bezeichnern. Alle Bezeichner hier sind bereinigt. Nichts aus dieser Datei und nichts aus der Quelle darf weitergegeben werden.

## Inhalt

- Teil A: Grundkonzepte, Hauptklassen, Objekt-Interaktion (V4 S. 12–50)
- Teil B: Item-System mit allen Komponenten und Spieler-Interaktionen (V4 S. 51–88)
- Teil C: Bausystem und austauschbare Instanzen (V4 S. 89–137)
- Teil D: Dialoge, Quests, Speichern & Laden, Attribute, Schaden, Fähigkeiten, Fußschritte, Fähigkeitenbaum, Zauberbuch, Schwimmen (V4 S. 138–218)
- Teil E: Charaktere, Animationen, KI, Projekteinstellungen (V4 S. 219–306)

---

## Teil A – Grundkonzepte, Hauptklassen, Objekt-Interaktion


Eigenständige deutsche Zusammenfassung der Kapitel 1 („Basic concepts“), 2 („Description of the main classes“) und des Abschnitts 3.1 („Object interaction system“) der Easy-Survival-RPG-Dokumentation Version 4.0. Bezeichner (Klassen, Variablen, Funktionen, Interfaces) sind so geschrieben, wie sie im Unreal-Projekt heißen. Hinweis: Die V4-Doku spricht durchgehend von Unreal Engine 4; Ash läuft auf ESRPG V5 unter UE 5.8, die Konzepte sind aber identisch.

---

### 1 Grundkonzepte (V4 S. 12–23)

#### 1.1 Die zentralen Engine-Klassen (V4 S. 12–14)

Das Kapitel erklärt kurz die Unreal-Framework-Klassen, auf denen ESRPG aufsetzt:

- **GameInstance** – existiert genau einmal pro Spielstart und überlebt Levelwechsel. Hier gehören Levelwechsel, Spieleinstellungen sowie Speichern/Laden hin. Sie bietet Ereignisse für Start und Ende der Anwendung sowie für Netzwerk- und Technikfehler, die man überschreiben kann. Zugewiesen wird sie in den Project Settings.
- **GameMode** – wird pro Level für den lokalen Spieler bzw. den Server erzeugt und legt fest, welche Klassen für PlayerController, PlayerState, GameState, HUD und die Standard-Spielfigur (Default Pawn) verwendet werden. Sie hat Ereignisse für Spielerbeitritt und -austritt, Namensänderung, Wahl des Spawn- und Respawn-Punkts. Einstellbar global unter Project Settings → Maps & Modes oder pro Level in den World Settings.
- **PlayerController** – wird nach der GameMode erzeugt; enthält die Komponenten, mit denen der Spieler die Welt beeinflusst, die Steuerung der Figur und die UI-Steuerung. Spielerstatus, Erfahrung und Items könnten hier liegen, wofür Unreal eigentlich die separate Klasse PlayerState vorsieht. Wird in der GameMode (Details-Panel) gesetzt.
- **HUD** – ebenfalls nach der GameMode erzeugt; verantwortlich für Aufbau und Anzeige der Benutzeroberfläche. Wird gleichfalls in der GameMode gesetzt.

**Für Ash:**
- Die MetaHuman-Spielfigur muss als Default Pawn über die GameMode bzw. die GameInstance-Variable `PlayerCharacterClass` (siehe 2.1) eingetragen sein; die GameMode ist pro Level (World Settings) überschreibbar, also für L_AshValley und Testkarten getrennt prüfbar.

#### 1.2 Arbeiten mit Interfaces (V4 S. 15)

Blueprint-Interfaces erlauben es, dieselbe Funktion auf Objekten unterschiedlicher Klassen aufzurufen, ohne vorher zu casten. Beispiel in der Doku: ein Interface mit einer Funktion zum Verändern der Gesundheit, das sowohl Charakter als auch Gebäude implementieren; der Aufrufer muss die konkrete Klasse nicht kennen. Interfaces erleichtern außerdem das Verheiraten großer Systeme miteinander. Technik: Interface im Content Browser unter Blueprints anlegen, im Ziel-Blueprint über Class Settings → Add hinzufügen, Funktionslogik über die (zunächst versteckte) Override-Schaltfläche im Funktionen-Panel implementieren.

**Für Ash:**
- Eigene Ash-Systeme (Wasser, Wetter, Berufe) sollten dem Muster folgen und über Interfaces auf ESRPG-Objekte zugreifen; so bleibt z. B. die MetaHuman-Spielfigur gegen ESRPG-Logik austauschbar, solange sie dieselben Interfaces implementiert.

#### 1.3 Arbeiten mit Data Tables (V4 S. 16–17)

Data Tables sind der vorgesehene Speicherort für große Datenmengen – Items, Dialoge, Quests, Rezepte. Jede Tabelle basiert auf einem Struct; die Doku zeigt als Beispiel das Struct einer Item-Instanz. Anlegen: Content Browser → Miscellaneous → Data Table, dann Struct wählen. Zugriff im Blueprint über `GetDataTableRow`.

**Für Ash:**
- Die Ash-Erweiterungen des Craftings (Berufe, Qualitätsstufen, Baupläne wie Ash_Plan_<Rezept>) folgen bereits dieser Konvention; neue Datenarten gehören in eigene Tabellen auf eigenem Struct statt in Blueprint-Variablen.

#### 1.4 Arbeiten mit Libraries (V4 S. 18–19)

Wiederkehrende Knotenfolgen werden in Blueprint Function Libraries bzw. Blueprint Macro Libraries gesammelt und sind dann projektweit aufrufbar. Beide Typen werden im Content Browser unter Blueprints angelegt.

**Für Ash:**
- ESRPG kapselt viel Logik in Libraries (im Projekt z. B. BP_GameLibrary, BP_ItemsLibrary); Änderungen dort wirken global – vor Ash-Anpassungen die Aufrufer prüfen.

#### 1.5 Arbeiten mit Gameplay Tags (V4 S. 20–21)

Gameplay Tags dienen in ESRPG drei Zwecken: Fortschritt des einzelnen Spielers und der gesamten Welt festhalten, Attribute klassifizieren und Objekttypen klassifizieren. Tags können als Data Table (Tag-Tabelle) gepflegt und unter Project Settings → GameplayTags geladen werden, sodass man sie im Projektverlauf erweitern kann. Als Anwendungsfall nennt die Doku Quest-Gating: ein Händler-NPC gibt eine Folgequest erst heraus, wenn der Tag der vorherigen Quest gesetzt ist.

**Für Ash:**
- Spieler- bzw. Weltfortschritt in Ash (z. B. erlernte Berufsstufen, Freischaltungen) kann über `PlayerTags`/`GameTags` abgebildet werden (siehe 2.1 und 2.6); neue Tags gehören in die Tag-Tabelle, nicht hartkodiert.

#### 1.6 Networking (V4 S. 22–23)

Die Doku fasst die Netzwerkregeln zusammen, die ESRPG durchgängig befolgt:

1. Beim Spielstart ist der eigene Rechner zunächst Server; nach Verbindung zu einem anderen Rechner wird er Client.
2. Server und Clients können unterschiedliche Objektbestände haben. Bei neuen Actor-Klassen muss man entscheiden, ob sie repliziert werden; nur spielrelevante Objekte sollen replizieren. Ein auf dem Server erzeugter replizierter Actor entsteht auch auf allen Clients, mit gemeinsamer Referenz.
3. Variablen müssen replizieren, wenn ihr Wert überall gleich sein soll – und dürfen dann **nur auf dem Server** geändert werden. Zwei Arten: *Replicated* (Wert wird kopiert) und *RepNotify* (Wert wird kopiert und eine Funktion läuft an, etwa um bei Wechsel einer Waffen-Variable das Mesh zu tauschen).
4. Komponenten müssen replizieren, wenn ihre Daten übertragen werden sollen oder sie als Argument in Server-Funktionen auftauchen.
5. Drei RPC-Typen: *Run on Server*, *Run on Client*, *Multicast* (auf allen Maschinen). Das Flag *Reliable* garantiert Zustellung auch bei schlechter Verbindung; für rein kosmetische Ereignisse (Partikel, Effekte) kann man darauf verzichten.
6. **Falle:** Server-RPCs werden nur ausgeführt, wenn sie aus dem PlayerController oder einem von ihm besessenen (owned) Objekt aufgerufen werden.
7. Damit Clients beitreten können, muss das Level mit der Option *listen* geöffnet werden.

**Für Ash:**
- Alle Ash-Zustände, die beide Koop-Spieler sehen müssen (Nässe, Kälte, Wetter, Baumzustand), gehören auf den Server und replizieren; Server-RPCs für Ash-Komponenten funktionieren nur, wenn die Komponente am PlayerController oder an einem von ihm besessenen Actor (Spielfigur) hängt.
- Koop-Tests müssen über einen Listen-Server laufen, sonst sieht man Replikationsfehler nicht.

---

### 2 Beschreibung der Hauptklassen (V4 S. 24–45)

#### 2.1 BP_GameInstance (V4 S. 24–28)

**Zweck.** Erbt von GameInstance. Bündelt Spielstart, Fortsetzen, Laden, Levelwechsel, Rückkehr ins Hauptmenü sowie Lesen/Schreiben der Benutzereinstellungen (Spiel, Grafik, Ton, Steuerung). Beim Start prüft sie die Hardware und wählt passende Grafikeinstellungen. Sie implementiert `BPI_GameInstance`; jede andere GameInstance, die dieses Interface erfüllt, kann sie ersetzen, und Aufrufer nutzen die Interface-Funktionen auf dem Ergebnis von `GetGameInstance` ohne Cast. Zusätzlich liegen hier globale Spielfunktionen (Items in der Welt spawnen, Bildschirm ein-/ausblenden, globale Game-Tags setzen) und die Start-Konfiguration der Spielfigur (Klasse, Startitems, Ausrüstung, Quests, Attribute), die vom Hauptmenü und von der Spieler-Initialisierung verwendet wird.

**Variablen – Spieleinstellungen (V4 S. 25):**
- `SettingsGameSaveSlot` – Slot-Name für die Benutzereinstellungen.
- `DedicatedServerSlotName` – Slot-Name für den Sitzungsspielstand auf einem Dedicated Server.
- `DedicatedAutosaveMode` – Autosave-Modus auf dem Dedicated Server.
- `SingleplayerStartLevel` – Startlevel im Einzelspieler.
- `MultiplayerStartLevel` – Startlevel im Mehrspieler.
- `MainMenuLevel` – Level des Hauptmenüs.
- `PlayerCharacterClass` – Standardklasse der Spielfigur für Spawn/Respawn; gilt vor allem beim Testen direkt aus dem Editor.
- `PlayerCharacterClasses` – Liste wählbarer Figurenklassen im Hauptmenü; ist sie leer, greift `PlayerCharacterClass`.

**Variablen – Spielfigur-Startwerte (V4 S. 26):**
- `StartingCharacterLevel` – Startstufe.
- `StartingAttributes` – Startattribute.
- `StartingJournalNotes` – anfängliche Tagebucheinträge.
- `StartingPlayerTags` – anfängliche Spieler-Tags.
- `StartingAdditionalBlueprints` – zusätzliche Crafting-Rezepte (Baupläne), die der Spieler von Beginn an kennt.
- `StartingResources` – Startressourcen.
- `StartingActiveQuests` – zu Beginn aktive Quests.
- `StartingCharacterSkills` – zu Beginn erlernte Fertigkeiten.
- `UseStartingItemsFromInstance` – wahr: Startitems kommen aus der GameInstance; falsch: aus der gewählten Figurenklasse.
- `StartingEquipmentHandle` – Kennung des Start-Ausrüstungssatzes.
- `UseRespawnItemsFromInstance` – wie oben, aber für Items nach dem Respawn.
- `RespawnEquipmentHandle` – Kennung des Respawn-Ausrüstungssatzes.

**Variablen – Zustand (V4 S. 27):**
- `IsGameStarted` – Spiel wurde über das Hauptmenü gestartet (nicht aus dem Level-Viewport).
- `IsMultiplayer` – Mehrspieler-Modus aktiv.
- `CurrentGameSave` – Referenz auf das aktuelle Sitzungs-Save-Objekt.
- `SettingsGameSave` – Referenz auf das Einstellungs-Save-Objekt.
- `CurrentLevel` – Name des aktuellen Levels.
- `TransitActive` – nach dem Levelwechsel soll die Figur an einem bestimmten Übergangspunkt erscheinen.
- `TransitPoint` – Tag des Actors, der dieser Übergangspunkt im Ziel-Level ist.
- `TransferPlayerData` – Spielerdaten, die beim Wechsel vom Hauptmenü ins Spiel mitgenommen werden.
- `LoadingScreen` – Referenz auf das Ladebildschirm-Widget.
- `GameTags` – aktuelle globale Game-Tags.

**Funktionskategorien (V4 S. 28):**
- *Settings* – Einstellungen ändern/anwenden, Hardwaretest und automatische Grafikwahl.
- *Level Transitions* – Level starten und laden, Einzel- und Mehrspieler.
- *Save and Load* – Leveldaten in einen Slot schreiben bzw. daraus lesen.
- *Game* – Weltfunktionen wie Item-Spawn und Änderung globaler Game-Tags.

**Für Ash:**
- `PlayerCharacterClass`/`PlayerCharacterClasses` sind die Stellen, an denen die MetaHuman-Figur (BP_AshPlayerCharacter) für PIE und Hauptmenü verankert wird.
- Start-Rezepte und bekannte Baupläne bei Spielbeginn laufen über `StartingAdditionalBlueprints` bzw. `UseStartingItemsFromInstance`/`StartingEquipmentHandle`; die Ash-Reduktion der Startlisten muss dort und in `CharacterCraftingList` (2.6) konsistent sein.
- Levelwechsel per `TransitActive`/`TransitPoint` ist vorbereitet, falls Ash später mehrere Karten verbindet.

#### 2.2 BP_PlayerController (V4 S. 29–31)

**Zweck.** Erbt von PlayerController. Trägt drei Komponenten: `BP_PlayerManagerComponent` (Interaktion mit Objekten, Ressourcen, Crafting, UI-Steuerung – siehe 2.6), `BP_BuildComponent` (Bauvorgang) und `BP_InteractionComponent` (Zielsuche und Interaktion – siehe 3.1). Implementiert `BPI_Player`; ein anderer Controller mit denselben Interface-Funktionen kann ihn ersetzen, und Aufrufer brauchen keinen Cast. Die Interface-Implementierungen liegen im EventGraph. Hier sitzen auch die Initialisierung des Spiels für den Spieler und die Initialisierung aller Komponenten.

**Inputs-Graph (V4 S. 30).** Alle Tasten-Ereignisse (aktiven Hotbar-Slot wählen, Inventar öffnen/schließen usw.) liegen in einem eigenen Graph namens Inputs.

**Makros (V4 S. 30):**
- `IsGameInputs` – lässt die Ausführung nur weiterlaufen, wenn kein UI-Fenster offen ist.
- `IsGameOrDialogue` – verzweigt je nachdem, ob gerade ein Dialog läuft.

**Variablen (V4 S. 30–31):**
- `ChangeBuildingHeight` – während des Bauens: Mausrad verändert die Höhe des platzierten Objekts statt anderes zu tun.

**Für Ash:**
- Neue Ash-Tasten (z. B. Reparatur mit G an offener Werkbank, Ich-Sicht-Umschaltung mit V) gehören in den Inputs-Graph und sollten `IsGameInputs`/`IsGameOrDialogue` respektieren, damit sie nicht in Menüs feuern.
- Die drei Komponenten müssen am Controller bleiben und dort initialisiert werden; Ash-eigene Spielerkomponenten mit Server-RPCs passen aus Netzwerkgründen (1.6) ebenfalls hierher.

#### 2.3 BP_HUD_Game und UI_HUD (V4 S. 32–36)

**Zweck.** Erbt von HUD. Erzeugt, aktualisiert und verwaltet die Benutzeroberfläche: Spiel-Widgets, Pausemenü, Todesmenü. Implementiert `BPI_HUD_Game` und ist dadurch austauschbar; Aufrufer nutzen `GetHUD` plus Interface. **Wichtig:** Die meisten `BPI_HUD_Game`-Funktionen reichen direkt an das HUD-Widget durch – die eigentliche Logik soll im Widget `UI_HUD` stehen, nicht in der HUD-Klasse.

**Variablen (V4 S. 33):**
- `HUDWidgetClass` – Widget-Klasse des Spiel-HUD.
- `DeathMenuWidgetClass` – Widget-Klasse des Todesmenüs.
- `PauseMenuWidgetClass` – Widget-Klasse des Pausemenüs.
- `HUD` – Referenz auf das erzeugte HUD-Widget.
- `PauseMenu` – Referenz auf das Pausemenü-Widget.
- `DeathMenu` – Referenz auf das Todesmenü-Widget.

**Funktionen (V4 S. 34):**
- `CreateHUD` – HUD-Widget erzeugen und in den Viewport legen.
- `InitPlayerContainers` – Inventar-, Hotbar- und Ausrüstungs-Widgets initialisieren und deren Item-Slots anlegen.
- `OpenHUD` / `CloseHUD` – HUD ein-/ausblenden.
- `RemoveHUD` – HUD aus dem Viewport entfernen.
- `CreateDeathMenu` – Todesmenü erzeugen und anzeigen.
- `OpenPauseMenu` / `ClosePauseMenu` – Pausemenü erzeugen bzw. entfernen.

**UI_HUD – Funktionskategorien (V4 S. 35–36):** Das Haupt-Widget enthält sehr viele Funktionen, nach Kategorien geordnet:
- *Binds* – gebundene Variablen aktualisieren (z. B. Sichtbarkeit einzelner Widgets).
- *Animations* – Reaktionsanimationen abspielen.
- *Crafting* – Crafting-Fenster.
- *Containers* – Slots von Inventar, Ausrüstung und Hotbar aktualisieren und befüllen.
- *Trading* – Handelsfenster.
- *Building* – Baumenü und Hammer-/Schlegel-Menü.
- *Maps* – Karte und Minimap.
- *Dialogue* – Dialog-Widgets.
- *Other* – Sonstiges: Zahlenschloss, Aufheb-Anzeige, Treffer-/Block-Animationen im Kampf usw.
- *Chat* – Chat öffnen/schließen, Nachrichten aktualisieren.
- *Quests and Notes* – Tagebuch und aktive Quests.
- *Main* – UI erzeugen, öffnen, schließen; Pause- und Todesmenü anlegen.
- *Status Effects* – aktive Statuseffekte anzeigen.
- *Character* – Spielfigur-Infos aktualisieren.

**Für Ash:**
- Ash-UI (Berufsfenster, Qualitätsanzeige, Reparatur-Hinweis, Nässe/Kälte-Status) gehört in `UI_HUD` in die passende Kategorie (Crafting, Status Effects, Character); `BP_HUD_Game` nur um neue Interface-Durchreichungen ergänzen.

#### 2.4 BP_GameSave_Settings (V4 S. 37–38)

**Zweck.** Erbt von SaveGame. Speichert die Benutzereinstellungen und die Liste der vorhandenen Spielstand-Slots. Wird beim Start von `BP_GameInstance` geladen.

**Variablen (V4 S. 37–38):**
- `HardwareBenchmarkUsed` – automatische Grafikwahl wurde schon durchgeführt.
- `AutosaveMode` – gewählter Autosave-Modus.
- `ShowFloatingText` – schwebende Texte (Pop-ups) anzeigen.
- `ShowCharacterState` – eigenen Figurenzustand im HUD anzeigen.
- `ShowEnemyCharacterStates` – Zustand anderer Charaktere anzeigen.
- `ShowMinimap` – Minimap anzeigen.
- `ShowMarks` – Markierungen anzeigen.
- `ShowBuildingDurability` – Haltbarkeit von Gebäuden anzeigen.
- `MasterVolume`, `MusicVolume`, `EffectsVolume`, `VoiceVolume` – Lautstärken (gesamt, Musik, Effekte, Sprache/Dialoge).
- `SingleplayerGameSaveNames` – Slot-Namen der Einzelspieler-Spielstände.
- `MultiplayerGameSaveNames` – Slot-Namen der Mehrspieler-Spielstände.
- `GameSettingsSlot` – Slot, in dem dieses Objekt selbst liegt.

**Funktionen (V4 S. 38):**
- `SaveSettings` – Einstellungen in den Einstellungs-Slot schreiben.
- `AddSingleplayerSave` / `RemoveSingleplayerSave` – Einzelspieler-Slot zur Liste hinzufügen bzw. entfernen.
- `AddMultiplayerSave` / `RemoveMultiplayerSave` – dasselbe für Mehrspieler-Slots. (Die V4-Doku beschreibt `AddMultiplayerSave` fälschlich als Entfernen eines Einzelspieler-Slots – Kopierfehler; der Name sagt, was gemeint ist.)

**Für Ash:**
- Jede neue, vom Spieler wählbare Option (z. B. Anzeige von Nässe/Kälte, Wetter-Details) gehört als Variable hierher und muss über `SaveSettings` mitgeschrieben werden, sonst geht sie beim Neustart verloren.

#### 2.5 BP_GameSave_Session (V4 S. 39)

**Zweck.** Erbt von SaveGame. Hält alle Daten einer Spielsitzung; `BP_GameInstance` nutzt sie zum Sichern und Laden von Level- und Spielerdaten. Implementiert `BPI_GameSave` – jedes Actor- oder Komponenten-Blueprint, das gespeichert werden will, ruft diese Interface-Funktionen auf (Details im späteren Save/Load-Kapitel).

**Variablen (V4 S. 39):**
- `SlotName` – Slot-Name dieses Spielstands.
- `CurrentLevel` – Name des gespeicherten Levels.
- `TransitActive` / `TransitPoint` – wie in 2.1: Figur nach dem Laden an einem Übergangspunkt setzen.
- `IsMultiplayer` – Sitzung war Mehrspieler.
- `HostPlayerData` – Spielerdaten des Hosts.
- `ClientPlayersData` – Spielerdaten der Clients.
- `LevelsData` – gespeicherte Daten der Level (Mehrzahl: pro Level ein Eintrag).
- `GameTags` – gespeicherte globale Game-Tags.
- `DateTime` – Zeitstempel des Spielstands.

**Für Ash:**
- Ash-Spielerdaten (Berufe, erlernte Baupläne, Qualitätsstufen auf Items) müssen in den Datensatz hinter `HostPlayerData`/`ClientPlayersData` passen; Weltzustände (gefällte Bäume, Nässe an Objekten, Wetter) in `LevelsData` – jeweils über `BPI_GameSave`, nicht über eigene Save-Objekte.

#### 2.6 BP_PlayerManagerComponent (V4 S. 40–45)

**Zweck.** Erbt von ActorComponent und ist die zentrale Drehscheibe pro Spieler: Initialisierung der Spielfigur, Objektinteraktion, Bauen, UI-Anbindung, Speichern/Laden und mehr laufen hier zusammen. Enthält sämtliche Netzwerkfunktionen, die der PlayerController für den Mehrspielerbetrieb braucht, sowie Fortschrittsdaten (Stufe, Erfahrung, verfügbare Rezepte, aktive Quests). **Muss replizieren** und muss am PlayerController sitzen und dort zusammen mit `BP_BuildComponent` und `BP_InteractionComponent` initialisiert werden.

**Variablen – Referenzen (V4 S. 41):**
- `PlayerController` – eigener Controller.
- `InteractionComponent` – Interaktionskomponente.
- `BuildComponent` – Baukomponente.
- `HUD` – Spieler-UI.
- `PlayerCharacter` – Spielfigur.
- `PlayerInventory` – Inventar-Container der Figur.
- `LootContainer` – gerade geöffneter fremder Container.
- `PlayerEquipment` – Ausrüstungs-Container der Figur.
- `PlayerHotbar` – Hotbar-Container der Figur (die V4-Doku kopiert hier versehentlich den Ausrüstungs-Text).
- `TradeComponent` – Handelskomponente des aktuellen Händlers.
- `CharacterCraftingComponent` – Crafting-Komponente der Figur selbst (Handwerk „aus der Hand“).
- `CurrentCraftingComponent` – aktuell benutzte Crafting-Komponente (z. B. Werkbank).
- `CurrentDialogue` – laufender Dialog-Actor.
- `NpcCharacter` – Gesprächspartner.
- `PlayerCharacterMark` – Markierungs-Actor der Figur (Karte).
- `MapRender` – Actor, der die Karte rendert.
- `Codelock` – aktives Zahlenschloss.
- `ActiveQuestActors` – Actors der aktiven Quests.

**Variablen – Spielerdaten (V4 S. 42):**
- `CurrentLevel` – Charakterstufe (nicht zu verwechseln mit dem gleichnamigen Levelnamen in GameInstance/Session-Save).
- `CurrentExperience` – Erfahrungspunkte.
- `AvailableSkillPoints` – freie Fertigkeitspunkte.
- `PlayerAttributes` – Attribute.
- `JournalNotes` – Tagebucheinträge.
- `PlayerTags` – aktive Spieler-Tags.
- `AdditionalBlueprints` – zusätzlich erlernte Crafting-Rezepte.
- `ActiveQuests` – Daten der aktiven Quests.
- `CharacterSkills` – erlernte Fertigkeiten.

**Variablen – Zustand (V4 S. 43):**
- `SelectedHotbarSlot` – aktiver Hotbar-Slot.
- `LastBuildingHandle` – Kennung des zuletzt platzierten Bauobjekts.
- `NextLevelRequiredExperience` – Erfahrung bis zur nächsten Stufe.
- `PlayerSaveData` – gespeicherte Spielerdaten.
- `MapDisable` – Karte für diesen Spieler gesperrt.
- `ChatMessages` – Chatverlauf.
- `SkillsData` – Daten der erlernten Fertigkeiten.
- `SkillsAttributes` – Attributboni aus Fertigkeiten.

**Variablen – Einstellungen (V4 S. 43):**
- `CharacterCraftingList` – Rezepte, die die Figur von Anfang an beherrscht.
- `HeadshotNotificationSound` – Ton bei Kopftreffer.

**Funktionskategorien (V4 S. 44–45).** Konvention: Funktionen tragen die Nachsilbe *Server* (läuft auf dem Server) oder *Client* (läuft auf dem Client); die Beschreibung jeder Funktion steht im Tooltip.
- *Init Component* – Initialisierung.
- *User Interface* – UI erzeugen, aktualisieren, verwalten.
- *Items* – Schnellaktionen, Drag & Drop zwischen Slots, Fallenlassen.
- *Hotbar* – Hotbar-Items.
- *Containers* – Container öffnen, anzeigen, Slots aktualisieren.
- *Crafting* – Zusammenspiel der Komponenten beim Handwerk, Fenster, Fortschritt.
- *Trading* – Handel.
- *Building* – Bauen.
- *Dialogue* – Dialogfenster, Antwortwahl.
- *Codelock* – Zahlenschloss-Fenster und Freigabe.
- *Player* – Spieler und Figur initialisieren, Fortschritt, Quests, Spielerdaten sichern/laden, Einstellungen ändern.
- *Chat* – Nachrichten anzeigen und senden.
- *Event Binds* – Anbindung an Spielereignisse (Inventaränderung, Baum gefällt, Charakter getötet).

**Event Dispatcher (V4 S. 45):**
- `OnSelectedItemChanged` – Item im aktiven Hotbar-Slot wechselt.
- `OnInventoryItemChanged` – Inventar-Item ändert sich.
- `OnPlayerTagsUpdated` – Spieler-Tags geändert.
- `OnPlayerItemsChanged` – Item in Inventar, Hotbar oder Ausrüstung ändert sich.
- `OnPlayerDestructTree` – Spieler fällt einen Baum.
- `OnPlayerFullDestructTree` – Spieler entfernt auch den Baumstumpf.
- `OnPlayerCompleteCrafting` – Handwerksvorgang abgeschlossen.
- `OnPlayerCompleteBuilding` – Bauvorgang abgeschlossen.
- `OnPlayerDestructMineStage` – Teilstück einer Erzader abgebaut.
- `OnPlayerDestructMine` – Erzader vollständig abgebaut.
- `OnPlayerKillCharacter` – Spieler tötet einen Charakter.
- `OnInventoryItemAdded` – Item ins Inventar gelegt.
- `OnPlayerConsumeItem` – Item konsumiert.
- `OnEquipmentItemChanged` – Ausrüstungs-Item ändert sich.
- `OnHotbarItemChanged` – Hotbar-Item ändert sich.

**Für Ash:**
- Das Ash-Crafting hängt an `CharacterCraftingList` (Start-Rezepte der Figur) und `AdditionalBlueprints` (dauerhaft erlernte Baupläne); Berufs-Erfahrung kann an `OnPlayerCompleteCrafting`/`OnPlayerCompleteBuilding` gebunden werden, ohne ESRPG-Kernfunktionen zu ändern.
- Für „alle Bäume fällbar“ liefern `OnPlayerDestructTree` und `OnPlayerFullDestructTree` die fertigen Haken (Quests, Statistik, Berufsfortschritt Holzfäller).
- Die Server-/Client-Nachsilben sind verbindlich: Ash-Funktionen in dieser Komponente genauso benennen und Zustandsänderungen nur in Server-Varianten vornehmen.

---

### 3.1 Objekt-Interaktionssystem (V4 S. 46–50)

#### 3.1.1 Ablauf (V4 S. 46)

Interaktion mit Weltobjekten läuft über Tastendruck. Ein Objekt ist nur interaktiv, wenn es `BPI_InteractionObject` implementiert. Die Zielsuche übernimmt `BP_InteractionComponent`; bei Tastendruck ruft der Spieler `TryInteract (Client)` dieser Komponente. Die Prüfung, ob ein Ziel vorliegt, passiert **auf dem Client**; ist eines da, löst die Komponente die Interaktionsfunktion des Objekts **auf dem Server** aus.

#### 3.1.2 BPI_InteractionObject (V4 S. 47–48)

Pflichtfunktionen für interaktive Objekte:
- `GetInteractionObjectName_BPI` – Name des Objekts (für die Anzeige).
- `GetInteractionText_BPI` – Beschreibung der Aktion (z. B. „öffnen“).
- `TryInteract_BPI` – Interaktionsversuch.
- `TryTurnOn_BPI` / `TryTurnOff_BPI` – Ein- bzw. Ausschaltversuch.
- `IsTurnedOn_BPI` – ist das Objekt gerade an.
- `CheckCanInteract_BPI` – darf gerade interagiert werden.

Beispiel Lagerfeuer: Die Interaktion öffnet einen Container mit Produktionswarteschlange und einem Schalter für das Feuer; der Brennvorgang selbst wird von `BP_FuelGeneratorComponent` gesteuert.

#### 3.1.3–3.1.6 BP_InteractionComponent (V4 S. 49–50)

**Zweck.** Sucht für den Spieler den Ziel-Actor und erlaubt die Interaktion, sofern dieser `BPI_InteractionObject` implementiert. Repliziert; muss am PlayerController hinzugefügt und initialisiert werden.

**Variablen (V4 S. 50):**
- `PlayerController` – eigener Controller.
- `TargetActor` – aktuelles Ziel.
- `IsLocalPlayer` – Komponente gehört dem lokalen Spieler.
- `UsableRange` – Reichweite der Interaktion ab Figur.
- `TraceMode` – Zielsuche per Trace statt anderer Methode.
- `TraceToMouse` – Trace zielt auf die Mausposition.
- `TraceRangeFromCamera` – Trace-Länge ab Kamera.
- `TraceRangeFromTopDownCamera` – Trace-Länge ab Kamera in der Top-Down-Ansicht.

**Funktionen (V4 S. 50):**
- *Init Component* – Initialisierung für den Spieler.
- *Update Target Actor* – Zielsuche und Aktualisierung des Ziels.

**Event Dispatcher (V4 S. 50):**
- `OnTargetActorChanged` – das Ziel hat gewechselt.

**Für Ash:**
- Ash-Interaktionsobjekte (Wasserstelle zum Trinken/Krug füllen, Werkbank mit Reparatur, Flagge/Banner) müssen alle sieben `BPI_InteractionObject`-Funktionen implementieren; Serverlogik gehört in `TryInteract_BPI`, Anzeige-Text in `GetInteractionText_BPI`.
- Für die Ich-Sicht ist `TraceRangeFromCamera` die maßgebliche Reichweiten-Stellschraube (Kamera sitzt im Kopf, nicht hinter der Figur); `UsableRange` begrenzt zusätzlich ab Figur.
- Der Lagerfeuer-Brennvorgang über `BP_FuelGeneratorComponent` ist der Ansatzpunkt, wenn Wetter/Nässe später Feuer beeinflussen sollen.

---

## Teil B – Item-System


Zusammenfassung in eigenen Worten aus der Textextraktion der Easy-Survival-RPG-Dokumentation 4.0. Bezeichner sind so geschrieben, wie sie im Unreal-Projekt heißen (Wasserzeichen-Buchstaben der Quelle entfernt). Seitenangaben beziehen sich auf die gedruckte V4-Seitenzahl. Die V5-Doku ist in diesem Kapitel weitgehend textgleich.

Hinweis zu Fehlern in der Quelle, die hier korrigiert sind: Die Hotbar erbt vom Container-Component (nicht von sich selbst); GetItemSkeletalMesh und GetItemSound liefern Skeletal Mesh bzw. Sound (nicht „Static Mesh“); die Variable ActivePlayers der Crafting-Komponente ist in der Quelle mit der Beschreibung der Warteschlange verwechselt.

---

### 3.2.1 Überblick über das Item-System (V4 S. 51–52)

Das Kapitel erklärt, wie ESRPG Gegenstände im Mehrspielerbetrieb verwaltet. Beteiligt sind mehrere Structs, DataTables, Komponenten und Actors, die ineinandergreifen:

- STR_ItemInstance – Zeilenstruct von DT_Items, der zentralen Item-Definitionstabelle. Eigene Item-Tabellen auf derselben Struct-Basis sind ausdrücklich erlaubt und lassen sich in Blueprints und Loot-Listen genauso einsetzen wie DT_Items.
- BP_Item – Actor für Gegenstände in der Welt, sowohl von Hand platziert als auch beim Fallenlassen aus einem Slot erzeugt.
- STR_ItemData – Zustand eines konkreten Gegenstands in einem Container-Slot; diese Einträge liegen im BP_ContainerComponent.
- BP_EquipmentComponent (angelegte Ausrüstung) und BP_HotbarComponent (Schnellleiste) sind beides Kindklassen von BP_ContainerComponent.
- Crafting: STR_Blueprint → DT_Blueprints (einzelne Rezepte), STR_CraftingList → DT_CraftingLists (Rezeptlisten pro Station), abgearbeitet von BP_CraftingComponent.
- Handel: STR_TradeList → DT_TradeLists, abgearbeitet von BP_TradeComponent.
- BP_ItemsLibrary – Funktionsbibliothek für alles rund um Items.

Falle: Wer neue Item-Tags einführt, muss die zugehörigen Prüf-Funktionen in BP_ItemsLibrary nachziehen, sonst erkennt das System den neuen Typ nicht.

Für Ash:
- DT_Items, DT_Blueprints, DT_CraftingLists und BP_ItemsLibrary sind die vier Stellen, die bei jeder Item- oder Rezeptänderung mitzudenken sind. Ashs reduzierte Rezeptlisten leben in DT_CraftingLists, die Rezepte selbst in DT_Blueprints.
- Eine getrennte Ash-Item-Tabelle wäre laut Doku ein vorgesehener Weg, kein Hack.

---

### 3.2.2 Structs (V4 S. 53)

Vier Structs tragen Item-Informationen in unterschiedlicher Tiefe:

- STR_ItemInstance – vollständige Definition eines Item-Typs (Index, Name, Beschreibung, Icon, Static/Skeletal Meshes usw.); Grundlage von DT_Items.
- STR_Item – nur Zeilen-ID in DT_Items plus Menge; die kompakte Form für Kosten, Belohnungen, Loot.
- STR_ItemData – vollständiger Zustand eines konkreten Gegenstands in der Welt oder in einem Slot (Details in 3.2.3).
- STR_ItemTransferData – Transportform für komplette Item-Daten zwischen Server und Client.

Crafting-Structs: STR_Blueprint (Rezept), STR_CraftingList (Rezeptliste), STR_QueueBlueprint (Eintrag in der Produktionswarteschlange), STR_AdditionalBlueprint.

Handels-Structs: STR_ItemTradeData, STR_CostValue, STR_TradeList. (Die Quelle führt die Handels-Structs doppelt auf, einmal mit Tippfehler; gemeint ist STR_ItemTradeData.)

Für Ash:
- Qualitätsstufen und Reparatur in Ash wirken auf STR_ItemData-Instanzen (Durability, MaxDurability), nicht auf die Definitionsebene STR_ItemInstance.

---

### 3.2.3 Felder von STR_ItemData (V4 S. 54–55)

STR_ItemData hält alles, was über einen Gegenstand in Welt oder Slot bekannt sein muss. Felder:

- ItemHandle – Zeilen-ID in DT_Items (bzw. in der benutzten Item-Tabelle).
- Amount – aktuelle Stapelgröße.
- Charges – aktuelle Ladungen.
- Durability – aktuelle Haltbarkeit.
- Decay – aktueller Verfallswert.
- Name – Anzeigename.
- Description – Beschreibungstext.
- Icon – Symbol fürs UI.
- ItemClass – Actor-Klasse für die Weltdarstellung.
- MaxStack – maximale Stapelgröße.
- MaxDurability – maximale Haltbarkeit.
- StaticMeshes – Map von Static Meshes nach Kennung (Beispiel „Drop“ für das liegende Item).
- SkeletalMeshes – Map von Skeletal Meshes nach Kennung.
- Sounds – Map von Sounds nach Kennung (Beispiel „Take“ beim Aufheben).
- Handles – Map von Verknüpfungen in andere DataTables (Bau-Objekt, Usable-Item-Daten, Fähigkeits-Daten).
- ItemTags – Gameplay-Tags, die den Item-Typ bestimmen (siehe 3.2.4).
- CostValue – Struct mit dem Wert beim Verkauf an einen Händler.
- EquipmentAttributes – Attribute, die die Spielfigur erhält, solange das Item angelegt oder in der Hotbar ausgewählt ist.
- CanDecay – ob das Item überhaupt verfällt.
- DecayTime – Verfallsdauer in Sekunden.
- DecayItem – Item, in das es nach Ablauf umgewandelt wird.
- Weight – Gewicht pro Stück.
- UseAbilityClass – Actor-Klasse, die beim Benutzen erzeugt und aktiviert wird (einfacher Fähigkeits-Anschluss; per Handle „Ability“ übersteuerbar, siehe 3.2.5).

Für Ash:
- Durability/MaxDurability sind die Felder, auf denen Ashs Werkbank-Reparatur und die Haltbarkeits-Multiplikatoren der Stufen „gut/meisterhaft“ aufsetzen.
- CanDecay/DecayTime/DecayItem ist ein fertiger Umwandlungs-Mechanismus über Zeit; er käme für „verdorbenes Wasser“ in Ashs späteren Wasser-Typen in Frage.
- EquipmentAttributes gilt auch für das in der Hotbar gewählte Item, nicht nur für angelegte Ausrüstung – relevant, falls Ashs Werkzeuge mit Boni versehen werden.

---

### 3.2.4 Item-Klassifikation über Gameplay-Tags (V4 S. 56–58)

Item-Typen werden nicht über ein Enum in der Tabelle, sondern über Gameplay-Tags festgelegt. Die Tags sind in DT_GameplayTags_Items registriert und zusätzlich in den Projekteinstellungen eingetragen. Ein Item kann mehrere Tags gleichzeitig tragen. Bedeutung:

- Ammo – Munition, oder das Item verschießt eine bestimmte Munitionsart.
- Building – platzierbares Bau-Objekt; das konkrete Objekt wird über den Handle „Building“ verknüpft.
- Building.BuildingPlan – Bauplan mit eigenem Baumenü, aus dem ein Bau-Objekt gewählt wird; die Liste kommt über den Handle „BuildingList“.
- Component – Bestandteil, aus dem etwas anderes hergestellt werden kann.
- Equipment – Ausrüstung für einen bestimmten Ausrüstungs-Slot.
- Equipment.Feet.BootDecal – Schuhwerk mit eigenem Fußabdruck-Decal fürs Fußspuren-System.
- Fertilizer – Dünger für Beete, erhöht den Wachstumsfaktor.
- Fuel – Brennstoff.
- Quest – Quest-Gegenstand.
- Repairable – kann mit Reparatur-Kits repariert werden.
- RepairKit – Reparatur-Kit; der wiederhergestellte Betrag steht im Durability-Feld des Kits selbst.
- RepairKit.Ratio – Kit stellt einen Anteil statt eines festen Betrags wieder her.
- Resource – Rohstoff; darf in das Resources-Array eines Containers statt in Slots wandern.
- Stance – Item bringt eine eigene Haltung mit, die Animations-Set und Fortbewegung der Figur bestimmt.
- Tool – Werkzeug für bestimmte Werkzeug-Interaktionen.
- Usable – in der Hotbar benutzbar.
- Usable.Abstract – kein echtes Item; existiert nur in Hotbar-Slots, kann nicht in Container gelegt werden.
- Usable.Charging – durch bestimmte Interaktionen aufladbar.
- Usable.Consumable – wird beim Benutzen verbraucht.
- Usable.Continuable – wird wiederholt ausgelöst, solange die Haupt-Interaktionstaste gehalten wird.
- Usable.UsedAtStart – Wirkung beim Drücken der Haupttaste; ohne diesen Tag erst beim Loslassen.
- Weapon – Waffe.

Die Auswertung steckt in BP_ItemsLibrary: Funktionen prüfen die Tags eines Items und liefern den passenden Enum-Typ. Neue oder geänderte Tags erfordern eine Anpassung dieser Funktionen.

Für Ash:
- Ashs findbare Baupläne (Ash_Plan_<Rezept>, lehren ein Crafting-Rezept) sind etwas anderes als ESRPGs Building.BuildingPlan (öffnet ein Gebäude-Baumenü). Begriffe nicht vermischen.
- Repairable/RepairKit ist ESRPGs Reparaturweg per Kit; Ashs Werkbank-Reparatur ist ein zweiter Weg und sollte für „ist reparierbar“ denselben Tag Repairable auswerten.
- Flagge/Banner als Baubedingung wären vom Item-Typ her ein Building-Item; die Bedingungsprüfung selbst gehört ins Bau-System, nicht in die Tag-Klassifikation.

---

### 3.2.5 Map-Kennungen in den Item-Daten (V4 S. 59–63)

StaticMeshes, SkeletalMeshes, Sounds und Handles sind Maps, deren Schlüssel im Projekt fest verdrahtet sind. Zugriffsfunktionen mit Gültigkeitsprüfung: GetItemStaticMesh, GetItemSkeletalMesh, GetItemSound.

Static-Mesh-Kennungen (V4 S. 59):
- Drop – Mesh für das in der Welt liegende Item.
- Usable – Mesh für das Standard-Usable-Item in der Hand.
- Dummy – Mesh für die Darstellung von Ausrüstung auf der Schaufensterpuppe.

Skeletal-Mesh-Kennungen (V4 S. 60):
- Usable – Skeletal Mesh des Standard-Usable-Items.
- Jess – Skeletal Mesh der Ausrüstung für die mitgelieferte Spielfigur „Jess“.

Sound-Kennungen (V4 S. 61):
- Take – Aufheben.
- Drop_Grass, Drop_Sand, Drop_Rock, Drop_Wood, Drop_Flesh, Drop_Splash – Aufprall beim Fallen auf die jeweilige Oberfläche (Splash = Wasser).
- Impact_Grass, Impact_Sand, Impact_Rock, Impact_Wood, Impact_Flesh – Treffer mit dem Item auf der jeweiligen Oberfläche.
- Whoosh – Schwunggeräusch in Angriffsanimationen.
- Shoot – Schussanimation.
- DryShoot – Schussanimation ohne Munition.

Handle-Kennungen (V4 S. 62–63), fest in BP_ItemsLibrary verdrahtet; neue Handles brauchen neue Library-Funktionen:
- Building – Verweis auf das Bau-Objekt in der Bau-Tabelle (zusammen mit Tag Building).
- BuildingList – Verweis auf eine Bau-Liste fürs Baumenü (zusammen mit Tag Building.BuildingPlan).
- Usable – Verweis auf einen Eintrag in DT_UsableItems für erweiterte Usable-Logik (eigene Klasse, Meshes, Partikel, Animationsübergänge; Beispiele Bogen, Sturmgewehr, Fackel); übersteuert das Standard-Usable-Item.
- Ability – Verweis auf Fähigkeits-Daten des erweiterten Fähigkeitssystems; übersteuert UseAbilityClass und erlaubt, Attribute und Effekte zu konfigurieren.

Für Ash:
- Die Kennung „Jess“ ist figurgebunden. Ausrüstungs-Skeletal-Meshes für den MetaHuman mit eigenem Skelett brauchen eine eigene Kennung (oder eine Umwidmung) in SkeletalMeshes plus die passende Abfrage im Ausrüstungs-Code.
- Drop_Splash ist der vorhandene Haken für Items, die in Gewässer fallen; Ashs Wasser-System kann ihn mitbenutzen.

---

### 3.2.6 Welt-Items: BP_Item (V4 S. 64–66)

BP_Item ist die Klasse für Gegenstände im Level; dieselbe Klasse entsteht beim Fallenlassen aus einem Slot. Sie implementiert BPI_InteractionObject, damit BP_InteractionComponent sie ansprechen kann, und ist repliziert. Aus dem Inventar geworfene Items löschen sich nach einer Frist per Timer selbst. Beim Aufprall auf Boden oder Wasser spielt der Actor den in der Tabelle hinterlegten Sound.

Variablen:
- ItemHandle – Zeilen-ID des zu spawnenden Items.
- Amount – Spawn-Menge.
- Charges – Spawn-Ladungen.
- Durability – Spawn-Haltbarkeit.
- Decay – verbleibende Verfallszeit beim Spawn.
- SimulatePhysics – ob Physik simuliert wird.
- CanDecay – ob das Item in der Welt verfällt.
- InfinityItem – bleibt beim Aufheben in der Welt liegen (unendliche Quelle).
- DecayTickTime – Intervall des Verfalls-Timers.
- DestroyTime – Frist bis zur Selbstlöschung nach dem Fallenlassen.
- InWater – Item liegt im Wasser.
- ItemData – aus den Spawn-Werten zusammengesetztes STR_ItemData.
- SaveID – Kennung fürs Speichersystem.

Für Ash:
- InfinityItem eignet sich für Test- und Tutorial-Aufsteller, etwa auf dem Teststand L_AshTests.
- Ashs Regel „bekannter Bauplan bleibt liegen“ ist etwas anderes als InfinityItem (das bleibt immer liegen); die Unterscheidung gehört in die Benutzen-Logik, nicht in den Actor.

---

### 3.2.7 Usable Items (V4 S. 67–68)

Usable Items sind Waffen und Werkzeuge in der Hand der Figur. Im Standardfall ist das nur ein Static oder Skeletal Mesh, das ausschließlich am Socket socket_weapon_r des Figur-Skeletts hängt. Erweiterte Usable Items werden in DT_UsableItems definiert und über den Handle „Usable“ dem Item zugeordnet. Spalten:

- UsableItemClass – Blueprint-Klasse des Usable Items; eigene Klassen leiten von BP_UsableItem_Base ab und ergänzen Partikel, Audio oder eigene Logik.
- EquipmentStance – Haltung der Figur beim Führen des Items.
- SocketName – Socket am Figur-Skelett, an den das Item gehängt wird.
- StaticMesh – Static Mesh des Usable Items.
- SkeletalMesh – Skeletal Mesh des Usable Items.

Beispiel in der Doku: eine Fackel mit Partikel- und Audio-Komponente und eigener Logik, die die Lichtstärke über die Zeit verändert. Soll ein Usable Item Animationen synchron mit der Figur abspielen, muss es Funktionen aus BPI_UsableItem implementieren.

Für Ash:
- socket_weapon_r und die Spalte SocketName setzen gleichnamige Sockets am MetaHuman-Skelett voraus; beim Retargeting/Setup der Figur prüfen.
- Die Fackel ist ein fertiges Beispiel für ein Usable Item mit zeitabhängiger Logik und wäre ein Startpunkt für eine Wärmequelle in der Hand im Kälte-System.

---

### 3.2.8 BP_ContainerComponent (V4 S. 69–71)

Zweck: hält den Inhalt eines Containers (Items in Slots plus ein getrenntes Rohstoff-Array), bietet Funktionen zum Hinzufügen und Entfernen von Items und Rohstoffen, zum Prüfen, ob benötigte Mengen vorhanden sind, und zur Berechnung des Gesamtgewichts. Ändert sich ein Slot, schickt die Komponente eine Aktualisierung an die UI aller Spieler, die den Container gerade offen haben. Repliziert, Initialisierung auf dem Server.

Variablen:
- Slots – Slot-Anzahl; bei der Spielfigur wird der Wert vom Inventar-Slot-Attribut der Attribut-Komponente überschrieben.
- DecayFactor – Verfallsgeschwindigkeit im Container.
- DecayTickTime – Intervall des Verfalls-Timers.
- StoreResourcesAsItems – Rohstoffe landen in Slots statt im Resources-Array.
- RestrictionQuery – Tag-Query, welche Items erlaubt sind.
- RestrictionEnabledItems – Positivliste; nur diese Items dürfen hinein.
- RestrictionDisabledItems – Negativliste.
- Items – Slot-Inhalte (STR_ItemData-Array).
- Resources – Rohstoff-Array.
- ActivePlayers – Spieler, die den Container gerade benutzen.
- DropPrimitiveComponent – Komponente, deren Position als Abwurfpunkt dient.
- DropLocation – alternative Abwurfposition.
- DropLocationOverridden – ob DropLocation statt der Komponente verwendet wird.
- DecaySlots – Slots, auf die der Verfalls-Timer wirkt.
- Weight – Gesamtgewicht.
- SaveID – Kennung fürs Speichersystem.
- ChangedSlots – Liste der geänderten Slots für den UI-Abgleich.

Event Dispatcher:
- OnOpened – erster Spieler öffnet.
- OnClosed – letzter Spieler schließt.
- OnSlotItemChanged – Slot-Inhalt geändert.
- OnWeightChanged – Gesamtgewicht geändert.
- OnItemAdded – Item hinzugefügt.

Für Ash:
- RestrictionQuery/RestrictionEnabledItems sind der vorgesehene Weg, Stations-Container einzuschränken (Schmelzofen nimmt nur Erz und Brennstoff); kein eigener Filtercode nötig.
- DecayFactor pro Container ergibt Kühlkisten oder Keller ohne neue Logik.
- Ashs Werkbank-Reparatur arbeitet auf dem Werkbank-Container; OnSlotItemChanged ist der Punkt, an dem die UI danach aktualisiert wird.

---

### 3.2.9 BP_EquipmentComponent (V4 S. 72)

Kindklasse von BP_ContainerComponent; speichert die angelegten Ausrüstungsteile. Repliziert, Server-Initialisierung.

Event Dispatcher:
- OnEquipmentChanged – Inhalt eines Ausrüstungs-Slots geändert.

Für Ash:
- Alle Container-Regeln (Restriktionen, Gewicht, Save) gelten auch für die Ausrüstung. Nässe-/Kälte-Werte von Kleidung docken sinnvoll an OnEquipmentChanged an.

---

### 3.2.10 BP_HotbarComponent (V4 S. 73)

Kindklasse von BP_ContainerComponent; speichert die Schnellleiste und verwaltet den aktiven Slot. Repliziert, Server-Initialisierung.

Variablen:
- SelectedItemSlot – Index des aktiven Slots.

Event Dispatcher:
- OnSelectedItemChanged – Item im aktiven Slot wechselt (durch Slot-Wechsel oder Inhaltsänderung).

Für Ash:
- Hotbar-Items sind reguläre Container-Slots; deshalb kann Ashs Reparatur „Inventar und Schnellleiste“ denselben Code für beide Komponenten nutzen.

---

### 3.2.11 BP_CraftingComponent (V4 S. 74–75)

Zweck: stellt Items nach Rezepten her und legt sie in den verknüpften Container. Rezepte werden in eine Warteschlange gestellt und der Reihe nach abgearbeitet; je nach Einstellung laufen mehrere parallel. Der Vorgang läuft von selbst, kann aber angehalten werden. Repliziert, Server-Initialisierung.

Variablen:
- Container – Container, aus dem Zutaten entnommen und in den Ergebnisse gelegt werden.
- CraftingTickTimerHandle – Timer-Kennung des Fortschritts-Timers.
- ActivePlayers – Spieler, die die Station offen haben.
- BlueprintsQueue – Warteschlange der Rezepte in Produktion.
- SaveID – Speicher-Kennung.
- CraftingListHandle – Zeilen-ID in DT_CraftingLists; bestimmt die verfügbaren Rezepte.
- CraftingEnabled – Crafting eingeschaltet.
- Autocrafting – Produktion startet selbsttätig, sobald für irgendein Rezept der Liste die Zutaten vorliegen.
- CraftingTickTime – Intervall des Fortschritts-Timers.
- MulticraftCount – Anzahl gleichzeitig produzierter Rezepte.
- CompleteEventBinds – wenn gesetzt, wird OnCraftingCompleted ausgelöst.

Event Dispatcher:
- OnCraftingStarted – Produktion eines Rezepts beginnt.
- OnCraftingEnded – Produktion eines Rezepts endet.
- OnOpened – erster Spieler öffnet die Station.
- OnClosed – letzter Spieler schließt.
- OnCraftingCompleted – Produktion eines Rezepts fertig (nur mit CompleteEventBinds).

Für Ash:
- Autocrafting ist der Schalter für automatisch arbeitende Stationen (Schmelzofen), kombiniert mit CraftingEnabled, das ein Generator über OnTurnedOn/OnTurnedOff setzen kann.
- Berufe, Qualitätsstufen und Bauplan-Freischaltung in Ash filtern zusätzlich zu CraftingListHandle; die Doku kennt nur die statische Liste pro Station.

---

### 3.2.12 BP_FuelGeneratorComponent (V4 S. 76–78)

Zweck: koppelt eine Produktion an Brennstoff im Container. Liegt Brennstoff vor, feuert ein Einschalt-Ereignis, das mit einer Crafting-Komponente verknüpft werden kann. Jede Brennstoffart hat eine eigene Brenndauer; ist danach kein Nachschub da, feuert das Ausschalt-Ereignis. Ein Timer erzeugt periodisch OnGenerationTick, ein zweiter OnWasteGenerationTick (Beispiel Lagerfeuer: Holzkohle als Nebenprodukt). Repliziert, Server-Initialisierung.

Variablen:
- Container – Container, aus dem Brennstoff entnommen wird.
- BurnCycleTimerHandle – Timer des Brennzyklus.
- CurrentFuelType – Brennstoffart des laufenden Zyklus.
- BurnGenerationTimerHandle – Timer der Erzeugungs-Ticks.
- WasteGenerationTimerHandle – Timer der Abfall-Ticks.
- IsTurnedOn – Generator läuft.
- SaveID – Speicher-Kennung.
- FuelTypes – zugelassene Brennstoffarten.
- FoliageCycleTime – Brenndauer Laub/Pflanzenfasern.
- WoodCycleTime – Brenndauer Holz.
- CoalCycleTime – Brenndauer Kohle.
- LiquidFuelCycleTime – Brenndauer Flüssigbrennstoff.
- GenerationTime – Intervall von OnGenerationTick.
- WasteGenerationTime – Intervall von OnWasteGenerationTick.

Event Dispatcher:
- OnTurnedOn – Brennvorgang startet.
- OnTurnedOff – Brennvorgang endet.
- OnGenerationTick – Erzeugungs-Tick.
- OnWasteGenerationTick – Abfall-Tick.

Für Ash:
- Der automatische Schmelzofen besteht aus vorhandenen Bausteinen: Container (Erz + Brennstoff) + FuelGenerator (OnTurnedOn → CraftingEnabled an, OnTurnedOff → aus) + Crafting mit Autocrafting.
- Es gibt vier feste Brennstoffklassen mit je einer Brenndauer; feinere Abstufungen brauchen eine Erweiterung von FuelTypes und der Zyklus-Zeiten.

---

### 3.2.13 BP_TradeComponent (V4 S. 79)

Zweck: Kauf und Verkauf über eine gewählte Handelsliste. Repliziert, Server-Initialisierung.

Variablen:
- TradeListHandle – Zeilen-ID in DT_TradeLists.
- TradeList – geladene Handelsliste.
- ItemsToSell – aktuelles Angebot des Händlers.

Für Ash:
- Handel ist im Slice kein Thema; Verkaufswerte hängen am Feld CostValue jedes Items (3.2.3).

---

### 3.2.14 Spieler-Interaktion mit Inventar und Ausrüstung (V4 S. 80–81)

Aufrufkette: Die Funktionen liegen im Interface BPI_Player, werden in BP_PlayerController implementiert, die eigentliche Logik steckt in BP_PlayerManagerComponent. Inventar öffnen mit [I] oder [Tab].

Bedienung im UI: Items mit gehaltener linker Maustaste ziehen; [Shift] nimmt den halben Stapel auf, [Ctrl] ein Stück; Ziehen auf freie Fläche außerhalb der Slots lässt das Item fallen. Ausrüstung wandert per Drag oder Rechtsklick in Ausrüstungs-Slots, benutzbare Items per Drag oder Rechtsklick in die Hotbar. Die Logik dieser Bedienung liegt in UI_ItemSlot und UI_EquipmentSlot.

Für Ash:
- Änderungen am Slot-Verhalten (Rechtsklick-Ziele, Stapelteilung) gehören in UI_ItemSlot/UI_EquipmentSlot, die Serverseite in BP_PlayerManagerComponent. Diese Dreiteilung Interface → Controller → ManagerComponent gilt für alle folgenden Unterkapitel.

---

### 3.2.15 Spieler-Interaktion mit anderen Containern (V4 S. 82)

Öffnen über OpenContainer_BPI aus BPI_Player, aufgerufen bei Interaktion mit einem Objekt, das einen Container-Component besitzt. Schließen mit [Tab]. [Take All] zieht alles ins Spieler-Inventar. Widgets: UI_LootContainer (Container-Logik), UI_HUD (Anzeige/Einbettung).

Für Ash:
- Jede neue Station mit Lagerfach braucht nur den Container-Component plus einen Aufruf von OpenContainer_BPI im Interaktions-Event.

---

### 3.2.16 Spieler-Interaktion mit der Crafting-Komponente (V4 S. 83–84)

Öffnen von Station samt Container über OpenCraftingPlace_BPI aus BPI_Player. Schließen mit [Tab]. Parameter OnlyCraftingQueue: wenn gesetzt, zeigt das UI nur die Warteschlange, ohne Rezeptliste und Rezeptdetails. [Craft] startet die Produktion im BP_CraftingComponent, sofern Zutaten vorhanden sind; das Kreuz-Symbol bricht ab. Steuerfunktionen wieder BPI_Player → BP_PlayerController → BP_PlayerManagerComponent.

Für Ash:
- OnlyCraftingQueue passt zum automatischen Schmelzofen: Der Spieler sieht nur, was gerade läuft, ohne Rezeptauswahl.
- Ashs Reparatur-Taste G im offenen Werkbankfenster sollte derselben Kette folgen (Interface → Controller → ManagerComponent) statt direkt aus dem Widget auf den Server zuzugreifen.

---

### 3.2.17 Spieler-Interaktion mit dem Generator (V4 S. 85)

Bedienung über das Widget UI_InteractionSwitcher mit Ein/Aus-Knöpfen; die Button-Events liegen im Widget-Blueprint. Öffnen über OpenInteractionSwitcher_BPI aus BPI_Player bei Interaktion mit einem Objekt, das einen Generator-Component besitzt. Steuerfunktionen: BPI_Player → BP_PlayerController → BP_PlayerManagerComponent. Beispiel in der Doku: Lagerfeuer.

Für Ash:
- Für einen vollautomatischen Schmelzofen muss geklärt werden, ob der Generator ohne Spielerklick startet; das Kapitel beschreibt nur den Weg über den Schalter. Im Blueprint prüfen, bevor der Schalter entfällt.

---

### 3.2.18 Spieler-Interaktion mit dem Handel (V4 S. 86)

Öffnen über TryStartTrade_BPI aus BPI_Player (Interaktion mit Objekt mit Trade-Component) oder aus Dialogen über TryStartTradeWithPlayer_BPI. Schließen mit [Tab]. [Sell] verkauft das gewählte Item zum Verkaufspreis, [Buy] kauft zum angezeigten Preis. Button-Events in UI_SelectedTradingItemInfo. Steuerfunktionen: BPI_Player → BP_PlayerController → BP_PlayerManagerComponent.

Für Ash:
- Nicht im Slice; merken, dass Handel auch aus dem Dialogsystem heraus gestartet werden kann.

---

### 3.2.19 Spieler-Interaktion mit der Hotbar (V4 S. 87–88)

Benutzbare Items landen per Drag oder Rechtsklick in der Hotbar. Der aktive Slot wird über die Tasten [1] bis [6] gewählt. Die Slot-Auswahl liegt im Inputs-Graph von BP_PlayerController, die Umschaltlogik in BP_PlayerManagerComponent. Je nach Item sind unterschiedliche Aktionen möglich: meist linke Maustaste, manche Items haben eine Zweitaktion (Waffe: Angriff und Block). Die Item-Interaktionen liegen ebenfalls im Inputs-Graph von BP_PlayerController; die Ausführung verteilt sich auf BP_PlayerManagerComponent und BP_PlayerCharacter.

Für Ash:
- Sechs Hotbar-Slots per Tastenbelegung; mehr Slots bedeuten neue Input-Actions im Inputs-Graph.
- Zweitaktionen laufen über denselben Input-Pfad; eigene Werkzeug-Zweitaktionen in Ash gehören dorthin und in BP_PlayerManagerComponent/BP_PlayerCharacter.

---

## Teil C – Bausystem und austauschbare Instanzen


Quelle: Textextraktion der Dokumentation „Easy Survival RPG v4.0“, Seiten 89 bis 137. Alles unten ist in eigenen Worten zusammengefasst; aus der Quelle übernommen sind nur Bezeichner (Klassen, Variablen, Funktionen, Tabellen, Structs, Interfaces, Tags). Die Extraktion enthält eingestreute Wasserzeichen-Buchstaben; Bezeichner sind hier so geschrieben, wie sie im Unreal-Projekt heißen (Ausnahme: in der Quelle steht „BuildingOffsetHeigh“ ohne t; die Schreibweise im Projekt ist zu prüfen).

Vorab zwei Lücken, die man kennen sollte:

- Eine Tabelle **DT_BuildingLists** wird in diesem Seitenbereich nicht beschrieben. Der Begriff „BuildingList“ taucht in V4 nur im Items-Kapitel auf (V4 S. 57: Bauliste als Eintrag in der Handles-Variable eines Items unter dem Namen BuildingList; V4 S. 62: BuildingList als Handle, das das Baumenü umschaltet) sowie hier als StartingBuildingList der Building Component.
- Eine Schritt-für-Schritt-Anleitung „neues Bauobjekt anlegen“ gibt es in V4 nicht. Unten in Abschnitt 3.3.7 steht eine aus den Einzelangaben abgeleitete Checkliste, klar als Ableitung gekennzeichnet.

---

### 3.3 Building System

#### 3.3.1 Beschreibung und Grundregeln (V4 S. 89–91)

**Zweck.** Spieler setzen Bauobjekte auf die Landschaft (oder auf Meshes, die als Landschaft gelten) und stapeln sie aufeinander, sofern die Teile zueinander passen.

**Beteiligte Klassen und Zuständigkeiten:**

- BP_BuildingComponent – steuert den Bauvorgang (Modi, Vorschau, Trace, Menü); die Doku nennt an einer Stelle auch „BP_BuildComponent“, gemeint ist derselbe Baustein.
- BP_Building_BaseObject – Mutterklasse aller Bauobjekte; enthält die Prüfungen, ob gebaut werden darf, und die Snap-Logik.
- BPI_Player – Interface, über das die Steuerbefehle fürs Bauen laufen; die Umsetzung sitzt in BP_PlayerController.
- BP_PlayerManagerComponent – prüft, ob der Spieler die Gegenstände für Bau, Reparatur und Aufwertung besitzt; zeigt außerdem das Baumenü an.
- UI_BuildingMenu – Widget mit der eigentlichen Menülogik.
- STR_BuildingObjectSettings – Struct mit den Daten eines Bauobjekts; alle Objekte liegen in DT_BuildingObjects.
- BPI_Ownership – Interface für Gebietsanspruch: Objekte, die anderen Spielern das Bauen verbieten sollen, implementieren es; wer dort nicht autorisiert ist, darf nicht bauen.

**Was als Landschaft zählt.** Jeder Actor mit Geometrie kann Bauuntergrund sein, wenn in seiner Kollision GenerateOverlapEvents aktiv ist und er den Actor-Tag `IsLandscape` trägt.

**Bauverbotszonen.** Jeder Actor mit einer normalen Trigger-Kollision und dem Tag `BlockBuildingZone` sperrt das Bauen in seinem Volumen; BP_BlockBuildingZone ist dafür fertig vorbereitet.

**Für Ash:**
- BPI_Ownership ist der von ESRPG vorgesehene Ansatzpunkt für die Flaggen-/Banner-Bedingung: Die Flagge wäre das Objekt, das das Interface implementiert und Fremden das Bauen verwehrt. Die umgekehrte Regel „ohne Flagge gar nichts außer Schlafmatte und Lagerfeuer“ gibt das Kapitel nicht her; sie muss zusätzlich in CheckBuildStatus bzw. in der Component eingebaut werden.
- Die Brushify-Landschaft (und alle Landschafts-Meshes, auf denen gebaut werden soll) braucht GenerateOverlapEvents plus den Tag `IsLandscape`. Bei World Partition sind Landscape-Proxies einzelne Actors; prüfen, dass der Tag überall ankommt, sonst ist dort nicht baubar.
- BP_BlockBuildingZone ist das Werkzeug, um Bauen in Schutzgebieten (z. B. um POIs) zu sperren.

#### 3.3.2 BP_Building_BaseObject (V4 S. 92–106)

##### 3.3.2.1/3.3.2.2 Zweck und Interfaces (V4 S. 92–93)

Mutterklasse jedes Bauobjekts. Sie bringt die Prüfung der Baubarkeit, die Landschaftsprüfung, die Stützprüfung und die Snap-Funktionen für modulare Teile mit. Implementierte Interfaces:

- BPI_Floor – Umgang mit dem Boden des Objekts (Stockwerkslogik).
- BPI_Durability – Haltbarkeit.
- BPI_SaveData – Speichern/Laden.
- BPI_DamageSystemActor – Anbindung ans erweiterte Schadenssystem.

##### 3.3.2.3 Variablen (V4 S. 94–96)

Kategorie **Spawn** (muss gesetzt werden, wenn das Objekt im Editor platziert wird):

- BuildingObjectHandle – Schlüssel, unter dem die Einstellungen aus der Tabelle geladen werden; leer = Standardwerte der Klasse.
- Built – markiert ein bereits fertig gebautes Objekt; bei im Editor platzierten Objekten auf true.

Kategorie **Settings / Base**:

- BuildingType – Objekttyp, den die Snap-Funktionen vergleichen.
- PlacedOnLandscape – true: darf auf Landschaft/Landschafts-Meshes stehen; false: nur an andere Objekte snappen.
- IsFloor – true: Objekt gilt als Boden, Bodenobjekte dürfen darauf stehen.
- RotateAngle – Schrittwinkel um die Z-Achse im Drehmodus; 0 = nicht drehbar.
- IgnoredBuildingTypes – Objekttypen, deren Überlappung bei der Baubarkeitsprüfung ignoriert wird.

Kategorie **Settings / Socket System**:

- SocketName – Kennung des Objekts im Sockel-System.
- SnapSettings – Liste, welche anderen Objekte an dieses andocken dürfen (siehe 3.3.2.8).

Kategorie **Settings / Sounds**: BuildSound, DestructSound, RepairSound, UpgradeSound, RotateSound – je der Klang für Bauen, Zerstören, Reparieren, Aufwerten, Drehen.

Kategorie **State**:

- BuildingObjectSettings – die geladenen Tabellendaten (Name, Beschreibung, Icon, Mesh usw.); eine Änderung löst OnRep_BuildingObjectHandle aus.
- Durability / MaxDurability – aktuelle und maximale Haltbarkeit.
- FloorNumber – Stockwerk, auf dem das Objekt steht.
- SocketTransforms – automatisch erzeugte Positionen der Sockel.
- SaveID – Kennung fürs Speichersystem.

Kategorie **Manual Build** (für Platzierung per Hand im Editor):

- ManualBuildTarget – Zielobjekt, an das im Editor gesnappt werden soll.
- ManualInputRotation – Eingangsdrehung, nach der sich die Position dabei richtet.

##### 3.3.2.4 Bauobjekt-Einstellungen = Spalten von DT_BuildingObjects (V4 S. 97–98)

Die Daten werden beim Initialisieren über BuildingObjectHandle aus DT_BuildingObjects geladen; ohne Handle gelten Klassen-Standardwerte. Andere Tabellen auf Basis von STR_BuildingObjectSettings funktionieren ebenso. Spalten:

- Handle – Zeilenschlüssel.
- Name – Anzeigename.
- Class – Blueprint-Klasse des Objekts.
- Icon – Menü-Symbol.
- Description – Beschreibungstext.
- StaticMesh – normales Modell.
- DestructibleMesh – Zerstörungsmodell.
- MaxDurability – maximale Haltbarkeit.
- CanBeDamaged – ob das Objekt Schaden nimmt und zerstörbar ist.
- UseMeshSockets – Sockel aus dem Mesh statt aus den Klassen-Komponenten nehmen.
- CorrectMeshTransform – Korrektur-Offset des Modells.
- BuildingRequirements – Schlüssel in die Anforderungstabelle für den Bau.
- UpgradeObject – Handle des Objekts, zu dem aufgewertet wird.
- UpgradeRequirements – Anforderungen fürs Aufwerten.
- RepairRequirements – Anforderungen fürs Reparieren.
- RepairFactor – Anteil der Maximalhaltbarkeit, der durch eine Reparatur wiederhergestellt wird.

##### 3.3.2.5 Funktionen (V4 S. 99–101)

Manuelles Platzieren im Editor:

- ManualSnapToTarget – an ManualBuildTarget andocken.
- ManualSnapAndRotateNext / ManualSnapAndRotatePrev – andocken und zur nächsten/vorigen Drehstufe wechseln.
- ManualRotate – an Ort und Stelle drehen.

Prüfungen während der Platzierung (überschreibbar in Kindklassen):

- CheckAndAttachToTarget – prüft und hängt das Objekt an den Ziel-Actor, wenn möglich.
- CheckBuildStatus – Gesamtprüfung; true = darf gebaut werden.
- CheckSnap – ob das Objekt an den Ziel-Actor snappen kann.
- GetSnapTransform – Welt-Transform des Snap-Punkts am Ziel.
- CheckBuildCollisions – true, wenn keine Baukollision überlappt wird.
- CheckActorCollisions – true, wenn weder Zielkomponente noch Bauverbotszone blockieren.
- SetStartBuildCollisionResponseToOverlap – stellt die Kollisionsantwort auf Overlap um.
- GetSnappedObjects – überlappende Bauobjekte.
- CheckSupport – true, wenn das Objekt gestützt ist.
- CheckClaim – true, wenn kein fremder Anspruch besteht bzw. der Spieler der Anspruchsinhaber ist.
- CheckOwnership – true, wenn der Spieler Eigentümer ist.
- SetFloorNumberByTargetActor – Stockwerk vom Ziel-Actor übernehmen.
- GetFloorWorldZ – Welt-Z des Bodens (für Bodenklassen überschreibbar).

Sockel:

- GetNearestTransform – nächstgelegene Transform zu einem Ort.
- GetSocketTransform – Sockel-Transform nach Name und Index.
- GetSocketTransforms – alle Sockel-Transforms zu einem Namen.
- GetNearestSocketTransform – nächster Sockel zu einem Ort.
- BuildingObjectInSocket – ob das Zielobjekt in einem der Sockel sitzt.
- CreateSocketTransforms / MakeSocketTransforms / MakeSocketTransformsPrimitive – erzeugen die Sockel-Daten (letztere aus einer Primitive-Komponente).
- AttachTargetActorToSocket – Ziel-Actor an einen Sockel hängen.
- GetAttachedActorBySocket – den an einem Sockel hängenden Actor liefern.
- DestroyBuildComponents – entfernt nach dem Bau alle Komponenten mit Tag `BuildComponent`.

Abschlüsse (laufen serverseitig):

- CompleteBuild – Bau für den Spieler abschließen.
- CheckRepair / CheckRepairRequirements / CompleteRepair – darf reparieren, hat die Mittel, Reparatur ausführen und Mittel abbuchen.
- CheckUpgrade / CheckUpgradeRequirements / CompleteUpgrade – analog fürs Aufwerten.
- CompleteRemove – Objekt entfernen; prüft dabei die Stützung der angedockten Objekte und entfernt sie bei Bedarf mit; optional mit Zerstörungseffekt.
- RemoveAttachedObjects – angehängte Objekte entfernen (Beispiel Tür im Türrahmen); in Kindklassen überschrieben.
- CompleteDestruction – Zerstörung prüfen und ausführen.
- CheckRotate / CompleteRotate – Drehen prüfen bzw. serverseitig ausführen.

##### 3.3.2.6 Baukollisionen (V4 S. 102–103)

Baukollisionen entscheiden, ob an der aktuellen Stelle Platz ist: Überlappt im Baumodus ein anderes Objekt eine davon, ist der Punkt gesperrt. Zulässig sind beliebige Kollisionsformen (Box, Kugel, Kapsel) in beliebiger Größe und Lage. Pflicht: Tag `BuildCollision` und das Kollisionspreset OverlapAllDynamic. (S. 103 ist in der Extraktion leer, vermutlich nur Bildmaterial.)

##### 3.3.2.7 Baukomponenten (V4 S. 104)

Komponenten, die nur im Baumodus gebraucht werden (Baukollisionen, Sockel-Scene-Components), bekommen den Tag `BuildComponent` und werden nach dem Platzieren automatisch gelöscht.

##### 3.3.2.8 Sockel-System (V4 S. 105–106)

Verbindet modulare Teile miteinander; konfiguriert über die Variablen der Kategorie Socket System in jedem Objekt:

- SocketName – Name des Objekts; am Zielobjekt wird die Komponente mit genau diesem Tag als Andockposition gewählt.
- SnapSettings – Array; jeder Eintrag nennt den Sockelnamen eines Objekts, das hier andocken darf.
- PrimitiveAmount – Anzahl Sockel, die aus dem Mesh übernommen werden; nur relevant, wenn UseMeshSockets in den Objekteinstellungen aktiv ist.

Einrichtung: Komponenten im Blueprint dorthin schieben, wo das andockende Objekt sitzen soll, und ihnen den passenden Tag (den SocketName des andockenden Objekts) geben. Zum Ausrichten hilft es, vorübergehend ein Static Mesh des andockenden Objekts an den Sockel zu stellen.

**Für Ash (3.3.2 gesamt):**
- Die Flaggen-Regel gehört in CheckBuildStatus (überschreibbar) bzw. in CheckClaim/CheckOwnership; die Ausnahme für Schlafmatte und Lagerfeuer lässt sich über ein Flag pro Klasse oder über BuildingType lösen.
- Realistische Mesh-Pakete statt ESRPG-Optik heißt für jedes Bauteil: StaticMesh und DestructibleMesh in DT_BuildingObjects tauschen und danach Baukollisionen, CheckSupport-Komponenten und Sockel-Positionen an die neuen Maße anpassen (CorrectMeshTransform hilft bei Versatz).
- Im Editor von Hand gesetzte Gebäude brauchen Built = true und ein gültiges BuildingObjectHandle.

#### 3.3.3 Bodenobjekt BP_Building_FloorObject (V4 S. 107)

Klasse für alles, was auf dem Boden oder der Landschaft steht (Werkbänke, Kisten, Lagerfeuer usw.); alle Bodenobjekte erben davon. Sie ergänzt die Bodenprüfung und passt das Snapping an Böden an.

Variablen:
- PlacedOnFloor – darf auf einem Boden (IsFloor-Objekt) stehen.
- GridOffset – Versatz im Rastermodus.

Funktionen:
- GetGridOffsets – liefert die Rasterversätze, falls nötig.
- CheckFloor – ob unter den getroffenen Actors ein Boden ist.
- CheckLandscape – ob unter den getroffenen Actors Landschaft ist.

Stützprüfung: beliebige Kollisionskomponenten (Box, Kugel, Kapsel) mit Preset OverlapAllDynamic und Tag `CheckSupport`. Beim Platzieren müssen **alle** diese Komponenten Landschaft oder ein Boden-Objekt überlappen.

**Für Ash:**
- Schlafmatte und Lagerfeuer sind Bodenobjekte dieser Klasse; die Flaggen-Ausnahme lässt sich hier gezielt pro Kindklasse umsetzen.
- Auf unebenem Brushify-Gelände hängt die Baubarkeit davon ab, wie groß und tief die CheckSupport-Kollisionen sitzen; bei neuen Meshes gegebenenfalls großzügiger auslegen.

#### 3.3.4 Wandobjekt BP_Building_WallObject (V4 S. 108)

Klasse für Objekte an Wänden (Fackelhalter, Regale usw.). Ergänzt CheckWall – ob unter den getroffenen Actors eine Wand ist – und passt das Snapping an Wände an. Stützprüfung wie beim Bodenobjekt (OverlapAllDynamic, Tag `CheckSupport`), nur müssen alle Komponenten ein Wand-Objekt überlappen.

**Für Ash:**
- Wandobjekte funktionieren nur an ESRPG-Wandklassen; bei neuen Wand-Meshes muss die Wandstärke zu den CheckSupport-Volumen der Wandobjekte passen.

#### 3.3.5 Building Component BP_BuildingComponent (V4 S. 109–118)

##### Zweck (V4 S. 109)

Steuert den gesamten Bauprozess: Umschalten zwischen Platzieren, Reparieren, Aufwerten, Entfernen, Zerstören und Drehen; funktioniert für Ego-, Dritte-Person- und Draufsicht; initialisiert sich selbst und erzeugt oder verbindet das Bau-Widget.

##### Variablen – Settings (V4 S. 109–110)

- ManualInit – true: keine Auto-Initialisierung, InitComponent muss selbst gerufen werden.
- TraceToMouseMode – true: Trace von der Kamera zur Mausposition; false: zur Bildschirmmitte.
- TraceDistance – Reichweite der Suche nach Zielpunkt/-objekt.
- MinTraceDistance / MaxTraceDistance – Grenzen, in denen TraceDistance dynamisch verändert werden darf.
- TopDownViewMode – Draufsicht ein.
- TopDownTraceDistance – Trace-Reichweite in der Draufsicht.
- NearSnappingMode – true: beim Andocken wird der kameranächste Sockel genommen; false: Sockel per Mausrad durchschalten.
- AutoStartBuildMode – nach erfolgreichem Platzieren sofort dasselbe Objekt erneut anbieten.
- GridMode – Rasterbau ein.
- GridModeForProps – Rasterbau auch für Bodenobjekte.
- MinBuildingOffsetZ / MaxBuildingOffsetZ – Grenzen für die Höhenverschiebung beim Platzieren.
- BuildingWidgetClass – Widget-Klasse, die bei der Initialisierung erzeugt oder gefunden und gebunden wird.
- StartingBuildingList – Bauliste, die beim Start ins Menü geladen wird; ohne Angabe nimmt das Widget seine eigene.
- DebugMode – Debug-Ausgaben ein.

##### Variablen – State (V4 S. 111)

- PlayerController – Controller des steuernden Spielers.
- IsLocalPlayer – kennzeichnet den lokalen Spieler; die Vorschau wird nur auf dessen Client aktualisiert.
- InputBuildingRotationZ – vom Spieler eingegebene Drehung.
- InputBuildingOffsetZ – vom Spieler eingegebener Z-Versatz.
- BuildingMode – aktueller Modus.
- BuildingObject – das gerade platzierte Vorschauobjekt.
- BuildTransform – aktuelle Zielposition.
- TargetActor – vom Trace getroffener Actor.
- TargetBuildingObject – getroffenes Bauobjekt.
- CanBeBuilt – ob an der aktuellen Position gebaut werden darf.
- DisplayedFloor – aktuell gezeigtes Stockwerk in der Draufsicht.
- LastBuildingObjectClass / LastBuildingObjectHandle – zuletzt gebautes Objekt, für AutoStartBuildMode.
- BuildingWidget – Referenz aufs Widget.
- DebugInformation – gesammelte Debug-Daten.

##### Variablen – Global Settings (V4 S. 112)

- DestructChunksLifeTime – Lebensdauer der Trümmerteile.
- GridFoundationOffset / GridFoundationOffsetZ – Rasterabstand für Fundamente (horizontal / Z).
- GridPropsOffset – Rasterabstand für Bodenobjekte.
- GridCorrectOffset – Korrekturversatz des Rasters zur Welt.
- BuildingRotationStep – Schrittweite für InputBuildingRotationZ; auch im Sockel-System benutzt.
- BuildingOffsetHeight (Quelle: „BuildingOffsetHeigh“) – Schrittweite für InputBuildingOffsetZ.
- FloorNumberLimit – höchstes erlaubtes Stockwerk; unter 1 = unbegrenzt.
- CanBuildMaterial / CannotBuildMaterial – Vorschaumaterial bei erlaubter bzw. gesperrter Platzierung.

(S. 113 ist in der Extraktion leer, vermutlich Bild; S. 117 enthält nur einen leeren Aufzählungspunkt.)

##### Funktionen (V4 S. 114–116)

Initialisierung und Einstellungen:
- InitComponent – Referenzen setzen; bei ManualInit selbst aufrufen.
- AutoInitComponent – automatische Initialisierung in BeginPlay, wenn ManualInit aus ist.
- CheckInitReferences – prüft Referenzen und wiederholt bei Bedarf.
- ChangeBuildingRotationZ – Drehung setzen (0–360).
- ChangeBuildingOffsetZ – Z-Versatz setzen (innerhalb Min/Max).
- ChangeMinBuildingOffsetZ / ChangeMaxBuildingOffsetZ – die Grenzen ändern.
- ChangeTraceDistance – Reichweite setzen (innerhalb Min/Max); ChangeMaxTraceDistance – Obergrenze ändern.
- ChangeDisplayedFloor – gezeigtes Stockwerk wechseln und höhere Stockwerke ausblenden.
- ChangeTopDownViewMode / ChangeGridMode / ChangeNearSnappingMode / ChangeBuildingMode / ChangeDebugMode – jeweiligen Modus umschalten.

Bauablauf:
- StartBuildObject – Bau eines Objekts per Handle starten und Baumodus aktivieren.
- TryStartBuildObject – serverseitig Anforderungen prüfen, dann Bau starten.
- CancelBuild – abbrechen und Modus zurücksetzen.
- TryBuild – Bau abschließen, falls erlaubt.
- FinishBuild – auf dem Server das echte Objekt spawnen.
- TryRemove / TryDestruct / TryRepair / TryUpgrade / TryRotate – jeweilige Aktion am Zielobjekt versuchen.
- TryQuickInteraction – je nach aktuellem Modus die passende Aktion ausführen.
- DestroyBuildingObject – Vorschauobjekt zerstören und Variable leeren.
- CheckBuildingRequirements / CompleteBuildingRequirements – Bauanforderungen prüfen bzw. abbuchen.
- SendBuildingMessage – Meldung an den Spieler.
- GetBuildingMode / GetBuildingStatus / GetInteractionStatus – Modus, Baustatus mit Referenzen, Interaktionsstatus abfragen.

Vorschau (lokaler Client):
- UpdateProcess – laufende Aktualisierung für den lokalen Spieler.
- GetTraceHitResult – Trace ausführen.
- UpdateTargetActor / SetTargetActor / SetTargetBuildingObject – Ziel-Actor und Ziel-Bauobjekt setzen.
- UpdateBuildingPosition – Position des Vorschauobjekts aktualisieren.
- GetFoundationTransform – korrekte Transform für Fundamente je nach Treffer und Modi.
- GetPropTransform – korrekte Transform für Bodenobjekte.
- GetCorrectHitLocation – Trefferpunkt inklusive Z-Versatz.
- GetCorrectBuildingRotation – Drehung passend zum Sichtmodus.
- SetBuildingObjectTransform – Transform setzen; true, wenn sie sich geändert hat.
- UpdateBuildStatus – Baubarkeit neu bewerten.
- SetCanBeBuilt – Status setzen und Material umschalten; SetBuildingObjectMaterials – Materialien setzen.
- CheckFloorNumber – Stockwerk setzen und gegen FloorNumberLimit prüfen.
- GetFloorIgnoringActors – Actors oberhalb eines Stockwerks (für die Draufsicht).
- UpdateFloorActorsVisibility / ResetFloorActorsVisibility – Stockwerke ausblenden bzw. wieder einblenden.
- PrintDebugInformation / GetDebugInformation – Debug-Ausgabe.

Widget:
- TryToCreateBuildingWidget – Widget erzeugen und in den Viewport legen.
- ShowBuildingMenu / HideBuildingMenu – Baumenü ein/aus.
- ShowMalletMenu / HideMalletMenu – Hammer-Menü (Reparieren/Aufwerten/Entfernen) ein/aus.
- UpdateBuildingList – Liste im Widget neu laden.
- SetBuildingWidget / ChangeBuildingWidget – Widget-Referenz setzen bzw. Widget-Klasse wechseln und neu erzeugen.

##### Event Dispatcher (V4 S. 118)

- OnBuildingModeChanged – Modus gewechselt (Client).
- OnBuildingMessageReceived – Baumeldung angekommen (Client).
- OnBuildingInteractionCompleted – irgendeine Bauinteraktion abgeschlossen (Server).
- OnBuildingCompleted / OnRemovingCompleted / OnDestructionCompleted / OnRepairingCompleted / OnUpgradingCompleted / OnRotationCompleted – jeweilige Aktion abgeschlossen (Server).
- OnTargetActorChanged / OnTargetBuildingObjectChanged – Ziel-Actor bzw. Ziel-Bauobjekt gewechselt (Client).

##### Platzierungsablauf, wie er sich aus den Funktionsbeschreibungen ergibt (Ableitung, keine eigene Darstellung in V4)

1. StartBuildObject mit Handle → TryStartBuildObject prüft serverseitig die Bauanforderungen → Vorschauobjekt (BuildingObject) entsteht, Baukollisionen werden per SetStartBuildCollisionResponseToOverlap auf Overlap gestellt.
2. Nur beim lokalen Spieler (IsLocalPlayer) läuft UpdateProcess: Trace (Bildschirmmitte oder Maus) → UpdateTargetActor → UpdateBuildingPosition wählt Fundament-Transform, Prop-Transform oder Snap-Transform über die Sockel (NearSnappingMode oder Mausrad) → Rotation und Z-Versatz aus den Input-Variablen.
3. UpdateBuildStatus ruft CheckBuildStatus des Objekts: Baukollisionen frei, keine Bauverbotszone, Landschaft/Boden/Wand vorhanden, Stützprüfung bestanden, Anspruch (CheckClaim) in Ordnung, Stockwerkslimit eingehalten → SetCanBeBuilt schaltet CanBuildMaterial/CannotBuildMaterial.
4. TryBuild → FinishBuild spawnt das echte Objekt auf dem Server → CompleteBuild, Anforderungen werden abgebucht, DestroyBuildComponents räumt Baukollisionen und Sockel auf → OnBuildingCompleted; bei AutoStartBuildMode geht es sofort mit demselben Objekt weiter.
5. Reparieren/Aufwerten/Entfernen/Zerstören/Drehen laufen über die Try*-Funktionen im jeweiligen Modus; Entfernen zieht über CompleteRemove ungestützte Nachbarn mit.

**Für Ash:**
- Ego-Sicht ist vorgesehen (Trace zur Bildschirmmitte, TraceToMouseMode aus); TraceDistance/Min/Max an die First-Person-Kamera anpassen.
- Für die Flaggen-Bedingung ist TryStartBuildObject (serverseitige Prüfung vor dem Start) die saubere Stelle, um ohne Flagge gar nicht erst in den Baumodus zu gehen; die Meldung kann über SendBuildingMessage laufen.
- OnBuildingCompleted und die weiteren Server-Dispatcher sind die Anknüpfpunkte für Quests, Berufe oder Statistik ohne Eingriff in die Klasse.

#### 3.3.6 Modulare Bauteile (V4 S. 119–133)

Alle Angaben stammen aus den Stichpunkten der Quelle. „Dockt an“ = dieses Teil kann sich an die genannten Teile hängen; „Ziel für“ = diese Teile dürfen sich an dieses Teil hängen; „Stütze für“ = dieses Teil zählt als Untergrund für Boden- bzw. Wandobjekte.

| Teil (Klasse) | Landschaft / Stütze | Dockt an | Ziel für | Seite |
|---|---|---|---|---|
| Fundament (BP_Building_Foundation) | auf Landschaft; Stütze für Bodenobjekte | alle Fundamente | alle Fundamente, Rampen, alle Wände, Zäune, Treppen, alle Dächer | 119 |
| Dreieck-Fundament (BP_Building_Foundation_Triangle) | auf Landschaft; Stütze für Bodenobjekte | alle Fundamente | alle Fundamente, alle Wände, Zäune, Rampen | 120 |
| Rampe (BP_Building_Ramp) | prüft Landschaftsstütze | alle Fundamente | – | 121 |
| Wand (BP_Building_Wall) | Stütze für Wandobjekte | alle Fundamente, alle Decken, Wände, Türrahmen, Fensterrahmen | alle Wände, alle Decken, Zäune, Dächer | 122 |
| Türrahmen (BP_Building_DoorFrame) | Stütze für Wandobjekte | wie Wand | wie Wand | 123 |
| Fensterrahmen (BP_Building_WindowFrame) | Stütze für Wandobjekte | wie Wand | wie Wand | 124 |
| Decke (BP_Building_Ceiling) | Stütze für Bodenobjekte | alle Decken, Wände, Türrahmen, Fensterrahmen | alle Decken, alle Wände, Zäune, alle Dächer, Treppen | 125 |
| Dreieck-Decke (BP_Building_Ceiling_Triangle) | Stütze für Bodenobjekte | wie Decke | alle Decken, alle Wände, Zäune | 126 |
| Treppe (BP_Building_Stairs) | – | Fundament, Decke | – | 127 |
| Zaun (BP_Building_Fence) | – | alle Fundamente, alle Decken, Wände, Türrahmen, Fensterrahmen | – | 128 |
| Dachwand links (BP_Building_RoofWall_Left) | Stütze für Wandobjekte | alle Fundamente, alle Decken, Wände, Türrahmen, Fensterrahmen | Dächer | 129 |
| Dachwand rechts (BP_Building_RoofWall_Right) | Stütze für Wandobjekte | wie Dachwand links | Dächer | 130 |
| Dach (BP_Building_Roof) | – | Fundamente, Decken, Wände, Türrahmen, Fensterrahmen, Dachwände | Dächer | 131 |
| Dachwand oben (BP_Building_RoofWall_Top) | Stütze für Wandobjekte | alle Fundamente, alle Decken, Wände, Türrahmen, Fensterrahmen | Dächer | 132 |
| Firstdach (BP_Building_Roof_Top) | – | Fundamente, Decken, Dachwände oben | Firstdächer | 133 |

Beobachtungen: Nur Fundamente stehen direkt auf der Landschaft; die Rampe prüft zusätzlich Landschaftsstütze. Wände, Tür- und Fensterrahmen sowie alle Dachwände sind untereinander austauschbar (gleiche Snap-Listen). Decken sind der Boden für Obergeschosse; Treppen hängen nur an Fundament und Decke.

**Für Ash:**
- Beim Tausch auf realistische Mesh-Pakete müssen die Bauteile dieselben Rastermaße (Fundamentbreite, Wandhöhe, Deckendicke) einhalten wie das ESRPG-Set, sonst stimmen die Sockel-Positionen in allen 15 Klassen nicht mehr; andernfalls GridFoundationOffset und alle Sockel-Komponenten neu setzen.
- Die Flagge als eigenes Bauobjekt passt am ehesten als Bodenobjekt (PlacedOnLandscape, kein Snap), nicht als modulares Teil.

#### 3.3.7 Neues Bauobjekt anlegen – abgeleitete Checkliste (keine eigene Anleitung in V4; Quellen: S. 94–108)

1. Klasse wählen und ableiten: modulare Teile direkt von BP_Building_BaseObject bzw. der passenden Teilklasse, Möbel/Stationen von BP_Building_FloorObject, Wandzubehör von BP_Building_WallObject.
2. Kategorie Settings/Base setzen: BuildingType, PlacedOnLandscape (bei Bodenobjekten zusätzlich PlacedOnFloor), IsFloor, RotateAngle, IgnoredBuildingTypes; Sounds eintragen.
3. Baukollisionen anlegen (Box/Kugel/Kapsel, Preset OverlapAllDynamic, Tags `BuildCollision` + `BuildComponent`).
4. Stützprüfung anlegen (Kollisionen mit Preset OverlapAllDynamic und Tag `CheckSupport`, ebenfalls `BuildComponent`); daran denken, dass **alle** davon den Untergrund treffen müssen.
5. Falls andockbar: SocketName und SnapSettings setzen, Sockel-Komponenten platzieren und mit dem Namen des jeweils andockenden Objekts taggen (oder UseMeshSockets + PrimitiveAmount nutzen).
6. Zeile in DT_BuildingObjects anlegen (Handle, Name, Class, Icon, Description, StaticMesh, DestructibleMesh, MaxDurability, CanBeDamaged, UseMeshSockets, CorrectMeshTransform, BuildingRequirements, UpgradeObject, UpgradeRequirements, RepairRequirements, RepairFactor).
7. Objekt in die Bauliste aufnehmen, die das Menü lädt (StartingBuildingList bzw. die Liste des Baumenü-Items; siehe Hinweis oben zu DT_BuildingLists).
8. Bei Platzierung im Editor: Built = true, BuildingObjectHandle setzen; für Editor-Snapping ManualBuildTarget und ManualInputRotation nutzen.

---

### 3.4 Replaceable Instance System

#### 3.4.1 Beschreibung (V4 S. 134)

**Zweck.** Tausende interaktive Objekte (Bäume, physikalisch reagierende Farne, abbaubare Ressourcen) werden mit dem Foliage-Werkzeug als Instanzen gesetzt und im Spiel erst bei Bedarf durch echte Actors ersetzt. So bleibt die Welt leistungsfähig.

**Bausteine:**

- BP_InstancedComponent_Base – allgemeine Logik „Instanz raus, Actor rein“; pro Objekttyp eine Kindklasse mit eigenen Einstellungen.
- BP_FoliageCheckerComponent – sucht die zu ersetzenden Instanzen; sitzt im Spieler-Charakter.
- Eigene Kollisionstypen: `StaticFoliage` für Meshes, die ersetzt werden sollen (muss `FoliageChecker` blocken); `FoliageChecker` ausschließlich für den Actor BP_FoliageChecker; `DynamicFoliage` für physikalische Farne.

**Wichtige Einschränkung.** Bäume sollen vom Checker-Actor nicht erfasst werden; sie werden erst ersetzt, wenn eine Schadensfunktion sie trifft (Axt-Schlag). Der Nähe-Tausch ist für Farne und Sammelressourcen gedacht.

#### 3.4.2 BP_FoliageCheckerComponent (V4 S. 135)

Erzeugt einen Actor mit Kugel-Kollision und zieht ihn per Tick auf die Position der Spielfigur. Trifft die Kugel auf eine Instanz mit passender Kollision, feuert OnHitStaticFoliage, das die Interact-Funktion von BP_InstancedComponent_Base aufruft und die Instanz gegen den Actor tauscht.

- Gehört in die Spieler-Charakterklasse.
- Nicht repliziert (läuft lokal auf dem jeweiligen Rechner).
- SphereRadius – Radius, in dem getauscht wird.
- Die Instanz-Meshes brauchen eine Kollision, auf die der Checker treffen kann; notfalls im Mesh selbst Kollision anlegen oder einstellen.

#### 3.4.3 BP_InstancedComponent_Base (V4 S. 136)

- Interact – entfernt die Instanz und ruft Spawn.
- Spawn – muss in jeder Kindklasse überschrieben werden (die Quelle zeigt das Beispiel für Farne).
- OnlyServerSpawn – auf true, wenn der ersetzende Actor repliziert wird; dann spawnt nur der Server.
- Implementiert BPI_SaveData, damit der Tausch mit dem Speichersystem zusammenspielt.

#### 3.4.4 Einrichtung eines neuen Instanz-Typs (V4 S. 137)

1. Den Actor bauen, der die Instanz ersetzen soll.
2. Kindklasse von BP_InstancedComponent_Base anlegen, Spawn überschreiben, bei repliziertem Actor OnlyServerSpawn einschalten.
3. Einen Foliage Type anlegen, ihm diese Komponente zuweisen und als Kollisionstyp `StaticFoliage` wählen.

**Für Ash (3.4 gesamt):**
- „Alle Bäume fällbar“ passt zum vorgesehenen Weg: Foliage-Typen FT_AshTree_* mit Kollision `StaticFoliage`, je eine Kindklasse von BP_InstancedComponent_Base, deren Spawn den passenden BP_AshTree_* erzeugt; Tausch erst beim Treffer, nicht in Spielernähe. Dekorbäume ohne diese Kette widersprechen der Regel.
- Koop: Bäume sind replizierte Actors, also OnlyServerSpawn = true in jeder Baum-Kindklasse; der Checker selbst ist nicht repliziert und sitzt pro Spieler im Charakter.
- Das V4-Kapitel sagt nichts zu World Partition oder zum Streaming von Foliage-Zellen; außerdem sind BP_FoliageHideComponent und BP_FoliageManagerComponent erst in V5 beschrieben. Für die Brushify-Karte mit World Partition daher die V5-Doku zu 3.4 heranziehen, bevor Foliage-Typen massenhaft angelegt werden.

---

## Teil D – Dialoge, Quests, Speichern & Laden, Attribute, Schaden, Fähigkeiten, Fußschritte, Schwimmen


Zusammenfassung in eigenen Worten aus der Textextraktion der Easy-Survival-RPG-Doku Version 4.0. Übernommen werden nur Bezeichner (Klassen, Structs, Tabellen, Variablen, Funktionen, Interfaces, Tags), so wie sie im Unreal-Projekt heißen. Seitenangaben beziehen sich auf die gedruckte V4-Seitenzahl. Die V5-Doku ist in diesen Kapiteln weitgehend deckungsgleich; Abweichungen sind bei „Für Ash" vermerkt, soweit bekannt.

---

### 3.5 Dialogsystem (V4 S. 138–146)

#### 3.5.1 Überblick (V4 S. 138–139)

Zweck: Gespräche zwischen Spieler und NPC über einzelne Gesprächszeilen („Replies"). Darüber laufen Hinweise, Story-Fortschritt, Handel usw.

Bausteine:
- BP_Dialogue_Base – Basisklasse; pro NPC wird eine abgeleitete Klasse angelegt, in der die Bedingungen und Ereignisse dieses Gesprächs stehen.
- STR_Dialogue / DT_Dialogues – ein Datensatz pro Gespräch.
- STR_DialogueReply / DT_DialogueReplies – ein Datensatz pro Gesprächszeile.
- BPI_InteractionObject – muss der NPC implementieren, damit man ihn überhaupt ansprechen kann.
- BPI_Character – liefert die Funktionen zum Starten, Beenden und Abspielen von Zeilen; im Basischarakter bereits vorhanden.
- BPI_Player → BP_PlayerController → BP_PlayerManagerComponent – Steuerung des Gesprächs auf Spielerseite; die eigentliche Logik sitzt in der Manager-Komponente.
- UI_Dialogue, UI_DialogueReply – Oberfläche für Gespräch und einzelne Zeile.

Startbedingung: Der NPC ist interagierbar und seine Dialog-ID existiert als Zeile in DT_Dialogues.

#### 3.5.2 STR_Dialogue (V4 S. 140–141)

- DialogueClass – welche Dialog-Actor-Klasse beim Start gespawnt wird.
- GameQuery – Gameplay-Tag-Abfrage gegen die Spiel-Tags, muss erfüllt sein.
- PlayerQuery – Gameplay-Tag-Abfrage gegen die Spieler-Tags, muss erfüllt sein.
- FirstReplies – Liste von Handles aus DT_DialogueReplies, aus denen die Einstiegszeile gewählt wird.

Falle: Auch ohne inhaltliche Voraussetzung dürfen GameQuery und PlayerQuery nicht leer bleiben; sie müssen auf die in der Doku per Bild gezeigte „immer erfüllt"-Form gestellt werden, sonst startet das Gespräch nie.

#### 3.5.3 STR_DialogueReply (V4 S. 142)

- ReplyHandle – Zeilen-ID in DT_DialogueReplies.
- IsPlayer – Zeile ist eine Auswahlmöglichkeit des Spielers (statt NPC-Text).
- SpeakerName – Sprechername überschreiben.
- SpeakerText – laut Doku ebenfalls „Icon überschreiben" (offensichtlicher Kopierfehler; gemeint ist der gesprochene Text).
- SpeakerIcon – Sprecherbild überschreiben.
- ReplyHeader – Kurzfassung der Zeile im Auswahlmodus.
- NextReplies – Handles der möglichen Folgezeilen.
- ConditionsID – Schlüssel, unter dem CheckConditions die Sichtbarkeit prüft.
- EventID – Schlüssel, unter dem DoDialogueEvent beim Abspielen feuert.
- ReplySound – Sound-Asset zur Zeile.
- ReplyWave – lokalisierte Variante (Dialogue Wave).

#### 3.5.4 BP_Dialogue_Base (V4 S. 143)

Enthält die Ablauflogik: Wahl der nächsten Zeile, Reihenfolge, Bedingungsprüfung, Ereignisse. Für ein eigenes Gespräch leitet man ab und trägt die Klasse in DialogueClass der DT_Dialogues-Zeile ein. Zwei überschreibbare Funktionen:
- CheckConditions – bekommt die ConditionsID der Zeile und entscheidet, ob sie angezeigt wird.
- DoDialogueEvent – bekommt die EventID und führt den dazugehörigen Effekt aus.

#### 3.5.5 Bedingungen für Zeilen (V4 S. 144)

Bedingungen werden pro NPC-Klasse in der überschriebenen CheckConditions gegen die ConditionsID gematcht (typisch per Switch). Wichtig: Wenn kein Zweig passt oder die ID leer ist, muss die Funktion true liefern, sonst verschwinden ungefilterte Zeilen. Typische Prüfungen: Spieler-Tags, Ressourcen/Items im Besitz, Charakterlevel.

#### 3.5.6 Ereignisse bei Zeilen (V4 S. 145)

DoDialogueEvent wird beim Abspielen einer Zeile mit deren EventID aufgerufen; die Zweige werden pro NPC-Klasse angelegt. Verwendungen laut Doku: Tags oder Ressourcen an den Spieler geben, Crafting-Baupläne freischalten, Journal-Einträge/Quests anstoßen.

#### 3.5.7 Dialogschema (V4 S. 146)

Empfehlung, pro Gesprächsbaum ein Flussdiagramm zu zeichnen (Zeilen, Bedingungen, Ereignisse). Beispiel in der Doku: NPC Fred für die Questkette „Rat Race".

**Für Ash:**
- DoDialogueEvent ist der von ESRPG vorgesehene Weg, über NPCs dauerhaft Rezepte zu lehren – passt zu Berufslehrern; die Bedingungen über PlayerQuery/CheckConditions lassen sich auf Berufsstufen-Tags stützen.
- GameQuery/PlayerQuery dürfen nie leer bleiben (Startfalle), sobald eigene Gespräche angelegt werden.

---

### 3.6 Questsystem (V4 S. 147–155)

#### 3.6.1 Überblick (V4 S. 147–148)

Zweck: Aufgaben stellen, Fortschritt verfolgen, Journal führen, aktive Aufgaben auf dem HUD zeigen.
- BP_Quest_Base – Basisklasse jeder Quest; eine Quest besteht aus Stufen (Stages), jede Stufe aus einem oder mehreren Tasks.
- BP_QuestTaskComponent_Base – Basisklasse der Tasks; die mitgelieferten Tasks und eigene leiten davon ab.
- BPI_Player → BP_PlayerController → BP_PlayerManagerComponent – Quests und Journal-Einträge hinzufügen, aktive Quests verwalten.
- STR_JournalNote / DT_JournalNotes – Journal-Einträge.
- UI_ActiveQuests, UI_Journal, UI_JournalNote – Oberfläche.

S. 148 enthält nur ein Bild.

#### 3.6.2 BP_Quest_Base (V4 S. 149–151)

Variablen:
- QuestID – Kennung der Quest.
- DefaultQuestStage – Name der Startstufe; wird beim Questbeginn automatisch betreten.
- StartQuestTags – Tags, die der Spieler beim Start erhält.
- CompleteQuestTags – Tags beim Abschluss.
- FailQuestTags – Tags beim Scheitern.

Funktionen, die man je Quest anpasst:
- StartQuestStage – wechselt in die genannte Stufe und ruft InitQuestStage; hier können Journal-Texte, Tags, Items usw. zu Stufenbeginn vergeben werden.
- InitQuestStage – aktiviert die Tasks der Stufe.
- CompleteQuestStage – wird automatisch ausgelöst, wenn alle aktiven Tasks erledigt sind oder ein Haupt-Task abgeschlossen wurde; hier Belohnungen oder Folgestufe setzen.

Tasks werden als Komponenten im Components-Panel der Quest angelegt und in InitQuestStage initialisiert. Start einer Quest im Spiel: StartQuest_BPI aus BPI_Player am Zielspieler aufrufen; die Quest wird erzeugt und in die aktiven Quests eingetragen.

#### 3.6.3 BP_QuestTaskComponent_Base (V4 S. 152–153)

Variablen:
- FinishOnce – Task kann nur einmal abgeschlossen werden.
- MainTask – Haupt-Task; sein Abschluss beendet die Stufe sofort.
- FailWhenFinished – Abschluss dieses Tasks lässt die Quest scheitern.

Mitgelieferte Tasks:
- BP_QuestTaskComponent_PlayerTags – Spieler besitzt oder erhält bestimmte Tags.
- BP_QuestTaskComponent_GameTags – Spielwelt besitzt oder erhält bestimmte Tags.
- BP_QuestTaskComponent_ItemRequired – ein Item liegt in den Behältern des Spielers oder kommt dazu.
- BP_QuestTaskComponent_ConsumeItem – Item n-mal benutzt.
- BP_QuestTaskComponent_CutTree – n Bäume gefällt.
- BP_QuestTaskComponent_DestructMine – n Erzadern abgebaut.
- BP_QuestTaskComponent_KillCharacter – n NPCs getötet.
- BP_QuestTaskComponent_Building – n Bauteile fertiggestellt.
- BP_QuestTaskComponent_Crafting – n Items nach einem bestimmten Crafting-Bauplan hergestellt.
- BP_QuestTaskComponent_TimeRemaining – nach Ablauf einer Zeitspanne erledigt.

Ablaufregel: Vor dem Initialisieren der Tasks einer Stufe ClearTask aufrufen, damit die vorherige Task-Liste geleert wird. Tasks können alternativ erst zur Laufzeit per AddComponent erzeugt und konfiguriert werden.

#### 3.6.4 Journal-Einträge (V4 S. 154–155)

STR_JournalNote:
- NoteID – Kennung des Eintrags.
- NoteType – Eintragstyp.
- Name – Titel.
- Text – Inhalt.
- QuestProgressText – aktueller Fortschrittstext der Quest.
- QuestIsTracked – Eintrag wird im Fenster der aktiven Quests verfolgt.

Funktionen (BPI_Player, implementiert im BP_PlayerController):
- AddJournalNote_BPI – Eintrag mit NoteID anlegen; existiert die ID schon, wird der neue Text an den vorhandenen angehängt.
- AddJournalNoteText_BPI – Text an bestehenden Eintrag anhängen.
- RemoveJournalNote_BPI – Eintrag löschen.

Kopplung Journal ↔ Quest: NoteID des Eintrags muss gleich der QuestID der Questklasse sein.

**Für Ash:**
- BP_QuestTaskComponent_Crafting zählt Herstellungen nach Bauplan und ist damit der passende Baustein für Berufs-Einstiegsquests (die Komponente ist in Ash bereits angefasst, siehe Git-Status).
- Journal-Einträge und aktive Quests werden über STR_SaveData_Player (JournalNotes, ActiveQuests) mitgespeichert, siehe 3.7.2.

---

### 3.7 Save & Load System (V4 S. 156–176)

#### 3.7.1 Überblick (V4 S. 156)

Das Speichersystem ist über viele Klassen verteilt. Bausteine:
- BP_GameSave_Settings – Spieleinstellungen und die Liste der Spielstände.
- BP_GameSave_Session – ein konkreter Spielstand (Session).
- STR_SaveData_Player – Spielerdaten.
- STR_SaveData_Level – Leveldaten.
- BPI_SaveData – Interface, das jeder speicherbare Actor und jede speicherbare Komponente implementiert; pro Objekttyp gibt es ein eigenes Speicher-Struct.
- BP_GameInstance – enthält die eigentliche Speicher- und Ladelogik in den Funktionskategorien Save und Load.

#### 3.7.2 STR_SaveData_Player (V4 S. 157–158)

Alle Felder des Spieler-Spielstands:
- PlayerName – Spielername.
- HairTypeIndex – Index der Frisur.
- HairColorIndex – Index der Haarfarbe.
- PantsColorIndex – Index der Hosenfarbe.
- SkinColorIndex – Index der Hautfarbe.
- Level – Charakterlevel.
- Experience – Erfahrungspunkte.
- AvailableSkillPoints – noch nicht vergebene Fähigkeitspunkte.
- Attributes – Attributliste des Spielers.
- Health – aktuelle Gesundheit.
- Energy – aktuelle Energie/Ausdauer.
- Hunger – Hungerwert.
- Thirst – Durstwert.
- InventoryItems – Inventarinhalt.
- EquipmentItems – angelegte Ausrüstung.
- HotbarItems – Schnellleiste.
- JournalNotes – Journal-Einträge.
- PlayerTags – Gameplay-Tags des Spielers.
- AdditionalBlueprints – zusätzlich erlernte Crafting-Baupläne.
- IsAlive – lebt die Figur.
- Transform – Position/Rotation der Figur.
- Resources – Ressourcenzähler des Spielers.
- ActiveQuests – laufende Quests.

#### 3.7.3 STR_SaveData_Level (V4 S. 159–160)

- LevelName – Name des Levels.
- Actors – Grunddaten aller gespeicherten Actors.
- BuildingObjects – Bauteile.
- References – Beziehungen zwischen Objekten (Verweise untereinander).
- Items – im Level liegende Items.
- Locks – Schlösser.
- Ownerships – Besitzansprüche (Beispiel Totems).
- Collectables – eingesammelte Sammelobjekte.
- Trees – Bäume.
- Mines – Erzadern.
- ContainerComponents – Behälterkomponenten.
- CraftingComponents – Crafting-Komponenten.
- FuelGeneratorComponents – Brennstoffkomponenten.
- InstancedMeshComponents – Instanced-Mesh-Komponenten.

#### 3.7.4 BP_GameSave_Settings (V4 S. 161–162)

Erbt von SaveGame. Hält Einstellungen und die Slot-Listen; wird beim Spielstart aus BP_GameInstance geladen.

Variablen:
- HardwareBenchmarkUsed – optimale Grafikeinstellungen wurden schon einmal ermittelt.
- AutosaveMode – gewählter Autosave-Modus.
- ShowFloatingText – schwebende Texte im Spiel anzeigen.
- ShowCharacterState – Zustand der eigenen Figur im HUD.
- ShowEnemyCharacterStates – Zustand anderer Figuren.
- ShowMinimap – Minimap an/aus.
- ShowMarks – Markierungen an/aus.
- ShowBuildingDurability – Haltbarkeit von Bauteilen anzeigen.
- MasterVolume, MusicVolume, EffectsVolume, VoiceVolume – Lautstärken.
- SingleplayerGameSaveNames – Slot-Namen der Einzelspieler-Spielstände.
- MultiplayerGameSaveNames – Slot-Namen der Mehrspieler-Spielstände.
- GameSettingsSlot – Slot, in dem dieses Objekt selbst liegt.

Funktionen:
- SaveSettings – schreibt die Einstellungen in den Einstellungs-Slot.
- AddSingleplayerSave / RemoveSingleplayerSave – Slot in die Einzelspieler-Liste eintragen bzw. entfernen.
- AddMultiplayerSave / RemoveMultiplayerSave – dasselbe für die Mehrspieler-Liste.

#### 3.7.5 BP_GameSave_Session (V4 S. 163–164)

Erbt von SaveGame. Trägt die Daten einer Spielsitzung; BP_GameInstance nutzt sie zum Sichern und Laden von Level- und Spielerdaten. Implementiert BPI_GameSave – diese Interface-Funktionen dienen dem Austausch temporärer Daten während eines Speicher-/Ladevorgangs und werden von den speicherbaren Actors und Komponenten aufgerufen.

Variablen:
- SlotName – Slot des Spielstands.
- CurrentLevel – aktuelles Level.
- IsMultiplayer – Mehrspieler-Sitzung.
- HostPlayerData – STR_SaveData_Player des Hosts.
- ClientPlayersData – Spielerdaten der Clients.
- LevelsData – gespeicherte Level (STR_SaveData_Level je Level).
- GameTags – Spiel-Tags.
- DateTime – Zeitstempel.
- Temporäre Level-Daten – ein Satz Arbeitsvariablen (eine je Feld von STR_SaveData_Level), die während des Speicherns gefüllt und beim Laden ausgelesen werden.

Funktionen:
- InitGameSave – Grunddaten des Spielstands setzen.
- GetClientPlayerData – Daten eines bestimmten Spielers holen.
- SaveData – in den Slot schreiben.
- SaveCurrentLevelData – aus den temporären Variablen das Level-Struct bauen und ablegen.
- GetLevelData – Daten eines bestimmten Levels holen.
- ClearTemporaryLevelData – temporäre Variablen leeren.
- LoadTemporaryLevelData – Level-Struct in die temporären Variablen entpacken.
- UpdateClientData – Daten eines Spielers aktualisieren.
- UpdateClientsData – Daten mehrerer Spieler aktualisieren.

#### 3.7.6 BPI_SaveData (V4 S. 165–167)

Interface für alles, was im Level gespeichert wird. Sämtliche Funktionen müssen implementiert sein:
- InitSaveID_BPI – Objekt für das Speichersystem vorbereiten; als veraltet markiert.
- SetSaveID_BPI – Speicher-ID setzen.
- GetSaveID_BPI – Speicher-ID lesen.
- SaveData_BPI – Objektdaten in die temporären Daten der Session schieben. Beispiel Item im Level: nutzt STR_SaveData_Actor plus STR_SaveData_Item; Übergabe an die Session läuft über BPI_GameSave; nach dem Durchlauf aller Objekte entsteht daraus STR_SaveData_Level.
- LoadData_BPI – Objektdaten entgegennehmen und den Zustand daraus wiederherstellen.
- GetFormattedVariables_BPI – einfache Variablen in ein formatiertes Format bringen, ohne eigenes Struct anlegen zu müssen.
- DoesIgnoreSaveLoad_BPI – meldet, ob das Objekt vom Speichersystem ausgenommen ist.

#### 3.7.7 Einen eigenen Actor speicher- und ladbar machen (V4 S. 168–174)

Grundvoraussetzungen:
1. Der Actor implementiert BPI_SaveData.
2. Der Actor hat eine Integer-Variable SaveID.
3. GetSaveID_BPI und SetSaveID_BPI sind bei allen Objekten identisch (Getter/Setter auf SaveID).

Dann gibt es zwei Wege, die eigentlichen Daten unterzubringen:

**Weg 1 – formatierte Variablen (für einfache Typen: Bool, Integer, Float, String sowie Arrays davon)**
- Die Variablen in GetFormattedVariables_BPI zusammenstellen.
- SaveData_BPI schreibt immer die Actor-Grunddaten (STR_SaveData_Actor) und nimmt die formatierten Variablen mit; außerdem müssen hier speicherbare Komponenten des Actors mitgesichert werden.
- LoadData_BPI liest die formatierten Variablen zurück und setzt den Zustand.

Dringende Empfehlung der Doku: Wo immer möglich diesen Weg nehmen, denn jede neue Variable in den GameSave-Blueprints macht bestehende Spielstände kaputt.

**Weg 2 – eigenes Speicher-Struct (für komplexe Typen wie Structs)**
Beispiel in der Doku ist STR_SaveData_Lock. Schritte:
1. Das neue Struct als weiteres Feld in STR_SaveData_Level eintragen.
2. In BP_GameSave_Session eine passende temporäre Map/Array-Variable für das neue Struct anlegen.
3. Diese Variable in ClearTemporaryLevelData leeren (muss vor jedem Speichern und Laden sauber sein).
4. LoadTemporaryLevelData erweitern, damit das neue Feld aus STR_SaveData_Level in die temporäre Variable gefüllt wird.
5. In BPI_GameSave ein Setter/Getter-Paar für das neue Struct ergänzen.
6. Diese GetSaveData/SetSaveData-Funktionen in BP_GameSave_Session implementieren.
7. SaveData_BPI des Actors: Actor-Grunddaten sichern, dann das eigene Struct über den neuen Setter an die Session geben; speicherbare Komponenten nicht vergessen.
8. LoadData_BPI des Actors: eigenes Struct über den neuen Getter holen und anwenden.

#### 3.7.8 Level speichern und laden (V4 S. 175–176)

Einstiegspunkte liegen in BPI_GameInstance, implementiert in BP_GameInstance:
- SaveSingleplayerGame_BPI – Einzelspieler speichern.
- SaveMultiplayerGame_BPI – Mehrspieler speichern.
- Beide rufen SaveLevelData.
- ContinueGame_BPI, LoadGame_BPI – Spielstand laden.

SaveLevelData geht alle Objekte mit BPI_SaveData durch (sofern nicht per DoesIgnoreSaveLoad_BPI ausgenommen), lässt jedes seine Daten liefern, baut daraus STR_SaveData_Level und legt es in der aktuellen BP_GameSave_Session ab.

LoadLevelData entfernt zuerst alle Objekte mit BPI_SaveData aus der Welt und erzeugt sie anschließend neu aus dem gespeicherten STR_SaveData_Level. Konsequenz: Alles, was im Level steht und das Interface trägt, wird beim Laden gelöscht und ersetzt; Objekte, die das nicht sollen, müssen DoesIgnoreSaveLoad_BPI entsprechend beantworten.

**Für Ash:**
- Dauerhaft gelernte Rezepte haben in ESRPG bereits ein Feld: AdditionalBlueprints in STR_SaveData_Player. Berufsstufen gibt es dort nicht; vor einer Struct-Erweiterung prüfen, ob die vorhandenen generischen Felder (PlayerTags, Resources) tragen, weil die Doku vor neuen Variablen in den GameSave-Blueprints warnt (Alt-Spielstände werden ungültig).
- Qualitätsstufen auf Items müssen innerhalb der Item-Daten liegen, die in InventoryItems/EquipmentItems/HotbarItems (Spieler), Items (Level) und ContainerComponents transportiert werden – ein eigenes Qualitätsfeld auf Spielstand-Ebene gibt es nicht.
- Die vier Index-Felder HairTypeIndex/HairColorIndex/PantsColorIndex/SkinColorIndex sind auf die ESRPG-Figur zugeschnitten; für den MetaHuman-Spieler sind sie entweder bedeutungslos oder müssen umgedeutet werden.
- Für eigene Welt-Actors (z. B. Wasserstellen, Wetterzustand, Berufs-Stationen) gilt der Weg aus 3.7.7: einfache Werte über GetFormattedVariables_BPI, nur Structs über den Acht-Schritte-Weg.

---

### 3.8 Attributsystem (V4 S. 177–184)

#### 3.8.1 Überblick (V4 S. 177–178)

- BP_AttributesComponent – rechnet und liefert Attribute wie MaxHealth, MaxEnergy, Damage, Armor, Stärke, Geschick usw.
- Attribute sind Gameplay-Tags aus DT_GameplayTags_Attributes; neue Attribute, Skills, Perks entstehen durch neue Tag-Zeilen.
- STR_AttributeValue – Tag plus Wert.
- BP_GameLibrary – Rechenhelfer für Attributlisten.
- STR_AttributesSettings / DT_Attributes – erweiterte Einstellungen: Anzeige im UI und Abhängigkeiten zwischen Attributen. Zeilenname = Attribut-Tag. Beispiel aus der Doku: ein Punkt Intelligenz gibt 10 MaxMana und 0,25 ManaRegeneration.
- Nur Attribute, die im UI erscheinen oder andere beeinflussen, brauchen eine Zeile in DT_Attributes.

#### 3.8.2 BP_AttributesComponent (V4 S. 179–180)

Die Komponente hält mehrere Listen:
- Basisattribute (pro Charakter einstellbar),
- vom Spieler gewählte Attribute (Levelaufstieg),
- Attribute aus Ausrüstung,
- Attribute aus Status-Effekten,
- Attribute des in der Schnellleiste gewählten Items.

Ändert sich eine Liste, läuft CalculateAttributes, bildet die Gesamtwerte und feuert OnAttributesChanged. Abhängigkeiten:
- STR_AttributeDependence – beschreibt „Attribut A gibt pro Punkt x von Attribut B".
- Standardquelle der Abhängigkeiten ist DT_Attributes.
- AttributeDependencies – eigene Abhängigkeitsliste in der Komponente; wirkt nur, wenn UseCustomDependencies aktiviert ist.
- CalculateAttributeDependencies – wird in jedem CalculateAttributes-Durchlauf aufgerufen. Beispiel der Doku: Stärke erhöht Schaden und Tragfähigkeit.

#### 3.8.3 Charakterattribute (V4 S. 181)

Präfix EasyRPG.Attributes.Base; diese Attribute steuern direkt Charaktervariablen:
- MaxHealth – maximale Gesundheit.
- HealthRegeneration – Gesundheitsregeneration.
- MaxEnergy – maximale Energie.
- EnergyRegeneration – Energieregeneration.
- MaxMana – maximales Mana.
- ManaRegeneration – Manaregeneration.
- Damage – Gesamtschaden der Figur.
- Armor – allgemeine Schadensminderung.
- AttackRange – Trace-Reichweite in TraceDealDamage.

#### 3.8.4 Attribute des Fähigkeitssystems (V4 S. 182)

Präfix EasyRPG.Attributes.AbilitySystem; pro Fähigkeit in DT_Abilities gesetzt:
- Cost.* – Zustandsprüfung vor dem Einsatz; Beispiel Cost.Mana = 10 bricht ab, wenn weniger Mana vorhanden ist.
- Trace.Distance – Reichweite der Trace-Funktionen im Fähigkeits-Blueprint.
- Projectile.Damage – Schaden beim Treffer eines Projektils.
- Projectile.Radius – Radius des Sphere-Trace des Projektils.
- Projectile.Speed – Anfangsgeschwindigkeit des Projektils.

Erweiterung über DT_GameplayTags_Attributes_AbilitySystem.

#### 3.8.5 Attribute für Status-Effekte (V4 S. 183)

Präfix EasyRPG.Attributes.StatusEffect; pro Effekt in DT_StatusEffects gesetzt:
- Duration – Laufzeit des Effekts.
- TickInterval – Abstand der Ticks.
- Damage – Schadenswerte je Tick.
- Health, Energy, Mana, Hunger, Thirst, Oxygen – Werte, die der Effekt-Blueprint auf die jeweilige Charaktervariable anwendet.

Erweiterung über DT_GameplayTags_Attributes_StatusEffects.

#### 3.8.6 Attribute des Schadenssystems (V4 S. 184)

Präfix EasyRPG.Attributes.DamageSystem; jedes ist Bonus oder Widerstand für einen Schadenstyp:
- Damage.Overall, Damage.Melee, Damage.Ranged, Damage.Explosion, Damage.Fire – Schadensbonus je Typ (Overall = Standardtyp).
- Resistance.Overall, Resistance.Melee, Resistance.Ranged, Resistance.Explosion, Resistance.Fire – Widerstand je Typ.

Erweiterung über DT_GameplayTags_Attributes_DamageSystem.

**Für Ash:**
- Nässe und Kälte greifen am saubersten über die Status-Effekt-Attributliste in die Figur ein (z. B. EnergyRegeneration oder MaxEnergy drücken); der Rechenweg CalculateAttributes → OnAttributesChanged ist dafür bereits vorhanden.
- Ein Oxygen-Attribut für Status-Effekte existiert in V4 schon – Anknüpfpunkt für den Luftvorrat beim Tauchen.
- Kälte- oder Nässe-Widerstand durch Kleidung lässt sich als neue Resistance-Tags in DT_GameplayTags_Attributes_DamageSystem anlegen; Attribute aus Ausrüstung fließen automatisch in die Gesamtrechnung.

---

### 3.9 Erweitertes Schadenssystem (V4 S. 185–189)

#### 3.9.1 Überblick (V4 S. 185)

Mehrere Schadenstypen; der Schaden steigt mit den Bonus-Attributen des Verursachers und sinkt mit den Widerstands-Attributen des Ziels. Zusätzlich gibt es Treffer-Flags (kritischer Treffer, Animationsunterbrechung u. ä.). Voraussetzungen: Actors brauchen BP_DamageSystemComponent; wer Schaden nehmen kann, implementiert ApplyPointDamage_BPI aus BPI_DamageSystemActor.

#### 3.9.2 BP_DamageSystemComponent (V4 S. 186–187)

Im Settings-Bereich der Komponente werden pro Schadenstyp die Modifikator- und Widerstands-Attribute zugeordnet. Standardmäßig stammen die Werte aus der BP_AttributesComponent; sie können aber auch fest gesetzt werden. Jeder Typ bringt einige Standard-Attribute mit, die pro Actor ergänzt oder ersetzt werden dürfen. Die Attribut-Tags selbst sind die aus 3.8.6.

#### 3.9.3 Schaden anwenden (V4 S. 188–189)

- ApplyAdvancedPointDamage – Ersatz für das Engine-eigene ApplyPointDamage; Unterschied ist das Struct STR_DamageData (Schadenswert, Schadenstyp, Modifikatoren), das mitgegeben wird. Das Struct kann auch von Hand gebaut werden; die Zusatzmodifikatoren sind frei verwendbar.
- CalculatePossibleDamage – Verursacherseite: rechnet den Schaden eines Typs anhand der eigenen Bonus-Attribute hoch; vor ApplyAdvancedPointDamage aufrufen.
- CalculateTakenDamage – Zielseite: rechnet den tatsächlich erlittenen Schaden anhand der Widerstands-Attribute herunter; in der Implementierung von ApplyPointDamage_BPI nach dem Empfang aufrufen.

Reihenfolge also: CalculatePossibleDamage → ApplyAdvancedPointDamage → (im Ziel) CalculateTakenDamage.

**Für Ash:**
- Kälteschaden ist als eigener Schadenstyp mit eigenen Damage-/Resistance-Tags abbildbar; Kleidung liefert dann Widerstand über die Ausrüstungs-Attributliste.
- Die Wirkungs-Multiplikatoren der Qualitätsstufen (gut/meisterhaft) auf Waffen gehören in die Schadensrechnung über STR_DamageData bzw. das Damage-Attribut des Items, nicht in Sonderpfade.

---

### 3.10 Erweitertes Fähigkeitssystem (V4 S. 190–198)

#### 3.10.1 Überblick (V4 S. 190)

- BP_Ability_Base – Basisklasse jeder Fähigkeit; Konfiguration in DT_Abilities (Klasse + Fähigkeitsattribute). Jede Fähigkeit hat eine Cooldown-Kennung; läuft der Cooldown, ist der Einsatz gesperrt. Standardmäßig ist die Kennung der Handle-Name, in der Tabelle änderbar; mehrere Fähigkeiten können denselben Cooldown teilen.
- BP_StatusEffect_Base – Basisklasse jedes Status-Effekts; Konfiguration in DT_StatusEffects (Klasse, Attribute, Icon, Name, Beschreibung). Der Effekt-Actor ist standardmäßig nicht repliziert; wer sichtbare/hörbare Welt-Effekte an alle Clients bringen will, muss Replikation einschalten.
- BP_AbilitySystemComponent – muss in jeden Charakter; führt Fähigkeiten aus und verwaltet Status-Effekte.
- BP_AbilitySystemLibrary – Helfer, die ohne Komponenten-Referenz mit Fähigkeiten und Effekten arbeiten.

#### 3.10.2 BP_AbilitySystemComponent (V4 S. 191–192)

- TryToUseAbility – prüft Cooldown, Kosten und sonstige Bedingungen; erst dann wird die Fähigkeit ausgeführt.
- ApplyStatusEffect – spawnt den Effekt-Actor und registriert ihn.
- Aktive Status-Effekte werden mit dem Spielstand gesichert und beim Laden wiederhergestellt.
- Event Dispatcher: OnStatusEffectAdded, OnStatusEffectUpdated, OnStatusEffectRemoved – für die Anzeige aktiver Effekte im UI; OnStatusEffectsAttributesChanged – meldet geänderte Effekt-Attribute an die BP_AttributesComponent.

S. 192 enthält nur ein Bild.

#### 3.10.3 Fähigkeits-Blueprints (V4 S. 193–195)

Ablauf beim Einsatz:
1. TryToUseAbility prüft Cooldown, Manakosten und fest programmierte Bedingungen. Zusätzliche Bedingungen werden in CheckAbilityConditions überschrieben; Beispiel in der Doku: die Teleport-Fähigkeit prüft, ob ihr Trace getroffen hat.
2. Sind alle Bedingungen erfüllt, spawnt die Komponente den Fähigkeits-Actor und ruft dessen Use.
3. Jede eigene Fähigkeit hat ihr eigenes Use-Event und zerstört den Actor danach selbst (Performance).
4. Werte aus den Fähigkeitsattributen der Tabelle (3.8.4) werden im Blueprint in Variablen übernommen; weil jede Fähigkeit andere Attribute braucht, schreibt jede ihre eigene Update-Funktion dafür.

#### 3.10.4 Status-Effekte (V4 S. 196–198)

- Laufzeit (Duration) und zusätzliche Attribute für den Träger werden in DT_StatusEffects gesetzt.
- Stapel (Stacks) multiplizieren die gewährten Attribute und sonstigen Wirkungen.
- Effektattribute (3.8.5) werden im Blueprint in Variablen übernommen; jeder Effekt implementiert dafür seine eigene UpdateVariables-Funktion.
- EffectID: Effekte mit gleicher EffectID ersetzen einander. Standardwert ist der Handle-Name; setzt man z. B. bei Mais- und Rindfleisch-Effekt beide auf „Food", verdrängt der neuere den älteren.
- Replikation: wie in 3.10.1 standardmäßig aus.

Funktionen (BP_AbilitySystemLibrary, arbeiten auf einem Ziel-Actor):
- ApplyStatusEffectToActor – Effekt anwenden; hat das Ziel eine BP_AbilitySystemComponent, wird er dort registriert.
- RemoveStatusEffectFromActorByHandle – Effekt über seinen Handle entfernen.
- RemoveStatusEffectFromActorByID – alle Effekte mit einer EffectID entfernen.
- DoesActorHasStatusEffectWithHandle – prüft, ob ein bestimmter Effekt aktiv ist.
- ClearStatusEffectsFromActor – alle Effekte entfernen.

**Für Ash:**
- Nässe- und Kälte-Effekte lassen sich über EffectID-Gruppen als Stufen modellieren (eine Stufe verdrängt die andere) oder über Stacks skalieren; beides ist Tabellenkonfiguration.
- Weil aktive Effekte laut 3.10.2 mitgespeichert werden, überleben Nässe/Kälte einen Spielstand automatisch, sofern sie über die Komponente registriert sind.
- Trinken aus Gewässern passt in das Muster „Fähigkeit mit Cost.*/Bedingung in CheckAbilityConditions, die einen Status-Effekt mit Thirst-Attribut anwendet".
- V5 enthält in diesem Kapitel zusätzlich einen Projektil-Abschnitt; die Projectile.*-Attribute aus 3.8.4 sind schon in V4 vorbereitet.

---

### 3.11 Fußschrittsystem (V4 S. 199–210)

#### 3.11.1 Überblick (V4 S. 199–200)

Spielt beim Gehen Sound und Effekte abhängig von der Oberfläche; erkennt außerdem selbstständig, ob die Figur durch Wasser läuft, und spielt dann Wassergeräusche. Grundlage sind die Physical Surface Types aus den Projekteinstellungen (Engine → Physics). Für jede begehbare Oberfläche braucht es ein Physical Material, das in Materialien bzw. Landscape-Layern eingetragen wird.

Örtlich lässt sich die Oberfläche mit BP_SurfaceOverrider_Base-Actors überschreiben:
- CollisionExtend – Ausdehnung des Wirkbereichs.
- SurfaceType – Oberfläche, die dort gelten soll.
- IsPuddle – im Bereich Spritzgeräusche abspielen.

#### 3.11.2.1 BP_FootstepComponent – Beschreibung (V4 S. 201–202)

Herzstück ist BP_FootstepComponent: eine Komponente pro Fuß im Charakter. Sie findet die berührte Oberfläche, prüft auf Wasser und spielt passende Sounds/Effekte. Einstellungen kommen entweder einzeln aus der Komponente oder als Preset STR_FootstepSettings aus einer Tabelle. Ausgelöst wird ein Schritt durch die Animations-Notify BP_FootstepNotify, die an den Bodenkontakt-Stellen der Animationen sitzt. Oberflächen-Overrider wie in 3.11.1 werden berücksichtigt.

#### 3.11.2.2 Variablen (V4 S. 202–206)

Kategorie Footsteps:
- PresetHandle – Zeile aus der Preset-Tabelle; wenn gesetzt, werden die Einstellungen von dort geladen.
- FootSocket – Bone/Socket des Fußes.
- SurfaceCheckStartOffset / SurfaceCheckEndOffset – Z-Offsets über/unter dem Socket für den Oberflächen-Trace.
- WaterCheckStartOffset / WaterCheckEndOffset – Z-Offsets für den Wasser-Trace.
- FootstepData – Einstellungen je Schritt-Typ (Gehen, Rennen, Springen, Landen …), darin je Oberfläche Sounds und Effekte.

Kategorie IK:
- IK_Enabled – einfache Fuß-IK berechnen.
- IK_FootSocket – Bone/Socket, für den IK-Werte berechnet werden.
- IK_TraceStartOffset / IK_TraceEndOffset – Z-Offsets des IK-Trace.
- IK_BoneRotationInterpSpeed – Interpolation der IK-Rotation.
- IK_BoneTranslationInterpSpeed – Interpolation der IK-Verschiebung.

Kategorie Debug:
- DebugMode – Debug-Anzeige der Komponente.
- DebugIK – Debug-Anzeige der IK.
- DebugTraceTime – Lebensdauer der Debug-Linien.

Kategorie Config:
- SurfaceOverriderObjectType – Kollisions-Objekttyp der Overrider-Actors.
- SurfaceOverriderObjectTypeQuery – Abfrage auf diesen Typ.
- WaterObjectType – Kollisions-Objekttyp der Wasser-Actors.
- Abfrage auf den Wassertyp – in der Doku irrtümlich noch einmal als SurfaceOverriderObjectTypeQuery bezeichnet; im Projekt den tatsächlichen Namen (mit Water) prüfen.
- NamedSurfaceTypes – Zuordnung „Name → Surface Type"; erlaubt es, bestehende Surface Types eines Projekts mit den Presets aus DT_FootstepPresets zu verbinden.

#### 3.11.2.3 Config-Einstellungen (V4 S. 207)

Pflicht vor dem ersten Einsatz: in der Config-Sektion die Kollisionskanäle für Surface-Overrider und Wasser wählen und NamedSurfaceTypes auf die eigenen Surface Types mappen; dann lassen sich die Presets aus DT_FootstepPresets nutzen.

#### 3.11.2.4 Fußschritt-Einstellungen und Suchreihenfolge (V4 S. 208–209)

FootstepData wird direkt oder über PresetHandle aus DT_FootstepPresets befüllt. Suchlogik:
1. Nach Schritt-Typ: die Schlüssel sind frei wählbar, nur Default ist reserviert; fehlt der Typ, gilt Default.
2. Innerhalb des Typs nach Oberfläche: zuerst über den Namen aus NamedSurfaceTypes, dann über den Surface Type selbst, zuletzt Default.

#### 3.11.4 Animations-Notify (V4 S. 210)

(Die Doku springt von 3.11.2.4 auf 3.11.4; ein 3.11.3 existiert nicht.) BP_FootstepNotify an den Bodenkontakt-Frames setzen:
- FootSocket – muss mit FootSocket der zuständigen Komponente übereinstimmen.
- FootstepType – Schritt-Typ (Schlüssel aus FootstepData).
- PlaySounds – Sound ja/nein.
- SpawnEffects – Effekte ja/nein.
- PreviewSound – nur für die Vorschau im Editor.

**Für Ash:**
- Beim MetaHuman-Spieler müssen FootSocket/IK_FootSocket auf die MetaHuman-Bone-Namen zeigen; alle neu eingebrachten Animationen (z. B. Quaternius, GASP) brauchen BP_FootstepNotify mit passendem FootSocket.
- Brushify-Landscape-Layer und eingekaufte Mesh-Materialien brauchen Physical Materials, sonst fällt alles auf Default zurück.
- WaterObjectType muss auf die Kollision der Ash-Wasser-Actors (Water-Plugin-Flüsse, Wasserplane-Seen) passen, sonst gibt es keine Wassergeräusche.

---

### 3.12 Fähigkeitenbaum (V4 S. 211–213)

#### 3.12.1 Überblick (V4 S. 211)

Skills geben Attribute oder Crafting-Baupläne frei. Jeder Skill hat ein eigenes Attribut, dessen Wert mit der Skill-Stufe steigt; Voraussetzungen (Charakterlevel, bestimmte Attribute) sind je Stufe einstellbar.
- STR_SkillInstance / DT_Skills – Konfiguration eines Skills.
- STR_Skill – gelernter Skill, so wie er im Spielstand liegt.
- STR_SkillData – aggregierte Daten aller gelernten Skills (für Attribute und Zusatz-Baupläne).
- STR_SkillLevel – Daten einer einzelnen Skill-Stufe innerhalb der anderen Structs.
- DT_GameplayTags_Attributes_Skills – hier die Skill-Attribute anlegen.
- UI_SkillSlot, UI_SkillTree, UI_SkillToolTip – Oberfläche.

#### 3.12.2 Arbeiten mit Skills (V4 S. 212–213)

1. Attribut-Tag in DT_GameplayTags_Attributes_Skills anlegen.
2. Skill in DT_Skills konfigurieren, pro Stufe Voraussetzungen und Wirkung.
3. In UI_SkillTree ein UI_SkillSlot einfügen, Offset setzen, in den Details den Handle aus DT_Skills wählen.
4. Tooltip-Gestaltung in UI_SkillToolTip.

**Für Ash:**
- ESRPG kennt bereits „Skill schaltet Rezepte frei" – das Berufssystem von Ash überschneidet sich damit; entscheiden, ob Berufsstufen den Skill-Mechanismus (STR_Skill wird gespeichert) wiederverwenden oder getrennt bleiben.

---

### 3.13 Zauberbuch (V4 S. 214–215)

#### 3.13.1 Überblick (V4 S. 214)

Das Zauber-/Fähigkeitsbuch baut auf abstrakten Fähigkeits-Items und dem Skill-System auf: Fähigkeiten werden als Items aus dem Buch in die Schnellleiste gezogen und dort wie benutzbare Items eingesetzt. Slots können Charakterlevel oder Attribute voraussetzen.
- DT_Items_Abilities – Tabelle der Fähigkeits-Items; sie brauchen den Abstract-Item-Tag und ihre Fähigkeit in Handles oder UseAbilityClass.
- UI_AbilityItemSlot, UI_SpellBook, UI_AbilityItemToolTip – Oberfläche.

#### 3.13.2 Arbeiten mit dem Zauberbuch (V4 S. 215)

In UI_SpellBook einen UI_AbilityItemSlot einfügen, Offset setzen, in den Details den Handle aus DT_Items_Abilities sowie Level- und Attributvoraussetzungen eintragen; Tooltip in UI_AbilityItemToolTip.

**Für Ash:**
- Das Muster „abstraktes Item in der Schnellleiste löst eine Fähigkeit aus" ist ein möglicher Träger für Aktionen ohne physisches Werkzeug (z. B. Trinken an der Wasserstelle), falls das nicht über die Interaktion läuft.

---

### 3.14 Schwimmsystem (V4 S. 216–218)

#### 3.14.1 Überblick (V4 S. 216)

ESRPG liefert nur eine einfache Schwimmlösung auf Basis der Standard-CharacterMovement-Einstellungen und der Engine-Physik. Bausteine: BP_WaterPlane als Wasserfläche und ein PhysicsVolume darunter, das die Figuren beeinflusst, deren Bewegungskomponente Schwimmen erlaubt.

#### 3.14.2 Einrichtung (V4 S. 217–218)

1. BP_WaterPlane platzieren; Größe anpassen, optional Kaustik-Decal einschalten, Wassermaterial wählen.
2. PhysicsVolume unter die Plane setzen, Größe anpassen, als Wasservolumen markieren (Water Volume aktiv). Fluid Friction regelt, wie schnell die Figur im Wasser ausrollt; die Doku empfiehlt den Wert 5.
3. Im CharacterMovement der Figur Can Swim aktivieren; dort auch Max Swim Speed und Buoyancy einstellen.

Kein Luftvorrat, kein Tauchen, keine Nässe – das Kapitel beschreibt ausschließlich Bewegungsphysik.

**Für Ash:**
- Das eigene Schwimm-/Tauchsystem ersetzt dieses Kapitel vollständig; relevant bleibt nur, dass die ESRPG-Logik ein PhysicsVolume mit Water Volume und Can Swim voraussetzt – Water-Plugin-Flüsse bringen ihr eigenes Volumen mit, Wasserplane-Seen brauchen das Volume von Hand.
- Für den Luftvorrat bietet V4 nur das Oxygen-Attribut der Status-Effekte (3.8.5) als Anker.

---

## Teil E – Charaktere, Animationen, KI, Projekteinstellungen


Vorbemerkung: Zusammenfassung in eigenen Worten aus der Textextraktion der V4-Dokumentation. Bezeichner sind so geschrieben, wie sie im Unreal-Projekt heißen (Wasserzeichen-Buchstaben aus der Quelle entfernt). Die Quelle nummeriert zwei Unterkapitel doppelt (4.1.4.4 für Kampf und Dialog, 4.3.3.5 für Interaktions- und Rotationszustand); diese Nummern werden hier beibehalten und markiert. Mehrere Seiten bestehen überwiegend aus Screenshots (Diagramme, Detail-Panels), deren Inhalt der Textextraktion fehlt – siehe Schlussbemerkung.

---

### 4.1 Basis-Charakterklasse

#### 4.1.1 Beschreibung (V4 S. 219)

BP_Character_Base erbt vom Engine-Character und ist die Elternklasse aller Figuren im Projekt (Spieler, Menschen-NPCs, Tiere, Untote). Sie bündelt die Grundmechanik, die jede Figur braucht:

- Lebens-, Energie- und Mana-Haushalt
- Attribute (über die AttributesComponent)
- Interaktionszustände (angreifen, blocken, zielen, Gegenstand benutzen, reden …)
- dynamisch veränderbare Bewegungsgeschwindigkeit
- Fallschaden und Sturz ins Wasser
- Schaden einstecken, Treffer blocken, Tod
- Angriffe
- Dialogstart
- Bedrohungserkennung und Behavior-Tree-Zustände

Interfaces: BPI_Character (Zugriff auf Zustände und Interaktionen der Figur) und BPI_InteractionObject (damit andere Figuren mit ihr interagieren können, z. B. um einen Dialog zu beginnen).

#### 4.1.2 Komponenten (V4 S. 220)

Zusätzlich zu Capsule, Mesh und MovementComponent des Engine-Characters:

- WaterSplashCollision (Scene) – erkennt den Eintritt ins Wasser und löst den passenden Platsch-Sound aus.
- StateWidget (Scene) – Widget über dem Kopf mit Name und Lebensbalken.
- Audio – Abspielen von Dialog-Sprachdateien.
- AttributesComponent – verwaltet Attribute wie Maximalleben, Angriffsreichweite, Nahkampfschaden.
- AIPerception – stuft andere Figuren als Freund, Bedrohung oder Feind ein.
- NavigationInvoker – hält das Navmesh rund um die Figur aktuell.
- DamageSystemComponent – Schaden austeilen und einstecken nach Schadenstypen.
- AbilitySystemComponent – Fähigkeiten wirken, Bedingungen (Cooldown usw.) prüfen, Statuseffekte anwenden.

#### 4.1.3 Variablen (V4 S. 221–226)

##### Basis-Einstellungen (V4 S. 221)
- CharacterName – Anzeigename.
- CharacterIcon – Symbol der Figur.
- ShowCharacterState – Zustandswidget ein/aus.
- ShowOnlyName – Widget zeigt nur den Namen, keinen Lebensbalken.
- ExperienceForKilling – Erfahrung, die ein Kill einbringt.
- WalkSpeed / RunSpeed – Geschwindigkeit im Geh- bzw. Laufmodus.
- LootHandle – Zeilen-Handle der Beutetabelle für den Tod.
- RagdollBone – Name des Beckenknochens, ab dem die Physik-Simulation aktiviert wird.
- DestroyCharacterTimer – Sekunden bis zum Entfernen der Leiche.
- DamageImpulseMultiplier – Faktor für den physischen Impuls, den Schaden auf den Körper ausübt.

##### KI-Einstellungen (V4 S. 222)
- DefaultBehaviorTree – Standard-Verhaltensbaum der Figur.
- PatrolPoint – aktueller Patrouillenpunkt (der erste wird hier vorbelegt).
- IsAggressive – greift jede erkannte Bedrohung an.
- CanDefend – wehrt sich und greift an, wenn selbst angegriffen.
- CanBeScared – kann erschrecken und fliehen.
- AggressionDistance – Entfernung, ab der eine Bedrohung verfolgt wird.
- ThreatDistance – Radius, in dem nach Bedrohungen gesucht wird.
- ChasingDistance – maximale Verfolgungsdistanz.
- AlarmRadius – Radius, in dem befreundete Figuren alarmiert werden.
- DialogueHandle – Zeilen-Handle der Dialogdaten.
- DialogueVoice – Stimmklasse für den Dialog.
- RelationshipHandle – Zeilen-Handle der Fraktionsbeziehungen.
- Faction – eigene Fraktion.

##### Gesundheit, Energie, Mana (V4 S. 223)
Jeweils drei Variablen nach gleichem Muster: Health / MaxHealth / HealthRegeneration, Energy / MaxEnergy / EnergyRegeneration, Mana / MaxMana / ManaRegeneration (aktueller Wert, Maximum, Regenerationsrate).

##### KI-Zustand (V4 S. 224)
- IsEnabledAI – KI aktiv.
- IsEnabledPerception – Wahrnehmung liefert Ziele.
- AlarmIsEnabled – Figur alarmiert Freunde bzw. Gruppenmitglieder.
- GuardLocation – bewachter Punkt.
- IsScared – Figur ist verängstigt.
- ThreatActor – aktuelle Hauptbedrohung.
- TargetActor – aktuell verfolgtes Ziel.
- AggressiveActors – Akteure, die der Figur Schaden zugefügt haben.
- Relationships – aufgelöste Beziehungsdaten zu anderen Fraktionen.
- CurrentBehaviorTree – gerade laufender Baum.
- OverriddenBehaviorTree – Baum, der den Standardbaum ersetzt (z. B. vom Spawnpunkt gesetzt).
- GroupActors – befreundete Mitglieder derselben Gruppe.
- ThreatActors – Akteure, die als Bedrohung in Frage kommen.
- GroupFaction / GroupRelationshipsHandle – Fraktion und Beziehungen der Gruppe.
- CurrentOrder / OrderLocation / OrderTarget – aktueller Befehl samt Zielpunkt und Zielakteur.

##### Interaktionszustand (V4 S. 225–226)
- IsAlive – lebt.
- IsAttacking / TryContinueAttack / CanAttack – greift an, soll Kombo fortsetzen, darf angreifen.
- UpperBody – Oberkörper-Animation läuft.
- IsBlocking / ShouldBlocking – blockt, soll blocken.
- IsAiming / ShouldAiming / OverriddenAiming – zielt, soll zielen, erzwungener Zielwert.
- IsBlockRotation – Figur dreht sich nicht zur Controller-Rotation.
- IsUsingItem – benutzt gerade einen Gegenstand.
- IsTalking – ist im Dialog.
- IsCharged / IsCharging – Aufladeaktion ist bereit bzw. läuft (z. B. Bogen spannen).
- StartFallingLocation / StartFallingTime – Ort und Zeitpunkt des Fallbeginns (für Fallschaden).
- ShouldRun – soll laufen statt gehen.
- ShouldOverrideWalkSpeed / OverridedWalkSpeed / OverridedWalkInterpSpeed – Geschwindigkeit dynamisch überschreiben, Zielwert, Interpolationsrate.
- TargetSpeed – resultierende Bewegungsgeschwindigkeit.
- DamageImpulseVector / DamageImpulseBoneName – aufsummierter Schadensimpuls und Zielknochen; bei Tod wird der Impuls im nächsten Tick auf die Ragdoll losgelassen.

#### 4.1.4 Funktionen (V4 S. 227–231)

##### Zustandsfunktionen (V4 S. 227)
- SetHealthValues / SetEnergyValues / SetManaValues – Maximum und Regeneration setzen.
- ChangeHealth / ChangeEnergy / ChangeMana – aktuellen Wert ändern.
- UpdateStateSettings – Maxima nach Attributänderung neu berechnen.
- UpdateStateWidget / UpdateStateWidgetRotation – Widget-Inhalt aktualisieren bzw. zum lokalen Spieler drehen.
- UpdateWalkSpeed / OverrideWalkSpeed – Geschwindigkeit nachführen bzw. überschreiben.
- UpdateTick – zentrale Tick-Funktion, ruft alle Update-Funktionen auf.
- MovementModeChanged – reagiert auf Wechsel des Bewegungsmodus (z. B. Fallen beginnt).
- InitCharacter – initialisiert alle Komponenten.
- SetCharacterName – Namen setzen.

##### KI-Funktionen (V4 S. 228–229)
- EnableAI / DisableAI – KI an/aus.
- SetGuardLocation – Wachpunkt setzen.
- TargetIsEnemy / TargetIsThreat / TargetIsFriendly – Beziehungsprüfung zu einem Akteur.
- CheckThreatInRange – Bedrohungen im Radius suchen.
- SetScared – Angstzustand setzen.
- UpdateThreatActor / UpdateTargetActor / ClearThreatActor / ClearTargetActor – Bedrohung bzw. Ziel setzen oder löschen.
- SetPatrolPoint – neuen Patrouillenpunkt zuweisen.
- UpdateRelationships – Beziehungsdaten aus der Tabelle laden.
- UpdatePerceptionTarget – wahrgenommenen Akteur einstufen (Bedrohung oder Ziel).
- FriendlyAlarm – Freunde alarmieren und deren Wahrnehmungsziel setzen.
- SetSpawnSettingsAI – KI-Einstellungen vom Spawnpunkt übernehmen.
- UpdateBehaviorTree – passenden Baum anhand der Variablen an den Controller geben.
- AddAggressiveActor – Angreifer merken und Wahrnehmung aktualisieren.
- RunAI – KI starten und Blackboard-Werte initialisieren.
- SetChasingDistance / SetCheckChasingDistance – Verfolgungsdistanz und deren Prüfung setzen.
- SetOrder – Befehl erteilen.

##### Basis-Interaktion (V4 S. 230)
- IsCanInteract – darf die Figur gerade interagieren?
- EnableRagdoll – Physik auf dem Skelett aktivieren.
- SetInteractionState – einen Zustand setzen (wird von Notifies genutzt).
- TryInteract – Interaktion mit einem Spieler-Controller versuchen.
- Death – Todesablauf.
- CheckFallingDamage – Fallschaden berechnen.
- FallIntoWater – Reaktion auf Wassereintritt.
- PlayAnimation / StopAnimation – Montage abspielen bzw. stoppen.
- TryTaunt / TryAFK – Spott- bzw. Leerlaufanimation.
- EnableCapsuleCollision – Kapselkollision ein/aus.
- DestroyCharacterOnDeath – Leiche nach Ablauf des Timers entfernen.

##### Kampf (V4 S. 231, in der Quelle „4.1.4.4“)
- CheckBlocking – kann der Treffer geblockt werden?
- HitBlocked – Ablauf bei geblocktem Treffer.
- DamageTaken – Ablauf bei Schaden.
- CalculateTakenDamage – Schadensberechnung beim Treffer.
- TryAttack – Angriff versuchen.
- AddDamageImpulse / ResetDamageImpulse / ReleaseDamageImpulse – Impuls sammeln, löschen, auf die Ragdoll anwenden.
- TryBlock / StopBlock – Block beginnen/beenden.

##### Dialog (V4 S. 231, in der Quelle ebenfalls „4.1.4.4“)
- StartDialogue / FinishDialogue – Dialog beginnen/beenden.
- PlayDialogueReply – Antwort abspielen.
- UpdateTalkingState – Reaktion auf Änderung von IsTalking.
- PlayDialogueSound / StopDialogueSound – Sprachdatei starten/stoppen.

**Für Ash:**
- RagdollBone ist eine Basis-Variable und gilt damit auch für den Spieler: beim MetaHuman muss hier der Beckenknochen des MetaHuman-Skeletts eingetragen sein, sonst greift Ragdoll/Impuls ins Leere.
- Alle Gegner und NPCs erben Fraktions-, Bedrohungs- und Befehlslogik aus dieser Klasse; IsAggressive, CanDefend, CanBeScared, Faction und RelationshipHandle sind die Stellschrauben pro Gegnertyp.
- DestroyCharacterTimer regelt nur das Aufräumen nach dem Tod. Ein Verschwinden lebender Gegner bei Entfernung zum Spieler ist in der Basisklasse nicht vorgesehen (siehe 4.5.4).

---

### 4.2 Charakter-Komponenten

#### 4.2.1 AttributesComponent (V4 S. 232)
BP_AttributesComponent hält die Grundattribute einer Figur und deren gegenseitige Abhängigkeiten. Konfiguration im Details-Panel der Komponente: Feld BaseAttributes (Startwerte) und Feld AttributeDependencies (welches Attribut welches andere beeinflusst). Die Liste der von den Systemen benutzten Attribute steht in einem eigenen Abschnitt „Character attributes“ der Doku (nicht in diesem Teil).

**Für Ash:** Attributwerte und Abhängigkeiten werden pro Charakter-Blueprint gepflegt, nicht zentral; bei eigenen Gegnern also jeweils BaseAttributes prüfen.

#### 4.2.2 FootstepComponent (V4 S. 233)
BP_FootstepComponent spielt Schritt-Sounds, Effekte und Fußabdrücke abhängig vom Untergrund; Bewegung durch Wasser wird automatisch erkannt. Die Komponente braucht die korrekten Fußknochen des jeweiligen Skeletts (Settings / Sockets). Sounds pro Oberfläche: Settings / Sounds. Abdrücke, zugehörige Oberflächen und Partikeleffekte: Settings / Effects. Warnung der Quelle: Knochennamen im Skelett nachsehen, nicht raten.

**Für Ash:** Beim MetaHuman-Spieler die Fußknochen-Namen des MetaHuman-Skeletts in Settings / Sockets prüfen; Schritte funktionieren außerdem nur, wenn BP_Notify_Footstep in den retargetierten Bewegungsanimationen erhalten bleibt (siehe 4.4.2).

#### 4.2.3 FoliageCheckerComponent (V4 S. 234)
BP_FoliageCheckerComponent gehört zum System der austauschbaren Instanzen: Sie erzeugt einen Hilfsakteur mit Kugelkollision, führt ihn per Tick an die Spielerposition und tauscht Foliage-Instanzen im Radius gegen Akteure (z. B. fällbare Bäume). Einstellbar ist der Radius über SphereRadius.

**Für Ash:** Dieser Radius bestimmt, wie weit um den Spieler Foliage „aktiv“ wird; relevant für die Regel „alle Bäume fällbar“ und für die Leistung auf der großen Karte.

#### 4.2.4 DamageSystemComponent (V4 S. 235–236)
BP_DamageSystemComponent erlaubt Schadenstypen und Schadensmodifikatoren in den Apply-Damage-Funktionen. Pro Akteur lassen sich für jeden Schadenstyp Modifikatoren und Resistenzen konfigurieren; standardmäßig werden sie aus der AttributesComponent gelesen, können aber manuell gesetzt werden. Jeder Schadenstyp bringt einige Standardmodifikatoren und -resistenzen mit; welche Attribute einen Typ beeinflussen, ist pro Akteur austauschbar. Attributliste: Abschnitt „Damage system attributes“ der Doku.

#### 4.2.5 AbilitySystemComponent (V4 S. 237)
BP_AbilitySystemComponent (projekteigen, nicht Epics GAS) muss auf jedem Charakter-Blueprint liegen. Aufgaben: Fähigkeiten wirken, Cooldowns und sonstige Bedingungen vorab prüfen, Statuseffekte auf den Besitzer anwenden. Aktive Statuseffekte werden im Spielstand gespeichert und wieder geladen.
Event Dispatcher:
- OnStatusEffectAdded / OnStatusEffectUpdated / OnStatusEffectRemoved – UI-Aktualisierung der aktiven Effekte.
- OnStatusEffectsAttributesChanged – überträgt Effekt-Attribute in die AttributesComponent.

#### 4.2.6 AI Perception (V4 S. 238–239)
Engine-Komponente; Sehen und Hören sind die maßgeblichen Sinne.
- Sicht (AI Sight config): Sight Radius = maximale Entdeckungsdistanz; Lost Sight Radius etwas größer als Sight Radius wählen.
- Gehör (AI Hearing config): Hearing Range = maximale Hördistanz.
- Fallen für beide Sinne: Detect Neutrals und Detect Friendlies müssen eingeschaltet bleiben, sonst arbeitet die Freund/Feind-Logik nicht; Max Age muss größer als 0 sein.

**Für Ash:** Beim Tunen von Gegner-Sichtweiten die drei Pflichtwerte (Detect Neutrals, Detect Friendlies, Max Age > 0) nicht anfassen; V5 hat laut Aufgabenstellung einen eigenen Abschnitt zur Wahrnehmung, der hier vorgeht.

#### 4.2.7 Navigation Invoker (V4 S. 240)
Engine-Komponente für dynamische Navigation: Das Navmesh wird zur Laufzeit nur rund um Figuren mit Invoker erzeugt. Ein Nav Mesh Bounds Volume muss trotzdem in der Welt liegen. Tile Generation Radius = Radius, in dem fehlende Kacheln erzeugt werden; Tile Removal Radius = Radius, ab dem Kacheln wieder entfernt werden, etwas größer als der Generierungsradius.

**Für Ash:** Dynamische Navigation passt zur großen World-Partition-Karte und zur Regel „KI nur nahe Spielern“; Voraussetzung ist ein Nav Mesh Bounds Volume über dem bespielten Bereich und die Projekteinstellungen aus 5.3.

---

### 4.3 Spielerklasse

#### 4.3.1 Beschreibung (V4 S. 241)
BP_Character_Player erbt alles aus BP_Character_Base und ergänzt: Steuerung, Schwimmen, Hunger, Durst, Sauerstoff, Nachführkamera, Charakteranpassung, Ausrüstungssystem, Nahkampf, Fernkampf, Werkzeuge, benutzbare Gegenstände, Fähigkeiten wirken. Zusätzliches Interface: BPI_PlayerCharacter (Spielerzustände, Anpassung, Hotbar-Aufrufe).

#### 4.3.2 Komponenten (V4 S. 242–243)
Geerbte Komponenten (als Inherited markiert) plus:
- HeadMesh, BodyMesh, PantsMesh, HandsMesh, FeetMesh (Skeletal Mesh) – modulare Körperteile für Anpassung und Ausrüstung.
- BackpackMesh (Static Mesh) – Rucksack-Ausrüstungsslot.
- CameraBoom + FollowCamera – Third-Person-Kamera.
- FoliageCheckerComponent – siehe 4.2.3.
- BreathPoint (Scene) – Messpunkt, ob der Kopf unter Wasser ist und Sauerstoff verbraucht wird.
- InventoryContainer / EquipmentContainer / HotbarContainer – die drei Behälter des Spielers.
- FootstepComponent – siehe 4.2.2.
- CraftingComponent – Herstellung von Gegenständen.

#### 4.3.3 Variablen (V4 S. 244–253)

##### Anpassungs-Einstellungen (V4 S. 244–245)
- EquipmentCharacterID – Kennung, über die Items das passende Ausrüstungs-Mesh für diesen Charaktertyp liefern.
- DefaultHeadMesh / DefaultBodyMesh / DefaultPantsMesh / DefaultHandsMesh / DefaultFeetMesh – Standard-Meshes der fünf Körperteile.
- DefaultHairColor / DefaultPantsColor / DefaultSkinColor – Standardfarben.
- CustomizedHairColors / CustomizedPantsColors / CustomizedSkinColors – wählbare Farblisten.
- CustomizedHeadMeshes / CustomizedPantsMeshes – wählbare Mesh-Listen.
- BootsFootstepPresetLeft / BootsFootstepPresetRight – Schritt-Presets für linken und rechten Fuß.
- StartingEquipmentHandle – Startausrüstung; greift nur, wenn UseStartingEquipmentFromInstance in der Game Instance aus ist.
- RespawnEquipmentHandle – Ausrüstung nach Wiederbelebung; greift nur, wenn UseRespawnEquipmentFromInstance aus ist.
- ClearItemsOnRespawn – alle Items fallen beim Tod und werden nach Respawn geleert.
Hinweise der Quelle: Das Construction Script setzt die Standard-Meshes anhand der Komponenteneinstellungen. Start- und Respawn-Ausrüstung liegen in DT_StartingEquipment, pro spielbarem Charakter unterschiedlich.

##### Interaktions-Einstellungen (V4 S. 246)
- SprintSpeed – Höchstgeschwindigkeit beim Sprinten.
- BaseEnergyRestoration – Grund-Energieregeneration pro Sekunde.
- JumpEnergyConsumption / AttackEnergyConsumption / ToolInteractionEnergyConsumption – Energiekosten pro Sprung, Angriff, Werkzeugschlag.
- SprintEnergyConsumption – Energiekosten pro Sekunde Sprint.
- DefaultImpactSound – Treffergeräusch ohne Physikmaterial.
- HandsImpactSounds – Treffergeräusche mit bloßen Händen.
- OverloadFactor – Faktor für das Überladungssystem.

##### Animations-Einstellungen (V4 S. 247)
Kategorie mit allen Animationsvariablen für die Interaktionen des Spielers (Sprung, Angriff pro Haltung, Werkzeug, Schlafen usw.). Die Seite besteht aus einem Screenshot; die Einzelvariablen sind im Text nicht aufgeführt.

##### Kamera-Einstellungen (V4 S. 248)
- DefaultCameraOffset / DefaultCameraLength / DefaultCameraLag – Standard-Offset, Armlänge, Nachlauf.
- AimingCameraOffset / AimingCameraLength / AimingCameraLag – dieselben Werte je Haltung im Zielmodus.
- StanceCameraOffsets / StanceCameraLength / StanceCameraLag – dieselben Werte je Haltung außerhalb des Zielmodus.
Hinweis: Das Construction Script übernimmt die Standardwerte aus den Kamerakomponenten.

##### Interaktionszustand (V4 S. 249–250, in der Quelle „4.3.3.5“)
- ShouldContinueMainInteraction – Hauptaktion wiederholen (gedrückt halten).
- ShouldSprint / IsSprinting – soll sprinten / sprintet.
- ShouldPopUp / ShouldDive – auftauchen / abtauchen.
- Stance – endgültige Animationshaltung.
- EquipmentStance – Haltung, die sich aus der Ausrüstung ergibt.
- Weight / MaxWeight – aktuelles Gesamtgewicht und Tragfähigkeit.
- IsOverloaded – überladen, keine Bewegung möglich.
- IsLaden – schwer beladen, verlangsamt.
- InteractionItemContainer / InteractionItemSlot – Behälter und Slot der laufenden Interaktion.
- TargetHotbarSlot – Zielslot beim Wechsel.
- DigActor / DigSurface / DigLocation – Treffer-Akteur, Oberfläche und Ort fürs Graben.
- IsTired – erschöpft, kein Sprint und kein Sprung.
- PlayerName – Spielerkennung.
- IsSleep – schläft.
- SelectedHotbarTimerHandle – Timer der Slot-Auswahl.
- ShouldUpdateCharacterRotation – Figur zur Controller-Rotation drehen.
- CanContinueShooting / BlockContinueShooting – Dauerfeuer erlaubt / gesperrt.
- UsableItem / UsableItemActor – Daten und Akteur des gehaltenen Gegenstands.
- TargetWalkInterpSpeed / TargetSwimSpeed – Interpolationsrate der Gehgeschwindigkeit, Zielwert Schwimmgeschwindigkeit.
- InCombatStance – im Kampfmodus.
- IsFishing / StartFishingLocation – angelt; Startposition, Bewegung bricht das Angeln ab.

##### Rotationszustand (V4 S. 251, in der Quelle ebenfalls „4.3.3.5“)
- TargetCharacterRotation – gewünschte Rotation.
- CharacterRotation – aktuelle Rotation.
- PlayerControlRotation – Controller-Rotation.

##### Sauerstoff (V4 S. 251)
- Oxygen / MaxOxygen / OxygenRegeneration – Wert, Maximum, Erholung pro Sekunde.
- ConsumeOxygen – gerade unter Wasser, Sauerstoff sinkt.
- OxygenConsumption – Verbrauch pro Sekunde unter Wasser.

##### Hunger / Durst (V4 S. 251–252)
- Hunger / MaxHunger / HungerConsumption und Thirst / MaxThirst / ThirstConsumption – Wert, Maximum, Abnahme pro Sekunde.

##### Anpassungszustand (V4 S. 252–253)
- DynamicHeadMaterial / DynamicBodyMaterial / DynamicPantsMaterial / DynamicHandsMaterial / DynamicFeetMaterial – dynamische Materialinstanzen der fünf Teile.
- SourceMaterial – Quellmaterial dafür.
- EquipedHeadMesh / EquipedBodyMesh / EquipedPantsMesh / EquipedHandsMesh / EquipedFeetMesh – aktuell angelegte Meshes (Schreibweise wie im Projekt).
- EquipedBackpackMesh – Rucksack-Static-Mesh.
- HairTypeIndex / HairColorIndex / PantsColorIndex / SkinColorIndex – gewählte Indizes.

##### Kamerazustand (V4 S. 253)
- TargetCameraOffset / TargetCameraLength – Zielwerte für Socket-Offset und Armlänge des CameraBoom.
- IsAimingCamera – Kamera im Zielmodus.

#### 4.3.4 Funktionen (V4 S. 254–264)

##### Zustand (V4 S. 254–255)
- CheckSprint / CheckSwimming / CheckEnergy – Modus prüfen, abhängige Variablen nachführen.
- CheckOxygen / CheckHunger / CheckThirst – Wert prüfen; bei 0 wird Leben abgezogen.
- ChangeHunger / ChangeThirst / ChangeOxygen – Wert ändern.
- LoadCharacterData – Name, Anpassung, Attribute, Behälterinhalte aus dem Spielstand laden.
- UpdateCharacterRotation – Figur relativ zur Kamera drehen.
- InitComponents – Spielerkomponenten initialisieren.
- UpdateWeight – Gesamtgewicht neu berechnen.
- UpdateCamera – Kamerakomponenten aus den Zielwerten aktualisieren.
- Überschrieben aus der Basis: UpdateStateSettings, UpdateWalkSpeed, UpdateTick, MovementModeChanged (z. B. Schwimmen beginnt), InitCharacter.

##### Gegenstände (V4 S. 256–257)
- EquipmentChanged – Reaktion auf Ausrüstungswechsel.
- SelectedItemChanged – Reaktion auf Wechsel im aktiven Hotbar-Slot.
- ItemMainInteraction / ItemSubInteraction – Haupt- bzw. Nebenaktion des aktiven Items starten.
- TryMainInteraction – Hauptaktion je nach Itemtyp verzweigen.
- ContinueMainInteraction – Hauptaktion nach Zeit wiederholen.
- TryUseItem – Verbrauchsgegenstand benutzen.
- ItemUsed → ItemUsed_Server – Verbrauch und Fähigkeit auf dem Server; ausgelöst durch BP_Notify_ItemUsed im richtigen Animationsmoment.
- TryToChangeHotbarSlot / TryToSelectHotbarSlot – Slot wechseln bzw. auswählen.
- BlockUsedSlot – Slot während einer Animation sperren.
- MakeDeathLoot – Beutebehälter beim Tod anlegen.
- UpdateUsableItem – Item-Akteur in der Hand, Attribute und EquipmentStance aktualisieren.
- AttachUsableItemToSocket – Item-Akteur an einen Mesh-Socket hängen.
- TryChargeInteraction – Aufladeaktion starten.
- TryToChangeItemDurability – Haltbarkeit eines Items ändern.
- UpdateFootstepSettings – Schritt-Preset nach angelegten Stiefeln setzen.

##### Kampf (V4 S. 258–259)
- TryAttack (überschrieben) – Angriffsanimation je Haltung starten.
- ContinueAttack – Kombo fortsetzen.
- TraceDealDamage → TraceDealDamage_Server – Ziele per Trace finden und Schaden austeilen; ausgelöst durch BP_Notify_TraceDamage während der Angriffsanimation.
- GetBaseDamage / GetMeleeAttackRange – Grundschaden bzw. Nahkampfreichweite.
- GetImpactSound – Treffergeräusch nach Oberfläche.
- HitBlocked / DamageTaken (überschrieben) – Block- bzw. Trefferanimation je Haltung.
- SetAimingMode / SetAimingCamera – Zielmodus und Zielkamera.
- TryShoot / TryStartShooting / Shoot / ContinueShooting / ResetShootingBlock – Schussablauf mit Munitionsverbrauch und Item-Fähigkeit.
- CheckAmmo / CheckAmmoInContainer – Munition suchen.
- TryReload / Reload – Nachladen mit Animation, Ladungen und Munitionsabzug.
- SpawnShootEffects – Mündungseffekte am Item-Akteur.
- SetBlockingMode – Blockmodus.
- SetChargingMode / SetChargedState / CheckChargeRelease – Aufladen, Bereitschaft, Loslassen mit Animation.
- UpdateCombatStance / ResetCombatStance – Kampfhaltung starten mit Timer, danach zurücksetzen.

##### Werkzeuge (V4 S. 260)
- TryToolInteraction – Werkzeugaktion mit passender Animation.
- StartDigging – Oberfläche prüfen, Grabanimation starten.
- CheckToolHitAnimation – Treffer-Animation des Werkzeugs.
- CompleteDigging → CompleteDigging_Server – Graben abschließen; ausgelöst durch BP_Notify_CompleteDigging.
- GetWoodcuttingDamage / GetMiningDamage – Schaden an Baum bzw. Erzader.
- TryStartFishing / SetFishingState / CheckFishing / TryCatchFish – Angelablauf (Köder-Prüfung, Zustand, Abbruch bei Bewegung, Fang-Animation).

##### Spieler-Interaktion (V4 S. 261)
- FallAsleep / WakeUp – Schlaf- bzw. Aufwach-Animation, Kapselkollision aus/ein.
- CraftingCompleted – Reaktion auf fertiges Rezept.
- PlayerUnpossessed – Spieler verlässt die Figur bzw. das Spiel.

##### Basis-Interaktion (V4 S. 262)
- TryJump → Jump_Server – Sprung je Haltung mit Energiekosten.
- PlayItemSound → PlayItemSound_Server (Multicast) – Item-Sound für alle Clients; ausgelöst durch BP_Notify_PlayItemSound.
- PlayItemSoundAtLocation_Server – Item-Sound an Position.
- Death / CheckFallingDamage (überschrieben) – Todesablauf des Spielers; Fallschaden mit Animation.
- UpdateStance – endgültige Haltung bestimmen.
- DisableInputs – Eingaben sperren, Interaktionsvariablen zurücksetzen.
- DropUsableItem – gehaltenen Gegenstand fallen lassen.
- ResetInteractionStates – Zustände zurücksetzen.

##### Dialog (V4 S. 263)
StartDialogue, FinishDialogue, PlayDialogueReply (überschrieben) – Spielerseite des Dialogs; UpdateTalkingState (überschrieben) blendet die Waffe aus.

##### Anpassung (V4 S. 264)
- CustomizeHead / CustomizeSkinColor / CustomizeHairColor / CustomizePantsColor – per Index aus den Listen wählen.
- CustomizeCharacter – alle Indizes auf einmal anwenden.
Hinweis: OnRep-Funktionen replizieren Ausrüstungs-Meshes und Anpassung an alle Clients.

**Für Ash:**
- Das gesamte Anpassungs- und Ausrüstungs-Mesh-System (HeadMesh … FeetMesh, EquipmentCharacterID, Equiped*Mesh, Customize*, OnRep) setzt den modularen ESRPG-Körper voraus. Ein MetaHuman bringt eigene Körper-/Kleidungskomponenten mit; die Zuordnung „Ausrüstungsitem → sichtbares Mesh“ muss für den MetaHuman-Spieler neu gelöst oder stillgelegt werden, ebenso das Construction Script, das die Standard-Meshes setzt.
- Die Kameravariablen (Default/Aiming/Stance-Offsets, -Längen, -Lag) steuern ausschließlich den CameraBoom der Third-Person-Sicht. Die echte Ich-Perspektive von Ash läuft daneben; beim Umschalten muss UpdateCamera bzw. die Zielwerte so verwaltet werden, dass die Stance-Logik die First-Person-Kamera nicht überschreibt.
- Sauerstoff hängt am BreathPoint-Scene-Component: Seine Position am MetaHuman-Kopf entscheidet, wann Ash als „unter Wasser“ gilt und OxygenConsumption greift.
- Energiekosten (Jump/Attack/Tool/Sprint) und das Erschöpfungsverhalten (IsTired: kein Sprint, kein Sprung) sind fertige Stellschrauben für das Ausdauerkonzept.
- Die Kategorie „Anims settings“ ist der Ort, an dem der MetaHuman retargetierte Montagen braucht; Ash liefert diese über DT_AshAnimations_Player.

---

### 4.4 Arbeit mit Animationen

#### 4.4.1 Anim Notifies (V4 S. 265)
Notifies rufen während einer Animation Funktionen auf: Zustände setzen, Schaden austeilen, Schritte auslösen usw. Zwei Engine-Grundklassen:
- AnimNotify – Einzelereignis zu einem Zeitpunkt; überschreibbar sind Namensfunktion und Auslösefunktion.
- AnimNotifyState – Zeitraum mit Beginn-, Ende- und Tick-Funktion, alle überschreibbar.
Ein Notify kann an jeder Stelle der Animation liegen.

#### 4.4.2 Projekt-Notifies (V4 S. 266–270)
Jedes Notify ruft eine Interface-Funktion auf; die Figur muss die jeweilige Funktion implementieren, sonst passiert nichts.

Einzel-Notifies:
- BP_Notify_CompleteDigging – schließt das Graben ab; braucht CompleteDigging_BPI aus BPI_PlayerCharacter.
- BP_Notify_Footstep – löst einen Schritt aus; braucht eine konfigurierte BP_FootstepComponent. Parameter: FootstepType (Art des Auftretens), PlaySound (Sound ja/nein), IsLeftFoot (links/rechts), FootIndex (Index des Beins auf der jeweiligen Seite, für mehrbeinige Tiere).
- BP_Notify_ItemUsed – Item-Verbrauch abschließen; braucht ItemUsed_BPI (BPI_PlayerCharacter).
- BP_Notify_PlayItemSound – Sound des aktiven Hotbar-Items nach Name; braucht PlayItemSound_BPI (BPI_Character). Parameter: SoundName.
- BP_Notify_Reload – Nachladen ausführen; braucht Reload_BPI (BPI_Character).
- BP_Notify_SetChargedState – Aufladezustand setzen; braucht SetChargedState_BPI (BPI_Character). Parameter: NewCharged.
- BP_Notify_Shoot – Schuss auslösen; braucht Shoot_BPI (BPI_Character). Parameter: AimedShoot (gezielter Schuss).
- BP_Notify_TraceDamage – Schaden per Trace austeilen; braucht TraceDealDamage_BPI (BPI_Character).

Zeitraum-Notifies:
- BP_NotifyState_BlockUsedSlot – sperrt den aktiven Hotbar-Slot für die Dauer; braucht BlockUsedSlot_BPI (BPI_PlayerCharacter).
- BP_NotifyState_CheckChargeReleasing – prüft und löst die Aufladeaktion aus; braucht CheckChargeRelease_BPI (BPI_Character).
- BP_NotifyState_InteractionState – setzt einen Interaktionszustand für die Dauer; braucht SetInteractionState_BPI (BPI_Character). Parameter: InteractionState, UpdateByTick (Zustand jeden Tick erneut setzen).
- BP_NotifyState_ContinueAttack – prüft Kombo-Fortsetzung; braucht ContinueAttack_BPI (BPI_Character). Parameter: NextAnim (nächste Angriffsanimation).
- BP_NotifyState_ContinueShooting – prüft Dauerfeuer; braucht ContinueShooting_BPI (BPI_Character). Parameter: NextAnim.
- BP_NotifyState_OverrideWalkSpeed – überschreibt die Geschwindigkeit für die Dauer; braucht OverrideWalkSpeed_BPI (BPI_Character). Parameter: OverridedWalkSpeed, OverridedInterpWalkSpeed.
- BP_NotifyState_SetWeaponSocket – hängt das aktive Item für die Dauer um; braucht SetWeaponSocket_BPI (BPI_Character). Parameter: StartWeaponSocket (Socket zu Beginn), EndWeaponSocket (Socket am Ende).

**Für Ash:**
- Schaden, Schritte, Item-Verbrauch, Kombos und Zustandswechsel hängen vollständig an diesen Notifies. Beim Retargeting auf das MetaHuman-Skelett müssen sie in jeder Sequenz erhalten bleiben (oder neu gesetzt werden), sonst trifft das Schwert nicht, Schritte bleiben stumm und Slots werden nicht gesperrt.
- Schwertkombos laufen über BP_NotifyState_ContinueAttack mit NextAnim; die dort referenzierten Animationen müssen die retargetierten Fassungen sein.
- BP_NotifyState_SetWeaponSocket und AttachUsableItemToSocket setzen voraus, dass die Waffen-Sockets (Hand, Rücken/Hüfte) auf dem MetaHuman-Skelett existieren.

#### 4.4.3 Anim Blueprint (V4 S. 271–278)
Grundaufbau: Im Event Graph werden BlueprintInitializeAnimation (Referenz auf die eigene Figur holen) und BlueprintUpdateAnimation (jeden Tick vor dem Blending alle Zustandswerte lesen) überschrieben. Die Funktion UpdateVariables sammelt die Werte und verteilt sie auf drei Teilfunktionen:
- UpdateStateVariables – lebt/tot, Haltung je nach Waffe usw.
- UpdateMovementVariables – Bewegungsmodus, Geschwindigkeit, Richtung.
- UpdateAimOffset – Kopf-/Blickrichtung zur Kamera.

MainStateMachine (Bewegung): Idle / Move am Boden → nach Sprung Jump_Cycle bis zur Landung → Jump_End → zurück zu Idle / Move. Im Wasser Swimming bis zum Verlassen; Tod im Wasser führt nach Idle_Water_Death. Ergebnis wird als MainPose zwischengespeichert.

Oberkörper: Am Boden wird die Endpose aus Oberkörper-Blend und MainPose zusammengesetzt; schwimmend oder in der Luft zählt nur die MainPose. Der Oberkörper-Blend wählt die Animation nach gehaltenem Item und blendet zusätzlich Kopf und Arme. StanceStateMachine: ohne Item Zustand Common; bei Änderung der Variable Stance sofortiger Sprung nach StanceSelector, der in den passenden Haltungszustand verzweigt (Beispiel: Nahkampfwaffe ausgewählt → Common > StanceSelector > Weapon). Aus Weapon geht es bei IsBlocking nach Blocking und automatisch zurück. Ergebnis als StancePose zwischengespeichert. Abschließend Blend mit Aim Offset und getrennt pro Hand.

Montagen: Interaktionsanimationen (Angriff, Item benutzen …) werden aus den Charakter-Blueprints gestartet, jede in einem festen Slot. Einstellungen liegen im Struct STR_AnimMontagePlayData:
- Anim – Sequenz.
- SlotName – Zielslot.
- BlendInTime / BlendOutTime – Ein-/Ausblendzeit.
- InPlayRate – Abspielrate.
- LoopCount – Wiederholungen.
- BlendOutTriggerTime – Zeit vor dem Ende, ab der ausgeblendet wird.
- InTimeToStartMontageAt – Startzeit innerhalb der Sequenz.

Slots und ihr Blend-Verhalten:
- DefaultSlot – kein Blend mit anderem; Ganzkörper-Animation unabhängig vom Zustand.
- StateSlot – blendet nach der MainPose.
- UpperBody – Oberkörper; für Aktionen in Bewegung wie Holzhacken oder Angriff.
- Blocking – Oberkörper während des Blockens; Block-Treffer-Animationen.
- Shooting – Oberkörper während des Schießens.

**Für Ash:**
- Ein eigenes Anim Blueprint für den MetaHuman muss dieselben Variablen aus BP_Character_Player lesen (Stance, IsBlocking, IsAlive, Bewegungsmodus …) und dieselben fünf Slot-Namen anbieten; sonst laufen die vom Charakter gestarteten Montagen ins Leere.
- UpdateAimOffset (Kopfdrehung zur Blickrichtung) ist in der echten Ich-Perspektive der Teil, der mit der First-Person-Kamera abgestimmt werden muss.
- Für Schwert-only genügt im ersten Schritt der Pfad Common → StanceSelector → Weapon → Blocking; Shooting-Slot und Bogen-/Schusspfade bleiben vorerst ungenutzt.

#### 4.4.4 Charakteranimationen (V4 S. 279–280)
Das Multicast-Event PlayAnimation spielt Interaktionsanimationen bei allen Spielern synchron als dynamische Montage im angegebenen Slot; die Daten kommen als STR_AnimMontagePlayData. Je nach Figurentyp (Untoter, Mensch, Spieler) sind unterschiedliche Animationssätze hinterlegt, austauschbar in den Settings-Variablen der jeweiligen Figur; die Quelle zeigt als Beispiel die Auswahl der Angriffsanimation nach Haltung.

**Für Ash:** Die Animationsauswahl ist pro Figur und pro Haltung variabel; der MetaHuman-Spieler braucht für jede genutzte Haltung einen eigenen retargetierten Satz, NPC-Typen behalten ihre eigenen.

---

### 4.5 Künstliche Intelligenz

#### 4.5.1 Beschreibung (V4 S. 281–282)
Die KI basiert auf Behavior Trees. Alle NPCs nutzen Controller der Klasse BP_AIController_Detour; dieser initialisiert das Blackboard BB_Base und startet über RunAI der Figur den Baum. Der Baum kommt aus DefaultBehaviorTree der Figur oder, falls dort gesetzt, aus den Spawn-Einstellungen des Spawnpunkts. Hinweis der Quelle: BP_AIController_Detour umgeht Hindernisse; wer das nicht braucht, kann in den Class Defaults der Figur BP_AIController_Base wählen.
Verhaltenslogik aus BP_Character_Base: Figuren stufen andere als neutral, Bedrohung oder Feind ein. Ist eine Figur IsAggressive und CanAttack, greift sie erkannte Bedrohungen automatisch an; kann sie nicht angreifen, aber CanBeScared, flieht sie. Der erste Patrouillenpunkt wird an der Figur gesetzt und zu Spielbeginn bzw. beim Spawn angesteuert.

#### 4.5.2 Blackboard (V4 S. 283)
Schlüssel in BB_Base:
- IsEnabledAI – Baum aktiv.
- IsAlive – lebt.
- GuardLocation – Wachpunkt.
- TargetLocation – Zielpunkt der Bewegung.
- TargetActor – verfolgter Akteur.
- ThreatActor – Hauptbedrohung.
- PatrolPoint – aktueller Patrouillenpunkt.
- IsScared – verängstigt.
- SelfActor – eigene Figur.
- TargetIsAttacking – Ziel greift gerade an.
- DistanceToTarget / DistanceToGuardLocation – Abstände.
- TargetIsBlocked – Ziel durch Hindernis verdeckt.
- CurrentOrder / OrderTarget / OrderLocation – Befehl mit Zielakteur und Zielort.
- CheckChasingDistance – Abstand zum Wachpunkt während der Verfolgung prüfen.
- ChasingDistance – Verfolgungsdistanz.

#### 4.5.3 Patrouillenpunkte (V4 S. 284)
BP_PatrolPoint im Level platzieren; an jedem Punkt lassen sich Folgepunkte eintragen, aus denen die Figur zufällig den nächsten wählt. Rund um den Punkt macht die Figur kleine Bewegungen; mit gesetzter Variable Guard hält sie stattdessen die Position. Nach einigen Bewegungen oder einer Wartezeit geht es zum nächsten Punkt, falls vorhanden. Der Startpunkt wird pro Figur in den KI-Einstellungen gewählt.

#### 4.5.4 Spawnpunkte (V4 S. 285)
BP_SpawnPoint im Level platzieren und konfigurieren: Anzahl der Figuren, Respawn-Zeit, Spawn-Radius und weitere Werte. Ein Spawnpunkt ist zugleich Patrouillenpunkt mit allen Patrouillen-Einstellungen; gespawnte Figuren nehmen ihn als ersten Patrouillenpunkt. Über die Spawn-Einstellungen kann außerdem der Verhaltensbaum der Figur überschrieben werden (siehe 4.5.1, SetSpawnSettingsAI).
Optimierung: Der Punkt kann so eingestellt werden, dass er nur spawnt, wenn ein Spieler im Aktivierungsbereich ist – dafür IsActivated abwählen und ShouldCheckActivation anwählen. Zusätzlich kann die Aktivierung an Spieler- und Spiel-Tags geknüpft werden.

**Für Ash:**
- Die Regel „Gegner spawnen nur nahe Spielern“ ist mit IsActivated = aus und ShouldCheckActivation = an direkt abgedeckt; der Aktivierungsradius wird pro Spawnpunkt eingestellt.
- Ein Despawn lebender Gegner bei Entfernung beschreibt V4 nicht; das muss in V5 bzw. im Blueprint geprüft oder selbst ergänzt werden.
- Die Tag-Bedingung erlaubt, Spawner an Fortschritt zu koppeln (z. B. erst nach einem Quest-Tag aktiv).

#### 4.5.5 Behavior Trees (V4 S. 286)
BT_Base ist der Einstiegsbaum für einfache Figuren (Krabben, Ratten) und einfache Nahkämpfer (Skelette, Wölfe, Bären), die Ziele verfolgen und angreifen. Das Verhalten wird aus dem Zustand von BB_Base abgeleitet: Gibt es eine Bedrohung oder nicht, gibt es einen Befehl? Hinweis: BT_Base bindet standardmäßig den kompletten BT_Base_Melee ein.

##### 4.5.5.1 Tasks (V4 S. 287–289)
Aktive Tasks:
- BP_AI_Task_MoveToTarget – zu Zielort oder Zielakteur gehen.
- BP_AI_Task_MoveToRandomLocation – zufälligen erreichbaren Punkt im Radius ansteuern.
- BP_AI_Task_MoveStrafe – um das Ziel herum bewegen.
- BP_AI_Task_MoveBack – vom Ziel zurückweichen.
- BP_AI_Task_PatrolPointMoves – um den Patrouillenpunkt herumlaufen.
- BP_AI_Task_RunAway – bei IsScared von der Bedrohung weglaufen.
- BP_AI_Task_ClearOrder – Befehl löschen.
- BP_AI_Task_UpdateThreat – Bedrohungen prüfen, ThreatActor in Figur und Blackboard setzen.
- BP_AI_Task_TryTaunt – Spott-Animation.
- BP_AI_Task_Chicken_FindFood – Huhn/Hahn/Küken geht zum Futterplatz und frisst.
- BP_AI_Task_Rooster_FindHen – Hahn sucht Henne zur Paarung.
- BP_AI_Task_Pig_FindFood / BP_AI_Task_Pig_FindMud / BP_AI_Task_Pig_FindCoop – Schwein frisst am Trog, suhlt sich, geht zur Paarung in den Stall.
- BP_AI_Task_Swine_FindPig – Sau sucht Eber.

Veraltet (durch Services ersetzt): BP_AI_Task_ShouldWalk → BP_AI_Service_ShouldWalk; BP_AI_Task_ShouldRun → BP_AI_Service_ShouldRun; BP_AI_Task_TryAttack → BP_AI_Service_Action_Attack; BP_AI_Task_TryBlock → BP_AI_Service_Action_Block; BP_AI_Task_TryCharge → BP_AI_Service_Action_BowCharge; BP_AI_Task_TryReleaseCharge → BP_AI_Service_Action_BowRelease; BP_AI_Task_TryShoot → BP_AI_Service_Action_Shoot; BP_AI_Task_PlayAFK → BP_AI_Service_PlayAFK; BP_AI_Task_TryTaunt wird zusätzlich als veraltet geführt.

##### 4.5.5.2 Decorators (V4 S. 290–291)
Decorators prüfen Bedingungen an Zweigen und Tasks und können diese bei Zustandswechsel abbrechen.
- Blackboard Based Condition – Engine-Decorator, prüft einen Blackboard-Wert.
- BP_AI_Decorator_InRange – Ziel (Akteur oder Ort) innerhalb/außerhalb einer Distanz.
- BP_AI_Decorator_InSight – Ziel in Sicht / außer Sicht.
- BP_AI_Decorator_Chicken_FindFood – NeedToFindFood des Huhns; nur für den zugehörigen Task.
- BP_AI_Decorator_Rooster_FindHen – NeedToFindHen des Hahns.
- BP_AI_Decorator_Pig_FindFood / _Pig_FindCoop / _Pig_FindMud – NeedToFindFood, NeedToFindCoop, NeedToFindMud des Schweins.
- BP_AI_Decorator_Swine_FindPig – NeedToFindPig der Sau.
- BP_AI_Decorator_CheckInteractionState – Interaktionszustand des Ziels prüfen.
- Veraltet: BP_AI_Decorator_CheckChase (Abstand Ziel–Wachpunkt, Ziel löschen) und BP_AI_Decorator_CheckTarget (Ziel tot → löschen), beide ersetzt durch BP_AI_Service_CheckTarget.

##### 4.5.5.3 Services (V4 S. 292–293)
Services laufen, solange ihr Zweig aktiv ist, und aktualisieren Blackboard-Werte per Tick.
- BP_AI_Service_Action_Base – Elternklasse für Aktionen (Angriff, Block, Schuss, Nachladen, Spezialangriff) mit Reichweiten-, Sicht- und Cooldown-Prüfung.
- BP_AI_Service_Action_Attack – Distanz und Sicht prüfen, dann TryAttack.
- BP_AI_Service_Action_Block – zusätzlich prüfen, ob das Ziel angreift, dann TryBlock.
- BP_AI_Service_Action_BowCharge / BP_AI_Service_Action_BowRelease – Bogen spannen (TryCharge) bzw. lösen (TryRelease).
- BP_AI_Service_Action_Shoot – TryShoot.
- BP_AI_Service_Action_Reload – bei leerer Fernwaffe TryReload.
- BP_AI_Service_CheckOrderTarget – Befehlsziel tot → Befehl löschen.
- BP_AI_Service_CheckTarget – Ziel tot oder außerhalb der Verfolgungsdistanz → Ziel löschen.
- BP_AI_Service_CheckTargetIsBlocked – setzt TargetIsBlocked, wenn ein Hindernis dazwischen liegt.
- BP_AI_Service_ChickWalk – nur im Küken-Baum, Root-Motion-Laufanimation.
- BP_AI_Service_PlayAFK – Leerlaufanimation.
- BP_AI_Service_ShouldRun / BP_AI_Service_ShouldWalk – MaxWalkSpeed auf RunSpeed bzw. WalkSpeed setzen.
- BP_AI_Service_UpdateGuardLocation – GuardLocation ins Blackboard schreiben.
- BP_AI_Service_UpdateTargetIsAttacking – TargetIsAttacking aktualisieren.

##### 4.5.5.4 Basisverhalten (V4 S. 294)
Drei Hauptbäume: BT_Base_Melee (normale Figuren und Nahkämpfer), BT_Base_Ranged (Menschen mit Schusswaffen), BT_Base_Bow (Menschen und Untote mit Bogen). Ablauf der Wurzel:
1. KI aktiv? → einer der Zweige 2, 3 oder 7.
2. Befehl vorhanden? → Orders-Unterbaum.
3. Bedrohung vorhanden? → Zweig 4, 5 oder 6.
4. Bedrohung ist Ziel? → Combat-Unterbaum.
5. Verängstigt? → Scared-Unterbaum.
6. Bedrohungen neu prüfen; keine mehr in der Nähe → aktuellen Zweig abbrechen.
7. Keine Bedrohung → Calm-Unterbaum.

##### 4.5.5.5 Befehlsverhalten (V4 S. 295–296)
BT_Sub_Orders_Melee_Base, BT_Sub_Orders_Ranged_Base, BT_Sub_Orders_Bow_Base behandeln die Befehlstypen:
1. MoveToLocation – zum Zielort gehen.
2. FollowTarget – dem Zielakteur folgen.
3. AttackLocation – zum Zielort gehen; erkannte Feinde → Combat-Unterbaum.
4. AttackTarget – zum Zielakteur gehen; sobald erkannt → Combat; andere Bedrohungen werden ignoriert.
5. GuardTarget – Zielakteur begleiten; Feinde → Combat.
6. HoldPosition – Position halten; Feinde → Combat, aber keine Verfolgung.

##### 4.5.5.6 Kampfverhalten (V4 S. 297)
BT_Sub_Combat_Melee_Base, BT_Sub_Combat_Ranged_Base, BT_Sub_Combat_Bow_Base. Ist die Figur IsAggressive und CanAttack, wird die Bedrohung zum Ziel und bis zu dessen Tod verfolgt; Abbruch, wenn das Ziel zu weit flieht oder die Figur sich zu weit von GuardLocation entfernt. Ablauf:
1. Ziel vorhanden? → Zweig 2–5, sonst Abbruch.
2. Cooldown prüfen, bei passender Distanz Spott-Animation.
3. Befehl HoldPosition → Position halten, angreifen, wenn möglich.
4. Ziel in Nahdistanz → von Laufen auf Gehen wechseln, angreifen, wenn möglich.
5. Sonst laufend zum Ziel bewegen.

##### 4.5.5.7 Angstverhalten (V4 S. 298)
BT_Sub_IsScared: Figur kann nicht angreifen, aber erschrecken → flieht eine bestimmte Strecke.
1. IsScared? → Zweig 2–3, sonst Abbruch.
2. Von der Bedrohung weglaufen.
3. Bedrohungen prüfen; keine mehr → abbrechen.

##### 4.5.5.8 Ruheverhalten (V4 S. 299–300)
BT_Sub_NoThreat:
1. Keine Bedrohung? → Zweig 2 oder 5, sonst Abbruch.
2. Patrouillenpunkt vorhanden? → Zweig 3 oder 4.
3. In Reichweite des Punkts → herumlaufen.
4. Zu weit weg → zum Punkt gehen.
5. Kein Patrouillenpunkt → Zweig 6 oder 7.
6. In Reichweite von GuardLocation → herumlaufen.
7. Zu weit weg → zum Wachpunkt gehen.

##### 4.5.5.9 Besondere Verhalten (V4 S. 301)
Komplexere Figuren nutzen eigene Bäume mit angepassten Unterbäumen; Beispiel BT_Rooster mit Zweigen für Futter- und Paarungssuche sowie modifizierten Combat- und Orders-Bäumen.

**Für Ash (4.5.5 gesamt):**
- Schwert-Gegner im ersten Ausbauschritt brauchen nur BT_Base bzw. BT_Base_Melee mit den Unterbäumen Orders/Combat/IsScared/NoThreat; Ranged- und Bow-Varianten bleiben vorerst unberührt.
- V5 führt laut Aufgabenstellung umbenannte „dynamische“ Bäume; die hier beschriebene Zweigstruktur und die Service-/Decorator-Klassen sind die Grundlage, auf die sich diese Umbenennung bezieht – beim Lesen der V5-Doku die Namen gegenprüfen.
- Die als veraltet markierten Tasks und Decorators nicht in eigene Bäume übernehmen; stattdessen die genannten Services verwenden.

---

### 5 Projekteinstellungen

#### 5.1 Kollision (V4 S. 302)
Das Projekt definiert mehrere eigene Kollisionstypen für seine Systeme; sie liegen in den Project Settings unter Collision. Die konkreten Kanäle stehen nur im Screenshot, nicht im Text.

**Für Ash:** Eigene Kanäle/Profile aus ESRPG müssen bei jeder Projektmigration mitwandern (DefaultEngine.ini), sonst scheitern Traces für Schaden, Interaktion und Bauen stumm.

#### 5.2 Steuerung (V4 S. 303)
Tastenbelegungen liegen in den Project Settings unter Input (V4-Stand). Inhalt nur als Screenshot.

**Für Ash:** Für die Umschalttaste der Ich-Perspektive und sonstige Zusatzeingaben prüfen, ob V5 noch das klassische Input-Mapping oder Enhanced Input verwendet, bevor Belegungen ergänzt werden.

#### 5.3 KI-Navigation (V4 S. 304)
Die Einstellungen für dynamisch aktualisiertes Navmesh liegen in den Project Settings unter Navigation Mesh und Navigation System. Inhalt nur als Screenshot.

**Für Ash:** Zusammen mit dem Navigation Invoker (4.2.7) die Voraussetzung dafür, dass KI auf der großen Karte ohne vorgebackenes Navmesh läuft.

#### 5.4 Plugins (V4 S. 305)
Laut V4 muss das Plugin Apex Destruction aktiviert sein.

**Für Ash:** V4-Angabe; für UE 5.8 prüfen, welches Zerstörungs-Plugin V5 tatsächlich voraussetzt, bevor ein Plugin aktiviert wird.

#### 5.5 Steam (V4 S. 306)
Für Sitzungssuche über Steam ist das Plugin Online Subsystem Steam zu aktivieren, und Config/DefaultEngine.ini braucht folgende Einträge (sinngemäß):
- Abschnitt [/Script/Engine.GameEngine]: NetDriverDefinitions mit GameNetDriver auf OnlineSubsystemSteam.SteamNetDriver und Fallback OnlineSubsystemUtils.IpNetDriver.
- Abschnitt [OnlineSubsystem]: DefaultPlatformService = Steam.
- Abschnitt [OnlineSubsystemSteam]: bEnabled = true, SteamDevAppId = 480 (Steams öffentliche Test-App-ID).
- Abschnitt [/Script/OnlineSubsystemSteam.SteamNetDriver]: NetConnectionClassName = OnlineSubsystemSteam.SteamNetConnection.

**Für Ash:** Für den Koop-Test über Steam reichen diese Einträge mit der Test-ID 480; eine eigene App-ID ist erst für eine Veröffentlichung nötig.

---

### Schlussbemerkung zur Quelle
Gelesen wurden die Seiten 219 bis 306 vollständig. Keine Seite fehlte, aber mehrere Seiten tragen im Text nur Überschrift oder einen Satz, weil ihr Inhalt aus Screenshots besteht: S. 226 (Rest der Impuls-Variablen), S. 239 (Hearing-Panel), S. 247 (Liste der Animationsvariablen), S. 278 (Shooting-Slot), S. 282 (Fortsetzung Patrouillenpunkt), S. 296 und S. 300 (letzte Listenpunkte), S. 302–304 (Kollisionskanäle, Tastenbelegung, Navigationswerte). Diese Details müssen bei Bedarf direkt im Projekt nachgesehen werden.
