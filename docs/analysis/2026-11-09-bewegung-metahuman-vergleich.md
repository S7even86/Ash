# Sichtung: Bewegungspakete für den MetaHuman in Ash (H:\ASH)

Datum: 09.11.2026 (Loop, Runde 0 begonnen 16:35) · Auftrag S7even · Bezug: [Entscheidung 0011](../decisions/0011-umps-als-grundlage.md), [Plan U5 Figur](../superpowers/plans/2026-11-05-u5-figur.md), [Übergabe Probe der harten Teile](2026-11-08-uebergabe-probe-harte-teile.md), Gedächtnis gasp, metahuman-retarget-lessons

Artifact-Seite mit Bildern, Bewertung und Urteils-Knöpfen: https://claude.ai/artifact/Qu6bJNNSh2acf1u83bb31E (Quelle `../tests/seiten/2026-11-09-bewegung-metahuman-vergleich.html`, Urteile in der Sammlung `bewertung`, Wahl in `wahl/bewegung-2026-11-09`).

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

## Runde 4: Kandidat 3 Action Adventure Movement System 2.0.17 (09.11., 17:39–17:43, Editor E:\Testprojekte\ActionAdventureMovement, 3,9 GB)

**Was es ist:** „Action-Adventure Movement System“ (AAMS) von Travisty Games, Version 2.0.17, reines Blueprint-Paket mit einer Schaukarte (`AAMSShowcase`: Vaulting/Mantling, Kanten, Seile, Balken, Wandlauf, Schwimmen, Aufzug). Zwei Spielfiguren: `BP_ExampleCharacter` (Zustandsautomat) und `BP_ExampleCharacter_MotionMatching` (Standard der Karte). Editorstart 30 s.

| Punkt | Befund |
|---|---|
| a) Skelett | Träger **UE5-Mannequin `SK_Mannequin`** (Manny-Skelett, eigenes Maskottchen-Mesh). Motion-Matching-Clips liegen auf dem UEFN-Mannequin (`Demo/MotionMatching/Characters/UEFN_Mannequin`). **MetaHuman-Beispiel mitgeliefert:** `BP_RetargetedMetaHuman_MM` und `_SM` mit **modularem** MetaHuman (Body, Face, Hoodie, Pants, Shoes als eigene Bauteile auf `metahuman_base_skel`) hinter `ABP_GenericRetarget`, genau das Muster der Ash-Kleidung (Leader-Pose, getrennte Teile). `MH_Ash_M` einhängen: Bauteile tauschen, Umrechner prüfen, etwa ein halber Tag. Der Träger ist derselbe wie bei der UMPS-Figur (Manny), damit entfällt ein Skelettwechsel. |
| b) Umfang | 1294 Sequenzen, 187 Montagen, 55 Pose-Search-Datenbanken, 3 Chooser. Gehen 247, Laufen 248 (darunter Wandlauf), Sprint 45, Ducken 244, Springen 92, **Klettern/Kante/Traversal 159** (gestütztes und freies Hängen, Mantling, Balken, Seile), **Schwimmen 21** (Tauchen, Sprung ins Wasser), Rolle 8. **Fehlt:** Reiten 0, Nahkampf 0, Block 0, Zustände 0. |
| c) Koop | **Im Play belegt** (Listen Server, 2 Spieler): beide spawnen als `BP_ExampleCharacter_MotionMatching`, keine Fehler im Log, die Bewegungs-Bauteile `AC_Climb`, `AC_Action`, `AC_Adventure`, `AC_State`, `AC_Interact` replizieren, `ReplicateMovement` an. Wirt- und Gastbild zeigen jeweils beide Figuren (`tests/bilder/2026-11-09-bewegung/aams-wirt-laufen.png`, `aams-gast-laufen.png`). Positionsvergleich wieder durch vertauschte Namen unbrauchbar (10 m = Spawn-Abstand). |
| d) Technik | `Character` + CharacterMovement, Logik in wenigen Blueprint-Bauteilen (Climb, Action, Adventure, State, Interact, Footsteps, Compass, Elevator, PreCMCTick), Motion Matching optional, kein C++, kein eigenes Inventar oder Speichern. **Zu UMPS:** derselbe Träger (Manny, CMC), Bauteile statt Basisklasse, keine Überschneidung mit Inventar, Speichern oder Sitzungen: der am leichtesten einhängbare Kandidat. Schätzung Einbau in H:\ASH (Klettern, Mantling, Schwimmen an `ThirdPersonCharacter`, Kletterkanten in den Bauteilen): 3–4 Bautage. Risiko: Reibung mit UMPS-Zuständen (Schwimmen hat UMPS schon als State in `ABP_Human`), Kamera-Übergaben. |
| e) Gefühl | Bilder: Maskottchen im Lauf vor der Mantling-Wand, Gast steht daneben; Bewegung sauber, aber neutral, Demo im Comic-Stil. Wucht entsteht nicht durch das Paket; Traversal-Montagen sind nutzbar, Stil kommt aus Ash. |
| f) Lizenz | Fab-Produkt von Travisty Games (Doku travistygames.com), **nicht im Fab-Export vom 28.09.**: Kaufnachweis bei S7even erfragen. Marktplatz-Standardlizenz vermutet. |

**Urteil Runde 4:** Bester Kandidat für **Klettern, Mantling, Seile und Schwimmen** als Zusatz zur UMPS-Figur: gleicher Träger, Bauteile ohne Gerüst, Koop läuft, MetaHuman-Beispiel modular wie bei Ash. Fortbewegungs-Kern und Kampf liefert es nicht.

## Runde 5: Vergleich und Empfehlung (09.11., 17:45)

### Bewertung (0 = nein, 1 = schwach, 2 = brauchbar, 3 = gut)

| Kandidat | a) Skelett / MetaHuman | b) Umfang | c) Koop | d) Technik zu UMPS | e) Gefühl | f) Lizenz | Summe |
|---|---|---|---|---|---|---|---|
| Epic GASP 5.8 | 2 (Laufzeit-Umrechnung wie Kellan) | 2 (Fortbewegung, Traversal, Rutschen; kein Schwimmen, Reiten, Kampf) | 3 (Play belegt, 60 cm) | 3 (CMC-Variante, keine Überschneidung) | 3 (Motion Matching, gewichtige Übergänge) | 3 (Epic, kostenlos) | **16** |
| GASP_MP 5.7 + Mutable | 2 | 2 | 1 (Mover, in 5.8 nicht prüfbar) | 0 (zweites Gerüst, in 5.8 kaputt) | 0 (nicht messbar) | 1 (Herkunft unklar) | 6 |
| ACF Ultimate 4.5 | 2 | 3 (Reiten, Schwimmen, Klettern, Kampf) | 3 (Play belegt) | 0 (komplettes C++-Gerüst) | 1 | 1 (Kaufnachweis offen) | 10 |
| AGLS v2 | 1 (UE4-Skelett) | 3 (Klettern 269, Schwimmen, Verletzt-Posen) | 0 (Einzelspieler) | 1 (Blueprint-Geflecht) | 2 | 1 (Patreon, offen) | 8 |
| Action Adventure Movement 2.0.17 | 3 (Manny-Träger, modularer MetaHuman) | 2 (nur Klettern, Mantling, Seile, Schwimmen) | 3 (Play belegt) | 3 (Bauteile, kein Gerüst) | 2 | 1 (Kaufnachweis offen) | 14 |

### Empfehlung: Mischung statt Paket

Kein Kandidat deckt alles ab, und zwei (ACF, GASP_MP) sind zweite Gerüste, die Entscheidung 0011 ausschließt. Die beste Mischung für die UMPS-Figur `ThirdPersonCharacter`:

