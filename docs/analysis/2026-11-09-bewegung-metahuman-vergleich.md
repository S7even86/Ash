# Sichtung: Bewegungspakete für den MetaHuman in Ash (H:\ASH)

Datum: 09.11.2026 (Loop, Runde 0 begonnen 16:35) · Auftrag S7even · Bezug: [Entscheidung 0011](../decisions/0011-umps-als-grundlage.md), [Plan U5 Figur](../superpowers/plans/2026-11-05-u5-figur.md), [Übergabe Probe der harten Teile](2026-11-08-uebergabe-probe-harte-teile.md), Gedächtnis gasp, metahuman-retarget-lessons

Arbeitsort dieses Chats: Worktree `G:\Game\.claude\worktrees\metahuman-ash-movement-review-942465`, Zweig `claude/metahuman-ash-movement-review-942465` (nur `docs`, `Tools`, `.claude` ausgecheckt). Die Zeilen in STAND.md und README.md liegen auf diesem Zweig und kommen erst mit dem Zusammenführen nach `phase0-fundament`.

## Worum es geht
Priorität 1: `MH_Ash_M` (Kleidung laut Kleidung-Kapitel) läuft sauber als Spielfigur in H:\ASH. Priorität 2: das Bewegungspaket, das am besten zu diesem MetaHuman passt. Vier Kandidaten, alle in Testprojekten; nichts wandert nach H:\ASH ohne Ja von S7even.

| Nr | Kandidat | Projekt | Engine |
|---|---|---|---|
| 1 | ACF Ultimate 4.5 + FullSample + Combat Master | `G:\ACFTest` | 5.8 |
| 2 | AGLS v2.0.0 | `C:\Users\s7eve\Downloads\AGLS v2 5.8\AGLS v2.0.0  UE5.8\AGLS.uproject` | 5.8 |
| 3 | Action Adventure Movement | `E:\Testprojekte\ActionAdventureMovement\ActionAdventureMovement.uproject` | 5.8 |
| 4 | GASP_MP (Motion Matching, Mutable) | `E:\Testprojekte\GASP_MP57_MUTABLE\GASP_MP.uproject` | 5.7, am 09.11. auf 5.8 umgestellt und gebaut (RigLogicMutable raus, AdvancedSessions neu gebaut) |

Bewertet wird je Kandidat: a) Skelett, b) Bewegungsumfang, c) Koop, d) Technik und Verträglichkeit mit der UMPS-Grundlage, e) Gefühl (Crimson-Desert-Stil, Kontrollbilder), f) Lizenz und Herkunft.

## Runde 0: Stand MetaHuman in H:\ASH (09.11., nur gelesen, kein Editor)

**Befund:** `MH_Ash_M` ist **nicht** in H:\ASH. Dort gibt es nur `/Game/MetaHumans/Common` und `/Game/MetaHumans/Oskar` (Epic-Vorlage).
- Spielfigur ist `ThirdPersonCharacter` (`/Game/Ash/Core/`, 10,4 MB). Körper, Gesicht, Grooms und Standardkleidung kommen aus `BFL_Ash` („Define Gender Body“): `Oskar_FaceMesh`, `m_tal_nrw_body`, Oskar-Grooms, Epic-Crewneck, Jeans, Boots (in den Bytes von `BFL_Ash.uasset` abgelesen).
- Animation: `ABP_Human` (Manny-Skelett, State Machines, kein Motion Matching), MetaHuman folgt zur Laufzeit über `ABP_Retarget_Metahuman` („Retarget Pose From Mesh“). Vermutung aus dem U5-Plan, im Editor noch nicht bestätigt.
- Quelle in G:\Game vorhanden: `/Game/MetaHumans/MH_Ash_M` (0,3 GB), `/Game/Ash/Characters/MetaHumans` (Köpfe, Grooms, 2,1 GB), Kleidung und Figur-Materialien (0,34 GB).
- Für Priorität 1 fehlen genau die Aufgaben **u1–u3 aus dem U5-Plan**: Bestand im Editor ablesen (1 h), Dateien pfadgleich umziehen (3 h, Editor zu), `BFL_Ash` auf `MH_Ash_M` umstellen mit Hautmaterial, Knie-Bruche, `UseUnbakedScalpSkin`, Koop-Prüfung mit zwei Fenstern (5 h). Zusammen etwa **9 Stunden, ein Bautag**. Der Plan steht, nichts muss neu geschrieben werden.

