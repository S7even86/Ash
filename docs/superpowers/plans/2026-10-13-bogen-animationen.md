# Bogen-Animationen Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (S7even 13.10.: „ja bau los“ – Claude baut selbst). Steps use checkbox (`- [ ]`) syntax.

**Goal:** Bogen mit eigenem Satz aus Bow_MocapAnimPack: bereit (Beine 8 Richtungen, Bogen gesenkt), Zielen gehalten (gespannt, Zielrichtung, Schulterkamera), Schuss leicht/stark, Ziehen/Wegstecken, Drehung zur Kamera.

**Architecture:** Paket ins Ash-Vendor, eigener Umrechner aufs MetaHuman-Skelett, Mischräume per Python, neue Haltung 4 in `AshFindPuppet` + Weiche in `ABP_AshFigur` (DSL `bewegung_abp.mjs`), Drehung/Eingabe in `BP_AshPlayerCharacter`/ESRPG, Zieh-Animationen in `AC_AshHolster`.

**Tech Stack:** UE 5.8 Python (`Tools/bewegung_setup.py`), Blueprint-DSL über MCP (`Tools/archiv-altes-ash/bewegung_abp.mjs`, `Tools/archiv-altes-ash/add_holster.mjs`), Prüfungen `Tools/archiv-altes-ash/check_gasp_bewegung.py` über `Tools/run_check.sh`.

**Spec:** `docs/archiv/vor-umps/superpowers/specs/2026-10-13-bogen-animationen-design.md`

## Global Constraints

- Ziel-Ordner der Umrechnungen: `/Game/Ash/Characters/Animations/Bewegung/MH/Bogen/` (Endung `_MH`); Originale bleiben in `/Game/Vendor/Bow_MocapAnimPack`.
- Spieler-Animationen nur über `DT_AshAnimations_Player`; `AshGASPMove` nie per DSL umschreiben.
- Vor jedem Editor-Skript: kein Play; keine Editor-Schreibvorgänge während einer Play-Prüfung; `L_AshTests` in Prüfungen nicht speichern.
- Je Runde höchstens 5 Play-Läufe, Bildschirm an; kein Play bei offenem Lager.
- Ich-Sicht unverändert.
- Nichts pushen.

## Review Focus

1. Bogen ↔ Schwert schnell wechseln: Haltung springt sauber 4 ↔ 1, keine hängende Drehregel (Figur dreht wieder zur Laufrichtung) → `bogen_dreh_bew` prüft nach dem Wechsel auf Schwert.
2. Zielen im Ducken an/aus → Cr-Mischraum und Kamera bleiben passend → `bogen_ziel_bew` geduckt.
3. Loslassen der rechten Taste ohne aktives Zielen schaltet Zielen nicht ein → `bogen_ziel_bew` zweimal loslassen.
4. Sprint mit Bogen → Laufrichtung, danach wieder Kamera → `bogen_dreh_bew` Sprint-Abschnitt.
5. Koop-Gast sieht Neigung/Drehung (repliziert) → Handtest mit 2 Fenstern (nicht automatisch, Bildschirm an).

---

### Task 1: Paket nach Ash + Umrechner + Umrechnen

**Files:** `Tools/bewegung_setup.py` (Teile `bogen_umrechner`, `bogen_umrechnen`), `docs/reference/vendor-migrationen.md`

- [ ] Lager: `lager_deps.py Bow_MocapAnimPack Animations` → Liste; Ash geschlossen → `lager_migrate.py Bow_MocapAnimPack Animations`.
- [ ] Ash öffnen → `check_vendor_migration.py Bow_MocapAnimPack` PASSED.
- [ ] RED: `bewegung_setup.py bogen_pruefen` meldet FEHLT für `MH/Bogen/Bow_St_Idle01_MH`.
- [ ] `bogen_umrechner`: IK-Rig `IK_AshBogen` aus `Bow_Mannequin_A` (Auto-Ketten), `RTG_AshBogen_To_MH` wie `umrechner` (Root Motion: root/root/pelvis).
- [ ] `bogen_umrechnen`: Spec-Liste (≈ 2×(1+16+17+2+2) + Act_Idle01 + Sprint) → `MH/Bogen`; Probe Becken/Fuß wie `probe`.
- [ ] GREEN: `bogen_pruefen` OK (alle Dateien da, Becken ±6 cm, Fuß −2…6 cm).
- [ ] Commit.

### Task 2: Mischräume + Aim Offsets

**Files:** `Tools/bewegung_setup.py` (Teil `bogen_misch`)

- [ ] RED: `bogen_pruefen` meldet FEHLT `BS_AshBogen_St`.
- [ ] `bogen_misch`: `BS_AshBogen_St/Cr` als Kopie von `BS_AshDucken_BH`, Achsen Richtung −180…180 / Tempo 0…Laufen (Tempo je Animation aus Wurzel-/Fußweg gemessen), 17 Proben (Idle bei 0, Gehen/Laufen je 8 Richtungen, B auf ±180). `AO_AshBogen_St/Cr` (AimOffsetBlendSpace, Gier/Neigung ±90, Posen additiv zur Mitte `Aim_CC`, Typ „Mesh Space“).
- [ ] Mischräume einmal im Editor öffnen/speichern (Blend-Space-Python-Falle).
- [ ] GREEN: `bogen_pruefen` prüft Proben-Anzahl 17/17 je Mischraum.
- [ ] Commit.

