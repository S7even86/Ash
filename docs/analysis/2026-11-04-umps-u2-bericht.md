# Bericht: Kapitel U2 „Aufräumen und übernehmen“ (UMPS-Umzug)

Datum: 2026-11-04 · Bezug: [Übergabe U2](2026-11-04-umps-u2-uebergabe.md), [Bericht U1](2026-11-04-umps-u1-bericht.md), [Entscheidung 0011](../decisions/0011-umps-als-grundlage.md) · Handtest: [Liste](../tests/2026-11-04-umps-u2-handtest.md)

Stand: **fertig.** Handtest nach zwei Runden bestanden, 10 von 10 (04.11. spät). Alles in `H:\ASH`, gepusht nach `s7games/Ash` bis `0cf19e9` (Löschen) und einem Nachtrag zu `WIEDERHERSTELLEN.md`.

## Urteile (Grundlage)
- Grobe Liste mit 59 Gruppen (Seite ELrjXhrqvTif86z2vSrckP), dann Feinurteile zu 68 Teilen und 12 Fragen (Seite JU9RvGAf1CoMprwbNeQTVC), zuletzt 5 Schlussfragen (TBHAVp2v1YhJESCiX8R4yY) und der Ordner-Plan (WyN2e9dypD7y2y93v1NXds). Alle Antworten liegen in den Datenbanken dieser Seiten.
- Dreifach geprüft (S7even wollte das so): erst mein Entwurf, dann ein Gegenprüfer, der jede Behauptung an den Projektdateien nachgeprüft hat, zuletzt ein frischer Schlussprüfer. Ergebnis und beide Berichte liegen im Notizordner des Umzugs-Chats (`u2-ergebnis-endfassung.md`, `u2-kritik-1.md`, `u2-schlusspruefung.md`).
- Was die Prüfung verhindert hat:
  - **Ofen:** Der herstellbare Ofen ist `BP_Rafinery_Furnace`, also hätte „Rafinery raus“ den Ofen gelöscht.
  - **Brennstoff:** `BPC_BasicFuelSystem` ist der Tank der Autos, nicht der Brennstoff der Fackeln.
  - **Strom:** Jedes Hausteil und der Spielmodus rufen das Stromsystem auf.
  - **Banditen:** Sie laden AK47 und M4 und werfen Granate und Blendgranate.
  - **Bogen und Inventar** hängen an Teilen der Feuerwaffen-Gruppe.
  - **Deko-Ordner:** „Demo/Harvestables“ trägt alle Felsen und Bäume.
  - **Auto-Material:** `Car01/MF_NormalStrength` steckt in `M_Master` und damit in fast allen Materialien.
- Antworten von S7even, die vom Vorschlag abweichen:
  - **Fahne:** Bauen erst nach E-Halten an der Fahne (wie bei UMPS).
  - **Schlösser:** Schlüssel und Zahlenschloss gibt es beide.
  - **Wetter:** Der UMPS-Wettermanager wird mit Ultra Dynamic Sky aufgerüstet. Das ersetzt den Beschluss vom 27.10.
  - **Verdacht:** Die Verdachts-Stufe bekommen Banditen und Tiere.
  - **Fortschritt:** Die Gesamt-Stufe bleibt und gibt Punkte, die Fertigkeitsbäume gehen je Waffentyp.
  - **Sätze:** Die englischen Sätze bleiben, weil später ohnehin mehr Sprachen kommen.
  - **Karten:** Die Vorführ-Karten bleiben im UMPS-Ordner. Was in ihnen steht, wird erst später gelöscht.
  - **Wüste:** Kakteen und Palmen bleiben.
  - **Namen:** Alles, was nicht unseren Namen trägt, wird ersetzt. Der Ladebildschirm wird in U4 durch einen eigenen ersetzt.
- Teile mit „Verstehe ich nicht“ wurden nicht angefasst. Sie werden in ihrem Kapitel neu erklärt.