**Was dagegen spricht, sofort zu bauen:**
- Reihenfolge laut ROADMAP: Nr. 8 „Probe der harten Teile“ ist das nächste offene Kapitel, U5 Figur ist Nr. 14 (nach M1). Die Probe prüft aber Kleidung „am UMPS-MetaHuman“, also an Oskar. Mit `MH_Ash_M` wäre sie aussagekräftiger.
- Entscheidung 0010: kein neues Bau-Kapitel, solange der Handtest des vorigen fehlt. Der U4b-Handtest (22 Punkte) ist offen.
- Die Sichtung (Runden 1–4) berührt H:\ASH nicht und sagt, ob die Spielfigur später direkt auf dem MetaHuman-Skelett läuft oder weiter über Laufzeit-Umrechnung von Manny. Davon hängt ab, wie u3 gebaut wird.

**Vorschlag (Plan für Priorität 1):** u1–u3 aus dem U5-Plan werden als **Schritt 0 der „Probe der harten Teile“ (Nr. 8)** vorgezogen, unverändert, mit dem dortigen Zeitrahmen (höchstens 2 Bautage insgesamt). Reihenfolge: erst die Sichtung (Runden 1–4, nur Testprojekte), dann u1–u3, dann Nahkampf und Kleidung der Probe. Alternative: u1–u3 sofort, Sichtung danach. Entscheidung S7even, Frage in STAND unter „Wartet auf S7even“. **Antwort 09.11. abends (über die Leitung, ROADMAP 84fb8a8ff):** S7even will „erst den MetaHuman und Funktionen rein“; U5 Figur ist Nr. 9 direkt nach der Probe, Schaden/Nahkampf/GASP-Bewegung Nr. 10, Bauen und Welt danach. Der U5-Umfang wird mit diesem Chat festgelegt; die Leitung meldet dafür: Figur-Anpassung in der Lobby (W_Customization), Umriss-Symbole der Ausrüstungsfächer, Kopfschatten in der Ich-Sicht, Wärme-Werte der Ash-Kleidung (überall 0), Händler-Figur noch UE-Platzhalter.

**Nebenbefund:** Der Editor von Kandidat 4 (GASP_MP, Prozess 6036) läuft seit 16:35 und baut gerade die Pose-Search-Datenbanken (Log `LogPoseSearch … BuildIndex`). H:\ASH ist zu. Kein zweiter Editor offen.

## Runde 1: Kandidat 4 GASP_MP (09.11., 17:05–17:20, Editor E:\Testprojekte\GASP_MP57_MUTABLE)

**Was es ist:** Epics Game Animation Sample 5.7 (ReadMe-Text im Projekt ist Epics Original) plus eine fremde Mehrspieler-Schicht: Lobby und Sitzungen (`GM_Session`, `PC_Session`, `BP_GI_MS`, `BP_PlayerState_MP`, AdvancedSessions), Inventar-, Waffen- und XP-Bauteile (`InventoryComponent`, `WeaponComponent`, modulare Schusswaffen unter `Weapon/`), dazu **Mutable**-Charakteranpassung für MetaHumans (`CO_Metahuman`, Kazoo, Rhea, Kato) und ein Overlay-System im ALS-Stil (Posen Injured, HandsTied, Bow, Pistol, Rifle …). Kein C++-Quelltext, alles Blueprint. 14,3 GB auf der Platte, Editor 7,3 GB RAM, 7,2 GB Grafikspeicher.

