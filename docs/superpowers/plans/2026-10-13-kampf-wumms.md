# Kampfgefühl „Wumms“ – Umsetzungsplan (Animations-Kapitel Schritt D1, neu nach Crimson-Desert-Messung)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Treffer in Ash fühlen sich wuchtig an wie in Crimson Desert – ohne Bild-Stocken: Gegner werden spürbar zurückgestoßen und taumeln, die Kamera schiebt weich in Schlagrichtung, Treffer haben Ton und Partikel. Alles mit einem Schalter für den Vorher/Nachher-Vergleich.

**Architecture:** Erweiterung der bestehenden Kampf-Bausteine (`AC_AshBandit` für Trefferreaktionen, `AC_AshLockOn`/`AC_AshCameraMode` für die Kamera, ESRPG `BP_DamageSystemComponent` als Treffer-Quelle). Kein neues System: ein Schalter `AshWumms` (Konsole `ke * AshWumms 0|1`, Standard 1) in `BP_AshGameState`, Werte in `DT_AshCombatTuning`. Werkzeuge wie bisher: `Tools/add_wumms.mjs` (DSL), `Tools/setup_wumms.py`, `Tools/check_wumms.py`.

**Tech Stack:** UE 5.8 Blueprints, ESRPG V5, Unreal MCP, Python Remote Execution.

**Spec:** Messung `docs/archiv/vor-umps/analysis/2026-10-13-cd-videoanalyse.md` (Runde 2, „Folgerung für Ash“); Einordnung `docs/analysis/2026-10-11-animations-kapitel-stand.md` §11 Schritt D; Stil-Vorgabe Crimson Desert (Memory 13.10.).

## Messwerte, die der Plan umsetzt (Crimson Desert, 13.10.)
- Kein Treffer-Stocken; Rückstoß/Wegstoßen des Gegners 0,3–0,5 s; Kamera zieht 0,2–0,6 s weich mit; Gegner weichen in ~0,3 s aus und der Spieler setzt sofort nach.

## Global Constraints
- Nur `Content/Ash/`; ESRPG-Eingriffe nur mit Eintrag in `docs/reference/esrpg-lehren.md` (hier: keiner geplant – Treffer-Ereignis liegt schon in `BP_AshPlayerCharacter`/`AC_AshBandit`).
- Server-autoritativ: Rückstoß und Taumeln auf dem Server (Bewegung repliziert von allein); Kamera-Schub, Ton und Partikel lokal beim Verursacher bzw. per Multicast für Zuschauer.
- Prüfungen in PIE mit 2 Spielern, Bildschirm an, höchstens 3 Play-Läufe je Sitzung (Regel 10.10.); vor jedem Skript prüfen, dass niemand im Play ist.
- Ein Commit pro Task, lokal; Push nur nach Ja von S7even.

## Review Focus
1. **Rückstoß in Wand/Abgrund:** Gegner darf nicht durch Geometrie gestoßen werden oder von Klippen fallen; erwartet: `LaunchCharacter` mit Bodenhaftung, Rückstoß endet an Kollision, kein Fallschaden-Tod → Task 1, Schritt 4.
2. **Treffer-Spam:** 4 schnelle Treffer stapeln keinen Dauer-Taumel; erwartet: Taumeln nur, wenn `HitReactCooldown` (2,5 s, vorhanden) abgelaufen ist, Rückstoß bei jedem Treffer, aber gedeckelt → Task 1, Schritt 4.
3. **Kamera-Schub im Koop:** nur der Angreifer bekommt den Schub; Mitspieler-Kamera unverändert → Task 2, Schritt 3.

---

### Task 1: Gegner-Rückstoß und Taumeln beim Treffer

**Files:** Modify `Systems/Combat/AC_AshBandit` (Trefferreaktion), `DT_AshCombatTuning` (neue Spalten `KnockbackLight 180`, `KnockbackHeavy 320` cm/s, `KnockbackDuration 0,3` s, `StaggerOnHeavy true`), `Core/BP_AshGameState` (Schalter `AshWumms`); Create `Tools/add_wumms.mjs`, `Tools/setup_wumms.py`, `Tools/check_wumms.py`, Konsolen-Funktion `AshWumms` am Spieler (`ke *`-Muster wie `AshSetFOV`).

**Interfaces:** Consumes: Treffer-Ereignis in `AC_AshBandit` (das heute Hit-React/Stagger auslöst), Schadensart/Stärke aus dem ESRPG-Schaden (leicht/schwer über Angriffs-Tag oder Schaden ≥ `HeavyThreshold`). Produces: `AC_AshBandit.ApplyKnockback(Direction, bHeavy)` (Server): `LaunchCharacter(Direction × Knockback, XYOverride true, ZOverride false)` + bestehende Hit-React-Montage; bei schwer zusätzlich Taumeln (`Staggered` 0,5 s, kein Angriff). Wirkt nur, wenn `AshWumms` = 1.

