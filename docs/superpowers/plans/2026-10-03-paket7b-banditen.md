# Paket 7b Banditen – Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (Native, wie 7a). Steps use checkbox (`- [ ]`) syntax.

**Goal:** Ein Banditenlager im Tal mit 3 Nahkämpfern, 2 Bogenschützen und 1 Anführer, die Spieler angreifen, sich nicht gegenseitig bekämpfen, verletzt fliehen, das Lager gemeinsam verteidigen und nach `CampRespawnDays` neu besetzt werden – Aussehen aus dem Fantasy Characters Pack.

**Architecture:** Banditen sind Kinder der ESRPG-Menschen (`BP_Character_Human_Melee`/`_Archer`) – alle ESRPG-KI, Angriffe, Schaden, Tod und Loot bleiben. Das ESRPG-Modell (Jess) läuft unsichtbar weiter; darüber sitzt das Fantasy-Modell, das die Pose zur Laufzeit übernimmt (`RetargetPoseFromMesh`, Retargeter Jess → UE4-Mannequin). Eigenes Verhalten (Flucht, Abklingzeit, Ansturm, Lager) steckt in einem Bauteil `AC_AshBandit` und eigenen Behavior-Tree-Kopien; ESRPG-Dateien bleiben unverändert (Ausnahmen nur über `reference/esrpg-lehren.md`).

**Tech Stack:** UE 5.8.3, ESRPG V5, Epic Unreal MCP (Blueprint-DSL), Python im Editor, IK Retargeter.

**Spec:** `docs/superpowers/specs/2026-09-28-ash-slice-v2-design.md` §4.2 (Fragerunde Kampf B1–B5), Plan `docs/archiv/vor-umps/superpowers/plans/2026-09-28-ash-slice-v2-teil1.md` Task 7b. Grundlagen: `docs/reference/esrpg-lehren.md` §8 (KI, gelesen 03.10.), `docs/reference/esrpg-lehren.md` §1.5, `docs/archiv/vor-umps/analysis/2026-10-03-abgleich-tutorials.md` (+ Teil 2).

## Global Constraints

- Werte (Plan Task 7, `DT_AshCombatTuning`): `BanditDamage 30, LeaderDamage 40, BanditHealth 120, LeaderHealth 250, FleeBelowHealth 0.25, CampRespawnDays 5`.
- B2 Gruppen-KI: Nahkämpfer verteilen sich ums Ziel, Bogenschützen halten 10–20 m, Flucht unter `FleeBelowHealth`. B3 Anführer mit Spezialangriff (Ansturm, Ausweich-Fenster). B5 Lager nach Tagen neu besetzt.
- Spieler untereinander kein Schaden (C4); Banditen greifen Spieler an, nicht sich gegenseitig.
- Tutorial-Regeln: Construction Script der Basis im Kind **ohne Parent-Aufruf** überschreiben; Init-Logik in **BeginPlay** (Override von `Character Init` läuft seit 5.6 im Kind nicht); Treffer-Reaktion der Gegner mit **Abklingzeit**; eigene Notifies nur mit Autorität.
- Ohne Navigationsnetz bewegt sich keine KI und kein Spawnpunkt spawnt → Testkarte bekommt einen Navigations-Bereich.
- Neue Inhalte nur nach `/Game/Ash/Characters/Enemies/` und `/Game/Ash/Systems/Combat/` (vereinbarte Ordner); Packs nur über das Lager.

## Review Focus

1. Zwei Banditen bekämpfen sich nicht gegenseitig, auch nicht nach einem Fehlschlag in den anderen (Fraktion + Alarm).
2. Fliehender Bandit greift nicht weiter an, kommt nach Heilung/Abstand nicht in einer Schleife zurück; tot ist tot.
3. Mitspieler-Fenster: Banditen-Modell bewegt sich gleich wie beim Host (Pose-Übernahme läuft auf jedem Rechner).
4. Lager neu besetzt nur, wenn alle tot sind und `CampRespawnDays` Spieltage vergangen sind – nicht beim Neuladen sofort.
5. Anführer-Ansturm lässt sich durch Rolle vermeiden (Ausweich-Fenster), trifft nicht durch Wände.

---

### Task 1: Navigation auf der Testkarte + KI-Grundprüfung

**Files:** Create `Tools/setup_test_navmesh.py`, `Tools/archiv-altes-ash/check_bandits.py` (wächst mit den Tasks). Modify Karte `L_AshTests` (NavMeshBoundsVolume über den Testboden).

- [ ] Prüfung zuerst: `check_bandits.py` Teil „KI läuft“ – Testpuppe A bekommt ihren KI-Controller (`spawn_default_controller`), wird vom Spieler getroffen → läuft binnen 3 s mindestens 100 cm auf den Spieler zu. Erwartet heute: FAILED (kein Navigationsnetz).
- [ ] `setup_test_navmesh.py`: NavMeshBoundsVolume über den Testboden (Größe aus den Grenzen der Boden-Actors), Karte speichern.
- [ ] Prüfung grün; danach `check_combat.py` (Testpuppen bleiben still, weil sie keinen Controller haben).

### Task 2: Fraktion „Banditen“

**Files:** Modify `E_Faction` (+ `Bandit`), `DT_Relationships` (Zeile Bandit), ESRPG-Eingriff → `docs/reference/esrpg-lehren.md`. Create `Tools/archiv-altes-ash/setup_bandit_faction.py`.

