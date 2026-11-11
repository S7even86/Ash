# Bogen-Kapitel Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans oder superpowers:subagent-driven-development (Wahl S7even nach dem Gegenlesen). Steps use checkbox (`- [ ]`) syntax.

**Goal:** Der Spieler bekommt einen eigenen Bogen statt des ESRPG-Bogens – Bewegung, Bogen-Schlag, stufenloses Spannen mit Wucht,
steckende Pfeile, Biegen + Köcher, Zeitlupe/Fokus, Feuer-/Giftpfeil, Mehrfachschuss, Pfeilregen und Ich-Sicht – in fünf Runden mit
je einem Handtest.

**Architecture:** Neue Komponente `AC_AshBogen` (Zustand, Spann-Anteil, Zielrichtung, Auswahl, Abklingzeiten; repliziert, Server
entscheidet) + eigenes Geschoss `BP_AshPfeil`; eine Weiche vor den ESRPG-Eingaben leitet bei Bogen in der Hand um. Animationen nur aus
`Bow_MocapAnimPack` (umgerechnet nach `MH/Bogen`), Einbau in `ABP_AshFigur` über die Bogen-Weiche vom 13.10. Inventar, Haltbarkeit,
Schaden, Status-Effekte, Fertigkeiten und Halterung bleiben die vorhandenen Systeme.

**Tech Stack:** UE 5.8 Python (`Tools/archiv-altes-ash/bogen_setup.py` neu, `Tools/bewegung_setup.py`, `Tools/ue_remote.py`), Blueprint-DSL über MCP
(`Tools/archiv-altes-ash/add_bogen.mjs` neu, `Tools/archiv-altes-ash/bewegung_abp.mjs`, `Tools/ash_rpc.mjs`), Blender 5.2 (`Tools/blender/bogen_rig.py` neu), Prüfungen
`Tools/check_bogen.py` (neu) über `Tools/run_check.sh`, Tabellen `Tools/ash_tables/*.csv`.

**Spec:** `docs/archiv/vor-umps/superpowers/specs/2026-10-17-bogen-kapitel-design.md` (Entscheidungstabelle 1–15 geht diesem Plan vor).

## Global Constraints

- Animationen nur aus `Vendor/Bow_MocapAnimPack`; Kopien `/Game/Ash/Characters/Animations/Bewegung/MH/Bogen/*_MH`; Spieler-Montagen
  nur über `DT_AshAnimations_Player`. Neue Animationen: Wurzelweg messen (Gedächtnis „Root Lock prüfen“).
- Banditen behalten ESRPG-Bogen und `BP_AshArrowProjectile`; ESRPG-Bogen nicht löschen. Jede ESRPG-Änderung: Sicherung nach
  `Ash/Saved/VendorBackup/2026-10-17/` + Eintrag in `docs/reference/esrpg-lehren.md`.
- Vor jedem Editor-Skript: kein Play (PIE-Check), Ash-Editor offen nur wenn der Schritt es sagt; DSL kompiliert nur → danach immer
  `ue_remote.py "G:/Game/Tools/archiv-altes-ash/bogen_setup.py speichern"`. `TRASH_AC_AshCameraMode`-Meldungen sind harmlos. `AshGASPMove` nie per DSL
  neu schreiben. Kein `reload_packages`, kein `git stash`, vor jedem Löschen `git ls-files`.
- Play-Prüfungen: Bildschirm an, je Runde höchstens 5 Play-Läufe pro Sitzung, höchstens 3 Läufe mit 2 Spielern je Sitzung, Lumen aus,
  `L_AshTests` in Prüfungen nie speichern, kein Play bei offenem Lager.
- Git: nur eigene Dateien einchecken (fremde Änderungen u. a. an `BP_AshPlayerCharacter_F`, `L_AshTests.umap`, ESRPG-Figuren liegen
  im Arbeitsbaum); vor Task 1 `git fetch`, Tag `vor-bogen-kapitel`; nach jedem Handtest Tag `bogen-r<N>`. Nichts pushen, kein PR.
- Stellknöpfe stehen als Konstanten oben in `Tools/archiv-altes-ash/bogen_setup.py` (Abschnitt `WERTE`) und werden von dort in `AC_AshBogen` geschrieben.
- Mit Bogen in der Hand dreht die Figur **immer** zur Kamera (Entscheidung 4).
- Anleitung `docs/anleitungen/editor-einstellungen.md` neuer Abschnitt §45 „Bogen“ (wo was einstellen) wächst mit jeder Runde;
  `docs/reference/bogen-dateien.md` aktuell halten.

## Review Focus

1. **Waffe wechseln mitten im Spannen/Schlag** (Schnellleiste, Wegstecken, Bogen kaputt): kein hängender Zustand, kein verbrauchter
   Pfeil, Drehregel und Tempo zurück → `check_bogen.py wechsel` (Task 3).
2. **Keine Pfeile / Pfeilart leer während Mausrad-Auswahl**: Spannen startet nicht bzw. springt zur nächsten vorhandenen Art, Anzeige
   stimmt → `abbruch` (Task 3) und `auswahl` (Task 16).
3. **Koop-Gast schießt** (Client): Pfeil fliegt aus seiner Zielrichtung, Server zieht seinen Pfeil ab, beide sehen dasselbe Stecken →
   `koop_r1` (Task 5), `koop_r4` (Task 20).