| Punkt | Befund |
|---|---|
| a) Skelett | Träger ist das **UEFN-Mannequin** (`SKM_UEFN_Mannequin`, `SandboxCharacter_Mover_ABP`). MetaHumans hängen als Kopf/Körper-Bauteile daran und folgen über `ABP_GenericRetarget` (Laufzeit-Umrechnung, Umrechner `RTG_UEFN_to_Kazoo` usw.); Kleidung über Mutable-Bauteile (`Head_CSK`, `Body_CSK`). `MH_Ash_M` würde wie Kazoo eingehängt: ein Umrechner UEFN→MetaHuman, Bauteile tauschen. Aufwand mittel (halber Tag), kein Umrechnen der 1637 Animationen nötig. |
| b) Umfang | 1637 Sequenzen, 154 Pose-Search-Datenbanken, 14 Chooser. Gehen 441, Laufen 448, Sprint 96, Ducken 283, Springen 142, Traversal (Vault/Hurdle/Mantle/Cliff) 78, Rutschen 40, Aufstehen 2, Landerolle 2. **Fehlt:** Schwimmen 0, Reiten 0, Ausweichrolle (nur Landerolle), Nahkampf (5 Fremd-Clips), Zustände nur als 4 Injured-Posen im Overlay. |
| c) Koop | Mehrspieler ist angelegt: Pawn `Actor Replicates`, Bewegung über **Mover + NetworkPrediction** (`ReplicateMovement` aus, Mover repliziert selbst), MotionWarping/Interact/Weapon/XP repliziert. **Nicht geprüft:** Im 5.8-Play spawnte nur ein `SpectatorPawn`, weil die Figur nicht kompiliert (siehe d). |
| d) Technik | Motion Matching + **Mover 2.0** (experimentell) + Mutable (Beta), nur Blueprint. **5.7-gebunden:** nach der Umstellung auf 5.8 haben 15 Blueprints Kompilierfehler, darunter die Bewegungs-Kerne `BP_MovementMode_Walking/Falling/Slide` (Mover-Schnittstelle geändert: „Sim Context“ an `Generate Move` muss verdrahtet sein) und `SandboxCharacter_Mover`, `Mover_*`, `CustomizationManager_*` (Mutable: `CustomizableObjectInstance` nicht mehr sichtbar, Pin „Never Skip Update“ an `UpdateSkeletalMeshAsync` weg). Rund 25 Knoten in 15 Blueprints, bezifferbar, aber Handarbeit. **Zu UMPS:** Die UMPS-Figur ist ein `Character` mit CharacterMovement (`ThirdPersonCharacter`, `ABP_Human`); dieses Paket ersetzt die Figur komplett durch einen Mover-Pawn und bringt eigenes Inventar, Waffen und Sitzungen mit: ein zweites Gerüst, genau das, was Entscheidung 0011 verbietet. Brauchbar wären nur Einzelteile (Overlay-System, Mutable-Beispiel). |
| e) Gefühl | Nicht messbar, Play zeigte nur den Zuschauer (Bild `Saved/Screenshots/WindowsEditor/HighresScreenshot00001.png`). Das Gefühl von Motion Matching wird am Epic-Original 5.8 geprüft (`G:\UnrealProjects\GameAnimationSample`, Runde 1b). |
| f) Lizenz | Grundlage Epic GASP (Fab, kostenlos, Standardlizenz, Kennzeichen „KI-Nutzung nein“). Die Mehrspieler-/Mutable-Schicht trägt keine Autor-Hinweise (Widgets und Menüs durchsucht): **Herkunft bei S7even erfragen** (Fab, Patreon, GitHub?), vor jeder Übernahme. |

**Urteil Runde 1:** Als Ganzes kein Kandidat für Ash (zweites Gerüst, Mover experimentell, in 5.8 kaputt, Herkunft unklar). Wert als Nachschlagewerk: wie man GASP mit MetaHuman, Mutable und Mehrspieler verbindet.

**Lehren:** Blueprint-Kompilierfehler blockieren Play mit einem Dialog, den `confirm_pie_dialog.ps1` nur mit Fokus schließt; ohne Benutzer am Rechner hilft nur ein Mausklick auf die Knopfposition (Fenster-Rechteck + 528/366). `LevelEditorPlaySettings` sind per Python mit den C++-Namen lesbar (`PlayNumberOfClients`), `PlayNetMode` nicht; Spielerzahl und Netzmodus vor dem Editorstart in `Saved/Config/WindowsEditor/EditorPerProjectUserSettings.ini` setzen. „Standalone“ mit 2 Spielern erzeugt im Play nur eine Welt.

## Runde 1b: Epic GASP 5.8 direkt (09.11., 17:21–17:27, Editor G:\UnrealProjects\GameAnimationSample, 7,1 GB)

**Was es ist:** Epics Game Animation Sample in der 5.8-Fassung, unverändert, nur Blueprint. Editorstart 57 s (Cache warm). Spielmodus `GM_Sandbox` spawnt `SandboxCharacter_Mover`; daneben liegt `SandboxCharacter_CMC` (Character mit CharacterMovement, `ReplicateMovement` an) mit eigenem `SandboxCharacter_CMC_ABP`.

