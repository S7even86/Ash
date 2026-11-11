# Plan: Tester-Build aus `H:\ASH` (UMPS-Grundlage)

Datum: 2026-11-05 (vorbereitet ohne Editor, nur gelesen) · Bezug: [Plan U6, Aufgabe g10 und „Liste für den Tester-Build“](2026-11-05-u6-ash-eigenes.md), [Schrittliste Ladebilder und Funk](2026-11-05-ash-ladebilder-funk.md), [Entwurf Umzug](../specs/2026-11-04-umps-umzug-design.md), Skills `unreal-packaging` und `steam-publish`, alter Build `843948b87`

## Ziel
Ein Windows-Paket aus `H:\ASH`, das S7even und ein Freund über Steam zusammen spielen. Es startet ins Ash-Menü, kennt nur Ash-Karten und zeigt nirgends UMPS, Dreamrise, UMSE oder UMSP. Es ersetzt den Build vom 03.11. (`H:/AshBuild/TestV2/Windows`), der als Rückweg liegen bleibt. Dieser Plan vertieft g10: Er nennt die Ini-Zeilen, den Befehl, die Spuren-Suche und die Koop-Prüfung.

## Voraussetzungen
- Für den vollen Tester-Build: U3a bis U6 im Handtest abgenommen (Entscheidung 0010). Für den Probe-Build reicht U3 (Abschnitt unten).
- Schrittliste Ladebilder und Funk ist eingespielt (Ash-Ladebilder, Menü-Siegel, kein Kommandanten-Funk, kein Fallschirm).
- Visual Studio 2022 mit .NET Framework 4.8.1 SDK (war am 03.11. nötig). Engine `G:/Unreal Engine/UE_5.8`.
- Platz: H: hat 184 GB frei. Gebraucht werden etwa 45 GB (Kochspeicher, Paket, Zip).
- Entschieden 05.11. (S7even): Kein Geld für Steam. Der Build läuft dauerhaft über die kostenlose Test-App Spacewar (App-ID 480), keine eigene App-ID, kein Steam Direct, kein Hochladen auf Steam. Der Freund bekommt den Build über einen Download-Link.
- Zwei Steam-Konten: S7even und der Freund. Zwei Fenster mit demselben Konto treten sich nicht bei (Lehre 03.11.).

## Bestand
**H:\ASH heute** (aus Ini- und .uasset-Dateien gelesen):
- `DefaultEngine.ini`: `GameDefaultMap=/Game/Ash/World/Maps/L_Redirector`, `ServerDefaultMap=/Game/Dreamrise_UMSE/Levels/L_Showcase` (Vorführkarte), `GameInstanceClass=BP_AshGameInstance`, `SubtitleFontName` zeigt auf `/Game/Dreamrise_UMSE/Fonts/Eightgon…`. Kein Abschnitt `OnlineSubsystem`, kein Steam, kein Netztreiber.
- `DefaultGame.ini`: Shipping, keine Kartenliste (also werden alle Karten gekocht), `bCompressed=False`, `bUseIoStore=False`, `IncludeCrashReporter=False`, nur Englisch. Titel „Ash“, Firma „S7 Games“: passt.
- Karten: Ash `L_Redirector`, `L_Lobby`, `L_AshTests` (alle unter `/Game/Ash/World/Maps`). Vorführkarten `Dreamrise_UMSE/Levels/L_Demo`, `L_Showcase`, `Vendor/HouseForge_01/Levels/Showcase`.
- `Ash.uproject`: kein `OnlineSubsystemSteam`, kein `SteamSockets`, kein Eintrag `AdvancedSessions`. Der Ordner `Plugins/AdvancedSessions` ist da (gleiche Quellen wie im alten Projekt, nur Editor-Binärdatei), dazu `UltimateLoadingScreen` und `UMSEDialogueEditor` (nur Editor, Hersteller Dreamrise).
- `BP_AshGameInstance` erbt von `GameInstance`, nicht von `AdvancedFriendsGameInstance`. Die Lobby (`BPC_LobbyComponent`) nutzt die Engine-Sitzungsknoten.
- Kartenwahl: `W_LevelChooser`, `W_LobbyMenu`, `BFL_Ash`, `BFL_Shortcuts`, `BP_PlayerController` nennen nur `L_Demo` und `L_Showcase`, nie `L_AshTests`. `L_Redirector` enthält noch den alten Pfad `/Game/UltimateSurvivalPack/Map/L_Lobby` (Vermutung: Name oder Pfad im OpenLevel, im Editor prüfen).
- Paketspuren als sichtbarer Text: `W_Watermark` („ULTIMATE MULTIPLAYER SURVIVAL ENGINE DEMO“, „Developed by Dreamrise Studios“), `W_Promo` („PURCHASE UMSE“), `W_Minimap` und `W_PlayerStats` („VERIFY UMSE AT dreamrisestudios.com“), `W_WelcomeInfo`, `W_Credits`, `W_LobbyMenu` („UMSE: Missing FREE Steam Integration“). Watermark, Promo, Credits und Welcome sind seit U2 nur ausgeblendet, der Text liegt noch drin. Protokoll-Texte mit „UMSE“ und „Dreamrise_“ in `ThirdPersonCharacter`, `BFL_AshInteraction`, `BFL_AshHolster` u. a.
- Restordner `/Game/Dreamrise_UMSE` (26 MB): `L_Lobby` und `L_AshTests` brauchen daraus Landschafts-Ebenen (`Levels/ShaderAssets/*_LayerInfo`), Grasarten (`Levels/GrassType`) und `VT_LandscapeMask`, `L_AshTests` dazu `Dialogue_MissionDemo_Dave`. Diese Pfade landen sonst im Paket.
- Startbild `Content/Splash/Splash.png` ist dieselbe Datei wie `EdSplash.png` und trägt den Schriftzug „EDITOR“. Kein `Build/Windows/Application.ico`, das Programm hätte das Unreal-Symbol. Ladebilder noch `T_Demo_*` (Schrittliste behebt das).