4. **Zielen im Wasser, Sitzen, in der Luft, beim Klettern, beim Sprint**: kein Zielen, Sprint endet beim Zielen → `zustaende` (Task 4).
5. **Gegner verschwindet mit steckenden Pfeilen** (Despawn-Regel, Tod, Laden des Spielstands): keine schwebenden Pfeile, Beute stimmt →
   `stecken_gegner` (Task 11).

---

## Runde 1 – Kern und Fehler

### Task 0: Start

- [ ] `git fetch`; `git status` ansehen (fremde Änderungen notieren, nicht anfassen); `git tag vor-bogen-kapitel`.
- [ ] Ledger anlegen: `.superpowers/sdd/2026-10-17-bogen-kapitel/progress.md` (Kopfzeile mit Plan-Pfad).

### Task 1: Vorab-Prüfung (nur lesen und messen, nichts speichern)

**Files:** Create `Tools/archiv-altes-ash/bogen_vorab.py` (Wegwerf-Probe, Editor offen, kein Play), `Tools/archiv-altes-ash/bogen_fakten.py` (Konstanten, von allen
Bogen-Skripten per `exec` gelesen), `docs/analysis/2026-10-17-bogen-vorabtest.md`.

**Produces (`bogen_fakten.py`):** `ESRPG_LINKS` / `ESRPG_RECHTS` (Funktionsnamen, die ESRPG mit Bogen in der Hand bei Links-/Rechtsklick
auf dem Server bzw. lokal aufruft), `ZIELEN_VAR` (heute `ShouldAiming`), `PFEIL_ABZUG` (ESRPG-Funktion + Argumente für „1 Pfeil der Art X
aus dem Inventar“), `HALTBARKEIT_FN`, `SCHADEN_FN` (Aufruf am `BP_DamageSystemComponent` mit Verursacher), `SKILL_XP_FN`
(`AC_AshSkills.AddSkillXP`; `None`, wenn Fernkampf-XP schon über den Haken im Schadens-System kommt – dann kein eigener Aufruf, sonst
doppelte XP), `KOPF_KNOCHEN` (MetaHuman + Wolf), `STATUS_KLASSE` (ESRPG-Status-Effekt für Schaden über Zeit), `TEMPO_ATTR`
(womit Gegner verlangsamt werden), `BEUTE_WEG` (wie Banditen-/Wolf-Beute beim Tod entsteht: `ash_loot_slice.csv`, `BP_AshCarcass`),
`TASTE_R` / `MAUSRAD` (heutige Belegung), `KAMPF_ROLLEN` (wie `AC_AshKampf` Rollen/Zeilen wählt), `WURZEL` (Wurzelweg je neuer
Bogen-Animation aus Runde 2: Melee, Dodge, Hit, Death, Stun, Turn).

- [ ] Probe schreiben: liest die Graphen (`read_graph_dsl` über `Tools/archiv-altes-ash/ash_dsl_read.mjs`) von `BP_Character_Player`
  (`ItemMainInteraction`, `ItemSubInteraction`, `TryChargeInteraction`, `CheckChargeRelease`), `BP_UsableItem_Bow`, `BP_Projectile_Arrow`,
  `BP_AshArrowProjectile`, `AC_AshKampf`, `AC_AshSkills`, Input-Mappings (R, Mausrad), DT_AshSkillPerks-Aufbau (ein oder mehrere Vorteile je
  Stufe); misst Wurzelweg der Runde-2-Originale im Vendor-Ordner.
- [ ] Bildserie Beine „gesenkt, zur Kamera, Lauftempo“ (seitwärts/rückwärts/schräg) in drei Varianten: (a) normale Bewegung (GASP),
  (b) Beine aus `BS_AshFaust_Kampf` (Kampfhaltung, Tempo bis 600), (c) `BS_AshBogen_St` schneller abgespielt. Bilder nach
  `Ash/Saved/Screenshots/Bogen/beine_<a|b|c>_*.png`.
- [ ] Ergebnisse in `bogen_fakten.py` + Bericht schreiben; Commit (nur Probe, Fakten, Bericht).
- [ ] **STOPP S7even:** Beine-Variante wählen (Bilder zeigen); ist R belegt: Ersatztaste wählen. Antwort als `BEINE = "a|b|c"` und
  `SCHUSSART_TASTE` in `bogen_fakten.py`.

### Task 2: `AC_AshBogen` – Gerüst, Weiche, Zustand, Replikation

**Files:** Create `Tools/archiv-altes-ash/add_bogen.mjs` (Schritte `bauteil`, `weiche`, `haltung`), `Tools/archiv-altes-ash/bogen_setup.py` (Teile `werte`, `speichern`),
`Tools/check_bogen.py` (Teil `haltung`); Modify `Tools/archiv-altes-ash/setup_combat_components.py` (Eintrag `AC_AshBogen`, Bauteil „AshBogen“ an
`BP_AshPlayerCharacter`), `Tools/archiv-altes-ash/bewegung_abp.mjs` (Schritt `schicht_haltung`: Haltung 4 aus `AC_AshBogen.HatBogen` statt Namensprüfung),
`docs/reference/esrpg-lehren.md`.