1. **Fortbewegung aus Epic GASP 5.8** (CMC-Variante): Gehen, Laufen, Sprint, Ducken, Springen, Rutschen, Traversal (Vault, Hurdle, Mantle, Cliff), Starts, Stopps, Drehungen per Motion Matching. Der UMPS-Weg bleibt: Manny-Träger trägt die Animation, `MH_Ash_M` folgt über `ABP_Retarget_Metahuman` (Retarget Pose From Mesh). Nur die Zustandsautomaten Idle/Moving in `ABP_Human` werden durch das Motion-Matching-Graphstück ersetzt, die UMPS-Slots für Werkzeuge, Waffen, Fällen bleiben.
2. **Klettern, Mantling, Seile, Schwimmen aus Action Adventure Movement**: Bauteile `AC_Climb`, `AC_Action`, `AC_Adventure` an die UMPS-Figur, gleicher Manny-Träger, repliziert. Vorher prüfen, ob das UMPS-Schwimmen (`ABP_Human` Zustand Swimming) reicht. Deckt Slice-Punkt S3 (Klettern und Überspringen) ab.
3. **Kampf aus Ash** (Probe der harten Teile, Nr. 8, und Schaden Nr. 10): `AC_AshKampf`, Montagen 9CG und Powerful Sword in Slots, Kamerastoß. Kein Sichtungs-Kandidat liefert Kampf-Fortbewegung im Crimson-Desert-Stil; GASPs Interaktionen (Stoßen, Tackle, Takedown) sind die Vorlage für Hinrichtungen.
4. **Zustands-Haltungen** (müde, kalt, verletzt) als eigene Overlay-Schicht im ABP, Posen aus AGLS (`ALSP2_Injured_*`, nur mit geklärter Lizenz) oder einem kleinen Fab-Paket.
5. **Reiten** nicht aus dieser Sichtung: ACFs Reiter-Bauteil ist nur Vorlage; eigenes Kapitel später.

### Umbau-Plan für H:\ASH (nach der Probe Nr. 8 und U5 u1–u3)

| Schritt | Was | Prüfung | Schätzung |
|---|---|---|---|
| 0 | U5 u1–u3: `MH_Ash_M` ist die Spielfigur, Laufzeit-Umrechnung von Manny, Becken auf 86 cm, Koop mit zwei Fenstern | Nahbilder, `check_player_hair.py`, 2 Spieler | 1 Tag (steht im U5-Plan) |
| 1 | GASP 5.8 umziehen: UEFN-Mannequin, Animationen, 155 Pose-Search-Datenbanken, Chooser, `SandboxCharacter_CMC_ABP`, `AC_TraversalLogic`, MotionWarping; Ordner `/Game/Vendor/GASP/`, Herkunft in die Lizenzliste | Registry-Prüfung, keine Verweise ins Testprojekt | 0,5 Tag |
| 2 | Manny-Träger der UMPS-Figur auf UEFN-Mannequin + angepasstes GASP-ABP: Interface `BPI_SandboxCharacter_Pawn` auf UMPS-Werte (Geschwindigkeit, Gangart, Ducken, Sprung) abbilden, UMPS-Slots einbauen, `ABP_Retarget_Metahuman` auf den neuen Träger zeigen | Stand, Gehen, Laufen, Sprint, Ducken, Springen, Stopp, Drehen am MetaHuman; Werkzeug- und Waffen-Montagen laufen | 2–3 Tage |
| 3 | Traversal: Hindernisse der Ash-Bauteile (Zaun, Mauer, Fels) mit GASP-Traversal-Daten, Eingabe auf UMPS-Taste | Vault, Hurdle, Mantle an drei Hindernissen, Koop | 1 Tag |
| 4 | Koop-Feinheit: Trajektorie der Fremdspieler fürs Motion Matching (Pose-History aus repliziertem Tempo), zwei Fenster, Lauf und Stopp beim Gast ohne Rutschen | Gast-Bild beim Wirt, Wirt-Bild beim Gast | 1 Tag |
| 5 | AAMS-Bauteile Klettern, Mantling, Seile (und Schwimmen, falls UMPS nicht reicht) an die Figur, Kletterkanten an Bauteilen, Montagen auf Träger umrechnen | Kante greifen, hochziehen, Seil, Schwimmen; Koop | 3–4 Tage |
| 6 | Zustands-Overlay (müde, kalt, verletzt) mit Posen, Schalter aus den UMPS-Werten | drei Haltungen im Play, Koop | 1–2 Tage |
| | **Summe nach Schritt 0** | | **9–12 Bautage** (Roadmap Nr. 10 „Bewegung mit GASP“, S3) |

### Risiken
- Chooser und ABP von GASP verlangen die Sandbox-Klasse bzw. das Interface; die Probe vom 11.10. umging das mit einer versteckten Puppe. Falls nötig wieder so, sonst Interface nachbauen (Schritt 2 kann auf 4 Tage wachsen).
- Umrechnung Manny→MetaHuman zur Laufzeit: Haltung (Becken 86 cm, Füße), Hände; gilt schon heute für UMPS, wird mit Motion Matching nur sichtbarer.
- Speicher: GASP-Inhalt rund 7 GB, UMPS-Großordner 7,5 GB; erster Editorstart baut Pose-Datenbanken (Minuten), Grafikspeicher beim Play mit zwei Fenstern beobachten (Bluescreen 0x18).
- Koop: GASP ist nicht für Mehrspieler gebaut; Fremdspieler brauchen eine saubere Trajektorie, sonst rutschen sie (Schritt 4).
- Mover (GASP-Standard) bleibt außen vor: experimentell, bricht in 5.7→5.8, passt nicht zu UMPS.
- Lizenzen: GASP trägt das Kennzeichen „KI-Nutzung nein“ (nur Trainingsverbot, Spielnutzung frei); AAMS, ACF, AGLS ohne Kaufnachweis im Export; GASP_MP ohne Herkunft.
- Reihenfolge: erst Probe Nr. 8 und U5 u1–u3 (Entscheidung 0010), dann dieser Plan als Kapitel Nr. 10.

### Weitere Möglichkeiten und Ideen (Nutzen / Aufwand)
| Idee | Nutzen | Aufwand |
|---|---|---|
| Epic GASP direkt mit `MH_Ash_M` (Empfehlung oben) | gewichtige Fortbewegung, Traversal, Rutschen, kostenlos | 4–6 Tage (Schritte 1–4) |
| GASP-Interaktionen (Stoßen, Tackle, Takedown) als Hinrichtungs-Vorlage | Crimson-Desert-Wucht im Nahkampf | 2 Tage, nach Kampf-Kapitel |
| GASP Physics Control: Fallen, Verletzung, Aufstehen per Ragdoll | glaubwürdige Stürze von Klippen und Dächern | 1–2 Tage, Beta-Plugin, Koop prüfen |
| Zustands-Overlay mit Posen (AGLS Injured oder Fab-Paket „Injured/Exhausted“) | Hunger, Kälte, Verletzung sichtbar, passt zu U6b | 1–2 Tage plus Lizenz |
| UMPS-Schwimmen behalten statt AAMS | spart 1 Tag, weniger Reibung | 0,5 Tag Prüfung |
| Reiten: eigenes Fab-Paket (Pferd mit Reiter-Animationen) oder ACF-Reiter als Vorlage | Tal-Größe später, Transport | 3–5 Tage, eigenes Kapitel nach Gleichstand |
| Combat Master (Lager) für Kampf-Fortbewegung (Powerful Sword) | wuchtige Waffenhaltung beim Gehen | 1 Tag, Lizenz klären |
| Mutable-Kleidung (Beispiel GASP_MP) als Alternative zu Masken | ein Mesh statt Bauteile, Leistung | nur prüfen (Roadmap 148), nicht jetzt |
| Kamera: GASP-GameplayCamera gegen UMPS-Kamera | filmischere Kamera | später, Kamera-Kapitel; UMPS-Kamera bleibt |

### Fragen an S7even (eine Frage: die Urteile auf der Seite)
Auf der Artifact-Seite je Kandidat „Ja als Quelle / Nein / Später“ und die Wahl der Mischung. Dazu die Kaufnachweise für ACF Ultimate, AGLS v2 und Action Adventure Movement sowie die Herkunft von GASP_MP (Nachweise stehen in STAND unter „Wartet auf S7even“).