**Alter Build 843948b87** (03.11., `G:\Game`):
- `Ash.uproject`: `OnlineSubsystemSteam`, `SteamSockets`, `AdvancedSessions` an. Plugin Advanced Sessions (MIT, mordentral, Stand 30e88a9) nur der Teil AdvancedSessions, ohne AdvancedSteamSessions.
- ESRPG-`BP_GameInstance` erbte von `AdvancedFriendsGameInstance` (`Tools/archiv-altes-ash/koop_einladung.py`), `BP_AshGameInstance` trat bei `OnSessionInviteAccepted` bei (`Tools/archiv-altes-ash/koop_einladung.mjs`).
- `DefaultEngine.ini`: Netztreiber SteamSockets, Steam als Plattform, Test-ID 480 (Abschnitte stehen in t3). `DefaultGame.ini`: Development, Kartenliste Menü + Testkarte, Englisch und Deutsch.
- Befehl aus `H:/AshBuild/neu_packen.log`: `BuildCookRun … -clientconfig=Development -build -cook -iterate -stage -pak -iostore -compressed -prereqs -archive`. Kochen mit `-iterate` 3 Minuten, gesamt etwa 6 Minuten, Paket 11,1 GB, Zip `Ash0.2.zip` 11 GB, Speicherspitze 7 GB.
- Kein `steam_appid.txt` im Paket. Die Engine schreibt sie in Development selbst aus `SteamDevAppId` (belegt: `SteamSharedModule.cpp`, nur außerhalb von Shipping).

## Aufgaben

### Aufgabe t1: Startkarten und Kartenliste (2 h)
- Schritte: In `Config/DefaultEngine.ini`, Abschnitt `[/Script/EngineSettings.GameMapsSettings]`:
  ```
  GameDefaultMap=/Game/Ash/World/Maps/L_Redirector.L_Redirector
  ServerDefaultMap=/Game/Ash/World/Maps/L_AshTests.L_AshTests
  ```
  `L_Redirector` prüfen: Öffnet sie `L_Lobby` über den Namen, bleibt sie Startkarte. Steht dort der alte Pfad `/Game/UltimateSurvivalPack/…`, wird `GameDefaultMap` direkt `L_Lobby` und `L_Redirector` fällt aus der Liste.