- [x] **Schritt 1: Schalter und Werte** (15.10. einfacher: Schalter `AshWummsAn` + Konsole `ke * AshWumms 0|1` und Grundwert `AshRueckstoss` am Spieler, keine Tuning-Tabelle) — `BP_AshGameState.AshWumms (bool, rep, Standard true)`; Konsolenfunktion `AshWumms` (Exec) am `BP_AshPlayerCharacter` → Server-RPC setzt den Wert. Spalten in `DT_AshCombatTuning` per `set_rows`; Export.
- [x] **Schritt 2: `ApplyKnockback`** (15.10. als `BFL_AshWorld.AshRueckstoss` → `AC_AshKampf.RueckstossStarten`: Ziel 0,3 s selbst verschoben mit Sweep, 40 cm × Schadens-Faktor – LaunchCharacter wurde von ESRPGs Treffer-Reaktion gelöscht; Taumeln bei schwer gebaut 15.10.: `BFL_AshWorld.AshTaumeln` → Treffer-Animation immer + `AC_AshBandit.Stagger` 0,6 s; 0,3-s-Deckel nicht nötig, Kombo-Treffer liegen ≥ 0,35 s auseinander) (DSL `add_wumms.mjs`) — Richtung = Gegner-Position − Angreifer-Position (nur XY, normiert); `LaunchCharacter`; schwer → `Staggered` wie beim Parry-Taumeln (vorhanden), Hit-React-Montage bleibt; Rückstoß gedeckelt: pro 0,3 s höchstens ein Launch (Zeitstempel).
- [x] **Schritt 3: Aufruf im Treffer-Ereignis** (15.10.: vorn in `CheckBlocking` von Bandit-Basis und Wolf eingehängt) — an der Stelle, wo `AC_AshBandit` heute Hit-React/Stagger auslöst (per `read_graph_dsl` bestätigen), `ApplyKnockback` davor; leicht/schwer aus dem Angriff (schwere Angriffe tragen Tag `Ash.Attack.Heavy`; sonst Schaden ≥ `HeavyThreshold` aus der Tuning-Tabelle).
- [ ] **Schritt 4: `check_wumms.py` Teil 1** (Review-Focus 1+2) — Übungsplatz L_AshTests: Bandit mit AI aus; Host schlägt: Geschwindigkeit des Banditen innerhalb 0,1 s ≥ 150 cm/s weg vom Spieler, nach 0,4 s < 50; schwerer Schlag → `Staggered` 0,5 s; 4 Schläge in 1 s → höchstens 2 Launches, ein Taumeln; Bandit an Wand → Position bleibt vor der Wand, Bandit auf Podest-Kante → fällt nicht (`LaunchCharacter` ohne Z + `Nav`-Kante: wenn er fällt, Rückstoß bei fehlendem Boden halbieren – Ruling); `AshWumms 0` → kein Launch. Client sieht die Bewegung (Position auf Client ≈ Server ±20 cm nach 0,3 s).
- [ ] **Schritt 5: Commit** „Wumms 1/3: Rückstoß und Taumeln“.

### Task 2: Kamera-Schub beim eigenen Treffer

**Files:** Modify `Systems/Combat/AC_AshLockOn` oder `Systems/Camera/AC_AshCameraMode` (wo der SpringArm-Offset heute berechnet wird – per `read_graph_dsl` entscheiden), `DT_AshCombatTuning` (`CamPushDistance 10` cm, `CamPushIn 0,08` s, `CamPushOut 0,2` s, `CamShakeScale 0,3`).

**Interfaces:** Produces: `AC_AshCameraMode.PushCamera(Direction, bHeavy)` (nur lokal, nur Besitzer): SpringArm-`SocketOffset` += Richtung × Distanz (schwer ×1,6) in `CamPushIn`, zurück in `CamPushOut` mit Ease-Out; dazu ESRPG `BP_HitCameraShake` mit `CamShakeScale`. In der Ich-Sicht nur der Shake (kein Offset).

- [x] **Schritt 1: `PushCamera`** (14.10. anders gebaut: Legacy-Kamera-Shake `Systems/Camera/BP_AshTrefferStoss`, Schub 10 cm × Schadens-Faktor, 0,28 s – kein Eingriff in den Boom-Offset, damit der V-Wechsel nie bricht; `Tools/archiv-altes-ash/kamera_stoss.py`) (DSL) — Timer-Interpolation auf eine Zusatz-Variable `HitPushOffset`, die `UpdateCamera`/`UpdateSwitch` auf den Boom-Offset addiert (nicht den Zielwert überschreiben, sonst bricht der V-Wechsel).
- [x] **Schritt 2: Aufruf** (14.10.: `BP_AshPlayerCharacter.AshSchadenMal` → `ClientStartCameraShake`, Client-RPC = nur Angreifer; Schalter `AshWumms` noch nicht) — im Treffer-Ereignis des Spielers (dort, wo Fertigkeits-XP später andocken; heute: Schadens-Verursacher-Ereignis in `BP_AshPlayerCharacter`) nur `IsLocallyControlled` → `PushCamera`; `AshWumms` prüfen.
- [x] **Schritt 3: `check_wumms.py` Teil 2** (14.10. als `check_gasp_bewegung.py kamera_stoss_bew`: Jab 9,9 cm, Fronttritt 17,6 cm, danach 0; Koop-Teil offen) (Review-Focus 3) — Boom-Offset-Betrag steigt innerhalb 0,1 s um ≥ 8 cm und ist nach 0,5 s wieder < 1 cm; Client-Kamera des Mitspielers unverändert; Ich-Sicht: Offset 0, Shake gespielt; `AshWumms 0` → nichts.
- [x] **Schritt 4: Commit** „Wumms 2/3: Kamera-Schub“.