## Gebaut (H:\ASH, Commits 46ef713 bis bfe4a66)
- **Ordner nach dem abgenickten Plan:**

  | Was | Neuer Ort |
  |---|---|
  | Kern: Spielmodus, Controller, Spielfigur, GameInstance, Bauteile, Schnittstellen, Strukturen, Listen, Tabellen, Daten, Speichern | `Ash/Core` |
  | Kamera und Klettern | `Ash/Systems` |
  | Gegner-KI und Animations-Auslöser | `Ash/Characters` |
  | Alles in der Hand | `Ash/Items/Holdable` |
  | Bauen | `Ash/Buildings/Blueprints` |
  | Welt und Umwelt | `Ash/World` |
  | Fenster | `Ash/UI` |
  | Boden-Arten | `Ash/Shared/PhysicalMaterials` |
  | Material-Werte | `Ash/Shared/ParameterCollection` |
  | Großordner Assets, Demo, Animations, Audio (rund 7,5 GB) | `Ash/Shared/BaseAssets` |
  | Startkarte und Lobby | `Ash/World/Maps` |

  Die Großordner stehen in `.gitignore` und sind in `H:\ASH_Sicherung` gesichert.
- **Namen:**
  - `BP_GameInstance_UMSP` heißt jetzt `BP_AshGameInstance`.
  - 20 Assets mit UM-Kürzeln heißen jetzt Ash plus Zweck, zum Beispiel `BPC_UMQS_DialoguePlayerComponent` → `BPC_AshDialoguePlayer` und `BFL_UMSE` → `BFL_Ash`.
- **Umleitungen:** In `Config/DefaultEngine.ini` steht unter `[CoreRedirects]` jeder alte Pfad mit seinem neuen Pfad (rund 200 Zeilen). Sie werden erst entfernt, wenn alle Verweise neu gespeichert sind.
- **Config:**
  - Der Spielmodus zeigt auf `SurvivalGamemode` (vorher auf den Ordner `ThirdPersonBP`, den es nicht gibt).
  - GameInstance, Startkarte, Ton-Mix und Ladebilder zeigen auf die neuen Pfade.
  - Die Editor-Startkarte ist `L_AshTests`.
- **Sichtbare UMPS-Spuren entfernt:**
  - Fenstertitel „UMSE V1.0 | Dreamrise Studios“ → „Ash“, Firma „S7 Games“, Copyright, Homepage, Kontakt, Ausgabeordner
  - fünf Werbe-Tipps im Ladebildschirm, zehn tote Nativize-Einträge
  - Startbild durch das Ash-Startbild ersetzt
  - `W_Watermark`, `W_Promo`, `W_Credits` und `W_WelcomeInfo` sind ausgeblendet (Klassen-Vorgabe „Collapsed“).
  - Das UMPS-Logo ist durch ein leeres Bild ersetzt.
- **Testkarte** `/Game/Ash/World/Maps/L_AshTests`:
  - Grundlage ist eine Kopie von `L_Showcase`, die Wüste ist drin.
  - 246 moderne Teile sind aus der Kopie entfernt: Auto-Wracks, Strommasten, Zelte, Container, Sperren, Recycler, Gasquellen, Airdrop, Schilder, Sprengfässer, Waffenkisten.
  - **Platz 1 Timber Wall** mit blauem Schild, Werkbank und Prüfpunkt `AshT_1_TimberWall_P`.
  - Die Original-Karten sind unverändert.

## Entscheidungen
- **Verschieben ohne Umsortieren:** Ganze Ordner ziehen um, innen bleibt alles, wie es ist. Das Einsortieren der Großordner in die Ash-Ordnung passiert erst in ihrem Kapitel (S7even, Ordner-Plan).
- **Dialoge bleiben vorerst am alten Ort:** Das Plugin `UMSEDialogueEditor` nennt `BPO_DialogueBase` fest im C++ (`UMSEDialogueEditorSettings.cpp:8`). Die Dialoge ziehen mit dem Ersatz des Dialog-Editors um.
- **Kartennamen bleiben** (`L_Lobby`, `L_Redirector`), nur ihr Ort ist neu. Blueprints öffnen Karten über den Namen als Text, deshalb wären neue Namen Handarbeit in rund zehn Blueprints. Die Lobby-Fenster werden in U4 ohnehin ersetzt. **Abweichung vom Ordner-Plan**, S7even bestätigt sie im Handtest.
- **AdvancedSessions bleibt**, Entscheidung in U5. Heute nutzt es kein Inhalt, die Lobby läuft mit den Engine-Knoten, und Steam ist nicht eingerichtet. Lizenz MIT (Joshua Statzer).