- In `Config/DefaultGame.ini`, Abschnitt `[/Script/UnrealEd.ProjectPackagingSettings]`:
  ```
  +MapsToCook=(FilePath="/Game/Ash/World/Maps/L_Redirector")
  +MapsToCook=(FilePath="/Game/Ash/World/Maps/L_Lobby")
  +MapsToCook=(FilePath="/Game/Ash/World/Maps/L_AshTests")
  ```
  Kein `DirectoriesToNeverCook` für `Dreamrise_UMSE` oder Vendor, solange Karten daraus lesen: Fehlende Landschafts-Ebenen machen den Boden schwarz. Ungenutzte Vorführinhalte kocht er ohnehin nicht, weil `bCookAll=False` ist. Nach t2 als Schutz: `+DirectoriesToNeverCook=(Path="/Game/Dreamrise_UMSE")`.
- Kartenwahl: `W_LevelChooser`, `W_LobbyMenu`, `BFL_Ash`, `BFL_Shortcuts`, `BP_PlayerController` auf `L_AshTests` umstellen. Vermutung: Es sind Vorgabewerte (Kartenname, Anzeigename, Bild), im Editor ansehen. Neue Welt, Fortsetzen und Beitreten müssen auf `L_AshTests` landen.
- Prüfung: Standalone-Start (nicht Editor-Play) landet in der Lobby. „New Game“ und „Host“ öffnen `L_AshTests`. Im Kochprotokoll keine Zeile mit `L_Showcase` oder `L_Demo`.
- Commit: `s7games/Ash` (beide Ini, geänderte Fenster und Bibliotheken).

### Aufgabe t2: Paketspuren entfernen (4 h)
- Schritte: Sichtbare Texte leeren oder durch Ash-Text ersetzen: `W_Minimap`, `W_PlayerStats`, `W_LobbyMenu`. `W_Watermark` und `W_Promo` nicht mehr erzeugen (Aufruf abklemmen) und Text leeren. `W_Credits` mit Ash-Inhalt (S7 Games, Lizenzen aus `lager-lizenzen.md`) oder abklemmen. Protokoll-Texte mit „UMSE“ und „Dreamrise_“ auf „Ash“ ändern.
- Restordner `/Game/Dreamrise_UMSE` im Editor nach `/Game/Ash/World/Landscape/` (Ebenen, Gras, Masken), `/Game/Ash/UI/Fonts/` und `/Game/Ash/Systems/Dialogue/` verschieben, danach „Fix Up Redirectors“. `SubtitleFontName` auf den neuen Schriftpfad. Lehre U2: Kopieren und Laden einer Karte stürzt ab, nur verschieben.
- Startbild `Splash.png` ohne „EDITOR“ (Vorlage `G:/Game/Ash/Content/Splash/Splash.bmp`). Symbol `G:/Game/Ash/Build/Windows/Application.ico` nach `H:/ASH/Build/Windows/`.
- `UMSEDialogueEditor` bleibt an (Entscheidung 05.11., S7even bearbeitet damit Dialoge). Es ist nur ein Editor-Modul und kommt nicht ins Paket. Im Kochprotokoll prüfen, dass kein Modul dieses Namens mitgepackt wird.
- Prüfung ohne Editor: Skript nach dem Muster der Suche vom 05.11. sucht in `H:/ASH/Content` und `Config` nach `UMSE|UMSP|UMPS|Dreamrise|Ultimate Multiplayer` in lesbarem Text. Erlaubt bleiben nur die Import-Angaben der Modelle („Dreamrise Studios“ als Quelldatei, nur im Editor) und die Weiterleitungen in `[CoreRedirects]`, dazu der Plugin-Name `UMSEDialogueEditor` in `Ash.uproject` und `Plugins/` (nur Editor). Nach dem Packen: `Manifest_*_Win64.txt` und das Kochprotokoll nach denselben Namen durchsuchen. Vermutung: Die Pfade in `.utoc` sind gepackt und nicht direkt lesbar, dafür `UnrealPak.exe <Ash-Windows.utoc> -List` probieren.
- Im Spiel: Fenstertitel „Ash“, Startbild, Ladebilder, Lobby, Pause, Karte, Spielerwerte ansehen.
- Commit: `s7games/Ash`, Suchskript in `G:/Game/Tools`.

### Aufgabe t3: Steam und Koop wie im alten Build (4 h)
- Schritte `Ash.uproject`, Liste `Plugins`, drei Einträge dazu:
  ```
  { "Name": "OnlineSubsystemSteam", "Enabled": true },
  { "Name": "SteamSockets", "Enabled": true },
  { "Name": "AdvancedSessions", "Enabled": true }
  ```