## Einbau-Einschätzung für das heutige H:\ASH (09.11., 18:00, offline abgelesen; Stand vor der Gegenprobe, Korrekturen im Abschnitt „Gegenprobe“)

### Was die UMPS-Figur heute ist
- `ThirdPersonCharacter`: `Character` mit CharacterMovement, Träger `SKM_Manny` auf **`SK_Mannequin` (UE5)**, Anim-Klasse `ABP_Human` (3,2 MB, UE5-Manny-Skelett), Ich-Sicht über `BPC_SPFP_PlayerComponent` + `ABP_SPFP_Manny_FirstPerson` (eigenes Arm-Modell), MetaHuman-Teile folgen über `ABP_Retarget_Metahuman` (Retarget Pose From Mesh, `RTG_metahuman`).
- `ABP_Human`: Zustandsautomaten Idle/Moving mit Direction, Speed, Leaning, Turning, dazu **Swimming**, Crouch, Sprint, Ragdoll, Overlay (`UpperBody`-Slot für Werkzeuge und Waffen über `PDA_SPFP_HoldableAnimSettings`), Fahrzeug-Interface, Slots `DefaultSlot`, `UpperBody`. Eingaben: IA_Move, Look, Jump, Crouch, **Prone**, Sprint, **Roll**, Aim, Primary, Interact, Slot_01–09, Reload, Emote, Drone, UpgradeMode, SurvivalSense; ein Kontext `IMC_Default`.
- UMPS-Animationen sind dünn: UE5_Manny 171 Dateien (84 MB, 40 Montagen), UE4_Manny 69 (8 Montagen), Metahuman 29 (10 Montagen). Das ist der Grund, warum die Bewegung heute flach wirkt, und zugleich der Grund, warum der Tausch überschaubar bleibt: nur rund 50 Montagen hängen am Träger.
- Plugins fehlen alle: PoseSearch, Chooser, MotionWarping, AnimationWarping, AnimationLocomotionLibrary, BlendStack, CurveExpression (in H:\ASH nur MCP, Python, Water, Oceanology, Vehicles, LiveLink, Steam, AdvancedSessions). Mover wird nicht gebraucht.
- Platz: H: 165 GB frei, Content 17,9 GB (BaseAssets 7,4 GB, nicht im Git). GASP-Animationen UEFN 2,7 GB plus Datenbanken.

**Entscheidung S7even 09.11. abends (über die Leitung):** Der MetaHuman wird **zur Laufzeit umgerechnet**, nicht die Animationen. Es bleibt beim UMPS-Weg: die Manny-Trägerfigur bewegt sich, `MH_Ash_M` folgt über `ABP_Retarget_Metahuman` (Retarget Pose From Mesh) und ersetzt Oskar; die Kleidung hängt per Leader-Pose dran. Animationen werden nur im Einzelfall fest umgerechnet, wenn eine Hand genauer greifen muss. Prüfpunkte aus dem alten Ash: Becken auf 86 cm, Füße, Finger (Mittelhand-Ketten), `check_player_hair.py`. **Folge für diesen Plan:** Der Träger bleibt Manny; GASP-Clips müssen darauf laufen, also zuerst Weg A (UEFN als kompatibles Skelett) prüfen. Weg B (Träger auf UEFN, rund 50 UMPS-Montagen umrechnen) nur mit S7evens Ja, Weg C (2050 GASP-Clips umrechnen) entfällt. Die MetaHuman-Kette (`ABP_Retarget_Metahuman`, `RTG_metahuman`) bleibt in jedem Fall unverändert.

### Die drei Nahtstellen
1. **Skelett.** GASP liegt auf dem UEFN-Mannequin, UMPS auf dem UE5-Manny. Drei Wege: (A) `SK_UEFN_Mannequin` als **kompatibles Skelett** von `SK_Mannequin` eintragen (gleiche Knochennamen, andere Proportionen): GASP-Clips laufen direkt auf dem Manny-Träger, kleine Fußfehler per IK; billigster Weg, aber Wirkung auf die Pose-Search-Datenbanken ungeprüft. (B) Träger auf `SKM_UEFN_Mannequin` tauschen und die rund 50 UMPS-Montagen mit dem IK-Umrechner UE5→UEFN umrechnen (GASP liefert den Umrechner in Gegenrichtung); MetaHuman-Kette auf `RTG_UEFN_to_Metahuman_nrw` umhängen; sauberster Weg, 1 Tag Mehrarbeit. (C) GASP auf Manny umrechnen und 155 Datenbanken neu bauen: nicht empfohlen. **Vorschlag: A als halbtägige Probe, sonst B.**
2. **Anim-Blueprint.** GASPs Chooser verlangen genau die Klasse `SandboxCharacter_CMC_ABP` (Lehre 11.10.). Daher nicht kopieren, sondern GASPs ABP als **verknüpften Anim-Graph (Linked Anim Graph) in `ABP_Human` einhängen**: Bodenbewegung (Stand, Gehen, Laufen, Sprint, Ducken, Springen, Rutschen, Traversal) kommt aus GASP, alles andere bleibt UMPS (Schwimmen, Liegen, Ragdoll, Fahrzeug, Ich-Sicht, Overlay-Slot für Werkzeuge und Waffen, Emotes, Rolle). `ThirdPersonCharacter` bekommt das Interface `BPI_SandboxCharacter_Pawn` (Struktur `S_CharacterPropertiesForAnimation`: Geschwindigkeit, Beschleunigung, Gangart, Haltung, Bodenkontakt) aus seinen UMPS-Werten. Eingaben: UMPS-Tasten bleiben, GASP-Gangart aus IA_Sprint/IA_Crouch abgeleitet.
3. **Koop.** CharacterMovement repliziert Geschwindigkeit und Beschleunigung, daraus baut GASP die Trajektorie der Fremdspieler; 11.10. veranschlagte „Netz-Glättung 1–2 Tage“. Messbar mit zwei Fenstern (Gast läuft, Wirt-Bild ohne Rutschen).

### Zugewinn
- Bewegung mit Gewicht: Starts, Stopps, Drehungen, Lehnen, Ducken/Schleichen, Rutschen, Hindernis-Übergänge aus 2050 Clips statt 171; der größte sichtbare Sprung Richtung Crimson-Desert-Stil, der mit Animationen allein möglich ist.
- Slice-Punkt S3 (Klettern und Überspringen) wird zur Hälfte miterledigt (Vault, Hurdle, Mantle, Cliff), die andere Hälfte kommt mit den AAMS-Bauteilen.
- Später anschließbar: GASP-Interaktionen (Stoßen, Tackle, Takedown) für Hinrichtungen, Physics-Control-Stürze, Idle-Pausen.
- Kostenlos, Standardlizenz, keine Paket-Spuren nötig (Ordner `/Game/Vendor/GASP/`).

### Risiken (Gewichtung)
| Risiko | Wahrscheinlichkeit | Folge | Gegenmittel |
|---|---|---|---|
| Kompatibles Skelett (A) verbiegt Pose-Suche oder Füße | mittel | Weg B nötig, +1 Tag | halbe Tages-Probe mit Abbruchkriterium |
| Chooser/Interface-Kopplung an die Sandbox-Klasse | hoch (bekannt) | Schritt 2 wächst auf 4 Tage | GASP-ABP unverändert als verknüpfter Graph, Interface auf der UMPS-Figur |
| UMPS-Funktionen am ABP brechen (Schwimmen, Liegen, Werkzeug-Overlay, Ich-Sicht, Emotes) | mittel | Regressionen im Spiel | Hybrid statt Ersatz, Prüfliste je Funktion, Testkarte |
| Fremdspieler rutschen (Trajektorie) | mittel | Koop sieht schlechter aus als heute | Messung mit zwei Fenstern vor dem Abschluss, Glättung 1–2 Tage |
| Traversal braucht Kantendaten an Ash-Bauteilen (House Forge) | hoch | ohne Daten kein Vault an eigenen Mauern | Skript für Quaderteile, Rest von Hand; Umfang in Schritt 3 |
| Speicher und Git: 2,7 GB Animationen | sicher | LFS-Budget, Klonzeit | wie BaseAssets: `/Game/Vendor/GASP` in `.gitignore` + Sicherung `H:/ASH_Sicherung` |
| Erster Editorstart baut 155 Datenbanken, RAM beim Koop-Play | sicher | Minuten Wartezeit, Bluescreen-Gefahr bei Bildschirm aus | Datenbanken einmal bauen, Play nur mit Bildschirm an |
| MetaHuman-Umrechnung wird sichtbarer (Becken, Hände) | mittel | wie heute, nur auffälliger | U5 u3 zuerst (Becken 86 cm), Finger-Ketten prüfen |
| Zeit: 9–12 Bautage vor Bauen und Welt | sicher | M1 rückt um rund zwei Wochen | S7even hat die Reihenfolge am 09.11. so entschieden; Probe-Tag als Ausstieg |