- [ ] Prüfung: zwei Banditen-Puppen (Fraktion Bandit) neben dem Spieler – Spieler in Sicht → Ziel = Spieler; Bandit A trifft Bandit B versehentlich → B greift A **nicht** an.
- [ ] `E_Faction` um `Bandit` erweitern. Python kann User-Enums nicht ändern → Editor-Oberfläche über das SlateInspector-Werkzeug (Muster `Tools/ash_rpc.mjs`). Rückfall, falls das scheitert: Fraktion `Undead` mit eigener Beziehungszeile (Ruling im Ledger).
- [ ] `DT_Relationships`-Zeile `Bandit`: Freund Bandit, Feind Player + Human; Wahrnehmung Sicht 25 m (Controller-Kind `BP_AshAIController_Bandit`, Bogenschützen 30 m).

### Task 3: Banditen-Figur (Aussehen)

**Files:** Create `/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base` (Kind von `BP_Character_Human_Melee`), `ABP_AshBandit_Retarget` (Ziel-Skelett `UE4_Mannequin_Skeleton`, Knoten `RetargetPoseFromMesh`), `IK_UE4Mannequin_FP`, `RTG_Jess_To_FP`; `Tools/archiv-altes-ash/setup_bandit_visuals.py`, `Tools/archiv-altes-ash/add_bandit.mjs`.

- [ ] Prüfung: Bandit im Spiel – Jess-Teile unsichtbar, Fantasy-Modell sichtbar, Hand des Fantasy-Modells ≤ 15 cm von der Jess-Hand während Laufen und Angriff (Pose kommt an); Mitspieler-Fenster gleich.
- [ ] IK-Rig für das Fantasy-Skelett (Ketten wie `IK_UE4Mannequin_CCA`), Retargeter von `IK_Jess` (Einstellungen wie `RTG_Jess_To_MH`).
- [ ] ABP mit `RetargetPoseFromMesh` (Quelle = Eltern-Mesh), Figur: Construction Script ohne Parent-Aufruf (keine Zufalls-Teile), Jess-Teile `bHiddenInGame` + Pose immer berechnen, Fantasy-Mesh als Kind-Bauteil mit dem ABP.
- [ ] **Bildvergleich für S7even:** welche Figur für Nahkämpfer, Bogenschütze, Anführer (Barbar, Fantasy-Barbar, Ritter, Wikinger Ulf, Krieger). Bis zur Antwort: Nah = Krieger, Bogen = Fantasy-Barbar (Kapuze), Anführer = Ritter (Ruling).

### Task 4: Nahkämpfer, Bogenschütze, Anführer (Werte und Verhalten)

**Files:** Create `BP_AshEnemy_Bandit_Melee`, `_Archer` (Kind von `BP_Character_Human_Archer`-Logik über eigenen Bogen-Baum), `_Leader`; `BT_AshSub_Combat_Bandit_Melee` (Kopie, Verteilen ums Ziel), `BT_AshSub_Combat_Bandit_Bow` (Kopie, 10–20 m); Werte in `Tools/archiv-altes-ash/setup_bandits.py`.

- [ ] Prüfung: Leben 120/120/250, Schaden 30/30/40 (Treffer auf den Spieler); Bogenschütze hält 10–20 m (Abstand nach 5 s); drei Nahkämpfer stehen nicht auf einem Punkt (Winkelabstand ums Ziel ≥ 60°).
- [ ] Startausrüstung über `StartingEquipmentHandle`/feste Waffe statt Zufall.
- [ ] Treffer-Reaktion der Banditen mit Abklingzeit (wie Spieler, 2,5 s) und Parier-Sperre 1,5 s (`StaggerSeconds` aus 7a, bisher ungenutzt).

### Task 5: Flucht unter 25 % Leben

**Files:** `AC_AshBandit` (Bauteil an der Basis): nach Schaden auf dem Server prüfen → `CanAttack` aus, Ziel leeren, `IsScared`, Fluchtweite 25 m.

- [ ] Prüfung: Bandit auf 20 % → läuft weg (Abstand wächst), greift nicht an; bei 0 tot.

### Task 6: Lager-Alarm und Anführer-Ansturm

- [ ] Prüfung: Spieler trifft einen Banditen → alle Lagerbanditen im Umkreis 30 m greifen an (`AlarmRadius`).
- [ ] Ansturm: Anführer ab 6–12 m Abstand, alle 8 s: 0,6 s Ausholen (sichtbar, Ausweich-Fenster), dann Sprint-Montage mit Schaden 40; Rolle im Fenster → kein Treffer. Animation: ungenutzte Undead-Boss-Animation `ChargeAttack` (esrpg-intern §8) oder FCS, auf Jess-Skelett.

### Task 7: Lager-Spawner und Neubesetzung

**Files:** `BP_AshBanditCamp` (Lagerverwalter, an den TargetPoints `Bandit_Nah_1–3`, `Bandit_Bogen_1–2`, `Bandit_Anfuehrer` in `L_AshValley`), Tag-Zähler vom Wettermanager.

- [ ] Prüfung: alle 6 da; alle tot → nach `CampRespawnDays` Spieltagen (Testzeit beschleunigt) wieder 6; vorher nicht; Speichern/Laden behält „Lager leer seit Tag X“.
- [ ] Spawn mit eigenem Verwalter statt `BP_SpawnPoint`-Zeit (ESRPG kennt keine Tage; `SettingsHandle` überschreibt Instanzwerte).

### Task 8: Handtest-Seite und Abschluss 7b

- [ ] Seite „Ash Testlauf Kampf 7b“ (gleiche Machart wie 7a, db-Fähigkeit), dazu die Koop-Punkte aus Abgleich Teil 2 (E1, E2, U5, U6, W1, F2), k8/t4 aus 7a.
- [ ] Alle Prüfungen grün, `Tools/archiv-altes-ash/export_tables.py`, Commit; Ledger.