| Punkt | Befund |
|---|---|
| a) Skelett | Träger **UEFN-Mannequin** (`SKM_UEFN_Mannequin`). MetaHuman nur als Sichtwechsel: `BP_Kellan` (`/Game/MetaHumans/Kellan`) hängt als Kind-Actor an `AC_VisualOverrideManager` und folgt über `ABP_GenericRetarget` (Laufzeit-Umrechnung; Umrechner `RTG_UEFN_to_Metahuman_nrw/ovw`, `IK_Metahuman_Retarget`). Für `MH_Ash_M` zwei Wege: (1) Laufzeit wie Kellan, etwa 1 Tag samt Kleidung über Leader-Pose; (2) alle 2050 Clips auf das MetaHuman-Skelett umrechnen (Skripte vorhanden, Root Motion auf `root`), **aber** die 155 Pose-Search-Datenbanken und das Schema hängen am Skelett und müssten neu gebaut werden: 1–2 Tage, mehr Risiko. Epic selbst geht Weg 1. |
| b) Umfang | 2050 Sequenzen, 155 Pose-Search-Datenbanken, 15 Chooser, 143 Montagen. Gehen 546, Laufen 557, Sprint 92, Ducken 478, Springen 146, Traversal (Vault/Hurdle/Mantle/Cliff) 79, Rutschen 40, Ragdoll/Aufstehen/Verletzt 57 (Physics Control), Interaktionen Stoßen/Tackle/Takedown 40, Sitzen/Smart Objects. Eingaben: Move, Look, Walk, Sprint, Crouch, Jump, Traverse, Strafe, Aim, Interact, Takedown, TriggerRagdoll, NextPawn, NextVisualOverride. **Fehlt:** Schwimmen 0, Reiten 0, Ausweichrolle 0 (nur Ragdoll-Rollen), Nahkampf 0, Zustände nur eine Verletzt-Pose. |
| c) Koop | **Im Play belegt** (Listen Server, 2 Spieler, ein Prozess): beide Spieler spawnen als `SandboxCharacter_Mover`, Wirt und Gast laufen per Eingabe, Positionen in beiden Welten stimmen auf 60 cm überein (Mover-Netzvorhersage mit Glättung). Bilder `Saved/Screenshots/WindowsEditor/HighresScreenshot00002.png` (Wirt) und `…00003.png` (Gast), beide zeigen beide Figuren im Lauf. Offen: Trajektorie der Fremdspieler fürs Motion Matching (nur aus Bildern nicht beurteilbar). |
| d) Technik | Motion Matching (PoseSearch, Chooser, Pose-History), MotionWarping, Traversal-Logik (`AC_TraversalLogic`, braucht markierte Hindernisse), Smart Objects, Physics Control. Standard ist **Mover 2.0** (experimentell), die **CMC-Variante** liegt daneben und ist der Weg für UMPS: `ThirdPersonCharacter` behält CharacterMovement, Inventar, Speichern und Eingabe; nur die Fortbewegung in `ABP_Human` (State Machines Idle/Moving) wird durch das Motion-Matching-Graphstück aus `SandboxCharacter_CMC_ABP` ersetzt, UMPS-Montage-Slots bleiben. Haken (aus der Probe vom 11.10.): Chooser und ABP erwarten die Sandbox-Klasse bzw. das Interface `BPI_SandboxCharacter_Pawn`; die Probe löste das mit einer versteckten UEFN-Puppe und `RetargetPoseFromMesh` auf den MetaHuman. Eingabe-Kontexte (UMPS gegen `IMC_Sandbox`) und Kamera (GASP nutzt GameplayCamera) müssen zusammengeführt werden, UMPS-Kamera bleibt. Kein Konflikt mit Inventar oder Speichern (GASP hat keins). Schätzung Einbau in H:\ASH: 3–5 Bautage. |
| e) Gefühl | Lauf und Richtungswechsel im Koop-Bild natürlich, gewichtige Starts/Stopps sind der Kern von Motion Matching; aus der Probe 11.10. mochte S7even das GASP-Ducken/Schleichen. Sprint-, Duck- und Sprung-Bilder gelangen nicht: echte Tasten erreichen das Play-Fenster ohne Benutzer am Rechner nicht (Tempo 0 bei allen drei Bildern). Für Crimson-Desert-Wucht fehlt die Kampf-Fortbewegung; die muss aus einem Kampfpaket kommen. |
| f) Lizenz | Epic Games, Fab-Eintrag 880e319a-…, kostenlos, Standardlizenz, UE 5.4–5.8, Kennzeichen „Verwendung mit KI zulässig: Nein“ (nicht als KI-Trainingsmaterial nutzen; im Spiel frei). Im Besitz seit 28.09.2026. |