**Produces:** `AC_AshBogen` (`/Game/Ash/Systems/Combat/AC_AshBogen`) mit repliziert `Zustand` (Byte: 0 aus, 1 bereit, 2 zielen,
3 spannen, 4 gespannt, 5 Schlag), `SpannAnteil` (float 0–1), `ZielGier`/`ZielNeigung` (float), `PfeilArt` (Name, Item-Zeile),
`SchussArt` (Byte 0 normal, 1 mehrfach, 2 regen); Funktionen `HatBogen() → bool`, `BogenWerte() → (Spannzeit, Kraft, PfeilTempo)` aus
`ash_boegen.csv`; Ereignis `AshBogenEingabe(Taste: Name, Gedrueckt: bool)` (lokal) → Server-Ereignis `ServerBogenEingabe`.

- [ ] RED: `check_bogen.py haltung` – Bogen in der Hand → `AC_AshBogen.Zustand == 1` und Haltung 4; Schwert → `Zustand == 0`, Haltung 1;
  Gast sieht `ZielNeigung` des Hosts (Wert über Replikation, 1 Spieler: Wert am Server-Exemplar gesetzt, am Proxy gelesen). FAILED
  (Bauteil fehlt).
- [ ] `Tools/ash_tables/ash_boegen.csv` anlegen: `row,spannzeit,kraft,pfeil_tempo` mit `Weapon_Bow`, `Ash_Bow_Hunter`, `Ash_Bow_Long`,
  `Ash_Bow_Legend` je `1.0,1.0,6000`.
- [ ] `bauteil`: Variablen + Replikation + `HatBogen` (Hand-Gegenstand ist einer der vier Bögen laut CSV) + Tick: setzt `Zustand` 0/1 und
  bei lokalem Besitzer `ZielGier`/`ZielNeigung` aus `GetBaseAimRotation` relativ zum Körper (Server-Aufruf nur bei Änderung > 0,5°).
- [ ] `weiche` (Muster `vorschalten()` aus `add_werkzeug.mjs`): vor `ESRPG_LINKS`/`ESRPG_RECHTS` → `HatBogen` ? `AshBogenEingabe` :
  ESRPG wie bisher. Sicherung + `reference/esrpg-lehren.md`.
- [ ] `haltung`: `AshFindPuppet` nimmt `HatBogen`; die drei „bow“-Namensprüfungen (`AshFindPuppet`, `AshBogenDrehen`, `AshBogenUpdate`)
  entfallen.
- [ ] `bogen_setup.py werte` + `speichern`; GREEN: `haltung` PASSED; alte `bogen_haltung_bew` noch grün.
- [ ] Commit.

### Task 3: `BP_AshPfeil` + Spannen/Schuss/Abbruch

**Files:** Create `/Game/Ash/Items/Arrow/BP_AshPfeil` (über `bogen_setup.py pfeil`), `add_bogen.mjs` Schritte `schuss`, `pfeil`;
Modify `Tools/ash_rpc.mjs` (Server-Ereignis `ServerBogenSchuss(Gier, Neigung, Spann)`, Multicast `MultiBogenMontage(Zeile)`),
`check_bogen.py` (Teile `schuss`, `abbruch`, `pfeilarten`, `stecken`, `wechsel`); `DT_AshAnimations_Player` Zeilen `Ash_Bogen_Spannen`
(`Bow_St_Spannen_MH`), `Ash_Bogen_Schuss_St`/`_Cr` (`Bow_St/Cr_Shoot_Light_MH`).

**Consumes:** `bogen_fakten.py` (`PFEIL_ABZUG`, `HALTBARKEIT_FN`, `SCHADEN_FN`, `SKILL_XP_FN`), `AC_AshBogen` (Task 2).
**Produces:** `BP_AshPfeil` mit `PfeilZeile` (Name), `Spann` (float), `Schaden` (float), `Schuetze` (Pawn); Ereignisse `PfeilTrifft(Hit)`,
`PfeilSteckt(Komponente, Knochen)`; Funktion `AC_AshBogen.Schiessen(Spann)` (Server).

- [ ] RED: `schuss` (zielen, 1,2 s spannen, loslassen → ein `BP_AshPfeil` fliegt, Inventar −1 der gewählten Art, Bogen-Haltbarkeit −1,
  Pfeil steckt in der Prüfwand, Puppe getroffen → Schaden > 0 und Fernkampf-XP +4), `abbruch` (loslassen bei 0,2 → nichts verbraucht;
  rechte Taste los beim Spannen → nichts verbraucht; ohne Pfeile → Zustand bleibt 2 und Hinweis-Ton `SC_Bow_String_End`; Bogen mit
  Haltbarkeit 0 → kein Spannen), `wechsel` (beim Spannen Schwert wählen → Zustand 0,
  nichts verbraucht, Drehregel/Tempo zurück) FAILED.
- [ ] `pfeil`: `BP_AshPfeil` = Actor mit Mesh (aus Item-Zeile), `ProjectileMovement` (Schwerkraft 1,0), Kollision Projektil; Aufprall auf
  Welt → steckt (Physik aus) und wird nach 0,2 s zum aufhebbaren Gegenstand der eigenen Pfeilart (Regel aus Paket 7c: Bruch 10 % Welt /
  25 % Figur → `BP_AshArrowBroken`, sonst 600 s liegen); Pfeilarten-Faktor aus Item-Zeile wie bei `BP_AshArrowProjectile`; Schaden über
  `SCHADEN_FN` mit `Schuetze` als Verursacher; XP über `SKILL_XP_FN` (Treffer +4, Kopf +8, Kill +10).