- `DefaultEngine.ini`, wörtlich aus dem alten Projekt, dazu `bRelaunchInSteam` (sonst meldet die Engine einen fehlenden Schlüssel):
  ```
  [/Script/Engine.GameEngine]
  !NetDriverDefinitions=ClearArray
  +NetDriverDefinitions=(DefName="GameNetDriver",DriverClassName="/Script/SteamSockets.SteamSocketsNetDriver",DriverClassNameFallback="/Script/OnlineSubsystemUtils.IpNetDriver")
  +NetDriverDefinitions=(DefName="BeaconNetDriver",DriverClassName="/Script/OnlineSubsystemUtils.IpNetDriver",DriverClassNameFallback="/Script/OnlineSubsystemUtils.IpNetDriver")
  +NetDriverDefinitions=(DefName="DemoNetDriver",DriverClassName="/Script/Engine.DemoNetDriver",DriverClassNameFallback="/Script/Engine.DemoNetDriver")

  [OnlineSubsystem]
  DefaultPlatformService=Steam

  [OnlineSubsystemSteam]
  bEnabled=true
  SteamDevAppId=480
  bInitServerOnClient=true
  bRelaunchInSteam=false

  [/Script/SteamSockets.SteamSocketsNetDriver]
  NetConnectionClassName=/Script/SteamSockets.SteamSocketsNetConnection
  ```
- `BP_AshGameInstance` auf `AdvancedFriendsGameInstance` umhängen und `OnSessionInviteAccepted` → Beitreten einbauen. Vorlage `Tools/archiv-altes-ash/koop_einladung.py` und `.mjs`, Ziel jetzt UMPS-Klasse statt ESRPG. Sicherung vorher.
- `BPC_LobbyComponent`: Beim Erstellen „Use LAN“ aus, „Use Presence“ an (Vermutung, im Editor prüfen). Host-Weg muss `?listen` öffnen (Lehre 03.11.: ohne Ladebildschirm blieb der Host im Menü).
- `steam_appid.txt`: In Development schreibt die Engine sie beim Start selbst neben `Ash/Binaries/Win64/`. Nur bei Shipping von Hand anlegen, Inhalt `480`.
- Advanced Steam Sessions erst, wenn Freundesliste oder Steam-Bilder gebraucht werden (Frage 4). Quelle: gleicher Stand von mordentral, nicht `UMSP_SteamPack_V5` (5.4).
- Sitzungs-Suche filtern: Unter 480 sieht die Liste auch fremde Spacewar-Sitzungen. Beim Eröffnen eine eigene Sitzungs-Einstellung setzen (z. B. `ASHBUILD` = Build-Nummer) und bei der Suche nur Treffer mit diesem Wert zeigen. Vermutung, im Editor prüfen: Die UMPS-Lobby kennt dafür schon Zusatz-Einstellungen in Advanced Sessions.
- Prüfung: Editor-Neustart ohne Fehler. Im Protokoll `LogOnline: … STEAM` und `SteamSocketsNetDriver`, kein stiller Rückfall auf `IpNetDriver`.
- Commit: `s7games/Ash`, Lizenz-Eintrag Advanced Sessions für `H:\ASH` in `docs/reference/lager-lizenzen.md`.

### Aufgabe t4: Packaging-Einstellungen und Vorprüfung (1,5 h)
- Schritte in `DefaultGame.ini`: `BuildConfiguration=PPBC_Development`, `bCompressed=True`, `IncludeCrashReporter=True`, `+CulturesToStage=de`, falls Ash-Texte Deutsch haben. Ladebilder kommen nur über die Ini: Vermutung, sie werden sonst nicht gekocht, darum `+DirectoriesToAlwaysCook=(Path="/Game/Ash/UI/Menus")`.
- Vorprüfung bei geschlossenem Editor: `"G:/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" H:/ASH/Ash.uproject -run=DataValidation -unattended`. Alle Fehler weg. Leere 0-Byte-`.uasset` suchen (Lehre 31.10.).
- Prüfung: Validierung ohne Fehler, 0 leere Dateien.
- Commit: `s7games/Ash`.