### Was nicht geht oder nicht mitkommt
- Kein Schwimmen, Liegen, Reiten, Nahkampf aus GASP: bleibt UMPS bzw. Ash.
- GASP-Kamera (GameplayCamera) und GASP-Eingabe werden nicht übernommen.
- NPCs bleiben vorerst auf `ABP_Human`; Motion Matching für viele NPCs kostet Leistung und Datenbank-Speicher.

### Aufwand und Reihenfolge
Nach Probe Nr. 8 und U5 u1–u3: **Probe-Tag** (Skelett A gegen B, Linked Anim Graph läuft, 2 Spieler) → Entscheidung → Schritte 1–4 (4–6 Tage) → AAMS-Klettern (3–4 Tage) → Zustands-Overlay (1–2 Tage). Zusammen 9–12 Bautage, mit Puffer 14. Ausstieg nach dem Probe-Tag kostet einen Tag.

**Kleiner Weg, falls die Zeit fehlt:** `ABP_Human` behalten und nur GASP-Clips (Idle-Pausen, Drehungen, Schleichen, Rutschen, Landungen) in die vorhandenen Zustände legen: 1–2 Tage, etwa ein Drittel des Gefühls, kein Traversal.

## Gegenprobe durch zwei unabhängige Prüfer (09.11., 18:45; Auftrag S7even)

Beide Prüfer haben nur gelesen (Skelett-Knochen, Namens-Tabellen und Verweise aus den `.uasset`-Dateien geparst, Logs, Fab-Export), keinen Editor gestartet. Volltexte: [Gegenprobe A: MetaHuman und Animationen](2026-11-09-bewegung-gegenprobe-a.md), [Gegenprobe B: Gesamtbericht](2026-11-09-bewegung-gegenprobe-b.md). Von 26 Stichproben stimmen 20, zwei sind falsch, vier ungenau. Die Richtung der Empfehlung hält, die Nahtstellen-Analyse der Einbau-Einschätzung nicht in allen Teilen. **Die Korrekturen unten gelten; die Einbau-Einschätzung oben ist der Stand vor der Gegenprobe.**

### Was falsch oder zu optimistisch war
| Behauptung oben | Befund der Prüfer | Folge |
|---|---|---|
| Weg A: UEFN-Mannequin als kompatibles Skelett, „kleine Fußfehler“ | Skelette geparst: UMPS-Manny 161 Knochen, UEFN 91 (87 gemeinsam, 74 Twist-Helfer nur Manny). **Bindepose weicht im Mittel 10,4° ab, Hände 25°, Finger 20–28°, `spine_01` 18°**, Becken 2,8 cm tiefer. Kein Skelett trägt einen Kompatibel-Eintrag; Epic selbst nutzt für Manny den IK-Umrechner `RTG_UEFN_to_UE5_Mannequin`. | **Weg A entfällt.** Griffe und Hände würden sichtbar brechen. |
| Weg B: „rund 50 UMPS-Montagen umrechnen, 1 Tag“ | Am Träger hängen **171 Assets** (120 Sequenzen, 40 Montagen, 7 Blendspaces, 4 ABP) plus Sockel, virtuelle Knochen, Fuß-Control-Rig, Ich-Sicht-ABP und die MetaHuman-Kette; ein Umrechner UE5→UEFN existiert nicht. | Weg B = 3–4 Tage und Handtest aller Griffe; nur letzter Rückfall. |
| „Mover wird nicht gebraucht“ | `SandboxCharacter_CMC_ABP` importiert `/Script/Mover` und `/Script/MovieSceneAnimMixer`, `AC_TraversalLogic` ebenfalls Mover. | Plugins Mover, NetworkPrediction, MovieSceneAnimMixer, DrawDebugLibrary müssen an (Mover-Pawn bleibt ungenutzt); dazu 27 `DDCvar`-Konsolenvariablen und PoseSearch-Einstellungen aus GASPs `DefaultEngine.ini`. |
| MetaHuman-Kette „`RTG_metahuman`“ | Kette ist `BFL_Metahuman` → `ABP_Retarget_Metahuman` → **`RTG_UE5Manny_Metahuman`** (Quelle `SKM_Manny`, Retarget-Pose Oskar `m_tal_nrw`). Körpermesh der Figur ist `SKM_Manny_Simple`. | Name korrigiert; Kette bleibt bei Weg C und D unverändert. |
| „`MH_Ash_M` ersetzt Oskar, Kette unverändert“ | `SKM_MH_Ash_M_BodyMesh` hängt am **Plugin-Skelett** `/MetaHumanCharacter/…/metahuman_base_skel` (Creator-Körper, kein fester Körpertyp); Oskar am `/Game/MetaHumans/Common/…`-Skelett (gleiche 354 Knochen, anderes Asset). Plugin `MetaHumanCharacter` ist in H:\ASH **nicht aktiv**. | U5 u2/u3: Plugin einschalten oder Körper umhängen, Retarget-Pose am Creator-Körper prüfen (Becken 86 cm, Fußballen, Mittelhand). An die Leitung gemeldet. |
| „Linked Anim Graph in `ABP_Human`“ | Braucht gleiches Skelett (also A oder B); Notifies der GASP-Clips und `AC_TraversalLogic` rufen `BPI_SandboxCharacter_ABP` auf der besitzenden Anim-Instanz und liefen ins Leere; das Pawn-Interface hat 11 Funktionen, die Struktur 19 Felder, deren Berechnung in `SandboxCharacter_CMC` steckt (rund 1 Tag Portierung). | Statt Linked Graph die **Puppe** (unten). |
| Koop GASP „✓ belegt“ | Belegt ist nur der **Mover-Pawn**; die empfohlene CMC-Variante lief heute nicht im Koop. Die Probe vom 11.10. hat Koop mit Puppe und MetaHuman bestanden. | Koop der CMC-Puppe im Probe-Tag messen; Matrix korrigiert. |
| AAMS „Motion-Matching-Clips auf UEFN“ | AAMS liefert GASP-Clips (905 `M_Neutral_*`), 55 Datenbanken und Schema **auf `SK_Mannequin` (UE5-Manny)**. | AAMS beweist, dass GASP-Clips auf den UMPS-Träger umgerechnet werden können (Weg C). |
| Zahlen GASP 2050/143 | 2008 Sequenzen, 137 Montagen (Dateinamen); GASP_MP 16 statt 15 kaputte Blueprints; AGLS ist echtes C++ (302 cpp-Dateien). | Größenordnung stimmt; Matrix korrigiert. |
| Fehlende Lehren vom 11.10. | T-Pose bis zum ersten Update, Bein-Kette bis Fußballen, Tick-Reihenfolge (`AddTickPrerequisiteComponent`, sonst 90° verdreht), Drehrate 540°/s, Fußschritt-Brücke (eine Elternklasse statt 2000 Clips), Enum-Konflikte `E_Stance`/`E_MovementMode`, Root-Motion-Op auf `root`, `_MH1`-Falle. | In den Probe-Tag und Schritt 2 aufgenommen. |
| Matrix | AAMS Rutschen „–“ → ✓ 11 (Slide 4 + SlopeSlide 7); AAMS Leitern „–“ → ✓ 14; GASP Koop → (✓) nur Mover-Pawn; AGLS C++; GASP Lizenz Personal + KI-Kennzeichen; ACF mit Combat-Master-Hinweis. | Matrix berichtigt (Anhang und Seite). |