- [ ] `schuss`: linke Taste gedrückt in Zustand 2 und Pfeil vorhanden → 3, Montage `Ash_Bogen_Spannen`, `SpannAnteil` steigt über
  `Spannzeit × DrawTimeMul(Fertigkeit)`; ≥ 1 → 4; loslassen ≥ 0,25 → `ServerBogenSchuss` → Pfeil abziehen, Haltbarkeit −1, `BP_AshPfeil`
  am Hand-Pfeil-Ort, Richtung = Kamera-Mittelpunkt-Strahl (Ziel aus `ZielGier`/`ZielNeigung`), Tempo = `PfeilTempo × (0,35 + 0,65 ×
  Spann)`, Schaden = Item-Schaden × `Kraft` × Spann; Montage `Ash_Bogen_Schuss_St/Cr` an alle; < 0,25 oder Abbruch → Zustand 2 ohne
  Verbrauch. Haltbarkeit 0 → kein Spannen.
- [ ] `pfeilarten` und `stecken` aus `check_weapons.py` (Teile `pfeilarten`, `pfeil`) nach `check_bogen.py` übertragen und auf `BP_AshPfeil`
  umstellen (Eisenpfeil Faktor 1,5, steckt als Eisenpfeil; Bruch-Quoten über 40 Schüsse im Rahmen).
- [ ] GREEN: `schuss`, `abbruch`, `wechsel`, `pfeilarten`, `stecken` PASSED; `check_bandits.py pfeile` grün wie vorher (Banditen
  unverändert).
- [ ] Commit.

### Task 4: Bewegung gesenkt / zielen / geduckt

**Files:** Modify `Tools/archiv-altes-ash/bewegung_abp.mjs` (Schritte `bogen_abp`, `bogen_knoten`: Beine gesenkt nach `BEINE`, Zielen geduckt mit
`AO_AshBogen_Cr`), `add_bogen.mjs` Schritt `bewegung` (ersetzt `AshBogenDrehen`: Drehung immer zur Kamera, Tempo gesenkt = ESRPG
`RunSpeed`, Zielen = `AshBogenTempo` 200), `check_bogen.py` (Teile `tempo`, `duck`, `zustaende`), `check_gasp_bewegung.py`
(`bogen_*_bew` auf neuen Weg, `halter_werkzeug_bew` Bogen-Teil auf `Bow_*_TakeUp`).

- [ ] RED: `tempo` (gesenkt vorwärts/seitwärts/rückwärts ≥ 90 % `RunSpeed`, Figur zur Kamera ≤ 10°; zielen ≤ 210 cm/s), `duck` (geduckt
  zielen → `BS_AshBogen_Cr` + `AO_AshBogen_Cr` aktiv, Schuss `Bow_Cr_Shoot_Light_MH`; geduckt sprinten → kein `Bow_Sprint`),
  `zustaende` (Wasser, Sitzen, Luft → Zielen geht nicht an; Zielen im Sprint → Sprint aus) FAILED.
- [ ] ABP-Weiche: gesenkt = Beine nach `BEINE` + Oberkörper ab `spine_01` `Bow_Patrol_Act_Idle01_MH`; zielen wie 13.10. mit Cr-Zweig auf
  `AO_AshBogen_Cr`; Sprint `Bow_Sprint_MH` nur stehend; geduckt gesenkt = normale Duck-Beine + Bogen-Oberkörper.
- [ ] `bewegung` + `zustaende`-Sperren in `AC_AshBogen` (Bewegungsmodus Schwimmen/Fallen, Sitzen-Zustand aus `AshUpdate`).
- [ ] Alte Bogen-Prüfungen umstellen; Blend-Spaces einmal im Editor öffnen (Gedächtnis „Blend-Space-Python-Falle“).
- [ ] GREEN: `tempo`, `duck`, `zustaende`, `bogen_dreh_bew`, `bogen_ziel_bew`, `bogen_rolle_bew`, `halter_werkzeug_bew` PASSED;
  `bogen_lauf_bew` Fußrutschen gesenkt ≤ Referenz normales Laufen + 20 Prozentpunkte.
- [ ] Commit.

### Task 5: Koop Runde 1 + Handtest 1

**Files:** `check_bogen.py` (Teil `koop_r1`, 2 Spieler, ListenServer kurz setzen und zurück), Create `docs/tests/bogen-kapitel-handtest.md`
(Abschnitt Runde 1), Anleitung §45.1–45.3, `docs/reference/bogen-dateien.md`.

- [ ] `koop_r1`: Gast zielt/spannt/schießt (Server-Körper des Gast-Ereignisses aufrufen, Gedächtnis „Python-RPC-Falle“) → Pfeil aus Gast-
  Richtung, Gast-Inventar −1, Host sieht `ZielNeigung` des Gasts, Pfeil steckt in beiden Welten ≤ 5 cm gleich. PASSED.
- [ ] Handtest-Liste Runde 1 (gesenkt laufen/rennen in alle Richtungen, zielen gehen, geduckt, spannen/abbrechen, Pfeilarten, Koop) +
  Anleitung + Dateiübersicht; Commit.
- [ ] **STOPP S7even: Handtest 1.** Befunde als Fix-Runde in diesem Task; danach `git tag bogen-r1`.

## Runde 2 – Bewegung

### Task 6: Runde-2-Animationen umrechnen

**Files:** Modify `Tools/bewegung_setup.py` (Liste der Bogen-Umrechnung um `Bow_Melee01`, `Bow_Melee02..05_Light`,
`Bow_St/Cr_Dodge_B/L/R`, `Bow_St_Hit_Ligjt_F/B/L/R`, `Bow_St_Hit_Hard_F/B/L/R`, `Bow_Cr_Hit_F/B/L/R`, `Bow_St/Cr_Death_F/B/L/R`,
`Bow_St/Cr_Stun_Start/Loop/End`, `Bow_St/Cr_Idle_Turn90L/90R/180` erweitern), `bogen_pruefen` (Anzahl).

