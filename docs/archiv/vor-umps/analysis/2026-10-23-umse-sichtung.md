# Sichtung: Ultimate Multiplayer Survival Engine (UMSE) – Verwendung für Ash und Frage Neustart

> Stand 23.10.2026, Chat „UMSE-Sichtung“. Lesende Sichtung des Fab-Vorlagenprojekts unter `C:\Users\s7eve\Downloads\Neuer Ordner\Ultimate Multiplayer Survival Engine 5.8\UltimateMultiplayerSurviv` (Dreamrise Studios). Nichts davon wurde nach Ash kopiert.

**Kurz erklärt:**
- **UMSP:** Ultimate Multiplayer Survival Pack V6, das ältere Paket desselben Herstellers. S7even hat es gekauft (bestätigt 30.09.), Urteil damals: „Referenz und Bauplan, nicht Code-Basis“ (`docs/reference/asset-inventory.md`).
- **UMSE:** der Nachfolger, laut Fab-Seite „fully replicated, Blueprint only“. Innen heißt die Spielinstanz noch `BP_GameInstance_UMSP`, es ist also dasselbe Gerüst, weitergebaut.
- **ESRPG:** Easy Survival RPG, die Basis von Ash (eingefroren seit 08.10., Entscheidung 0009).

## 1. Kurzfazit

- **Kein Neustart von Ash auf UMSE.** UMSE bringt dieselbe Grundschicht wie ESRPG (Inventar, Bauen, Speichern, Koop), aber genau dort, wo Ash gerade hakt (Kampf, Animation), ist UMSE schwächer als Ash heute.
- **Verwendung: als Referenz zum Abgucken**, wie schon UMSP. Fünf Stellen lohnen sich (Abschnitt 5). Modelle und Inhalte passen thematisch nicht (modern, Zombies, Schusswaffen).
- Aufwand eines Neustarts: die vier Wochen eigener Arbeit seit 27.09. (Bogen, Schwert, Halterungen, Ich-Sicht, Bäume, Pflanzen, Wasser, 13 Fenster, Kupfer-Stufe, Sprache) müssten auf UMSE neu entstehen, und das Fundament von UMSE kennt S7even bereits aus seinen alten Projekten (AS Studios Survival, Alive_Survive waren UMSP-basiert).

## 2. Was im Ordner liegt

| Punkt | Befund |
|---|---|
| Größe | 13 GB gesamt: 8,2 GB `Dreamrise_UMSE`, 1,8 GB MetaHuman „Oskar“, 2,7 GB Intermediate |
| Umfang | 4.877 Assets, 4 Karten (`L_Demo`, `L_Lobby`, `L_Redirector`, `L_Showcase`), kein World Partition |
| Engine | 5.8.3, lief am 23.10. (17:46–17:53) im Editor, Play auf `L_Demo` etwa 100 s ohne Absturz |
| Plugins | `UMSEDialogueEditor` (Knoten-Editor für Dialoge, nur Editor), `UltimateLoadingScreen` (Ladebildschirm), `AdvancedSessions` nur als `.rar`, nicht entpackt → Steam nicht angebunden |
| Eingabe | Enhanced Input (`IA_*`, `IMC_*`), Spieler und Fahrzeug getrennt |
| Figur | `ThirdPersonCharacter` (10,8 MB, alles in einer Datei), UE5-Manny-Skelett, MetaHuman per Umrechner `RTG_UE5Manny_Metahuman`, Wechsel Ich-/Dritte-Person (`BPC_SPFP_PlayerComponent`) |
| Log-Kleinigkeiten | `Widgets/U_assets.uasset` unladbar; `Face_AnimBP` kennt die LiveLink-Struktur nicht; im Play fehlt dem Spieler `BPC_MantleComponent` (Kletter-Zusatz liegt daneben in `UMSE_ClimbingIntegration`, nicht eingebaut) |

### Systeme (Komponenten unter `Blueprints/Components`, 36 Stück)
Inventar (Spieler, Kiste, Meister), Crafting (Spieler, Werkbank, Bau, Reparatur, Raffinerie), Bauen (Geist/Fertig/Abbaubar, 140 Dateien), Server-Speichern, Lobby mit Charakter-Anpassung, Chat, drei Fertigkeitsbäume, Erfahrung, Missionen, Dialoge mit eigenem Editor, Händler, Gefährte, Fahrzeuge, Strom, Treibstoff, Wetter (`DT_Weather`), Temperatur- und Giftzonen, Gliedmaßen-Schaden (`LimbSystem`), Halftern, Interaktion, Musik, Schloss-Minispiel, Airdrop, Drohne, Luftabwurf, Schutzzone.

### Inhalt und Thema
Modern-postapokalyptisch: AK47, M4, Shotgun, RPG, Granaten, Blendgranaten, Zombies, Autos, Soda, MRE. Mittelalter-Anteil ist dünn: Schwert (dazu Machete, Rohr, Nagelschläger), Speer, Messer, Axt, Bogen, Fackel, Angel; Bandit (Fernkampf), Wildschwein, Huhn, Händler-NPC.