## Gelernt
- **Weiche Verweise** (Pfade als Text, etwa Untertitel, Gegenstands-Modelle in `DT_ItemData` oder Ladebilder) zieht `rename_directory` nicht immer mit. Der Validator meldet dann „soft references a missing package“. Abhilfe sind CoreRedirects mit `MatchSubstring` je Ordner.
- **Umbenennen ohne Weiterleitung:** `rename_asset` legt keine Weiterleitung an, wenn alle Verweise geladen sind. Einige Blueprints hielten trotzdem den alten Namen. Nach dem Neustart brachen dadurch Schnittstellen- und Struktur-Knoten (Interaktion, Dialog, Musik, Controller). Abhilfe: Package-, Object-, Class- und StructRedirects je Asset, danach neu kompilieren und speichern.
- **Rückfrage „Config/Quellcode braucht Find/Replace“:** Unreal fragt nach, wenn der Name eines Assets in der geladenen Config oder in Plugin-C++ steht. Ohne Menschen wird das abgebrochen. Weg: die Config auf der Festplatte ändern, den Editor neu starten, dann verschieben.
- **Alte Vollkopien:** Bei Skelett-Modellen mit Import-Daten bleibt die alte Datei am alten Ort liegen. Sie ist im Speicher „ungespeichert“ und nicht speicherbar („Illegal reference to private object: AssetImportData“). Die neue Kopie ist richtig. Beim Beenden heißt es dann „Don't Save“.
- **Absturz:** `duplicate_asset` einer Karte und danach `load_level` derselben Karte im selben Skript bringt den Editor zum Absturz („World Memory Leaks“). Kopieren und Laden gehören in zwei Aufrufe, mit einem Neustart dazwischen.
- **Speicher:** Große Ordner nur einzeln und nach einem Neustart verschieben. Beim Umzug von Items, Weapons und Vehicles fiel der freie Arbeitsspeicher auf 1,1 GB.
- **Kollisions-Kanäle:** UMPS und das alte Ash nummerieren eigene Kanäle verschieden (UMPS: 2 = Water, 3 = Interactable; altes Ash: 2 = FoliageChecker, 6 = Water). Wer Ash-Teile aus G:\Game holt, ordnet sie neu zu. Die Nummern 1–5 bleiben, neue Kanäle kommen ab 6 dazu. Das Preset `WaterBodyCollision` ist in H:\ASH auf Overlap für Interactable gestellt. Davon hängen Wasser-Erkennung und Temperatur ab, also beim Config-Umbau nicht anfassen.
- **Temperatur in UMPS:** Sie wirkt nur, wenn an der Spieler-Komponente „Enable Toxicity“ an ist (die Prüfung sitzt im Gift-Zweig). Jede Karte braucht den Wettermanager. Kleidung, Wetter und Feuer werden gesetzt, aber nicht eingerechnet. Im Koop trifft die Temperatur nur den Gastgeber. Das ist für U6 vermerkt.

## Fehler
- **Handtest Runde 1:** 7 von 10. Der Fenstertitel stand als „Ash Ash“ da, weil `ProjectDebugTitleInfo` angehängt wird. Er ist jetzt leer (9f906e7). Esc beendet im Editor das Play, deshalb wird das Pausenmenü im Standalone getestet. Den Dialog hat S7even mit Dave statt Joe geprüft. In Runde 2 passten alle drei.
- **Editor-Absturz beim Laden der frisch kopierten Testkarte.** Nichts verloren, die Kopie war noch nicht gespeichert. Danach Kopieren und Laden getrennt.
- **Gebrochene Blueprints nach dem Umbenennen,** bei der Play-Probe gefunden. Mit Umleitungen und Neu-Kompilieren behoben, alle neun kompilieren fehlerfrei.
- **Fehler aus dem Original:** `BP_AIBase` meldet „Message node SetGlobalTimeDilationForTime must have a valid target“ (Zeitlupe beim Kill). Der Graph ist identisch mit dem Stand aus U1, der Fehler steckt also im Original-UMPS. Deshalb fragt Play bei jedem Start nach („Play in Editor“ klicken). Gehört zu k_zeitlupe in U6.
- **Kaputte Datei aus dem Original:** `U_assets.uasset` war unlesbar, sie ist beim Umzug weggefallen.