### Berichtigte Empfehlung für den Einbau
**Weg D „Puppe“ (Prüfer A) als Hauptweg:** eine unsichtbare `SKM_UEFN_Mannequin`-Komponente an `ThirdPersonCharacter` trägt das **unveränderte** `SandboxCharacter_CMC_ABP` (Chooser, Notifies, Traversal bleiben intern); `ThirdPersonCharacter` bekommt `BPI_SandboxCharacter_Pawn` (19 Felder, Logik aus `SandboxCharacter_CMC` portiert), MotionWarping und `AC_TraversalLogic` als Bauteile; `ABP_Human` holt vor seinen Zustandsautomaten die Bodenbewegung per `RetargetPoseFromMesh` von der Puppe mit Epics fertigem `RTG_UEFN_to_UE5_Mannequin`; Swimming, Prone, Leiter, Gleiten, Fahrzeug, Ragdoll, Overlay, Hand-IK, Slots und Ich-Sicht bleiben wie heute; der MetaHuman folgt wie heute über `RTG_UE5Manny_Metahuman`. **Null umgerechnete Animationen** (weder UMPS 171 noch GASP 2008), Epics eigenes Muster (`BP_Manny`), am 11.10. im Koop bestanden. Preis: zweite Laufzeit-Umrechnung je Spielerfigur (NPCs nicht betroffen), Tick-Reihenfolge Puppe → Träger → MetaHuman.

**Weg C (Prüfer B) als Alternative:** GASP-Clips einmalig per Skript mit `RTG_UEFN_to_UE5_Mannequin` auf `SK_Mannequin` umrechnen und 155 Datenbanken + 33 Schemata neu bauen (1,5–2,5 Tage, so hat es AAMS gemacht); dann läuft das GASP-ABP direkt am Träger ohne Puppe und ohne zweite Umrechnung. Widerspricht aber dem Wunsch, wenig umzurechnen (2008 Clips, Hand-Artefakte möglich), und braucht die `_MH1`- und Root-Motion-Regeln.

**Wege A und B entfallen.** Entscheidung D gegen C im **Probe-Tag** (Puppe im Koop mit zwei Fenstern, Bildrate mit zwei Umrechnungen, Chooser nur mit Interface, Drehlogik gegen UMPS-Kamera).

### Berichtigter Plan und Aufwand
| Schritt | Änderung gegenüber oben |
|---|---|
| 0 | wie oben; **zusätzlich** Plugin `MetaHumanCharacter` in H:\ASH oder Körper auf das Common-Skelett umhängen, Retarget-Pose am Creator-Körper prüfen |
| 1 | Plugins: PoseSearch, Chooser, MotionWarping, AnimationWarping, AnimationLocomotionLibrary, BlendStack, CurveExpression, **Mover, NetworkPrediction, MovieSceneAnimMixer, DrawDebugLibrary**; 27 `DDCvar`-Variablen und PoseSearch-Einstellungen übernehmen; Enum-Konflikte `E_MovementMode`/`E_Stance` vorab umbenennen |
| Probe-Tag | neu: D gegen C, Koop mit CMC-Puppe messen, Bildrate, T-Pose/Tick-Reihenfolge, Drehrate; Ausstieg möglich |
| 2 | Puppe statt Linked Graph; Interface mit 19 Feldern portieren; Fußschritt-Brücke; 2–3 Tage |
| 3 | Traversal-Kantendaten für 197 Bauteile: Skript für Quaderteile, Rest Hand; 1–2 Tage |
| 4 | Koop-Messung bleibt (CMC noch nicht belegt) |
| 5 | **Lizenz-Tor vor AAMS**: Kaufnachweis, sonst Klettern eigenes Kapitel; 4–6 statt 3–4 Tage |
| Summe | **11–15 Bautage** nach Schritt 0 (9–12 nur bei glattem Probe-Tag) |

### Was die Prüfer bestätigt haben
Zahlen der Pose-Search-Datenbanken und Chooser aller Pakete, UMPS-Animationsbestand 171/69/29, Bauteile und Größen der Figuren, alle Log-Aussagen der Play-Läufe, Lizenzlage (GASP im Fab-Export, ACF/AAMS/AGLS nicht), Chooser-Bindung an `SandboxCharacter_CMC_ABP`, UEFN-Knochen als Teilmenge der Manny-Knochen, das Nein zu ACF, AGLS und GASP_MP als Grundlage, AAMS als bester Zusatz (eher unterbewertet: Motion Matching auf dem UMPS-Skelett, Rutschen, Leitern). NPCs nutzen `ABP_AIHuman`, `ABP_Zombie` usw., nicht `ABP_Human`; die NPC-Leistung bleibt unberührt.

## Tabelle je Bewegungsart: Grundart und Tausch (10.11., 0:15)

**Entscheidung S7even (10.11., 0:10, nach Ansicht aller Kandidaten):** GASP_MP 5.7 + Mutable fällt weg (läuft in 5.8 nicht). ACF und Action Adventure Movement sind „ganz ok“, daraus dürfen Mechaniken genommen werden. Vorgehen: **eine Grundart, dann je Bewegungsart tauschen**, nicht jedes Paket als Ganzes. Grundart ist GASP 5.8 (frei, 5.8, MetaHuman-Beispiel, Weg „Puppe“ ohne Umrechnen); AAMS liefert Klettern, Leitern, Seile; ACF und AGLS liefern nur Clips; Kampf bleibt Ash. Summe passt zur Schätzung 11–15 Bautage (ohne „später“).

| Bewegungsart | Grundart / Quelle | Clips | Lücke / offen | Aufwand |
|---|---|---|---|---|
| Unbewaffnet gehen, laufen, sprinten; Starts, Stopps, Drehen, Lehnen | **GASP 5.8** (Grundart, Weg „Puppe“) | 2008 Clips, 155 Datenbanken | keine; Koop der CMC-Puppe im Probe-Tag messen | Probe-Tag + Schritt 2 (3–4 Tage) |
| Ducken, Schleichen | GASP | 478 | keine | dabei |
| Springen, Fallen, Landen, Landerolle | GASP | dabei | keine | dabei |
| Traversal: Vault, Hurdle, Mantle | GASP | 79 | Kanten-Marker an Ash-Bauteilen (UMPS-Hausteile) | 0,5 Tag |
| Rutschen | GASP | 40 | keine | dabei |
| Ragdoll, Aufstehen | GASP (Physics Control) | 57 | Tod/Grab aus Paket 7e anbinden | 0,5 Tag |
| Klettern an Kanten, freies Hängen | **AAMS** (Bauteil, Manny-Skelett, Koop belegt) | 159 | Lizenz-Tor Kaufnachweis; Kletterkanten setzen | 2–3 Tage |
| Leitern, Seile, Balken | AAMS | 14 Leitern + Seile | Lizenz-Tor | 1 Tag |
| Schwimmen, Tauchen | **UMPS** `ABP_Human` hat Schwimmen; sonst AAMS | AAMS 21 | erst prüfen, ob UMPS reicht (Wasser-System Ash) | 0–1 Tag |
| Liegen (Prone) | UMPS `ABP_Human` | dabei | kein Paket hat es sonst | dabei |
| Rollen, Ausweichen | Clips aus AAMS (8) oder ACF (14 + 5 Montagen), als Montage in Ash | 8 / 19 | ACF-Clips einmal UEFN→Manny umrechnen (Skript) | 0,5–1 Tag |
| Bewaffnete Fortbewegung (Waffe in der Hand) | **Ash-Kampf**: vorhandene Sätze (Schwert, Bogen, Werkzeug) als Oberkörper-Schicht über GASP | Ash-Lager 1879 FBX | Schicht-Trennung (Upper Body Slot) auf der Puppe | 1–2 Tage |
| Nahkampf: Angriffe, Kombos, schwere Kombo, Aufladen | **Ash-Kampf** (Kombo-System, Schwert Teil 1–3) | Ash | ACF-Clips (75 + 19) nur als Quelle für Lücken, kein ACF-Gerüst | je Waffe laut Skill neue-waffe-werkzeug |
| Block, Parade | ACF-Clips als Quelle, Logik in Ash | ACF ✓ | kein Schild im Slice (Entscheidung) | später |
| Faustkampf | AGLS (80) oder ACF, nur Clips | 80 | Lizenz AGLS (Patreon) klären | später |
| Bogen | Ash (Essential Bow, Bogen-Kapitel) | Ash | Reste STAND Punkt 17 | dabei |
| Hinrichtung, Takedown | GASP Interaktionen | 40 | Paare je Gegner (Falle Hinrichtungs-Paare) | später |
| Zustandsposen verletzt, müde, kalt | AGLS verletzt (14); müde/kalt aus dem Lager (Quaternius CC0) oder selbst | 14 + Lager | kalt und müde hat kein Paket; Lizenz AGLS | 1–2 Tage |
| Sitzen, Smart Objects | GASP | ✓ | nach dem Slice | später |
| Reiten | ACF nur als Idee (Pferd, Wyvern) | – | nicht im Slice | – |
| Deckungssystem | – | – | nicht nötig (nur AGLS, Einzelspieler) | – |

