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

## Runde 1b: Epic GASP 5.8 direkt (G:\UnrealProjects\GameAnimationSample) (offen)

## Runde 2: Kandidat 1 ACF Ultimate 4.5 (offen)

## Runde 3: Kandidat 2 AGLS v2 (offen)

## Runde 4: Kandidat 3 Action Adventure Movement (offen)

## Runde 5: Vergleich und Empfehlung (offen)

## Weitere Möglichkeiten und Ideen (wird je Runde ergänzt)

## Lizenz und Herkunft (für `docs/reference/lager-lizenzen.md`)
- Combat Master Combat Anims Bundle: laut Lizenzliste (Nachtrag 25.10.) ohne Kaufnachweis, vor Verwendung klären.
- GASP: Epic, kostenlos, Standardlizenz, Kennzeichen „Verwendung mit KI zulässig: Nein“ (Gedächtnis gasp). Herkunft der MP-/Mutable-Fassung in Runde 4 prüfen.
- ACF Ultimate, AGLS v2, Action Adventure Movement: in den Runden 1–3 prüfen.
