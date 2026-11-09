# Plan: Probe-Tag „GASP-Puppe in H:\ASH“

Datum: 09.11.2026 (ohne Editor, Auftrag Überwacher) · Bezug: Roadmap Nr. 8 und 10, [Bewegungs-Sichtung](../../analysis/2026-11-09-bewegung-metahuman-vergleich.md) (Abschnitt Gegenprobe), [Gegenprobe A](../../analysis/2026-11-09-bewegung-gegenprobe-a.md), [GASP-Probe 11.10.](../../archiv/vor-umps/analysis/2026-10-11-gasp-probe-bericht.md), [U5-Plan](2026-11-05-u5-figur.md), Entscheidung S7even 09.11. (MetaHuman zur Laufzeit umrechnen)

## Ziel
Ein Bautag belegt, ob die GASP-Bodenbewegung (Motion Matching) über eine **unsichtbare UEFN-Puppe** auf der UMPS-Figur `ThirdPersonCharacter` mit `MH_Ash_M` läuft, ohne eine einzige UMPS- oder GASP-Animation umzurechnen. Am Ende steht die Entscheidung **Puppe** oder **einmalige Umrechnung der GASP-Clips auf den Manny** (Weg C). Wege A (kompatibles Skelett) und B (Trägerwechsel) sind nach der Gegenprobe aus.

**Messgrößen** (Soll · Abbruch):
| Größe | Wie gemessen | Soll | Abbruch |
|---|---|---|---|
| Koop-Abweichung Wirt/Gast | 2 Fenster Listen Server, Position derselben Figur in beiden Welten über PlayerState zugeordnet (Skript wie 09.11., nicht über Actor-Namen) | ≤ 60 cm (wie GASP 5.8 heute) | > 150 cm oder Fremdspieler rutscht/T-Pose |
| Hände und Finger am MetaHuman | Welt-Transform von `hand_r`, `hand_l`, `weapon_r`-Sockel im Play, Stand und Lauf, gegen Ausgangsstand (Schritt 0) | ≤ 2 cm, ≤ 5° | > 5 cm oder sichtbar schiefer Griff (Nahbild) |
| Bildrate | `stat unit` bei 1 und 2 Fenstern, 1920×1080, gegen Ausgangsstand | Einbruch ≤ 15 % | > 30 % |
| T-Pose-Bilder | Zählung der Bilder bis zur ersten gültigen Pose nach Spawn | 0 sichtbar | T-Pose länger als 0,2 s |
| UMPS-Funktionen | Schwimmen, Liegen, Leiter, Rolle, Werkzeug-Montage, Schwert, Bogen, Ich-Sicht im Play | alle wie vorher | eine davon kaputt ohne klaren Fix |

## Voraussetzungen
- U5 u1–u3 abgenommen: `MH_Ash_M` ist die Spielfigur, Becken ≈ 86 cm, `check_player_hair.py` grün; Plugin `MetaHumanCharacter` in H:\ASH an oder Körper auf das Common-Skelett umgehängt.
- H:\ASH sauber committet; Probe auf eigenem Zweig `probe-gasp-puppe` (Rückweg = Zweig verwerfen). Große Dateien unter `/Game/Vendor/GASP/` in `.gitignore` und Sicherung `H:/ASH_Sicherung` (wie `Shared/BaseAssets`), `WIEDERHERSTELLEN.md` nachziehen.
- GASP 5.8 liegt unter `G:\UnrealProjects\GameAnimationSample` (unverändert lassen). Nur ein Editor offen, Bildschirm an, Editor auf Englisch, MCP Port 8000, RAM ≥ 12 GB frei.
- Kontrollbilder 1920×1080 nach `H:/ASH/Saved/qa/probe/` (`HighResShot 1920x1080` je PIE-Welt, danach umbenennen `probe_NN_<name>.png`).
- Lehren 11.10. bereitlegen: T-Pose bis zum ersten Update, Bein-Kette bis Fußballen, Tick-Reihenfolge, Drehrate 540°/s, Fußschritt-Brücke, Enum-Konflikte.