## Lizenz und Herkunft (für `docs/reference/lager-lizenzen.md`)
- Combat Master Combat Anims Bundle: laut Lizenzliste (Nachtrag 25.10.) ohne Kaufnachweis, vor Verwendung klären.
- GASP: Epic, kostenlos, Standardlizenz, Kennzeichen „Verwendung mit KI zulässig: Nein“ (Gedächtnis gasp). Herkunft der MP-/Mutable-Fassung in Runde 4 prüfen.
- ACF Ultimate, AGLS v2, Action Adventure Movement: in den Runden 1–3 prüfen.

## Anhang: Funktionen je Paket

### Funktionen im Vergleich (✓ ja · (✓) teilweise oder schwach · – nein)

| Funktion | GASP 5.8 | AAMS 2.0 | ACF 4.5 | AGLS v2 | GASP_MP |
|---|---|---|---|---|---|
| Gehen, Laufen, Sprint | ✓ Motion Matching | ✓ MM oder Zustände | ✓ MM (GASP-Einbau) | ✓ MM (ALS-Stil) | ✓ MM |
| Starts, Stopps, Drehungen, Lehnen | ✓ | (✓) | (✓) | ✓ | ✓ |
| Ducken, Schleichen | ✓ 478 | ✓ 244 | ✓ 272 | ✓ 320 + Stealth | ✓ 283 |
| Springen, Fallen, Landen | ✓ | ✓ | ✓ | ✓ | ✓ |
| Rutschen | ✓ 40 | ✓ 11 | – | (✓) Fallschaden/Rutsch | ✓ 40 |
| Rolle, Ausweichen | – (nur Landerolle) | (✓) 8 | ✓ 14 + 5 Montagen | ✓ 19 | – |
| Traversal: Vault, Hurdle, Mantle | ✓ 79 | ✓ | ✓ | ✓ | ✓ 78 |
| Klettern an Kanten, freies Hängen | – | ✓ 159 | ✓ 57 + 25 | ✓ 269 (+ Pickel) | – |
| Leitern | – | ✓ 14 | ✓ | ✓ | – |
| Seile, Balken, Wandlauf | – | ✓ | – | – | – |
| Schwimmen, Tauchen | – | ✓ 21 | (✓) 6 | ✓ 16 | – |
| Reiten | – | – | ✓ Pferd, Wyvern | – | – |
| Liegen (Prone) | – | – | – | – | – |
| Deckungssystem | – | – | – | ✓ | – |
| Ragdoll, Aufstehen | ✓ Physics Control, 57 | – | ✓ Bauteil | (✓) 4 | – |
| Zustandsposen (verletzt, müde, kalt) | (✓) 1 Pose | – | – | ✓ 14 verletzt | (✓) Overlay verletzt |
| Nahkampf mit Waffen, Kombos | – | – | ✓ 75 + 19, Kombo-Graph | – | – |
| Faustkampf | – | – | (✓) | ✓ 80 | – |
| Block, Parade | – | – | ✓ | – | – |
| Hinrichtung, Takedown | ✓ Interaktionen 40 | – | (✓) 1 | – | – |
| Schusswaffen | – | – | ✓ | ✓ Gewehr | ✓ modular |
| Smart Objects, Sitzen | ✓ | (✓) Plattenspieler | – | (✓) Türen, Hebel | ✓ |
| Fahrzeuge, Boot | – | – | ✓ | (✓) Pickup | – |
| Koop: Bewegung repliziert | (✓) belegt nur mit Mover-Pawn, CMC offen | ✓ belegt | ✓ belegt | – Einzelspieler | (✓) angelegt, 5.8 nicht prüfbar |
| Lobby, Sitzungen, Steam | – | – | – | – | ✓ |
| Inventar, Ausrüstung | – | – | ✓ eigenes | (✓) Gegenstände | ✓ eigenes |
| Speichern | – | (✓) einfach | ✓ eigenes System | – | – |
| Bausystem, Quests, Dialoge, KI | – (NPC-Patrouille) | – | ✓ alles | (✓) KI | (✓) KI-Controller |
| MetaHuman-Beispiel | ✓ Kellan (Laufzeit) | ✓ modular | (✓) nur NPC | (✓) verschmolzen | ✓ Mutable |
| Träger-Skelett | UEFN-Mannequin | UE5-Manny (auch die MM-Clips) | UEFN-Mannequin | UE4-Mannequin | UEFN-Mannequin |
| Bewegungs-Technik | Mover 2.0 oder CMC | CMC | CMC (ACF-Unterklasse) | CMC | Mover 2.0 |
| Blueprint oder C++ | Blueprint | Blueprint | C++ (62 Module) | Blueprint + C++-Plugins (302 cpp) | Blueprint |
| Läuft in 5.8 | ✓ | ✓ | (✓) UI-Fehler | ✓ | – 15 Blueprints kaputt |
| Lizenz | Epic, frei (Personal), KI-Kennzeichen | Fab, Nachweis offen | Fab, Nachweis offen; Combat Master offen | Patreon, Nachweis offen | Herkunft unklar |
| Umfang: Clips / Datenbanken | 2008 / 155 | 1294 / 55 | 1417 + 502 / 55 | 2912 / 275 | 1637 / 154 |
| Passt zu UMPS als Grundlage | ✓ Fortbewegung | ✓ Zusatz-Bauteile | – zweites Gerüst | – | – zweites Gerüst |

### Einzelheiten je Paket
 (aus Bauteilen, Namenslisten und Zählungen, 09.11.)