## Offen
- **Gelöscht (Ja von S7even, Commit 0cf19e9):**
  - 59 Tabellenzeilen in zehn Tabellen. Entfernt wurden nur ganze Zeilen über `remove_data_table_row`, ohne CSV- oder JSON-Weg. Alle übrigen Zeilen sind mit dem Stand vorher verglichen und gleich.
  - 37 Assets: Eisenrohr, Nagelschläger, Granaten zum Aufheben samt Rauch, freie Schusswaffen mit Datensätzen, Generator mit Vorschau, Gaskanister, Zünder, Reifenflickzeug, Landmine mit Vorschau, zwei Fenster.
  - 505 Weiterleitungen, 273 alte Vollkopien und 317 leere Ordner in `Dreamrise_UMSE` (der Ordner hat jetzt 26 MB statt 8 GB), dazu `AdvancedSessions.rar` und die leere Datei `U_assets.uasset`.
  - Gelöscht wurde bei geschlossenem Editor auf der Festplatte, weil die CoreRedirects ein Löschen im Editor auf die neuen Dateien umlenken würden.
- **Bewusst nicht gelöscht:**
  - Machete: Die UMPS-Aufgaben „Warrior“ und „Dave's Ammunition“ verlangen, sie herzustellen. Sie geht mit dem Umbau der Aufgaben in U6.
  - Die Aufsatz-Listen in `DT_WeaponAttachments` nennen noch gelöschte Waffen. Diese Verweise zeigen ins Leere und sind harmlos, die Tabelle neu zu schreiben wäre der fehleranfällige Weg.
  - Die Datensätze `DA_HoldableAnimSettings_Sniper1` und `DA_SPFP_Wep_Colt` bleiben, weil die Grundklassen sie brauchen.
- **Bleibt bis später:**
  - was in den Vorführ-Karten steht (Autos, Abwurf, Recycler, Gasquelle, Wracks, Schilder, Sprengfass)
  - Strom-Kern, Verteidigung (`BP_Turret`), Gewehre und Wurfgranaten des Banditen
  - Dialoge, Schriften, Fahrzeug-Eingaben
- **Spuren, die noch bleiben:**
  - unsichtbar: alte Namen in internen Variablen
  - `T_UMSELogo`, `T_Dreamriselogo` und die Ladebilder `T_Demo_*`
  - Plugin-Namen `UMSEDialogueEditor` und `UltimateLoadingScreen`, Ersatz in U4/U5
  - der Ordner `Dreamrise_UMSE` mit den Vorführ-Karten
- **Prüfpunkte auf der Testkarte:** Temperatur-Zone und Wasser fehlen noch, sie kommen mit dem nächsten Kapitel, das die Karte nutzt.
- **Git-LFS:** Im Konto s7games stehen jetzt rund 1,08 GB über alle Versionen. Die kostenlose Grenze liegt bei etwa 1 GB. S7even entscheidet, ob ein Datenpaket nötig ist.

## Aus STAND übernommen (09.11.2026)

- **Kapitel U2 Aufräumen fertig (04.11. abends, H:\ASH, gepusht bis 9f906e7), [Handtest](https://claude.ai/artifact/249R75KhB9vPwrzrzrd3fm) bestanden (10 von 10, zwei Runden) ([Liste](tests/2026-11-04-umps-u2-handtest.md)):** Urteile dreifach geprüft (Feinurteile JU9RvGAf1CoMprwbNeQTVC, Schlussfragen TBHAVp2v1YhJESCiX8R4yY, Ordner-Plan WyN2e9dypD7y2y93v1NXds). Kern nach `Ash/Core`, `Systems`, `Characters`, `Items/Holdable`, `Buildings/Blueprints`, `World`, `UI`. Großordner (7,5 GB) nach `Ash/Shared/BaseAssets`, nicht im Git, gesichert in `H:\ASH_Sicherung`. GameInstance und 20 UM-Kürzel umbenannt, rund 200 CoreRedirects in der Config. Sichtbare UMPS-Spuren raus. Neue Testkarte `L_AshTests` (Kopie Showcase mit Wüste, 246 moderne Teile raus, Platz 1 Timber Wall). Gelöscht nach Ja: 59 Tabellenzeilen, 37 moderne Assets, alte Kopien und Weiterleitungen (Machete bleibt für zwei Aufgaben). **Wartet auf S7even:** Kartennamen bleiben L_Lobby/L_Redirector bis U4 (Abweichung vom Ordner-Plan); Git-LFS s7games bei rund 1,08 GB (Grenze etwa 1 GB). Bleibt: Dialoge am alten Ort (Dialog-Editor-C++), Fehler aus dem Original in `BP_AIBase` (Zeitlupe, Play fragt jedes Mal). [Bericht](analysis/2026-11-04-umps-u2-bericht.md).