**Urteil Runde 1b:** Bestes Fortbewegungs-Fundament der Sichtung, wenn der Weg über die CMC-Variante und die Laufzeit-Umrechnung geht; Kampf, Schwimmen, Reiten und Zustände kommen nicht mit.

**Lehren:** Tastendruck in ein Play-Fenster ohne Benutzer scheitert still (Fokus); Bewegung per `add_movement_input` aus einem Slate-Tick geht, Sprint/Ducken/Sprung bräuchten Aufrufe der Figur-Funktionen. `HighResShot` je PIE-Welt über `execute_console_command` liefert Wirt- und Gastbild. Blueprint-Variablen und -Funktionen sind aus Python nicht aufzählbar (`new_variables`, `function_graphs`, `dir()` leer).

## Runde 2: Kandidat 1 ACF Ultimate 4.5 + FullSample + Combat Master (09.11., 17:29–17:36, Editor G:\ACFTest)

**Was es ist:** Ascent Combat Framework „Ultimate“ 4.5 als **C++-Plugin mit 62 Modulen** (Kampf, Combo-Graph, GAS-Statistik, KI, Quests, Dialoge, Speichersystem, Bausystem, Karten, Fertigkeitsbaum, Ich-Sicht, Moral, Sensoren …) plus FullSample (offene Demo-Welt `L_UltOpenWorld` mit Händlern, Gegnern, Spinne, Pferd, Wyvern, Boot, Auto) und das Combat-Master-Bündel (502 Clips auf UE4-Mannequins, [Lizenzliste Nachtrag 25.10.](../reference/lager-lizenzen.md) ohne Kaufnachweis). Editorstart 44 s.

| Punkt | Befund |
|---|---|
| a) Skelett | Spielfigur `ACF_GASPlayer_BP` = `Character` mit `ACFCharacterMovementComponent`. Träger **UEFN-Mannequin** mit `ACF_MMHumanoid_ABP` (Motion Matching, 55 Pose-Search-Datenbanken, 5 Chooser = GASP-Einbau von ACF), Sichtfigur `SKM_Manny` über `ACF_GenericRetarget_ABP` (Laufzeit-Umrechnung, gleiches Muster wie GASP). MetaHumans gibt es im FullSample nur als NPC (`ACF_NPCAI_BP`, 200 MetaHuman-Pfade). `MH_Ash_M` als Spieler: Laufzeit-Umrechnung wie bei GASP, etwa ein halber Tag. In 5.8 wirft `UpdateRetargetProfile` je Figur einen Laufzeitfehler (`IKRetarget_IKChains_Controller` ist None), die Sichtfigur bewegt sich trotzdem. |
| b) Umfang | FullSample 1417 Sequenzen, 141 Montagen. Gehen 335, Laufen 239, Sprint 46, Ducken 272, Springen 79, Klettern/Vault/Leiter 57 + 25 Montagen (eigene Bauteile Climbing, Vault, Ladder, Traversal), **Schwimmen 6** (im Play belegt: der Gast spawnt im Meer und schwimmt), Ausweichen/Rolle 14 + 5 Montagen, **Reiten 21 + 5 Montagen** (`ACFRiderComponent`, Pferd und Wyvern), Angriff/Kombo 75 + 19 Montagen, Block/Parade 10 + 2, Hinrichtung 1, Treffer/Tod 12. Zustände (müde, kalt, verletzt) 0. Dazu Combat Master 502 Clips (UE4-Skelett, Umrechnen nötig). Der breiteste Umfang der Sichtung. |
| c) Koop | **Im Play belegt** (Listen Server, 2 Spieler): beide spawnen als `ACF_GASPlayer_BP`, der Wirt läuft (Bild `tests/bilder/2026-11-09-bewegung/acf-wirt-laufen.png`), der Gast schwimmt (`acf-gast-schwimmen.png`). Alle Spiel-Bauteile replizieren (Ausrüstung, Schaden, Statistik, Kombo, Deckung, Reiter, Klettern, Motion-Matching-Bauteil), `ReplicateMovement` an. Positionsvergleich nicht aussagekräftig, weil die Actor-Namen zwischen Wirt- und Gastwelt vertauscht sind (gemessener Abstand = Spawn-Abstand 132 m). Gegner und Reittiere sind auf 0–23 cm gleich. |
| d) Technik | CharacterMovement (ACF-Unterklasse), Motion Matching optional (`ACFMotionMatchingComponent`), GAS für Werte und Aktionen, C++. Beim Play-Start Kompilierfehler in 13 Oberflächen-Blueprints (`ACF_*_WB`), Dialog mit „Play in Editor“ überwindbar; Tod-Montage ohne Skelett (ControlRig). **Zu UMPS:** ACF bringt eigenes Inventar, Ausrüstung, Speichern, Bauen, Dialoge, KI und Statistik. Die Bewegungs- und Kampf-Bauteile hängen an der C++-Basisklasse `ACFCharacter`; die UMPS-Figur (`ThirdPersonCharacter`) kann sie nicht aufnehmen, ohne ACF-Kind zu werden. Als Ganzes also ein zweites, noch größeres Gerüst (Entscheidung 0011). Einzeln herauslösbar sind nur Animationen und Montagen, nicht die Logik. |
| e) Gefühl | Wirt-Bild: Manny mit Großschwert und Bogen auf dem Rücken im Motion-Matching-Lauf, Demo-Welt bunt und klobig (Vorlagen-Bäume). Kampf-Gefühl nicht messbar (Tasten erreichen Play ohne Benutzer nicht); die Combat-Master-Clips (Powerful Sword) kennen wir aus dem Schwert-Kapitel als wuchtig. Kein Crimson-Desert-Eindruck aus dem Paket selbst, das liefert nur Mechanik. |
| f) Lizenz | ACF Ultimate (Fab, Dark Tower Interactive) steht **nicht** im Fab-Export vom 28.09. (`docs/fab-library/fab_library.json`): Kaufnachweis bei S7even erfragen. Combat Master ohne Kaufnachweis (Lizenzliste). GASP-Anteile sind Epics (kostenlos). |