- [ ] RED: `bewegung_setup.py bogen_pruefen` meldet die neuen Namen als fehlend.
- [ ] `bogen_umrechnen` (überschreiben, nicht löschen); Wurzelweg nach `WURZEL`: Ausweichen/Drehen ohne Wurzelweg → Kopie mit Wurzelweg aus
  dem Becken (`*_Ash_MH`, Muster der Rollen-Kopien in `kampf_setup.py ausweich_kopien`); Laufschritte nicht in place → Force Root Lock.
- [ ] GREEN: `bogen_pruefen` OK (Fingerkette wie `bogen_kette_bew`, Becken-Höhe, Wurzelweg); Commit.

### Task 7: Bogen-Schlag (Kombo)

**Files:** Modify `Tools/archiv-altes-ash/kampf_setup.py` (Teil `werte`: Rollen-Satz Bogen `Attack_Bow_L1..L5` → `Bow_Melee01_MH`, `Bow_Melee02..05_Light_MH`,
Schaden-Faktor 0,4, Rückstoß Faust-L1-Wert), `Tools/archiv-altes-ash/add_kampf.mjs` (Schritt `bogen`: Rollen-Satz nach `KAMPF_ROLLEN` wählbar, wenn
`AC_AshBogen.HatBogen`), `add_bogen.mjs` (Linksklick in Zustand 1 → `AC_AshKampf`-Schlag, Zustand 5 bis Kombo-Ende),
`bewegung_setup.py marken` (TraceDamage/ContinueAttack auf die neuen Zeilen), `check_bogen.py` (Teil `schlag`).

- [ ] RED: `schlag` – Linksklick ohne Zielen ×3 → Zeilen L1→L2→L3 nacheinander (Puffer), Puppe getroffen, Schaden ≈ 0,4 × Faust-L1,
  Puppe weicht ≥ 30 cm zurück; Linksklick beim Zielen → kein Schlag; kein Pfeil verbraucht. FAILED.
- [ ] Bauen wie Files; Werte speichern.
- [ ] GREEN: `schlag` PASSED; `faust_kombo_bew` weiter grün; Commit.

### Task 8: Ausweichen, Treffer, Tod, Betäubung, Drehen mit Bogen

**Files:** Modify `add_dodge.mjs` (Haltung 4: `DodgeAnims` hinten/links/rechts = Bogen-Kopien, vorn normale Rolle, Ausweichen beendet
Spannen), `DT_AshAnimations_Player` (Zeilen `HitReaction_Bow_Light_F/B/L/R`, `HitReaction_Bow_Hard_F/B/L/R`, `_Cr_F/B/L/R`,
`Death_Bow_St/Cr_F/B/L/R`, `Stun_Bow_St/Cr_*`), Treffer bricht Spannen (`add_bogen.mjs` Schritt `treffer`), `bewegung_abp.mjs`
(Bogen-Zweig: Drehen auf der Stelle ab 70° mit `Bow_*_Idle_Turn*`), `check_bogen.py` (Teile `ausweichen`, `treffer`, `drehen`,
`tod_bild`).

- [ ] RED: `ausweichen` (hinten/links/rechts spielt Bogen-Kopie, Weg wie normaler Schritt ±20 %, vorn normale Rolle, Spannen bricht ab),
  `treffer` (Test-Bandit trifft → Bogen-Treffer-Zeile je Richtung, Spannen abgebrochen, nichts verbraucht), `drehen` (Kamera 90°/180° im
  Stand → Turn-Animation, Füße rutschen nicht), `tod_bild` (Bildserie 4 Richtungen) FAILED.
- [ ] Bauen wie Files; Betäubung dort einhängen, wo `AC_AshKampf` heute betäubt (Faust-Taumeln).
- [ ] GREEN: alle vier PASSED, `rollen8_bew`, `schritte8_bew` grün; Commit.

### Task 9: Handtest 2

- [ ] Handtest-Liste Runde 2 + Anleitung §45.4; Commit.
- [ ] **STOPP S7even: Handtest 2.** Fix-Runde; `git tag bogen-r2`.

## Runde 3 – Gefühl

### Task 10: Stufenlos spannen, starker Schuss, Töne, Zittern, Kamera-Ruck

**Files:** `add_bogen.mjs` Schritte `spannen`, `zittern`, `ruck`, `toene`; `DT_AshAnimations_Player` Zeilen `Ash_Bogen_Schuss_Hart_St/Cr`
(`Bow_St/Cr_Shoot_Hard_MH`); `bogen_setup.py` `WERTE` (`STARK_AB = 0.9`, `ZITTERN_AB = 4.0`, `ZITTERN_ENDE = 8.0`, `RUCK_LEICHT = 0.3`,
`RUCK_STARK = 0.7`); Create `CS_AshBogenZittern` (Camera Shake); `check_bogen.py` Teile `spannen`, `zittern`.

- [ ] RED: `spannen` (Schuss bei 0,5 → Tempo ≈ 0,675 × Basis, leichte Animation; bei 1,0 → starke Animation, Ton „StringVibration“),
  `zittern` (ab 4 s voll gespannt wächst Abweichung der Zielrichtung, Pfeil folgt der Abweichung; Fernkampf Stufe 2 → −20 %; nach 8 s
  Zustand 2, nichts verbraucht) FAILED.