### Task 3: Haltung 4 + Weiche im ABP

**Files:** `Tools/archiv-altes-ash/bewegung_abp.mjs` (Schritte `bogen_haltung`, `bogen_abp`), `Tools/archiv-altes-ash/check_gasp_bewegung.py` (`bogen_haltung_bew`, `bogen_lauf_bew`)

- [ ] RED: `bogen_haltung_bew` FAILED (Bogen → Haltung 3).
- [ ] `bogen_haltung`: `AshFindPuppet` → 4 für Klassen der vier Ash-Bögen.
- [ ] `bogen_abp`: in `ABP_AshFigur` vor dem Oberkörper-Kanal Weiche Haltung 4: Beine `BS_AshBogen_St/Cr` (Richtung = `CalculateDirection(Velocity, ActorRotation)`, Tempo), Oberkörper ab `spine_01` bereit = `Bow_Patrol_Act_Idle01_MH`, zielen = Mischraum + `AO_AshBogen_*` (Neigung/Gier aus `GetBaseAimRotation` − Körper), Mischzeit 0,2 s; Sprint → `Bow_Sprint_MH`.
- [ ] GREEN: `bogen_haltung_bew`, `bogen_lauf_bew` PASSED; alte `halter_belegung_bew`, `kombo_frueh_bew` weiter PASSED.
- [ ] Commit.

### Task 4: Drehung zur Kamera

**Files:** `Tools/archiv-altes-ash/bewegung_abp.mjs` (Schritt `bogen_drehen`), `check_gasp_bewegung.py` (`bogen_dreh_bew`)

- [ ] RED: `bogen_dreh_bew` FAILED (Figur folgt der Kamera nicht).
- [ ] `bogen_drehen`: `BP_AshPlayerCharacter.AshBogenDrehen` aus `AshKomboLenken`; Haltung 4 ∧ ¬Sprint → `OrientRotationToMovement` aus, `UseControllerDesiredRotation` an, `RotationRate` Gier Stellknopf 540; sonst gemerkte Werte zurück.
- [ ] GREEN: `bogen_dreh_bew` PASSED (inkl. Wechsel auf Schwert, Sprint).
- [ ] Commit.

### Task 5: Zielen halten + Schulterkamera

**Files:** ESRPG Eingabe (Sicherung `Ash/Saved/VendorBackup/2026-10-13`), `docs/reference/esrpg-lehren.md`, `check_gasp_bewegung.py` (`bogen_ziel_bew`)

- [ ] RED: `bogen_ziel_bew` FAILED (Loslassen lässt Zielen an).
- [ ] Loslassen der rechten Taste: wenn `IsAiming` → Neben-Aktion noch einmal (aus); Zielkamera-Werte der Bogen-Haltung (Abstand/Versatz Stellknöpfe, Start 180 cm, Versatz rechts 60, hoch 10).
- [ ] GREEN: `bogen_ziel_bew` PASSED (stehend + geduckt, doppeltes Loslassen).
- [ ] Commit.

### Task 6: Schießen leicht/stark

**Files:** `Tools/bewegung_setup.py` (`bogen_schuss`), `DT_AshAnimations_Player` (Bogen-Schuss-Zeilen), `check_gasp_bewegung.py` (`bogen_schuss_bew`)

- [ ] RED: `bogen_schuss_bew` FAILED (Jess-Schuss statt Bogen-Paket).
- [ ] `bogen_schuss`: Schuss-Zeilen → `Bow_St/Cr_Shoot_Light_MH`; Marken (Abschuss-Moment = Hände öffnen am schnellsten) übertragen; stark ab Lade-Anteil 0,8 → `_Hard` (Umschalten wie `AshLaufAngriff`).
- [ ] GREEN: `bogen_schuss_bew` PASSED (kurz → Light, lang → Hard, Pfeil fliegt).
- [ ] Commit.

### Task 7: Ziehen/Wegstecken vom Rücken

**Files:** `Tools/bewegung_setup.py` (`ART`, `ZIEH_ANIMS`, `halterung_daten`), `Tools/archiv-altes-ash/add_holster.mjs`, `check_gasp_bewegung.py` (`zieh_serie_bew` Bogen)

- [ ] Filmstreifen Take/Hide Up/Down (Lager-Karte) → Wahl festhalten.
- [ ] RED: `halterung_pruefen` meldet Bogen-Art ≠ 4.
- [ ] Art 4 = Bögen, `ZiehAnims` +4 (TakeUp/HideDown St/Cr), Griff-Zeit linke Hand am Rücken; `add_holster.mjs` wählt Index je Art.
- [ ] GREEN: `halterung_pruefen` OK, `zieh_serie_bew` Bogen-Bildserie, `halter_belegung_bew` PASSED.
- [ ] Commit, Doku `bewegung-einbau.md` (Abschnitt Bogen), Handtest-Punkte.