## Aufgaben

### Schritt 0: Ausgangsstand messen (1 h)
- **Tun:** Auf dem aktuellen Stand (ohne Änderung) Play mit 1 und 2 Fenstern auf `L_AshTests`: `stat unit` notieren, Koop-Abweichung messen, Hand-/Sockel-Transforme im Stand und Lauf per Python auslesen, Nahbild Hände mit Axt und Schwert.
- **Prüfung:** Werte in `Saved/qa/probe/ausgang.json`. **Bilder:** `probe_00_ausgang_lauf.png`, `probe_00_ausgang_haende.png`. **Abbruch:** keiner.

### Schritt 1: Plugins und Konsolenvariablen (1 h)
- **Tun:** In `Ash.uproject` aktivieren: PoseSearch, Chooser, MotionWarping, AnimationWarping, AnimationLocomotionLibrary, BlendStack, CurveExpression, **Mover, NetworkPrediction, MovieSceneAnimMixer**, DrawDebugLibrary. Aus GASPs `Config/DefaultEngine.ini` den Block `[/Script/Engine.DataDrivenConsoleVariableSettings]` (27 `DDCvar.*`-Zeilen) und die PoseSearch-Einstellungen übernehmen; `DDCvar.PawnClass` nicht gebraucht. Editor neu starten.
- **Prüfung:** Log ohne Plugin-Fehler, Play auf `L_AshTests` läuft wie Schritt 0. **Abbruch:** ein Plugin lädt in 5.8 nicht oder bricht UMPS (Mover darf aktiv sein, wird nicht benutzt).

### Schritt 2: GASP-Inhalte umziehen (2 h)
- **Tun:** Aus dem GASP-Projekt per Migrate nach H:\ASH: `SKM_UEFN_Mannequin` mit Skelett, Physik und IK-Rig; Ordner `Characters/UEFN_Mannequin/Animations` (2008 Clips, 155 Pose-Search-Datenbanken, 33 Schemata, Chooser `CHT_*`); `SandboxCharacter_CMC_ABP`, `BPI_SandboxCharacter_Pawn`, `BPI_SandboxCharacter_ABP`, Strukturen `S_CharacterPropertiesFor*`, `S_TraversalCheck*`, Enums (vor dem Umzug in H:\ASH die UMPS-Enums `E_MovementMode`/`E_Stance` gegen Namensgleichheit prüfen, GASP-Enums notfalls mit Vorsilbe `GASP_` umbenennen); `AC_TraversalLogic`, Notifies `BP_NotifyState_*`, `BP_AnimNotify_FoleyEvent_*`; `RTG_UEFN_to_UE5_Mannequin` mit `IK_UEFN_Mannequin` und `IK_UE5_Mannequin_Retarget`. Danach im Editor nach `/Game/Vendor/GASP/` verschieben, Umleitungen aufräumen. Herkunft in `docs/reference/lager-lizenzen.md` (Epic, Standardlizenz, KI-Kennzeichen).
- **Prüfung:** Registry: keine Verweise auf `/Game/Characters/UEFN_Mannequin` oder `/Game/Blueprints/` des GASP-Projekts; Pose-Search-Datenbanken bauen ihre Indizes (Dauer notieren). **Abbruch:** Indizes bauen nicht oder brauchen > 30 min je Start.