- [ ] Töne aus `/Game/EasySurvivalRPG/Audio/Sounds/Interactions/Ranged/Bow/`: Einlegen `SC_Bow_Arrow_Insert`, Spannen `SC_Bow_String_Start`,
  Ende `SC_Bow_String_End`, Schuss `SC_Bow_Shoot`, stark zusätzlich `SC_Bow_Shoot_StringVibration` (am Bogen, an alle).
- [ ] Zittern: Rauschen auf `ZielGier`/`ZielNeigung` (Stärke wächst linear 4→8 s, × `SwayMul`) + `CS_AshBogenZittern`; Kamera-Ruck über
  `BP_AshTrefferStoss` mit `RUCK_LEICHT`/`RUCK_STARK`.
- [ ] GREEN: `spannen`, `zittern`, `schuss` PASSED; Commit.

### Task 11: Pfeil im Gegner, Wucht, Kopftreffer, Treffer-Töne/-Effekte

**Files:** `add_bogen.mjs` Schritte `stecken_gegner`, `wucht`, `material`; Create `Tools/ash_tables/ash_pfeil_treffer.csv`
(`flaeche,ton,effekt`: Fleisch → vorhandener Blut-Effekt aus `AshTrefferFXSpielen`, Holz → Splitter, Stein/Metall → Funken + Abprallen
ohne Stecken); `check_bogen.py` Teile `stecken_gegner`, `kopf`, `material`.

- [ ] RED: `stecken_gegner` (Pfeil hängt am getroffenen Knochen des Test-Banditen und bewegt sich mit; 10 Treffer → 8 stecken; Tod →
  steckende Pfeile in der Beute nach `BEUTE_WEG` mit Bruch-Chance; Despawn → keine Pfeile übrig; Gast sieht sie), `kopf` (Kopfknochen →
  Schaden ≈ 2×, ESRPG-Kopftreffer-Ton, XP +8), `material` (Holz/Stein/Fleisch → Ton + Effekt laut CSV; Stein → kein Stecken) FAILED.
- [ ] Wucht: Spann < 0,9 → Zucken (Treffer-Reaktion des Gegners), ≥ 0,9 → Taumeln mit Faust-Rückstoß-Wert (vorhandene `AC_AshKampf`-
  Funktion für Rückstoß/Taumeln am Ziel aufrufen); kein Einfrieren.
- [ ] Fehlende Töne: Liste gratis/Kauf in `docs/analysis/2026-10-17-bogen-toene.md`, Platzhalter aus vorhandenen Impact-Tönen.
- [ ] GREEN: alle drei PASSED; Commit.

### Task 12: Bogen biegt sich + Köcher

**Files:** Create `Tools/blender/bogen_rig.py` (Blender 5.2, `"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P`),
`bogen_setup.py` Teile `bogen_export`, `bogen_import`, `koecher`; neue Skelett-Modelle `SK_AshBow_<Name>` unter dem jeweiligen Item-Ordner;
Animations-Blueprint `ABP_AshBogenBiegen` (Sehnen-Knochen folgt dem Hand-Punkt, an dem `AshBogenPfeil` den Pfeil hält, Wurfarme drehen nach `SpannAnteil`);
`item_bps_plan.py` (Bögen zeigen das Skelett-Modell statt `AshMesh`); Köcher `SM_Quiver` aus dem Archery-Projekt nach
`/Game/Ash/Items/Quiver/` (Herkunft in `docs/reference/lager-lizenzen.md`), Halter-Sockel `AshHalter_R_Koecher`; `check_bogen.py` Teile
`biegen_bild`, `koecher`.

- [ ] RED: `koecher` (Köcher an rechter Hüfte sichtbar, zeigt min(Anzahl gewählter Art, 12) Pfeile mit passender Spitze; Anzahl folgt
  Schüssen) FAILED; `biegen_bild` fehlt.
- [ ] `bogen_rig.py`: statisches Modell (FBX-Export aus Ash) → Knochen `griff`, `arm_o_1/2`, `arm_u_1/2`, `sehne`; Gewichte nach Lage
  längs der Bogenachse (Wurfarme), Sehnen-Punkte an `sehne` und die Spitzen; FBX zurück; Import als Skelett-Modell.
- [ ] `ABP_AshBogenBiegen` + Einbau in die vier Bogen-BPs; Köcher-Halter anlegen.
- [ ] **STOPP S7even:** Köcher-Sockel ausrichten (Mesh-Name für „Add Preview Asset“ nennen, §41.1).
- [ ] GREEN: `koecher` PASSED; `biegen_bild` Bilder gesenkt/halb/voll je Bogen ok (Sehne an der Hand, nichts zerrissen; misslingt ein
  Bogen → bleibt starr, im Ledger vermerken); Commit.

### Task 13: Zeitlupe / Fokus

**Files:** `add_bogen.mjs` Schritt `zeitlupe`; Create `SoundMix_AshFokus`, Post-Process-Werte im Kamera-Bauteil; `bogen_setup.py`
`WERTE` (`ZEITLUPE_DAUER = 1.5`, `ZEITLUPE_FAKTOR = 0.4`, `ZEITLUPE_ABKLING = 6.0`); `check_bogen.py` Teil `zeitlupe`.