### Aufgabe t5: Packen (3 h, davon etwa 2 h Kochen)
1. Editor zu. Bildschirm an. Opera, Lager-Editor und Aufnahme-Dienste zu. Bei 0x18 (Grafikspeicher voll) lag der Editor schon bei 13 GB, das Kochen kommt allein auf etwa 7 GB.
2. Nicht über Nacht und nicht bei ausgeschaltetem Bildschirm. In zwei Stücken, zwischen den Stücken Speicher ansehen.
3. Stück 1, Bauen und Kochen (erstes Kochen in `H:\ASH` 1–2,5 h wegen der Shader, Schätzung):
   ```
   "G:/Unreal Engine/UE_5.8/Engine/Build/BatchFiles/RunUAT.bat" BuildCookRun -project=H:/ASH/Ash.uproject -noP4 -utf8output -unattended -installed -nocompileeditor -unrealexe="G:/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" -platform=Win64 -clientconfig=Development -build -cook -iterate -skipstage > H:/AshBuild/gleichstand_kochen.log 2>&1
   ```
4. Stück 2, Packen und Ablegen (10–15 Minuten):
   ```
   "G:/Unreal Engine/UE_5.8/Engine/Build/BatchFiles/RunUAT.bat" BuildCookRun -project=H:/ASH/Ash.uproject -noP4 -utf8output -unattended -installed -nocompileeditor -unrealexe="G:/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" -platform=Win64 -clientconfig=Development -build -skipcook -stage -pak -iostore -compressed -prereqs -crashreporter -archive -archivedirectory=H:/AshBuild/Gleichstand > H:/AshBuild/gleichstand_packen.log 2>&1
   ```
5. Ausgabe `H:/AshBuild/Gleichstand/Windows/Ash.exe`. Geschätzt 8–13 GB (alt 11,1 GB, mehr MetaHuman und Demo-Landschaft, weniger ESRPG).
6. Development statt Shipping: Protokoll, Konsole und `steam_appid.txt` von selbst. Shipping erst für Steam selbst.
- Prüfung: Beide Protokolle enden mit `ExitCode=0 (Success)`. Zahl der Fehler 0. Neue Warnungen nur, wenn sie verstanden sind.
- Commit: keiner (Paket nicht ins Git), Laufzeiten und Größe in den Bericht.

### Aufgabe t6: Prüfung im Paket allein (1,5 h)
- Schritte: `Ash.exe` starten, Lobby, Figur, „New Game“ auf `L_AshTests`, 5 Minuten spielen, speichern, beenden, fortsetzen. Zwei Fenster auf einem Rechner über IP (Vermutung: `Ash.exe -nosteam -log`, Wirt „Host“, Gast `open 127.0.0.1` in der Konsole).
- Protokoll ohne „Accessed None“, „Ensure condition failed“, „invalid ShaderMap“. Haut-Materialien unter SM5 erneut ansehen (Fehler X4510 im alten Build).
- Prüfung: alles läuft, Spuren-Suche aus t2 im Spiel grün.

### Aufgabe t7: Koop mit dem Freund über Steam (2 h, Termin mit ihm)
- Schritte: Prüfliste unten, S7even Wirt, Freund Gast, danach getauscht.
- Commit: Bericht `docs/analysis/` in G:\Game.

### Aufgabe t8: Weitergabe (1 h plus Hochladen)
- Schritte: `H:/AshBuild/Gleichstand/Windows` mit 7-Zip als `Ash0.3.zip` packen (etwa 11 GB, die Daten sind schon gepackt, 15–30 Minuten). Hochladen zu einem Speicherdienst (Vorschlag Google Drive), Download-Link nur für den Freund. Hochladen bei 40 Mbit/s etwa 40 Minuten (Schätzung). Versand des Links erst nach Ja von S7even.
- Hinweis an den Tester: Ordner entpacken, `Ash.exe` starten, Steam muss laufen (eigenes Konto, Spacewar muss er nicht besitzen oder installieren), im Overlay steht „Spacewar“, alte Spielstände vom 03.11. gelten nicht.
- Kein Steam-Hochladen (`steamcmd`, Depot, Beta-Zweig): Das ginge nur mit eigener App-ID über Steam Direct (Gebühr), das ist nicht geplant. Der Skill `steam-publish` bleibt bis dahin ungenutzt.