### Schritt 3: Puppe an der Figur (2 h)
- **Tun:** An `ThirdPersonCharacter` eine `SkeletalMeshComponent` **`GaspPuppe`** (Kind der Kapsel, Versatz wie `Mesh`): `SKM_UEFN_Mannequin`, Anim-Klasse `SandboxCharacter_CMC_ABP` **unverändert**, Hidden in Game, kein Schatten, `VisibilityBasedAnimTickOption = AlwaysTickPoseAndRefreshBones`, Kollision aus. Tick-Reihenfolge: `Mesh` tickt nach `GaspPuppe` (`AddTickPrerequisiteComponent`), MetaHuman-Teile danach. `ThirdPersonCharacter` bekommt das Interface `BPI_SandboxCharacter_Pawn` (11 Funktionen; Struktur mit 19 Feldern aus `SandboxCharacter_CMC` portieren: `UpdateMovement_PreCMC`, `CalculateDirection`, `GetDesiredGait` aus IA_Sprint/IA_Crouch, Max-Speed/Beschleunigung/Bremsen/Reibung, `OnLanded` → JustLanded, Stance aus UMPS-Ducken, RotationMode nach UMPS-Kamera, InputState aus IA_Move/Jump). Bauteile `MotionWarping` und `AC_TraversalLogic` dazu. Fußschritt-Brücke: GASP-Foley-Notifies an UMPS-Schritt-Ereignis hängen.
- **Prüfung:** Puppe kurz sichtbar schalten: läuft im Play synchron zur Eingabe, Chooser wählt Datenbanken (Log `LogPoseSearch` ohne Fehler), keine Blueprint-Laufzeitfehler. **Bild:** `probe_01_puppe_sichtbar.png`. **Abbruch:** Chooser verweigern das Interface ohne Sandbox-Klasse → dann wie 11.10. angepasste ABP-Kopie erlauben (eine Änderung, protokollieren); scheitert auch das, Weg C.

### Schritt 4: Bodenbewegung in `ABP_Human` (2 h)
- **Tun:** In `ABP_Human` vor den Zustandsautomaten einen Knoten **Retarget Pose From Mesh** (Quelle `GaspPuppe`, Umrechner `RTG_UEFN_to_UE5_Mannequin`); seine Pose ersetzt die Zustände Idle/Moving (Gehen, Laufen, Sprint, Ducken, Springen, Landen), solange `E_PlayerMovementMode` Gehen/Fallen ist. Swimming, Prone, Ladder, Gliding, Vehicle, Ragdoll, Overlay-Slot `UpperBody`, `DefaultSlot`, Aiming-Layer, Hand-IK, Fuß-Control-Rig und Linked Layer Ich-Sicht bleiben dahinter unverändert. T-Pose-Schutz: erste Bilder aus gespeicherter Pose überblenden. Bein-Kette im Umrechner bis zum Fußballen, Root-Motion-Op prüfen.
- **Prüfung:** Am MetaHuman: Stand, Gehen, Laufen, Sprint, Ducken, Springen, Stopp, Drehen (Drehrate gegen UMPS-Kamera), dazu Axt-Montage, Schwert-Kombo, Bogen-Zug im Lauf, Schwimmen, Liegen, Leiter, Rolle, Ich-Sicht. **Bilder:** `probe_02_lauf.png`, `probe_03_ducken.png`, `probe_04_sprint_stopp.png`, `probe_05_axt_lauf.png`, `probe_06_haende_nah.png` (Vergleich zu `probe_00_ausgang_haende.png`). **Abbruch:** Hände > 5 cm/5° daneben, Montagen brechen, eine UMPS-Funktion ohne Fix kaputt.

### Schritt 5: Koop und Bildrate (1,5 h)
- **Tun:** Play 2 Fenster Listen Server auf `L_AshTests`: Gast läuft, stoppt, dreht; Wirt beobachtet und umgekehrt; Abweichung messen; Puppe des Fremdspielers tickt (Pose-History aus repliziertem Tempo). `stat unit` bei 1 und 2 Fenstern.
- **Prüfung:** Soll-Werte der Tabelle. **Bilder:** `probe_07_koop_wirt.png`, `probe_08_koop_gast.png`, `probe_09_stat_unit.png`. **Abbruch:** Fremdspieler rutscht > 1 m, T-Pose, Bildrate −30 %.

### Schritt 6: Traversal-Stichprobe (1 h, nur wenn 3–5 grün)
- **Tun:** Ein GASP-Hindernisblock auf `L_AshTests` (Hof „Figur“), Taste für Traversal auf eine freie UMPS-Eingabe.
- **Prüfung:** Vault und Mantle am Block, im Koop sichtbar. **Bild:** `probe_10_vault.png`. **Abbruch:** keiner (Ergebnis geht in die Roadmap-Schätzung von Schritt 3 des Umbau-Plans).