- [ ] RED: `zeitlupe` – 1 Spieler: voll gespannt → globale Zeit 0,4 für ≤ 1,5 s (echte Zeit), dann 1,0, erneut erst nach 6 s; 2 Spieler:
  globale Zeit bleibt 1,0, beim Schützen Fokus aktiv (SoundMix an, kein Zittern während Fokus); Mitspieler tritt während Zeitlupe bei →
  sofort 1,0. FAILED.
- [ ] Server entscheidet (Anzahl Spieler-Controller == 1 → `SetGlobalTimeDilation`, sonst Client-Aufruf Fokus nur für den Schützen).
- [ ] GREEN: `zeitlupe` PASSED; Commit.

### Task 14: Handtest 3

- [ ] Handtest-Liste Runde 3 (Testraum „Töne · Schritte · Blut“ in `L_AshTests`) + Anleitung §45.5; Commit.
- [ ] **STOPP S7even: Handtest 3.** Fix-Runde; `git tag bogen-r3`.

## Runde 4 – Fähigkeiten

### Task 15: Archery-Paket abgucken

**Files:** `docs/reference/archery-abgucken.md`.

- [x] Erledigt 18.10. ohne Editor (Namenstabellen und Kommentare der `.uasset`-Dateien gelesen, kein Projektwechsel nötig).
  Mitnehmen: Pfeilregen-Welle mit Trefferliste, Fokus-Sicht per Custom Depth + Post-Process-Material, Hindernis-Sperre (Runde 5),
  `DelayBeforeGravity`, Cable-Sehne. Mana-Sicht-Idee dort notiert.

### Task 15b: Vorteile und Tasten festlegen (S7even)

- [ ] **STOPP S7even:** Entwurf „Tasten ohne Kollision“ und „Fertigkeiten Fernkampf“ (Design, Runde 4) absegnen: Schussart-Taste (R,
  mittlere Maustaste oder Alt+Mausrad) und welche der zehn Vorteile in den Slice kommen (Vorschlag: Stufen 2–7). Danach `bogen_setup.py`
  `WERTE` und `DT_AshSkillPerks`-Zeilen entsprechend anlegen (Paket 9 muss stehen; sonst Vorteile vorerst über eine Prüf-Variable
  `FERNKAMPF_STUFE` in `AC_AshBogen` simulieren und im Ledger vermerken).

### Task 16: Auswahl Pfeilart / Schussart + Anzeige

**Files:** `add_bogen.mjs` Schritt `auswahl` (Mausrad beim Zielen → nächste/vorige vorhandene Pfeilart; `SCHUSSART_TASTE` beim Zielen →
nächste freigeschaltete Schussart), Weiche für Mausrad/Taste nur in Zustand ≥ 2 (Zielen), sonst Durchreichen an ESRPG (`BuildingInput`,
`Reload`); Create `WBP_AshBogenAnzeige` (neben dem Fadenkreuz: Pfeil-Symbol, Anzahl, Schussart-Symbol, bei Abklingzeit Restsekunden wie
Archery „X sec before available“; Stil `DT_AshUiStyle`); `check_bogen.py` Teil `auswahl`. Passive Vorteile (Ruhige Hand, Schneller Spanner,
Sprungschuss, Pfeilsparer) sind nur Werte in `AC_AshBogen`, die bei Stufenwechsel aus `DT_AshSkillPerks` gelesen werden – keine Taste.

- [ ] RED: `auswahl` – Holz 5, Eisen 0, Stahl 3: Mausrad ab Holz → Stahl (Eisen übersprungen); Holz leer geschossen → springt auf Stahl;
  Schussart ohne Freischaltung bleibt normal; ohne Zielen ändert Mausrad nichts am Bogen; Anzeige zeigt Art/Anzahl. FAILED.
- [ ] Bauen; GREEN: `auswahl` PASSED; Commit.

### Task 17: Feuerpfeil + Harz

**Files:** `DT_Items` neue Zeilen `Ammo_Arrow_Fire`, `Ash_Resin` (über `Tools/ash_tables/apply_*`-Muster, Symbole `apply_icons.py`);
Rezept `Ammo_Arrow_Fire` = 1 Pfeil (Holz) + 1 Harz an der Werkbank (`ash_recipe_info.csv`, Holz-Beruf Stufe 2); Harz-Fund in
`BP_AshTree_Base` (Fichte/Kiefer, Chance je gefälltem Stamm 30 %, 1–2); Brand = `STATUS_KLASSE` mit `Damage.ValuePerSecond` 4 für 5 s;
`BP_AshPfeil` mit Feuer: zündet getroffenes Lagerfeuer/Fackel an; `check_bogen.py` Teil `feuer`.

- [ ] RED: `feuer` – Feuerpfeil trifft Puppe → Brand 5 s, Leben sinkt ≈ 20 zusätzlich; trifft aus Lagerfeuer → brennt; Fichte fällen ×10
  → Harz im Inventar (Chance im Rahmen); Rezept herstellbar. FAILED.
- [ ] Bauen; GREEN: `feuer` PASSED, `baum_zerlegen_bew` grün; Commit.

### Task 18: Giftpfeil + Eisenhut

**Files:** `DT_Items` `Ammo_Arrow_Poison`, `Ash_Herb_Aconite` (Eisenhut; Sammelpunkt wie `Ash_Herb_Yarrow`, Platz im Testraum + 3 Stück auf
`L_AshTests`), Rezept 1 Pfeil (Holz) + 1 Eisenhut, Gift = `STATUS_KLASSE` mit `Damage.ValuePerSecond` 2 für 10 s + Verlangsamen über
`TEMPO_ATTR` −30 % für 10 s; `check_bogen.py` Teil `gift`.