## Prüfliste Koop mit dem Freund
- [ ] **Start:** Beide starten `Ash.exe` mit laufendem Steam. Umschalt+Tab öffnet das Steam-Overlay, oben steht „Spacewar“ (Test-ID 480).
- [ ] **Sitzung:** Wirt „Host“ → Welt `L_AshTests`. Gast tritt bei: (a) Liste im Menü, (b) Einladung aus dem Overlay, (c) „Spiel beitreten“ in der Steam-Freundesliste.
- [ ] **Bewegen:** Beide laufen, springen, klettern, schwimmen. Gast sieht den Wirt ohne Ruckeln.
- [ ] **Bauen:** Gast setzt Fundament, Wand, Tür. Wirt sieht sie sofort, Abriss gibt Teile zurück.
- [ ] **Herstellen:** Gast stellt an der Werkbank her, Wirt nimmt es aus einer Kiste.
- [ ] **Kampf:** Gast trifft eine Zielpuppe, Schaden zählt beim Wirt.
- [ ] **Speichern und Laden:** Wirt speichert, beendet, setzt als Wirt fort (fehlte im alten Build), Gast tritt wieder bei, Haus und Kiste sind da.
- [ ] **Abbrechen und Wiederbeitreten:** Gast zieht den Stecker (Spiel per Task-Manager beenden), tritt neu bei, Inventar und Ort stimmen. Wirt bleibt stabil.
- [ ] **Ping:** Konsole (Taste links neben der 1, Vermutung bei deutscher Tastatur) `stat net`. Ziel unter 100 ms, Wert notieren.
- [ ] **Im Fehlerfall sammeln:** `Ash.log` beider Spieler (Vermutung: `%LOCALAPPDATA%/Ash/Saved/Logs/`, sonst `Windows/Ash/Saved/Logs/`), Absturz-Ordner `…/Saved/Crashes/`, Uhrzeit, was zuletzt getan wurde, Bildschirmfoto. Spielstände `…/Saved/SaveGames/`.

## Probe-Build nach U3 (Empfehlung)
- Dafür: Steam-Koop ist mit UMPS noch nie gelaufen, nur im Editor mit zwei Fenstern. Kochfehler (Haut-Materialien, leere Dateien, fehlende Ebenen) zeigen sich erst beim Packen. Die Paketspuren aus t2 sieht man im Paket am deutlichsten. t1 bis t4 sind ohnehin nötig und werden nur vorgezogen.
- Dagegen: Ein zweites Packen und ein Termin mit dem Freund. Die Tester sollen nach dem Entwurf bis U6 beim Build vom 03.11. bleiben. Ohne U4 und U5 sieht der Build noch nach UMPS-Fenstern und UMPS-Figur aus.
- **Empfehlung: ja, als Probe nur für S7even und den Freund, nicht für alle Tester.** Er prüft Koop über Steam und die Spuren. Erst t1 bis t5, dann die Prüfliste. Aufwand etwa 14 h (t1–t5, t7), davon rund 5 h Mehraufwand gegenüber nur einem Build am Ende. Der Gleichstand-Build danach braucht nur noch etwa 6 h.

## Abschluss
- Bericht nach `docs/analysis/` (Gebaut, Entscheidungen, Gelernt, Fehler, Offen), Zeile in `docs/STAND.md`, Push `s7games/Ash`. Die Testkarte bleibt unverändert, sie ist die Tester-Welt.
- **Schätzung: 19 h** (t1 2, t2 4, t3 4, t4 1,5, t5 3, t6 1,5, t7 2, t8 1), dazu Hochladen. Mit Probe-Build nach U3 etwa 24 h. g10 im U6-Plan nannte 5 h, weil dort Steam schon aus U5 und keine Spuren-Suche angenommen waren.

## Fragen für den Morgen
1. **Probe-Build nach U3?** Vorschlag: ja, nur an den Freund, als Vorschau gekennzeichnet.
2. **Steam-App-ID:** Entschieden 05.11.: Spacewar (480), keine eigene App-ID, weil kein Geld für Steam.
3. **`UMSEDialogueEditor`:** Entschieden 05.11.: bleibt an, S7even bearbeitet damit Dialoge.
4. **Advanced Steam Sessions dazu?** Vorschlag: nein, wie am 03.11. nur Advanced Sessions. Nachrüsten, wenn Freundesliste oder Steam-Bilder ins Menü sollen.
5. **Weg zum Freund:** Entschieden 05.11.: Download-Link (`Ash0.3.zip`, Vorschlag Google Drive), Versand erst nach deinem Ja.