**Urteil Runde 2:** Größter Umfang (Reiten, Schwimmen, Klettern, Kampf, Koop fertig), aber ein komplettes C++-Gerüst mit eigenem Inventar und Speichern, das nicht neben UMPS laufen darf. Kein Kandidat als Grundlage. Wert: Vorlage, wie Reiten, Klettern und Schwimmen als Bauteile aussehen; Animationsquelle (Pferd, Klettern) nur mit geklärter Lizenz.

**Lehren:** Kompilierfehler-Dialog hat bei 656×342 die Knöpfe an gleicher Stelle von rechts unten (Play −140/−18). Actor-Namen zwischen PIE-Welten sind nicht verlässlich gleich; Spieler über `PlayerState`/Controller zuordnen. Zweiter PlayerStart der Demo liegt im Wasser.

## Runde 3: Kandidat 2 AGLS v2.0.0 (09.11., 17:36–17:40, Editor aus `Downloads\AGLS v2 5.8`, 6,2 GB)

**Was es ist:** „Advanced Game Locomotion System“ v2 von Jakub W. (Patreon), Nachfolger von ALS V4: Blueprint-Projekt mit sieben eigenen Plugins (`ClimbingNavigation`, `CombatCore`, `IWALS_AbilitySystem`, `JakubAnimNodes`, `JakubCableComponent`, `HelpfulFunctions`, `GraphDebbuger`), 19 Karten (Blockout-Teststrecken, Zombie- und Menschen-KI-Szenen). Editorstart 48 s. Alte Ash-Unterlagen dazu: Entwurf `archiv/vor-umps/superpowers/specs/2026-11-02-agls-nutzung-design.md` (nur Klettern, Überspringen, Schwimmen übernehmen).