### Epic Game Animation Sample 5.8 (`G:\UnrealProjects\GameAnimationSample`)
- Fortbewegung per Motion Matching: Stand, Gehen, Laufen (Jog), Sprint, Starts, Stopps, Drehungen auf der Stelle, Pivots, Lehnen (Lean-Blendspaces), Idle-Pausen, Strafe-Modus, Gangart-Wechsel (IA_Walk, IA_Sprint).
- Ducken und Schleichen (478 Clips), Springen, Fallen, Landen (leicht, schwer), Rutschen (Slide, Übergang in Sprint).
- Traversal: Vault, Hurdle, Mantle, Klippenkante fangen (Catch Cliff), mit Chooser und Motion Warping; Hindernisse brauchen Kantendaten (Interface).
- Interaktionen zwischen Figuren: Stoßen, Tackle, Takedown aus allen Winkeln, im Stehen, Gehen, Laufen (40 Clips).
- Physics Control: Ragdoll-Pawn mit Fallschutz, Verletzungen, Rudern, Rolle, Aufstehen vorn/hinten per Motion Matching (57 Clips), eigener Spielmodus `GM_Sandbox_Ragdoll`.
- Smart Objects: Sitzen auf Bänken, Interaktions-Montagen, NPC mit StateTree-Patrouille, NPC-Karte.
- Blick-Steuerung (Look-At POI) per Control Rig (experimentell), Locomotor-Beispiel (Lauf-Mech).
- Sichtwechsel der Figur: Manny, Quinn, Echo, Twinblast, UE4-Mannequin, MetaHuman Kellan über Laufzeit-Umrechnung (`ABP_GenericRetarget`, 8 IK-Umrechner).
- Zwei Figuren: `SandboxCharacter_Mover` (Mover 2.0) und `SandboxCharacter_CMC` (CharacterMovement); Gameplay-Kamera, Fußschritt-Ereignisse (Foley), Debug-Anzeige (GameAnimationWidget).
- Eingaben: Move, Look, Walk, Sprint, Crouch, Jump, Traverse, Strafe, Aim, Interact, Takedown, TriggerRagdoll, NextPawn, NextVisualOverride, TeleportToTarget, TwinStick-Aim.
- Zahlen: 2050 Sequenzen, 143 Montagen, 155 Pose-Search-Datenbanken, 15 Chooser. **Nicht drin:** Schwimmen, Reiten, Nahkampf, Waffen, Inventar, Speichern, Mehrspieler-Lobby.

### GASP_MP 5.7 + Mutable (`E:\Testprojekte\GASP_MP57_MUTABLE`)
- Alles aus GASP 5.7 (Fortbewegung, Ducken, Springen, Traversal, Rutschen, Smart Objects, Locomotor; 1637 Clips, 154 Datenbanken; ohne die 5.8-Interaktionen und ohne Ragdoll-Pawn).
- Mehrspieler-Schicht: Lobby mit Spielerplätzen (auch Team-Deathmatch), Sitzungen über AdvancedSessions/Steam (`GM_Session`, `PC_Session`), Spielinstanz, PlayerState, Spielmodus-Liste mit Optionen, Figur-Farbwahl (DT_CharacterCustomization), Zuschauer-Kamera, Todeskamera.
- Inventar mit replizierten Fächern, Zerlegen (Dismantle), automatisches Aufheben, Hand-/Beutel-/Rucksack-/Helm-Plätze, Inspektor.
- Waffen-Bauteil mit modularen Schusswaffen (Läufe, Körper, Griffe, Magazine, Visiere, Schäfte als Mutable-Objekte), Sprengstoff-Bauteil, XP-Bauteil, KI-Controller, Spawnpunkte.
- Mutable-Charakteranpassung: Kopf, Stiefel, Cyborg-Arme, Augen, Grooms, zwei MetaHumans (Kazoo, Rhea) plus Kato, Kleidungs-Bauteile (Top, Bottom, Shoes), MetaHuman-LiveLink-ABP.
- Overlay-System im ALS-Stil: Grundposen ALS/GASP/männlich/weiblich, Overlays Fass, Fernglas, Bogen, Kiste, gefesselte Hände, verletzt, Pistole, Gewehr.
- **Stand 5.8:** 15 Blueprints kompilieren nicht (Mover-Modi, Mutable-Knoten). Herkunft der Zusatzschicht unbekannt.

### ACF Ultimate 4.5 + FullSample + Combat Master (`G:\ACFTest`)
- Spieler-Bauteile: Interaktion, Vault, Dialog, Ragdoll, Ich-Sicht, Reiter (Pferd, Wyvern), Team, Schaden, Ausrüstung/Inventar, GAS-Statistik (Leben, Ausdauer, Werte, Stufen), Effekte, Animations-Master, Schießen, Deckungshaltung (Block, Parade), Fähigkeiten/Aktionen, Status-Effekte, Leiter, Klettern, Traversal, Figur-Initialisierung, eigene CharacterMovement, Umriss, Kombo, Fertigkeitsbaum, Fach-Verwaltung, Motion Matching (GASP-Einbau mit 55 Datenbanken).
- Gerüst-Module (62, C++): KI-Framework (Gruppen, Routinen, Begleiter, Wahrnehmungs-Gitter), Aktionen, RPG-System (Attribute, Stufen), Bausystem, Cheat-Manager, Kombo-Graph mit Editor, Dialogsystem mit Editor, Ich-Sicht, GAS, Ladebildschirm, Lokalisierung, Karten (Minimap, Weltkarte), Moralsystem, Questsystem mit Editor, Speichersystem, Fertigkeitsbaum, Editor-Erweiterungen und Assistent.
- FullSample: offene Welt mit Händlern (Kaufen, Verkaufen, Münzen), Gegnern (Nahkampf, Schusswaffe, Spinne, Hinterhalt, Übungspuppe), Begleiter, NPC-Tagesabläufe, Boot, Auto, Pferd, Wyvern, Beute, MetaHuman-NPC, Menükarte; Oberfläche für Inventar, Ausrüstung, Werte, Attribute, Quests, Spielstände, Bauen, Handel.
- Bewegung und Kampf (1417 Clips, 141 Montagen): Gehen 335, Laufen 239, Sprint 46, Ducken 272, Springen 79, Klettern/Vault/Leiter 57 + 25 Montagen, Schwimmen 6, Ausweichen/Rolle 14 + 5, Reiten 21 + 5, Angriff/Kombo 75 + 19, Block/Parade 10 + 2, Hinrichtung 1, Treffer/Tod 12, Sprungangriff.
- Combat Master (502 Clips, UE4-Mannequin): Handsome Sword V1/V2, Powerful Sword, Dynamic Sword & Shield V1–V3, Katana V1–V3, Twin Sword, Hand-to-Hand (Faustkampf), je mit Demo-Karte.
- **Stand 5.8:** 13 Oberflächen-Blueprints mit Kompilierfehlern, Umrechner-Profil wirft Laufzeitfehler; Kaufnachweis offen.

### AGLS v2.0.0 (`Downloads\AGLS v2 5.8`)
- Fortbewegung im ALS-Stil mit Motion Matching (275 Datenbanken, 2912 Clips): Gehen, Laufen, Sprint, Schleichen (Stealth), Ducken 320, Springen 208, Drehen, Lehnen, Bewegungs-Parameter-Steuerung, Aufzeichnungsszene für eigene Bewegungen.
- Klettern (269 Clips): dynamisches Kantenklettern v2 (gestützt, freies Hängen, Ecken, Sprung zur nächsten Kante), Pickel-Klettern mit Kletterhalterungen, Leitern (hoch, runter, rutschen, aufspringen), Kletter-Navigation für KI, „sich gegenseitig hochhelfen“, Kletter-Volumen zum Anpassen.
- Schwimmen 16 (Tauchen, ins Wasser fallen, Übergänge), Deckungssystem v2 (geduckt, stehend, links/rechts), Traversal-Aktionen (Vault), Rutschen und Fallschaden, Rolle 19, Aufstehen 4, Verletzt-Posen 14 (links/rechts, oben/unten), Trefferreaktionen 93.
- Nahkampf-Bauteil (Faustkampf, Trefferreaktionen nach Körperteil, 80 Clips), Waffen-Interaktion (Gewehr Perun-x16 mit Schießen und Nachladen, Granate, Fernglas, Axt, Messer, Bogen als Halter-Plätze), Gegenstands-Interaktion.
- KI: Menschen-KI (9 Beispielszenen), Zombie-KI mit eigener Fortbewegung, Kletter-Navigationslinks; Fahrzeug zum Einsteigen (Pickup, Chaos Vehicles).
- Umgebung: Türen, Schubladen, Tore, Hebel, Knöpfe, Kippschrank, schweres Objekt heben, Seil-Bauteil (Cable), Prototyp-Baukasten (Grid-Level, Blockout).
- Technik: eigene Anim-Knoten (C++), GAS (IWALS), CombatCore, Kamera-Manager mit Verhalten, Figur-Konfigurator, MetaHuman-Beispiel Taro (verschmolzen) und Manny-Umrechnung, Spielmodus nur Einzelspieler.