### Kampf und Animation
157 Clips auf UE5 Manny. Schwert: drei Angriffe und ein schwerer Schlag, Speer: ein Angriff, Messer: zwei, Block nur als Schwert-und-Schild-Pose, eine Rolle. Kein Motion Matching, kein GASP, keine Kombo-/Parade-Logik wie in `AC_AshKampf`.

## 3. Abgleich mit Ash (Stand 23.10.)

| Bereich | UMSE | Ash heute |
|---|---|---|
| Koop, Speichern, Inventar, Bauen | vorhanden, repliziert | ESRPG, vorhanden, repliziert, geprüft (Koop-Test A/B/C/E) |
| Bewegung | klassischer ABP | GASP Motion Matching, Traversal vorbereitet |
| Ich-Sicht | Wechsel-Komponente | True First Person, Sockel `AshEyes`, FOV 90 |
| Bogen | 1 Bogen, 2 Clips | vier Bögen, Zugweg je Bogen, Köcher, abgenommen 21.10. |
| Schwert | 4 Clips, kein Block-System | 9CG-Paket, Kombo, schwerer Schlag, Block, Parade, Lauf-Angriff (Handtest offen) |
| Halterungen | Halfter-Komponente | `AC_AshHolster`, Sockel je Waffe |
| Welt | Demo-Karte, keine WP | L_AshValley (Brushify), Testgelände, fällbare Bäume, 23 Sammelpflanzen, Wasser |
| Fenster | 129 Widgets, modern gestaltet | Paket 13 gebaut, eigener Stil, Sprache Deutsch/Englisch |
| Steam | nicht angebunden | OnlineSubsystemSteam im Projekt |
| Wetter | Tabelle + Manager | am Schluss neu (Entscheidung „Wetter am Schluss“) |
| Dialoge, Missionen, Fertigkeitsbäume | vorhanden | ESRPG-Dialoge erweitert (0006), Fertigkeiten nach Nutzung (0002) |

## 4. Urteil zur Frage Neustart

Nein, aus vier Gründen:
1. **Die Baustelle liegt nicht im Fundament.** S7evens Unzufriedenheit (19.10., 23.10.) betrifft Animationen und Kampfgefühl. Dort liefert UMSE weniger als Ash heute hat.
2. **Thema passt nicht.** Etwa vier Fünftel der Inhalte (Schusswaffen, Zombies, Autos, Strom, Drohne) wären Ballast, der erst wieder herausgeschnitten werden müsste. Dasselbe Problem wie beim ESRPG-Abbau, nur größer.
3. **Vier Wochen Eigenarbeit wären weg.** Alles aus Abschnitt 3 rechts müsste neu gebaut werden, mit denselben Animationsproblemen, weil die Quelle der Clips dieselbe bleibt.
4. **UMSE ist UMSP mit UE5-Skelett.** Das Urteil vom 30.09. („Referenz, nicht Code-Basis“) gilt weiter. Neu gegenüber V6: Enhanced Input, MetaHuman-Umrechner, Dialog-Editor, Ladebildschirm-Plugin, Gliedmaßen-Schaden, Gefährte, Drohne.

Wann ein Neustart doch zu prüfen wäre: nur wenn das ESRPG-Fundament selbst versagt (Koop-Fehler, Speicherverlust, die sich nicht beheben lassen). Dann wäre die Rechnung eine andere und gehört in eine eigene Entscheidung.

## 5. Was sich abgucken lohnt (Referenz, kein Einbau)

1. **Lobby und Charakter-Anpassung** (`BP_LobbyPod`, `W_Customization`, `SAV_Customization`): Ablauf für die einfache Charaktererstellung im Slice.
2. **Wetter** (`BP_WeatherManager`, `DT_Weather`, `BP_TemperatureZone`): Vorlage fürs Wetter-Kapitel am Schluss.
3. **Gliedmaßen-Schaden** (`BPC_CharacterLimbSystem`, `DA_LimbSystemConfig_Bandits`): Idee fürs Kapitel Schaden (Roadmap 8).
4. **Server-Speichern** (`BPC_ServerSaveSystem`, `S_BuildSave`): Vergleich mit dem ESRPG-Speichern beim Kapitel Bauen und Speichern (Roadmap 6).
5. **Ladebildschirm-Plugin** `UltimateLoadingScreen`: einziges Teil, das direkt übernehmbar wäre (eigenes Plugin, kein Inhalt). Vorher Lizenz klären und in `docs/reference/lager-lizenzen.md` eintragen.

Nicht brauchbar: Modelle (vermutlich stilisiert wie bei UMSP, nicht geprüft, Regel „kein Low-Poly“), Kampf-Clips, Fenster-Gestaltung.

## 6. Offen

- S7even: Sichtung so stehen lassen oder den Neustart trotzdem mit Aufwandsschätzung je Kapitel durchrechnen?
- Ob UMSE in S7evens Fab-Bibliothek liegt (kostenloses Upgrade für UMSP-Käufer oder eigener Kauf), ist nicht geprüft. Für die Referenz-Nutzung egal, für das Ladebildschirm-Plugin nicht.
- Der Ordner im Download-Verzeichnis kann bleiben oder weg, er hängt an nichts in Ash. Löschen nur auf S7evens Ja.