### Task 3: Treffer-Ton und Partikel

**Files:** Create `Shared/VFX/NS_AshHitFlesh`, `NS_AshHitBlock` (aus Realistic Starter VFX ✅ / M5 ✅ zusammengestellt), Sound-Cues `SC_AshHitFlesh`, `SC_AshHitBlock` (ESRPG-Treffertöne bzw. Deadly Creatures SFX ✅ Personal); Modify `AC_AshBandit` (Multicast `PlayHitFX(Location, Normal, bBlocked)`).

- [ ] **Schritt 1: Assets** — je ein Niagara-System (Blutspritzer kurz, 0,3 s; Funken bei Block) und ein Cue (3 Varianten, Zufall, Pitch ±5 %).
- [ ] **Schritt 2: Multicast** — Server ruft nach dem Schaden `PlayHitFX` (unreliable) mit Trefferort aus dem ESRPG-Schadens-Ergebnis; Clients spawnen Niagara + Sound at Location. Blocked (Parry/Block) → Block-Variante.
- [ ] **Schritt 3: `check_wumms.py` Teil 3** — nach einem Treffer existiert ein Niagara-Component `NS_AshHitFlesh` beim Client für < 1 s; Block → `NS_AshHitBlock`; `AshWumms 0` → ESRPG-Standard bleibt (kein Ash-FX).
- [ ] **Schritt 4: Commit** „Wumms 3/3: Ton und Partikel“.

### Task 4: Mini-Stocken bei schweren Treffern (Schalter, Standard aus)

- [ ] **Schritt 1:** `BP_AshGameState.AshHitStop (bool, Standard false)`, Konsole `AshHitStop 0|1`; bei schwerem Treffer `SetGlobalTimeDilation 0,1` für 0,04 s (Server + Multicast, weil Zeitdilatation nicht repliziert); im Koop nur, wenn alle Spieler im Kampf sind – sonst aus (Ruling: im Koop standardmäßig aus, weil es den Mitspieler ausbremst).
- [ ] **Schritt 2:** Prüfung: mit `AshHitStop 1` Welt-Zeit 0,04 s verlangsamt und danach 1,0; mit 0 nichts. Commit.

### Task 5: Handtest und Vergleich

- [ ] **Schritt 1:** Seite „Ash Testlauf Wumms“ (db `checks`): w1 Rückstoß spürbar, w2 schwerer Schlag taumelt, w3 Kamera-Schub angenehm (nicht übel), w4 Ton/Partikel passen, w5 Vergleich `AshWumms 0/1` – welche Variante besser, w6 `AshHitStop 1` – besser oder störend, w7 Koop: Mitspieler sieht Rückstoß, keine fremde Kamera-Bewegung, w8 Ich-Sicht.
- [ ] **Schritt 2:** Eigene Aufnahme (ShadowPlay, 60 fps, Übungsplatz) und Vergleich mit der Crimson-Desert-Aufnahme 14.22.57 per Bildstreifen (Rückstoß-Dauer, Kamera-Schub-Dauer); Werte in `DT_AshCombatTuning` nachjustieren.
- [ ] **Schritt 3:** Ergebnis in `docs/analysis/2026-10-11-animations-kapitel-stand.md` §11 Schritt D eintragen; Commit.

**Nicht in diesem Plan (später):** Zeitlupe + Entsättigung bei Spezialangriffen/Zaubern (Paket 10, Zauber), aktiv ausweichende Gegner (Paket 7 Rest / Banditen-KI), Lock-on-Kamera mit Nachlauf (Schritt D Feinschliff).

## Self-Review
- Spec-Abdeckung: Folgerung 1 (Rückstoß, Kamera-Schub, Ton/Partikel, Stocken als Schalter) → Tasks 1–4; Folgerung 2 und 3 bewusst verschoben (oben genannt); Folgerung 4 teilweise (Kamera-Schub), Nachlauf-Kamera verschoben.
- Typen: `ApplyKnockback(Direction, bHeavy)`, `PushCamera(Direction, bHeavy)`, `PlayHitFX(Location, Normal, bBlocked)`, Schalter `AshWumms`, `AshHitStop`, Tuning-Spalten einheitlich benannt.
- Review Focus 1–3 je mit Prüfschritt.