### Action-Adventure Movement System 2.0.17 (`E:\Testprojekte\ActionAdventureMovement`)
- Fortbewegung wahlweise Zustandsautomat oder Motion Matching (55 Datenbanken, 1294 Clips): Gehen 247, Laufen 248, Sprint 45, Ducken 244, Springen 92, Rolle 8, Wandlauf mit Seitenwechsel.
- Klettern und Traversal (159 Clips): Kanten gestützt und freies Hängen, Greifen nach oben/unten/seitlich, Ecken, Mantling, Vaulting, Balkengang (Beam), Seile und Hakenpunkte (Seillängen 500/750/1000), Kletter-IK, Zustands-Notifies.
- Schwimmen 21: Schwimmen, Tauchen, Sprung ins Wasser, Arschbombe (Cannonball).
- Bauteile: Climb, Action, Adventure, State, Interact, Footsteps, Compass, Elevator (Aufzug), PreCMCTick; Interaktionsobjekte (Plattenspieler), Tötungs-Volumen, Speichern (BP_SaveGame), Tutorial-Aktoren, Kompass-Anzeige.
- Figuren: Travisty-Maskottchen, MetaHuman-Beispiele modular (Body, Face, Hoodie, Pants, Shoes) für beide Bewegungsarten, umgerechnete Beispiele (`ABP_GenericRetarget`).
- Schaukarte `AAMSShowcase` mit Zonen für Vaulting/Mantling, Kanten, Seile, Wasser, Aufzug; Mehrspieler-Bauteile replizieren.
- **Nicht drin:** Kampf, Waffen, Reiten, Zustände, Inventar.

## Aus STAND übernommen (10.11.2026)

- **Bewegungs-Sichtung für den MetaHuman (09.11. ab 16:35, Loop, Testprojekte, kein Bau in H:\ASH):** Runde 0 fertig: `MH_Ash_M` fehlt in H:\ASH (Spielfigur ist Oskar über `BFL_Ash`, `ABP_Human` am Manny, kein Motion Matching); für Priorität 1 fehlen u1–u3 aus dem [U5-Plan](superpowers/plans/2026-11-05-u5-figur.md) (etwa 9 h). Runde 1 GASP_MP fertig (17:20): 5.7-gebunden, in 5.8 haben 15 Blueprints Kompilierfehler (Mover, Mutable), Play spawnt nur den Zuschauer; als Ganzes ein zweites Gerüst, kein Kandidat. Runde 1b Epic-GASP 5.8 fertig (17:27): Koop im Play mit 2 Spielern belegt (60 cm Abweichung), CMC-Variante passt zur UMPS-Figur, 2050 Clips Motion Matching, kein Schwimmen, Reiten, Nahkampf. Runde 2 ACF fertig (17:36): Koop-Play mit 2 Spielern läuft (Wirt läuft, Gast schwimmt), größter Umfang (Reiten, Klettern, Schwimmen, Kampf), aber komplettes C++-Gerüst mit eigenem Inventar und Speichern: als Ganzes kein Kandidat; Kaufnachweis ACF offen. Runde 3 AGLS v2 fertig (17:40): Koop-Play spawnt 2 Spieler mit stimmigen Positionen, aber Einzelspieler-Bauteile (Klettern, Schwimmen, Deckung nicht repliziert, UI-Fehler beim Gast), UE4-Skelett; stark bei Klettern/Traversal (269 Clips), Schwimmen, Verletzt-Posen; Lizenz Patreon klären. Runde 4 Action Adventure Movement fertig (17:43): Koop-Play sauber, Manny-Träger wie UMPS, Bauteile ohne Gerüst, Klettern/Mantling/Seile/Schwimmen (159 + 21 Clips), modulares MetaHuman-Beispiel; kein Kampf, kein Reiten. Alle Testprojekt-Editoren zu. Runde 5 fertig (17:50): [Vergleichsseite](https://claude.ai/artifact/Qu6bJNNSh2acf1u83bb31E) veröffentlicht; Empfehlung Mischung GASP-Fortbewegung (CMC-Variante, Laufzeit-Umrechnung) + Klettern/Schwimmen aus Action Adventure Movement + Kampf aus Ash, 9–12 Bautage nach U5 u1–u3; Seite `tests/seiten/2026-11-09-bewegung-metahuman-vergleich.html`. **Einbau-Einschätzung (18:00, S7even-Frage):** UMPS-Figur offline gelesen (Manny-Skelett, `ABP_Human` mit Schwimmen/Liegen/Overlay, 171 Clips, keine Motion-Matching-Plugins); Weg = GASP-ABP als verknüpfter Anim-Graph in `ABP_Human`, Skelett-Probe (kompatibles Skelett oder UEFN-Träger), Risiken und Zugewinn im Bericht; Probe-Tag als Ausstieg. **Gegenprobe (18:45, zwei unabhängige Prüfer, Auftrag S7even):** Richtung hält; berichtigt: Weg „Puppe“ statt kompatiblem Skelett (null umgerechnete Animationen), 171 statt 50 UMPS-Assets am Träger, Mover-Plugin nötig, `MH_Ash_M` braucht das MetaHumanCharacter-Plugin in H:\ASH, Koop der CMC-Variante noch ungemessen, 11–15 Bautage. [Gegenprobe A](analysis/2026-11-09-bewegung-gegenprobe-a.md), [B](analysis/2026-11-09-bewegung-gegenprobe-b.md). Probe-Tag vorbereitet (Auftrag Überwacher, 19:15): [Plan GASP-Puppe](superpowers/plans/2026-11-09-probe-gasp-puppe.md) für den Bau-Chat nach U5 u3. **Entscheidung S7even (10.11., 0:10):** GASP_MP raus (läuft in 5.8 nicht); ACF und Action Adventure Movement als Mechanik- und Clip-Quelle; Vorgehen „eine Grundart (GASP), dann je Bewegungsart tauschen“, [Tabelle je Bewegungsart](analysis/2026-11-09-bewegung-metahuman-vergleich.md#tabelle-je-bewegungsart-grundart-und-tausch-1011-015) im Bericht und auf der Seite. **Animationen Bestand und Bedarf (10.11., 0:45, S7even: erst UMPS-Animationen testen):** [Liste](analysis/2026-11-10-animationen-bestand-bedarf.md) mit 35 Handlungen (UMPS hat / Ash hat / fehlt / Quelle / Prüfen); harte Lücken bei UMPS: Springen und Landen, Benutzen und Aufheben, Trinken, Werkbank-Loop, Spieler-Treffer, Tod, Zustände, Sitzen und Schlafen; Schusswaffen, Zombies, Gleiten als Löschfrage am Schluss. [Sichtung](analysis/2026-11-09-bewegung-metahuman-vergleich.md).

## Aus STAND übernommen (15.11.2026)

- **Bewegungs-Sichtung (09.11., Loop fertig):** Urteile und Wahl der Mischung auf der [Vergleichsseite](https://claude.ai/artifact/Qu6bJNNSh2acf1u83bb31E); dazu Kaufnachweise (ACF Ultimate, AGLS v2, Action Adventure Movement, GASP_MP). Nichts nach H:\ASH übernommen. [Bericht](analysis/2026-11-09-bewegung-metahuman-vergleich.md). Gekürzt am 11.11.2026, [Einzelheiten](archiv/stand-fertig.md). **Ausgelesen 11.11. 15:32:** Epic GASP 5.8 ja, Action Adventure Movement ja (Notiz S7even: „schwimmen klettern, seile“), ACF Ultimate ja, GASP_MP ja, AGLS nein. Eine Wahl der Mischung ist nicht gespeichert; wird nachgefragt.