- [ ] RED: `gift` – Giftpfeil → Leben sinkt ≈ 20 über 10 s, Gegner-Tempo −30 % für 10 s; Eisenhut sammelbar; Rezept herstellbar. FAILED.
- [ ] Bauen; GREEN: `gift` PASSED; Commit.

### Task 19: Mehrfachschuss + Pfeilregen

**Files:** `add_bogen.mjs` Schritte `mehrfach`, `regen`; `DT_AshSkillPerks` Zeilen `Ash_Ranged_Mehrfach` (Fernkampf 4) und
`Ash_Ranged_Regen` (Fernkampf 7) (erlaubt die Tabelle nur einen Vorteil je Stufe → Mehrfachschuss auf Stufe 5, im Ledger und Handtest
melden); Zielmarke `NS_AshRegenMarke` (Niagara, eigener Effekt nach Vorbild); `bogen_setup.py` `WERTE` (`MEHRFACH_WINKEL = 8`,
`MEHRFACH_SCHADEN = 0.7`, `MEHRFACH_ABKLING = 8`, `REGEN_PFEILE = 10`, `REGEN_RADIUS = 400`, `REGEN_KOSTEN = 5`, `REGEN_SCHADEN = 0.5`,
`REGEN_ABKLING = 30`, `REGEN_REICHWEITE = 4000`); `check_bogen.py` Teile `mehrfach`, `regen`.

- [ ] RED: `mehrfach` (Fernkampf 4: 3 Pfeile im Fächer −8°/0°/+8°, Inventar −3, je 70 % Schaden, zweiter Versuch vor 8 s → normaler
  Schuss; unter Stufe 4 nicht wählbar; < 3 Pfeile → nicht wählbar), `regen` (Fernkampf 7: Marke am Boden ≤ 40 m per Blickstrahl, Schuss →
  nach 1 s 10 Pfeile in 4 m Umkreis als **eine Welle mit Trefferliste** (jeder Gegner höchstens einmal je Welle, Vorbild Archery
  `HitCharacters`), Pfeile bleiben stecken wie normale Pfeile, Inventar −5, Puppe in der Mitte getroffen; Abklingzeit 30 s mit Restsekunden
  in der Anzeige; Pfeilart der Pfeile = gewählte Art), `passiv` (Ruhige Hand: Zittern erst ab 6 s; Schneller Spanner: voll in 0,8 s;
  Sprungschuss: Schuss in der Luft → Zeitlupe 1 s allein / Fokus im Koop; Pfeilsparer: Bruch-Chance halbiert) FAILED.
- [ ] Bauen; GREEN: beide PASSED; Fertigkeiten-Fenster (K) zeigt beide Vorteile; Commit.

### Task 20: Koop Runde 4 + Handtest 4

- [ ] `koop_r4` (2 Spieler): Gast schießt Feuerpfeil und Pfeilregen → Wirkungen beim Host sichtbar, Inventar des Gasts stimmt. PASSED.
- [ ] Handtest-Liste Runde 4 + Anleitung §45.6; Commit.
- [ ] **STOPP S7even: Handtest 4.** Fix-Runde; `git tag bogen-r4`.

## Runde 5 – Ich-Sicht

### Task 21: Vergleichsbilder

**Files:** `check_bogen.py` Teil `ich_bilder` (Ich-Sicht, Varianten über Stellknöpfe ohne Speichern: (1) echte Haltung, (2) + Zoom
90→65 beim Zielen, (3) + Auge hinter der Pfeil-Linie), Auswahlseite als Artifact (Bilder als data-URI, Gedächtnis „Artifact page lessons“).

- [ ] Bilder je Variante gesenkt/gespannt/geduckt; Auswahlseite veröffentlichen.
- [ ] **STOPP S7even:** Variante wählen → `ICH_VARIANTE` in `bogen_fakten.py`.

### Task 22: Ich-Sicht bauen

**Files:** `add_bogen.mjs` Schritt `ich_sicht` (nur gewählte Variante, Kamera-Bauteil `AC_AshCameraMode` lesend nutzen, eigene Werte in
`AC_AshBogen`), `check_bogen.py` Teil `ich_treffer`.

- [ ] RED: `ich_treffer` – Ich-Sicht, Ziel 20 m geradeaus, voll gespannt: Pfeil trifft ≤ 15 cm neben die Bildmitte (Fallen durch
  Schwerkraft herausgerechnet über Zielpunkt-Strahl); keine Bogen-/Arm-Teile näher als 8 cm an der Kamera. FAILED.
- [ ] Bauen; GREEN: `ich_treffer` PASSED, `check_first_person.py` grün; Commit.

### Task 23: Handtest 5 + Abschluss

- [ ] Handtest-Liste Runde 5 + Anleitung §45.7; `docs/reference/bogen-dateien.md` final; `docs/reference/esrpg-lehren.md` vollständig; Commit.
- [ ] Gesamt-Review des Kapitels (frischer Prüfer, Diff `vor-bogen-kapitel..HEAD`, Plan + Vorgabe); Befunde fixen.
- [ ] **STOPP S7even: Handtest 5.** `git tag bogen-r5`; Abschlussbericht `docs/analysis/<JJJJ-MM-TT>-bogen-abschluss.md` mit dem Datum des Abschluss-Tages.