### Abschluss
- Bericht `docs/analysis/<datum>-probe-gasp-puppe-bericht.md` (Gebaut, Entscheidungen, Gelernt, Fehler, Offen) mit allen Messwerten gegen Schritt 0; Zeile in STAND, Roadmap Nr. 10.
- Grün: Zweig `probe-gasp-puppe` nach `main` in H:\ASH mergen, Testkarte Hof „Figur“ um Prüfpunkt „Bewegung“ ergänzen, Handtest-Seite. Rot: Zweig stehen lassen, Entscheidungsvorlage an S7even.
- Commit je Schritt auf dem Probe-Zweig; Löschfragen (alte UMPS-Loco-Zustände) erst nach Ja von S7even.

## Entscheidungsvorlage: Puppe oder einmalige Umrechnung
| Kriterium | Puppe (Weg D) | Umrechnung (Weg C) |
|---|---|---|
| Umgerechnete Animationen | 0 | 2008 GASP-Clips + 155 Datenbanken + 33 Schemata neu (Skript, 1,5–2,5 Tage) |
| Laufzeitkosten je Spieler | zweite Umrechnung (Puppe → Träger → MetaHuman), NPCs frei | keine zusätzliche |
| Risiko Hände/Griffe | gering (UMPS-Griffe bleiben) | mittel (Umrechnungs-Artefakte, `_MH1`-Falle, Root-Motion-Op) |
| Koop | Puppe muss beim Fremdspieler ticken (11.10. bestanden) | wie heute |
| Wartung | zwei Skelette im Projekt, Tick-Reihenfolge | ein Skelett, GASP-Updates müssen neu umgerechnet werden |
| **Wahl** | **wenn Schritt 4 und 5 grün** | wenn Bildrate oder Koop der Puppe rot, Hände aber grün |

## Lizenz-Tor und Nachweise
- **Vor dem Klettern-Schritt (Umbau-Plan 5):** Kaufnachweis **Action Adventure Movement 2.0.17** (nicht im Fab-Export vom 28.09.). Ohne Nachweis kein Clip und kein Bauteil daraus nach H:\ASH; Klettern wird dann eigenes Kapitel mit anderer Quelle.
- Offen weiterhin: Kaufnachweise **ACF Ultimate 4.5**, **AGLS v2** (Patreon-Stufe), **Combat Master** (seit 25.10.), Herkunft **GASP_MP**. GASP selbst: Epic, Standardlizenz Personal, Kennzeichen „Verwendung mit KI zulässig: Nein“ (Trainingsverbot, Spielnutzung frei).

## Offene Fragen für S7even (je mit vorläufiger Antwort)
1. **Drehung der Figur:** GASP dreht in Laufrichtung mit 540°/s, UMPS so wie heute. Vorläufig: UMPS-Verhalten behalten, GASP-RotationMode daran ausrichten; Vergleich im Play zeigen.
2. **Probe auf eigenem Zweig in H:\ASH** (`probe-gasp-puppe`) und bei Grün mergen? Vorläufig: ja.
3. **Wenn die Puppe rot ist:** darf Weg C (2008 GASP-Clips einmalig umrechnen) gebaut werden, obwohl möglichst wenig umgerechnet werden soll? Vorläufig: ja als Rückfall, weil nur Vendor-Clips betroffen sind und UMPS-Animationen unberührt bleiben; Wege A und B bleiben aus.
4. **Werkzeug- und Waffenhaltungen:** UMPS-Overlay-Posen behalten oder GASP-Overlay? Vorläufig: UMPS behalten (Griffe und Halter passen heute).
5. **Puppen-Weg auch für menschliche NPCs** (`ABP_AIHuman`)? Vorläufig: nein, erst nach Messung der Bildrate mit mehreren Figuren.
6. **GASP-Clips im Git oder nur in der Sicherung?** Vorläufig: nur Sicherung (`.gitignore` wie `Shared/BaseAssets`), wegen LFS-Grenze.