| Punkt | Befund |
|---|---|
| a) Skelett | Träger `AnimMan` auf **`ALS_Mannequin_Skeleton` (UE4-Mannequin)** mit `AGLS_PlayerAnimBP`. MetaHuman-Beispiel `ALS_Taro_CharacterBP`: ein **verschmolzenes** MetaHuman-Mesh (`SK_MetahumanTaro_Combined`, eigenes Skelett und AnimBP) plus Manny-Umrechnungs-Mesh (`Manny_BetterRetarget_AnimInst`). Für `MH_Ash_M` passt der Verschmelz-Weg nicht (Ash-Kleidung ist modular mit Masken); bliebe Laufzeit-Umrechnung UE4→MetaHuman vom AnimMan-Träger, etwa 1 Tag, mit den bekannten UE4-Fallen (Mittelhand-Ketten, [Gedächtnis metahuman-retarget-lessons]). |
| b) Umfang | 2912 Sequenzen, 519 Montagen, 275 Pose-Search-Datenbanken (Motion Matching für die Fortbewegung), 13 Chooser. Gehen 575, Laufen 474, Sprint 51, Ducken 320, Springen 208, **Klettern/Kante/Leiter/Traversal 269** (freies Hängen, Pickel-Klettern, Leitern, Kletter-Navigation für KI), **Schwimmen 16** (Tauchen, ins Wasser fallen), Rolle 19, Nahkampf 80 (Faustkampf, Trefferreaktionen), Treffer/Tod 93, **Verletzt-Posen 14** (`ALSP2_Injured_*`), Deckungssystem, Rutschen/Fallschaden. **Fehlt:** Reiten 0, Block/Parade 0, Waffenkampf. |
| c) Koop | **Nur Einzelspieler gedacht** (`ALS_GameMode_SP`): Im Play mit 2 Spielern spawnen beide als `ALS_AnimMan_CharacterBP`, Positionen stimmen (0 cm, `ReplicateMovement` an), aber kein einziges Bewegungs-Bauteil repliziert (`repl=False` bei Klettern, Schwimmen, Deckung, Nahkampf, Traversal, Bewegungs-Parametern), der Gast wirft Fehler („Only Local Player Controllers can be assigned to widgets“, `GetPlayerCharacter` None) und seine Kamera steckt im Blockout (`tests/bilder/2026-11-09-bewegung/agls-gast-laufen.png` einfarbig). Koop-Fähigkeit wäre ein eigener Umbau. |
| d) Technik | `Character` + CharacterMovement, Logik in Blueprint-Bauteilen (`BP_DynamicClimbingComponent_v2`, `BP_SwimmingComponent`, `BP_LadderClimbingComponent`, `BP_TraversalActionsComponent`, `BP_CoverSystemV2`, `BP_MeleeCombatComponent`, `BP_FallDamageAndSliding`, `BP_MatchedMontageComponent`, `MovementParamsControl`), eigene C++-Anim-Knoten, GAS, eigener Kamera-Manager. **Zu UMPS:** CMC passt, aber die Bauteile hängen an `ALS_Base_CharacterBP` und am UE4-Skelett-AnimBP; UMPS-Figur ist Manny (UE5). Übernahme = Bauteile lösen + 2912 Clips oder zumindest Klettern/Schwimmen auf Manny umrechnen + Replikation nachbauen: 5–8 Bautage, hohes Risiko. Kein Konflikt mit Inventar/Speichern (hat keins). |
| e) Gefühl | Wirt-Bild (`agls-wirt-laufen.png`): AnimMan mit Gewehr im Lauf, reaktionsschnell im ALS-Stil, Blockout-Welt. Stärke ist das Klettern (Hängen, Pickel), nicht Wucht; filmischer Eindruck kommt aus dem Paket nicht. |
| f) Lizenz | Patreon-Produkt (Jakub W.), nicht im Fab-Export; Lizenzbedingungen hängen an der Patreon-Stufe. **Nachweis und Bedingungen bei S7even erfragen**, bevor ein Clip nach H:\ASH geht. |

**Urteil Runde 3:** Als Grundlage nein (Einzelspieler, UE4-Skelett, Blueprint-Geflecht). Als **Quelle für Klettern, Leitern, Schwimmen und Verletzt-Posen** die beste der Sichtung, und als Vorlage für die Kletter-Logik von Slice-Punkt S3, nur mit geklärter Lizenz und eigener Replikation.

## Runde 4: Kandidat 3 Action Adventure Movement (offen)

## Runde 5: Vergleich und Empfehlung (offen)

## Weitere Möglichkeiten und Ideen (wird je Runde ergänzt)

## Lizenz und Herkunft (für `docs/reference/lager-lizenzen.md`)
- Combat Master Combat Anims Bundle: laut Lizenzliste (Nachtrag 25.10.) ohne Kaufnachweis, vor Verwendung klären.
- GASP: Epic, kostenlos, Standardlizenz, Kennzeichen „Verwendung mit KI zulässig: Nein“ (Gedächtnis gasp). Herkunft der MP-/Mutable-Fassung in Runde 4 prüfen.
- ACF Ultimate, AGLS v2, Action Adventure Movement: in den Runden 1–3 prüfen.
